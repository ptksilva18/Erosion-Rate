"""Do resultado do domínio ao texto da tela: as linhas da tabela, os avisos e os erros, na língua escolhida.

Os números vão em repr() — a precisão TOTAL do float, sem arredondamento de exibição (a régua compara o texto
da tela com o número do domínio). A grandeza ausente (o anual sem m_p, o acumulado sem M_p) não aparece.
"""
from __future__ import annotations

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
    """O aviso como texto guardado (o painel Messages o escreve de novo quando a língua muda)."""
    return tx.chave(aviso.chave, **aviso.params)


def motivo_guardado(erro: ErroEntrada) -> tx.Chave:
    """O erro de entrada como texto guardado, sem moldura. Um erro dentro de outro (o de um componente da rota,
    core/dnv/rota.py) também vira texto guardado, escrito na mesma língua."""
    return tx.chave(erro.chave, **{nome: motivo_guardado(valor) if isinstance(valor, ErroEntrada) else valor
                                   for nome, valor in erro.params.items()})


def texto_motivo(erro: ErroEntrada, t: Tradutor) -> str:
    return motivo_guardado(erro).em(t)


def erro_guardado(erro: ErroEntrada) -> tx.Chave:
    """O erro de entrada como texto guardado, com a frase «não é possível calcular» em volta."""
    return tx.chave("ui.ero.erro", erro=motivo_guardado(erro))


def texto_aviso(aviso: Aviso, t: Tradutor) -> str:
    return aviso_guardado(aviso).em(t)


def textos_avisos(avisos: list[Aviso], t: Tradutor) -> list[str]:
    return [texto_aviso(a, t) for a in avisos]


def texto_erro(erro: ErroEntrada, t: Tradutor) -> str:
    return erro_guardado(erro).em(t)
