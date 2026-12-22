"""As camadas: o domínio (`core/`) e o que roda fora do programa (`execucao/`) não importam a interface, e o domínio não importa
`execucao/`. Verificado pela AST, arquivo a arquivo."""
from __future__ import annotations

import ast
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
CAMADAS_SEM_GUI = ["core", "execucao", "idiomas"]  # acrescente aqui cada pacote de domínio novo
PROIBIDOS = ("gui", "PyQt6", "PyQt5", "PySide6", "PySide2", "matplotlib.pyplot")


def _importados(arvore: ast.AST) -> list[str]:
    nomes: list[str] = []
    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            nomes += [a.name for a in no.names]
        elif isinstance(no, ast.ImportFrom) and no.module and no.level == 0:
            nomes.append(no.module)
    return nomes


def test_dominio_nao_importa_a_interface():
    arquivos = [p for camada in CAMADAS_SEM_GUI for p in sorted((RAIZ / camada).rglob("*.py"))]
    assert arquivos, "nenhum arquivo varrido — a régua não provaria nada"
    violacoes = []
    for caminho in arquivos:
        proibidos = PROIBIDOS if caminho.is_relative_to(RAIZ / "execucao") else (*PROIBIDOS, "execucao")
        for nome in _importados(ast.parse(caminho.read_text(encoding="utf-8"), str(caminho))):
            if any(nome == p or nome.startswith(p + ".") for p in proibidos):
                violacoes.append(f"{caminho.relative_to(RAIZ)}: import {nome}")
    print(f"varridos {len(arquivos)} arquivos; violações {len(violacoes)}")
    assert violacoes == [], "\n".join(violacoes)
