"""O começo do programa empacotado (ErosionRate.exe): o mesmo de `python -m gui.main`; a prova do pacote com `--self-test <pasta>` (instalador/prova.py); e a
da placa de vídeo com `--opengl-test <quem desenha>` (gui/vista3d/prova_gl.py), que o próprio programa abre."""
import os
import sys

from gui.vista3d import escolha_gl

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == escolha_gl.OPCAO:
        from gui.vista3d import prova_gl

        os._exit(prova_gl.main(sys.argv[2:]))               # como no fim de prova_gl.py
    if len(sys.argv) > 2 and sys.argv[1] == "--self-test":
        from instalador import prova

        sys.exit(prova.main(sys.argv[2:]))
    from gui.main import main

    sys.exit(main())
