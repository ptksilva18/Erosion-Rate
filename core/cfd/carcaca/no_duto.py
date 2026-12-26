"""A CARCAÇA NO DUTO DA ANÁLISE: das medidas dela (core/cfd/caso_carcaca.py, ou a camada do riser de base) à malha do domínio cortado.

O PASSO dado em alguns lugares conta-se do começo do alvo; aqui ele passa ao s do domínio, que se conta da entrada.

AS ESTAÇÕES do tubo são as da caixa em que a carcaça entra (core/cfd/carcaca/projeto.py) e, no furo liso de cada ponta, as que crescem do tamanho das da
caixa ao do tubo (core/cfd/estacoes.py). O alvo começa e acaba na estação mais perto de cada ponta dele: uma obrigatória ali partiria uma tira.

A FOLGA de cada vão confere-se em toda a volta e em todo o comprimento. A carcaça acompanha a linha de centro, e numa curva o vão abre no extradorso e fecha
no intradorso: fora do que o intertravamento deixa, essa curva ou esse passo não são os de uma carcaça inteira, e a malha é recusada, com o lugar e a folga.
"""
from __future__ import annotations

from collections.abc import Callable, Sequence

import numpy as np

from core.cfd import estacoes
from core.cfd.camada_limite import PrimeiraCelula
from core.cfd.carcaca import projeto
from core.cfd.carcaca.malha_carcaca import MalhaComCarcaca
from core.cfd.carcaca.passo import Passo
from core.cfd.carcaca.projeto import Carcaca
from core.cfd.caso_carcaca import CasoCarcaca
from core.cfd.caso_malha import CasoMalha
from core.cfd.estacoes import Faixa
from core.cfd.malha_tubo import Tubo
from core.cfd.pernas import Perna, alvo_na_perna
from core.cfd.recorte import Dominio
from core.dnv.avisos import Aviso, ErroEntrada
from core.dnv.caso import Caso
from core.geometria.camadas import conferencia, medidas
from core.geometria.camadas.dados import Tira, param
from core.geometria.camadas.tira import RENTE
from core.geometria.riser import CARCACA, Camada

MM = 1.0e-3
FACES_MAXIMO = 20_000_000          # as da parede, contadas como um tubo liso com as mesmas estações: um passo digitado errado não pode prender o programa


# ---- a carcaça -------------------------------------------------------------------------------------------------------------------------------------------
def da_base(camadas: Sequence[Camada]) -> Camada | None:
    """A do riser de base, quando ele tem as camadas."""
    return next((c for c in camadas if c.tipo == CARCACA), None)


def do_caso(caso: Caso, entradas: CasoCarcaca, do_riser: Camada | None, s0_alvo: float) -> tuple[Carcaca, list[Aviso]]:
    """`caso`: o da análise de erosão; `do_riser`: a de `da_base`; `s0_alvo`: onde o alvo começa, no domínio [m]. ErroEntrada quando falta uma medida."""
    camada = entradas.camada if do_riser is None else do_riser
    if camada is None or camada.dados is None:
        raise ErroEntrada("erro.cfd.carcaca_sem_dados" if do_riser is None else "erro.cfd.carcaca_sem_dados_no_riser")
    tira = camada.dados
    medida = medidas.medir(tira, caso.d / MM, camada.espessura_mm, 1)
    if medida.perfil is None:
        raise ErroEntrada("erro.cfd.carcaca_falta", param=param(Tira, medida.faltam[0]), n=len(medida.faltam))
    passo = Passo(tira.passo, tira.entradas, medida.d_medio, tuple((s0_alvo + distancia, valor) for distancia, valor in entradas.passos))
    # num riser com as camadas a conta dele já conferiu a espessura da tira com a da análise de erosão
    avisos = conferencia.conferir(caso.d, (camada,), caso.t_fita_mm) if do_riser is None else []
    return Carcaca(medida.perfil, passo, tira.sentido, tira.frente, tira.folga_min, tira.folga_max, medida.escondido), avisos


