"""As linhas da AREIA e da EROSÃO POR IMPACTO da análise de CFD: as entradas dela, em que pé ela está no disco (execucao/estado.py), os pontos
de maior erosão contra o modelo empírico, o estudo de malha, e o andamento enquanto as partículas andam. As da face da ponta de uma sonda estão em
gui/tipos/linhas_haste.py; as das partes de um choke, em gui/tipos/linhas_choke.py; as da carcaça exata, em gui/tipos/linhas_carcaca.py."""
from __future__ import annotations

from datetime import datetime

from core.cfd import caso_disco, conferencia_erosao, erosao_disco, estudo_malha, gravidade, resultado_areia, ricochete
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_disco import EscoamentoGravado
from core.cfd.choke.superficies import NA_GALERIA
from core.cfd.erosao_disco import ErosaoGravada
from core.cfd.pontos_erosao import PontoErosao
from core.dnv.componentes import saidas
from execucao import estado as em_disco
from execucao.estado import EstadoErosao
from execucao.simular_areia import Andamento
from gui.graficos import erosao_cfd as grafico
from gui.graficos.erosao_cfd import DadosDaErosao
from gui.tipos import linhas_carcaca, linhas_choke, linhas_haste
from gui.tipos.linhas_escoamento import duracao
from gui.widgets.celulas import TradutorDuplo
from gui.widgets.formatacao import textos_avisos, unidade
from gui.widgets.partes import DO_CHOKE, onde
from idiomas import Tradutor

Linhas = list[tuple[str, float | str]]
# as chaves de texto (literais: a régua dos idiomas as varre)
CHAVES_POSICAO = {gravidade.DEITADO: "ui.cfd.areia.posicao.deitado", gravidade.ENTRA_SUBINDO: "ui.cfd.areia.posicao.entra_subindo",
                  gravidade.ENTRA_DESCENDO: "ui.cfd.areia.posicao.entra_descendo",
                  gravidade.VIRA_PARA_CIMA: "ui.cfd.areia.posicao.vira_para_cima",
                  gravidade.VIRA_PARA_BAIXO: "ui.cfd.areia.posicao.vira_para_baixo"}
CHAVES_RICOCHETE = {ricochete.CONSTANTE: "ui.cfd.areia.ricochete.constante", ricochete.GRANT_TABAKOFF: "ui.cfd.areia.ricochete.grant_tabakoff",
                    ricochete.FORDER: "ui.cfd.areia.ricochete.forder"}
CHAVES_FIM = {erosao_disco.ASSENTOU: "ui.cfd.areia.fim.assentou", erosao_disco.ESGOTOU: "ui.cfd.areia.fim.esgotou",
              caso_disco.PAROU: "ui.cfd.areia.fim.parou", caso_disco.INTERROMPIDO: "ui.cfd.areia.fim.interrompido"}
COLUNAS_PONTOS = ("ui.cfd.areia.col.ponto", "ui.cfd.areia.col.mm_ton", "ui.cfd.areia.col.mm_ano", "ui.cfd.areia.col.erro",
                  "ui.cfd.areia.col.vezes", "ui.cfd.areia.col.s", "ui.cfd.areia.col.volta", "ui.cfd.areia.col.choques",
                  "ui.cfd.areia.col.angulo", "ui.cfd.areia.col.velocidade")
COLUNAS_ESTUDO = ("ui.cfd.areia.col.malha", "ui.cfd.areia.col.celulas", "ui.cfd.areia.col.h1", "ui.cfd.areia.col.mm_ton",
                  "ui.cfd.areia.col.erro", "ui.cfd.areia.col.lugar_s", "ui.cfd.areia.col.atrito")


