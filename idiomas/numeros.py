"""Os números da TELA com as casas decimais escolhidas (D-2026-12-19-4): o texto, nunca o dado.

O dono pediu «controle de casas decimais, 3 fica bom para tudo» e escolheu a forma no cartão da fase 5: a tela toda
(as tabelas, o Properties, o Messages, os textos dos desenhos e dos gráficos) com N casas, de 0 a 10, escolhidas em
View → Decimal places; o valor exato (`repr`, a precisão inteira do float) continua na dica de cada valor, no Copy e
no Export; o arquivo do projeto guarda o número inteiro. `None` = «todos os dígitos»: a tela em `repr`, como antes.

A forma (`formatar`):
  - com N casas, o ponto decimal fixo: f"{x:.Nf}" (o arredondamento do Python, pelo valor binário exato do float);
  - um valor diferente de zero com |x| < 10^−N, que com N casas fixas viraria 0.000 (ou perderia todos os dígitos
    significativos), vai em notação científica com N casas na mantissa: f"{x:.Ne}" (1.234e-05);
  - o infinito e o NaN vão como o `repr` (inf, -inf, nan): não há casa decimal a escolher;
  - o separador decimal é SEMPRE o ponto, em qualquer língua, sem separador de milhar: é o mesmo que as entradas
    aceitam (D-2026-12-18-6, leitura 6) — um número copiado da tela volta a ser lido igual.
Nada aqui muda um número do domínio: só o texto que a tela mostra.

Não importa nada de interface (régua tests/unit/test_camadas.py).
"""
from __future__ import annotations

import math

CASAS_PADRAO = 3          # «3 fica bom para tudo» (o dono, 2026-12-19)
CASAS_MAXIMO = 10
OPCOES = tuple(range(CASAS_MAXIMO + 1))  # as escolhas do menu; além delas, None = todos os dígitos


def validar(casas: object) -> int | None:
    """As casas guardadas nas configurações → um inteiro de 0 a CASAS_MAXIMO, ou None (todos os dígitos).
    Qualquer outro valor é recusado com ValueError (a configuração gravada à mão não vira um número adivinhado)."""
    if casas is None:
        return None
    if isinstance(casas, bool) or not isinstance(casas, int) or not 0 <= casas <= CASAS_MAXIMO:
        raise ValueError(f"casas decimais fora de 0..{CASAS_MAXIMO}: {casas!r}")
    return casas


def formatar(valor: float, casas: int | None) -> str:
    """O texto de `valor` na tela com `casas` casas decimais (o docstring do módulo); None = `repr`."""
    if casas is None or not math.isfinite(valor):
        return repr(valor)
    if valor != 0.0 and abs(valor) < 10.0 ** -casas:
        return f"{valor:.{casas}e}"
    return f"{valor:.{casas}f}"


class NumeroTela:
    """Um float que se escreve com as casas escolhidas DENTRO de um texto de idiomas/: os textos usam «{valor!r}»
    (o repr, a regra de antes), e o `!r` chama `__repr__` — aqui, `formatar`. `valor` guarda o número inteiro."""

    __slots__ = ("valor", "casas")

    def __init__(self, valor: float, casas: int | None) -> None:
        self.valor = valor
        self.casas = casas

    def __repr__(self) -> str:
        return formatar(self.valor, self.casas)

    def __str__(self) -> str:
        return formatar(self.valor, self.casas)

    def __format__(self, especificacao: str) -> str:
        return format(formatar(self.valor, self.casas), especificacao)
