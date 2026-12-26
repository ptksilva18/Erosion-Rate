"""O PERFIL DA TIRA DE UMA CARCAÇA INTERTRAVADA, no corte normal a ela, em milímetros: x ao longo do duto, y do furo para fora, com y = 0 na face de
dentro da carcaça, que está no menor diâmetro interno. Cada tira é um S deitado: um trecho reto na face de dentro, a alma que sobe, um trecho reto por
fora e, em cada ponta, um gancho que volta por dentro do vizinho.

    H    a altura do perfil, a espessura da camada            d = H − t   a profundidade do vão entre duas tiras
    R_g  = r_gancho + t   o raio por fora do gancho           s = d − 2·R_g   o pedaço reto do lado dele
    R_a  = r_alma + t     o da dobra da face de dentro para a alma, do lado do fluido
    r_f  = r_fundo        o da dobra da alma para o trecho de fora, do lado do fluido
    φ    = angulo_alma    o da alma com o eixo do duto; 90° é uma alma radial
    p    = passo·sen φ_h  o de uma tira à vizinha no corte normal, com φ_h o ângulo da hélice (core/geometria/camadas/helice.py)

O QUE O FLUIDO MOLHA, a partir do gancho, em x = 0: o trecho reto da face de dentro, de x = R_g a x_c = R_g + a_c; a dobra de raio R_a, que gira φ; a
alma, reta, de comprimento l; a dobra de raio r_f, que desfaz o giro; o fundo, que é o lado de baixo do trecho de fora, em y = d; e o lado do gancho
da tira seguinte, em x = p. O gancho encosta por cima no fundo do vão: é o que intertrava as duas. O canto entre os dois é um bico sem altura.
    l   = (d − (R_a + r_f)·(1 − cos φ))/sen φ
    a_c = p − g − R_g − R_a·tan(φ/2)

A FOLGA g é a abertura do vão na face de dentro: do ponto em que a alma, prolongada, a corta, até o lado do gancho. Com a alma radial é a largura do
vão. A tira é rígida, e quando o passo muda quem muda é a folga. Ela não pode ser menor que a do gancho encostado na alma:
    g_c = (R_g + (d − R_g)·cos φ)/sen φ − R_g

O QUE NÃO SE MOLHA só se desenha. O trecho de fora tem o comprimento que deixa, do lado da capa, a mesma folga do lado do furo: é o que faz os dois
ganchos de uma tira encostarem juntos nas vizinhas. Os braços dos ganchos saem da largura da tira, que dobrar não muda na linha do meio da espessura:
    a_f = p − g − R_g − (r_fundo + t)·tan(φ/2)
    b   = (largura − 2·(π·(R_g − t/2) + s) − φ·(R_a + r_f) − l − a_c − a_f)/2
Eles são retos e vão, no máximo, até encostar na dobra do gancho que os prende quando a folga é a máxima. O que sobra da largura (`Escondido.sobra`)
são as cristas que muitas tiras têm nas pontas.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from core.dnv.avisos import ErroEntrada
from core.geometria.camadas.dados import Tira

MOLHADO = ("espessura", "passo", "entradas", "folga", "folga_min", "folga_max", "r_gancho", "r_alma", "r_fundo", "angulo_alma", "sentido", "frente")
RENTE = 1.0e-9                        # o erro de arredondamento de uma cota, em partes dela
PASSO_DO_ARCO = math.radians(6.0)     # o de um arco desenhado


@dataclass(frozen=True)
class Perfil:
    """O de uma tira com todas as cotas do lado molhado [mm]."""

    t: float
    profundidade: float               # d
    p: float
    folga: float                      # g
    raio_gancho: float                # R_g
    raio_alma: float                  # R_a
    raio_fundo: float                 # r_f
    phi: float                        # [rad]
    reto: float                       # a_c
    fora: float                       # a_f, o trecho reto de fora

    @property
    def lado(self) -> float:
        """s"""
        return self.profundidade - 2.0 * self.raio_gancho

    @property
    def alma(self) -> float:
        """l"""
        return (self.profundidade - (self.raio_alma + self.raio_fundo) * (1.0 - math.cos(self.phi))) / math.sin(self.phi)

    @property
    def x_dobra(self) -> float:
        """x_c"""
        return self.raio_gancho + self.reto

    @property
    def x_fundo(self) -> float:
        """Onde o fundo começa."""
        return self.x_dobra + (self.raio_alma + self.raio_fundo) * math.sin(self.phi) + self.alma * math.cos(self.phi)

    @property
    def folga_encostada(self) -> float:
        """g_c"""
        return ((self.raio_gancho + (self.profundidade - self.raio_gancho) * math.cos(self.phi)) / math.sin(self.phi)) - self.raio_gancho


def faltam(tira: Tira, quais: tuple[str, ...] = MOLHADO) -> tuple[str, ...]:
    return tuple(chave for chave in quais if getattr(tira, chave) is None)


def perfil(tira: Tira, altura: float, seno: float) -> Perfil:
    """`altura`: a espessura da camada [mm]; `seno`: o do ângulo da hélice. Com a folga nominal. ErroEntrada quando as cotas não dão um perfil."""
    d = altura - tira.espessura
    gancho, dobra = tira.r_gancho + tira.espessura, tira.r_alma + tira.espessura
    phi = math.radians(tira.angulo_alma)
    minima = max(4.0 * tira.espessura, 2.0 * tira.r_gancho + 3.0 * tira.espessura)
    if altura < minima * (1.0 - RENTE):
        raise ErroEntrada("erro.camada.tira_altura", altura=altura, minimo=minima)
    p = tira.passo * seno
    reto, fora = (p - tira.folga - gancho - raio * math.tan(phi / 2.0) for raio in (dobra, tira.r_fundo + tira.espessura))
    if min(reto, fora) < 0.0:
        raise ErroEntrada("erro.camada.tira_passo", passo=tira.passo, minimo=(p - min(reto, fora)) / seno)
    feito = Perfil(tira.espessura, d, p, tira.folga, gancho, dobra, tira.r_fundo, phi, reto, fora)
    if feito.alma < 0.0:
        raise ErroEntrada("erro.camada.tira_dobras", altura=altura, minimo=tira.espessura + (dobra + tira.r_fundo) * (1.0 - math.cos(phi)))
    if not tira.folga_min <= tira.folga <= tira.folga_max:
        raise ErroEntrada("erro.camada.tira_folgas", folga=tira.folga, minimo=tira.folga_min, maximo=tira.folga_max)
    if tira.folga_min < feito.folga_encostada - RENTE * d:
        raise ErroEntrada("erro.camada.tira_encosta", folga=tira.folga_min, minimo=feito.folga_encostada)
    return feito


@dataclass(frozen=True)
class Escondido:
    """O que o fluido não molha [mm]."""

    braco: float                      # b, o reto de cada gancho
    sobra: float                      # a largura da tira que não está no perfil


def escondido(tira: Tira, perf: Perfil) -> Escondido:
    """ErroEntrada quando a tira é estreita demais para o perfil."""
    dobras = 2.0 * (math.pi * (perf.raio_gancho - perf.t / 2.0) + perf.lado) + perf.phi * (perf.raio_alma + perf.raio_fundo)
    fixo = dobras + perf.reto + perf.alma + perf.fora
    if tira.largura < fixo:
        raise ErroEntrada("erro.camada.tira_largura", largura=tira.largura, minimo=fixo)
    cabe = perf.x_fundo + perf.fora - perf.raio_gancho - (perf.p + tira.folga_max - perf.folga)
    pedido = (tira.largura - fixo) / 2.0
    braco = min(pedido, max(cabe, 0.0))
    return Escondido(braco, 2.0 * (pedido - braco))


def _arco(centro: tuple[float, float], raio: float, de: float, ate: float) -> np.ndarray:
    n = max(2, math.ceil(abs(ate - de) / PASSO_DO_ARCO) + 1)
    a = np.linspace(de, ate, n)
    return np.stack([centro[0] + raio * np.cos(a), centro[1] + raio * np.sin(a)], axis=1)


def _lado(perf: Perfil, e: Escondido, afasta: float) -> np.ndarray:
    """A linha da tira a `afasta` da do meio, para o lado do furo quando positivo no trecho da face de dentro, da ponta do braço de cima do primeiro
    gancho à do de baixo do segundo."""
    t, d, rg, giro = perf.t, perf.profundidade, perf.raio_gancho, perf.phi
    gancho = rg - t / 2.0 + afasta
    quarto = math.pi / 2.0
    x_r = perf.x_fundo + perf.fora                                                     # o começo do segundo gancho
    dobra, volta = perf.raio_alma - t / 2.0 + afasta, perf.raio_fundo + t / 2.0 - afasta
    c_dobra, c_volta = (perf.x_dobra, perf.raio_alma), (perf.x_fundo, d - perf.raio_fundo)
    pedacos = [np.array([[rg + e.braco, d - rg + gancho]]),
               _arco((rg, d - rg), gancho, quarto, 2.0 * quarto), _arco((rg, rg), gancho, 2.0 * quarto, 3.0 * quarto),
               _arco(c_dobra, dobra, -quarto, giro - quarto), _arco(c_volta, volta, quarto + giro, quarto)]
    # o segundo gancho é o primeiro com a face trocada: o raio dele por fora está do outro lado da linha do meio
    outro = rg - t / 2.0 - afasta
    topo = d + t - rg
    pedacos += [_arco((x_r, topo), outro, quarto, 0.0), _arco((x_r, t + rg), outro, 0.0, -quarto), np.array([[x_r - e.braco, t + rg - outro]])]
    return np.concatenate(pedacos)


def lados(perf: Perfil, e: Escondido) -> tuple[np.ndarray, np.ndarray]:
    """(n, 2) cada um [mm]: as duas faces da tira inteira, ponto com ponto."""
    meia = perf.t / 2.0
    return _lado(perf, e, meia), _lado(perf, e, -meia)


def _do_gancho_ao_fundo(perf: Perfil) -> list[np.ndarray]:
    """As três dobras do lado molhado: a do gancho para a face de dentro, a dela para a alma e a da alma para o fundo."""
    rg, quarto = perf.raio_gancho, math.pi / 2.0
    return [_arco((rg, rg), rg, 2.0 * quarto, 3.0 * quarto), _arco((perf.x_dobra, perf.raio_alma), perf.raio_alma, -quarto, perf.phi - quarto),
            _arco((perf.x_fundo, perf.profundidade - perf.raio_fundo), perf.raio_fundo, quarto + perf.phi, quarto)]


def molhado(perf: Perfil) -> np.ndarray:
    """(n, 2) [mm]: a linha que o fluido molha, do gancho de uma tira, em x = 0, ao da seguinte, em x = p."""
    rg, quarto = perf.raio_gancho, math.pi / 2.0
    return np.concatenate([*_do_gancho_ao_fundo(perf), _arco((perf.p + rg, perf.profundidade - rg), rg, quarto, 2.0 * quarto), np.array([[perf.p, rg]])])


def molhado_da_tira(perf: Perfil) -> np.ndarray:
    """(n, 2) [mm]: o mesmo de uma tira só, de onde o gancho dela encosta no fundo da anterior ao começo do fundo dela, que segue reto até ao gancho da
    seguinte."""
    rg, quarto = perf.raio_gancho, math.pi / 2.0
    return np.concatenate([_arco((rg, perf.profundidade - rg), rg, quarto, 2.0 * quarto), *_do_gancho_ao_fundo(perf)])


def largura_desenvolvida(perf: Perfil, e: Escondido) -> float:
    """A da linha do meio da espessura, do polígono desenhado: a régua a confere com a largura dada."""
    pontos = _lado(perf, e, 0.0)
    return float(np.linalg.norm(np.diff(pontos, axis=0), axis=1).sum())
