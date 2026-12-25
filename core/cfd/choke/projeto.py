"""O CHOKE NO DOMÍNIO, e os tamanhos da malha dele (core/cfd/projeto_malha.py faz os dos tubos).

OS DOIS TUBOS. A linha de centro chega pela linha de entrada até o eixo da gaiola e sai por ele: são dois tubos retos com uma dobra, sem tronco nem perna cega.
O corpo (core/cfd/choke/corpo.py) toma o lugar das estações do primeiro a partir do pedaço `Medidas.comprimento_boca` antes da parede dele, e das do segundo até o
fim do furo; com um cone na saída, até onde a malha do furo ainda não se inclina para a quina dele.

OS TAMANHOS. As células do corpo têm o tamanho do alvo e a altura da primeira célula é a da malha toda, menos na parede das JANELAS, em que se escoa muito mais
depressa: ali ela é menor na razão das alturas que dão o mesmo y⁺ num tubo do diâmetro da janela com a velocidade do jato, a vazão pela área aberta, e na linha de
entrada. A razão fica entre 1/RAZAO_MAXIMA e 1: células encostadas de alturas muito diferentes estragam a malha onde as duas paredes se encontram. O lado do
núcleo da janela tem o número par de células que deixa a face dela em FACE_DA_JANELA vezes o tamanho relativo do alvo, em diâmetros da janela.

ENTRE A GAIOLA E O CORPO cabem pelo menos FUNDO_MINIMO células, três de cada parede: com menos, os blocos que saem das janelas e da boca da entrada não têm onde
acabar, e a galeria seria só a camada das paredes.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

import numpy as np

from core.cfd import camada_limite, guarnicao, secao_malha
from core.cfd.camada_limite import PrimeiraCelula
from core.cfd.caso_choke import Choke
from core.cfd.caso_malha import CasoMalha
from core.cfd.choke import corpo, linhas
from core.cfd.choke.corpo import Blocos
from core.cfd.choke.linhas import Linhas, Tamanhos
from core.cfd.guarnicao import Medidas
from core.cfd.recorte import Dominio
from core.cfd.secao_malha import Secao
from core.dnv.avisos import ErroEntrada

RAZAO_MAXIMA = 4.0
FACE_DA_JANELA = 3.0
LADO_MINIMO = 6                      # as células do lado do núcleo de uma janela
CAMADAS_DO_FURO = 0.45               # o máximo que as camadas tomam do menor raio dos dois tubos no corpo
FUNDO_MINIMO = 6                     # as células da gaiola ao corpo
FURO_MINIMO_D = 0.2                  # o furo que o corpo precisa abaixo da galeria, em diâmetros dele


@dataclass(frozen=True)
class NoDominio:
    """O choke de um domínio."""

    choke: Choke
    s0: float                        # onde o corpo começa na linha de entrada, no domínio [m]
    s_no: float                      # o eixo da gaiola
    item: int

    @property
    def medidas(self) -> Medidas:
        return self.choke.medidas

    @property
    def fim_do_furo(self) -> float:
        return self.s_no + self.medidas.altura / 2.0 + self.medidas.comprimento_furo

    def corpo_ate(self, reto: float) -> Medidas:
        """As medidas com o furo cortado onde a malha do corpo acaba, com `reto`: até onde, no domínio, o furo é um tubo reto para a malha [m]."""
        m = self.medidas
        sobra = min(reto, self.fim_do_furo) - self.s_no - m.altura / 2.0
        minimo = FURO_MINIMO_D * 2.0 * m.raio_furo
        if sobra < minimo:
            raise ErroEntrada("erro.cfd.choke_furo_curto", valor=m.comprimento_furo * 1.0e3, minimo=(m.comprimento_furo + minimo - sobra) * 1.0e3)
        return replace(m, comprimento_furo=sobra)


def do_dominio(dom: Dominio) -> NoDominio | None:
    """O choke, se o domínio é o de um; ErroEntrada quando as medidas dele não dão uma malha."""
    c = next((c for c in dom.componentes if c.choke is not None), None)
    if c is None:
        return None
    guarnicao.conferir(c.choke.medidas)
    return NoDominio(c.choke, c.s0, c.s_no, c.item)


def celulas_do_lado(tamanho_alvo_d: float) -> int:
    """As do lado do núcleo de uma janela."""
    return max(LADO_MINIMO, 2 * round(math.pi / (8.0 * FACE_DA_JANELA * tamanho_alvo_d)))


def razao_das_janelas(m: Medidas, celula: PrimeiraCelula, y_mais: float, q: float, rho: float, mu: float) -> float:
    """A altura da primeira célula das janelas sobre a das outras paredes. `q`: a vazão [m³/s]."""
    if celula.u_tau is None:
        return 1.0

    def altura(d: float, u: float) -> float:
        return camada_limite.primeira_celula(y_mais=y_mais, h1=None, d=d, d_minimo=d, u=u, rho=rho, mu=mu, d_p=celula.d_p).h1
    na_janela = q / m.area_aberta
    if rho * na_janela * m.d_janela / mu < camada_limite.RE_TURBULENTO:
        return 1.0
    return min(max(altura(m.d_janela, na_janela) / altura(celula.d, celula.u), 1.0 / RAZAO_MAXIMA), 1.0)


def tracar(c: NoDominio, m: CasoMalha, celula: PrimeiraCelula, tamanho: float, n_volta: int, q: float, rho: float, mu: float) -> tuple[Tamanhos, Linhas]:
    """Os tamanhos e as linhas das paredes; o n_lado delas é o da seção dos dois tubos. `n_volta`: as faces que se pedem em volta deles."""
    razao = razao_das_janelas(c.medidas, celula, m.y_mais, q, rho, mu)
    t = Tamanhos(n_volta // 4, celulas_do_lado(m.tamanho_alvo_d), celula.h1, celula.h1 * razao, m.crescimento, tamanho)
    feitas = linhas.tracar(c.medidas, t)
    if feitas is None:
        raise ErroEntrada("erro.cfd.choke_sem_linhas")
    if feitas.n_fundo < FUNDO_MINIMO:
        raise ErroEntrada("erro.cfd.choke_folga_estreita", folga=c.medidas.folga * 1.0e3, n=feitas.n_fundo, minimo=FUNDO_MINIMO, h=celula.h1 * 1.0e3)
    return t, feitas


def em_blocos(m: Medidas, t: Tamanhos, secao: Secao, feitas: Linhas) -> Blocos:
    maximo = corpo.CAMADAS_DA_JANELA * m.raio_janela
    da_janela = secao_malha.dimensionar(4 * t.n_janela, t.h1_janela, t.crescimento, m.raio_janela, maximo, None, corpo.CANTO_DA_JANELA)
    if da_janela is None:
        raise ErroEntrada("erro.cfd.choke_janela_h1", h=t.h1_janela * 1.0e3, maximo=maximo * 1.0e3, d=m.d_janela * 1.0e3)
    return corpo.dividir(m, t, secao, da_janela, feitas)


def referencial(dom: Dominio, c: NoDominio) -> tuple[np.ndarray, np.ndarray]:
    """(a origem [m], os eixos X, Y e Z nas linhas) do choke no domínio (core/cfd/guarnicao.py)."""
    sai = np.array(dom.linha.tangente(c.s_no))
    antes = next(seg for i, seg in enumerate(dom.linha.segmentos) if dom.linha.s[i + 1] == c.s_no)
    x, z = np.array(antes.peca.tangente(antes.comprimento)), -sai
    return np.array(dom.linha.ponto(c.s_no)), np.stack([x, np.cross(z, x), z])
