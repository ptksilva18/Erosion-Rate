"""O ACERVO é um arquivo: `tests/baselines/fixture/` guarda o(s) arquivo(s) de caso que as réguas usam,
cada um com o seu sha256 em `ACERVO.txt`. Nada entra nem muda sem decisão registrada (docs/DECISOES.md).

Por quê: réguas que fabricam os seus casos a partir de UM arquivo conhecido não apodrecem em silêncio;
um acervo que cresce sem dono vira lixo que ninguém sabe se ainda vale.

Uso:
  python scripts/check_fixture_archive.py              verifica (exit 0 = íntegro)
  python scripts/check_fixture_archive.py --registrar  regrava o ACERVO.txt (SÓ com a decisão registrada)
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PASTA = RAIZ / "tests" / "baselines" / "fixture"
LISTA = PASTA / "ACERVO.txt"


def _sha(caminho: Path) -> str:
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


def _no_disco() -> dict[str, Path]:
    return {p.name: p for p in sorted(PASTA.iterdir()) if p.is_file() and p.name != LISTA.name}


def verificar() -> tuple[bool, list[str]]:
    msgs: list[str] = []
    registrados: dict[str, str] = {}
    if LISTA.exists():
        for linha in LISTA.read_text(encoding="utf-8").splitlines():
            if linha.strip() and not linha.startswith("#"):
                sha, nome = linha.split(None, 1)
                registrados[nome.strip()] = sha
    disco = _no_disco()
    for nome in sorted(set(disco) - set(registrados)):
        msgs.append(f"NÃO REGISTRADO no acervo: {nome}")
    for nome in sorted(set(registrados) - set(disco)):
        msgs.append(f"FALTA no disco: {nome}")
    integros = 0
    for nome in sorted(set(registrados) & set(disco)):
        atual = _sha(disco[nome])
        if atual == registrados[nome]:
            integros += 1
        else:
            msgs.append(f"MUDOU: {nome} (sha256 {atual[:16]} ≠ registrado {registrados[nome][:16]})")
    ok = not msgs
    msgs.append(f"ACERVO: {integros} de {len(registrados)} íntegros · {len(disco)} no disco · {'OK' if ok else 'DIVERGENTE'}")
    return ok, msgs


def registrar() -> None:
    linhas = ["# sha256  arquivo — o acervo das réguas; muda só com decisão registrada em docs/DECISOES.md"]
    linhas += [f"{_sha(p)}  {nome}" for nome, p in _no_disco().items()]
    LISTA.write_text("\n".join(linhas) + "\n", encoding="utf-8", newline="\n")
    print(f"ACERVO: registrados {len(linhas) - 1} arquivo(s) em {LISTA.relative_to(RAIZ).as_posix()}")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--registrar", action="store_true")
    a = p.parse_args()
    PASTA.mkdir(parents=True, exist_ok=True)
    if a.registrar:
        registrar()
    ok, msgs = verificar()
    print("\n".join(msgs))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