# ---- a malha ---------------------------------------------------------------------------------------------------------------------------------------------
def _mais_perto(s: np.ndarray, x: float) -> int:
    return int(np.abs(s - x).argmin())


def _conferir_as_folgas(malha: MalhaComCarcaca, c: Carcaca, s0_alvo: float) -> None:
    kappa, e, folga = malha.lugar.folgas()
    sobra = RENTE * c.perfil.p
    for qual, passou in ((int(folga.argmin()), folga.min() < c.folga_min - sobra), (int(folga.argmax()), folga.max() > c.folga_max + sobra)):
        if passou:
            raise ErroEntrada("erro.cfd.carcaca_folga", folga=float(folga[qual]), minimo=c.folga_min, maximo=c.folga_max,
                              s=float(malha.lugar.onde(kappa[qual:qual + 1], e[qual:qual + 1])[0]) - s0_alvo)


def malha(dom: Dominio, perna: Perna, c: Carcaca, m: CasoMalha, celula: Callable[[float | None], PrimeiraCelula], n_volta: int,
          faixas: Callable[[float], list[Faixa]], tamanho: float, d_p: float) -> MalhaComCarcaca:
    """`celula`: a primeira célula com a altura dada, ou a que as entradas pedem; `n_volta`: as faces em volta que elas pedem; `faixas`: as dos tamanhos ao
    longo do duto com a altura dada; `tamanho`: o lado das faces nas tiras [rad]; `d_p` em metros."""
    linha = perna.linha
    raio = perna.parede.menor_raio
    p = projeto.projetar(c, tamanho, m.crescimento, celula, n_volta, raio, d_p)
    comprimento = linha.comprimento
    estimadas = comprimento / (float(c.passo.em(np.array([0.0, comprimento, *(s for s, _ in c.passo.pontos)])).min()) / p.molde.colunas) * p.secao.n_volta
    if estimadas > FACES_MAXIMO:
        raise ErroEntrada("erro.cfd.carcaca_faces", n=estimadas / 1.0e6, maximo=FACES_MAXIMO / 1.0e6)
    caixa = projeto.caixa(c, p, comprimento, raio)
    na_caixa = caixa.estacoes
    das_pontas = [Faixa(float(na_caixa[0]), float(na_caixa[0]), float(na_caixa[1] - na_caixa[0])),
                  Faixa(float(na_caixa[-1]), float(na_caixa[-1]), float(na_caixa[-1] - na_caixa[-2]))]
    tamanhos = [*faixas(p.celula.h1), *das_pontas]
    s = np.concatenate([estacoes.distribuir(tamanhos, m.crescimento, [0.0, float(na_caixa[0])]), na_caixa[1:-1],
                        estacoes.distribuir(tamanhos, m.crescimento, [float(na_caixa[-1]), comprimento])])
    k0 = _mais_perto(s, float(na_caixa[0]))
    alvo = alvo_na_perna(perna, dom)
    a, b = (_mais_perto(s, x) for x in alvo)
    tubo = Tubo(perna.varredura, p.secao, s, perna.parede, a, max(b, a + 1))
    tri = perna.varredura.triedros(np.array([0.0]))[0]
    giro = float(np.cross(tri[2], tri[3]) @ tri[1])
    feita = MalhaComCarcaca(dom, p.celula, p.secao, (tubo,), (), 0, projeto.enrolar(c, p, k0, caixa, giro), c.passo,
                            c.escondido)
    _conferir_as_folgas(feita, c, dom.s0_alvo)
    return feita


def avisos(m: CasoMalha) -> list[Aviso]:
    """O das camadas pedidas, que com a carcaça saem da folga do vão."""
    return [] if m.camadas is None else [Aviso("aviso.cfd.carcaca_camadas", {"n": m.camadas})]


__all__ = ("avisos", "da_base", "do_caso", "malha")
