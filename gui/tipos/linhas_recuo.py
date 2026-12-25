"""As linhas da PAREDE QUE RECUA da análise de CFD: as entradas dela, em que pé a conta está no disco (execucao/estado.ler_recuo), as etapas e o que elas
dizem contra a vida sem o recuo (core/cfd/conferencia_recuo.py)."""
from __future__ import annotations

from datetime import datetime

from core.cfd import caso_disco, conferencia_recuo, recuo
from core.cfd.caso_recuo import NUMERO, PASSO, CasoRecuo
from core.cfd.recuo import MM, Etapa
from core.cfd.recuo_disco import RecuoGravado
from execucao import estado as em_disco
from execucao.estado import EstadoRecuo
from gui.graficos.recuo_cfd import DadosDoRecuo, lugar
from gui.widgets import textos as tx
from gui.widgets.celulas import TradutorDuplo
from gui.widgets.formatacao import motivo_guardado, textos_avisos
from idiomas import Tradutor

Linhas = list[tuple[str, float | str]]
# as chaves de texto (literais: a régua dos idiomas as varre)
CHAVES_POR = {NUMERO: "ui.cfd.recuo.por.numero", PASSO: "ui.cfd.recuo.por.passo"}
CHAVES_FIM = {recuo.HORIZONTE: "ui.cfd.recuo.fim.horizonte", recuo.PERFUROU: "ui.cfd.recuo.fim.perfurou", recuo.ATRAVESSOU: "ui.cfd.recuo.fim.atravessou",
              recuo.LIMITE: "ui.cfd.recuo.fim.limite", recuo.MALHA: "ui.cfd.recuo.fim.malha", caso_disco.PAROU: "ui.cfd.recuo.fim.parou",
              caso_disco.INTERROMPIDO: "ui.cfd.recuo.fim.interrompido"}
COLUNAS = ("ui.cfd.recuo.col.etapa", "ui.cfd.recuo.col.de", "ui.cfd.recuo.col.ate", "ui.cfd.recuo.col.taxa", "ui.cfd.recuo.col.erro",
           "ui.cfd.recuo.col.fundo", "ui.cfd.recuo.col.onde", "ui.cfd.recuo.col.situacao")


def entradas(e: CasoRecuo, t: Tradutor) -> list[tuple[str, str]]:
    """Desligada, só isso: as outras não mudam nada."""
    nome = t("ui.cfd.recuo.ligado")
    if not e.ligado:
        return [(nome, t("ui.cfd.recuo.desligado"))]
    das_etapas = ([(t("ui.cfd.recuo.etapas"), str(e.etapas))] if e.por == NUMERO else
                  [(t("ui.cfd.recuo.passo"), f"{t.numero(e.passo)} {t('ui.cfd.recuo.unidade_passo')}"), (t("ui.cfd.recuo.maximo"), str(e.maximo))])
    return [(nome, t("ui.cfd.recuo.ligado_marca")), (t("ui.cfd.recuo.horizonte"), f"{t.numero(e.horizonte)} {t('unidade.ano')}"),
            (t("ui.cfd.recuo.por"), t(CHAVES_POR[e.por])), *das_etapas,
            (t("ui.cfd.recuo.espessura"), t("ui.cfd.recuo.sem_espessura") if e.espessura is None else f"{t.numero(e.espessura)} mm")]


def quando(g: RecuoGravado) -> str:
    """A data e a hora do registro, no fuso da máquina."""
    return datetime.fromisoformat(g.criada).astimezone().strftime("%Y-%m-%d %H:%M")


def do_fim(g: RecuoGravado) -> tx.Chave:
    """Como a conta acabou, por extenso: chave e campos, para a tela e o Messages."""
    campos: dict[str, object] = {"n": len(g.etapas), "tempo": g.tempo, "quando": quando(g)}
    if g.motivo is not None:
        campos["motivo"] = motivo_guardado(g.motivo)
    return tx.chave(CHAVES_FIM[g.fim], **campos)


