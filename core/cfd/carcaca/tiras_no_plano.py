"""AS TIRAS EXATAS ONDE UM PLANO AS CORTA, para os desenhos: o metal delas, que a malha não tem, e a linha que o fluido molha, de que a malha segue as cordas.
Nada daqui entra numa conta.

NO CORTE PELO EIXO cada tira mostra o perfil dela (core/geometria/camadas/tira.py), posto no lugar dela (core/cfd/carcaca/lugar.py).

NA SEÇÃO o plano, de centro C e normal t, atravessa a hélice. Cada ponto (x, y) do perfil anda numa hélice, e está no plano num κ só:
    (P(x, y; κ) − C)·t = 0
que se acha pelo método de Newton, entre dois passos da volta. Uma volta na seção é, no perfil, um passo da carcaça; numa curva, um pedaço do perfil dá mais
ângulo de um lado dela do que do outro, tanto mais quanto mais longe ele fica do meio da tira. Numa curva muito fechada o plano chega a passar mais de uma vez
no mesmo ponto do perfil: o desenho fica então com a parede da malha, sem o metal.

O LADO MOLHADO de uma tira vai de onde o gancho dela encosta no fundo da anterior a onde o da seguinte encosta no fundo dela. Numa curva o vão muda em volta, e
esse lugar é o que a seguinte tem no ângulo dela. A malha acaba antes, onde a passagem fica estreita demais (core/cfd/carcaca/projeto.py).

O METAL é a tira inteira, também o que o fluido não molha. Sem a largura da tira o comprimento dos braços dos ganchos não se sabe, e eles não se desenham.

Perto das pontas da carcaça a parede ainda passa do furo liso à forma das tiras: ali não há metal que se possa mostrar.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from core.cfd.carcaca.lugar import MM, Lugar
from core.cfd.carcaca.malha_carcaca import MalhaComCarcaca
from core.cfd.retalho import Solido
from core.geometria.camadas import secoes, tira
from core.geometria.camadas.tira import Escondido

PASSO_DA_VOLTA = math.radians(2.0)     # o maior de uma linha da seção
RENTE = 1.0e-9                         # um ponto mais perto do plano do que esta parte do raio está nele
AO_LADO = 1.0e-3                       # o pedaço de κ em que se mede quanto o ponto anda


def no_corte(malha: MalhaComCarcaca, ponto: int, de: int, ate: int) -> Solido | None:
    """As da metade do plano pelo eixo que passa pelo `ponto` da parede da seção, entre as estações `de` e `ate` do tubo. None quando não há nenhuma."""
    x, t, lugar, tubo = malha.enrolado, malha.enrolado.encaixe, malha.lugar, malha.tubo_da_carcaca
    contorno = _contorno(malha)
    passo = x.molde.vao.molhada.perfil.p
    # as colunas que o contorno de uma tira ocupa, contadas da primeira dela, e as do pedaço
    menor, maior = ((c - lugar.comeco) / passo * x.m for c in (contorno[:, 0].min(), contorno[:, 0].max()))
    a, b = sorted(_coluna_da_estacao(malha, k) for k in (de, ate))
    pontas = tubo.varredura.triedros(tubo.estacoes[[de, ate]])[:, :2]
    lados = [lambda p, c=c, normal=sinal * n: (p - c) @ normal for (c, n), sinal in zip(pontas, (1.0, -1.0))]
    metal = []
    for e in range(t.entradas):
        em_volta = t.n_volta // x.passos                                        # as colunas que uma volta anda
        primeira = e * x.m + (t.giro * ponto % t.n_volta) / x.passos
        voltas = np.arange(math.floor((a - maior - primeira) / em_volta), math.ceil((b - menor - primeira) / em_volta) + 1)
        coluna = primeira + em_volta * voltas
        voltas = voltas[lugar.formada(coluna + menor) & lugar.formada(coluna + maior)]
        kappa = t.giro * ponto % t.n_volta + t.n_volta * voltas
        if len(kappa):
            tiras = lugar.tiras(kappa, np.full(len(kappa), e))
            metal += [secoes.entre(p, *lados) for p in tiras.pontos(contorno[None, :, 0], lugar.raio + MM * contorno[None, :, 1])]
    metal = [p for p in metal if len(p) > 2]
    return Solido(metal, None, _raio_de_fora(malha), malha.escondido is not None) if metal else None


def na_secao(malha: MalhaComCarcaca, k: int) -> Solido | None:
    """As da seção na estação k do tubo. None perto das pontas da carcaça, e onde o plano passa mais de uma vez no mesmo ponto do perfil."""
    x, t, lugar, tubo = malha.enrolado, malha.enrolado.encaixe, malha.lugar, malha.tubo_da_carcaca
    q = _coluna_da_estacao(malha, k)
    # o vão começa e acaba num plano que tem o eixo: a um passo dele, há vão em toda a volta
    if not np.all(lugar.formada(np.array([q - x.m - 1.0, q + x.m + 1.0]))):
        return None
    perf = x.molde.vao.molhada.perfil
    plano = _Plano(lugar, q, *tubo.varredura.triedros(tubo.estacoes[k:k + 1])[0, :2])
    contorno, molhado = _contorno(malha), tira.molhado_da_tira(perf)
    encosta = np.array([[perf.raio_gancho, perf.profundidade]])
    metal, paredes = [], []
    for e in range(t.entradas):
        volta = e == t.entradas - 1
        fechado, do_seguinte = plano.linha(np.concatenate([contorno, contorno[:1]]), e), plano.pontos(encosta, 0 if volta else e + 1)
        if fechado is None or do_seguinte is None:
            return None
        ponto, kappa = do_seguinte
        fim = lugar.tiras(kappa - t.n_volta * volta, np.array([e])).no_molde(ponto[None])
        parede = plano.linha(np.concatenate([molhado, [[fim[0, 0], perf.profundidade]]]), e)
        if parede is None:
            return None
        metal.append(fechado[:-1])
        paredes.append(parede)
    return Solido(metal, paredes, _raio_de_fora(malha), malha.escondido is not None)


@dataclass(frozen=True)
class _Plano:
    """O da seção na coluna q."""

    lugar: Lugar
    q: int
    centro: np.ndarray                # (3,) [m]
    tangente: np.ndarray              # (3,)

    def _falta(self, kappa: np.ndarray, e: int, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """((n, p, 3) [m], (n, p) [m]): os pontos `x` e `y` [mm] do perfil da tira `e`, (n, p) ou (1, p), em cada κ, e quanto cada um está à frente do plano,
        para onde κ cresce."""
        pontos = self.lugar.tiras(kappa, np.full(len(kappa), e)).pontos(x, self.lugar.raio + MM * y)
        return pontos, self.lugar.sinal * ((pontos - self.centro) @ self.tangente)

    def _em_volta(self, xy: np.ndarray, e: int) -> tuple[np.ndarray, np.ndarray] | None:
        """((n,) o κ, (n,) o κ): entre que dois passos da volta cada ponto passa no plano. None quando algum anda para trás."""
        x = self.lugar.enrolado
        t = x.encaixe
        por_volta = x.molde.vao.molhada.perfil.p * t.entradas
        # a tira começa no plano em `primeiro`, e o ponto que está um passo da carcaça à frente passa nele uma volta antes
        primeiro, folga = (self.q - e * x.m) * x.passos, 1.0
        voltas = np.arange(-xy[:, 0].max() / por_volta - folga, folga - xy[:, 0].min() / por_volta, PASSO_DA_VOLTA / (2.0 * math.pi))
        kappa = primeiro + t.n_volta * voltas
        coluna = e * x.m + kappa / x.passos
        kappa = kappa[(coluna >= 0.0) & (coluna <= t.estacoes)]
        falta = self._falta(kappa, e, xy[None, :, 0], xy[None, :, 1])[1]
        if not (np.all(np.diff(falta, axis=0) > 0.0) and np.all(falta[0] <= 0.0) and np.all(falta[-1] >= 0.0)):
            return None
        depois = np.maximum(1, np.argmax(falta >= 0.0, axis=0))
        return kappa[depois - 1], kappa[depois]

    def pontos(self, xy: np.ndarray, e: int) -> tuple[np.ndarray, np.ndarray] | None:
        """((n, 3) [m], (n,) o κ) de cada ponto `xy` (n, 2) [mm] do perfil da tira `e` no plano. None quando o plano passa mais de uma vez num deles."""
        entre = self._em_volta(xy, e)
        if entre is None:
            return None
        (menor, maior), (x, y) = entre, (xy[:, :1], xy[:, 1:])
        kappa = (menor + maior) / 2.0
        while True:
            pontos, falta = self._falta(kappa, e, x, y)
            falta = falta[:, 0]
            if float(np.abs(falta).max()) < RENTE * self.lugar.raio:
                return pontos[:, 0], kappa
            menor, maior = np.where(falta < 0.0, kappa, menor), np.where(falta > 0.0, kappa, maior)
            ao_lado = self._falta(kappa + AO_LADO, e, x, y)[1][:, 0]
            seguinte = kappa - falta * AO_LADO / (ao_lado - falta)
            kappa = np.where((seguinte > menor) & (seguinte < maior), seguinte, (menor + maior) / 2.0)

    def linha(self, xy: np.ndarray, e: int) -> np.ndarray | None:
        """A linha `xy` do perfil no plano, com os pontos a mais que ela precisa para dar a volta no duto a passos de PASSO_DA_VOLTA, no máximo."""
        while True:
            no_plano = self.pontos(xy, e)
            if no_plano is None:
                return None
            pontos, kappa = no_plano
            partes = np.maximum(1, np.ceil(np.abs(np.diff(kappa)) * 2.0 * math.pi / self.lugar.enrolado.encaixe.n_volta / PASSO_DA_VOLTA)).astype(int)
            if partes.max() == 1:
                return pontos
            xy = _repartir(xy, partes)


# ---- as contas ---------------------------------------------------------------------------------------------------------------------------------------------
def _contorno(malha: MalhaComCarcaca) -> np.ndarray:
    """(n, 2) [mm]: o polígono da tira no corte normal a ela."""
    um, outro = tira.lados(malha.enrolado.molde.vao.molhada.perfil, malha.escondido or Escondido(0.0, 0.0))
    return np.concatenate([um, outro[::-1]])


def _raio_de_fora(malha: MalhaComCarcaca) -> float:
    perf = malha.enrolado.molde.vao.molhada.perfil
    return malha.lugar.raio + MM * (perf.profundidade + perf.t)


def _coluna_da_estacao(malha: MalhaComCarcaca, k: int) -> int:
    t = malha.enrolado.encaixe
    return t.estacoes - (k - t.k0) if t.ao_contrario else k - t.k0


def _repartir(linha: np.ndarray, partes: np.ndarray) -> np.ndarray:
    """A mesma linha com cada trecho em `partes` iguais."""
    onde = np.concatenate([[0.0], *(i + np.arange(1, n + 1) / n for i, n in enumerate(partes.tolist()))])
    antes = np.arange(len(linha), dtype=float)
    return np.column_stack([np.interp(onde, antes, linha[:, j]) for j in (0, 1)])
