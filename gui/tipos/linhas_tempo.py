"""As linhas do ESCOAMENTO NO TEMPO da análise de CFD: as entradas dele, em que pé ele está no disco (execucao/estado.ler_tempo), as médias
(core/cfd/tempo_disco.py) e o andamento enquanto o solver roda."""
from __future__ import annotations

from datetime import datetime

from core.cfd import caso_disco, tempo_disco
from core.cfd.caso_tempo import CasoTempo
from core.cfd.monitores import P_ENTRADA, TENSAO
from core.cfd.resultado_escoamento import REFLUXO_MINIMO
from core.cfd.tempo_disco import TempoGravado
from execucao import estado as em_disco
from execucao.estado import EstadoTempo
from execucao.simular_tempo import Andamento
from gui.tipos import linhas_escoamento
from gui.widgets.formatacao import textos_avisos
from idiomas import Tradutor

Linhas = list[tuple[str, float | str]]
CHAVES_FIM = {tempo_disco.ASSENTOU: "ui.cfd.tempo.fim.assentou", tempo_disco.ESGOTOU: "ui.cfd.tempo.fim.esgotou",
              caso_disco.PAROU: "ui.cfd.tempo.fim.parou", caso_disco.INTERROMPIDO: "ui.cfd.tempo.fim.interrompido"}
# (o campo, o rótulo, a unidade): os numéricos, na ordem da tela
CAMPOS = (("descarte", "ui.cfd.tempo.descarte", "D/U"), ("janela", "ui.cfd.tempo.janela", "D/U"), ("quadro", "ui.cfd.tempo.quadro", "D/U"),
          ("erro_pct", "ui.cfd.tempo.erro_pct", "%"), ("duracao", "ui.cfd.tempo.duracao", "D/U"), ("courant", "ui.cfd.tempo.courant", ""))


def entradas(e: CasoTempo, t: Tradutor) -> list[tuple[str, str]]:
    """Desligado, só isso: as outras não mudam nada."""
    nome = t("ui.cfd.tempo.ligado")
    if not e.ligado:
        return [(nome, t("ui.cfd.tempo.desligado"))]
    return [(nome, t("ui.cfd.tempo.ligado_marca")),
            *((t(rotulo), f"{t.numero(getattr(e, campo))} {unidade}".rstrip()) for campo, rotulo, unidade in CAMPOS),
            (t("ui.cfd.tempo.voltas"), str(e.voltas))]


def quando(g: TempoGravado) -> str:
    """A data e a hora em que ele acabou, no fuso da máquina."""
    return datetime.fromisoformat(g.criada).astimezone().strftime("%Y-%m-%d %H:%M")


def situacao(lido: EstadoTempo, du: float, t: Tradutor) -> str:
    """`du`: D/U [s]."""
    if lido.situacao == em_disco.NAO_SIMULADO:
        return t("ui.cfd.tempo.nao_simulado")
    if lido.situacao == em_disco.ILEGIVEL:
        return t("ui.cfd.disco.ilegivel", motivo=lido.motivo)
    g = lido.gravado
    if lido.situacao == em_disco.DE_OUTRAS:
        return t("ui.cfd.tempo.de_outras", quando=quando(g), solver=g.solver)
    return t(CHAVES_FIM[g.fim], **do_fim(g, du))


def do_fim(g: TempoGravado, du: float) -> dict[str, float | str]:
    """Os campos dos textos de CHAVES_FIM."""
    campos: dict[str, float | str] = {"quando": quando(g), "solver": g.solver}
    if g.fim != caso_disco.INTERROMPIDO:
        campos["tempo"] = g.ultimo * g.quadro / du
    return campos


def no_disco(lido: EstadoTempo, por_pressao: float, du: float, t: Tradutor) -> Linhas:
    """`por_pressao`: core/cfd/fluido.Fluido.por_pressao; `du`: D/U [s]."""
    linhas: Linhas = [(t("ui.cfd.disco.situacao_tempo"), situacao(lido, du, t))]
    g = lido.gravado
    if g is None or g.numeros is None or lido.situacao != em_disco.ATUAL:
        return linhas
    n = g.numeros
    linhas += [(t("ui.cfd.tempo.num.ate"), n.ate / du), (t("ui.cfd.tempo.num.comeco"), n.comeco / du),
               (t("ui.cfd.tempo.num.janela"), (g.ultimo - g.primeiro) * g.quadro / du), (t("ui.cfd.tempo.num.instantes"), str(g.ultimo - g.primeiro + 1))]
    for chave, media in (("ui.cfd.tempo.num.queda", n.queda), ("ui.cfd.tempo.num.tensao", n.tensao)):
        linhas += [(t(chave), media.media * por_pressao), (t("ui.cfd.tempo.num.erro"), 100.0 * media.erro),
                   (t("ui.cfd.tempo.num.desvio"), 100.0 * media.desvio), (t("ui.cfd.tempo.num.na_janela"), 100.0 * media.janela)]
    linhas.append((t("ui.cfd.tempo.num.refluxo"), 100.0 * n.refluxo if n.refluxo > REFLUXO_MINIMO else t("ui.cfd.num.sem_refluxo")))
    if n.desvio_p is not None:
        linhas.append((t("ui.cfd.tempo.num.desvio_p"), 100.0 * n.desvio_p))
    linhas += [(t("ui.cfd.num.aviso", n=i), texto) for i, texto in enumerate(textos_avisos(g.avisos(), t), start=1)]
    return linhas


# ---- enquanto o solver roda -----------------------------------------------------------------------------------------------------
def andamento(a: Andamento, t: Tradutor) -> str:
    if a.segundos is None:
        return t("ui.cfd.tempo.andamento", agora=a.agora, ultimo=a.ultimo)
    return t("ui.cfd.tempo.andamento_tempo", agora=a.agora, ultimo=a.ultimo, segundos=a.segundos,
             falta=linhas_escoamento.duracao((a.ultimo - a.agora) * a.segundos, t))


def medias(a: Andamento, caso: CasoTempo, du: float, t: Tradutor) -> str:
    """Quanto falta às médias para assentarem; vazio enquanto não há instantes que cheguem."""
    if a.conta is None:
        return ""
    return t("ui.cfd.tempo.medias", pressao=100.0 * a.conta.erro(P_ENTRADA), tensao=100.0 * a.conta.erro(TENSAO), maximo=caso.erro_pct,
             comeco=a.conta.comeco / du)
