"""O RESULTADO da areia: dos choques à erosão em toda a parede, os números que se guardam e o que eles não garantem.

A MEDIDA não lança areia: com os choques guardados, outro material, outro agente ou outro disco dão outra erosão em segundos. Só o que muda os
choques (o escoamento, a areia, o ricochete) pede outros grãos; daí as duas impressões digitais, a dos choques (core/cfd/lancamento.py) e a
da medida.

OS AVISOS dizem o que a referência de cálculo manda conferir antes de se acreditar num mapa de erosão (C.6, C.8 e C.10):
  - partículas ainda dentro do domínio no fim da rodada: os choques que elas ainda dariam não estão na conta;
  - o pico que ainda não assentou (core/cfd/estudo_particulas.py);
  - no modelo constante, uma restituição fora do que a referência de cálculo recomenda (C.8);
  - a areia que chega ao alvo pelo fundo do tubo (core/cfd/areia_no_fundo.py): o que ela gasta depende de quanto o ricochete a levanta, e a que
    escorrega sem bater não conta. Ele sai também quando não há pico nenhum: pode ser essa a causa;
  - o pico feito em mais da metade por partículas que já tinham batido no alvo: ele depende do ricochete, e raspar não é impacto (C.10). O de cima
    já diz isso, e os dois não saem juntos;
  - num escoamento no tempo, o pico que muda com o pedaço dele em que os grãos andaram (core/cfd/erro_da_janela.py);
  - o pico fora da parede-alvo, onde a malha é grossa; numa carcaça exata ela é a mesma no corte inteiro, e o aviso diz o que conta só o alvo;
  - areia demais para o fluido: a conta não tem os choques entre os grãos, que baixam o pico (CARGA_MAXIMA);
  - o escoamento por baixo que não chegou ao fim.
O estudo de malha, que ela diz ser indispensável (C.3), é uma conta à parte (core/cfd/estudo_malha.py), com o aviso dela; e a primeira célula da
ordem de grandeza do grão (C.6) já se avisa quando a malha se desenha, antes de qualquer simulação (core/cfd/camada_limite.py).
"""
from __future__ import annotations

import hashlib
import zipfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np

from core.cfd import (areia_no_fundo, digital, disco_erosao, erosao_impacto, erosao_na_ponta, erosao_por_parte, erro_da_janela, estudo_particulas, faces_parede,
                      lancamento, pontos_erosao)
from core.cfd.areia_no_fundo import NoFundo
from core.cfd.carcaca import disco_do_duto
from core.cfd.carcaca.disco_do_duto import DiscoDoDuto, NoDuto
from core.cfd.carcaca.linha import PARTES as PARTES_DA_TIRA
from core.cfd.caso_areia import E_NORMAL_REFERENCIA, E_PARALELA_REFERENCIA, CasoAreia
from core.cfd.dicionario import ErroFormato
from core.cfd.dominio import ResultadoCFD
from core.cfd.erosao_na_ponta import NaPonta
from core.cfd.erosao_por_parte import NaParte
from core.cfd.estudo_particulas import Amostra
from core.cfd.impactos import Levados
from core.cfd.pontos_erosao import PontoErosao, inteiro, numero
from core.cfd.ricochete import CONSTANTE
from core.cfd.superficie import Superficie
from core.dnv import agentes, areia, executor
from core.dnv.avisos import Aviso
from core.dnv.caso import Caso
from core.dnv.componentes import saidas

VERSAO = 1                     # sobe quando os mesmos choques passam a dar outra medida
DENTRO_MAXIMO = 1.0e-3         # a parte das partículas que pode ficar dentro do domínio sem aviso (execucao/simular_areia.py)
PRIMEIROS_MINIMO = 0.5
FUNDO_MAXIMO = 0.5             # a parte das partículas que pode chegar ao alvo pelo fundo do tubo sem aviso
CARGA_MAXIMA = 0.1             # kg de areia por kg de fluido. Num cotovelo, os choques entre os grãos não mudam o pico com 0.013 e o baixam cerca
                               # de 23 % com 0.25 (Duarte, 2015, dissertação, Universidade Federal de Uberlândia)


