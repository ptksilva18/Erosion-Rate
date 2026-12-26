"""A PARTE DO SOLVER QUE VAI NO PACOTE: os executáveis que o programa chama, as DLLs de que eles dependem e a pasta etc, tirados sem mudança nenhuma
do instalador oficial do Windows.

  A lista está em solver.json, com o sha256 de cada arquivo. Ficam de fora o terminal que vem com ele (o MSYS2), os outros solvers, os tutoriais e as
  bibliotecas de que os nossos nove executáveis não precisam: menos de 200 MB em vez de 1.2 GB, e nenhuma licença além da GPL do solver e das do compilador.
  Além das DLLs que cada executável importa, vão as que ele abre pelo nome quando começa: ele não reclama se uma falta, e só para mais adiante, quando
  precisa de uma condição de contorno que está nela. A única que fica de fora é a da decomposição pelo scotch, que tem outra licença: quem divide a malha
  entre os processos é o programa (core/cfd/decomposicao.py).
  O instalador oficial guarda dentro de si, sem comprimir, um arquivo .7z inteiro: ele se corta pelo lugar e se confere pelo sha256.

Uso (no ambiente da montagem): python -m instalador.solver <instalador oficial> <pasta de destino>
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

from instalador.baixar import sha256

LISTA = Path(__file__).with_name("solver.json")


def lista() -> dict:
    return json.loads(LISTA.read_text("utf-8"))


def conferir(raiz: Path) -> None:
    """SystemExit quando a pasta não tem exatamente os arquivos da lista."""
    esperados = lista()["arquivos"]
    achados = {a.relative_to(raiz).as_posix() for a in raiz.rglob("*") if a.is_file()}
    if achados != set(esperados):
        raise SystemExit(f"PACOTE: o solver tem arquivos a mais ou a menos: {sorted(achados ^ set(esperados))[:10]}")
    for nome, resumo in esperados.items():
        if sha256(raiz / nome) != resumo:
            raise SystemExit(f"PACOTE: o arquivo {nome} do solver não é o da lista")


def tirar(oficial: Path, destino: Path) -> Path:
    """A parte do solver em `destino`/OpenFOAM-<versão>, conferida."""
    import py7zr

    dados = lista()
    dentro, corte = dados["instalador"]["raiz"], dados["instalador"]["arquivo_7z"]
    raiz = destino / Path(dentro).name
    if raiz.exists():
        shutil.rmtree(raiz)
    with tempfile.TemporaryDirectory(dir=destino) as pasta:
        inteiro = Path(pasta) / "solver.7z"
        with oficial.open("rb") as origem, inteiro.open("wb") as saida:
            origem.seek(corte["comeca"])
            faltam = corte["bytes"]
            while faltam and (pedaco := origem.read(min(faltam, 1 << 20))):
                saida.write(pedaco)
                faltam -= len(pedaco)
        if sha256(inteiro) != corte["sha256"]:
            raise SystemExit("PACOTE: o arquivo de dentro do instalador do solver não é o esperado")
        with py7zr.SevenZipFile(inteiro) as arquivo:
            arquivo.extract(Path(pasta) / "aberto", [f"{dentro}/{nome}" for nome in dados["arquivos"]])
        shutil.move(Path(pasta) / "aberto" / dentro, raiz)
    conferir(raiz)
    return raiz


if __name__ == "__main__":
    pasta_destino = Path(sys.argv[2])
    pasta_destino.mkdir(parents=True, exist_ok=True)
    feita = tirar(Path(sys.argv[1]), pasta_destino)
    print(f"  o solver: {len(lista()['arquivos'])} arquivos em {feita}")