def entradas(a: CasoAreia, t: Tradutor) -> list[tuple[str, str]]:
    constantes = [(t("ui.cfd.areia.e_normal"), t.numero(a.e_normal)), (t("ui.cfd.areia.e_paralela"), t.numero(a.e_paralela))]
    return [(t("ui.cfd.areia.particulas"), str(a.particulas)),
            (t("ui.cfd.areia.rodadas"), str(a.rodadas)),
            (t("ui.cfd.areia.erro_pct"), f"{t.numero(a.erro_pct)} %"),
            (t("ui.cfd.areia.espalhamento"), t.numero(a.espalhamento)),
            (t("ui.cfd.areia.ricochete"), t(CHAVES_RICOCHETE[a.ricochete])),
            *(constantes if a.ricochete == ricochete.CONSTANTE else ()),
            (t("ui.cfd.areia.aspereza"), f"{t.numero(a.aspereza)} °"),
            (t("ui.cfd.areia.turbulencia"), t("ui.prop.sim") if a.turbulencia else t("ui.prop.nao")),
            (t("ui.cfd.areia.courant"), t.numero(a.courant)),
            (t("ui.cfd.areia.disco_d"), f"{t.numero(a.disco_d)} D"),
            (t("ui.cfd.areia.razao_malha"), t.numero(a.razao_malha)),
            (t("ui.cfd.areia.razao_primeira"), t.numero(a.razao_primeira))]


# ---- no disco -------------------------------------------------------------------------------------------------------------------------
def quando(g: ErosaoGravada) -> str:
    """A data e a hora do registro, no fuso da máquina."""
    return datetime.fromisoformat(g.criada).astimezone().strftime("%Y-%m-%d %H:%M")


def situacao(estado: EstadoErosao, t: Tradutor) -> str:
    if estado.situacao == em_disco.NAO_CALCULADA:
        return t("ui.cfd.areia.nao_calculada")
    if estado.situacao == em_disco.ILEGIVEL:
        return t("ui.cfd.disco.ilegivel", motivo=estado.motivo)
    g = estado.gravada
    if estado.situacao == em_disco.DE_OUTRAS:
        return t("ui.cfd.areia.de_outras", quando=quando(g))
    if estado.situacao == em_disco.OUTRA_MEDIDA:
        return t("ui.cfd.areia.outra_medida", quando=quando(g))
    return do_fim(g, t)


def do_fim(g: ErosaoGravada, t: Tradutor) -> str:
    return t(CHAVES_FIM[g.fim], n=g.lancadas, quando=quando(g))


def pontos(d: DadosDaErosao, t: Tradutor) -> list[list[float | str]]:
    """As linhas da tabela dos pontos de maior erosão, nas COLUNAS_PONTOS."""
    saida = []
    for i, p in enumerate(d.gravada.numeros.pontos, start=1):
        perda = resultado_areia.perda(p.e_lm, d.conta.caso)
        saida.append([str(i), perda.mm_ton, "" if perda.mm_ano is None else perda.mm_ano, 100.0 * p.erro, vezes_do_empirico(d, p, t),
                      _onde(d, p, t), p.volta, str(p.choques), p.angulo, p.velocidade])
    return saida


def _onde(d: DadosDaErosao, p: PontoErosao, t: Tradutor) -> float | str:
    if p.parte is not None:
        return onde(d.conta, p, t)
    return t("ui.cfd.areia.na_cega", s=p.s) if p.na_perna_cega else p.s


def vezes_do_empirico(d: DadosDaErosao, p: PontoErosao, t: Tradutor) -> float | str:
    """Quantas vezes a perda do modelo empírico no alvo; só um ponto no alvo se compara com ela. Numa sonda ela é a média da face da ponta
    (gui/tipos/linhas_haste.py), e nenhum ponto se compara; num choke ela é a da galeria, e os das outras partes não se comparam."""
    if d.gravada.numeros.ponta is not None:
        return t("ui.cfd.areia.compara_a_ponta")
    if p.parte in DO_CHOKE and p.parte not in NA_GALERIA:
        return t("ui.cfd.choke.fora_da_galeria")
    empirico = d.conta.alvo.e_lm_mm_ton
    return saidas.mm_por_ton(p.e_lm) / empirico if p.no_alvo and empirico > 0.0 else t("ui.cfd.areia.nao_se_compara")