@dataclass(frozen=True)
class NumerosDaErosao:
    """O que se grava no registro da erosão (core/cfd/erosao_disco.py)."""

    lancadas: int
    dentro: int                              # as que não tinham saído no fim das rodadas
    impactos: int                            # em toda a parede
    media_alvo: float                        # E_L,m na área da parede-alvo [m/kg]
    fundo: NoFundo
    pontos: tuple[PontoErosao, ...]          # do maior para o menor; vazio quando nada tirou parede
    estudo: tuple[Amostra, ...]              # da menor parte das partículas para todas
    janela: float | None = None              # o erro do pico pelo pedaço do escoamento no tempo (core/cfd/erro_da_janela.py); None com o permanente
    ponta: NaPonta | None = None             # a média na ponta de uma sonda; None numa malha sem uma
    partes: tuple[NaParte, ...] = ()         # as de um choke, ou as de uma tira da carcaça; vazio nas outras malhas
    no_duto: NoDuto | None = None            # com a carcaça exata, a maior num disco do tamanho do duto; None nas outras malhas

    def para_dict(self) -> dict[str, Any]:
        tudo = {**asdict(self), "pontos": [p.para_dict() for p in self.pontos], "estudo": [a.para_dict() for a in self.estudo],
                "partes": [p.para_dict() for p in self.partes] or None}
        return {campo: valor for campo, valor in tudo.items() if valor is not None}       # como o registro de antes de haver o que falta

    @property
    def pico(self) -> PontoErosao | None:
        return self.pontos[0] if self.pontos else None

    @property
    def erro_do_pico(self) -> float | None:
        """Num escoamento no tempo, o maior dos dois: o dos grãos e o do pedaço dele em que andaram (core/cfd/erro_da_janela.py)."""
        return None if self.pico is None else max(self.pico.erro, self.janela or 0.0)


@dataclass(frozen=True)
class MapaErosao:
    """Um valor por face da parede, na ordem de core/cfd/superficie.Superficie."""

    no_disco: np.ndarray                     # E_L,m no disco em volta do centro dela [m/kg]
    na_face: np.ndarray                      # E_L,m só dos choques nela [m/kg]
    choques: np.ndarray                      # quantos no disco


def impressao(res: ResultadoCFD) -> str:
    """A da medida: o que entra na conta depois dos choques."""
    r = erosao_impacto.resposta(res.caso)
    discos = (disco_d(res),) if res.malha is None or res.malha.disco_da_tira is None else (disco_d(res), res.entradas.areia.disco_d)
    tudo = (VERSAO, r.k, r.n, r.rho_t, r.ductilidade.value, *discos)
    return digital.selar(hashlib.sha256(repr(tudo).encode("ascii")).hexdigest(), tudo)


def disco_d(res: ResultadoCFD) -> float:
    """O diâmetro do disco em que a erosão se mede [D]. Numa carcaça exata ele é o da tira (core/cfd/caso_carcaca.py)."""
    da_tira = None if res.malha is None else res.malha.disco_da_tira
    if da_tira is None:
        return res.entradas.areia.disco_d
    pedido = res.entradas.carcaca.disco_mm
    return (da_tira if pedido is None else pedido * 1.0e-3) / res.caso.d


def raio_do_disco(res: ResultadoCFD) -> float:
    return disco_d(res) * res.caso.d / 2.0


def medir(res: ResultadoCFD, superficie: Superficie, area: np.ndarray, levados: Levados, lancadas: int, dentro: int, intervalos: int | None = None,
          duto: DiscoDoDuto | None = None) -> tuple[NumerosDaErosao, MapaErosao]:
    """`area`: a de disco_erosao.areas para todas as faces, a mesma para qualquer rodada, como o disco `duto` de uma carcaça
    (core/cfd/carcaca/disco_do_duto.py); `intervalos`: os da janela do escoamento no tempo."""
    raio, faces, i = raio_do_disco(res), np.arange(len(superficie)), levados.choques
    w = erosao_impacto.calcular(i, erosao_impacto.resposta(res.caso), lancadas)
    medida = disco_erosao.medir(superficie.centros, faces, area, raio, i.posicao, w)
    repetido = i.vezes_antes(superficie.no_alvo) > 0
    pontos = tuple(pontos_erosao.descrever(superficie, medida, area, raio, linha, i, w, repetido, lancadas)
                   for linha in pontos_erosao.achar(superficie, medida, pontos_erosao.SEPARACAO_D * res.caso.d))
    no_alvo = superficie.no_alvo
    media = float(w[no_alvo[i.face]].sum() / superficie.areas[no_alvo].sum())
    # até o alvo o tubo tem o diâmetro da entrada, e o fluido, a velocidade dali: uma redução só cabe no último nó de uma rota (core/geometria/rota.py)
    fundo = areia_no_fundo.medir(res.malha, lancamento.peso(res), res.fluido.u, levados.chegadas, lancadas)
    janela = None
    if intervalos is not None and pontos:
        no_pico = np.linalg.norm(i.posicao - np.array(pontos[0].lugar), axis=1) <= raio
        janela = erro_da_janela.medir(i.particula[no_pico], w[no_pico], intervalos)
    numeros = NumerosDaErosao(lancadas, dentro, len(i), media, fundo, pontos,
                              estudo_particulas.estudar(i, w, superficie, area, raio, lancadas), janela,
                              erosao_na_ponta.medir(superficie, i, w, lancadas), erosao_por_parte.medir(superficie, medida.erosao, i, w),
                              disco_do_duto.medir(duto, i, w, lancadas))
    return numeros, MapaErosao(medida.erosao, erosao_impacto.por_face(i, w, superficie), medida.choques)


