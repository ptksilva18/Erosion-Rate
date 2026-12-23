"""Os erros do que roda fora do programa."""
from __future__ import annotations

from core.dnv.avisos import ErroEntrada


class ErroExecucao(ErroEntrada):
    """Um passo fora do programa que não deu certo (a instalação não se acha, um utilitário parou, a pasta não é do programa),
    com a chave do texto e os campos, como o ErroEntrada: a tela o escreve do mesmo jeito."""


class Divergiu(ErroExecucao):
    """Os números da conta cresceram sem limite: o que ela gravou não serve para nada."""


class Parado(Exception):
    """O usuário mandou parar."""
