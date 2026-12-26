"""O começo do programa empacotado (ErosionRate.exe): o mesmo de `python -m gui.main`, e a prova do pacote com `--self-test <pasta>` (instalador/prova.py)."""
import sys

from gui.main import main

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--self-test":
        from instalador import prova

        sys.exit(prova.main(sys.argv[2:]))
    sys.exit(main())
