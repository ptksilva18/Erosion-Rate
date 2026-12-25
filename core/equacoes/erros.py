"""O erro de uma equação: a chave do texto dele, como um ErroEntrada, e o pedaço dela em que está, para a janela o mostrar."""
from __future__ import annotations

from typing import Any

from core.dnv.avisos import ErroEntrada


class ErroEquacao(ErroEntrada):
    """`onde`: (o primeiro caractere, o que vem depois do último) do pedaço errado no texto da equação."""

    def __init__(self, chave: str, onde: tuple[int, int], /, **params: Any) -> None:
        super().__init__("erro.equacao." + chave, **params)
        self.onde = onde
