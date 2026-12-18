"""Os textos do programa em português, inglês e espanhol — UMA chave, três línguas.

Uso: `traduzir("ui.menu.arquivo", "pt")`, `traduzir("aviso.fora_tabela_4_1", "en", param="d", valor=1.2, …)`.
Os parâmetros que são CHAVES de outros textos traduzem-se sozinhos: `param` (→ «param.<v>»), `material`
(→ «material.<v>»), `agente` (→ «agente.<v>») e `componente` (→ «componente.<v>»; um nome já traduzido passa
igual, porque nenhum nome traduzido é uma chave — régua tests/unit/test_idiomas.py).

A régua tests/unit/test_idiomas.py exige: as três línguas com o MESMO conjunto de chaves e, em cada chave, os
MESMOS campos de formatação; nenhuma chave usada pelo código sem texto. Uma chave ausente NÃO cai em silêncio
noutra língua: devolve «⟦chave⟧», visível na tela e acusado pela régua.

Não importa nada de interface (régua tests/unit/test_camadas.py).
"""
from __future__ import annotations

import string
from typing import Any

from idiomas import en, es, pt

LINGUAS: tuple[str, ...] = ("pt", "en", "es")
PADRAO = "en"
NOMES = {"pt": "Português", "en": "English", "es": "Español"}  # cada língua no seu próprio nome
TEXTOS: dict[str, dict[str, str]] = {"pt": pt.TEXTOS, "en": en.TEXTOS, "es": es.TEXTOS}
_TRADUZ_PARAMETRO = {"param": "param.", "material": "material.", "agente": "agente.", "componente": "componente."}


def campos(modelo: str) -> set[str]:
    """Os nomes dos campos de formatação de um texto ({valor:.4g} → «valor»)."""
    return {nome for _, nome, _, _ in string.Formatter().parse(modelo) if nome}


def traduzir(chave: str, lingua: str = PADRAO, /, **params: Any) -> str:
    """`chave` e `lingua` só POSICIONAIS (o «/»): um parâmetro do texto também pode se chamar «chave» ou «lingua»
    (ex.: «erro.componente_desconhecido», chave=…), como já permite o ErroEntrada."""
    tabela = TEXTOS.get(lingua, TEXTOS[PADRAO])
    modelo = tabela.get(chave)
    if modelo is None:
        return f"⟦{chave}⟧"
    prontos = dict(params)
    for nome, prefixo in _TRADUZ_PARAMETRO.items():
        if nome in prontos and isinstance(prontos[nome], str):
            prontos[nome] = tabela.get(prefixo + prontos[nome], prontos[nome])
    try:
        return modelo.format(**prontos)
    except (KeyError, IndexError, ValueError):
        return f"{modelo} {params}"


class Tradutor:
    """O tradutor de uma língua escolhida (a interface guarda um e troca a língua)."""

    def __init__(self, lingua: str = PADRAO) -> None:
        self.lingua = lingua if lingua in LINGUAS else PADRAO

    def __call__(self, chave: str, /, **params: Any) -> str:
        return traduzir(chave, self.lingua, **params)
