"""Os textos que a tela guarda para mostrar DEPOIS: a chave e os campos, não o texto pronto.

Por quê: o painel Messages guarda as linhas da sessão inteira. Um texto pronto fica na língua em que foi escrito, e
o dono viu, no print em português, as linhas antigas em inglês (a origem e o texto). Guardando a chave e os campos,
cada linha se escreve de novo na língua da tela de agora (`em(valor, t)`).

- `Chave`: uma chave de `idiomas/` e os campos dela; um campo pode ser outro texto guardado (um erro dentro de uma
  linha do registro, o nome de uma análise), que também se escreve na língua de agora.
- `Lista`: vários textos guardados lado a lado (os nomes das análises que dependem de outra).
- `NomeAnalise`: o nome de uma análise COMO ERA na hora da mensagem. O nome dado pelo usuário fica igual em toda
  língua. O automático guarda os pedaços (o tipo, a ordem entre as do mesmo tipo e, na erosão, o componente) e se
  escreve na língua de agora. Assim, renomear ou apagar a análise depois não muda as linhas antigas.

Um valor que não é texto guardado passa como está: o número segue para o campo da chave, que o escreve em repr, e o
texto que vem de fora do programa (a mensagem de erro do sistema operacional) fica como veio. Não há texto de tela
aqui: só as chaves (D-2026-12-17-4).
"""
from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import Any

Traduz = Callable[..., str]


def em(valor: Any, t: Traduz) -> Any:
    """O valor na língua de `t`: um texto guardado (o que tem o método `em`) se escreve; outro valor passa igual."""
    escrever = getattr(valor, "em", None)
    return escrever(t) if callable(escrever) else valor


@dataclass(frozen=True)
class Chave:
    chave: str
    campos: tuple[tuple[str, Any], ...] = ()

    def em(self, t: Traduz) -> str:
        return t(self.chave, **{nome: em(valor, t) for nome, valor in self.campos})


def chave(nome: str, /, **campos: Any) -> Chave:
    """`chave("ui.log.calculado", nome=…)`: o texto guardado de uma chave, com os campos na ordem dada."""
    return Chave(nome, tuple(campos.items()))


@dataclass(frozen=True)
class Lista:
    itens: tuple[Any, ...]
    separador: str = ", "

    def em(self, t: Traduz) -> str:
        return self.separador.join(str(em(item, t)) for item in self.itens)


def lista(itens: Iterable[Any]) -> Lista:
    return Lista(tuple(itens))


@dataclass(frozen=True)
class NomeAnalise:
    nome: str                  # o nome dado pelo usuário ("" = o automático)
    tipo: str                  # o tipo da análise, como está no arquivo
    n: int                     # a ordem entre as análises do mesmo tipo
    chave_tipo: str | None     # a chave do nome do tipo; None = um tipo que esta versão não conhece
    componente: str | None     # o componente, na erosão com entradas lidas; None nos outros casos
    detalhe: str | None = None  # a chave de um detalhe do nome (na rota: a linha, produção ou anular)

    def em(self, t: Traduz) -> str:
        if self.nome:
            return self.nome
        if self.chave_tipo is None:
            return t("ui.analise.nome.desconhecido", tipo=self.tipo, n=self.n)
        if self.componente is not None:
            return t("ui.analise.nome.erosao", n=self.n, componente=t("componente." + self.componente))
        if self.detalhe is not None:
            return t("ui.analise.nome.detalhe", tipo=t(self.chave_tipo), n=self.n, detalhe=t(self.detalhe))
        return t("ui.analise.nome.automatico", tipo=t(self.chave_tipo), n=self.n)
