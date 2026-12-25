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

from idiomas import (
    en,
    en_analises,
    en_areia,
    en_camadas,
    en_campos,
    en_carcaca,
    en_cfd,
    en_choke,
    en_componente_3d,
    en_equacoes,
    en_escoamento,
    en_malha,
    en_recuo,
    en_sonda,
    en_tempo,
    en_vista3d,
    es,
    es_analises,
    es_areia,
    es_camadas,
    es_campos,
    es_carcaca,
    es_cfd,
    es_choke,
    es_componente_3d,
    es_equacoes,
    es_escoamento,
    es_malha,
    es_recuo,
    es_sonda,
    es_tempo,
    es_vista3d,
    pt,
    pt_analises,
    pt_areia,
    pt_camadas,
    pt_campos,
    pt_carcaca,
    pt_cfd,
    pt_choke,
    pt_componente_3d,
    pt_equacoes,
    pt_escoamento,
    pt_malha,
    pt_recuo,
    pt_sonda,
    pt_tempo,
    pt_vista3d,
)
from idiomas.numeros import NumeroTela, formatar

LINGUAS: tuple[str, ...] = ("pt", "en", "es")
PADRAO = "en"
NOMES = {"pt": "Português", "en": "English", "es": "Español"}  # cada língua no seu próprio nome


def juntar_tabelas(*tabelas: dict[str, str]) -> dict[str, str]:
    """Os módulos de textos de uma língua numa tabela só. Uma chave em dois módulos é recusada: um dos textos
    sumiria sem aviso."""
    junta: dict[str, str] = {}
    for tabela in tabelas:
        repetidas = sorted(junta.keys() & tabela.keys())
        if repetidas:
            raise ValueError(f"chave de texto em dois módulos: {', '.join(repetidas)}")
        junta.update(tabela)
    return junta


TEXTOS: dict[str, dict[str, str]] = {
    "pt": juntar_tabelas(pt.TEXTOS, pt_analises.TEXTOS, pt_cfd.TEXTOS, pt_malha.TEXTOS, pt_escoamento.TEXTOS,
                         pt_areia.TEXTOS, pt_tempo.TEXTOS, pt_sonda.TEXTOS, pt_choke.TEXTOS,
                         pt_componente_3d.TEXTOS, pt_vista3d.TEXTOS, pt_campos.TEXTOS, pt_equacoes.TEXTOS, pt_recuo.TEXTOS,
                         pt_camadas.TEXTOS, pt_carcaca.TEXTOS),
    "en": juntar_tabelas(en.TEXTOS, en_analises.TEXTOS, en_cfd.TEXTOS, en_malha.TEXTOS, en_escoamento.TEXTOS,
                         en_areia.TEXTOS, en_tempo.TEXTOS, en_sonda.TEXTOS, en_choke.TEXTOS,
                         en_componente_3d.TEXTOS, en_vista3d.TEXTOS, en_campos.TEXTOS, en_equacoes.TEXTOS, en_recuo.TEXTOS,
                         en_camadas.TEXTOS, en_carcaca.TEXTOS),
    "es": juntar_tabelas(es.TEXTOS, es_analises.TEXTOS, es_cfd.TEXTOS, es_malha.TEXTOS, es_escoamento.TEXTOS,
                         es_areia.TEXTOS, es_tempo.TEXTOS, es_sonda.TEXTOS, es_choke.TEXTOS,
                         es_componente_3d.TEXTOS, es_vista3d.TEXTOS, es_campos.TEXTOS, es_equacoes.TEXTOS, es_recuo.TEXTOS,
                         es_camadas.TEXTOS, es_carcaca.TEXTOS),
}
_TRADUZ_PARAMETRO = {"param": "param.", "material": "material.", "agente": "agente.", "componente": "componente."}


def campos(modelo: str) -> set[str]:
    """Os nomes dos campos de formatação de um texto ({valor:.4g} → «valor»)."""
    return {nome for _, nome, _, _ in string.Formatter().parse(modelo) if nome}


def traduzir(chave: str, lingua: str = PADRAO, casas: int | None = None, /, **params: Any) -> str:
    """`chave`, `lingua` e `casas` só POSICIONAIS (o «/»): um parâmetro do texto também pode se chamar «chave» ou
    «lingua» (ex.: «erro.componente_desconhecido», chave=…), como já permite o ErroEntrada.

    `casas` (idiomas/numeros.py, D-2026-12-19-4): cada parâmetro float se escreve com essas casas decimais; None =
    todos os dígitos (o repr). Um inteiro (o número de um nó, uma contagem) e um texto passam iguais."""
    tabela = TEXTOS.get(lingua, TEXTOS[PADRAO])
    modelo = tabela.get(chave)
    if modelo is None:
        return f"⟦{chave}⟧"
    prontos = {nome: NumeroTela(valor, casas) if type(valor) is float else valor for nome, valor in params.items()}
    for nome, prefixo in _TRADUZ_PARAMETRO.items():
        if nome in prontos and isinstance(prontos[nome], str):
            prontos[nome] = tabela.get(prefixo + prontos[nome], prontos[nome])
    try:
        return modelo.format(**prontos)
    except (KeyError, IndexError, ValueError):
        return f"{modelo} {params}"


class Tradutor:
    """O tradutor de uma língua escolhida e das casas decimais da tela (a interface guarda um e troca os dois).

    `casas`: as casas decimais dos números (idiomas/numeros.py); None = todos os dígitos. Um Tradutor sem `casas`
    escreve todos os dígitos; a janela principal cria o seu com a escolha gravada (CASAS_PADRAO na 1.ª abertura, a
    escolha do dono) e o passa às janelas das análises. `exato()` devolve o tradutor da mesma língua com todos os
    dígitos — o da dica, do Copy e do Export (D-2026-12-19-4)."""

    def __init__(self, lingua: str = PADRAO, casas: int | None = None) -> None:
        self.lingua = lingua if lingua in LINGUAS else PADRAO
        self.casas = casas

    def __call__(self, chave: str, /, **params: Any) -> str:
        return traduzir(chave, self.lingua, self.casas, **params)

    def numero(self, valor: float) -> str:
        """O número sozinho, com as casas da tela (o valor de uma tabela)."""
        return formatar(valor, self.casas)

    def exato(self) -> Tradutor:
        """O tradutor da mesma língua com todos os dígitos (o repr)."""
        return Tradutor(self.lingua, None)
