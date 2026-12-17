"""O CENSO dos débitos: conta os abertos por classe, os fechados e os que estão SEM data de medição.

Lê as tabelas de `docs/MAPA_DEBITOS.md` (abertos) e `docs/MAPA_DEBITOS_FECHADOS.md` (fechados): cada
linha cuja 1.ª célula é um ID entre crases — | `NOME-DO-DEBITO-1` | classe | aberto em | medido em | … |
Por quê: um débito sem data de medição é um número que ninguém sabe se ainda vale; e a conta fecha
CONTRA o número de fora (o censo anterior + nascidos − fechados), nunca de cabeça.
⚠️ O total de abertos NÃO é métrica de progresso.

Uso: python scripts/censo_debitos.py [--lista]
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ABERTOS = RAIZ / "docs" / "MAPA_DEBITOS.md"
FECHADOS = RAIZ / "docs" / "MAPA_DEBITOS_FECHADOS.md"
CLASSES = "ABCDEF"
LINHA = re.compile(r"^\|\s*`(?P<id>[A-Z0-9][A-Z0-9_-]*)`\s*\|(?P<resto>.*)\|\s*$")


def ler(caminho: Path) -> list[dict[str, str]]:
    itens = []
    if not caminho.exists():
        return itens
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        m = LINHA.match(linha.strip())
        if not m:
            continue
        celulas = [c.strip() for c in m.group("resto").split("|")]
        celulas += [""] * (3 - len(celulas))
        itens.append({"id": m.group("id"), "classe": celulas[0].strip("* ").upper(),
                      "aberto": celulas[1], "medido": celulas[2]})
    return itens


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--lista", action="store_true", help="imprime os IDs abertos, por classe")
    a = p.parse_args()
    abertos, fechados = ler(ABERTOS), ler(FECHADOS)
    ids = [i["id"] for i in abertos]
    repetidos = sorted(k for k, v in Counter(ids).items() if v > 1)
    invalidos = [i["id"] for i in abertos if i["classe"] not in CLASSES]
    sem_data = [i["id"] for i in abertos if not re.search(r"\d{4}-\d{2}-\d{2}", i["medido"])]
    reabertos = sorted(set(ids) & {i["id"] for i in fechados})
    por_classe = Counter(i["classe"] for i in abertos if i["classe"] in CLASSES)
    classes = " ".join(f"{c}:{por_classe.get(c, 0)}" for c in CLASSES)
    print(f"abertos = {len(abertos)} ({classes}) | fechados = {len(fechados)} | sem data de medição = {len(sem_data)}")
    for rotulo, lista in (("classe inválida", invalidos), ("ID repetido", repetidos), ("aberto E fechado", reabertos)):
        if lista:
            print(f"⚠️ {rotulo}: {', '.join(lista)}")
    if a.lista:
        for c in CLASSES:
            for i in abertos:
                if i["classe"] == c:
                    print(f"{c}  {i['id']}  medido em {i['medido'] or '—'}")
    return 1 if (invalidos or repetidos or reabertos) else 0


if __name__ == "__main__":
    sys.exit(main())
