"""As linhas da análise de CFD (core/cfd/dominio.py): o nome de um ponto quente, as entradas, o resumo (o alvo e o corte) e
as seções da aba Results (o registro, os comprimentos com a origem de cada um, as peças do domínio e a conferência)."""
from __future__ import annotations

import math

from core.analises import TIPO_EROSAO, TIPO_RISER, Analise
from core.cfd.alvo import PontoQuente
from core.cfd.caso_cfd import COMPONENTE, PONTO, CasoCFD, Identidade
from core.cfd.cordao import SOLDAS
from core.cfd.dominio import ResultadoCFD
from core.cfd.linha_centro import RISER
from core.cfd.recorte import Peca
from core.dnv.riser import ResultadoRiser
from core.geometria.rota import ItemRota
from gui.tipos import linhas_areia, linhas_carcaca, linhas_choke, linhas_escoamento, linhas_haste, linhas_malha, linhas_recuo, linhas_tempo
from gui.tipos.linhas_base import componentes, isolado
from gui.widgets.formatacao import nome_item_rota, unidade
from idiomas import Tradutor

Linhas = list[tuple[str, float | str]]
MAXIMO_NA_LISTA = 200   # um riser pode ter milhares de pontos: a lista da janela e a legenda param aqui; a aba Results, não


def nome_do_lugar(identidade: Identidade, t: Tradutor, fim: int | None = None) -> str:
    """O lugar de um ponto quente na base: «Tubo reto 1–2», «Nó 2 — Curva», «Ponto 34 do perfil» ou o componente.
    `fim`: o nó em que o trecho acaba (o seguinte, sem ele)."""
    if identidade.tipo == PONTO:
        return t("ui.cfd.lugar.ponto", n=identidade.inicio)
    if identidade.tipo == COMPONENTE:
        return t("componente." + identidade.componente)
    return nome_item_rota(ItemRota(identidade.tipo, identidade.inicio, fim if fim is not None else identidade.inicio + 1,
                                   identidade.componente), t)


def nome_do_ponto(p: PontoQuente, t: Tradutor) -> str:
    return f"#{p.posicao} · {nome_do_lugar(p.identidade, t, p.fim)}"


def pelo_raio(res: ResultadoCFD) -> bool:
    """A ordem do registro é a do raio: o riser com o MBR de projeto, em que a perda é uma só para a linha inteira."""
    return isinstance(res.base, ResultadoRiser) and not res.base.pontos


def linhas_do_registro(res: ResultadoCFD, t: Tradutor) -> list[tuple[PontoQuente, str, float | None, str]]:
    """(o ponto, o nome dele com a grandeza, o valor, a unidade) de cada ponto, na ordem: a perda anual; sem areia, a
    relativa; com a ordem do raio, o raio."""
    if pelo_raio(res):
        return [(p, f"{nome_do_ponto(p, t)} — {t('ui.cfd.raio')}", p.raio, "m") for p in res.registro]
    if all(p.e_ly_mm_ano is None for p in res.registro):
        return [(p, f"{nome_do_ponto(p, t)} — {t('res.e_lm_mm_ton')}", p.e_lm_mm_ton, unidade("mm/ton", t))
                for p in res.registro]
    return [(p, f"{nome_do_ponto(p, t)} — {t('res.e_ly_mm_ano')}", p.e_ly_mm_ano, unidade("mm/ano", t))
            for p in res.registro]


def _em_diametros(valor: float | None, t: Tradutor) -> str:
    return t("ui.cfd.automatico") if valor is None else f"{t.numero(valor)} D"


def entradas(e: CasoCFD, t: Tradutor) -> list[tuple[str, str]]:
    return [(t("ui.cfd.alvo"), t("ui.cfd.alvo_automatico") if e.alvo is None else nome_do_lugar(e.alvo, t)),
            (t("ui.cfd.n_tempos"), t.numero(e.n_tempos)),
            (t("ui.cfd.l_reciclo"), f"{t.numero(e.l_reciclo_d)} D"),
            (t("ui.cfd.l_montante"), _em_diametros(e.l_montante_d, t)),
            (t("ui.cfd.l_jusante"), _em_diametros(e.l_jusante_d, t)),
            (t("ui.cfd.l_alvo"), _em_diametros(e.l_alvo_d, t)), *linhas_malha.entradas(e.malha, t),
            *linhas_escoamento.entradas(e.escoamento, t), *linhas_tempo.entradas(e.tempo, t), *linhas_areia.entradas(e.areia, t),
            *linhas_recuo.entradas(e.recuo, t)]


