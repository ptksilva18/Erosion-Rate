"""O arquivo do projeto: JSON UTF-8, versionado, sem perder campo no ida-e-volta.

Por quê: um campo que o programa não conhece hoje (gravado por uma versão nova ou por outra
ferramenta) tem de voltar intacto no próximo «Salvar» — perder campo em silêncio é perder dado
do usuário. Abrir NUNCA recalcula nem altera o arquivo.

Gravar é atômico: o texto vai primeiro a um arquivo temporário na MESMA pasta, que é esvaziado para o
disco (fsync) e só então troca de lugar com o destino (os.replace). Uma queda de energia, um disco cheio
ou um erro no meio da gravação deixam o arquivo anterior intacto, nunca um arquivo pela metade.
O JSON é estrito (allow_nan=False): NaN e infinito não são JSON e outra ferramenta não os leria.

Os erros de leitura saem como ErroProjeto, com CHAVE traduzível (o texto mora em idiomas/), como os
erros do domínio; o erro do sistema operacional (OSError) sobe como veio.
"""
from __future__ import annotations

import json
import os
import secrets
import stat
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

FORMATO = 1  # sobe quando o esquema muda; a migração é explícita e testada
EXTENSAO = ".json"  # a extensão do arquivo do projeto (o filtro dos diálogos e o sufixo padrão)


class ErroProjeto(ValueError):
    """O arquivo não é um projeto que esta versão lê. `chave` em idiomas/, `params` para o texto."""

    def __init__(self, chave: str, /, **params: Any) -> None:
        self.chave = chave
        self.params = params
        super().__init__(f"{chave} {params}")


@dataclass
class Projeto:
    nome: str = "Untitled"
    unidades: str = "SI"
    dados: dict[str, Any] = field(default_factory=dict)
    extras: dict[str, Any] = field(default_factory=dict)  # as chaves que esta versão não conhece

    def para_dict(self) -> dict[str, Any]:
        base = dict(self.extras)
        base.update({"formato": FORMATO, "nome": self.nome, "unidades": self.unidades, "dados": self.dados})
        return base

    @classmethod
    def de_dict(cls, bruto: Any) -> "Projeto":
        if not isinstance(bruto, dict):
            raise ErroProjeto("erro.projeto.raiz")
        formato = bruto.get("formato")
        if isinstance(formato, bool) or formato != FORMATO:  # True == 1 no Python: o booleano não é um formato
            raise ErroProjeto("erro.projeto.formato", formato=formato, esperado=FORMATO)
        nome = bruto.get("nome", "Untitled")
        unidades = bruto.get("unidades", "SI")
        dados = bruto.get("dados", {})
        for campo, valor, tipo in (("nome", nome, str), ("unidades", unidades, str), ("dados", dados, dict)):
            if not isinstance(valor, tipo):
                raise ErroProjeto("erro.projeto.campo", campo=campo)
        conhecidas = {"formato", "nome", "unidades", "dados"}
        return cls(
            nome=nome,
            unidades=unidades,
            dados=dict(dados),
            extras={k: v for k, v in bruto.items() if k not in conhecidas},
        )


def texto(projeto: Projeto) -> str:
    """O texto exato que `salvar` grava — também serve para saber se o projeto mudou desde a última gravação."""
    return json.dumps(projeto.para_dict(), ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n"


def salvar(projeto: Projeto, caminho: str | Path) -> None:
    """Grava atomicamente. ValueError (NaN, infinito, objeto não serializável) sobe ANTES de criar qualquer
    arquivo; num OSError o destino fica como estava e o temporário é apagado.

    O temporário nasce com as permissões de um arquivo novo (0o666 menos a umask) e, se o destino já existe, com
    as permissões dele (POSIX). Um destino que é link simbólico grava-se no arquivo apontado, sem trocar o link
    por um arquivo comum.
    """
    destino = Path(caminho)
    if destino.is_symlink():
        destino = destino.resolve()
    conteudo = texto(projeto).encode("utf-8")
    temporario = destino.with_name(f".{destino.name}.{secrets.token_hex(8)}.tmp")
    bandeiras = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)  # O_BINARY: sem CRLF no Windows
    descritor = os.open(temporario, bandeiras, 0o666)
    try:
        with os.fdopen(descritor, "wb") as arquivo:
            arquivo.write(conteudo)
            arquivo.flush()
            os.fsync(arquivo.fileno())
        if os.name == "posix" and destino.exists():
            os.chmod(temporario, stat.S_IMODE(destino.stat().st_mode))
        os.replace(temporario, destino)
    except BaseException:
        temporario.unlink(missing_ok=True)
        raise
    if os.name == "posix":  # a troca de nome também vai ao disco
        pasta = os.open(destino.parent, os.O_RDONLY)
        try:
            os.fsync(pasta)
        finally:
            os.close(pasta)


def _sem_chave_repetida(pares: list[tuple[str, Any]]) -> dict[str, Any]:
    """O json do Python guarda só a última de duas chaves iguais — seria perder um valor em silêncio."""
    objeto: dict[str, Any] = {}
    for chave, valor in pares:
        if chave in objeto:
            raise ErroProjeto("erro.projeto.chave_repetida", chave=chave)
        objeto[chave] = valor
    return objeto


def _sem_constante(nome: str) -> Any:
    """NaN, Infinity e -Infinity não são JSON (RFC 8259); o json do Python os aceitaria."""
    raise ErroProjeto("erro.projeto.nao_finito", valor=nome)


def carregar(caminho: str | Path) -> Projeto:
    """Lê o projeto. O arquivo que não é JSON UTF-8 estrito ou não tem o esquema sai como ErroProjeto; o OSError
    sobe. A marca de ordem de bytes (BOM) que alguns editores põem no início é aceita."""
    bruto_bytes = Path(caminho).read_bytes()
    try:
        bruto = json.loads(bruto_bytes.decode("utf-8-sig"), object_pairs_hook=_sem_chave_repetida,
                           parse_constant=_sem_constante)
    except UnicodeDecodeError as erro:
        raise ErroProjeto("erro.projeto.codificacao", posicao=erro.start) from erro
    except json.JSONDecodeError as erro:
        raise ErroProjeto("erro.projeto.json", linha=erro.lineno, coluna=erro.colno) from erro
    return Projeto.de_dict(bruto)