def niveis(d: DadosDaErosao, t: Tradutor) -> list[list[float | str]]:
    """As linhas da tabela do estudo de malha, nas COLUNAS_ESTUDO; vazia quando ele não é destas entradas."""
    if not d.estudo_atual:
        return []
    return [[t("ui.cfd.areia.estudo.da_analise") if i == 0 else t("ui.cfd.areia.estudo.grossa", n=i), str(n.celulas), 1.0e6 * n.h1,
             saidas.mm_por_ton(n.pico), 100.0 * n.erro, n.s, n.atrito] for i, n in enumerate(d.gravada.estudo.niveis)]


def secoes(d: DadosDaErosao, escoamento: EscoamentoGravado, t: TradutorDuplo) -> dict[str, Linhas]:
    """A aba Results e o relatório: a conta, cada ponto de maior erosão, o estudo de partículas e o de malha."""
    n, caso = d.gravada.numeros, d.conta.caso
    media = resultado_areia.perda(n.media_alvo, caso)
    do_pico: Linhas = [(t("ui.cfd.areia.num.pico"), t("ui.cfd.areia.sem_erosao"))] if n.pico is None else [
        *_perda("ui.cfd.areia.num.pico", resultado_areia.perda(n.pico.e_lm, caso), t),
        (t("ui.cfd.areia.num.erro_pico"), 100.0 * n.pico.erro),
        *([] if n.janela is None else [(t("ui.cfd.tempo.num.erro_janela"), 100.0 * n.janela)]),
        (t("ui.cfd.areia.num.vezes"), vezes_do_empirico(d, n.pico, t)), *linhas_carcaca.fatores(d, t)]
    resumo: Linhas = [(t("ui.cfd.disco.situacao_erosao"), do_fim(d.gravada, t)), *do_pico,
                      (t("ui.cfd.areia.num.lancadas"), str(n.lancadas)), (t("ui.cfd.areia.num.dentro"), str(n.dentro)),
                      (t("ui.cfd.areia.num.impactos"), str(n.impactos)), (t("ui.cfd.areia.num.no_fundo"), 100.0 * n.fundo.parte),
                      (t("ui.cfd.areia.num.disco"), 2.0e3 * resultado_areia.raio_do_disco(d.conta)),
                      *_perda("ui.cfd.areia.num.media", media, t),
                      (f"{t('ui.cfd.areia.num.empirico')} [mm/ton]", d.conta.alvo.e_lm_mm_ton),
                      (t("ui.cfd.areia.num.celula_grao"), conferencia_erosao.celula_do_grao(d.conta))]
    resumo += [(t("ui.cfd.num.aviso", n=i), texto)
               for i, texto in enumerate(textos_avisos(conferencia_erosao.avisos(d.conta, escoamento, d.gravada, d.tempo), t), start=1)]
    saida = {t("ui.cfd.sec.erosao"): resumo}
    if n.ponta is not None:
        saida[t("ui.cfd.sec.ponta")] = linhas_haste.na_ponta(d, t)
    if n.partes:
        saida[t("ui.cfd.sec.partes")] = linhas_choke.por_parte(d, t)
    for i, p in enumerate(n.pontos, start=1):
        saida[t("ui.cfd.sec.ponto_erosao", n=i)] = _do_ponto(d, p, t)
    if n.estudo:
        saida[t("ui.cfd.sec.estudo_particulas")] = [
            (t("ui.cfd.areia.num.com_particulas", n=a.particulas), t("ui.cfd.areia.num.pico_e_erro", pico=saidas.mm_por_ton(a.pico),
                                                                       erro=100.0 * a.erro)) for a in n.estudo]
    if d.estudo_atual:
        saida[t("ui.cfd.sec.estudo_malha")] = _do_estudo(d, t)
    return saida


def _perda(chave: str, p: resultado_areia.Perda, t: Tradutor) -> Linhas:
    return [(f"{t(chave)} [{unidade(u, t)}]", valor) for u, valor in (("mm/ton", p.mm_ton), ("mm/ano", p.mm_ano), ("mm", p.mm)) if valor is not None]


