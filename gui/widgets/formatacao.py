"""Do resultado do domínio ao texto da tela: as linhas da tabela, os avisos e os erros, na língua escolhida.

Os números vão em repr() — a precisão TOTAL do float, sem arredondamento de exibição (a régua compara o texto
da tela com o número do domínio). A grandeza ausente (o anual sem m_p, o acumulado sem M_p) não aparece.
"""
from __future__ import annotations

from core.dnv.avisos import Aviso, ErroEntrada
from core.dnv.resultado import Resultado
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


def texto_aviso(aviso: Aviso, t: Tradutor) -> str:
    return t(aviso.chave, **aviso.params)


def textos_avisos(avisos: list[Aviso], t: Tradutor) -> list[str]:
    return [texto_aviso(a, t) for a in avisos]


def texto_erro(erro: ErroEntrada, t: Tradutor) -> str:
    return t("ui.ero.erro", erro=t(erro.chave, **erro.params))
