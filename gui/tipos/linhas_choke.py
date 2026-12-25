"""As linhas de um CHOKE na análise de CFD: as medidas dele nas entradas (core/cfd/caso_choke.py), na conferência do corte as que saem delas, e a erosão de cada
parte dele (core/cfd/erosao_por_parte.py), com o lugar de cada ponto dito pela parte, pela altura e, numa janela, por qual ela é."""
from __future__ import annotations

import math

from core.analises import Analise
from core.cfd import resultado_areia
from core.cfd.caso_choke import COMPRIMENTOS, GALERIA, CasoChoke
from core.cfd.choke.superficies import ENTRADA, NA_GALERIA
from core.cfd.dominio import ResultadoCFD
from core.cfd.pontos_erosao import PontoErosao
from core.dnv.componentes import saidas
from gui.graficos.erosao_cfd import DadosDaErosao
from gui.tipos.linhas_base import isolado
from gui.widgets.formatacao import unidade
from gui.widgets.partes import nome, onde
from idiomas import Tradutor

Linhas = list[tuple[str, float | str]]
CAMPOS = ("altura", "l_furo", "d_saida", "alfa_saida", "d_furo", "n_janelas", "n_fileiras", "d_janela", "passo", "base", "giro", "abertura")
# o que vale no lugar de uma medida que não se deu
SEM_ELA = {"altura": "ui.cfd.choke.da_erosao", "base": "ui.cfd.choke.no_meio", "d_saida": "ui.cfd.choke.a_do_furo"}


def usa_choke(base: Analise | None) -> bool:
    """A base é a galeria de um choke: a análise de erosão não tem as medidas da guarnição dele."""
    return isolado(base) == GALERIA


def entradas(e: CasoChoke, t: Tradutor) -> list[tuple[str, str]]:
    linhas = []
    for campo in CAMPOS:
        if (campo == "passo" and e.n_fileiras == 1) or (campo == "alfa_saida" and not e.tem_cone):
            continue
        valor = getattr(e, campo)
        unidade = " m" if campo in COMPRIMENTOS else "" if isinstance(valor, int) else " °"
        texto = t(SEM_ELA.get(campo, "ui.cfd.choke.falta")) if valor is None else f"{t.numero(valor)}{unidade}"
        linhas.append((t("ui.cfd.choke." + campo), texto))
    return linhas


def conferencia(res: ResultadoCFD, t: Tradutor) -> Linhas:
    choke = next((c.choke for c in res.dominio.componentes if c.choke is not None), None)
    if choke is None:
        return []
    m = choke.medidas
    vazao = res.comprimentos.u * math.pi * m.d ** 2 / 4.0
    linhas: Linhas = [(t("ui.cfd.choke.conf.d_corpo"), 2.0 * m.raio_corpo), (t("ui.cfd.choke.conf.area_aberta"), m.area_aberta),
                      (t("ui.cfd.choke.conf.fileiras_abertas"), sum(map(m.parte_aberta, range(m.n_fileiras)))),
                      (t("ui.cfd.choke.conf.u_janelas"), vazao / m.area_aberta), (t("ui.cfd.choke.conf.u_furo"), vazao / (math.pi * m.raio_furo ** 2))]
    if choke.cone > 0.0:
        linhas.append((t("ui.cfd.choke.conf.cone"), choke.cone))
    return linhas


# ---- a erosão de cada parte -----------------------------------------------------------------------------------------------------------------------
def do_ponto(res: ResultadoCFD, p: PontoErosao, t: Tradutor) -> Linhas:
    """No lugar da distância à entrada e do ângulo em volta do tubo."""
    return [(t("ui.cfd.choke.lugar"), onde(res, p, t)),
            (t("ui.cfd.areia.num.volta" if p.parte == ENTRADA else "ui.cfd.choke.volta"), p.volta)]


def por_parte(d: DadosDaErosao, t: Tradutor) -> Linhas:
    """A seção da aba Results; também a das partes de uma tira da carcaça."""
    linhas: Linhas = []
    for p in d.gravada.numeros.partes:
        dela = nome(p.parte, t)
        for chave, x in (("ui.cfd.choke.maior", p.maior), ("ui.cfd.choke.media", p.media)):
            perda = resultado_areia.perda(x, d.conta.caso)
            linhas += [(f"{dela}: {t(chave)} [{unidade(u, t)}]", valor) for u, valor in (("mm/ton", perda.mm_ton), ("mm/ano", perda.mm_ano))
                       if valor is not None]
        linhas.append((f"{dela}: {t('ui.cfd.choke.choques')}", str(p.choques)))
    return linhas


def contra_o_empirico(d: DadosDaErosao, t: Tradutor) -> str:
    """O texto de baixo da tabela dos pontos: o modelo empírico é o da galeria."""
    na_galeria = max(p.maior for p in d.gravada.numeros.partes if p.parte in NA_GALERIA)
    return t("ui.cfd.choke.empirico", valor=d.conta.alvo.e_lm_mm_ton, galeria=saidas.mm_por_ton(na_galeria))
