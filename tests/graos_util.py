"""O que as réguas dos grãos dividem: um escoamento de que se sabe a velocidade em toda altura, posto nas células de uma malha, e o que o
programa acha dele num ponto qualquer (core/cfd/meio_do_grao.py, core/cfd/trajetoria.py)."""
from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import replace
from typing import NamedTuple

import numpy as np

from core.cfd import meio_do_grao, ordem_celulas, superficie, tetraedros
from core.cfd.contorno import K, OMEGA
from core.cfd.injecao_areia import Graos
from core.cfd.malha_bloco import Malha
from core.cfd.meio_do_grao import Meio
from core.cfd.ricochete import CONSTANTE
from core.cfd.trajetoria import Caminhada, Fisica

C_MU, KAPPA, E = 0.09, 0.41, 9.8
NU, U_TAU = 5.0e-7, 1.1
# um grão da densidade do quartzo em água, sem peso nem turbulência
FISICA = Fisica(rho=1000.0, mu=1000.0 * NU, rho_p=2650.0, peso=(0.0, 0.0, 0.0), turbulencia=False, courant=0.3, modelo=CONSTANTE,
                constantes=(1.0, 1.0), aspereza=0.0, u=10.0, idade_maxima=100.0, chegada=(0, 0))


def log(e_linha: float = E) -> Callable[[np.ndarray], np.ndarray]:
    """A lei logarítmica de uma parede lisa, ou rugosa com o E menor."""
    return lambda y: U_TAU / KAPPA * np.log(e_linha * y * U_TAU / NU)


def nu_w(e_linha: float = E) -> Callable[[np.ndarray], np.ndarray]:
    """A viscosidade turbulenta que o solver põe na face: a que dá a tensão da lei logarítmica com a diferença até o centro da célula."""
    def da_face(y_c: np.ndarray) -> np.ndarray:
        y_mais = y_c * U_TAU / NU
        return NU * (y_mais * KAPPA / np.log(e_linha * y_mais) - 1.0)
    return da_face


class Escoamento:
    """A velocidade de cada célula dos anéis é a da altura do centro dela em cima da face da coluna, na direção do tubo ao longo da parede; no
    núcleo, `no_eixo` vezes a direção do tubo. Tudo na ordem do programa: os tubos, as camadas, a seção."""

    def __init__(self, malha: Malha, lei: Callable[[np.ndarray], np.ndarray], no_eixo: float = 7.0,
                 da_face: Callable[[np.ndarray], np.ndarray] | None = None, k: float | None = U_TAU ** 2 / math.sqrt(C_MU)) -> None:
        self.malha, self.lugares, self.parede = malha, ordem_celulas.lugares(malha), superficie.da_malha(malha)
        self.tetra = tetraedros.da_malha(malha)
        volta, m, aneis = malha.secao.n_volta, malha.secao.n_celulas, malha.secao.n_aneis - 1
        self.velocidade = np.empty((len(self.tetra), 3))
        self.altura = np.full(len(self.tetra), np.nan)                   # a do centro, em cima da face plana dela
        i, primeira = 0, 0
        for tubo in malha.tubos:
            n = tubo.n_ao_longo
            quais = slice(primeira, primeira + n * m)
            meio = (tubo.estacoes[1:] + tubo.estacoes[:-1]) / 2.0
            t = tubo.varredura.triedros(meio)[:, 1]
            u = np.repeat(no_eixo * t[:, None], m, axis=1)
            y = np.full((n, m), np.nan)
            centros = self.tetra.centros[quais].reshape(n, m, 3)[:, :aneis * volta].reshape(n, aneis, volta, 3)
            face, normal = (x[i:i + n * volta].reshape(n, 1, volta, 3) for x in (self.parede.centros, self.parede.normais))
            i, primeira = i + n * volta, primeira + n * m
            y[:, :aneis * volta] = ((face - centros) * normal).sum(axis=3).reshape(n, -1)
            ao_longo = t[:, None, None] - (t[:, None, None] * normal).sum(axis=3, keepdims=True) * normal
            ao_longo = ao_longo / np.linalg.norm(ao_longo, axis=3, keepdims=True)
            u[:, :aneis * volta] = (lei(y[:, :aneis * volta]).reshape(n, aneis, volta, 1) * ao_longo).reshape(n, -1, 3)
            self.velocidade[quais], self.altura[quais] = u.reshape(-1, 3), y.ravel()
        self.nu_w = np.zeros(len(self.parede))
        encostadas = np.isin(np.arange(len(self.tetra)) % m, np.arange(volta))
        if da_face is not None:                                          # nos fundos fica zero: ali não há lei
            self.nu_w[:i] = da_face(self.altura[encostadas])
        self.turbulencia: dict[str, np.ndarray] = {}
        if k is not None:
            omega = np.where(np.isnan(self.altura), 1.0e3, U_TAU / (math.sqrt(C_MU) * KAPPA * np.nan_to_num(self.altura, nan=1.0)))
            self.turbulencia = {K: np.full(len(self.tetra), k), OMEGA: omega}

    def no_solver(self, nas_celulas: np.ndarray) -> np.ndarray:
        """Os valores das células na ordem do solver."""
        m, arrumados, i = self.malha.secao.n_celulas, [], 0
        for tubo in self.malha.tubos:
            n = tubo.n_ao_longo
            arrumados.append(nas_celulas[i:i + n * m].reshape(n, m, *nas_celulas.shape[1:]))
            i += n * m
        return self.lugares.no_solver(arrumados)

    def meio(self, raio: float = 1.0e-5, raio_maximo: float | None = None) -> Meio:
        return meio_do_grao.montar(self.malha, self.lugares, self.parede, self.no_solver(self.velocidade),
                                   {nome: self.no_solver(x) for nome, x in self.turbulencia.items()}, self.nu_w, NU, raio,
                                   raio if raio_maximo is None else raio_maximo)


