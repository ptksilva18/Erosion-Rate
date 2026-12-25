"""AS MEDIDAS DE UM CHOKE DE GAIOLA, o que o domínio do CFD precisa dele: o corpo cilíndrico com a gaiola no meio, a linha de entrada que chega de lado e a
saída por dentro da gaiola, para baixo. O raio da gaiola, a folga até o corpo, a altura da galeria e o diâmetro da linha vêm da análise de erosão
(core/dnv/componentes/choke.py); as outras são entradas da análise de CFD (core/cfd/caso_cfd.py), do fabricante ou do usuário, porque a de erosão não as tem.

O REFERENCIAL do choke, com a origem no eixo da gaiola, à altura do eixo da linha de entrada, que é o meio da galeria:
    X    no sentido do escoamento na linha de entrada
    Z    o eixo da gaiola, no sentido oposto ao da saída
    Y    de lado, com X × Y = Z
O ângulo θ em volta do eixo conta-se do lado por onde a linha chega, para +Y: um ponto a r do eixo está em (−r·cos θ, r·sen θ, Z).

    a galeria     R_o ≤ r ≤ R_c  e  |Z| ≤ H/2, com R_o o raio da gaiola por fora e R_c = R_o + folga o do corpo por dentro
    o furo        r ≤ R_i, do fim dele, em Z = −H/2 − L_f, à face do obturador, em Z = Z_o
    as janelas    furos redondos de diâmetro d_j na parede da gaiola, na direção do eixo dela, em M fileiras de N, uma fileira em cima da outra

O OBTURADOR é um cilindro cheio que corre justo por dentro da gaiola: acima de Z_o ele tapa as janelas, inteiras ou em parte. A abertura conta-se da borda
de baixo da primeira fileira, onde ela é zero e o choke está fechado.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from functools import cached_property

import numpy as np

from core.dnv.avisos import ErroEntrada

# o que a malha pede de folga entre as peças (core/cfd/choke/corpo.py); medido com sorteios de chokes de todas as proporções
LIGACAO_MINIMA = 0.2            # entre duas janelas vizinhas, em diâmetros delas, na parede de dentro da gaiola
BORDA_MINIMA_D = 0.05           # de uma janela ao piso ou ao teto da galeria, e da boca da entrada a eles [D]
COMPRIMENTO_DA_BOCA_D = 0.6     # o pedaço da linha de entrada que é da malha do corpo, contado da parede dele [D]
CORDA_MINIMA = -0.8             # onde a borda do obturador pode parar numa janela, do meio dela para cima, em raios dela: abaixo disto fica uma fresta de menos
CORDA_MAXIMA = 0.9              # de 5 % da área, em que as células se achatam demais; acima do outro, a janela está quase inteira
RENTE = 1.0e-9                  # o erro de arredondamento de uma cota, em raios da janela: o valor que o programa sugere tem de servir
CORDA_ABERTA = 1.02             # e de quanto para cima ela está fora do caminho: rente à borda de cima da janela, as duas paredes encontram-se num bico sem altura
PONTOS_DO_VOLUME = 64           # em cada pedaço das somas do volume: bastam para o último bit nos chokes que passam na conferência


@dataclass(frozen=True)
class Medidas:
    d: float                       # o diâmetro da linha de entrada [m]
    raio_gaiola: float             # R_o
    folga: float
    altura: float                  # H
    raio_furo: float               # R_i
    n_janelas: int                 # N, em cada fileira
    n_fileiras: int                # M
    d_janela: float
    passo: float                   # de uma fileira à seguinte, entre os meios delas
    base: float                    # do piso da galeria ao meio da primeira fileira
    giro: float                    # do lado da entrada ao meio da primeira janela, em volta do eixo [rad]
    abertura: float                # do obturador (o docstring do módulo)
    comprimento_furo: float        # L_f, do piso da galeria ao fim do furo

    @property
    def raio_corpo(self) -> float:
        return self.raio_gaiola + self.folga

    @property
    def comprimento_boca(self) -> float:
        """O pedaço da linha de entrada que é da malha do corpo [m]."""
        return COMPRIMENTO_DA_BOCA_D * self.d

    @property
    def raio_janela(self) -> float:
        return self.d_janela / 2.0

    @property
    def entre_janelas(self) -> float:
        """O ângulo entre duas janelas vizinhas da mesma fileira [rad]."""
        return 2.0 * math.pi / self.n_janelas

    @cached_property
    def fileiras(self) -> tuple[float, ...]:
        """O Z do meio de cada uma."""
        return tuple(-self.altura / 2.0 + self.base + k * self.passo for k in range(self.n_fileiras))

    @cached_property
    def janelas(self) -> tuple[float, ...]:
        """O θ do meio de cada uma, numa fileira."""
        return tuple(self.giro + k * self.entre_janelas for k in range(self.n_janelas))

    def janela_em(self, x: np.ndarray) -> tuple[int, int]:
        """(a fileira, a janela) mais perto de um ponto (3,) no referencial do choke, contadas do zero: a primeira fileira é a mais perto da saída, e a primeira
        janela, a de θ igual ao giro."""
        volta = (math.atan2(x[1], -x[0]) - self.giro) / self.entre_janelas
        return int(np.argmin(np.abs(np.array(self.fileiras) - x[2]))), round(volta) % self.n_janelas

    @property
    def piso(self) -> float:
        return -self.altura / 2.0

    @property
    def fim_do_furo(self) -> float:
        return self.piso - self.comprimento_furo

    @property
    def fechado(self) -> float:
        """O Z do obturador com a abertura zero."""
        return self.fileiras[0] - self.raio_janela

    @property
    def obturador(self) -> float:
        """Z_o."""
        return self.fechado + self.abertura

    def corda(self, fileira: int) -> float | None:
        """Onde a borda do obturador corta as janelas dela, a partir do meio, em raios delas e para cima; None quando não as corta."""
        x = (self.obturador - self.fileiras[fileira]) / self.raio_janela
        return x if -1.0 < x < 1.0 else None

    def aberta(self, fileira: int) -> bool:
        """Se por ela passa fluido, inteira ou em parte."""
        return self.obturador > self.fileiras[fileira] - self.raio_janela

    def parte_aberta(self, fileira: int) -> float:
        """Quanto da área das janelas dela está aberto [-]: o segmento de círculo abaixo da corda, em partes do círculo."""
        x = self.corda(fileira)
        if x is None:
            return 1.0 if self.aberta(fileira) else 0.0
        return (math.pi - math.acos(x) + x * math.sqrt(1.0 - x * x)) / math.pi

    @property
    def area_aberta(self) -> float:
        """A das janelas, medida perpendicular ao eixo de cada uma [m²]."""
        return math.pi * self.raio_janela ** 2 * self.n_janelas * sum(map(self.parte_aberta, range(self.n_fileiras)))

    @cached_property
    def volume(self) -> float:
        """O do fluido entre a boca da linha de entrada e o fim do furo [m³]. O das janelas que o obturador tapa,
        inteiras ou na parte de cima, são bolsos sem passagem e não entram."""
        d, r_c, r_o, r_i, a = self.d, self.raio_corpo, self.raio_gaiola, self.raio_furo, self.raio_janela
        galeria = math.pi * (r_c ** 2 - r_o ** 2) * self.altura
        furo = math.pi * r_i ** 2 * (self.obturador - self.fim_do_furo)
        # entre a parede do corpo e o plano que a encosta, a linha de entrada tem mais o que há em cada y: r_c − √(r_c² − y²)
        y, dy = _pontos(-d / 2.0, d / 2.0)
        boca = math.pi * d * d / 4.0 * self.comprimento_boca + float(((r_c - np.sqrt(r_c ** 2 - y ** 2)) * 2.0 * np.sqrt(d * d / 4.0 - y ** 2) * dy).sum())
        janelas = 0.0
        for k in range(self.n_fileiras):
            x = self.corda(k)
            if x is None and not self.aberta(k):
                continue
            # a borda do obturador parte a volta da janela em dois y, onde a altura do que está aberto muda de fórmula
            corta = a * math.sqrt(1.0 - x * x) if x is not None else 0.0
            for y0, y1 in ((-a, -corta), (-corta, corta), (corta, a)):
                y, dy = _pontos(y0, y1)
                meia = np.sqrt(np.maximum(a * a - y ** 2, 0.0))
                alto = meia + (np.clip(x * a, -meia, meia) if x is not None else meia)
                janelas += self.n_janelas * float((alto * (np.sqrt(r_o ** 2 - y ** 2) - np.sqrt(r_i ** 2 - y ** 2)) * dy).sum())
        return galeria + furo + boca + janelas


def _pontos(y0: float, y1: float) -> tuple[np.ndarray, np.ndarray]:
    """(os y, os pesos) de uma soma que dá a integral de y0 a y1: Gauss–Legendre no ângulo t, com y = meio − metade·cos t, que tira a raiz das pontas."""
    x, w = np.polynomial.legendre.leggauss(PONTOS_DO_VOLUME)
    t = math.pi / 2.0 * (x + 1.0)
    metade = (y1 - y0) / 2.0
    return (y0 + y1) / 2.0 - metade * np.cos(t), metade * np.sin(t) * w * math.pi / 2.0


def conferir(m: Medidas) -> None:
    """ErroEntrada, com o que não cabe e as medidas, quando as peças se sobrepõem ou a malha não passa entre elas."""
    mm = 1.0e3
    if not m.raio_furo < m.raio_gaiola:
        raise ErroEntrada("erro.cfd.choke_parede", furo=2.0 * m.raio_furo * mm, gaiola=2.0 * m.raio_gaiola * mm)
    sobra = m.altura / 2.0 - m.d / 2.0
    if sobra < BORDA_MINIMA_D * m.d:
        raise ErroEntrada("erro.cfd.choke_entrada", d=m.d * mm, altura=m.altura * mm, minimo=(1.0 + 2.0 * BORDA_MINIMA_D) * m.d * mm)
    if not m.d / 2.0 < m.raio_corpo:
        raise ErroEntrada("erro.cfd.choke_entrada_larga", d=m.d * mm, corpo=2.0 * m.raio_corpo * mm)
    # o arco entre os meios de duas janelas, na parede de dentro, contra o arco de uma
    if not m.raio_janela < m.raio_furo:
        raise ErroEntrada("erro.cfd.choke_janela_larga", d=m.d_janela * mm, furo=2.0 * m.raio_furo * mm)
    ligacao = m.raio_furo * (m.entre_janelas - 2.0 * math.asin(m.raio_janela / m.raio_furo))
    minimo = LIGACAO_MINIMA * m.d_janela
    if ligacao < minimo:
        raise ErroEntrada("erro.cfd.choke_janelas_juntas", n=m.n_janelas, d=m.d_janela * mm, sobra=ligacao * mm, minimo=minimo * mm)
    if m.n_fileiras > 1 and m.passo - m.d_janela < minimo:
        raise ErroEntrada("erro.cfd.choke_fileiras_juntas", passo=m.passo * mm, minimo=(m.d_janela + minimo) * mm)
    borda = BORDA_MINIMA_D * m.d
    embaixo, em_cima = m.base - m.raio_janela, m.altura / 2.0 - m.fileiras[-1] - m.raio_janela
    if min(embaixo, em_cima) < borda:
        raise ErroEntrada("erro.cfd.choke_fora_da_galeria", embaixo=embaixo * mm, em_cima=em_cima * mm, minimo=borda * mm)
    if m.obturador > m.altura / 2.0:
        raise ErroEntrada("erro.cfd.choke_curso", valor=m.abertura * mm, maximo=(m.altura / 2.0 - m.fechado) * mm)
    for k in range(m.n_fileiras):
        a = m.raio_janela
        x, meio = (m.obturador - m.fileiras[k]) / a, m.fileiras[k] - m.fechado
        if RENTE - 1.0 < x < CORDA_MINIMA - RENTE or CORDA_MAXIMA + RENTE < x < CORDA_ABERTA - RENTE:
            antes, depois = (meio - a, meio + CORDA_MINIMA * a) if x < 0.0 else (meio + CORDA_MAXIMA * a, meio + CORDA_ABERTA * a)
            if antes < RENTE * a:           # antes desta só há a primeira fileira fechada
                raise ErroEntrada("erro.cfd.choke_quase_fechado", valor=m.abertura * mm, minimo=depois * mm)
            raise ErroEntrada("erro.cfd.choke_fresta", valor=m.abertura * mm, fileira=k + 1, antes=antes * mm, depois=depois * mm)
