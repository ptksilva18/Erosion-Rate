"""AS PASTAS DOS CASOS (execucao/pastas.py) e em que pé está a malha de uma (execucao/estado.py)."""
from __future__ import annotations

from pathlib import Path

import pytest

from core.cfd import caso_disco, qualidade
from core.cfd.caso_disco import MalhaGravada
from execucao import estado, pastas
from execucao.erros import ErroExecucao
from tests.unit.test_cfd_arquivos import BOA

GRAVADA = MalhaGravada("ab" * 32, "v2606", "2026-12-22T12:00:00+00:00", qualidade.ler(BOA))


def _caso(pasta: Path, gravada: MalhaGravada | None = GRAVADA, marca: str = "") -> Path:
    """Uma pasta como a geração a deixa, com um texto que diz qual é."""
    (pasta / "constant" / "polyMesh").mkdir(parents=True)
    for arquivo in caso_disco.ARQUIVOS_DA_MALHA:
        (pasta / arquivo).write_text(marca, "utf-8")
    (pasta / "log.checkMesh").write_text("", "utf-8")
    caso_disco.escrever_registro(pasta, gravada)
    return pasta


def _marca(pasta: Path) -> str:
    return (pasta / caso_disco.ARQUIVOS_DA_MALHA[0]).read_text("utf-8")


# ---- onde ----------------------------------------------------------------------------------------------------------------------
def test_onde_ficam_os_casos(tmp_path):
    projeto = tmp_path / "Poço 7.erosao"
    assert pastas.dos_casos(projeto, None) == tmp_path / "Poço 7_cfd"
    assert pastas.dos_casos(projeto, tmp_path / "outra") == tmp_path / "outra" / "Poço 7_cfd"
    casos = pastas.dos_casos(projeto, None)
    assert pastas.da_analise(casos, "Injeção: curva 90°/2", "0123456789abcdef", None) == casos / "Injecao_curva_90_2_01234567"
    assert pastas.da_analise(casos, "流量", "0123456789abcdef", None) == casos / "01234567"
    assert len(pastas.da_analise(casos, "x" * 300, "0123456789abcdef", None).name) == 49
    # a que ela já tem fica, com o nome de antes; de outro lugar, não
    assert pastas.da_analise(casos, "novo", "0123", casos / "velho_0123") == casos / "velho_0123"
    assert pastas.da_analise(casos, "novo", "0123", tmp_path / "x" / "velho_0123") == casos / "novo_0123"


def test_o_caminho_gravado_no_projeto(tmp_path):
    projeto = tmp_path / "a" / "p.erosao"
    dentro, fora = tmp_path / "a" / "p_cfd" / "curva_01", tmp_path / "b" / "p_cfd" / "curva_01"
    assert pastas.para_gravar(dentro, projeto) == "p_cfd/curva_01"
    assert pastas.de_gravada("p_cfd/curva_01", tmp_path / "c" / "p.erosao") == tmp_path / "c" / "p_cfd" / "curva_01"
    assert pastas.para_gravar(fora, projeto) == str(fora)
    assert pastas.de_gravada(str(fora), None) == fora
    assert pastas.de_gravada("", projeto) is None and pastas.de_gravada("p_cfd/curva_01", None) is None


# ---- de quem -----------------------------------------------------------------------------------------------------------------
def test_o_programa_so_escreve_no_que_e_dele(tmp_path):
    destino = tmp_path / "casos" / "curva"
    for livre in ("nova", "vazia", "dele"):
        pasta = tmp_path / livre
        if livre == "vazia":
            pasta.mkdir()
        elif livre == "dele":
            _caso(pasta)
        pastas.exigir_livre(pasta)
    alheia = tmp_path / "alheia"
    alheia.mkdir()
    (alheia / "tese.docx").write_text("x", "utf-8")
    arquivo = tmp_path / "arquivo"
    arquivo.write_text("x", "utf-8")
    outro_registro = tmp_path / "outro"
    outro_registro.mkdir()
    (outro_registro / caso_disco.REGISTRO).write_text("{}", "utf-8")
    for pasta in (alheia, arquivo, outro_registro):
        with pytest.raises(ErroExecucao) as erro:
            pastas.abrir_nova(pasta)
        assert erro.value.chave == "erro.cfd.pasta_alheia" and erro.value.params["pasta"] == str(pasta)
        assert not pastas.ao_lado(pasta, pastas.NOVA).exists()
    # também a de lado, que se apagaria: uma de outra origem com esse nome para a geração
    lado = pastas.ao_lado(destino, pastas.NOVA)
    lado.mkdir(parents=True)
    (lado / "x.txt").write_text("x", "utf-8")
    with pytest.raises(ErroExecucao):
        pastas.abrir_nova(destino)
    assert (lado / "x.txt").exists()