def usa_deflexao(base: Analise | None) -> bool:
    """A base é uma curva sozinha, de aço ou de duto flexível: a análise de erosão não tem a deflexão dela."""
    return isolado(base) in ("curva", "flexivel")


def usa_perna(base: Analise | None) -> bool:
    """A base tem um tê cego: nenhuma análise tem o comprimento da perna cega."""
    return "te_cego" in componentes(base)


def usa_cordao(base: Analise | None) -> bool:
    """A base tem uma solda: a análise de erosão tem a altura e o ângulo do cordão, mas cada modelo só usa um dos dois."""
    return not componentes(base).isdisjoint(SOLDAS)


def usa_sentido(base: Analise | None) -> bool:
    """A base é um riser: o perfil não diz para que lado se escoa."""
    return base is not None and base.tipo == TIPO_RISER


def usa_posicao(base: Analise | None) -> bool:
    """A base é um componente sozinho: a análise de erosão não diz como ele está em relação à gravidade."""
    return base is not None and base.tipo == TIPO_EROSAO


def entradas_da_base(e: CasoCFD, base: Analise | None, t: Tradutor) -> list[tuple[str, str]]:
    """As entradas que só valem com certas bases; com as outras, a janela não as mostra e a conta não as usa."""
    linhas = []
    if usa_deflexao(base):
        linhas.append((t("ui.cfd.deflexao"), f"{t.numero(e.deflexao)} °"))
    if usa_sentido(base):
        linhas.append((t("ui.cfd.sentido"), t("ui.cfd.sentido." + e.sentido)))
    if usa_perna(base):
        linhas.append((t("ui.cfd.perna_cega"), f"{t.numero(e.perna_cega_d)} D"))
    if usa_cordao(base):
        da_base = t("ui.cfd.cordao.da_base")
        linhas += [(t("ui.cfd.h_cordao"), da_base if e.h_cordao is None else f"{t.numero(e.h_cordao)} m"),
                   (t("ui.cfd.alfa_cordao"), da_base if e.alfa_cordao is None else f"{t.numero(e.alfa_cordao)} °")]
    if linhas_haste.usa_haste(base):
        linhas += linhas_haste.entradas(e, t)
    if linhas_choke.usa_choke(base):
        linhas += linhas_choke.entradas(e.choke, t)
    if linhas_carcaca.usa_carcaca(base):
        linhas += linhas_carcaca.entradas(e.carcaca, base, t)
    if usa_posicao(base):
        linhas.append((t("ui.cfd.areia.posicao"), t(linhas_areia.CHAVES_POSICAO[e.areia.posicao])))
    return linhas


def com_partes(res: ResultadoCFD | None) -> bool:
    """A parede-alvo tem partes com nome: um choke, ou um duto com a carcaça exata."""
    return res is not None and (any(c.choke is not None for c in res.dominio.componentes) or (res.malha is not None and res.malha.disco_da_tira is not None))


def resumo(res: ResultadoCFD, t: Tradutor) -> Linhas:
    """O alvo, por que ele, onde o impacto se espera e o tamanho do corte."""
    p, dom = res.alvo, res.dominio
    return [(t("ui.cfd.res.alvo"), nome_do_ponto(p, t)),
            (t("ui.cfd.res.motivo"), t("ui.cfd.motivo." + p.motivo)),
            (t("ui.cfd.res.parede"), t("ui.cfd.parede." + p.parede)),
            (t("ui.cfd.res.montante"), dom.l_montante),
            (t("ui.cfd.res.l_alvo"), dom.l_alvo),
            (t("ui.cfd.res.jusante"), dom.l_jusante),
            (t("ui.cfd.res.total"), dom.linha.comprimento)]


