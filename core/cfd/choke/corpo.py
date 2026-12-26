"""O CORPO DE UM CHOKE em hexaedros (core/cfd/guarnicao.py): a galeria, as janelas da gaiola, o furo dela e a boca da linha de entrada, tudo numa malha só, sem
emendas que não casem. O programa põe cada ponto; as paredes são as exatas.

AS PEÇAS
    a galeria          uma grade (θ, Z, r) entre a parede de fora da gaiola e a do corpo. Cada uma das duas tem as linhas abertas em volta das bocas dela
                       (core/cfd/choke/grades.py), e de uma à outra as linhas passam aos poucos
    cada janela        um bloco de n × n células que entra na galeria, atravessa a parede da gaiola e, se a janela está aberta, entra no furo. É forrado
                       (core/cfd/choke/construtor.py) com as camadas da parede redonda dela
    a boca da entrada  outro, da galeria à linha de entrada, com as camadas e o núcleo da seção do tubo dela
    o furo             a seção de um tubo, do fim dele à face do obturador, com as linhas da parede abertas em volta das janelas
    o obturador        as camadas da parede dele, a da face e a do lado que aparece numa janela cortada, postas no fim (core/cfd/choke/obturador.py)

O TUBO DE ENTRADA chega ao corpo com a seção dele, e o último pedaço, `Medidas.comprimento_boca`, é do corpo: ali a seção passa à da boca, de núcleo mais
largo, e a última estação fica na parede cilíndrica dele. O de saída começa na seção do fim do furo.

O FORMATO (`Formato`) são os números que decidem até onde cada bloco entra e quanto ele encolhe. Nenhum deles muda a geometria nem o número de células: mudam a
distorção das células, e o melhor não é o mesmo em todos os chokes. O programa experimenta os de FORMATOS, em ordem, e fica com o de menor não ortogonalidade
(core/cfd/choke/malha_choke.py).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace
from functools import cached_property

import numpy as np

from core.cfd import estacoes, secao_malha
from core.cfd.choke import discos, grades, linhas
from core.cfd.choke.construtor import SEM_NUMERO, Construtor, Forrado, pela_grade
from core.cfd.choke.discos import Disco
from core.cfd.choke.grades import Bloco, suave
from core.cfd.choke.linhas import Linhas, Tamanhos
from core.cfd.guarnicao import Medidas
from core.cfd.estacoes import Faixa
from core.cfd.secao_malha import Secao

CANTO_DA_JANELA = 0.8               # a distância do canto do núcleo ao eixo, em raios de dentro das camadas (core/cfd/secao_malha.CANTO)
CANTO_DA_BOCA = 0.85
ANGULO_DA_BOCA = math.radians(25.0)
CAMADAS_DA_JANELA = 0.3             # o máximo que as camadas da parede de uma janela tomam do raio dela
FUNDO_DA_JANELA = (0.38, 0.6)       # até onde o bloco dela entra na galeria: em partes da folga, sem passar de tantos raios dela
FUNDO_NO_FURO = (0.5, 0.8)          # e no furo: em raios dela, sem passar de tanto da espessura dos anéis da seção nem da altura do que está aberto
INCLINACAO_NA_GAIOLA = 0.5          # o máximo que as linhas da parede de uma janela cortada andam de lado, em partes do que andam na espessura da gaiola
ALCANCE_NO_FURO = 1.3               # até onde as linhas da parede do furo guardam a altura que têm na boca de uma janela [raios dela]
QUASE_ABERTA = (0.45, 0.85)         # a altura da borda, em raios da janela, em que a tampa do bloco dela começa e acaba de mudar de forma
LARGA_QUASE_ABERTA, ALTA_QUASE_ABERTA = 0.8, 1.2
FUNDO_DA_BOCA = (0.58, 0.19)        # até onde o da boca da entrada entra: em partes da folga, sem passar de tantos D
FINA_NA_ESPESSURA = 0.6             # a primeira célula na espessura da gaiola e na boca da entrada, em partes da das paredes: a linha ali não é perpendicular a elas


@dataclass(frozen=True)
class Formato:
    """O docstring do módulo. Os dois primeiros são de cada janela, os três seguintes da boca da entrada e o último das janelas que o obturador corta."""

    encolhe_janela: float = 0.65    # quanto o miolo do bloco se afasta da tampa dele, em partes do que o bloco entra
    alarga_janela: float = 0.9      # a largura do miolo na tampa, em partes da que tem na janela
    encolhe_boca: float = 0.6
    angulo_da_tampa: float = 15.0   # o meio ângulo do lado do núcleo na tampa [°] (core/cfd/secao_malha.MEIO_ANGULO_LADO)
    abre_a_tampa: float = 0.0       # quanto o núcleo dela vai do da boca (0) ao contorno do bloco ali (1): numa galeria estreita as camadas fecham-se em pouco fundo
    na_subida: float = 0.45         # quanto as camadas do obturador tomam da célula de fora na espessura da gaiola (core/cfd/choke/obturador.py)


@dataclass(frozen=True)
class Abertura:
    """O bloco de uma janela aberta, no furo."""

    cota: int                       # a linha em que ele começa
    altura: int | None              # quantas células de baixo para cima, numa que o obturador corta; None = o lado do quadrado
    aneis: int                      # quantos da seção do furo ele toma


@dataclass(frozen=True)
class Blocos:
    """Os tamanhos dos blocos, em células: o que decide quais células há, sem ponto nenhum."""

    secao: Secao                    # a dos dois tubos
    da_janela: Secao
    linhas: Linhas
    na_galeria: int                 # quantas camadas da galeria o bloco de uma janela toma
    na_gaiola: np.ndarray           # os r das linhas na espessura da gaiola, de fora para dentro [m]
    da_boca: int                    # quantas camadas da galeria o da entrada toma
    boca: np.ndarray                # o r do eixo da linha de entrada em cada estação do pedaço dela que é do corpo, da parede dele para fora [m]
    cotas_do_furo: np.ndarray       # [m]
    aberturas: tuple[Abertura | None, ...]      # de cada fileira; None na fechada

    @property
    def n_janela(self) -> int:
        return self.da_janela.n_lado

    @property
    def camadas_da_janela(self) -> int:
        return self.da_janela.n_aneis - 1

    @property
    def camadas_da_boca(self) -> int:
        return self.secao.n_aneis - 1

    @property
    def espessura(self) -> int:
        """As células na espessura da gaiola."""
        return len(self.na_gaiola) - 1


def dividir(m: Medidas, t: Tamanhos, secao: Secao, da_janela: Secao, feitas: Linhas) -> Blocos:
    """`feitas`: as de core/cfd/choke/linhas.tracar."""
    g, raios, a = t.crescimento, feitas.raios, m.raio_janela
    entra = min(FUNDO_DA_JANELA[0] * m.folga, FUNDO_DA_JANELA[1] * a)
    na_galeria = int(np.searchsorted(raios - m.raio_gaiola, entra))
    da_boca = int(np.searchsorted(m.raio_corpo - raios[::-1], min(FUNDO_DA_BOCA[0] * m.folga, FUNDO_DA_BOCA[1] * m.d)))
    da_boca = min(da_boca, feitas.n_fundo - na_galeria)
    dos_aneis = m.raio_furo - raios_dos_aneis(secao, m.raio_furo)
    parede = m.raio_gaiola - m.raio_furo
    fina = estacoes.tamanho_junto_da_parede(FINA_NA_ESPESSURA * t.h1, g)
    larga = 1.2 * 2.0 * linhas.QUADRADO * a / t.n_janela
    na_gaiola = m.raio_gaiola - np.array(estacoes.distribuir([Faixa(0.0, 0.0, fina), Faixa(parede, parede, fina), Faixa(0.0, parede, larga)], g, [0.0, parede]))
    boca = m.raio_corpo + np.array(estacoes.distribuir([Faixa(0.0, 0.0, fina), Faixa(0.0, m.comprimento_boca, t.tamanho)], g, [0.0, m.comprimento_boca]))
    fileiras: list[tuple[float, float, int] | None] = []
    alturas: list[int | None] = []
    fundos: list[int] = []
    for f, z in enumerate(m.fileiras):
        corda, meio = m.corda(f), linhas.QUADRADO * a
        alturas.append(None if corda is None else discos.linha_da_corda(t.n_janela, corda))
        entra = min(FUNDO_NO_FURO[0] * a, FUNDO_NO_FURO[1] * dos_aneis[-1], np.inf if corda is None else (1.0 + corda) * a)
        fundos.append(min(int(np.searchsorted(dos_aneis, entra)), secao.n_aneis - 2))
        if not m.aberta(f):
            fileiras.append(None)
        elif corda is None:
            fileiras.append((z - meio, z + meio, t.n_janela))
        else:
            baixo = a * math.sin(discos.angulos_com_corda(t.n_janela, corda)[discos.canto_de_baixo(t.n_janela)])
            fileiras.append((z + baixo, m.obturador, alturas[-1]))
    cotas, comecos = linhas.cotas_do_furo(m, t, fileiras)
    return Blocos(secao, da_janela, feitas, na_galeria, na_gaiola, da_boca, boca, cotas,
                  tuple(None if c is None else Abertura(c, h, n) for c, h, n in zip(comecos, alturas, fundos)))


def raios_dos_aneis(secao: Secao, raio: float) -> np.ndarray:
    """O r médio de cada anel da seção de um tubo de `raio`: os das camadas são círculos, e os da transição quase [m]."""
    r = np.hypot(*discos.plano(secao, raio)[:secao.n_aneis * secao.n_volta].T)
    return r.reshape(secao.n_aneis, secao.n_volta).mean(axis=1)


def na_posicao(r: np.ndarray, angulo: np.ndarray, z: np.ndarray) -> np.ndarray:
    """De (r, θ, Z) para (X, Y, Z) (core/cfd/guarnicao.py)."""
    x, y, z = np.broadcast_arrays(-r * np.cos(angulo), r * np.sin(angulo), z)
    return np.stack([x, y, z], axis=-1)


@dataclass(frozen=True)
class Vista:
    """O referencial de uma boca: a distância ao eixo da gaiola na direção dela, o lado e a altura a partir do meio dela."""

    angulo: float
    cota: float

    @cached_property
    def eixos(self) -> np.ndarray:
        c, s = math.cos(self.angulo), math.sin(self.angulo)
        return np.array([[-c, s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])

    def de(self, x: np.ndarray) -> np.ndarray:
        return (x - np.array([0.0, 0.0, self.cota])) @ self.eixos.T

    def para(self, x: np.ndarray) -> np.ndarray:
        return x @ self.eixos + np.array([0.0, 0.0, self.cota])

    def no_cilindro(self, r: np.ndarray, plano: np.ndarray) -> np.ndarray:
        """Os pontos (…, 2) do plano da boca levados na direção dela até o cilindro de raio r."""
        return self.para(np.stack([np.sqrt(r ** 2 - plano[..., 0] ** 2), plano[..., 0], plano[..., 1]], axis=-1))


class _Forro:
    """Como as camadas do forro de uma boca vão, fora do furo dela, dos pontos do bloco ao miolo encolhido: em (r, θ, Z), e não em linha reta, porque as
    camadas finas da parede de um cilindro não são planas. `raio`: o do cilindro em que a boca se abre."""

    def __init__(self, disco: Disco, raio: float) -> None:
        self.nucleo, m = disco.nucleo, disco.camadas
        aneis = np.stack([np.arcsin(disco.aneis[..., 0] / raio), disco.aneis[..., 1]], axis=-1)
        caminho = np.linalg.norm(disco.aneis - disco.aneis[:1], axis=-1) / np.linalg.norm(disco.aneis[-1] - disco.aneis[0], axis=-1)
        iguais = (np.arange(m + 1) / m)[:, None, None]
        self.caminho, self.iguais, self.raio = np.where(np.isnan(caminho), iguais, caminho), iguais, raio
        # na parede da boca os pontos são os dos anéis, que não ficam na reta da parede ao núcleo
        self.desvio = np.nan_to_num(aneis - (aneis[:1] + self.caminho[..., None] * (aneis[-1:] - aneis[:1])))

    def lugares(self, de: np.ndarray, r_dentro: float, longe: float, tampa: np.ndarray) -> np.ndarray:
        """(m + 1, n + 1, n + 1, 3), no referencial da boca. `de` (n + 1, n + 1, 3): os pontos do bloco nesta profundidade; `r_dentro`: o r do miolo encolhido;
        `longe`: a profundidade, de 0 na boca a 1 na tampa; `tampa`: o núcleo nela."""
        ate, peso = (1.0 - longe) * self.nucleo + longe * tampa, float(suave(np.array(longe)))
        f, desvio = (1.0 - peso) * self.caminho + peso * self.iguais, (1.0 - peso) * self.desvio
        r = np.hypot(de[..., 0], de[..., 1])
        angulo = np.arctan2(de[..., 1], de[..., 0])
        r_novo = r + f * (r_dentro - r)
        angulo_novo = angulo + f * (np.arcsin(ate[..., 0] / self.raio) - angulo) + desvio[..., 0]
        return np.stack([r_novo * np.cos(angulo_novo), r_novo * np.sin(angulo_novo), de[..., 2] + f * (ate[..., 1] - de[..., 2]) + desvio[..., 1]], axis=-1)


@dataclass(frozen=True)
class Cortada:
    """O bloco de uma janela que a borda do obturador corta, pelos números dos pontos."""

    vista: Vista
    linha: int                      # o q da linha que fica na borda
    fora: int                       # o d da parede de fora da gaiola; o da de dentro é `dentro`
    dentro: int
    forrado: Forrado


@dataclass(frozen=True)
class Corpo:
    """A malha do corpo, no referencial dele."""

    pontos: np.ndarray              # (p, 3) [m]
    celulas: np.ndarray             # (n, 8)
    cortadas: tuple[Cortada, ...]
    entrada: np.ndarray             # (pontos da seção,): os números da seção em que o tubo de entrada acaba, na numeração dela; o ângulo conta-se de +Y para +Z
    saida: np.ndarray               # os da seção em que o de saída começa, com o ângulo contado de −X para +Y


class _Montagem(Construtor):
    def __init__(self, m: Medidas, b: Blocos, formato: Formato) -> None:
        super().__init__()
        self.m, self.b, self.formato, n = m, b, formato, b.n_janela
        self.disco = discos.arrumar(b.da_janela, discos.plano(b.da_janela, m.raio_janela, CANTO_DA_JANELA))
        self.cortados = {f: discos.com_corda(self.disco, m.raio_janela, m.corda(f)) for f, x in enumerate(b.aberturas) if x is not None and x.altura is not None}
        self.por_fora = {f: self._na_parede_de_fora(cortado) for f, cortado in self.cortados.items()}
        p, q, _angulo = discos.contorno(n)
        self.contorno = lambda disco: disco.aneis[0, p, q]
        self.cortadas: list[Cortada] = []
        self._galeria()
        self._furo()

    def _na_parede_de_fora(self, cortado: Disco) -> Disco:
        """O disco de uma janela cortada na parede de fora da gaiola: o inteiro, se a espessura dela chega para as linhas passarem de um ao outro sem se inclinarem
        demais; se não, um do caminho, e o resto dele faz-se na galeria."""
        anda = 1.5 * float(np.abs(discos.andam(self.disco, cortado)).max()) * self.m.raio_janela      # 1.5: a maior inclinação de `suave`
        falta = max(0.0, 1.0 - INCLINACAO_NA_GAIOLA * (self.m.raio_gaiola - self.m.raio_furo) / anda)
        return discos.no_caminho(self.disco, cortado, self.m.raio_janela, falta) if falta else self.disco

    # ---- as grades -----------------------------------------------------------------------------------------------------------------------------
    def _galeria(self) -> None:
        m, b = self.m, self.b
        secao = b.secao
        angulos, cotas, self.na_gaiola = grades.da_gaiola(m, b.linhas, b.n_janela, [self.contorno(self.por_fora.get(f, self.disco)) for f in range(m.n_fileiras)])
        p, q, uniforme = discos.contorno(secao.n_lado)
        circulo = m.d / 2.0 * np.stack([np.cos(uniforme), np.sin(uniforme)], axis=1)
        no_corpo, cotas_no_corpo, self.boca = grades.do_corpo(m, b.linhas, circulo)
        r = b.linhas.raios
        peso = suave((r - m.raio_gaiola) / m.folga)
        self.galeria = self.por(na_posicao(r, angulos[..., None] + grades.voltar(no_corpo - angulos)[..., None] * peso,
                                           cotas[..., None] + (cotas_no_corpo - cotas)[..., None] * peso))
        self.fora_da_galeria = np.zeros((b.linhas.n_em_volta, b.linhas.n_alto, b.linhas.n_fundo), dtype=bool)

    def _furo(self) -> None:
        m, b = self.m, self.b
        secao, volta = b.secao, b.secao.n_volta
        plano = discos.plano(secao, m.raio_furo)
        nos_aneis = plano[:secao.n_aneis * volta].reshape(secao.n_aneis, volta, 2)
        blocos = [None if x is None else (x.cota, x.altura, self.contorno(self.cortados.get(f, self.disco))) for f, x in enumerate(b.aberturas)]
        angulos, cotas, self.no_furo = grades.do_furo(m, b.cotas_do_furo, volta, b.n_janela, blocos)
        uniforme = 2.0 * math.pi * np.arange(volta) / volta
        d_angulo, d_cota = grades.voltar(angulos - uniforme[:, None]), cotas - b.cotas_do_furo
        r, angulo = np.hypot(nos_aneis[..., 0], nos_aneis[..., 1]), np.arctan2(nos_aneis[..., 1], nos_aneis[..., 0])
        self.raios_do_furo = raios_dos_aneis(secao, m.raio_furo)
        # o deslocamento das linhas da parede some para dentro: em volta, na borda do núcleo; em altura, antes, e o bloco de uma janela chega ao fundo dele quase reto
        ate_o_nucleo = m.raio_furo - r[-1:]
        em_volta, em_altura = (1.0 - suave((m.raio_furo - r) / alcance) for alcance in (ate_o_nucleo, np.minimum(ate_o_nucleo, ALCANCE_NO_FURO * m.raio_janela)))
        x = np.empty((len(b.cotas_do_furo), secao.n_pontos, 3))
        x[:, :secao.n_aneis * volta] = na_posicao(r, angulo + em_volta * d_angulo.T[:, None],
                                                  b.cotas_do_furo[:, None, None] + em_altura * d_cota.T[:, None]).reshape(len(x), -1, 3)
        dentro = plano[secao.n_aneis * volta:]
        x[:, secao.n_aneis * volta:] = na_posicao(np.hypot(*dentro.T), np.arctan2(dentro[:, 1], dentro[:, 0]), b.cotas_do_furo[:, None])
        self.secoes_do_furo = self.por(x)
        self.fora_do_furo = np.zeros((len(x) - 1, secao.n_aneis - 1, volta), dtype=bool)

    # ---- as janelas -----------------------------------------------------------------------------------------------------------------------------
    def janela(self, fileira: int, qual: int) -> None:
        m, b, n = self.m, self.b, self.b.n_janela
        bloco = self.na_gaiola[fileira * m.n_janelas + qual]
        no_furo, aneis_dela = self._no_furo(fileira, qual), b.aberturas[fileira].aneis if b.aberturas[fileira] else 0
        vista, r_furo, r_fora = Vista(bloco.angulo, bloco.cota), m.raio_furo, m.raio_gaiola
        entra, fundo = b.na_galeria, b.na_galeria + b.espessura                        # as profundidades da parede de fora da gaiola e da de dentro
        o = np.full((n + 1, n + 1, fundo + 1 + aneis_dela), SEM_NUMERO, dtype=np.int64)
        em_volta = (bloco.i + np.arange(n + 1)) % b.linhas.n_em_volta
        o[:, :, :entra + 1] = self.galeria[np.ix_(em_volta, bloco.k + np.arange(n + 1), np.arange(entra, -1, -1))]
        por_fora, disco = self.por_fora.get(fileira, self.disco), self.cortados.get(fileira, self.disco)
        # na espessura da gaiola, do disco inteiro ao cortado
        peso = suave((r_fora - b.na_gaiola) / (r_fora - r_furo))
        na_gaiola = vista.no_cilindro(b.na_gaiola, discos.entre_discos(por_fora, disco, m.raio_janela, peso))        # (m + 1, n + 1, n + 1, espessura + 1, 3)
        o[:, :, entra + 1:fundo] = self.por(na_gaiola[0, :, :, 1:-1])
        tem = np.zeros(tuple(x - 1 for x in o.shape), dtype=bool)
        tem[:, :, :fundo] = True
        if no_furo is None:
            o[:, :, fundo] = self.por(na_gaiola[0, :, :, -1])
        else:
            alto = no_furo.alto
            onde = np.ix_(no_furo.k + np.arange(alto + 1), np.arange(aneis_dela + 1), (no_furo.i + np.arange(n + 1)) % b.secao.n_volta)
            aneis = self.secoes_do_furo[:, :b.secao.n_aneis * b.secao.n_volta].reshape(-1, b.secao.n_aneis, b.secao.n_volta)
            o[:, :alto + 1, fundo:] = aneis[onde].transpose(2, 0, 1)
            if alto < n:
                o[:, alto + 1:, fundo] = self.por(na_gaiola[0, :, alto + 1:, -1])
            tem[:, :alto, fundo:] = True
            self.fora_do_furo[np.ix_(np.arange(no_furo.k, no_furo.k + alto), np.arange(aneis_dela), onde[2].ravel()[:-1])] = True
        self.fora_da_galeria[np.ix_(em_volta[:-1], np.arange(bloco.k, bloco.k + n), np.arange(entra))] = True
        lugares = np.empty((b.camadas_da_janela + 1, *o.shape, 3))
        lugares[:, :, :, entra:fundo + 1] = na_gaiola
        pontos = vista.de(self.pontos[o])
        tampa, encolhe = self.formato.alarga_janela, 1.0 - self.formato.encolhe_janela
        r = b.linhas.raios[entra:0:-1]
        self._fora_da_boca(lugares, range(entra), _Forro(por_fora, r_fora), pontos, r_fora + (r - r_fora) * encolhe, (r - r_fora) / (r[0] - r_fora),
                           tampa * por_fora.nucleo, vista)
        if no_furo is not None:
            r = self.raios_do_furo[1:aneis_dela + 1]
            self._fora_da_boca(lugares, range(fundo + 1, o.shape[2]), _Forro(disco, r_furo), pontos, r_furo + (r - r_furo) * encolhe, (r_furo - r) / (r_furo - r[-1]),
                               self._tampa_no_furo(disco, m.corda(fileira)), vista)
        forrado = self.forrar(o, tem, (True, no_furo is not None), lugares)
        if no_furo is not None and no_furo.altura is not None:
            self.cortadas.append(Cortada(vista, no_furo.altura, entra, fundo, forrado))

    def _tampa_no_furo(self, disco: Disco, corda: float | None) -> np.ndarray:
        """O núcleo na tampa do bloco. Numa janela cortada a altura conta-se da borda, que não sai do lugar; numa quase aberta a tampa é mais estreita e mais alta."""
        if corda is None:
            return self.formato.alarga_janela * disco.nucleo
        quase = float(suave(np.array((corda - QUASE_ABERTA[0]) / (QUASE_ABERTA[1] - QUASE_ABERTA[0]))))
        borda = np.array([0.0, corda * self.m.raio_janela])
        larga, alta = self.formato.alarga_janela + (LARGA_QUASE_ABERTA - self.formato.alarga_janela) * quase, 1.0 + (ALTA_QUASE_ABERTA - 1.0) * quase
        return borda + (disco.nucleo - borda) * np.array([larga, alta])

    def _no_furo(self, fileira: int, qual: int) -> Bloco | None:
        abertas = [f for f, x in enumerate(self.b.aberturas) if x is not None]
        return self.no_furo[abertas.index(fileira) * self.m.n_janelas + qual] if fileira in abertas else None

    @staticmethod
    def _fora_da_boca(lugares: np.ndarray, quais: range, forro: _Forro, pontos: np.ndarray, r_dentro: np.ndarray, longe: np.ndarray,
                      tampa: np.ndarray, vista: Vista) -> None:
        for d, dentro, x in zip(quais, r_dentro, longe):
            lugares[:, :, :, d] = vista.para(forro.lugares(pontos[:, :, d], float(dentro), float(x), tampa))

    # ---- a boca da entrada ------------------------------------------------------------------------------------------------------------------------
    def entrada(self) -> tuple[np.ndarray, tuple[np.ndarray, np.ndarray]]:
        """(os números da seção em que o tubo de entrada acaba; os pontos do contorno da boca na galeria, e os mesmos no tubo)."""
        m, b = self.m, self.b
        secao, n, r_corpo, vista = b.secao, b.secao.n_lado, m.raio_corpo, Vista(0.0, 0.0)
        do_tubo, da_boca = discos.plano(secao, m.d / 2.0), discos.plano(secao, m.d / 2.0, CANTO_DA_BOCA, ANGULO_DA_BOCA)
        tampa = discos.arrumar(secao, discos.plano(secao, m.d / 2.0, CANTO_DA_BOCA, math.radians(self.formato.angulo_da_tampa))).nucleo
        disco = discos.arrumar(secao, da_boca)
        estacoes_dela = []
        for r in b.boca:
            perto = 1.0 - (r - r_corpo) / m.comprimento_boca                                  # 1 na parede do corpo, 0 onde o tubo começa
            plano = do_tubo + float(suave(np.array(perto))) * (da_boca - do_tubo)
            fora = r - perto * (r_corpo - np.sqrt(r_corpo ** 2 - plano[:, 0] ** 2))
            estacoes_dela.append(vista.para(np.column_stack([fora, plano])))
        no_tubo = self.por(np.array(estacoes_dela))
        q = secao_malha.quadrilateros(secao)
        for k in range(len(no_tubo) - 1):
            self.entre(no_tubo[k + 1][q], no_tubo[k][q])
        # o bloco que entra na galeria
        p, qq, _angulo = discos.contorno(n)
        em_volta = (self.boca.i + np.arange(n + 1)) % b.linhas.n_em_volta
        cotas, fundos = self.boca.k + np.arange(n + 1), np.arange(b.linhas.n_fundo, b.linhas.n_fundo - b.da_boca - 1, -1)
        o = self.galeria[np.ix_(em_volta, cotas, fundos)].copy()
        self.pontos[o[p, qq, 0]] = self.pontos[no_tubo[0][:secao.n_volta]]              # o contorno da boca é um só, ao bit
        r = b.linhas.raios[fundos]
        lugares, no_fundo = np.zeros((secao.n_aneis, *o.shape, 3)), vista.de(self.pontos[o[:, :, -1]])
        de_lado = r_corpo * no_fundo[..., 1] / np.hypot(no_fundo[..., 0], no_fundo[..., 1])
        tampa = tampa + self.formato.abre_a_tampa * (np.stack([de_lado, no_fundo[..., 2]], axis=-1) - tampa)
        self._fora_da_boca(lugares, range(1, len(r)), _Forro(disco, r_corpo), vista.de(self.pontos[o]), r_corpo - (r_corpo - r[1:]) * (1.0 - self.formato.encolhe_boca),
                           (r_corpo - r[1:]) / (r_corpo - r[-1]), tampa, vista)
        dadas = np.broadcast_to(no_tubo[0][secao_malha.pontos_do_nucleo(secao)], (secao.n_aneis, n + 1, n + 1)).copy()
        dadas[:, p, qq] = no_tubo[0][:secao.n_aneis * secao.n_volta].reshape(secao.n_aneis, secao.n_volta)
        self.forrar(o, np.ones(tuple(x - 1 for x in o.shape), dtype=bool), (False, True), lugares, dadas)
        self.fora_da_galeria[np.ix_(em_volta[:-1], cotas[:-1], fundos[1:])] = True
        return no_tubo[-1], (o[p, qq, 0], no_tubo[0][:secao.n_volta])

    # ---- o que sobra --------------------------------------------------------------------------------------------------------------------------------
    def resto(self) -> None:
        """As células da galeria e as do furo que não são de bloco nenhum."""
        self.celulas(pela_grade(np.concatenate([self.galeria, self.galeria[:1]]))[~self.fora_da_galeria])
        q = secao_malha.quadrilateros(self.b.secao)
        for k, fora in enumerate(self.fora_do_furo):
            fica = np.ones(len(q), dtype=bool)
            fica[:fora.size] = ~fora.ravel()
            self.entre(self.secoes_do_furo[k][q[fica]], self.secoes_do_furo[k + 1][q[fica]])


def montar(m: Medidas, b: Blocos, formato: Formato) -> Corpo:
    """O corpo sem as camadas da parede do obturador, que core/cfd/choke/obturador.py põe depois."""
    x = _Montagem(m, b, formato)
    for fileira in range(m.n_fileiras):
        for qual in range(m.n_janelas):
            x.janela(fileira, qual)
    da_entrada, trocas = x.entrada()
    x.resto()
    celulas, pontos = x.terminar(trocas), x.pontos
    usados = np.zeros(len(pontos), dtype=bool)
    usados[celulas] = True
    # um lugar a mais no fim: o número SEM_NUMERO continua a ser ele mesmo
    novo = np.append(np.where(usados, np.cumsum(usados) - 1, SEM_NUMERO), SEM_NUMERO)
    cortadas = tuple(replace(c, forrado=Forrado(novo[c.forrado.miolo], novo[c.forrado.camadas])) for c in x.cortadas)
    return Corpo(pontos[usados], novo[celulas], cortadas, novo[da_entrada], novo[x.secoes_do_furo[0]])
