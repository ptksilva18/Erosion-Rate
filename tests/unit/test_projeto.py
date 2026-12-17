"""O arquivo do projeto: ida e volta sem perder campo; formato desconhecido recusado com nome."""
from __future__ import annotations

import codecs
import json

import pytest

from core.projeto import FORMATO, Projeto, carregar, salvar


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