# ---- a troca -----------------------------------------------------------------------------------------------------------------
def test_a_nova_toma_o_lugar_da_anterior(tmp_path):
    destino = _caso(tmp_path / "curva", marca="anterior")
    nova = pastas.abrir_nova(destino)
    assert nova == tmp_path / "curva.new" and pastas.do_programa(nova) and caso_disco.ler_registro(nova) is None
    assert _marca(destino) == "anterior"                               # até a troca, a de antes fica como estava
    nova.joinpath(caso_disco.REGISTRO).unlink()
    nova.rmdir()
    _caso(nova, marca="nova")
    assert pastas.trocar(destino) is None
    assert _marca(destino) == "nova" and [p.name for p in tmp_path.iterdir()] == ["curva"]


def test_um_arquivo_de_outra_origem_guarda_a_pasta_anterior(tmp_path):
    destino = _caso(tmp_path / "curva", marca="anterior")
    (destino / "constant" / "minhas notas.txt").write_text("x", "utf-8")
    ocupado = tmp_path / "curva.old1"
    ocupado.mkdir()
    _caso(tmp_path / "curva.new", marca="nova")
    guardada = pastas.trocar(destino)
    assert guardada == tmp_path / "curva.old2" and _marca(guardada) == "anterior" and _marca(destino) == "nova"
    assert (guardada / "constant" / "minhas notas.txt").read_text("utf-8") == "x"
    assert not list(ocupado.iterdir())


def test_a_troca_que_falha_devolve_a_anterior(tmp_path):
    destino = _caso(tmp_path / "curva", marca="anterior")
    with pytest.raises(OSError):
        pastas.trocar(destino)                                         # não há pasta nova
    assert _marca(destino) == "anterior" and [p.name for p in tmp_path.iterdir()] == ["curva"]


def test_o_que_sobrou_de_uma_geracao_interrompida(tmp_path):
    destino = tmp_path / "curva"
    sobra = _caso(tmp_path / "curva.new", None, "sobra")
    nova = pastas.abrir_nova(destino)
    assert nova == sobra and [p.name for p in nova.iterdir()] == [caso_disco.REGISTRO]
    (nova / "notas.txt").write_text("x", "utf-8")                      # o usuário guardou um arquivo ali
    assert pastas.abrir_nova(destino) == nova
    assert (tmp_path / "curva.old1" / "notas.txt").exists() and not (nova / "notas.txt").exists()


def test_descartar_e_deixar_so_os_logs(tmp_path):
    destino = _caso(tmp_path / "curva", marca="anterior")
    nova = _caso(tmp_path / "curva.new", None)
    pastas.deixar_so_os_logs(destino)
    assert not (nova / "constant").exists() and (nova / "log.checkMesh").exists()
    pastas.descartar(destino)
    pastas.descartar(destino)                                          # sem nada para descartar, nada
    assert not nova.exists() and _marca(destino) == "anterior"
    alheia = tmp_path / "curva.new"
    (alheia / "constant").mkdir(parents=True)
    pastas.descartar(destino)
    pastas.deixar_so_os_logs(destino)
    assert (alheia / "constant").exists()                              # sem o registro do programa, não se mexe


# ---- em que pé está -------------------------------------------------------------------------------------------------------------
def test_em_que_pe_esta_a_malha(tmp_path):
    atual, outra = GRAVADA.impressao, "cd" * 32
    assert estado.ler(None, False, atual) == estado.EstadoMalha(estado.NAO_GERADA)
    pasta = tmp_path / "curva"
    assert estado.ler(pasta, False, atual) == estado.EstadoMalha(estado.NAO_GERADA, pasta)
    assert estado.ler(pasta, True, atual) == estado.EstadoMalha(estado.SUMIU, pasta)
    _caso(pasta)
    assert estado.ler(pasta, True, atual) == estado.EstadoMalha(estado.ATUAL, pasta, GRAVADA)
    assert estado.ler(pasta, True, outra) == estado.EstadoMalha(estado.DE_OUTRAS, pasta, GRAVADA)
    (pasta / caso_disco.ARQUIVOS_DA_MALHA[-1]).unlink()
    assert estado.ler(pasta, True, atual) == estado.EstadoMalha(estado.INCOMPLETA, pasta)
    parada = _caso(tmp_path / "parada", None)
    assert estado.ler(parada, True, atual).situacao == estado.INCOMPLETA
    (pasta / caso_disco.REGISTRO).write_text("{", "utf-8")
    lido = estado.ler(pasta, True, atual)
    assert lido.situacao == estado.ILEGIVEL and lido.motivo
