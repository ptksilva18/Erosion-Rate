"""O arquivo do projeto: JSON UTF-8, versionado, sem perder campo no ida-e-volta.

Por quê: um campo que o programa não conhece hoje (gravado por uma versão nova ou por outra
ferramenta) tem de voltar intacto no próximo «Salvar» — perder campo em silêncio é perder dado
do usuário. Abrir NUNCA recalcula nem altera o arquivo.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

FORMATO = 1  # sobe quando o esquema muda; a migração é explícita e testada


@dataclass
class Projeto:
    nome: str = "Untitled"
    unidades: str = "SI"
    dados: dict[str, Any] = field(default_factory=dict)
    extras: dict[str, Any] = field(default_factory=dict)  # as chaves que esta versão não conhece

    def para_dict(self) -> dict[str, Any]:
        base = dict(self.extras)
        base.update({"formato": FORMATO, "nome": self.nome, "unidades": self.unidades, "dados": self.dados})
        return base

    @classmethod
    def de_dict(cls, bruto: dict[str, Any]) -> "Projeto":
        formato = bruto.get("formato")
        if formato != FORMATO:
            raise ValueError(f"project format {formato!r} is not supported (expected {FORMATO})")
        conhecidas = {"formato", "nome", "unidades", "dados"}
        return cls(
            nome=bruto.get("nome", "Untitled"),
            unidades=bruto.get("unidades", "SI"),
            dados=dict(bruto.get("dados", {})),
            extras={k: v for k, v in bruto.items() if k not in conhecidas},
        )


def salvar(projeto: Projeto, caminho: str | Path) -> None:
    texto = json.dumps(projeto.para_dict(), ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    Path(caminho).write_text(texto, encoding="utf-8", newline="\n")


def carregar(caminho: str | Path) -> Projeto:
    return Projeto.de_dict(json.loads(Path(caminho).read_text(encoding="utf-8")))
