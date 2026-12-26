"""O menu Help: qual arquivo de manual abrir para a língua da tela (D-2026-12-19-10, leitura 4, na forma da
D-2026-12-19-11; MANUAIS-EN).

Os manuais vêm com o programa, em PDF, em `docs/manual/<língua>/` (gerados do Markdown por `scripts/manual_word.py`).
Há manuais em português e em inglês («apenas em portugues e ingles os manuais», o dono, 2026-12-19); a tela em
espanhol abre o manual em inglês. O arquivo abre no leitor de PDF do sistema, sem rede.
"""
from __future__ import annotations

from pathlib import Path

PASTA_MANUAIS = Path(__file__).resolve().parents[1] / "docs" / "manual"
ARQUIVO_EXEMPLO = PASTA_MANUAIS / "exemplos" / "projeto_exemplo.json"   # o de File → Open example project
USUARIO = "usuario"
TECNICO = "tecnico"
ARQUIVOS = {USUARIO: "MANUAL_USUARIO.pdf", TECNICO: "MANUAL_TECNICO.pdf"}
# a língua do manual para cada língua da tela
LINGUA_DO_MANUAL = {"pt": "pt", "en": "en", "es": "en"}


def caminho_manual(qual: str, lingua_tela: str, pasta: Path = PASTA_MANUAIS) -> Path:
    """O PDF do manual `qual` (USUARIO ou TECNICO) para a língua da tela; KeyError para um manual ou uma língua que
    não existem."""
    return pasta / LINGUA_DO_MANUAL[lingua_tela] / ARQUIVOS[qual]
