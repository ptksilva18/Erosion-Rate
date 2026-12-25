"""As linhas do ESCOAMENTO da análise de CFD: as entradas dele, o fluido que vai ser simulado (core/cfd/fluido.py), em que pé ele está
no disco (execucao/estado.py), os números calculados (core/cfd/resultado_escoamento.py) e os critérios enquanto o solver roda."""
from __future__ import annotations

from datetime import datetime

from core.cfd import caso_disco
from core.cfd import resultado_escoamento as resultado
from core.cfd.caso_disco import EscoamentoGravado
from core.cfd.caso_escoamento import AUTOMATICO, COMPRESSIVEL, INCOMPRESSIVEL, K_OMEGA_SST, LAMINAR, CasoEscoamento
from core.cfd.convergencia import Convergencia
from core.cfd.dominio import ResultadoCFD
from core.cfd.fluido import PA_POR_BAR
from core.cfd.monitores import P_ENTRADA, TENSAO, VAZAO
from core.cfd.resultado_escoamento import Faixa, NumerosDoEscoamento
from core.dnv.caso import KELVIN_0C
from execucao import estado as em_disco
from execucao.estado import EstadoEscoamento
from gui.graficos.escoamento_cfd import EQUACOES
from gui.widgets.formatacao import textos_avisos, texto_motivo
from idiomas import Tradutor

Linhas = list[tuple[str, float | str]]
# as chaves de texto (literais: a régua dos idiomas as varre)
CHAVES_MODELO = {AUTOMATICO: "ui.cfd.esc.modelo.automatico", K_OMEGA_SST: "ui.cfd.esc.modelo.k_omega_sst",
                 LAMINAR: "ui.cfd.esc.modelo.laminar"}
CHAVES_FLUIDO = {INCOMPRESSIVEL: "ui.cfd.esc.fluido.incompressivel", COMPRESSIVEL: "ui.cfd.esc.fluido.compressivel"}
CHAVES_FIM = {caso_disco.CONVERGIU: "ui.cfd.sim.fim.convergiu", caso_disco.ESGOTOU: "ui.cfd.sim.fim.esgotou",
              caso_disco.PAROU: "ui.cfd.sim.fim.parou", caso_disco.INTERROMPIDO: "ui.cfd.sim.fim.interrompido"}
CHAVES_MONITOR = {P_ENTRADA: "ui.cfd.sim.monitor.pressao", TENSAO: "ui.cfd.sim.monitor.tensao", VAZAO: "ui.cfd.sim.monitor.vazao"}
N_CRITERIOS = len(EQUACOES) + len(CHAVES_MONITOR)          # os de um fluido que se comprime; um que não se comprime não tem o da energia


def entradas(e: CasoEscoamento, t: Tradutor) -> list[tuple[str, str]]:
    comprime = e.fluido == COMPRESSIVEL
    da_base = t("ui.cfd.esc.da_base")
    return [(t("ui.cfd.esc.modelo"), t(CHAVES_MODELO[e.modelo])),
            (t("ui.cfd.esc.rugosidade"), f"{t.numero(e.rugosidade_um)} µm"),
            (t("ui.cfd.esc.fluido"), t(CHAVES_FLUIDO[e.fluido])),
            (t("ui.cfd.esc.pressao"), da_base if e.p_bara is None else f"{t.numero(e.p_bara)} bara"),
            *([(t("ui.cfd.esc.temperatura"), da_base if e.t_c is None else f"{t.numero(e.t_c)} °C"),
               (t("ui.cfd.esc.cp_gas"), f"{t.numero(e.cp_gas)} J/(kg·K)"),
               (t("ui.cfd.esc.c_liquido"), f"{t.numero(e.c_liquido)} J/(kg·K)")] if comprime else []),
            (t("ui.cfd.esc.residuo"), t.numero(e.residuo)),
            (t("ui.cfd.esc.variacao"), f"{t.numero(e.variacao_pct)} %"),
            (t("ui.cfd.esc.janela"), str(e.janela)),
            (t("ui.cfd.esc.iteracoes"), str(e.iteracoes)),
            (t("ui.cfd.esc.relaxacao_u"), t.numero(e.relaxacao_u)),
            *([(t("ui.cfd.esc.relaxacao_pc"), t.numero(e.relaxacao_pc)), (t("ui.cfd.esc.relaxacao_rho"), t.numero(e.relaxacao_rho))] if comprime
              else [(t("ui.cfd.esc.relaxacao_p"), t.numero(e.relaxacao_p))]),
            (t("ui.cfd.esc.relaxacao_k"), t.numero(e.relaxacao_k)),
            (t("ui.cfd.esc.saida_passo"), f"{t.numero(e.saida_passo_d)} D"),
            (t("ui.cfd.esc.saida_tentativas"), str(e.saida_tentativas))]


