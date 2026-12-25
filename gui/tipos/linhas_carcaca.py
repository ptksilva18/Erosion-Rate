"""As linhas da CARCAÇA EXATA na análise de CFD: as medidas dela nas entradas (core/cfd/caso_carcaca.py), o que a malha fez delas na conferência do corte, e, na
erosão, a parte da tira em que está cada ponto e o fator de geometria que o CFD dá, em cada um dos dois discos (core/cfd/carcaca/fator.py)."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from core.analises import TIPO_RISER, Analise
from core.cfd import caso_carcaca, resultado_areia
from core.cfd.carcaca import fator, no_duto
from core.cfd.carcaca.malha_carcaca import MalhaComCarcaca
from core.cfd.caso_carcaca import CasoCarcaca
from core.cfd.dominio import ResultadoCFD
from core.cfd.pontos_erosao import PontoErosao
from core.dnv.avisos import ErroEntrada
from core.dnv.componentes import saidas
from core.geometria import riser
from core.geometria.camadas import tira
from core.geometria.riser import Camada
from gui.graficos.erosao_cfd import DadosDaErosao
from gui.tipos.linhas_base import isolado
from gui.widgets import texto_camadas
from gui.widgets.formatacao import unidade
from gui.widgets.partes import nome
from idiomas import Tradutor

Linhas = list[tuple[str, float | str]]


# ---- as entradas ---------------------------------------------------------------------------------------------------------------------------------------
def usa_carcaca(base: Analise | None) -> bool:
    """A base é um duto flexível: um componente isolado ou um riser."""
    return isolado(base) == caso_carcaca.FLEXIVEL or (base is not None and base.tipo == TIPO_RISER)


def do_riser(base: Analise | None) -> Camada | None:
    """A camada da carcaça da análise do riser de base; None sem ela, ou com um riser cujas entradas não se leem."""
    if base is None or base.tipo != TIPO_RISER:
        return None
    try:
        return no_duto.da_base(riser.validar(base.entradas).camadas)
    except ErroEntrada:
        return None


def estado(camada: Camada | None, t: Tradutor) -> str:
    """Se há todas as medidas da tira de que a malha precisa."""
    if camada is None or camada.dados is None:
        return t("ui.cfd.carcaca.ent.falta")
    faltam = tira.faltam(camada.dados)
    return t("ui.camada.estado.faltam", n=len(faltam)) if faltam else t("ui.camada.estado.completos")


def entradas(e: CasoCarcaca, base: Analise | None, t: Tradutor) -> list[tuple[str, str]]:
    linhas = [(t("ui.cfd.carcaca.ent.exata"), t("ui.prop.sim") if e.exata else t("ui.prop.nao"))]
    if not e.exata:
        return linhas
    dela = do_riser(base)
    if dela is not None:
        linhas.append((t("ui.cfd.carcaca.dados"), t("ui.cfd.carcaca.ent.do_riser")))
    else:
        espessura = t("ui.cfd.carcaca.ent.falta") if e.camada is None else f"{t.numero(e.camada.espessura_mm)} mm"
        dados = "" if e.camada is None or e.camada.dados is None else f" · {texto_camadas.informados(e.camada.dados, t)}"
        linhas += [(t("ui.cfd.carcaca.espessura"), espessura), (t("ui.cfd.carcaca.dados"), estado(e.camada, t) + dados)]
    linhas += [(t("ui.cfd.carcaca.ent.passo_em", s=s), f"{t.numero(passo)} mm") for s, passo in e.passos]
    return [*linhas, (t("ui.cfd.carcaca.tamanho"), f"{t.numero(e.tamanho)} °"),
            (t("ui.cfd.carcaca.disco"), t("ui.cfd.automatico") if e.disco_mm is None else f"{t.numero(e.disco_mm)} mm")]


# ---- a malha --------------------------------------------------------------------------------------------------------------------------------------------
def conferencia(res: ResultadoCFD, t: Tradutor) -> Linhas:
    malha = res.malha
    if not isinstance(malha, MalhaComCarcaca):
        return []
    x, dom = malha.enrolado.encaixe, malha.dominio
    passos = malha.passo.em(malha.tubo_da_carcaca.estacoes[x.k0 + x.liso:x.k0 + x.estacoes - x.liso + 1])
    menor, maior = malha.folga
    tiras = malha.passo.tiras(np.array([dom.s0_alvo, dom.s1_alvo]))
    return [(t("ui.cfd.carcaca.conf.passo_menor"), float(passos.min()) * 1.0e3), (t("ui.cfd.carcaca.conf.passo_maior"), float(passos.max()) * 1.0e3),
            (t("ui.cfd.carcaca.conf.folga_menor"), menor), (t("ui.cfd.carcaca.conf.folga_maior"), maior),
            (t("ui.cfd.carcaca.conf.vao"), malha.enrolado.molde.vao.molhada.perfil.profundidade), (t("ui.cfd.carcaca.conf.tiras"), float(tiras[1] - tiras[0]))]


# ---- a erosão -------------------------------------------------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class _Medida:
    """A maior erosão num dos dois discos, e o fator de geometria que ela dá."""

    disco: float             # o diâmetro dele [mm]
    e_lm: float              # [m/kg]
    fator: float             # [-]


def _medidas(d: DadosDaErosao) -> tuple[_Medida, _Medida] | None:
    """No disco do tamanho do duto e no da tira, as duas no alvo, que é o que o modelo empírico calcula: o pico pode estar numa tira logo depois dele. None
    sem erosão nas tiras do alvo, ou com uma base que não a dá."""
    n, empirico = d.gravada.numeros, d.conta.alvo.e_lm_mm_ton
    da_tira = max((p.maior for p in n.partes), default=0.0)
    if n.no_duto is None or not da_tira > 0.0 or not empirico > 0.0:
        return None
    return tuple(_Medida(1.0e3 * disco, e_lm, fator.do_cfd(d.conta.caso, saidas.mm_por_ton(e_lm), empirico))
                 for disco, e_lm in ((n.no_duto.disco, n.no_duto.e_lm), (2.0 * resultado_areia.raio_do_disco(d.conta), da_tira)))


def fatores(d: DadosDaErosao, t: Tradutor) -> Linhas:
    medidas = _medidas(d)
    if medidas is None:
        return []
    do_duto, da_tira = medidas
    perda = resultado_areia.perda(do_duto.e_lm, d.conta.caso)
    return [*((t("ui.cfd.carcaca.no_disco", d=do_duto.disco, u=unidade(u, t)), valor)
              for u, valor in (("mm/ton", perda.mm_ton), ("mm/ano", perda.mm_ano), ("mm", perda.mm)) if valor is not None),
            (t("ui.cfd.carcaca.no_disco_erro", d=do_duto.disco), 100.0 * d.gravada.numeros.no_duto.erro),
            *((t("ui.cfd.carcaca.fator", d=m.disco), m.fator) for m in (do_duto, da_tira)),
            (t("ui.cfd.carcaca.fator_base"), d.conta.caso.gf_carcaca)]


def contra_o_empirico(d: DadosDaErosao, t: Tradutor) -> str:
    """O texto de baixo da tabela dos pontos; vazio sem os fatores."""
    medidas, empirico = _medidas(d), d.conta.alvo.e_lm_mm_ton
    if medidas is None:
        return ""
    do_duto, da_tira = medidas
    return t("ui.cfd.carcaca.empirico", gf=d.conta.caso.gf_carcaca, valor=empirico, liso=fator.sem_ele(d.conta.caso, empirico),
             d_duto=do_duto.disco, no_duto=saidas.mm_por_ton(do_duto.e_lm), fator_duto=do_duto.fator,
             d_tira=da_tira.disco, pico=saidas.mm_por_ton(da_tira.e_lm), fator_tira=da_tira.fator)


def do_ponto(p: PontoErosao, t: Tradutor) -> Linhas:
    return [(t("ui.cfd.areia.num.s"), p.s), (t("ui.cfd.areia.num.volta"), p.volta), (t("ui.cfd.carcaca.onde"), nome(p.parte, t))]
