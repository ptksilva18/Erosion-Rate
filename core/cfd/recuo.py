"""A PAREDE QUE RECUA com a erosão acumulada, em etapas: até quando ela aguenta e que forma toma.

Em cada etapa a geometria é uma só. A erosão calculada nela (core/cfd/resultado_areia.py, a média no disco em volta de cada face) dá a velocidade com
que cada lugar da parede recua, com a vazão de areia constante da análise de erosão de baixo:
    r = E_L,m·m_p         [m/s], e, vezes os segundos de um ano, em metros por ano
Durante a etapa ela não muda, a parede anda r·Δt na normal dela (core/cfd/deformacao.py), e a etapa seguinte refaz o escoamento e a areia na geometria
nova. É o método de Euler explícito: o erro dele cai na proporção do tamanho das etapas, e `erro_das_etapas` estima-o com o que elas mesmas deram.

O TAMANHO DE CADA ETAPA (core/cfd/caso_recuo.py) sai do número delas, Δt = horizonte/N, ou do maior recuo que se deixa numa: o que falta para o
horizonte divide-se em partes iguais, as menos que caibam em passo·h1/max(r), com h1 a altura da primeira célula de projeto. A última acaba no
horizonte, ou antes, quando a parede fura.

A ENTRADA não recua. O trecho de onde a entrada copia o escoamento tem de ter a mesma seção nas duas pontas: a parede fica no lugar até o plano de
onde se copia, e o recuo cresce de zero ao inteiro no primeiro diâmetro depois dele.

A PROFUNDIDADE de um lugar é a distância da parede gasta à de projeto (core/cfd/profundidade.py), mais o que a malha não conseguiu mostrar dela: em cada
etapa a face perdeu r·Δt, e os quatro cantos, que são também das vizinhas, andaram um pouco menos numa cova que cabe em poucas faces, ou um pouco mais
ao lado dela. Essa diferença soma-se de etapa em etapa (`Avanco.falta`), e a profundidade não depende de a malha ser grossa ou fina para desenhar a cova;
a forma em que o escoamento se refaz, sim, e a diferença cai com o quadrado do tamanho das faces.

A PAREDE FURA quando a profundidade chega à espessura dada, na parede do tubo, no fundo de uma perna cega e no corpo de um choke; e uma peça que o
escoamento cerca (a haste de uma sonda, a gaiola de um choke), quando os dois lados dela se encontram (core/cfd/solido.py), com a espessura dada ou
sem ela. O instante acha-se dentro da etapa, pela geometria: é o Δt em que o metal acaba no primeiro lugar.

A VIDA SEM O RECUO é a conta de sempre, E(t) = E_L,y·t (core/dnv/vida.py): a taxa da geometria de projeto o tempo todo. As duas no mesmo gráfico dizem
o que o recuo muda.
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from functools import cached_property
from typing import Any

import numpy as np

from core.cfd import deformacao, digital, lancamento, profundidade, resultado_areia, solido
from core.cfd.caso_recuo import NUMERO
from core.cfd.choke import superficies as do_choke
from core.cfd.deformacao import Beira
from core.cfd.dominio import ResultadoCFD
from core.cfd.pontos_erosao import inteiro, numero
from core.cfd.solido import Frente
from core.cfd.superficie import Superficie
from core.dnv import vida
from core.dnv.avisos import ErroEntrada
from core.dnv.componentes import saidas

VERSAO = 1                           # sobe quando as mesmas entradas passam a dar outra conta
MM = 1.0e-3
FOLGA_FURO = 1.0e-3                  # o metal que sobra onde ela fura, no fim, em partes do que havia ali
MAXIMO_BUSCA = 30
ERRO_MAXIMO = 0.1                    # o erro das etapas acima do qual há um aviso
MOSTRADO_MINIMO = 0.9                # e a parte da profundidade que a malha tem de mostrar

HORIZONTE, PERFUROU, ATRAVESSOU, LIMITE, MALHA = "horizonte", "perfurou", "atravessou", "limite", "malha"      # por que a conta acabou
# as recusas que acabam a conta em MALHA, e os campos do texto de cada uma: a parede ou as células não aguentam o recuo pedido
RECUSAS = {"erro.cfd.parede_dobrada": (), "erro.cfd.malha_torcida": ("celula",), "erro.cfd.malha_reprovada": ("motivo",),
           "erro.cfd.grao_grande": ("raio", "altura"), "erro.cfd.malha_nao_ortogonal": ("valor", "maximo"),
           "erro.cfd.malha_aspecto": ("valor", "maximo"), "erro.cfd.malha_distorcao": ("valor", "maximo")}


@dataclass(frozen=True)
class Lugar:
    """Um lugar da parede, e a profundidade ou a taxa dele."""

    face: int
    valor: float                     # [m] ou [m/ano]
    s: float                         # contado da entrada do domínio [m]
    volta: float                     # o ângulo em volta do tubo [°]
    lugar: tuple[float, float, float]
    na_perna_cega: bool
    parte: str | None                # a do choke em que ele está

    def para_dict(self) -> dict[str, Any]:
        return {c: list(v) if isinstance(v := getattr(self, c), tuple) else v for c in self.__dataclass_fields__}


@dataclass(frozen=True)
class Etapa:
    inicio: float                    # [anos]
    duracao: float                   # [anos]
    mais_rapido: Lugar               # onde a parede recua mais depressa [m/ano]
    erro: float                      # o estatístico do pico da erosão dela, em partes dele
    mais_fundo: Lugar                # onde ela está mais funda no fim da etapa [m]
    mostrado: float                  # a parte dessa profundidade que a malha mostra
    convergiu: bool                  # se o escoamento dela chegou aos critérios
    assentou: bool                   # se o pico da erosão assentou
    nao_ortogonal: float             # as medidas da malha em que ela se calculou
    distorcao: float

    @property
    def fim(self) -> float:
        return self.inicio + self.duracao

    def para_dict(self) -> dict[str, Any]:
        return {c: v.para_dict() if isinstance(v := getattr(self, c), Lugar) else v for c in self.__dataclass_fields__}


@dataclass(frozen=True)
class Historia:
    """O que se passou no lugar que acabou mais fundo, e com a parede toda."""

    tempo: tuple[float, ...]         # o começo e o fim de cada etapa: [0, …] [anos]
    maior: tuple[float, ...]         # a maior profundidade da parede em cada um [m]
    ali: tuple[float, ...]           # a do lugar que acabou mais fundo [m]
    taxa: tuple[float, ...]          # a dele em cada etapa [m/ano]

    def para_dict(self) -> dict[str, Any]:
        return {c: list(getattr(self, c)) for c in self.__dataclass_fields__}


def impressao(res: ResultadoCFD) -> str:
    """De que análise é uma conta dessas: a da erosão dela, a vazão de areia e as entradas do recuo."""
    da_erosao = lancamento.impressao(res), resultado_areia.impressao(res)
    tudo = (resultado_areia.vazao_de_areia(res.caso), res.entradas.recuo.da_conta)
    exata = hashlib.sha256(repr((VERSAO, *map(digital.exata, da_erosao), *tudo)).encode("ascii")).hexdigest()
    return digital.selar(exata, VERSAO, da_erosao, tudo)


# ---- a parede no tempo ---------------------------------------------------------------------------------------------------------------------------------
class ParedeDeProjeto:
    """O que não muda de uma etapa para a outra."""

    def __init__(self, res: ResultadoCFD, parede: Superficie) -> None:
        """`parede`: a da malha de projeto, `res.malha`."""
        self.res, self.parede, self.caso = res, parede, res.entradas.recuo
        self.vazao = resultado_areia.vazao_de_areia(res.caso)
        s, _angulo = parede.lugares
        self.quanto = np.clip((s - res.comprimentos.l_reciclo) / res.caso.d, 0.0, 1.0)

    @property
    def espessura(self) -> float:
        """A da parede de fora [m]; infinita quando não foi dada."""
        return math.inf if self.caso.espessura is None else self.caso.espessura * MM

    @cached_property
    def beira(self) -> Beira:
        return deformacao.beira(self.res.malha)

    @cached_property
    def dos_cantos(self) -> np.ndarray:
        """(faces, 4): a linha de cada canto nos pontos de `beira.parede`."""
        return np.searchsorted(self.beira.parede, self.beira.das_faces)

    @cached_property
    def cercadas(self) -> np.ndarray:
        """(faces,): as das peças que o escoamento cerca."""
        return cercadas(self.parede)

    @cached_property
    def frente(self) -> Frente:
        return solido.procurar(self.parede, self.cercadas)

    @cached_property
    def havia(self) -> np.ndarray:
        """(faces,) [m]: o metal em frente a cada face, no projeto; infinito onde a conta não tem limite."""
        return np.minimum(np.where(self.cercadas, np.inf, self.espessura), self.frente.sobra(self.parede.cantos, len(self.parede)))

    def taxa(self, no_disco: np.ndarray) -> np.ndarray:
        """(faces,) [m/ano]. `no_disco`: a do mapa (core/cfd/resultado_areia.MapaErosao)."""
        return saidas.mm_por_ano(no_disco * self.quanto, self.vazao) * MM

    def vida_sem_recuo(self, taxa: np.ndarray) -> float | None:
        """Quando a parede de fora fura com a `taxa` da geometria de projeto parada [anos] (core/dnv/vida.py). None sem a espessura ou sem perda nela."""
        if self.caso.espessura is None:
            return None
        return vida.vida_anos(self.caso.espessura, float(taxa[~self.cercadas].max()) / MM)

    def gasta(self, andou: np.ndarray) -> Superficie:
        """A parede com cada ponto de `beira.parede` fora do lugar em `andou` [m]."""
        return gasta(self.parede, self.dos_cantos, andou)

    def profundidade(self, andou: np.ndarray, falta: np.ndarray) -> np.ndarray:
        """(faces,) [m]"""
        x = self.gasta(andou).centros
        return np.maximum(profundidade.medir(self.parede, x, np.linalg.norm(x - self.parede.centros, axis=1)) + falta, 0.0)

    def sobra(self, andou: np.ndarray, fundo: np.ndarray, falta: np.ndarray) -> np.ndarray:
        """(faces,) [m]: o metal que ainda há em frente a cada face. `fundo` e `falta`: os de `Avanco`."""
        da_frente = self.frente.sobra(self.parede.cantos + andou[self.dos_cantos], len(self.parede))
        da_frente[self.frente.faces] -= falta[self.frente.faces] + falta[self.frente.outra]
        return np.minimum(np.where(self.cercadas, np.inf, self.espessura - fundo), da_frente)


def cercadas(parede: Superficie) -> np.ndarray:
    """(faces,): as das peças de dentro, a haste de uma sonda e o que há entre a galeria e o furo de um choke. O cone da saída de um choke é da parede
    de fora."""
    partes = parede.por_parte
    if partes:
        de_dentro = np.any([partes[nome] for nome in do_choke.PARTES if nome not in (do_choke.ENTRADA, do_choke.CORPO)], axis=0)
        return de_dentro & (np.arange(len(parede)) >= parede.n_dos_tubos)
    return parede.na_sonda if parede.ponta is not None else np.zeros(len(parede), dtype=bool)


def gasta(parede: Superficie, dos_cantos: np.ndarray, andou: np.ndarray) -> Superficie:
    return type(parede)(parede.malha, parede.cantos + andou[dos_cantos], parede.no_alvo)


@dataclass(frozen=True)
class Avanco:
    """O fim de uma etapa."""

    duracao: float                   # [anos]
    andou: np.ndarray                # (pontos da parede, 3) [m], contado do projeto
    fundo: np.ndarray                # (faces,): a profundidade [m]
    falta: np.ndarray                # (faces,): o que dela a malha não mostra, contado do projeto; negativo onde ela mostra a mais [m]
    furou: int | None                # a face em que o metal acabou

    @property
    def mostrado(self) -> float:
        """A parte da maior profundidade que a malha mostra."""
        face = int(np.argmax(self.fundo))
        return 1.0 - float(self.falta[face] / self.fundo[face]) if self.fundo[face] > 0.0 else 1.0


def avancar(p: ParedeDeProjeto, andou: np.ndarray, falta: np.ndarray, taxa: np.ndarray, duracao: float) -> Avanco:
    """A parede anda até `duracao` [anos], ou até furar. `andou` e `falta`: os do fim da etapa de antes. ErroEntrada quando ela se dobra."""
    agora = p.gasta(andou)

    def ate(dt: float) -> tuple[np.ndarray, np.ndarray, np.ndarray, int, float]:
        x = deformacao.recuar(agora, p.beira, taxa * dt)
        fim, falta_no_fim = andou + x, falta + taxa * dt - deformacao.andou(agora, p.dos_cantos, x)
        fundo = p.profundidade(fim, falta_no_fim)
        sobra = p.sobra(fim, fundo, falta_no_fim)
        com_limite = np.flatnonzero(np.isfinite(sobra))
        if not len(com_limite):
            return fim, fundo, falta_no_fim, -1, math.inf
        onde = int(com_limite[np.argmin(sobra[com_limite] / p.havia[com_limite])])
        return fim, fundo, falta_no_fim, onde, float(sobra[onde] / p.havia[onde])

    dt, (fim, fundo, falta_no_fim, onde, parte) = duracao, ate(duracao)
    furou = parte < FOLGA_FURO
    if furou:                                    # a regra da falsa posição, com a volta de Illinois: a sobra é quase uma reta em dt
        a, fa, b, fb = 0.0, ate(0.0)[-1], duracao, parte
        for _ in range(MAXIMO_BUSCA):
            if abs(parte) <= FOLGA_FURO:
                break
            dt = b - fb * (b - a) / (fb - fa)
            fim, fundo, falta_no_fim, onde, parte = ate(dt)
            if parte * fb < 0.0:
                a, fa = b, fb
            else:
                fa /= 2.0
            b, fb = dt, parte
    deformacao.exigir_sem_dobras(agora, p.gasta(fim))
    return Avanco(dt, fim, fundo, falta_no_fim, onde if furou else None)


def duracao(p: ParedeDeProjeto, taxa: np.ndarray, feitas: int, inicio: float) -> float:
    """A da etapa seguinte às `feitas` [anos], antes de se saber se a parede fura nela."""
    caso, resta = p.caso, p.caso.horizonte - inicio
    if caso.por == NUMERO:
        return resta if feitas + 1 >= caso.etapas else caso.horizonte * (feitas + 1) / caso.etapas - inicio
    # o que resta, em partes iguais que caibam no passo: a última etapa não fica com uma sobra
    return resta / max(math.ceil(resta * float(taxa.max()) / (caso.passo * p.res.malha.secao.h1) * (1.0 - 1.0e-9)), 1)


# ---- os números ------------------------------------------------------------------------------------------------------------------------------------------
def lugar(parede: Superficie, valores: np.ndarray, face: int | None = None) -> Lugar:
    """O do maior dos `valores`, um por face, ou o da `face`."""
    face = int(np.argmax(valores)) if face is None else face
    s, volta = parede.lugares
    return Lugar(face, float(valores[face]), float(s[face]), math.degrees(float(volta[face])), tuple(parede.centros[face].tolist()),
                 bool(parede.na_perna_cega[face]), parede.parte_da_face(face))


def historia(etapas: list[Etapa] | tuple[Etapa, ...], taxas: list[np.ndarray], fundos: list[np.ndarray]) -> Historia:
    """`taxas`: a de cada etapa; `fundos`: a profundidade no fim de cada uma."""
    ali = etapas[-1].mais_fundo.face
    return Historia((0.0, *(e.fim for e in etapas)), (0.0, *(float(f.max()) for f in fundos)), (0.0, *(float(f[ali]) for f in fundos)),
                    tuple(float(r[ali]) for r in taxas))


def erro_das_etapas(h: Historia) -> float | None:
    """Quanto a profundidade do lugar mais fundo mudaria se a taxa variasse em linha reta dentro de cada etapa (a regra do trapézio) e não ficasse
    parada no valor do começo dela, em partes da profundidade: com sinal, positivo quando a conta a dá de menos. A taxa do fim da última etapa não se
    calculou, e vale a reta das duas últimas. None com uma etapa só: ela não diz nada sobre o que o recuo muda."""
    r, dt = np.array(h.taxa), np.diff(h.tempo)
    if len(r) < 2:
        return None
    no_fim = np.append(r[1:], max(r[-1] + (r[-1] - r[-2]) * dt[-1] / dt[-2], 0.0))
    explicita = float((r * dt).sum())
    return float(((no_fim - r) * dt).sum()) / 2.0 / explicita if explicita > 0.0 else None


# ---- o caminho de volta do registro -------------------------------------------------------------------------------------------------------------------------
def lugar_de(bruto: Any) -> Lugar:
    x, y, z = (numero(v) for v in bruto["lugar"])
    if not isinstance(bruto["na_perna_cega"], bool) or not isinstance(bruto["parte"], (str, type(None))):
        raise ValueError("lugar")
    return Lugar(inteiro(bruto["face"]), *(numero(bruto[c]) for c in ("valor", "s", "volta")), (x, y, z), bruto["na_perna_cega"], bruto["parte"])


def etapa_de(bruto: Any) -> Etapa:
    """ValueError, TypeError ou KeyError quando ele não está inteiro."""
    marcas = {c: bruto[c] for c in ("convergiu", "assentou")}
    if not all(isinstance(v, bool) for v in marcas.values()):
        raise ValueError("etapa")
    return Etapa(**{c: numero(bruto[c]) for c in ("inicio", "duracao", "erro", "mostrado", "nao_ortogonal", "distorcao")},
                 **{c: lugar_de(bruto[c]) for c in ("mais_rapido", "mais_fundo")}, **marcas)


def historia_de(bruto: Any) -> Historia:
    h = Historia(*(tuple(numero(v) for v in bruto[c]) for c in Historia.__dataclass_fields__))
    if not len(h.tempo) == len(h.maior) == len(h.ali) == len(h.taxa) + 1:
        raise ValueError("historia")
    return h


def exigir_furo_liso(res: ResultadoCFD) -> None:
    """ErroEntrada com a carcaça exata na malha: a conta move os pontos de uma parede só, e a tira gasta-se dos dois lados e entra na seguinte."""
    if res.malha.disco_da_tira is not None:
        raise ErroEntrada("erro.cfd.recuo_com_carcaca")


def exigir_areia(p: ParedeDeProjeto) -> None:
    """ErroEntrada quando a análise de baixo não tem areia: sem ela a parede não recua, em tempo nenhum."""
    if not p.vazao > 0.0:
        raise ErroEntrada("erro.cfd.recuo_sem_areia")
