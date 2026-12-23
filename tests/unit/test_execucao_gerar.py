"""GERAR A MALHA (execucao/gerar_malha.py), da pasta nova à troca: com o solver imitado, em qualquer máquina, e com o de verdade,
onde ele está instalado."""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from threading import Event

import numpy as np
import pytest

from core.cfd import caso_disco, dicionario
from core.dnv.avisos import ErroEntrada
from execucao import estado, gerar_malha, processo, prova, simular
from execucao.erros import ErroExecucao, Parado
from tests import malha_util
from tests.malha_casos import caso
from tests.solver_imitado import IMITADA, imitar, instalacao_de_verdade

SOLVER = instalacao_de_verdade()
DE_VERDADE = pytest.mark.skipif(SOLVER is None, reason="o solver, na versão provada, não está instalado nesta máquina")


def _gerar(destino: Path, malha=None, instalacao=IMITADA, parar: Event | None = None, ao_passo=None):
    passos: list[str] = []
    gerada = gerar_malha.gerar(malha or prova.conta_da_prova().malha, instalacao, destino, ao_passo or passos.append, parar or Event())
    return gerada, passos


def _nomes(pasta: Path) -> set[str]:
    return {p.relative_to(pasta).as_posix() for p in pasta.rglob("*") if not p.is_dir()}


def _conferir_no_disco(gerada, malha) -> None:
    """O que está na pasta é a malha: os pontos dela, ao bit, e o registro com a impressão digital."""
    pontos = dicionario.ler_vetores(gerada.pasta / caso_disco.PONTOS)
    esperados = malha.pontos()
    assert np.array_equal(pontos[np.lexsort(pontos.T)], esperados[np.lexsort(esperados.T)])
    assert caso_disco.ler_registro(gerada.pasta) == gerada.malha
    lido = estado.ler(gerada.pasta, True, malha.impressao())
    assert lido.situacao == estado.ATUAL and lido.gravada == gerada.malha


# ---- com o imitado -------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nome", ["curva", "te"])
def test_da_pasta_nova_a_malha_pronta(tmp_path, monkeypatch, nome):
    solver = imitar(monkeypatch)
    malha = caso(nome).malha
    gerada, passos = _gerar(tmp_path / "um caso", malha)
    assert tuple(passos) == gerar_malha.PASSOS and gerada.guardada is None
    assert solver.chamadas == [("blockMesh", "-dict", "system/referenceBlocks"), ("checkMesh",)]
    assert [p.name for p in tmp_path.iterdir()] == ["um caso"]
    assert _nomes(gerada.pasta) == {"caso.json", "log.blockMesh", "log.checkMesh", "system/controlDict", "system/fvSchemes",
                                    "system/fvSolution", "system/referenceBlocks", *caso_disco.ARQUIVOS_DA_MALHA}
    _conferir_no_disco(gerada, malha)
    q = gerada.malha.qualidade
    assert q.paredes == malha.n_faces_parede and gerada.malha.solver == "v2606" and gerada.malha.criada.endswith("+00:00")


def _anterior(tmp_path, monkeypatch) -> Path:
    imitar(monkeypatch)
    _gerar(tmp_path / "caso")
    return tmp_path / "caso"


@pytest.mark.parametrize("como, chave", [
    ({"falha": "blockMesh"}, "erro.cfd.passo"), ({"falha": "checkMesh"}, "erro.cfd.passo"),
    ({"troca": ("Mesh OK.", "Failed 1 mesh checks.")}, "erro.cfd.malha_reprovada"),
    ({"troca": ("Mesh OK.", "")}, "erro.cfd.arquivo_do_solver"),
    ({"troca": ("    points:           3038", "    points:           3039")}, "erro.cfd.malha_outra")])
def test_uma_falha_deixa_a_malha_anterior(tmp_path, monkeypatch, como, chave):
    """E, ao lado, os dicionários e os logs da que falhou, que a geração seguinte apaga."""
    destino = _anterior(tmp_path, monkeypatch)
    antes = {n: (destino / n).read_bytes() for n in _nomes(destino)}
    imitar(monkeypatch, **como)
    with pytest.raises(ErroEntrada) as erro:
        _gerar(destino)
    assert erro.value.chave == chave
    assert {n: (destino / n).read_bytes() for n in _nomes(destino)} == antes
    ao_lado = tmp_path / "caso.new"
    assert "log.blockMesh" in _nomes(ao_lado) and not (ao_lado / "constant").exists()
    assert caso_disco.ler_registro(ao_lado) is None
    imitar(monkeypatch)
    _gerar(destino)
    assert [p.name for p in tmp_path.iterdir()] == ["caso"]