def de_dict(bruto: Any) -> NumerosDaErosao:
    """O caminho de volta do registro; ValueError quando ele não está inteiro."""
    try:
        lido = dict(bruto)
        janela, ponta, no_duto = lido.pop("janela", None), lido.pop("ponta", None), lido.pop("no_duto", None)
        return NumerosDaErosao(*(inteiro(lido.pop(nome)) for nome in ("lancadas", "dentro", "impactos")), numero(lido.pop("media_alvo")),
                               areia_no_fundo.de_dict(lido.pop("fundo")),
                               tuple(pontos_erosao.de_dict(p) for p in lido.pop("pontos")),
                               tuple(estudo_particulas.de_dict(a) for a in lido.pop("estudo")), None if janela is None else numero(janela),
                               None if ponta is None else erosao_na_ponta.de_dict(ponta),
                               tuple(erosao_por_parte.de_dict(p) for p in lido.pop("partes", ())),
                               None if no_duto is None else disco_do_duto.de_dict(no_duto), **lido)
    except (TypeError, KeyError, AttributeError) as erro:
        raise ValueError(f"erosao: {erro}") from None


# ---- as saídas de sempre -----------------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Perda:
    mm_ton: float
    mm_ano: float | None                     # None sem a vazão de areia
    mm: float | None                         # None sem a massa total


def _vazoes(caso: Caso) -> tuple[float, float]:
    """A da areia e a do fluido [kg/s], as da análise de erosão que está por baixo."""
    esc = executor.escoamento(caso)
    rho_p = executor.densidade_particula(caso, agentes.agente(caso.agente))
    return areia.vazao_areia(caso.unidade_areia, caso.carga_areia, rho_p=rho_p, rho_m=esc.rho_m, q_m=esc.q_m), esc.rho_m * esc.q_m


def vazao_de_areia(caso: Caso) -> float:
    """[kg/s]"""
    return _vazoes(caso)[0]


def perda(e_lm: float, caso: Caso) -> Perda:
    """De E_L,m [m/kg] às três saídas do programa, com a areia da análise de erosão que está por baixo (core/dnv/componentes/saidas.py)."""
    return Perda(saidas.mm_por_ton(e_lm), saidas.mm_por_ano(e_lm, vazao_de_areia(caso)), saidas.mm_acumulado(e_lm, caso.massa_total_ton))


def carga(caso: Caso) -> float:
    """Quantos kg de areia vão com cada kg de fluido."""
    de_areia, de_fluido = _vazoes(caso)
    return de_areia / de_fluido


