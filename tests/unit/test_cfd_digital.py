"""AS IMPRESSÕES DIGITAIS DO CFD ENTRE COMPUTADORES (core/cfd/digital.py, BUGS.md §53): as mesmas entradas noutra biblioteca de matemática, com o último
bit de cada seno trocado, são reconhecidas da malha ao recuo; uma entrada mudada, não; e um registro de antes de haver a assinatura vale onde valia."""
from __future__ import annotations

import json
import math
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import caso_disco, digital, escrita_escoamento, estudo_malha, lancamento, recuo, resultado_areia
from execucao import estado
from tests.malha_casos import carcaca, caso, isolado
from tests.unit.test_cfd_choke import choke
from tests.unit.test_cfd_sonda import sonda
from tests.unit.test_execucao_pastas import GRAVADA

FUNCOES = ("sin", "cos", "tan", "atan2", "acos", "asin", "exp", "log", "pow", "hypot")


def _todas(res) -> dict[str, str]:
    choques, medida = lancamento.impressao(res), resultado_areia.impressao(res)
    return {"malha": res.malha.impressao(), "escoamento": escrita_escoamento.impressao(res), "choques": choques, "medida": medida,
            "recuo": recuo.impressao(res), "estudo": estudo_malha.impressao(choques, medida, res.entradas)}


@pytest.fixture
def noutro_computador(monkeypatch):
    """Põe outra biblioteca de matemática: cada resultado, no número de vírgula seguinte."""
    def trocar() -> None:
        for modulo in (math, np):
            for nome in FUNCOES:
                original = getattr(modulo, nome, None)
                if original is not None:
                    monkeypatch.setattr(modulo, nome, lambda *a, _f=original, _m=modulo, **k: _um_bit_acima(_f(*a, **k), _m is math))
    return trocar


def _um_bit_acima(valor, escalar: bool):
    if escalar:
        return math.nextafter(valor, math.inf)
    return np.nextafter(valor, np.inf) if np.issubdtype(np.asarray(valor).dtype, np.floating) else valor


@pytest.mark.parametrize("fazer", [lambda: caso("curva"), lambda: caso("dois_tes"), lambda: caso("riser"), lambda: isolado("reducao"), sonda, choke, carcaca],
                         ids=["curva", "dois_tes", "riser", "reducao", "sonda", "choke", "carcaca"])
def test_as_mesmas_entradas_noutro_computador(fazer, noutro_computador):
    aqui = _todas(fazer())
    noutro_computador()
    la = _todas(fazer())
    assert digital.exata(aqui["malha"]) != digital.exata(la["malha"]), "os bits não mudaram: a régua não provaria nada"
    assert [q for q in aqui if not digital.mesma(aqui[q], la[q]) or not digital.mesma(la[q], aqui[q])] == []


def test_uma_entrada_mudada_e_outra():
    """Um milionésimo num número da geometria, do fluido ou da areia já é outra entrada."""
    uma = _todas(isolado("curva"))
    for mudada, quais in ((isolado("curva", caso={"r": 1.5 * (1.0 + 1.0e-6)}), ("malha", "escoamento", "choques", "recuo", "estudo")),
                          (isolado("curva", caso={"d_p_um": 250.0 * (1.0 + 1.0e-6)}), ("choques", "recuo", "estudo"))):
        outra = _todas(mudada)
        assert [q for q in quais if digital.mesma(uma[q], outra[q])] == [], quais


def test_uma_impressao_de_antes_da_assinatura():
    """O registro que já estava em disco traz só a parte exata: vale com os mesmos bits, e só com eles."""
    de_agora = isolado("curva").malha.impressao()
    antiga = digital.exata(de_agora)
    assert len(antiga) == 64 and digital.mesma(antiga, de_agora) and digital.mesma(de_agora, antiga)
    assert not digital.mesma("0" * 64, de_agora) and not digital.mesma(antiga, isolado("reducao").malha.impressao())
    # uma assinatura que não se lê não derruba a leitura: conta só a parte exata
    for resto in ("{", "[]", "{}", '{"marcas":1,"numeros":[],"tamanhos":[]}', '{"marcas":"a","numeros":["x"],"tamanhos":[1.0]}'):
        assert digital.mesma(antiga + resto, de_agora) and not digital.mesma("0" * 64 + resto, de_agora)


def test_a_assinatura():
    def mesma(a, b) -> bool:
        return digital.mesma(digital.selar("a" * 64, a), digital.selar("b" * 64, b))

    assert mesma(1.0, 1.0 + 1.0e-12) and not mesma(1.0, 1.0 + 1.0e-6) and not mesma(1, 2) and not mesma(1, 1.0) and not mesma("a", "b")
    assert mesma(2.0e-9, 2.0e-9 * (1.0 + 1.0e-12)) and not mesma(2.0e-9, 2.0e-9 * (1.0 + 1.0e-6))          # um número pequeno conta pelo tamanho dele
    assert mesma((0.0, 6.0e-17, -9.81), (0.0, 0.0, -9.81)) and not mesma((0.0, 1.0e-6, -9.81), (0.0, 0.0, -9.81))      # o cosseno de 90°
    x = np.linspace(0.0, 3.0, 400).reshape(100, 4)
    assert mesma(x, np.nextafter(x, np.inf)) and not mesma(x, x + 1.0e-6) and not mesma(x, x.reshape(4, 100)) and not mesma(x, -x)
    trocada = x.copy()
    trocada[[3, 4]] = trocada[[4, 3]]
    assert not mesma(x, trocada)                                     # a mesma soma, noutra ordem
    assert mesma(np.arange(4), np.arange(4)) and not mesma(np.arange(4), np.array([0, 1, 3, 2]))
    with pytest.raises(TypeError):
        digital.selar("a" * 64, object())


def test_a_malha_de_outro_computador_abre_como_a_de_agora(tmp_path, noutro_computador):
    """O que a tela lê (execucao/estado.py): a pasta gravada num computador, com as entradas conferidas noutro."""
    da_pasta = isolado("curva").malha.impressao()
    noutro_computador()
    de_agora = isolado("curva")
    for impressao, situacao in ((da_pasta, estado.ATUAL), (isolado("curva", deflexao=89.0).malha.impressao(), estado.DE_OUTRAS)):
        gravada = replace(GRAVADA, impressao=impressao)
        for arquivo in caso_disco.ARQUIVOS_DA_MALHA:
            (tmp_path / arquivo).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / arquivo).write_text("x", encoding="ascii")
        caso_disco.escrever_registro(tmp_path, gravada)
        assert json.loads((tmp_path / caso_disco.REGISTRO).read_text(encoding="utf-8"))["malha"]["impressao"] == impressao
        assert estado.ler(tmp_path, True, de_agora.malha.impressao()).situacao == situacao
