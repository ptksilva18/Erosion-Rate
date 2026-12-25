"""AS EQUAÇÕES que o usuário escreveu para uma análise: o que se guarda no projeto e a conferência de cada uma contra as variáveis que há.

Cada uma é um dicionário do arquivo:
    nome          o que a caixa de escolha e o desenho mostram; não há dois iguais, nem que só as maiúsculas distingam
    expressao     o texto dela (core/equacoes/sintaxe.py)
    unidade       a em que se mostra; vazia, a do SI

A leitura do arquivo confere a FORMA. Uma equação que esta versão não entende (uma variável de uma versão mais nova) fica guardada como está, e a janela diz o
erro dela: um projeto não perde o que não se consegue mostrar.
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np

from core.equacoes import avaliar, sintaxe, tipos, unidades
from core.equacoes.avaliar import Dados
from core.equacoes.catalogo import Catalogo, Lugar
from core.equacoes.erros import ErroEquacao
from core.equacoes.sintaxe import No
from core.equacoes.tipos import Tipo
from core.equacoes.unidades import Unidade

NOME_MAXIMO, UNIDADE_MAXIMA = 40, 64              # caracteres
MUITAS = 50


@dataclass(frozen=True)
class Equacao:
    nome: str
    expressao: str
    unidade: str = ""


@dataclass(frozen=True)
class Conferida:
    equacao: Equacao
    arvore: No
    tipo: Tipo
    unidade: Unidade                    # a em que se mostra

    @property
    def nome_da_unidade(self) -> str:
        return self.unidade.texto


def conferir(equacao: Equacao, catalogo: Catalogo) -> Conferida:
    """ErroEquacao quando ela não faz sentido; o lugar de um erro na unidade é a equação inteira."""
    arvore = sintaxe.ler(equacao.expressao)
    tipo = tipos.da_equacao(arvore, catalogo)
    if not equacao.unidade.strip():
        return Conferida(equacao, arvore, tipo, Unidade(1.0, tipo.dimensao, unidades.escrever(tipo.dimensao)))
    try:
        unidade = unidades.ler(equacao.unidade)
    except unidades.ErroUnidade as erro:
        raise ErroEquacao("unidade", (0, 0), pedaco=str(erro)) from None
    if unidade.dimensao != tipo.dimensao:
        raise ErroEquacao("outra_unidade", (0, 0), unidade=unidade.texto, da_equacao=unidades.escrever(tipo.dimensao) or "1")
    return Conferida(equacao, arvore, tipo, unidade)


def valores(c: Conferida, dados: Dados, lugar: Lugar, catalogo: Catalogo, feitas: Mapping[No, np.ndarray] | None = None) -> np.ndarray:
    """Um por ponto do lugar, na unidade em que se mostra (core/equacoes/avaliar.avaliar)."""
    return np.broadcast_to(avaliar.avaliar(c.arvore, dados, lugar, catalogo, feitas), (dados.pontos(lugar),)) / c.unidade.fator


def recusar_nome(nome: str, outros: Iterable[str]) -> str | None:
    """A chave do que há de errado com um nome, ou None. `outros`: os das outras equações."""
    if not nome.strip():
        return "erro.equacao.nome_vazio"
    if len(nome) > NOME_MAXIMO:
        return "erro.equacao.nome_comprido"
    if not nome.isprintable() or nome != nome.strip():
        return "erro.equacao.nome_caractere"
    return "erro.equacao.nome_repetido" if nome.casefold() in {outro.casefold() for outro in outros} else None


# ---- o arquivo -------------------------------------------------------------------------------------------------------------------------------------
def de_lista(bruto: Any) -> tuple[Equacao, ...]:
    """As do arquivo; ValueError com o campo."""
    if not isinstance(bruto, list) or len(bruto) > MUITAS:
        raise ValueError("equacoes")
    lidas: list[Equacao] = []
    for i, uma in enumerate(bruto):
        campo = f"equacoes.{i}"
        if not isinstance(uma, dict) or not {"nome", "expressao"} <= set(uma) <= {"nome", "expressao", "unidade"}:
            raise ValueError(campo)
        for chave, tamanho in (("nome", NOME_MAXIMO), ("expressao", sintaxe.TAMANHO_MAXIMO), ("unidade", UNIDADE_MAXIMA)):
            texto = uma.get(chave, "")
            if not isinstance(texto, str) or len(texto) > tamanho:
                raise ValueError(f"{campo}.{chave}")
        lida = Equacao(uma["nome"], uma["expressao"], uma.get("unidade", ""))
        if recusar_nome(lida.nome, (outra.nome for outra in lidas)) is not None:
            raise ValueError(f"{campo}.nome")
        lidas.append(lida)
    return tuple(lidas)


def para_lista(equacoes: Iterable[Equacao]) -> list[dict[str, str]]:
    return [{chave: valor for chave, valor in asdict(e).items() if valor or chave != "unidade"} for e in equacoes]