def fluido(res: ResultadoCFD, t: Tradutor) -> Linhas:
    """O que vai ser simulado; sem malha, o motivo."""
    f = res.fluido
    if f is None:
        return [(t("ui.cfd.malha.sem_malha"), texto_motivo(res.sem_malha, t))]
    linhas: Linhas = [(t("ui.cfd.esc.res.rho"), f.rho), (t("ui.cfd.esc.res.mu"), f.mu), (t("ui.cfd.esc.res.d"), f.d),
                      (t("ui.cfd.esc.res.u"), f.u), (t("ui.cfd.esc.res.re"), f.re), (t("ui.cfd.esc.res.modelo"), t(CHAVES_MODELO[f.modelo]))]
    if f.alfa_gas > 0.0:
        linhas.append((t("ui.cfd.esc.res.alfa"), f.alfa_gas))
        if f.p is not None:
            linhas.append((t("ui.cfd.esc.res.p"), f.p / PA_POR_BAR))
        if f.mistura is not None:
            linhas += [(t("ui.cfd.esc.res.t"), f.mistura.t0 - KELVIN_0C), (t("ui.cfd.esc.res.m_sobre_z"), f.m_sobre_z),
                       (t("ui.cfd.esc.res.som"), f.mistura.som(f.mistura.p0, f.mistura.t0))]
        linhas.append((t("ui.cfd.esc.res.mach"), t("ui.cfd.esc.res.sem_pressao") if f.mach is None else f.mach))
    return linhas


def nomes_do_fluido(t: Tradutor) -> list[str]:
    """Os nomes que `fluido` pode ter: dão a largura da tabela da janela."""
    return [t("ui.cfd.esc.res." + c) for c in ("rho", "mu", "d", "u", "re", "modelo", "alfa", "p", "t", "m_sobre_z", "som", "mach")]


# ---- no disco -----------------------------------------------------------------------------------------------------------------
def quando(gravado: EscoamentoGravado) -> str:
    """A data e a hora em que ele acabou, no fuso da máquina."""
    return datetime.fromisoformat(gravado.criada).astimezone().strftime("%Y-%m-%d %H:%M")


def situacao(estado: EstadoEscoamento, t: Tradutor) -> str:
    if estado.situacao == em_disco.NAO_SIMULADO:
        return t("ui.cfd.sim.nao_simulado")
    if estado.situacao == em_disco.ILEGIVEL:
        return t("ui.cfd.disco.ilegivel", motivo=estado.motivo)
    g = estado.gravado
    if estado.situacao == em_disco.DE_OUTRAS:
        return t("ui.cfd.sim.de_outras", quando=quando(g), solver=g.solver)
    return t(CHAVES_FIM[g.fim], n=g.iteracao, quando=quando(g), solver=g.solver)


def _faixa(chave: str, f: Faixa, t: Tradutor) -> Linhas:
    return [(t(chave, qual=t(qual)), valor)
            for qual, valor in (("ui.cfd.num.media", f.medio), ("ui.cfd.num.menor", f.minimo), ("ui.cfd.num.maior", f.maximo))]


