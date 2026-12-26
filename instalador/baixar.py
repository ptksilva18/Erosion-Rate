"""BAIXAR um arquivo de fora, uma vez só, e conferi-lo pelo sha256 antes de o usar."""
from __future__ import annotations

import hashlib
import shutil
import urllib.request
from pathlib import Path

PEDACO = 1 << 20


def sha256(caminho: Path) -> str:
    with caminho.open("rb") as arquivo:
        return hashlib.file_digest(arquivo, "sha256").hexdigest()


def baixar(url: str, esperado: str, destino: Path) -> Path:
    """O arquivo em `destino`, com o sha256 `esperado`. SystemExit quando o que veio é outro; o que não confere não fica com o nome certo."""
    if destino.is_file() and sha256(destino) == esperado:
        return destino
    destino.parent.mkdir(parents=True, exist_ok=True)
    parcial = destino.with_name(destino.name + ".parcial")
    print(f"  baixando {url}", flush=True)
    with urllib.request.urlopen(url, timeout=120) as resposta, parcial.open("wb") as saida:
        shutil.copyfileobj(resposta, saida, PEDACO)
    veio = sha256(parcial)
    if veio != esperado:
        raise SystemExit(f"PACOTE: {url} veio com o sha256 {veio}, e o esperado é {esperado}")
    parcial.replace(destino)
    return destino
