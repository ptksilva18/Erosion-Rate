"""As linhas da MALHA da análise de CFD: as entradas dela, o que ela vai ter (core/cfd/projeto_malha.py), em que pé está no disco
(execucao/estado.py) e os passos da geração (execucao/gerar_malha.py)."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from core.cfd import qualidade
from core.cfd.caso_disco import MalhaGravada
from core.cfd.caso_malha import CasoMalha
from core.cfd.dominio import ResultadoCFD
from core.cfd.projeto_malha import MEMORIA_GERAR, MEMORIA_RESOLVER
from execucao import estado as em_disco
from execucao import recuar, simular, simular_areia, simular_tempo
from execucao.estado import EstadoMalha
from execucao.gerar_malha import PASSOS
from gui.widgets.formatacao import texto_motivo
from idiomas import Tradutor

Linhas = list[tuple[str, float | str]]
FEITO, FAZENDO, FALTA = "✓", "▶", "○"
# as chaves de texto (literais: a régua dos idiomas as varre)
CHAVES_SITUACAO = {
    em_disco.NAO_GERADA: "ui.cfd.disco.nao_gerada", em_disco.ATUAL: "ui.cfd.disco.atual",
    em_disco.DE_OUTRAS: "ui.cfd.disco.de_outras", em_disco.INCOMPLETA: "ui.cfd.disco.incompleta",
    em_disco.ILEGIVEL: "ui.cfd.disco.ilegivel", em_disco.SUMIU: "ui.cfd.disco.sumiu",
}


def entradas(m: CasoMalha, t: Tradutor) -> list[tuple[str, str]]:
    primeira = ((t("ui.cfd.malha.y_mais"), t.numero(m.y_mais)) if m.h1_um is None
                else (t("ui.cfd.malha.h1"), f"{t.numero(m.h1_um)} µm"))
    return [primeira, (t("ui.cfd.malha.crescimento"), t.numero(m.crescimento)),
            (t("ui.cfd.malha.camadas"), t("ui.cfd.automatico") if m.camadas is None else str(m.camadas)),
            (t("ui.cfd.malha.tamanho_alvo"), f"{t.numero(m.tamanho_alvo_d)} D"),
            (t("ui.cfd.malha.margem"), f"{t.numero(m.margem_d)} D"),
            (t("ui.cfd.malha.tamanho_componentes"), f"{t.numero(m.tamanho_componentes_d)} D"),
            (t("ui.cfd.malha.tamanho_tubo"), f"{t.numero(m.tamanho_tubo_d)} D")]


def prevista(res: ResultadoCFD, t: Tradutor) -> Linhas:
    """O que a malha vai ter; sem malha, o motivo."""
    malha = res.malha
    if malha is None:
        return [(t("ui.cfd.malha.sem_malha"), texto_motivo(res.sem_malha, t))]
    c, s = malha.celula, malha.secao
    ao_longo, em_volta = malha.lados_do_alvo()
    cegas = [str(tubo.n_ao_longo) for tubo in malha.tubos if tubo.cego]
    return [(t("ui.cfd.malha.res.celulas"), str(malha.n_celulas)),
            (t("ui.cfd.malha.res.h1"), c.h1 * 1.0e3),
            (t("ui.cfd.malha.res.y_mais"), t("ui.cfd.malha.res.sem_estimativa") if c.y_mais is None else c.y_mais),
            *([(t("ui.cfd.malha.res.y_mais_estreito"), c.y_mais_no_estreito)] if c.varia and c.y_mais is not None else []),
            (t("ui.cfd.malha.res.grao"), c.razao_grao),
            (t("ui.cfd.malha.res.camadas"), str(s.n_camadas)),
            (t("ui.cfd.malha.res.espessura"), s.espessura * 1.0e3),
            (t("ui.cfd.malha.res.volta"), str(s.n_volta)),
            (t("ui.cfd.malha.res.ao_longo"), str(malha.n_ao_longo)),
            *([(t("ui.cfd.malha.res.cega"), " + ".join(cegas))] if cegas else []),
            (t("ui.cfd.malha.res.faces_alvo"), str(malha.n_faces_parede["parede_alvo"])),
            (t("ui.cfd.malha.res.lado_ao_longo"), ao_longo * 1.0e3),
            (t("ui.cfd.malha.res.lado_em_volta"), em_volta * 1.0e3),
            (t("ui.cfd.malha.res.memoria_gerar"), malha.n_celulas * MEMORIA_GERAR / 1.0e9),
            (t("ui.cfd.malha.res.memoria_resolver"), malha.n_celulas * MEMORIA_RESOLVER / 1.0e9)]


def nomes_da_prevista(t: Tradutor) -> list[str]:
    """Os nomes que `prevista` pode ter: dão a largura da tabela da janela."""
    return [t("ui.cfd.malha.res." + c) for c in (
        "celulas", "h1", "y_mais", "y_mais_estreito", "grao", "camadas", "espessura", "volta", "ao_longo", "cega", "faces_alvo",
        "lado_ao_longo", "lado_em_volta", "memoria_gerar", "memoria_resolver")]


# ---- no disco -------------------------------------------------------------------------------------------------------
def quando(gravada: MalhaGravada) -> str:
    """A data e a hora em que ela foi gerada, no fuso da máquina."""
    return datetime.fromisoformat(gravada.criada).astimezone().strftime("%Y-%m-%d %H:%M")


def situacao(estado: EstadoMalha, t: Tradutor) -> str:
    campos: dict[str, Any] = {}
    if estado.gravada is not None:
        campos = {"quando": quando(estado.gravada), "solver": estado.gravada.solver}
    if estado.situacao == em_disco.ILEGIVEL:
        campos = {"motivo": estado.motivo}
    return t(CHAVES_SITUACAO[estado.situacao], **campos)


def medidas(gravada: MalhaGravada, t: Tradutor) -> Linhas:
    """O que o verificador do solver mediu, com o limite de cada medida."""
    q = gravada.qualidade
    return [(t("ui.cfd.qual.celulas"), str(q.celulas)),
            (t("ui.cfd.qual.nao_ortogonal", maximo=round(qualidade.NAO_ORTOGONAL_MAXIMO)), q.nao_ortogonal_maxima),
            (t("ui.cfd.qual.nao_ortogonal_media"), q.nao_ortogonal_media),
            (t("ui.cfd.qual.distorcao", maximo=round(qualidade.DISTORCAO_MAXIMA)), q.distorcao),
            (t("ui.cfd.qual.aspecto", maximo=round(qualidade.ASPECTO_MAXIMO)), q.aspecto),
            (t("ui.cfd.qual.volume_minimo"), q.volume_minimo),
            (t("ui.cfd.qual.volume_total"), q.volume_total)]


def no_disco(estado: EstadoMalha, t: Tradutor) -> Linhas:
    linhas: Linhas = [(t("ui.cfd.disco.situacao"), situacao(estado, t))]
    if estado.pasta is not None and estado.situacao != em_disco.NAO_GERADA:
        linhas.append((t("ui.cfd.disco.pasta"), str(estado.pasta)))
    if estado.gravada is not None:
        linhas += medidas(estado.gravada, t)
    return linhas


def passos_do_trabalho(passo: str) -> tuple[str, ...] | None:
    """Os passos de que `passo` é um: os da geração, os da simulação, que gera a malha antes quando precisa, os do escoamento
    no tempo, os da areia ou o da parede que recua."""
    return next((passos for passos in (PASSOS, simular.PASSOS, simular_tempo.PASSOS, simular_areia.PASSOS, recuar.PASSOS) if passo in passos), None)


# ---- a geração --------------------------------------------------------------------------------------------------------
def passos(atual: str, t: Tradutor, pronta: bool = False) -> list[str]:
    """Os passos da geração, com o sinal de cada um. `atual`: o que está sendo feito; vazio, nenhum começou ou, com `pronta`,
    todos acabaram."""
    onde = PASSOS.index(atual) if atual else len(PASSOS) if pronta else -1
    return [f"{FEITO if i < onde else FAZENDO if i == onde else FALTA} {i + 1}. {t('ui.cfd.passo.' + nome)}"
            for i, nome in enumerate(PASSOS)]