def graos(celula: np.ndarray, posicao: np.ndarray, velocidade: np.ndarray, diametro: float | np.ndarray) -> Graos:
    n = len(celula)
    return Graos(np.arange(1, n + 1), celula, posicao, np.broadcast_to(velocidade, (n, 3)).astype(float), np.broadcast_to(diametro, n).astype(float))


class Visto(NamedTuple):
    velocidade: np.ndarray
    altura: np.ndarray               # até a parede da primeira linha da célula; nan onde ela não tem nenhuma
    normal: np.ndarray
    turbulencia: np.ndarray | None   # k e k/ε
    aceleracao: np.ndarray
    celula: np.ndarray


def ver(meio: Meio, celula: np.ndarray, posicao: np.ndarray, fisica: Fisica = FISICA) -> Visto:
    """O que há em cada ponto, achado a partir de uma célula perto dele."""
    conta = Caminhada(meio, replace(fisica, turbulencia=False))
    lote = conta._partir(graos(celula, posicao, np.zeros(3), 1.0e-12), slice(None))
    canto = conta._canto(lote, slice(None))
    assert np.abs(conta._lugar(lote, slice(None), canto) - posicao).max() < 1.0e-9
    linha = meio.junto.linhas[lote.celula, 0]
    altura, normal = conta._altura(linha, canto, lote.lam), conta._normal(linha, canto, lote.lam)
    sem = linha < 0
    altura[sem], normal[sem] = np.nan, np.nan
    turbulencia = None if meio.turbulencia is None else conta._misturar(meio.turbulencia, lote.celula, canto, lote.lam)
    return Visto(conta._velocidade(conta.meio, lote.celula, canto, lote.lam), altura, normal, turbulencia,
                 conta._misturar(meio.aceleracao, lote.celula, canto, lote.lam), lote.celula)


class PertoDaParede(NamedTuple):
    celula: np.ndarray               # a encostada na parede embaixo do ponto
    posicao: np.ndarray
    normal: np.ndarray               # a da parede de verdade
    s: np.ndarray
    camada: np.ndarray


def perto_da_parede(malha: Malha, i: int, altura: np.ndarray, semente: int = 0, camadas: slice = slice(None)) -> PertoDaParede:
    """Um ponto em cada `altura` [m] em cima da parede de verdade do tubo `i`, medida na normal dela, num lugar qualquer das `camadas`: a
    parede é a do raio R(s) em volta da linha de centro, sem as faces planas da malha."""
    tubo, volta, m = malha.tubos[i], malha.secao.n_volta, malha.secao.n_celulas
    r, n = np.random.default_rng(semente), len(altura)
    camada = r.choice(np.arange(tubo.n_ao_longo)[camadas], n)
    s = tubo.estacoes[camada] + r.uniform(0.05, 0.95, n) * np.diff(tubo.estacoes)[camada]
    giro = r.uniform(0.0, 2.0 * math.pi, n)
    centro, t, e1, e2 = tubo.varredura.triedros(s).transpose(1, 0, 2)
    para_fora = np.cos(giro)[:, None] * e1 + np.sin(giro)[:, None] * e2
    passo = 1.0e-6 * float(tubo.raios[0])
    # a parede: P(s, giro) = C(s) + R(s)·e(giro); as derivadas dela dão a normal
    da_parede = centro + tubo.parede.raio(s)[:, None] * para_fora
    ao_longo = np.zeros((n, 3))
    for lado in (-1.0, 1.0):
        c, _t, a, b = tubo.varredura.triedros(s + lado * passo).transpose(1, 0, 2)
        ao_longo += lado * (c + tubo.parede.raio(s + lado * passo)[:, None] * (np.cos(giro)[:, None] * a + np.sin(giro)[:, None] * b))
    em_volta = -np.sin(giro)[:, None] * e1 + np.cos(giro)[:, None] * e2
    normal = np.cross(em_volta, ao_longo)
    normal /= np.linalg.norm(normal, axis=1, keepdims=True)
    normal *= np.sign((normal * para_fora).sum(axis=1, keepdims=True))
    antes = m * sum(t.n_ao_longo for t in malha.tubos[:i])
    face = np.minimum((giro / (2.0 * math.pi) * volta).astype(np.int64), volta - 1)
    return PertoDaParede(antes + camada * m + face, da_parede - altura[:, None] * normal, normal, s, camada)