def numeros(n: NumerosDoEscoamento, t: Tradutor) -> Linhas:
    menor, maior = n.pressao
    linhas: Linhas = [(t("ui.cfd.num.queda"), n.queda), (t("ui.cfd.num.velocidade"), n.velocidade_maxima),
                      *_faixa("ui.cfd.num.tensao", n.tensao_alvo, t),
                      (t("ui.cfd.num.pressao_maior"), maior), (t("ui.cfd.num.pressao_menor"), menor)]
    if n.y_mais_alvo is not None:
        linhas += _faixa("ui.cfd.num.y_mais", n.y_mais_alvo, t)
    linhas.append((t("ui.cfd.num.atrito_queda" if n.pela_queda else "ui.cfd.num.atrito"), n.atrito))
    if n.atrito_tubo is not None:
        linhas += [(t("ui.cfd.num.atrito_regra" if n.pela_queda else "ui.cfd.num.atrito_tubo"), n.atrito_tubo),
                   (t("ui.cfd.num.desvio_atrito"), 100.0 * n.desvio_atrito)]
    if n.densidade is not None:
        linhas.append((t("ui.cfd.num.densidade" if n.mach is None else "ui.cfd.num.mudanca"), 100.0 * n.densidade))
    if n.mach is not None:
        linhas += [(t("ui.cfd.num.mach"), n.mach), (t("ui.cfd.num.t_menor"), n.temperatura[0] - KELVIN_0C),
                   (t("ui.cfd.num.t_maior"), n.temperatura[1] - KELVIN_0C), (t("ui.cfd.num.p_saida"), n.p_saida / PA_POR_BAR),
                   (t("ui.cfd.num.desvio_p"), 100.0 * n.desvio_p)]
    linhas.append((t("ui.cfd.num.refluxo"), 100.0 * n.refluxo if n.refluxo > resultado.REFLUXO_MINIMO else t("ui.cfd.num.sem_refluxo")))
    return linhas


def convergencia(n: NumerosDoEscoamento, t: Tradutor) -> Linhas:
    """Os critérios na iteração do resultado."""
    return [*((t("ui.cfd.sim.residuo", nome=t(EQUACOES[nome][0])), valor) for nome, valor in n.residuos.items()),
            *((f"{t(CHAVES_MONITOR[nome])} [%]", 100.0 * valor) for nome, valor in n.variacoes.items())]


def no_disco(estado: EstadoEscoamento, t: Tradutor) -> Linhas:
    linhas: Linhas = [(t("ui.cfd.disco.situacao_escoamento"), situacao(estado, t))]
    g = estado.gravado
    if g is None:
        return linhas
    linhas += [(t("ui.cfd.num.alongada", l=l_jusante), 100.0 * refluxo) for l_jusante, refluxo in g.tentativas]
    if g.numeros is not None and estado.situacao == em_disco.ATUAL:
        linhas += numeros(g.numeros, t)
        linhas += convergencia(g.numeros, t)
        linhas += [(t("ui.cfd.num.aviso", n=i), texto)
                   for i, texto in enumerate(textos_avisos(g.avisos(), t), start=1)]
    return linhas


# ---- enquanto o solver roda -----------------------------------------------------------------------------------------------------
def criterios(conta: Convergencia | None, caso: CasoEscoamento, t: Tradutor) -> list[tuple[str, float | str, float | str, bool | None]]:
    """(o critério, quanto ele está, o alvo, se foi atingido); sem conta, só os nomes e os alvos."""
    if conta is None:
        return []
    linhas = [(t("ui.cfd.sim.residuo", nome=t(EQUACOES[nome][0])), valor, caso.residuo, valor <= caso.residuo)
              for nome, valor in conta.residuos.items()]
    for nome, valor in conta.variacoes.items():
        linhas.append((f"{t(CHAVES_MONITOR[nome])} [%]", 100.0 * valor, caso.variacao_pct,
                       conta.janela_cheia and valor <= caso.variacao))
    return linhas


def nomes_dos_criterios(t: Tradutor) -> list[str]:
    return [*(t("ui.cfd.sim.residuo", nome=t(chave)) for chave, _cor, _traco in EQUACOES.values()),
            *(f"{t(chave)} [%]" for chave in CHAVES_MONITOR.values())]


def duracao(segundos: float, t: Tradutor) -> str:
    """Um tempo por extenso, com as duas unidades que importam: «2 h 13 min», «4 min 10 s», «35 s»."""
    inteiros = max(0, round(segundos))
    horas, resto = divmod(inteiros, 3600)
    minutos, s = divmod(resto, 60)
    if horas:
        return t("ui.cfd.sim.horas", h=horas, m=minutos)
    return t("ui.cfd.sim.minutos", m=minutos, s=s) if minutos else t("ui.cfd.sim.segundos", s=s)