def test_os_pontos_que_nao_sao_os_do_desenho(tmp_path, monkeypatch):
    imitar(monkeypatch)
    por = caso_disco.por_os_pontos

    def com_outra(pasta, _malha):
        por(pasta, caso("curva").malha)
    monkeypatch.setattr(gerar_malha.caso_disco, "por_os_pontos", com_outra)
    with pytest.raises(ErroExecucao) as erro:
        _gerar(tmp_path / "caso")
    assert erro.value.chave == "erro.cfd.arquivo_do_solver" and erro.value.params["arquivo"] == caso_disco.PONTOS
    assert not (tmp_path / "caso").exists()


@pytest.mark.parametrize("em", gerar_malha.PASSOS)
def test_parar_em_cada_passo(tmp_path, monkeypatch, em):
    """Nada muda: a anterior fica, e a nova sai. Mandar parar quando a troca já começou é tarde: a malha nova fica."""
    destino = _anterior(tmp_path, monkeypatch)
    antes = (destino / caso_disco.REGISTRO).read_bytes()
    parar = Event()

    def ao_passo(nome: str) -> None:
        if nome == em:
            parar.set()
    if em == gerar_malha.TROCAR:
        assert _gerar(destino, parar=parar, ao_passo=ao_passo)[0].pasta == destino
    else:
        with pytest.raises(Parado):
            _gerar(destino, parar=parar, ao_passo=ao_passo)
        assert (destino / caso_disco.REGISTRO).read_bytes() == antes
    assert [p.name for p in tmp_path.iterdir()] == ["caso"]


@pytest.mark.parametrize("queda, chave", [(OSError(28, "o disco encheu"), "erro.cfd.disco"), (MemoryError(), "erro.cfd.memoria")])
def test_o_disco_e_a_memoria(tmp_path, monkeypatch, queda, chave):
    destino = _anterior(tmp_path, monkeypatch)

    def cair(*_a):
        raise queda
    monkeypatch.setattr(gerar_malha.caso_disco, "por_os_pontos", cair)
    with pytest.raises(ErroExecucao) as erro:
        _gerar(destino)
    assert erro.value.chave == chave and [p.name for p in tmp_path.iterdir()] == ["caso"]
    if chave == "erro.cfd.disco":
        assert "o disco encheu" in erro.value.params["motivo"]


def test_os_indices_de_32_bits(tmp_path, monkeypatch):
    """Uma malha com mais faces do que um número de 32 bits conta se recusa antes de escrever nada; com 64, não."""
    imitar(monkeypatch)
    monkeypatch.setattr(gerar_malha.projeto_malha, "MAIOR_INDICE_32", 5000)
    with pytest.raises(ErroExecucao) as erro:
        _gerar(tmp_path / "caso")
    assert erro.value.chave == "erro.cfd.indices_32" and not list(tmp_path.iterdir())
    _gerar(tmp_path / "caso", instalacao=replace(IMITADA, bits_indice=64))


def test_uma_pasta_que_nao_e_do_programa(tmp_path, monkeypatch):
    solver = imitar(monkeypatch)
    destino = tmp_path / "caso"
    destino.mkdir()
    (destino / "tese.docx").write_text("x", "utf-8")
    with pytest.raises(ErroExecucao) as erro:
        _gerar(destino)
    assert erro.value.chave == "erro.cfd.pasta_alheia" and solver.chamadas == [] and _nomes(tmp_path) == {"caso/tese.docx"}


def test_a_prova_de_uma_instalacao(monkeypatch):
    imitar(monkeypatch)
    passos: list[str] = []
    monkeypatch.setattr(prova.processadores, "nucleos", lambda: 8)
    provada = prova.provar(IMITADA, passos.append, Event())
    assert tuple(passos) == (*gerar_malha.PASSOS, *simular.PASSOS)
    # 208 células na seção e 13 ao longo: 7 nos 3 D a montante (1 D de reciclagem e 2 D de folga), 3 no alvo e 3 a jusante
    assert provada.malha.impressao == prova.conta_da_prova().malha.impressao() and provada.malha.qualidade.celulas == 208 * 13
    assert (provada.iteracao, provada.processos) == (prova.ITERACOES, 2)


