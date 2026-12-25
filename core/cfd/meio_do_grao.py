"""O QUE O GRÃO ENCONTRA em cada ponto do domínio, na malha cortada em tetraedros (core/cfd/tetraedros.py): a velocidade do fluido, a
turbulência, a aceleração do fluido e, junto da parede, a distância até ela.

LONGE DA PAREDE cada campo é linear em cada tetraedro, entre o valor do centro da célula, que é o do solver, e os dos vértices. O de um vértice é
a média dos centros em volta, cada um com o peso do inverso da distância dele.

A DISTÂNCIA ATÉ A PAREDE, y, também é linear em cada tetraedro: nos vértices ela é a distância à face da parede embaixo deles, medida na normal
dela, e na própria parede é zero ao bit. O grão bate quando o centro dele chega a y = d/2 (core/cfd/trajetoria.py). Ela só se guarda nas camadas a
que o maior grão chega, com o vão entre a parede lisa e a face plana da malha, em que não se sabe se um grão está encostado ou não.

A NORMAL É A DA PAREDE LISA. As faces da malha são planas, e a de verdade é curva: a normal de cada canto de uma face é a média das faces que se
encontram nele, menos onde há uma quina (core/cfd/quinas.py), em que cada lado fica com a sua. Numa volta de 96 faces, a da face erra o ângulo de
um choque em até 1.9°.

ABAIXO DO CENTRO DA PRIMEIRA CÉLULA a velocidade não é linear em y: vale a lei de parede de que o solver tirou a tensão ali. Com ν_w a viscosidade
turbulenta que ele pôs na face (core/cfd/contorno.py), y_c a altura do centro e y_c⁺ = C_µ^¼·√k·y_c/ν,
    U(y)/U(y_c) = L(y/y_c), o menor de (1 + ν_w/ν)·y/y_c, a subcamada viscosa com a tensão da face, e
                                       1 + ln(y/y_c)/Λ,    Λ = ln(E·y_c⁺) = κ·y_c⁺/(1 + ν_w/ν), a região logarítmica
e a parte da velocidade perpendicular à parede cai com y/y_c. A rugosidade entra por ν_w, que a traz. O que se interpola na primeira célula é a
velocidade dividida por L, que não cai a zero na parede; nos vértices dela é a média das células do mesmo lado da quina, de modo que nenhum fluido
de uma parede entra na outra. Na célula do canto entre a parede de uma perna cega e o fundo dela, vale o produto das duas leis.

O TEMPO DA TURBULÊNCIA, k/ε = 1/(C_µ·ω), cresce em linha reta com y na região logarítmica, e é ele que se interpola, a partir de zero na parede. A
energia k é a mesma da parede ao centro da primeira célula.

NUM FLUIDO QUE SE COMPRIME (core/cfd/mistura_compressivel.py) a densidade também muda de lugar: ela interpola-se como os outros campos, e a ν de cada parede é
a viscosidade dividida pela densidade da célula encostada nela.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from functools import singledispatch

import numpy as np

from core.cfd import aceleracao, secao_malha, tetraedros
from core.cfd.contorno import C_MU, K, KAPPA, OMEGA
from core.cfd.malha_bloco import FACES_DO_HEXAEDRO, Malha
from core.cfd.malha_tubo import Tubo
from core.cfd.ordem_celulas import Lugares
from core.cfd.superficie import Superficie
from core.cfd.tetraedros import CENTRO, Tetraedros
from core.dnv.avisos import ErroEntrada

# os cantos da célula do anel de fora (secao_malha.quadrilateros) em cima da parede, e os do lado de dentro deles
_NA_PAREDE, _NO_ANEL_DE_DENTRO = np.array([1, 2, 5, 6]), np.array([0, 3, 4, 7])
_DE_MONTANTE, _DE_JUSANTE = np.arange(4), np.arange(4, 8)
RENTE = 0.01                         # em partes do raio do grão: quem está a menos que isto da parede está encostado nela


@dataclass(frozen=True)
class Junto:
    """As células junto da parede, uma linha por célula e parede. As primeiras são as encostadas nela, na ordem de core/cfd/superficie.py; a
    segunda dimensão de `altura`, `normal` e `velocidade` são os oito cantos da célula e o centro dela."""

    linhas: np.ndarray               # (células, 2 ou mais): as linhas de cada célula, −1 no que sobra; a segunda, só num canto entre paredes
    face: np.ndarray                 # (linhas,): a face da parede embaixo da célula
    altura: np.ndarray               # (linhas, 9) [m]
    normal: np.ndarray               # (linhas, 9, 3): para fora do fluido
    vao: np.ndarray                  # (linhas,): o maior vão entre a parede lisa e a face plana embaixo da célula [m]
    velocidade: np.ndarray           # (faces, 9, 3): a dividida pela lei de parede [m/s]
    excesso: np.ndarray              # (faces,): 1 + ν_w/ν
    lam: np.ndarray                  # (faces,): Λ; infinito onde a parede não tem região logarítmica
    y_c: np.ndarray                  # (faces,): a altura do centro da célula, em que a lei de parede vale 1 [m]


@dataclass(frozen=True)
class Meio:
    """Cada campo é um par: nos pontos da malha e nos centros das células."""

    tetra: Tetraedros
    velocidade: tuple[np.ndarray, np.ndarray]                # [m/s]
    aceleracao: tuple[np.ndarray, np.ndarray]                # [m/s²]
    turbulencia: tuple[np.ndarray, np.ndarray] | None        # (…, 2): k [m²/s²] e k/ε [s]; None num escoamento laminar
    junto: Junto
    densidade: tuple[np.ndarray, np.ndarray] | None = None   # (…, 1) [kg/m³]; None quando ela é uma só (core/cfd/trajetoria.Fisica.rho)


def lei(razao: np.ndarray, excesso: np.ndarray, lam: np.ndarray) -> np.ndarray:
    """L(y/y_c) do docstring do módulo."""
    with np.errstate(divide="ignore", invalid="ignore"):           # na parede, e onde Λ é infinito
        logaritmo = np.maximum(1.0 + np.log(razao) / lam, 0.0)
    return np.where(np.isfinite(lam), np.minimum(excesso * razao, logaritmo), razao)


# ---- a parede --------------------------------------------------------------------------------------------------------------------------------
class _Lado:
    """A parede em volta de um tubo: as faces (n, volta) e os cantos delas, com o que as faces de um mesmo lado de cada quina têm em comum."""

    def __init__(self, tubo: Tubo, pontos: np.ndarray, normal: np.ndarray) -> None:
        self.n, self.volta = normal.shape[:2]
        self.pontos, self.normal = pontos, normal
        self.lisa = np.ones(self.n + 1, dtype=bool)            # as estações em que a parede não muda de direção de uma vez
        self.lisa[[0, -1]] = False
        self.lisa[np.isin(tubo.estacoes, tubo.parede.quinas)] = False
        self.dos_cantos = _unitaria(self.nos_cantos(normal))
        self.parede = self._cantos_do_anel(0)

    def nos_cantos(self, das_faces: np.ndarray) -> np.ndarray:
        """A soma dos valores das faces (n, volta, …) em volta de cada canto da parede: (n, volta, 4, …), nos cantos _NA_PAREDE da célula. As do
        outro lado de uma quina não entram, e onde não há face do outro lado as de cá contam em dobro."""
        em_volta = das_faces + np.roll(das_faces, 1, axis=1)               # na linha j, as faces j − 1 e j
        saida = np.empty((self.n, self.volta, 4, *das_faces.shape[2:]))
        for ponta in (0, 1):
            outras = np.roll(em_volta, 1 - 2 * ponta, axis=0)              # as da camada do outro lado da estação
            lisa = self.lisa[ponta:self.n + ponta].reshape(-1, *(1,) * (em_volta.ndim - 1))
            soma = em_volta + np.where(lisa, outras, em_volta)
            saida[:, :, 2 * ponta], saida[:, :, 2 * ponta + 1] = soma, np.roll(soma, -1, axis=1)
        return saida

    def _cantos_do_anel(self, anel: int) -> np.ndarray:
        p = self.pontos[:, anel * self.volta:(anel + 1) * self.volta]
        return np.stack([p[:-1], np.roll(p[:-1], -1, axis=1), p[1:], np.roll(p[1:], -1, axis=1)], axis=2)

    def altura(self, anel: int) -> np.ndarray:
        """A dos pontos de um anel: (n, volta, 4), nos cantos da célula em cima ou embaixo dele."""
        return ((self.parede - self._cantos_do_anel(anel)) * self.dos_cantos).sum(axis=3)

    def _passa(self, a: int, b: int) -> np.ndarray:
        """(n, volta): quanto a parede lisa passa do meio da reta entre dois cantos de cada face."""
        return ((self.dos_cantos[:, :, b] - self.dos_cantos[:, :, a]) * (self.parede[:, :, b] - self.parede[:, :, a])).sum(axis=2) / 8.0

    @property
    def barriga(self) -> np.ndarray:
        """(n, volta): quanto a parede lisa passa do meio da face plana, a média das duas diagonais dela."""
        return (self._passa(0, 3) + self._passa(1, 2)) / 2.0

    @property
    def vao(self) -> np.ndarray:
        """(n, volta): o maior vão entre a parede lisa e a face plana. É o do meio dela ou o do meio de um dos lados: onde a parede é côncava numa
        direção e convexa na outra, o maior está num lado."""
        return np.maximum(np.max([self._passa(a, b) for a, b in ((0, 1), (2, 3), (0, 2), (1, 3), (0, 3), (1, 2))], axis=0), 0.0)


def _unitaria(v: np.ndarray) -> np.ndarray:
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


@dataclass
class _Tubo:
    """O que a montagem dividem: os do tubo i."""

    tubo: Tubo
    pontos: np.ndarray               # (n + 1, da seção, 3)
    primeira: int                    # a primeira célula dele
    face: int                        # a primeira face do lado dele, na ordem da superfície
    fundo: int                       # a primeira face do fundo dele, se é uma perna cega


def _dos_tubos(malha: Malha) -> list[_Tubo]:
    volta, m = malha.secao.n_volta, malha.secao.n_celulas
    saida, celulas = [], 0
    fundo = volta * sum(tubo.n_ao_longo for tubo in malha.tubos)
    for tubo in malha.tubos:
        saida.append(_Tubo(tubo, tubo.secoes(), celulas * m, celulas * volta, fundo))
        celulas += tubo.n_ao_longo
        fundo += m if tubo.cego else 0
    return saida


def montar(malha: Malha, lugares: Lugares, parede: Superficie, velocidade: np.ndarray, turbulencia: Mapping[str, np.ndarray], nu_w: np.ndarray,
           nu: float, raio: float, raio_maximo: float) -> Meio:
    """`velocidade` e `turbulencia` (k e ω): os das células, na ordem do solver; `nu_w`: a viscosidade turbulenta em cada face da parede, na ordem
    de `parede` [m²/s]; `raio`: o do d50; `raio_maximo`: o do maior grão [m]. ErroEntrada quando ele é grande demais para o tubo."""
    return medir(malha, parede, raio_maximo).meio(lugares, velocidade, turbulencia, nu_w, nu, raio)


@singledispatch
def medir(malha: Malha, parede: Superficie, raio_maximo: float) -> Medidas:
    """As de uma malha com uma sonda estão em core/cfd/sonda/meio_sonda.py."""
    return Medidas(malha, parede, raio_maximo)


class Medidas:
    """O que não muda de um instante do escoamento para o outro: a malha em tetraedros, os pesos das médias, as paredes e as medidas das células."""

    def __init__(self, malha: Malha, parede: Superficie, raio_maximo: float) -> None:
        self.malha, self.parede = malha, parede
        self.tetra = tetraedros.da_malha(malha)
        self.pesos = _Pesos(self.tetra)
        tubos = _dos_tubos(malha)
        self.encostadas = _encostadas(malha, tubos)
        self.y_c = _altura_dos_centros(self.tetra, parede, self.encostadas)
        self.paredes = _Paredes(malha, self.tetra, tubos, parede, self.encostadas, self.y_c, raio_maximo)
        self.das_celulas = aceleracao.medir(malha)

    def meio(self, lugares: Lugares, velocidade: np.ndarray, turbulencia: Mapping[str, np.ndarray], nu_w: np.ndarray, nu: float,
             raio: float, no_tempo: np.ndarray | None = None, densidade: tuple[np.ndarray, float] | None = None) -> Meio:
        """Os argumentos são os de `montar`. `no_tempo`: ∂u/∂t em cada célula, na ordem do solver [m/s²]; None num escoamento parado. `densidade`: a de
        cada célula, na ordem do solver, e a que `nu` tem dentro [kg/m³]; None quando elas são a mesma em toda parte."""
        malha, tetra, pesos, encostadas = self.malha, self.tetra, self.pesos, self.encostadas
        por_tubo = {nome: lugares.em_ordem(malha, valores) for nome, valores in {"": velocidade, **turbulencia}.items()}
        campos = {nome: _juntos(valores) for nome, valores in por_tubo.items()}
        u = campos[""]
        nos_pontos = pesos.medios(u)
        nos_pontos[pesos.na_parede] = 0.0
        rho = None
        if densidade is not None:
            rho = _juntos(lugares.em_ordem(malha, densidade[0]))[:, None]
            nu = nu * densidade[1] / rho[encostadas, 0]                          # a de cada face da parede
        nu_w = np.maximum(nu_w, 0.0)                           # numa parede rugosa, o solver o deixa um pouco abaixo de zero na subcamada
        excesso, lam = 1.0 + nu_w / nu, np.full(len(self.parede), np.inf)
        if K in campos:
            com_lei = nu_w > 0.0
            lam[com_lei] = (KAPPA * C_MU ** 0.25 * np.sqrt(campos[K][encostadas]) * self.y_c / nu / excesso)[com_lei]
        junto = self.paredes.com(tetra, encostadas, nos_pontos, u, excesso, lam)
        acelera, acelera_na_parede = self._aceleracao(por_tubo[""], u, junto, raio)
        turbulentos = None
        if K in campos:
            dentro = np.stack([campos[K], 1.0 / (C_MU * campos[OMEGA])], axis=1)
            turbulentos = pesos.medios(dentro), dentro
            turbulentos[0][pesos.na_parede, 1] = 0.0
        if no_tempo is not None:                               # na parede o fluido está sempre parado, e ∂u/∂t é zero
            acelera = acelera + _juntos(lugares.em_ordem(malha, no_tempo))
        da_aceleracao = pesos.medios(acelera)
        da_aceleracao[pesos.na_parede] = pesos.da_parede(acelera_na_parede)[pesos.na_parede]
        return Meio(tetra, (nos_pontos, u), (da_aceleracao, acelera), turbulentos, junto, None if rho is None else (pesos.medios(rho), rho))

    def _aceleracao(self, velocidade: list[np.ndarray], u: np.ndarray, junto: Junto, raio: float) -> tuple[np.ndarray, np.ndarray]:
        """u·∇u: a das células e a que, na parede, faz a reta até o centro da célula passar pela da altura `raio`, a do centro do grão que bate."""
        no_raio = _a_um_raio(self.malha, self.tetra, self.parede, u, junto, self.encostadas, self.y_c, raio)
        a = aceleracao.calcular(self.das_celulas, self.parede, velocidade, no_raio, raio)
        das_celulas = _juntos(a.celulas)
        sobra = np.maximum(self.y_c - raio, raio)                              # com o raio perto de y_c, a reta não tem de onde sair
        return das_celulas, a.parede + (a.parede - das_celulas[self.encostadas]) * (raio / sobra)[:, None]


def _juntos(por_tubo: list[np.ndarray]) -> np.ndarray:
    return np.concatenate([x.reshape(-1, *x.shape[2:]) for x in por_tubo])


def _encostadas(malha: Malha, tubos: list[_Tubo]) -> np.ndarray:
    """A célula encostada em cada face da parede, na ordem da superfície."""
    volta, m = malha.secao.n_volta, malha.secao.n_celulas
    lados = [t.primeira + (np.arange(t.tubo.n_ao_longo)[:, None] * m + np.arange(volta)).ravel() for t in tubos]
    fundos = [t.primeira + (t.tubo.n_ao_longo - 1) * m + np.arange(m) for t in tubos if t.tubo.cego]
    return np.concatenate([*lados, *fundos])


def _altura_dos_centros(tetra: Tetraedros, parede: Superficie, celulas: np.ndarray) -> np.ndarray:
    return ((parede.centros - tetra.centros[celulas]) * parede.normais).sum(axis=1)


class _Pesos:
    """As médias dos centros das células em cada ponto da malha, e das faces da parede nos pontos dela."""

    def __init__(self, tetra: Tetraedros) -> None:
        self.n = len(tetra.pontos)
        self.tetra = tetra
        self.total = np.zeros(self.n)
        for canto in range(CENTRO):
            self.total += np.bincount(tetra.celulas[:, canto], self._um(canto), self.n)
        celula, face = np.nonzero(tetra.vizinhas <= tetraedros.PAREDE)
        self.faces = tetraedros.PAREDE - tetra.vizinhas[celula, face]                  # as da superfície, uma vez cada
        self.dos_cantos = tetra.celulas[celula[:, None], FACES_DO_HEXAEDRO[face]]
        self.na_parede = np.zeros(self.n, dtype=bool)
        self.na_parede[self.dos_cantos] = True

    def _um(self, canto: int) -> np.ndarray:
        return 1.0 / np.linalg.norm(self.tetra.pontos[self.tetra.celulas[:, canto]] - self.tetra.centros, axis=1)

    def medios(self, nas_celulas: np.ndarray) -> np.ndarray:
        saida = np.zeros((self.n, nas_celulas.shape[1]))
        for canto in range(CENTRO):
            peso, onde = self._um(canto), self.tetra.celulas[:, canto]
            for j in range(saida.shape[1]):
                saida[:, j] += np.bincount(onde, peso * nas_celulas[:, j], self.n)
        return saida / self.total[:, None]

    def da_parede(self, nas_faces: np.ndarray) -> np.ndarray:
        """A média das faces da parede em volta de cada ponto dela, com o mesmo peso; zero nos outros."""
        centros = self.tetra.pontos[self.dos_cantos].mean(axis=1)
        saida, total = np.zeros((self.n, 3)), np.zeros(self.n)
        for canto in range(4):
            onde = self.dos_cantos[:, canto]
            peso = 1.0 / np.linalg.norm(self.tetra.pontos[onde] - centros, axis=1)
            total += np.bincount(onde, peso, self.n)
            for j in range(3):
                saida[:, j] += np.bincount(onde, peso * nas_faces[self.faces, j], self.n)
        return np.divide(saida, total[:, None], out=saida, where=self.na_parede[:, None])


class _Paredes:
    """A parte de `Junto` que não muda no tempo, e as médias que ele pede da velocidade."""

    def __init__(self, malha: Malha, tetra: Tetraedros, tubos: list[_Tubo], parede: Superficie, encostadas: np.ndarray, y_c: np.ndarray,
                 raio_maximo: float) -> None:
        self.malha = malha
        volta, m = malha.secao.n_volta, malha.secao.n_celulas
        n_faces, n_lados = len(parede), volta * sum(t.tubo.n_ao_longo for t in tubos)
        self.n = n_faces
        linhas = np.full((len(tetra), 2), -1, dtype=np.int32)
        linhas[encostadas[:n_lados], 0] = np.arange(n_lados)
        linhas[encostadas[n_lados:], np.where(linhas[encostadas[n_lados:], 0] < 0, 0, 1)] = np.arange(n_lados, n_faces)
        altura, normal, vao = np.zeros((n_faces, CENTRO + 1)), np.empty((n_faces, CENTRO + 1, 3)), np.zeros(n_faces)
        altura[:, CENTRO], normal[:, CENTRO] = y_c, parede.normais
        outras: list[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = []        # as linhas das outras camadas: (célula, face, y, normal)
        self.lados: list[tuple[slice, _Lado]] = []
        self.fundos: list[slice] = []
        for t in tubos:
            n = t.tubo.n_ao_longo
            quais = slice(t.face, t.face + n * volta)
            lado = _Lado(t.tubo, t.pontos, parede.normais[quais].reshape(n, volta, 3))
            self.lados.append((quais, lado))
            nos_cantos = lado.dos_cantos.reshape(-1, 4, 3)
            altura[quais, CENTRO] += lado.barriga.ravel()
            vao[quais] = lado.vao.ravel()
            altura[quais.start:quais.stop, _NO_ANEL_DE_DENTRO] = lado.altura(1).reshape(-1, 4)
            normal[quais.start:quais.stop, _NA_PAREDE] = normal[quais.start:quais.stop, _NO_ANEL_DE_DENTRO] = nos_cantos
            outras += _dos_aneis(malha, tetra, t, lado, parede.centros[quais], raio_maximo, float(vao[quais].max()))
            if t.tubo.cego:
                quais = slice(t.fundo, t.fundo + m)
                self.fundos.append(quais)
                outras += _do_fundo(malha, tetra, t, parede, quais, (1.0 + RENTE) * raio_maximo)
                altura[quais, :4] = _ate_o_plano(tetra, encostadas[quais], parede, quais)[:, :4]
                normal[quais] = parede.normais[quais][:, None]
        # as células do canto entre o lado e o fundo de uma perna cega: a face do lado e a do fundo
        lados = np.flatnonzero(linhas[encostadas, 1] >= 0)
        lados = lados[linhas[encostadas[lados], 0] == lados]
        self.dos_dois = lados, linhas[encostadas[lados], 1].astype(np.int64)
        for celulas, faces, y, n in outras:
            linhas[celulas, np.where(linhas[celulas, 0] < 0, 0, 1)] = n_faces + np.arange(len(celulas), dtype=np.int32)
            n_faces += len(celulas)
        self.face, self.altura, self.normal = (np.concatenate([x, *(o[i] for o in outras)])
                                               for i, x in ((1, np.arange(len(parede))), (2, altura), (3, normal)))
        self.linhas, self.vao = linhas, vao[self.face]

    def com(self, tetra: Tetraedros, encostadas: np.ndarray, nos_pontos: np.ndarray, u: np.ndarray, excesso: np.ndarray, lam: np.ndarray) -> Junto:
        """`nos_pontos` e `u`: a velocidade nos pontos da malha e nas células; o resto, de cada face, é o de `Junto`."""
        dividida = np.empty((self.n, CENTRO + 1, 3))
        dividida[:, CENTRO] = u[encostadas]
        for quais, lado in self.lados:
            das_faces = u[encostadas[quais]].reshape(lado.n, lado.volta, 3)
            dividida[quais.start:quais.stop, _NA_PAREDE] = lado.nos_cantos(das_faces).reshape(-1, 4, 3) / 4.0
        for quais in self.fundos:
            dividida[quais, 4:CENTRO] = _nos_cantos_da_secao(self.malha, u[encostadas[quais]])
        self._dividir(tetra, encostadas, dividida, nos_pontos, excesso, lam)
        return Junto(self.linhas, self.face, self.altura, self.normal, self.vao, dividida, excesso, lam, self.altura[:self.n, CENTRO])

    def _dividir(self, tetra: Tetraedros, encostadas: np.ndarray, dividida: np.ndarray, nos_pontos: np.ndarray, excesso: np.ndarray,
                 lam: np.ndarray) -> None:
        """Põe em `dividida` a velocidade dos cantos que não estão na parede, dividida pela lei de parede na altura deles."""
        altura = self.altura[:self.n]
        face, canto = np.nonzero(altura[:, :CENTRO] > 0.0)
        y_c = altura[:, CENTRO]
        razao = altura[face, canto] / y_c[face]
        v, n = nos_pontos[tetra.celulas[encostadas[face], canto]], self.normal[face, canto]
        contra = (v * n).sum(axis=1, keepdims=True) * n
        dividida[face, canto] = (v - contra) / lei(razao, excesso[face], lam[face])[:, None] + contra / razao[:, None]
        # a célula do canto entre o lado e o fundo de uma perna cega tem as duas paredes, e a velocidade dela é a da linha do lado
        lados, fundo = self.dos_dois
        for canto in _DE_MONTANTE:
            dividida[lados, canto] /= lei(altura[fundo, canto] / y_c[fundo], excesso[fundo], lam[fundo])[:, None]
        dividida[np.ix_(lados, (4, 7))] = dividida[np.ix_(lados, (5, 6))]


def _dos_aneis(malha: Malha, tetra: Tetraedros, t: _Tubo, lado: _Lado, centros: np.ndarray, raio_maximo: float,
               vao: float) -> list[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]]:
    """As linhas das células dos anéis de dentro em que o centro do maior grão ainda pode estar encostado à parede em volta do tubo, ou a menos do
    maior vão, `vao`, de estar."""
    volta, m, n = malha.secao.n_volta, malha.secao.n_celulas, t.tubo.n_ao_longo
    faces, saida = np.arange(t.face, t.face + n * volta), []
    embaixo, alcance = lado.altura(1), (1.0 + RENTE) * raio_maximo + vao
    for anel in range(1, malha.secao.n_aneis):
        if alcance <= embaixo.min():
            return saida
        if anel == malha.secao.n_aneis - 1:
            break
        em_cima = lado.altura(anel + 1)
        celulas = t.primeira + (np.arange(n)[:, None] * m + anel * volta + np.arange(volta)).ravel()
        altura, normal = np.empty((n * volta, CENTRO + 1)), np.empty((n * volta, CENTRO + 1, 3))
        altura[:, _NA_PAREDE], altura[:, _NO_ANEL_DE_DENTRO] = embaixo.reshape(-1, 4), em_cima.reshape(-1, 4)
        altura[:, CENTRO] = ((centros - tetra.centros[celulas]) * lado.normal.reshape(-1, 3)).sum(axis=1) + lado.barriga.ravel()
        normal[:, _NA_PAREDE] = normal[:, _NO_ANEL_DE_DENTRO] = lado.dos_cantos.reshape(-1, 4, 3)
        normal[:, CENTRO] = lado.normal.reshape(-1, 3)
        saida.append((celulas, faces, altura, normal))
        embaixo = em_cima
    if raio_maximo <= embaixo.min():
        return saida
    raise ErroEntrada("erro.cfd.grao_grande", raio=raio_maximo * 1.0e6, altura=float(embaixo.min()) * 1.0e6)


def _ate_o_plano(tetra: Tetraedros, celulas: np.ndarray, parede: Superficie, faces: slice) -> np.ndarray:
    """A altura dos oito cantos e do centro de cada célula em cima das `faces` de um fundo: (n, 9)."""
    cantos = np.concatenate([tetra.pontos[tetra.celulas[celulas]], tetra.centros[celulas][:, None]], axis=1)
    return ((parede.centros[faces][:, None] - cantos) * parede.normais[faces][:, None]).sum(axis=2)


def _do_fundo(malha: Malha, tetra: Tetraedros, t: _Tubo, parede: Superficie, faces: slice,
              alcance: float) -> list[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]]:
    """As das camadas a menos de `alcance` do fundo de uma perna cega."""
    m, saida = malha.secao.n_celulas, []
    for camada in range(t.tubo.n_ao_longo - 2, -1, -1):
        celulas = t.primeira + camada * m + np.arange(m)
        altura = _ate_o_plano(tetra, celulas, parede, faces)
        if alcance <= altura[:, _DE_JUSANTE].min():
            break
        saida.append((celulas, np.arange(faces.start, faces.stop), altura, np.repeat(parede.normais[faces][:, None], CENTRO + 1, axis=1)))
    return saida


def _nos_cantos_da_secao(malha: Malha, nas_celulas: np.ndarray) -> np.ndarray:
    """A média das células da seção em volta de cada canto delas: (m, 4, 3)."""
    q = secao_malha.quadrilateros(malha.secao)
    soma = np.stack([np.bincount(q.ravel(), np.repeat(nas_celulas[:, j], 4)) for j in range(3)], axis=1)
    return (soma / np.bincount(q.ravel())[:, None])[q]


# ---- a aceleração do fluido --------------------------------------------------------------------------------------------------------------------
def _a_um_raio(malha: Malha, tetra: Tetraedros, parede: Superficie, u: np.ndarray, junto: Junto, encostadas: np.ndarray, y_c: np.ndarray,
               raio: float) -> np.ndarray:
    """A velocidade do fluido à altura `raio` em cima de cada face da parede: pela lei de parede até o centro da primeira célula, e daí em diante
    em linha reta entre os centros das células empilhadas em cima da face."""
    normal, razao = parede.normais, raio / y_c
    contra = (u[encostadas] * normal).sum(axis=1, keepdims=True) * normal
    saida = (u[encostadas] - contra) * lei(razao, junto.excesso, junto.lam)[:, None] + contra * razao[:, None]
    n_lados = malha.secao.n_volta * sum(tubo.n_ao_longo for tubo in malha.tubos)
    faltam = np.flatnonzero(razao > 1.0)
    embaixo, y = encostadas[faltam], y_c[faltam]
    while len(faltam):
        em_cima = embaixo + np.where(faltam < n_lados, malha.secao.n_volta, -malha.secao.n_celulas)
        y_1 = ((parede.centros[faltam] - tetra.centros[em_cima]) * normal[faltam]).sum(axis=1)
        aqui = raio <= y_1
        peso = ((raio - y) / (y_1 - y))[aqui, None]
        saida[faltam[aqui]] = (1.0 - peso) * u[embaixo[aqui]] + peso * u[em_cima[aqui]]
        faltam, embaixo, y = faltam[~aqui], em_cima[~aqui], y_1[~aqui]
    return saida