def _comprimentos(res: ResultadoCFD, t: Tradutor) -> Linhas:
    c, dom = res.comprimentos, res.dominio
    linhas: Linhas = [(t("ui.cfd.comp.reciclo"), c.l_reciclo), (t("ui.cfd.comp.folga"), c.l_folga),
                      (t("ui.cfd.comp.particula"), c.l_particula), (t("ui.cfd.comp.minimo"), c.l_minimo)]
    if res.entradas.l_montante_d is not None:
        linhas.append((t("ui.cfd.comp.pedido_montante"), c.l_montante))
    linhas += [(t("ui.cfd.res.montante"), dom.l_montante), (t("ui.cfd.comp.piso"), c.l_piso)]
    if res.entradas.l_jusante_d is not None:
        linhas.append((t("ui.cfd.comp.pedido_jusante"), c.l_jusante))
    linhas.append((t("ui.cfd.res.jusante"), dom.l_jusante))
    if c.l_desenvolvimento is not None:
        linhas.append((t("ui.cfd.comp.desenvolvimento"), c.l_desenvolvimento))
    if dom.fora is not None:
        linhas.append((t("ui.cfd.comp.fora", componente=dom.fora.chave, n=dom.fora.numero), dom.distancia_fora))
    return linhas


def _nome_da_peca(numero: int, peca: Peca, t: Tradutor) -> str:
    nome = f"{numero}. {t('ui.cfd.peca.' + peca.tipo)}"
    if peca.d0 != peca.d1:
        return f"{nome} {t('ui.cfd.peca.diametros', d0=peca.d0, d1=peca.d1)}"
    if math.isfinite(peca.raio):
        chave = "ui.cfd.peca.menor_raio" if peca.tipo == RISER else "ui.cfd.peca.raio"
        return f"{nome} {t(chave, r=peca.raio)}"
    return nome


def _conferencia(res: ResultadoCFD, t: Tradutor) -> Linhas:
    c = res.comprimentos
    linhas: Linhas = []
    if res.alvo.raio is not None:
        linhas += [(t("ui.cfd.conf.raio_conta"), res.alvo.raio), (t("ui.cfd.conf.menor_raio"), res.menor_raio)]
    for te in (k for k in res.dominio.componentes if k.fundo is not None):
        linhas.append((t("ui.cfd.conf.fundo") if te.numero is None else t("ui.cfd.conf.fundo_no", n=te.numero), te.fundo))
    cordao = next((k.cordao for k in res.dominio.componentes if k.cordao is not None), None)   # o mesmo em todas as soldas
    if cordao is not None:
        linhas += [(t("ui.cfd.conf.h_cordao"), cordao.altura), (t("ui.cfd.conf.alfa_cordao"), cordao.angulo_graus),
                   (t("ui.cfd.conf.largura_cordao"), cordao.largura)]
    linhas += linhas_haste.conferencia(res, t) + linhas_choke.conferencia(res, t) + linhas_carcaca.conferencia(res, t)
    x, y, z = res.alvo.lugar
    linhas += [(t("ui.cfd.conf.lugar", eixo="x"), x), (t("ui.cfd.conf.lugar", eixo="y"), y),
               (t("ui.cfd.conf.lugar", eixo="z"), z), (t("ui.cfd.conf.u"), c.u), (t("ui.cfd.conf.re_d"), c.re_d),
               (t("ui.cfd.conf.re_p"), c.re_p), (t("ui.cfd.conf.tau"), c.tau), (t("ui.cfd.conf.tempo"), c.tempo)]
    return linhas


def secoes(res: ResultadoCFD, t: Tradutor) -> dict[str, Linhas]:
    registro: Linhas = [(f"{nome} [{u}]", valor) for _p, nome, valor, u in linhas_do_registro(res, t) if valor is not None]
    return {t("ui.cfd.sec.alvo"): resumo(res, t),
            t("ui.cfd.sec.registro"): registro,
            t("ui.cfd.sec.comprimentos"): _comprimentos(res, t),
            t("ui.cfd.sec.pecas"): [(_nome_da_peca(i, peca, t), peca.s1 - peca.s0)
                                    for i, peca in enumerate(res.dominio.pecas(), start=1)],
            t("ui.cfd.sec.conferencia"): _conferencia(res, t)}