def test_a_prova_numa_maquina_de_um_nucleo(monkeypatch):
    solver = imitar(monkeypatch)
    monkeypatch.setattr(prova.processadores, "nucleos", lambda: 1)
    provada = prova.provar(IMITADA, lambda _passo: None, Event())
    assert provada.processos == 1 and "decomposePar" not in [c[0] for c in solver.chamadas]


# ---- com o de verdade ------------------------------------------------------------------------------------------------------------
@DE_VERDADE
def test_a_prova_com_o_solver_de_verdade():
    provada = prova.provar(SOLVER, lambda _nome: None, Event())
    assert provada.malha.solver == "v2606" and provada.malha.qualidade.aprovada and provada.malha.qualidade.celulas == 208 * 13
    assert provada.iteracao == prova.ITERACOES


@DE_VERDADE
@pytest.mark.parametrize("nome", ["curva", "solda_face", "reducao", "te", "te_45"])
def test_as_malhas_com_o_solver_de_verdade(tmp_path, nome):
    """A malha dele e a contada aqui (tests/malha_util.py) têm os mesmos números: o verificador mede o que as réguas medem."""
    malha = caso(nome).malha
    gerada, _passos = _gerar(tmp_path / "um caso com espaço", malha, SOLVER)
    _conferir_no_disco(gerada, malha)
    q = gerada.malha.qualidade
    m = malha_util.medir(malha.pontos(), malha_util.hexaedros(malha))
    assert q.volume_total == pytest.approx(m["volumes"].sum(), rel=1e-12)
    assert q.volume_minimo == pytest.approx(m["volumes"].min(), rel=1e-9)
    assert q.nao_ortogonal_maxima == pytest.approx(m["nao_ortogonal"].max(), abs=1e-6)
    assert q.distorcao == pytest.approx(m["distorcao"].max(), rel=1e-6)
    assert q.aspecto == pytest.approx(m["aspecto"].max(), rel=1e-9)
    faces = dicionario.ler_contorno(gerada.pasta / "constant/polyMesh/boundary")
    assert {n: r["nFaces"] for n, r in faces.items()} == malha.n_faces_parede


@DE_VERDADE
def test_o_solver_de_verdade_para_no_meio(tmp_path):
    parar = Event()
    with pytest.raises(Parado):
        _gerar(tmp_path / "caso", instalacao=SOLVER, parar=parar,
               ao_passo=lambda nome: parar.set() if nome == gerar_malha.VERIFICAR else None)
    assert not list(tmp_path.iterdir())


@DE_VERDADE
def test_o_solver_de_verdade_reprova_uma_malha_estragada(tmp_path, monkeypatch):
    por = caso_disco.por_os_pontos

    def estragar(pasta, malha):
        por(pasta, malha)
        pontos = dicionario.ler_vetores(pasta / caso_disco.PONTOS).copy()
        pontos[1000] += 0.1
        dicionario.escrever_vetores(pasta / caso_disco.PONTOS, pontos, "vectorField", "constant/polyMesh")
    monkeypatch.setattr(gerar_malha.caso_disco, "por_os_pontos", estragar)
    with pytest.raises(ErroEntrada) as erro:
        _gerar(tmp_path / "caso", instalacao=SOLVER)
    assert erro.value.chave == "erro.cfd.malha_reprovada"


@DE_VERDADE
def test_o_gerador_de_verdade_diz_o_que_nao_entendeu(tmp_path):
    (tmp_path / "system").mkdir()
    caso_disco.escrever_sistema(tmp_path, prova.conta_da_prova().malha)
    (tmp_path / caso_disco.REFERENCIA).write_text("nada", "utf-8")
    with pytest.raises(ErroExecucao) as erro:
        processo.rodar(SOLVER, tmp_path, "blockMesh", "-dict", caso_disco.REFERENCIA, parar=Event())
    assert erro.value.chave == "erro.cfd.passo" and "FOAM" in erro.value.params["final"]
