"""O arquivo do projeto: ida e volta sem perder campo; formato desconhecido recusado com nome; gravação atômica
(a falha no meio deixa o arquivo anterior); leitura estrita (JSON sem NaN, sem chave repetida, com o esquema)."""
from __future__ import annotations

import codecs
import json
import math
import os
import stat

import pytest

import idiomas
from core.projeto import FORMATO, ErroProjeto, Projeto, carregar, salvar, texto


def test_ida_e_volta_preserva_campos_desconhecidos(tmp_path):
    caminho = tmp_path / "p.json"
    bruto = {"formato": FORMATO, "nome": "Caso", "unidades": "SI", "dados": {"x": 1.5}, "campo_do_futuro": {"a": [1, 2]}}
    caminho.write_text(json.dumps(bruto), encoding="utf-8")
    projeto = carregar(caminho)
    assert projeto.extras == {"campo_do_futuro": {"a": [1, 2]}}
    salvar(projeto, caminho)
    assert json.loads(caminho.read_text(encoding="utf-8")) == bruto
    assert b"\r" not in caminho.read_bytes() and not caminho.read_bytes().startswith(codecs.BOM_UTF8)


def test_formato_desconhecido_recusado(tmp_path):
    caminho = tmp_path / "p.json"
    caminho.write_text(json.dumps({"formato": FORMATO + 1}), encoding="utf-8")
    with pytest.raises(ValueError, match="format"):
        carregar(caminho)


def test_padrao():
    assert Projeto().para_dict() == {"formato": FORMATO, "nome": "Untitled", "unidades": "SI", "dados": {}}


def test_gravacao_atomica_falha_no_meio_preserva_o_anterior(tmp_path, monkeypatch):
    """Uma falha na troca (disco, permissão, antivírus) deixa o arquivo anterior intacto e nenhum temporário."""
    caminho = tmp_path / "p.json"
    salvar(Projeto(nome="antes"), caminho)
    original = caminho.read_bytes()

    def falha(*_args):
        raise OSError("simulada")

    monkeypatch.setattr(os, "replace", falha)
    with pytest.raises(OSError, match="simulada"):
        salvar(Projeto(nome="depois"), caminho)
    assert caminho.read_bytes() == original
    assert sorted(p.name for p in tmp_path.iterdir()) == ["p.json"]


def test_nao_finito_recusado_antes_de_criar_arquivo(tmp_path):
    caminho = tmp_path / "p.json"
    for valor in (math.nan, math.inf, -math.inf):
        with pytest.raises(ValueError):
            salvar(Projeto(dados={"x": valor}), caminho)
    assert list(tmp_path.iterdir()) == []


def test_texto_e_o_que_se_grava(tmp_path):
    projeto = Projeto(nome="Ç", dados={"b": 0.1 + 0.2, "a": [1, 2]})
    caminho = tmp_path / "p.json"
    salvar(projeto, caminho)
    assert caminho.read_bytes() == texto(projeto).encode("utf-8")
    assert carregar(caminho).dados["b"] == 0.1 + 0.2  # o float volta ao bit


@pytest.mark.skipif(os.name != "posix", reason="permissões POSIX")
def test_gravacao_preserva_permissoes(tmp_path):
    caminho = tmp_path / "p.json"
    salvar(Projeto(), caminho)
    os.chmod(caminho, 0o640)
    salvar(Projeto(nome="outro"), caminho)
    assert stat.S_IMODE(caminho.stat().st_mode) == 0o640


@pytest.mark.skipif(os.name != "posix", reason="link simbólico sem privilégio só no POSIX")
def test_gravacao_por_link_simbolico_grava_no_alvo(tmp_path):
    alvo = tmp_path / "alvo.json"
    salvar(Projeto(), alvo)
    link = tmp_path / "link.json"
    link.symlink_to(alvo)
    salvar(Projeto(nome="pelo link"), link)
    assert link.is_symlink() and carregar(alvo).nome == "pelo link"


@pytest.mark.parametrize("conteudo,chave", [
    (b"[1, 2]", "erro.projeto.raiz"),
    (b'{"formato": 1, "dados": []}', "erro.projeto.campo"),
    (b'{"formato": 1, "nome": 3}', "erro.projeto.campo"),
    (b'{"formato": 1, "unidades": null}', "erro.projeto.campo"),
    (b"\xff\xfe{", "erro.projeto.codificacao"),
    (b'{"formato": 1,', "erro.projeto.json"),
    (b'{"formato": 1, "nome": "a", "nome": "b"}', "erro.projeto.chave_repetida"),
    (b'{"formato": 1, "dados": {"x": NaN}}', "erro.projeto.nao_finito"),
    (b'{"formato": 1, "dados": {"x": -Infinity}}', "erro.projeto.nao_finito"),
    (b'{"formato": "1"}', "erro.projeto.formato"),
    (b'{"formato": true}', "erro.projeto.formato"),
])
def test_leitura_estrita(tmp_path, conteudo, chave):
    caminho = tmp_path / "p.json"
    caminho.write_bytes(conteudo)
    with pytest.raises(ErroProjeto) as erro:
        carregar(caminho)
    assert erro.value.chave == chave
    for lingua in idiomas.LINGUAS:  # o texto existe nas três línguas e leva todos os parâmetros
        assert not idiomas.traduzir(chave, lingua, **erro.value.params).startswith("⟦")
        assert "{" not in idiomas.traduzir(chave, lingua, **erro.value.params)


def test_bom_utf8_aceito(tmp_path):
    caminho = tmp_path / "p.json"
    caminho.write_bytes(codecs.BOM_UTF8 + json.dumps(Projeto(nome="bom").para_dict()).encode("utf-8"))
    assert carregar(caminho).nome == "bom"
