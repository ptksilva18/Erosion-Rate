"""O PRÉ/PÓS-PORTÃO: roda cada régua numérica de portão (`scripts/gates/gate_*.py`) e compara a saída
com a linha de base VERSIONADA (`tests/baselines/gates/<nome>_vigente.txt`), imprimindo o VALOR e o CAMINHO.

Por quê: «exit 0» não é evidência — o portão mostra quantas linhas comparou e onde está a base; e
«idêntico» sobre zero linhas não prova nada (uma base vazia é falha, não sucesso).

Uso:
  python scripts/pre_gate.py PRE_<data>                  roda e compara (exit 0 = todas idênticas)
  python scripts/pre_gate.py POS_<data>
  python scripts/pre_gate.py VIGENTE_<data> --registrar <nome>   promove a saída a base (SÓ por decisão)
Cada gate é um script que imprime linhas `nome = valor` deterministas (repr para números).
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
GATES = RAIZ / "scripts" / "gates"
BASES = RAIZ / "tests" / "baselines" / "gates"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("rotulo")
    p.add_argument("--registrar", default=None, help="o nome do gate cuja saída vira a base vigente")
    a = p.parse_args()
    destino = RAIZ / "arquivos" / "gates" / a.rotulo
    destino.mkdir(parents=True, exist_ok=True)
    gates = sorted(GATES.glob("gate_*.py"))
    if not gates:
        print(f"PRE_GATE {a.rotulo}: 0 réguas de portão registradas em {GATES.relative_to(RAIZ).as_posix()} (nada a comparar)")
        return 0
    identicas = 0
    for gate in gates:
        nome = gate.stem
        proc = subprocess.run([sys.executable, str(gate)], cwd=RAIZ, capture_output=True,
                              env={**os.environ, "PYTHONIOENCODING": "utf-8"}, encoding="utf-8", timeout=3600)
        saida = destino / f"{nome}.txt"
        saida.write_text(proc.stdout.replace("\r\n", "\n"), encoding="utf-8", newline="\n")
        base = BASES / f"{nome}_vigente.txt"
        if a.registrar == nome:
            base.write_text(saida.read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
            print(f"GATE {nome}: REGISTRADA como base vigente → {base.relative_to(RAIZ).as_posix()}")
        atual = saida.read_text(encoding="utf-8").splitlines()
        if proc.returncode != 0:
            veredito = f"FALHOU (exit {proc.returncode}): {proc.stderr.strip()[-300:]}"
        elif not base.exists():
            veredito = "SEM BASE versionada"
        else:
            antes = base.read_text(encoding="utf-8").splitlines()
            difs = sum(1 for x, y in zip(antes, atual) if x != y) + abs(len(antes) - len(atual))
            if not antes:
                veredito = "BASE VAZIA — não prova nada"
            elif difs == 0:
                veredito = f"IDÊNTICO ({len(atual)} linhas)"
                identicas += 1
            else:
                veredito = f"DIFERE em {difs} de {max(len(antes), len(atual))} linhas"
        print(f"GATE {nome}: {veredito} · base {base.relative_to(RAIZ).as_posix()} · saída {saida.relative_to(RAIZ).as_posix()}")
    print(f"PRE_GATE {a.rotulo}: {identicas} de {len(gates)} idênticas")
    return 0 if identicas == len(gates) else 1


if __name__ == "__main__":
    sys.exit(main())
