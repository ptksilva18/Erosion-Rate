"""OS TEXTOS DAS LICENÇAS que vão com o programa empacotado, copiados de cada biblioteca como ela os publica, um por pasta.

Quem os resume, e diz de onde vem o código-fonte de cada uma, é o THIRD_PARTY_NOTICES.txt da raiz.

Uso (no ambiente da montagem): python -m instalador.licencas <pasta de destino>
"""
from __future__ import annotations

import shutil
import sys
from importlib import metadata
from pathlib import Path

REQUISITOS = Path(__file__).with_name("requisitos.txt")
NOMES = ("licen", "copying", "notice")


def bibliotecas() -> dict[str, str]:
    """O nome e a versão de cada uma das que vão no pacote."""
    linhas = [linha.strip() for linha in REQUISITOS.read_text("utf-8").splitlines()]
    return dict(linha.split("==") for linha in linhas if linha and not linha.startswith("#"))


def copiar(destino: Path) -> int:
    """Quantos textos. SystemExit quando uma biblioteca não traz o dela, ou não é a da lista."""
    quantos = 0
    for nome, versao in bibliotecas().items():
        dist = metadata.distribution(nome)
        if dist.version != versao:
            raise SystemExit(f"PACOTE: {nome} é a {dist.version}, e a lista pede a {versao}")
        textos = [a for a in dist.files or () if a.parts[0].endswith(".dist-info") and any(n in a.name.lower() for n in NOMES)]
        if not textos:
            raise SystemExit(f"PACOTE: {nome} não traz o texto da licença")
        for texto in textos:
            alvo = destino / f"{nome}-{versao}" / Path(*texto.parts[1:])
            alvo.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(texto.locate(), alvo)
        quantos += len(textos)
    alvo = destino / f"Python-{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}" / "LICENSE.txt"
    alvo.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(Path(sys.base_prefix) / "LICENSE.txt", alvo)
    return quantos + 1


if __name__ == "__main__":
    print(f"  as licenças: {copiar(Path(sys.argv[1]))} textos em {sys.argv[1]}")
