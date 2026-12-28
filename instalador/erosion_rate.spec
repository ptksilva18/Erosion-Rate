# A receita do PyInstaller: uma pasta com dois executáveis que usam as mesmas bibliotecas (o programa, sem janela de texto, e o que leva os grãos).
# Quem a roda é instalador/montar.py. Dentro da pasta, os arquivos que o programa lê ficam nos mesmos lugares que têm no repositório: é por isso que
# o código os acha do mesmo jeito empacotado ou não (Path(__file__).parents[…]).
import os
import sys
from pathlib import Path

RAIZ = Path(SPECPATH).parent
sys.path.insert(0, str(RAIZ))
from execucao.levar_graos import GRAOS_EMPACOTADO  # noqa: E402

LIDOS = ["LICENSE", "THIRD_PARTY_NOTICES.txt", "tests/baselines/fixture/casos_dnv.json", "docs/manual/exemplos/projeto_exemplo.json",
         *(f"docs/manual/{lingua}/MANUAL_{qual}.pdf" for lingua in ("pt", "en") for qual in ("USUARIO", "TECNICO"))]
dados = [(str(RAIZ / nome), str(Path(nome).parent)) for nome in LIDOS]
ICONE = str(RAIZ / "instalador" / "erosion_rate.ico")
VERSAO = os.environ["EROSION_RATE_INFO_VERSAO"]

programa = Analysis([str(RAIZ / "instalador" / "entrada.py")], pathex=[str(RAIZ)], datas=dados,
                    # escolhidos pelo nome ao rodar: os formatos em que um gráfico se exporta, e a vista 3D
                    hiddenimports=["matplotlib.backends.backend_svg", "matplotlib.backends.backend_pdf", "pyqtgraph.opengl"],
                    excludes=["tkinter", "pytest", "_pytest", "IPython", "scipy", "PySide6", "PyQt5", "pyqtgraph.examples"])
graos = Analysis([str(RAIZ / "instalador" / "entrada_graos.py")], pathex=[str(RAIZ)],
                 excludes=["tkinter", "PyQt6", "matplotlib", "pyqtgraph", "OpenGL", "PIL"])

# o C do Windows é do Windows (desde a versão 10): sem isto entrava no pacote a cópia que outro programa tivesse posto no PATH de quem monta
for parte in (programa, graos):
    parte.binaries = [b for b in parte.binaries if not Path(b[0]).name.lower().startswith(("ucrtbase", "api-ms-win-"))]

exe_programa = EXE(PYZ(programa.pure), programa.scripts, [], exclude_binaries=True, name="ErosionRate", console=False, upx=False,
                   icon=ICONE, version=VERSAO)
exe_graos = EXE(PYZ(graos.pure), graos.scripts, [], exclude_binaries=True, name=Path(GRAOS_EMPACOTADO).stem, console=True, upx=False,
                icon=ICONE, version=VERSAO)
COLLECT(exe_programa, programa.binaries, programa.datas, exe_graos, graos.binaries, graos.datas, upx=False, name="ErosionRate")