# ---- os avisos ------------------------------------------------------------------------------------------------------------------------
def avisos(n: NumerosDaErosao, a: CasoAreia, escoamento_inteiro: bool, areia_no_fluido: float) -> list[Aviso]:
    """`escoamento_inteiro`: se ele convergiu; `areia_no_fluido`: a de `carga`."""
    saida = []
    if not escoamento_inteiro:
        saida.append(Aviso("aviso.cfd.areia_escoamento", {}))
    if n.dentro > DENTRO_MAXIMO * n.lancadas:
        saida.append(Aviso("aviso.cfd.areia_dentro", {"n": n.dentro, "parte": 100.0 * n.dentro / n.lancadas}))
    if n.pico is not None and not estudo_particulas.assentou(n.estudo, a.erro_pct):
        saida.append(Aviso("aviso.cfd.areia_nao_assentou", {"erro": 100.0 * n.pico.erro, "maximo": a.erro_pct, "n": n.lancadas}))
    if a.ricochete == CONSTANTE and not (E_NORMAL_REFERENCIA[0] <= a.e_normal <= E_NORMAL_REFERENCIA[1]
                                         and a.e_paralela == E_PARALELA_REFERENCIA):
        saida.append(Aviso("aviso.cfd.restituicao", {"normal": a.e_normal, "paralela": a.e_paralela, "de": E_NORMAL_REFERENCIA[0],
                                                     "ate": E_NORMAL_REFERENCIA[1], "referencia": E_PARALELA_REFERENCIA}))
    if n.fundo.parte > FUNDO_MAXIMO:
        saida.append(Aviso("aviso.cfd.areia_no_fundo", {"parte": 100.0 * n.fundo.parte, "v": n.fundo.velocidade, "u": n.fundo.do_fluido}))
    if n.pico is not None:
        if n.fundo.parte <= FUNDO_MAXIMO and n.pico.primeiros < PRIMEIROS_MINIMO:
            saida.append(Aviso("aviso.cfd.ricochetes", {"parte": 100.0 * (1.0 - n.pico.primeiros)}))
        if n.janela is not None and erro_da_janela.curta(n.janela, n.pico.erro, a.erro_pct / 100.0):
            saida.append(Aviso("aviso.cfd.janela_curta", {"erro": 100.0 * erro_da_janela.do_escoamento(n.janela, n.pico.erro),
                                                          "maximo": a.erro_pct}))
        if not n.pico.no_alvo:
            saida.append(Aviso("aviso.cfd.pico_fora_na_tira" if n.pico.parte in PARTES_DA_TIRA else "aviso.cfd.pico_fora", {"s": n.pico.s}))
        if areia_no_fluido > CARGA_MAXIMA:
            saida.append(Aviso("aviso.cfd.areia_carga", {"parte": 100.0 * areia_no_fluido}))
    return saida


# ---- o mapa no disco -------------------------------------------------------------------------------------------------------------------
def gravar(arquivo: Path, mapa: MapaErosao) -> None:
    with arquivo.open("wb") as saida:
        np.savez(saida, **{campo: getattr(mapa, campo) for campo in MapaErosao.__dataclass_fields__})


def ler(arquivo: Path, faces: int) -> MapaErosao:
    """`faces`: quantas a parede tem. OSError ou ErroFormato quando ele não está lá, não se lê ou é de outra malha."""
    try:
        with np.load(arquivo, allow_pickle=False) as lido:
            mapa = MapaErosao(*(lido[campo] for campo in MapaErosao.__dataclass_fields__))
    except (KeyError, ValueError, EOFError, zipfile.BadZipFile) as erro:
        raise ErroFormato(f"{arquivo.name}: {erro}") from None
    if any(getattr(mapa, campo).shape != (faces,) for campo in MapaErosao.__dataclass_fields__):
        raise ErroFormato(f"{arquivo.name}: outra malha")
    return mapa


@dataclass(frozen=True)
class AoLongo:
    """Por célula ao longo da linha de centro, da entrada à saída, sem as pernas cegas. Os dois saem do mesmo mapa, o da média no disco: a média
    em volta das perdas de cada face, num anel mais estreito que o disco, passaria do maior onde a erosão se junta numa linha fina. São os da parede do
    tubo: a haste de uma sonda não entra. nan no corpo de um choke, que não é um tubo."""

    s: np.ndarray                            # [m]
    maior: np.ndarray                        # o maior valor em volta do tubo [m/kg]
    media: np.ndarray                        # a média em volta, na área [m/kg]


def ao_longo(superficie: Superficie, mapa: MapaErosao) -> AoLongo:
    malha = superficie.malha
    no_disco, areas = (faces_parede.em_volta(malha, superficie.na_parede(v)) for v in (mapa.no_disco, superficie.areas))
    # nan: uma face que não existe, ao lado de uma sonda; no corpo de um choke, todas as de uma célula
    maior, media = (np.full(sum(map(len, no_disco)), np.nan) for _ in range(2))
    onde = 0
    for v, a in zip(no_disco, areas):
        ha = np.flatnonzero(~np.isnan(a).all(axis=1))
        maior[onde + ha] = np.nanmax(v[ha], axis=1)
        media[onde + ha] = np.nansum(v[ha] * a[ha], axis=1) / np.nansum(a[ha], axis=1)
        onde += len(v)
    return AoLongo(faces_parede.s_das_celulas(malha), maior, media)
