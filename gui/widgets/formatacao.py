"""Do resultado do domínio ao texto da tela: as linhas da tabela, os avisos e os erros, na língua escolhida.

Os números dos textos saem pelo Tradutor, com as casas decimais da tela (idiomas/numeros.py, D-2026-12-19-4); o
tradutor exato (`t.exato()`) escreve a precisão TOTAL do float (repr), a da dica e do Copy. Os valores das tabelas
voltam como float e a tela os escreve (gui/widgets/celulas.py). A grandeza ausente (o anual sem m_p, o acumulado
sem M_p) não aparece.
"""
from __future__ import annotations

from typing import Any

from core.dnv.avisos import Aviso, ErroEntrada
from core.dnv.resultado import Resultado
from core.dnv.rota import ResultadoRota
from core.geometria.rota import TRECHO, ItemRota
from gui.widgets import textos as tx
from idiomas import Tradutor

SAIDAS = (("e_lm_mm_ton", "mm/ton"), ("e_ly_mm_ano", "mm/ano"), ("e_mm", "mm"))
UNIDADES_TRADUZIDAS = {"ano": "unidade.ano", "mm/ano": "unidade.mm_ano"}  # as unidades com palavra


def unidade(u: str, t: Tradutor) -> str:
    return t(UNIDADES_TRADUZIDAS[u]) if u in UNIDADES_TRADUZIDAS else u


def linhas_saidas(res: Resultado, t: Tradutor) -> list[tuple[str, float]]:
    linhas = []
    for chave, u in SAIDAS:
        valor = getattr(res, chave)
        if valor is not None:
            linhas.append((f"{t('res.' + chave)} [{unidade(u, t)}]", valor))
    return linhas


def linhas_intermediarios(res: Resultado, t: Tradutor) -> list[tuple[str, float]]:
    return [(f"{t('inter.' + nome)} [{unidade(inter.unidade, t)}]", inter.valor)
            for nome, inter in res.intermediarios.items()]


def nome_item_rota(item: ItemRota, t: Tradutor) -> str:
    """O nome de um componente da rota: «Trecho 1–2» ou «Nó 3 — Curva»."""
    if item.tipo == TRECHO:
        return t("ui.rota.item.trecho", de=item.inicio, ate=item.fim)
    return t("ui.rota.item.no", n=item.inicio, componente=item.componente)


def linhas_rota(res: ResultadoRota, saida: str, t: Tradutor) -> list[tuple[str, float]]:
    """(o nome do componente, o valor da saída) de cada componente que tem a saída, na ordem do escoamento."""
    return [(nome_item_rota(i.item, t), getattr(i.resultado, saida)) for i in res.itens
            if getattr(i.resultado, saida) is not None]


def aviso_guardado(aviso: Aviso) -> tx.Chave:
    """O aviso como texto guardado (o painel Messages o escreve de novo quando a língua muda). Um erro dentro dele (por que o
    corte do CFD ficou sem malha: core/cfd/dominio.py) também vira texto guardado, escrito na mesma língua."""
    return tx.chave(aviso.chave, **_guardados(aviso.params))


def _guardados(params: dict[str, Any]) -> dict[str, Any]:
    return {nome: motivo_guardado(valor) if isinstance(valor, ErroEntrada) else valor for nome, valor in params.items()}


def motivo_guardado(erro: ErroEntrada) -> tx.Chave:
    """O erro de entrada como texto guardado, sem moldura. Um erro dentro de outro (o de um componente da rota,
    core/dnv/rota.py) também vira texto guardado, escrito na mesma língua."""
    return tx.chave(erro.chave, **_guardados(erro.params))


def texto_motivo(erro: ErroEntrada, t: Tradutor) -> str:
    return motivo_guardado(erro).em(t)


def erro_guardado(erro: ErroEntrada) -> tx.Chave:
    """O erro de entrada como texto guardado, com a frase «não é possível calcular» em volta."""
    return tx.chave("ui.ero.erro", erro=motivo_guardado(erro))


def texto_nao_guardado(erro: ErroEntrada, t: Tradutor) -> str:
    """Por que o OK de uma janela não guardou as entradas (a regra I de gui/widgets/accessible_window.py)."""
    return t("ui.log.nao_guardado", erro=texto_motivo(erro, t))


def texto_aviso(aviso: Aviso, t: Tradutor) -> str:
    return aviso_guardado(aviso).em(t)


def textos_avisos(avisos: list[Aviso], t: Tradutor) -> list[str]:
    return [texto_aviso(a, t) for a in avisos]


def avisos_unicos(avisos: list[Aviso], t: Tradutor) -> list[str]:
    """Os textos dos avisos escritos por `t`, na ordem da 1.ª aparição, sem a repetição: a repetição é medida no
    texto EXATO (todos os dígitos). Dois avisos que só diferem além das casas da tela continuam dois (com as casas
    da tela eles se escreveriam iguais e um sumiria), e a lista tem o mesmo tamanho com qualquer número de casas —
    o Properties põe a lista da tela e a exata lado a lado (D-2026-12-19-4)."""
    exato = t.exato() if isinstance(t, Tradutor) else t
    vistos: set[str] = set()
    saida: list[str] = []
    for aviso in avisos:
        chave = texto_aviso(aviso, exato).rstrip()
        if chave and chave not in vistos:
            vistos.add(chave)
            saida.append(texto_aviso(aviso, t).rstrip())
    return saida


def texto_erro(erro: ErroEntrada, t: Tradutor) -> str:
    return erro_guardado(erro).em(t)
