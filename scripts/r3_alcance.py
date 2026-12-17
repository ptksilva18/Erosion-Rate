"""O ALCANCE de um commit (a regra R3): as réguas que PODEM mover, NOMEADAS ANTES do commit — e LIDAS.

Monta o grafo de imports do repositório pela AST, parte dos arquivos mudados e devolve os arquivos de
teste que dependem deles (direta ou transitivamente) e os que os citam pelo NOME (dados, fixtures).
Por quê: «a lista das réguas que caem não se copia do commit parecido»; quem prevê o alcance antes
de mexer descobre o efeito colateral antes do push, não depois.

Uso:
  python scripts/r3_alcance.py                       os mudados = git diff HEAD + os não rastreados
  python scripts/r3_alcance.py core/projeto.py …     os mudados dados à mão
  python scripts/r3_alcance.py --saida arquivos/AAMMDD_r3.txt
A última linha traz o comando do vigia para rodar só essas réguas.
"""
from __future__ import annotations

import argparse
import ast
import subprocess
import sys
from collections import defaultdict, deque
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
FORA = {".venv", "venv", "arquivos", ".git", "build", "dist", "__pycache__"}


def _modulo(caminho: Path) -> str:
    partes = list(caminho.relative_to(RAIZ).with_suffix("").parts)
    if partes[-1] == "__init__":
        partes = partes[:-1]
    return ".".join(partes)


def _arquivos_py() -> list[Path]:
    return [p for p in RAIZ.rglob("*.py") if not (set(p.relative_to(RAIZ).parts) & FORA)]


def _imports(caminho: Path, modulos: set[str]) -> set[str]:
    try:
        arvore = ast.parse(caminho.read_text(encoding="utf-8"), str(caminho))
    except SyntaxError:
        return set()
    pacote = _modulo(caminho).split(".")
    if caminho.name != "__init__.py":
        pacote = pacote[:-1]
    achados: set[str] = set()
    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            nomes = [a.name for a in no.names]
        elif isinstance(no, ast.ImportFrom):
            base = no.module or ""
            if no.level:
                raiz = pacote[: len(pacote) - (no.level - 1)] if no.level > 1 else pacote
                base = ".".join([*raiz, base] if base else raiz)
            nomes = [base] + [f"{base}.{a.name}" for a in no.names]
        else:
            continue
        for nome in nomes:
            partes = nome.split(".")
            for i in range(len(partes), 0, -1):  # o módulo e os pacotes acima dele
                candidato = ".".join(partes[:i])
                if candidato in modulos:
                    achados.add(candidato)
    return achados


def _mudados_do_git() -> list[str]:
    def git(*args: str) -> list[str]:
        proc = subprocess.run(["git", "--no-pager", "-c", "core.quotepath=false", *args], cwd=RAIZ,
                              capture_output=True, encoding="utf-8")
        return [l.strip() for l in proc.stdout.splitlines() if l.strip()]
    return sorted(set(git("diff", "--name-only", "HEAD")) | set(git("ls-files", "--others", "--exclude-standard")))


def alcance(mudados: list[str]) -> tuple[list[str], list[str]]:
    arquivos = _arquivos_py()
    por_modulo = {_modulo(p): p for p in arquivos}
    modulos = set(por_modulo)
    dependentes: dict[str, set[str]] = defaultdict(set)
    for mod, caminho in por_modulo.items():
        for importado in _imports(caminho, modulos):
            dependentes[importado].add(mod)
    inicio = {_modulo(RAIZ / m) for m in mudados if m.endswith(".py") and (RAIZ / m).exists()}
    vistos, fila = set(inicio), deque(inicio)
    while fila:
        for dep in dependentes[fila.popleft()]:
            if dep not in vistos:
                vistos.add(dep)
                fila.append(dep)
    testes = sorted(por_modulo[m].relative_to(RAIZ).as_posix() for m in vistos
                    if m in por_modulo and por_modulo[m].name.startswith("test_"))
    # pelo NOME: os arquivos mudados (dados, fixtures) e os módulos alcançados que um teste roda como
    # processo filho (um arnês chamado pelo caminho não aparece no grafo de imports)
    nomes = {Path(m).name for m in mudados} | {por_modulo[m].name for m in vistos if m in por_modulo
                                                 and por_modulo[m].name != "__init__.py"}
    por_texto = sorted({p.relative_to(RAIZ).as_posix() for p in arquivos if p.name.startswith("test_")
                        and any(n in p.read_text(encoding="utf-8", errors="replace") for n in nomes)} - set(testes))
    return testes, por_texto


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mudados", nargs="*")
    p.add_argument("--saida", default=None)
    a = p.parse_args()
    mudados = a.mudados or _mudados_do_git()
    testes, por_texto = alcance(mudados)
    linhas = [f"R3 · mudados ({len(mudados)}):", *[f"  {m}" for m in mudados],
              f"R3 · réguas pelo grafo de imports ({len(testes)}):", *[f"  {t}" for t in testes],
              f"R3 · réguas que citam um arquivo mudado pelo nome ({len(por_texto)}):", *[f"  {t}" for t in por_texto]]
    todas = testes + por_texto
    linhas.append("R3 · rodar: python scripts/roda_suite.py nos --saida arquivos/vigia/r3 -- " + " ".join(todas)
                  if todas else "R3 · nenhuma régua alcançada — confira se os mudados são mesmo só docs")
    texto = "\n".join(linhas)
    print(texto)
    if a.saida:
        Path(a.saida).parent.mkdir(parents=True, exist_ok=True)
        Path(a.saida).write_text(texto + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
