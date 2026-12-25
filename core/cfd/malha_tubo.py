"""UM TUBO da malha: a seção em «O» (core/cfd/secao_malha.py) levada por um trecho da linha de centro exata, estação por estação
(core/cfd/estacoes.py e varredura.py). Um domínio sem tê é um tubo só; num tê encontram-se três (core/cfd/topologia.py).

A parede fica no cilindro, no toro, no cone ou na superfície varrida pela catenária ao arredondamento do número.

NUMA REDUÇÃO E NUM CORDÃO DE SOLDA a parede é inclinada e um plano perpendicular ao eixo não faz 90° com ela. Nas camadas, cada
estação segue então a normal da PAREDE, no plano que passa pelo eixo (core/cfd/parede.py):
  - as camadas são curvas paralelas à parede, à distância exata de cada anel;
  - numa quina, entre o tubo e o cone ou no pé do cordão, a linha vai do canto ao cruzamento das paralelas das duas paredes, o
    melhor que uma quina deixa; ela volta à normal numa distância de ALCANCE_QUINA vezes o que o cruzamento desloca, dos dois
    lados;
  - da borda das camadas ao eixo, a estação é o plano que passa por essa borda. Ali a malha fica a no máximo a inclinação da
    parede da perpendicular às linhas que a acompanham (voltar ao plano da parede pelo quadrado da distância ao eixo a deixava a
    até 49° num cone de 30°, medido).

JUNTO DE UM TÊ as estações passam de planas à meia-esquadria (core/cfd/esquadria.py). Nos dois casos cada ponto é posto no s dele
da linha de centro, o da estação mais o deslocamento: a parede continua a exata também quando a zona inclinada entra numa curva.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import cached_property

import numpy as np

from core.cfd import esquadria, secao_malha
from core.cfd.esquadria import Esquadria
from core.cfd.parede import Parede
from core.cfd.secao_malha import Forma, Secao
from core.cfd.varredura import Varredura


@dataclass(frozen=True)
class Tubo:
    varredura: Varredura           # a linha de centro do tubo e as direções da seção nela
    secao: Secao
    estacoes: np.ndarray           # os s na linha do tubo, de 0 ao comprimento dela [m]
    parede: Parede                 # o perfil da parede ao longo da mesma linha
    alvo0: int                    # a primeira e a última estação da parede-alvo; iguais quando o tubo não a tem
    alvo1: int
    comeco: Esquadria | None = None    # a de um tê em que ele começa (o ramal, a perna cega)
    fim: Esquadria | None = None       # a de um tê em que ele acaba (o tronco)
    cego: bool = False             # se acaba numa parede plana, o fundo da perna cega
    fundo_alvo: bool = False       # se essa parede é do alvo
    # (estações, pontos da seção, 3): o que a parede gasta pela areia tirou do lugar (core/cfd/deformacao.py) [m]
    desloca: np.ndarray | None = field(default=None, kw_only=True)

    @property
    def n_estacoes(self) -> int:
        return len(self.estacoes)

    @property
    def n_ao_longo(self) -> int:
        """As células ao longo do tubo."""
        return self.n_estacoes - 1

    @property
    def diametros_livres(self) -> np.ndarray:
        """(estações,): o do círculo com a área por onde o fluido passa [m]."""
        return 2.0 * self.raios

    @property
    def n_faces_alvo(self) -> int:
        """As da parede-alvo em volta do tubo, sem as do fundo."""
        return self.secao.n_volta * (self.alvo1 - self.alvo0)

    # ---- as estações fora do plano ----------------------------------------------------------------------------------
    @cached_property
    def raios(self) -> np.ndarray:
        """O da parede em cada estação [m]."""
        return self.parede.raio(self.estacoes)

    @cached_property
    def borda_das_camadas(self) -> tuple[np.ndarray, np.ndarray]:
        """Para cada estação, no plano que passa pelo eixo: (o deslocamento ao longo do eixo, a distância ao eixo) do
        ponto dela na borda das camadas, à distância `espessura` da parede (o docstring do módulo)."""
        if self.parede.reta:
            return np.zeros(self.n_estacoes), self.raios - self.secao.espessura
        return self.parede.borda(self.estacoes, self.secao.espessura)

    @cached_property
    def _zonas(self) -> dict[int, tuple[Esquadria, float, float]]:
        """As estações das zonas inclinadas do começo e do fim: (a esquadria, φ, λ) de cada uma."""
        saida: dict[int, tuple[Esquadria, float, float]] = {}
        ultima = self.n_estacoes - 1
        for e, no, passo in ((self.comeco, 0, -1), (self.fim, ultima, 1)):
            if e is None:
                continue
            quais = np.arange(e.plana, no + passo, passo)
            distancia = np.abs(self.estacoes[quais] - self.estacoes[no])
            phi, lam = esquadria.rampa(e, distancia, float(self.raios[no]), self.secao.espessura)
            saida.update((int(k), (e, float(p), float(q))) for k, p, q in zip(quais[1:], phi[1:], lam[1:]))
        return saida

    # ---- os pontos ---------------------------------------------------------------------------------------------------
    def secoes(self, quais: slice | None = None, aneis: int | None = None) -> np.ndarray:
        """Os pontos das estações `quais` (todas, sem ele): (estações, pontos da seção, 3) [m], na numeração de
        core/cfd/secao_malha.py. `aneis`: só os primeiros anéis (1 = só a parede)."""
        saida = self._de_projeto(quais, aneis)
        if self.desloca is not None:
            saida += self.desloca[quais if quais is not None else slice(None), :saida.shape[1]]
        return saida

    def _de_projeto(self, quais: slice | None, aneis: int | None) -> np.ndarray:
        """Os da geometria de projeto, antes de a areia gastar a parede."""
        secao = self.secao
        indices = range(self.n_estacoes)[quais if quais is not None else slice(None)]
        f = secao_malha.forma(secao)
        fundo = secao_malha.profundidades(secao.h1, secao.crescimento, secao.n_camadas)
        desloca, dentro = self.borda_das_camadas
        tri = self.varredura.triedros(self.estacoes[np.array(indices, dtype=int)])
        n = secao.n_pontos if aneis is None else secao.n_volta * aneis
        saida = np.empty((len(indices), n, 3))
        medidas, plano = None, None
        for i, k in enumerate(indices):
            if medidas != (self.raios[k], dentro[k]):      # num tubo de raio constante, a seção é uma só
                medidas = (self.raios[k], dentro[k])
                plano = self._plano(f, fundo, *map(float, medidas))[:n]
            if desloca[k] != 0.0:
                z = np.full(n, float(desloca[k]))          # as camadas em proporção, o resto igual à borda delas
                n_camadas = min(len(fundo) * secao.n_volta, n)
                z[:n_camadas] = np.repeat(desloca[k] * fundo / fundo[-1], secao.n_volta)[:n_camadas]
                saida[i] = self._no_s_de_cada_um(k, plano, z)
            elif k in self._zonas:
                saida[i] = self._no_s_de_cada_um(k, plano, self._na_esquadria(k, f, plano, fundo))
            else:
                centro, _t, e1, e2 = tri[i]
                saida[i] = centro + plano[:, :1] * e1 + plano[:, 1:] * e2
        return saida

    def _plano(self, f: Forma, fundo: np.ndarray, raio: float, dentro: float) -> np.ndarray:
        """A seção no plano (e1, e2), sem o deslocamento ao longo do eixo."""
        # na estação inclinada, os anéis das camadas dividem a reta da parede à borda na proporção das distâncias
        r = raio - fundo if self.parede.reta else raio + (dentro - raio) * (fundo / fundo[-1])
        camadas = (r[:, None, None] * f.direcoes[None]).reshape(-1, 2)
        return np.concatenate([camadas, secao_malha.pontos_de_dentro(self.secao, f, dentro)])

    def _na_esquadria(self, k: int, f: Forma, plano: np.ndarray, fundo: np.ndarray) -> np.ndarray:
        """O deslocamento de cada ponto da estação k ao longo do eixo (core/cfd/esquadria.py)."""
        e, phi, lam = self._zonas[k]
        eixo, sinal = e.quarto % 2, 1.0 if e.quarto % 4 < 2 else -1.0       # a direção do lado de fora em (e1, e2)
        raio, espessura = float(self.raios[k]), self.secao.espessura
        x = sinal * plano[:, eixo]                                          # a distância à dobra, com sinal
        x = x * (raio - lam * espessura) / (raio - espessura)               # da borda das camadas para dentro
        n_camadas = min(len(fundo) * self.secao.n_volta, len(plano))
        nas_camadas = (raio - lam * fundo)[:, None] * (sinal * f.direcoes[None, :, eixo])
        x[:n_camadas] = nas_camadas.reshape(-1)[:n_camadas]
        return phi * np.where(x > 0.0, e.fora, e.dentro) * np.abs(x)

    def _no_s_de_cada_um(self, k: int, plano: np.ndarray, z: np.ndarray) -> np.ndarray:
        """Uma estação fora do plano: cada ponto no s dele, o da estação mais z, na linha de centro."""
        s, indice = np.unique(self.estacoes[k] + z, return_inverse=True)
        tri = self.varredura.triedros(s)[indice]
        return tri[:, 0] + plano[:, :1] * tri[:, 2] + plano[:, 1:] * tri[:, 3]

    def pontos_da_parede(self) -> np.ndarray:
        """(estações, n_volta, 3): os pontos da parede [m]."""
        return self.secoes(aneis=1)