def situacao(lido: EstadoRecuo, t: Tradutor) -> str:
    if lido.situacao == em_disco.NAO_CALCULADA:
        return t("ui.cfd.recuo.nao_calculada")
    if lido.situacao == em_disco.ILEGIVEL:
        return t("ui.cfd.disco.ilegivel", motivo=lido.motivo)
    if lido.situacao == em_disco.DE_OUTRAS:
        return t("ui.cfd.recuo.de_outras", quando=quando(lido.gravado))
    return do_fim(lido.gravado).em(t)


def etapas(d: DadosDoRecuo, t: TradutorDuplo) -> list[list[float | str]]:
    """As linhas da tabela, nas COLUNAS."""
    return [[str(i), e.inicio, e.fim, e.mais_rapido.valor / MM, 100.0 * e.erro, e.mais_fundo.valor / MM, lugar(d, e.mais_fundo, t), _falta(e, t)]
            for i, e in enumerate(d.gravado.etapas, start=1)]


def _falta(e: Etapa, t: Tradutor) -> str:
    faltas = [t(chave) for falta, chave in ((not e.convergiu, "ui.cfd.recuo.nao_convergiu"), (not e.assentou, "ui.cfd.recuo.nao_assentou")) if falta]
    return "; ".join(faltas) if faltas else t("ui.cfd.recuo.assentou")


def secoes(d: DadosDoRecuo, t: TradutorDuplo) -> dict[str, Linhas]:
    """A aba Results e o relatório: como a conta acabou, o lugar mais fundo contra a parede que não recua, e as etapas."""
    g, espessura, sem = d.gravado, d.conta.entradas.recuo.espessura, conferencia_recuo.sem_recuo(d.conta, d.gravado)
    fundo, erro = g.etapas[-1].mais_fundo, recuo.erro_das_etapas(g.historia)
    resumo: Linhas = [(t("ui.cfd.disco.situacao_recuo"), do_fim(g).em(t)), (t("ui.cfd.recuo.num.tempo"), g.tempo),
                      (t("ui.cfd.recuo.num.fundo"), fundo.valor / MM), (t("ui.cfd.recuo.num.onde"), lugar(d, fundo, t))]
    if g.furo is not None and g.furo.face != fundo.face:
        resumo += [(t("ui.cfd.recuo.num.furo"), lugar(d, g.furo, t)), (t("ui.cfd.recuo.num.fundo_no_furo"), g.furo.valor / MM)]
    if espessura is not None:
        resumo.append((t("ui.cfd.recuo.num.espessura"), espessura))
    resumo += [(t("ui.cfd.recuo.num.taxa_sem"), sem.taxa), (t("ui.cfd.recuo.num.perda_sem"), sem.perda)]
    if sem.vida is not None:
        resumo.append((t("ui.cfd.recuo.num.vida_sem"), sem.vida))
    resumo.append((t("ui.cfd.recuo.num.taxa_empirica"), sem.empirico))
    if erro is not None:
        resumo.append((t("ui.cfd.recuo.num.erro_etapas"), 100.0 * erro))
    resumo.append((t("ui.cfd.recuo.num.na_malha"), 100.0 * g.etapas[-1].mostrado))
    resumo += [(t("ui.cfd.num.aviso", n=i), texto) for i, texto in enumerate(textos_avisos(conferencia_recuo.avisos(g), t), start=1)]
    das_etapas: Linhas = []
    for i, e in enumerate(g.etapas, start=1):
        das_etapas += [(t("ui.cfd.recuo.num.etapa_taxa", n=i, de=e.inicio, ate=e.fim), e.mais_rapido.valor / MM),
                       (t("ui.cfd.recuo.num.etapa_fundo", n=i, ate=e.fim), e.mais_fundo.valor / MM)]
    return {t("ui.cfd.sec.recuo"): resumo, t("ui.cfd.sec.recuo_etapas"): das_etapas}
