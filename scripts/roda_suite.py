"""O VIGIA — toda corrida de suíte passa por aqui, sem exceção.

Por quê: um pytest solto não deixa rastro, pode correr ao lado de outro, deixa processos órfãos e
o «exit 0» dele não diz quantos testes rodaram. O vigia trava a corrida única, grava o comando, o
log, o JUnit e um status.json, mata e conta os órfãos, e fecha com UMA linha que se cola no relatório:

  SUITE: PASS passed=… failed=0 errors=0 skipped=… xfailed=… quedas=0 limites=0 orfaos_depois=0 tempo=…s

Modos:
  completo                 a suíte inteira (paralela, se o pytest-xdist existir)
  sem-pesados              sem as réguas marcadas @pytest.mark.pesado (o passo por commit)
  nos -- <ids do pytest>   só os nós dados (as réguas nomeadas pela r3_alcance.py)
  coleta                   só coleta: grava a lista ao nó (`--comparar-com` diz novos e retirados)

Exemplos (por extenso):
  python scripts/roda_suite.py completo --saida arquivos/vigia/V_final
  python scripts/roda_suite.py nos --saida arquivos/vigia/isca1 -- tests/unit/test_projeto.py
  python scripts/roda_suite.py coleta --saida arquivos/vigia/coleta_POS --comparar-com arquivos/vigia/coleta_PRE/coleta.txt
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import os
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import psutil

RAIZ = Path(__file__).resolve().parents[1]
TRAVA = RAIZ / "arquivos" / "vigia" / "EM_CORRIDA.lock"


def _rel(caminho: Path) -> str:
    """O caminho relativo à RAIZ, em barras — o que vai aos documentos não carrega a pasta da máquina."""
    try:
        return caminho.resolve().relative_to(RAIZ).as_posix()
    except ValueError:
        return str(caminho)


def _travar() -> None:
    TRAVA.parent.mkdir(parents=True, exist_ok=True)
    if TRAVA.exists():
        try:
            pid = int(TRAVA.read_text(encoding="utf-8").strip() or "0")
        except ValueError:
            pid = 0
        if pid and psutil.pid_exists(pid):
            print(f"VIGIA: RECUSADO — já há uma corrida (pid {pid}); uma corrida de cada vez.")
            sys.exit(2)
        print(f"VIGIA: trava velha removida (pid {pid} não existe)")
    TRAVA.write_text(str(os.getpid()), encoding="utf-8")


def _head() -> str:
    try:
        proc = subprocess.run(["git", "--no-pager", "rev-parse", "--verify", "--quiet", "HEAD"], cwd=RAIZ,
                              capture_output=True, encoding="utf-8", timeout=30)
    except (OSError, subprocess.SubprocessError):
        return "?"
    return proc.stdout.strip() if proc.returncode == 0 else "(sem commit)"  # antes do 1.º commit não há HEAD


def _contar(junit: Path) -> dict[str, int]:
    c = {"passed": 0, "failed": 0, "errors": 0, "skipped": 0, "xfailed": 0}
    if not junit.exists():
        return c
    for caso in ET.parse(junit).getroot().iter("testcase"):
        filhos = {f.tag: f for f in caso}
        if "failure" in filhos:
            c["failed"] += 1
        elif "error" in filhos:
            c["errors"] += 1
        elif "skipped" in filhos:
            tipo = filhos["skipped"].get("type", "")
            c["xfailed" if tipo == "pytest.xfail" else "skipped"] += 1
        else:
            c["passed"] += 1
    return c


def _vivos(processos: set[psutil.Process]) -> list[psutil.Process]:
    """Os que ainda rodam. O Windows dá depressa o número de um processo que acabou a outro, que pode ser de outro programa: o psutil
    compara também a hora em que cada um começou, e o que só tomou o número não conta nem morre."""
    return [p for p in processos if p.is_running()]


def _quem(processo: psutil.Process) -> str:
    try:
        return f"{processo.pid} {' '.join(processo.cmdline()) or processo.name()}"
    except psutil.Error:
        return f"{processo.pid} ?"


def _matar(processos: set[psutil.Process]) -> int:
    vivos = _vivos(processos)
    for proc in vivos:
        try:
            proc.kill()
        except psutil.Error:
            pass
    psutil.wait_procs(vivos, timeout=10)
    return len(_vivos(processos))


def _coleta(saida: Path, comparar: Path | None) -> int:
    proc = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q"], cwd=RAIZ,
                          capture_output=True, env={**os.environ, "PYTHONIOENCODING": "utf-8"}, encoding="utf-8")
    nos = sorted(l.strip() for l in proc.stdout.splitlines() if "::" in l)
    (saida / "coleta.txt").write_text("\n".join(nos) + "\n", encoding="utf-8")
    if proc.returncode != 0 or not nos:
        # a coleta que falha não pode parecer «0 nós»: a causa sai na tela (um import quebrado, o pytest ausente)
        print(f"COLETA: FALHOU — exit {proc.returncode} · {len(nos)} nós · python {sys.executable}")
        print((proc.stdout + proc.stderr)[-4000:])
        return 1
    print(f"COLETA: {len(nos)} nós → {_rel(saida / 'coleta.txt')}")
    if comparar is not None:
        antes = set(comparar.read_text(encoding="utf-8").split())
        novos, retirados = sorted(set(nos) - antes), sorted(antes - set(nos))
        print(f"COLETA: antes {len(antes)} ({_rel(comparar)}) · agora {len(nos)} · novos {len(novos)} · retirados {len(retirados)}")
        for n in novos:
            print(f"  + {n}")
        for n in retirados:
            print(f"  - {n}")
        return 1 if retirados else 0
    return 0 if proc.returncode == 0 else 1


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("modo", choices=["completo", "sem-pesados", "nos", "coleta"])
    p.add_argument("--saida", default=None, help="pasta do log e do status (padrão: arquivos/vigia/<data_hora>)")
    p.add_argument("--serial", action="store_true", help="sem paralelismo")
    p.add_argument("--limite", type=int, default=3600, help="segundos até matar a corrida (conta como limite)")
    p.add_argument("--comparar-com", type=Path, default=None, help="coleta: a lista de antes")
    p.add_argument("nos_pytest", nargs="*", help="no modo nos: os ids do pytest (depois de --)")
    a = p.parse_args()
    saida = Path(a.saida) if a.saida else Path("arquivos") / "vigia" / dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    if not saida.is_absolute():
        saida = RAIZ / saida  # relativa à RAIZ, de onde quer que se chame (o pytest roda na RAIZ)
    saida.mkdir(parents=True, exist_ok=True)
    _travar()
    try:
        if a.modo == "coleta":
            comparar = a.comparar_com
            if comparar is not None and not comparar.is_absolute():
                comparar = RAIZ / comparar  # como a --saida: relativa à RAIZ
            return _coleta(saida, comparar)
        cmd = [sys.executable, "-m", "pytest", "-q", "-rfE", f"--junitxml={saida / 'junit.xml'}"]
        paralelo = not a.serial and importlib.util.find_spec("xdist") is not None
        if paralelo:
            cmd += ["-n", "auto", "--dist", "loadgroup"]
        if a.modo == "sem-pesados":
            cmd += ["-m", "not pesado"]
        if a.modo == "nos":
            if not a.nos_pytest:
                print("VIGIA: o modo nos exige os ids depois de --")
                return 2
            cmd += a.nos_pytest
        inicio_iso = dt.datetime.now().isoformat(timespec="seconds")
        inicio = time.monotonic()
        descendentes: set[psutil.Process] = set()
        limites = 0
        with open(saida / "log.txt", "w", encoding="utf-8") as log:
            log.write(" ".join(cmd) + "\n")
            log.flush()
            proc = subprocess.Popen(cmd, cwd=RAIZ, stdout=log, stderr=subprocess.STDOUT,
                                    env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            pai = psutil.Process(proc.pid)
            while proc.poll() is None:
                try:
                    descendentes |= set(pai.children(recursive=True))
                except psutil.Error:
                    pass
                if time.monotonic() - inicio > a.limite:
                    limites = 1
                    _matar(descendentes | {pai})
                    break
                time.sleep(0.5)
            proc.wait()
        tempo = time.monotonic() - inicio
        orfaos = set(_vivos(descendentes))
        quem = sorted(_quem(p) for p in orfaos)          # antes de morrerem: depois não dizem mais o nome
        orfaos_depois = _matar(orfaos)
        c = _contar(saida / "junit.xml")
        texto_log = (saida / "log.txt").read_text(encoding="utf-8", errors="replace")
        quedas = texto_log.count("node down") + texto_log.count("worker crashed") + (1 if proc.returncode not in (0, 1) else 0)
        total = sum(c.values())
        ok = (proc.returncode == 0 and total > 0 and c["failed"] == 0 and c["errors"] == 0
              and quedas == 0 and limites == 0 and orfaos_depois == 0)
        linha = (f"SUITE: {'PASS' if ok else 'FAIL'} passed={c['passed']} failed={c['failed']} errors={c['errors']} "
                 f"skipped={c['skipped']} xfailed={c['xfailed']} quedas={quedas} limites={limites} "
                 f"orfaos_encontrados={len(orfaos)} orfaos_depois={orfaos_depois} tempo={tempo:.1f}s")
        status = {"linha": linha, "ok": ok, "modo": a.modo, "comando": cmd, "codigo_pytest": proc.returncode,
                  "paralelo": paralelo, "head": _head(), "inicio": inicio_iso,
                  "tempo_s": round(tempo, 1), **c, "quedas": quedas, "limites": limites,
                  "orfaos_encontrados": len(orfaos), "orfaos_depois": orfaos_depois, "orfaos": quem}
        (saida / "status.json").write_text(json.dumps(status, ensure_ascii=False, indent=1), encoding="utf-8")
        if not ok:
            print(texto_log[-4000:])
        print(f"VIGIA: log {_rel(saida / 'log.txt')} · status {_rel(saida / 'status.json')}")
        print(linha)
        return 0 if ok else 1
    finally:
        TRAVA.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main())