def _do_ponto(d: DadosDaErosao, p: PontoErosao, t: Tradutor) -> Linhas:
    x, y, z = p.lugar
    return [*_perda("ui.cfd.areia.num.perda", resultado_areia.perda(p.e_lm, d.conta.caso), t),
            (t("ui.cfd.areia.num.vezes"), vezes_do_empirico(d, p, t)),
            (t("ui.cfd.areia.num.erro"), 100.0 * p.erro),
            *_lugar(d, p, t),
            *((t("ui.cfd.areia.num.lugar", eixo=eixo), valor) for eixo, valor in zip("xyz", (x, y, z))),
            (t("ui.cfd.areia.num.choques"), str(p.choques)), (t("ui.cfd.areia.num.angulo"), p.angulo),
            (t("ui.cfd.areia.num.velocidade"), p.velocidade), (t("ui.cfd.areia.num.primeiros"), 100.0 * p.primeiros),
            (t("ui.cfd.areia.num.maior"), 100.0 * p.maior)]


def _lugar(d: DadosDaErosao, p: PontoErosao, t: Tradutor) -> Linhas:
    if p.parte in DO_CHOKE:
        return linhas_choke.do_ponto(d.conta, p, t)
    if p.parte is not None:
        return linhas_carcaca.do_ponto(p, t)
    return [(t("ui.cfd.areia.num.s"), _onde(d, p, t)), (t("ui.cfd.areia.num.volta"), p.volta)]


def _do_estudo(d: DadosDaErosao, t: TradutorDuplo) -> Linhas:
    linhas: Linhas = []
    for nome, celulas, h1, pico, erro, s, atrito in niveis(d, t):
        linhas += [(f"{nome}: {t('ui.cfd.areia.num.celulas')}", celulas), (f"{nome}: {t('ui.cfd.areia.num.h1')}", h1),
                   (f"{nome}: {t('ui.cfd.areia.num.pico')} [mm/ton]", pico), (f"{nome}: {t('ui.cfd.areia.num.erro')}", erro),
                   (f"{nome}: {t('ui.cfd.areia.num.lugar_s')}", s), (f"{nome}: {t('ui.cfd.num.atrito')}", atrito)]
    conta = estudo_malha.roache(d.gravada.estudo.niveis) if estudo_malha.semelhantes(d.conta.entradas) else None
    if conta is not None:
        linhas += [(t("ui.cfd.areia.num.ordem"), conta.ordem), (t("ui.cfd.areia.num.extrapolado"), saidas.mm_por_ton(conta.extrapolado)),
                   (t("ui.cfd.areia.num.indice"), 100.0 * conta.indice)]
    elif len(d.gravada.estudo.niveis) == estudo_malha.MALHAS:
        linhas.append((t("ui.cfd.areia.num.dispersao"), 100.0 * estudo_malha.dispersao(d.gravada.estudo.niveis)))
    return linhas


def texto_do_estudo(d: DadosDaErosao, t: TradutorDuplo) -> list[str]:
    return grafico.do_estudo(d, t) if d.estudo_atual else []


# ---- enquanto as partículas andam ----------------------------------------------------------------------------------------------------------
def andamento(a: Andamento, t: Tradutor) -> str:
    """A rodada, quantas partículas já saíram e o tempo dela; com rodadas de antes, o pico até agora."""
    texto = t("ui.cfd.areia.andamento", rodada=a.rodada, ultima=a.ultima, lancadas=a.lancadas, total=a.total, fora=a.fora,
              tempo=duracao(a.segundos, t))
    if a.numeros is None or a.numeros.pico is None:
        return texto
    return texto + "\n" + t("ui.cfd.areia.ate_agora", n=a.numeros.lancadas, pico=saidas.mm_por_ton(a.numeros.pico.e_lm),
                            erro=100.0 * a.numeros.pico.erro)
