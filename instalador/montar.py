"""MONTAR O INSTALADOR DO WINDOWS, do repositório ao arquivo que se publica, num comando só:

    py -3.14 -m instalador.montar              (na raiz do repositório, num Windows de 64 bits)

  1. um ambiente do Python só para isto, com as versões exatas de requisitos.txt e requisitos_montagem.txt;
  2. o programa empacotado pelo PyInstaller (erosion_rate.spec), sem o Control Flow Guard que os executáveis dele pedem (sem_cfg.py);
  3. a parte do solver que ele usa, tirada do instalador oficial (solver.py), e os textos das licenças (licencas.py);
  4. o instalador, pelo Inno Setup (erosion_rate.iss), e o sha256 dele.

O que vem da rede tem o sha256 escrito aqui ou em solver.json, menos as bibliotecas do Python, que têm a versão exata. O que se baixa fica em
build/baixados, e a segunda montagem não baixa de novo. O resultado sai em dist/.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from gui.versao import VERSAO
from instalador import sem_cfg, solver
from instalador.baixar import baixar, sha256

RAIZ = Path(__file__).resolve().parents[1]
BUILD, DIST = RAIZ / "build", RAIZ / "dist"
BAIXADOS, AMBIENTE = BUILD / "baixados", BUILD / "ambiente"
INNO = ("https://api.nuget.org/v3-flatcontainer/tools.innosetup/6.7.3/tools.innosetup.6.7.3.nupkg",
        "f780898e402ff80612cc8d9fcb8c6e02932bd1cb4c900ffdaa31f9341cfb49f4")
INFO_VERSAO = """VSVersionInfo(
  ffi=FixedFileInfo(filevers=({n}, 0), prodvers=({n}, 0), mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[StringFileInfo([StringTable('040904B0', [
          StringStruct('CompanyName', 'Erosion Rate project'), StringStruct('FileDescription', 'Erosion Rate'),
          StringStruct('FileVersion', '{v}'), StringStruct('ProductName', 'Erosion Rate'), StringStruct('ProductVersion', '{v}'),
          StringStruct('LegalCopyright', 'Copyright (C) 2026 Patrick Silva Oliveira')])]),
        VarFileInfo([VarStruct('Translation', [1033, 1200])])])
"""


def rodar(*comando: object, **ambiente: str) -> None:
    print("  " + " ".join(str(c) for c in comando)[:200], flush=True)
    if subprocess.run([str(c) for c in comando], cwd=RAIZ, env={**os.environ, **ambiente}).returncode:
        raise SystemExit(f"PACOTE: falhou: {comando[0]}")


def ambiente() -> Path:
    """O python do ambiente da montagem, com as bibliotecas pedidas."""
    python = AMBIENTE / "Scripts" / "python.exe"
    if not python.is_file():
        rodar(sys.executable, "-m", "venv", AMBIENTE)
    pasta = RAIZ / "instalador"
    rodar(python, "-m", "pip", "install", "--quiet", "--disable-pip-version-check", "--only-binary=:all:", "-r", pasta / "requisitos.txt",
          "-r", pasta / "requisitos_montagem.txt")
    return python


def empacotar(python: Path) -> Path:
    info = BUILD / "info_versao.txt"
    info.write_text(INFO_VERSAO.format(n=", ".join(VERSAO.split(".")), v=VERSAO), "utf-8")
    feito = BUILD / "programa"
    rodar(python, "-m", "PyInstaller", "--noconfirm", "--clean", "--distpath", feito, "--workpath", BUILD / "pyinstaller",
          RAIZ / "instalador" / "erosion_rate.spec", EROSION_RATE_INFO_VERSAO=str(info))
    pasta = feito / "ErosionRate"
    for executavel in sorted(pasta.glob("*.exe")):             # os dois do erosion_rate.spec
        sem_cfg.tirar(executavel)
    return pasta


def tirar_o_solver(python: Path) -> Path:
    dados = solver.lista()["instalador"]
    oficial = baixar(dados["url"], dados["sha256"], BAIXADOS / "solver_oficial.exe")
    destino = BUILD / "solver"
    rodar(python, "-m", "instalador.solver", oficial, destino)
    return destino


def compilador() -> Path:
    pasta = BUILD / "inno"
    if not (pasta / "tools" / "ISCC.exe").is_file():
        with zipfile.ZipFile(baixar(*INNO, BAIXADOS / "inno.zip")) as pacote:
            pacote.extractall(pasta)
    return pasta / "tools" / "ISCC.exe"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.parse_args()
    if sys.platform != "win32" or sys.maxsize < 2**32:
        raise SystemExit("PACOTE: o instalador do Windows monta-se num Windows de 64 bits")
    python = ambiente()
    programa, do_solver, licencas = empacotar(python), tirar_o_solver(python), BUILD / "licencas"
    if licencas.exists():
        shutil.rmtree(licencas)
    rodar(python, "-m", "instalador.licencas", licencas)
    DIST.mkdir(exist_ok=True)
    rodar(compilador(), "/Qp", f"/DVersao={VERSAO}", f"/DPrograma={programa}", f"/DSolver={do_solver}", f"/DLicencas={licencas}", f"/O{DIST}",
          RAIZ / "instalador" / "erosion_rate.iss")
    feito = DIST / f"ErosionRate-{VERSAO}-windows-x64-setup.exe"
    resumo = f"{sha256(feito)}  {feito.name}\n"
    (DIST / "SHA256SUMS.txt").write_text(resumo, "ascii", newline="\n")
    print(f"PACOTE: FEITO {feito} ({feito.stat().st_size / 1.0e6:.1f} MB)\n{resumo}", end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
