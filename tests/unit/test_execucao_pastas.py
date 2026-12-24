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


def test_duas_analises_nunca_tem_a_mesma_pasta(tmp_path):
    """Os identificadores do projeto de exemplo dos manuais são escritos à mão, e começam iguais."""
    casos = tmp_path / "p_cfd"
    uma = _caso(pastas.da_analise(casos, "CFD 1", "exemplo-11-cfd", None))
    outra = pastas.da_analise(casos, "CFD 2", "exemplo-12-te-no-tempo", None)
    assert outra != uma and outra.name.startswith("CFD_2_") and len(outra.name) == len("CFD_2_") + 8
    assert pastas.da_analise(casos, "outro nome", "exemplo-11-cfd", None) == uma
    # os que só mudam no que um nome de pasta não guarda
    pares = [("a/b", "a_b"), ("ção", "cao"), ("AB", "ab"), ("0123456789abcdef", "0123456789abcdeg")]
    assert all(pastas.da_analise(casos, "x", p, None) != pastas.da_analise(casos, "x", q, None) for p, q in pares)


def test_o_identificador_acha_a_pasta(tmp_path):
    """O programa caiu antes de o projeto guardar o caminho, e o nome da análise mudou: só o fim do nome diz de quem ela é."""
    casos, ident = tmp_path / "p_cfd", "0123456789abcdef"
    nova = casos / "novo_01234567"
    assert pastas.da_analise(casos, "novo", ident, None) == nova                       # ainda não há pasta nenhuma
    alheia = casos / "a_01234567"
    alheia.mkdir(parents=True)                                                         # uma sem o registro do programa não é a dela
    _caso(casos / "velho_89abcdef")                                                    # nem a de outra análise
    _caso(casos / "velho_01234567.old1")                                               # nem uma que já foi trocada
    assert pastas.da_analise(casos, "novo", ident, None) == nova
    velha = _caso(casos / "velho_01234567")
    assert pastas.da_analise(casos, "novo", ident, None) == velha
    assert pastas.da_analise(casos, "novo", "", None) == casos / "novo"
    sem_nome = _caso(tmp_path / "q_cfd" / "01234567")
    assert pastas.da_analise(sem_nome.parent, "novo", ident, None) == sem_nome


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


# ---- o escoamento -----------------------------------------------------------------------------------------------------------------
DO_ESCOAMENTO = ("0/U", "0/uniform/time", "250/U", "250/p", "250/phi", "250/k", "250/omega", "250/nut", "250/yPlus", "250/wallShearStress",
                 "250/wallShearStressMag", "250/uniform/functionObjects/functionObjectProperties", "constant/transportProperties",
                 "constant/turbulenceProperties", "constant/decomposicao", "system/controlDict", "system/fvSchemes", "system/fvSolution",
                 "system/decomposeParDict", "log.simpleFoam", "postProcessing/residuals/0/solverInfo.dat",
                 "postProcessing/yPlus/0/yPlus.dat", "postProcessing/outletFlow/250/surfaceFieldValue.dat", "processors4/250/U",
                 "processors4/250/uniform/time", "processors4/constant/polyMesh/points", "processors4/constant/polyMesh/cellProcAddressing",
                 "processors4_0-3/250/U", "processor0/250/U", "CONVERGED", "STOP", "caso.json", "caso.json.new")


DO_QUE_SE_COMPRIME = ("300/T", "300/rho", "300/alphat", "300/expressions/exprResultGlobals", "processors4/300/expressions/exprResultGlobals",
                      "log.rhoSimpleFoam", "constant/thermophysicalProperties", "postProcessing/outletPressure/0/surfaceFieldValue.dat",
                      "no_tempo/log.rhoPimpleFoam", "no_tempo/0.005/p_0", "no_tempo/0.005/T_0", "no_tempo/0.005/rho_0",
                      "no_tempo/processors4/0.005/expressions/exprResultGlobals")


def _com_escoamento(pasta: Path) -> Path:
    _caso(pasta, marca="malha")
    for nome in DO_ESCOAMENTO[:-2]:
        (pasta / nome).parent.mkdir(parents=True, exist_ok=True)
        (pasta / nome).write_text(nome, "utf-8")
    return pasta


def _arquivos(pasta: Path) -> set[str]:
    return {p.relative_to(pasta).as_posix() for p in pasta.rglob("*") if p.is_file()}


@pytest.mark.parametrize("nome", ["250/minhas notas.txt", "250/U.bak", "foto.png", "postProcessing/residuals/0/grafico.png", "constant/g",
                                  "postProcessing/minha/0/x.dat", "processors4/leia.txt", "system/topoSetDict", "caso.json.velho",
                                  "250a/U", "log.simple Foam", "VTK/caso.vtk", "processorx/250/U"])
def test_o_que_nao_e_do_programa(nome):
    assert pastas.DO_PROGRAMA.fullmatch(nome) is None


def test_a_pasta_com_o_escoamento_e_toda_do_programa(tmp_path):
    assert [nome for nome in (*DO_ESCOAMENTO, *DO_QUE_SE_COMPRIME) if pastas.DO_PROGRAMA.fullmatch(nome) is None] == []
    destino = _com_escoamento(tmp_path / "curva")
    _caso(tmp_path / "curva.new", marca="nova")
    assert pastas.trocar(destino) is None and [p.name for p in tmp_path.iterdir()] == ["curva"]


def test_as_iteracoes_e_os_monitores(tmp_path):
    pasta = _com_escoamento(tmp_path / "curva")
    for nome in ("100/U", "processors4/100/U", "postProcessing/residuals/100/solverInfo.dat", "postProcessing/residuals/250/solverInfo.dat"):
        (pasta / nome).parent.mkdir(parents=True, exist_ok=True)
        (pasta / nome).write_text(nome, "utf-8")
    assert pastas.iteracoes(pasta) == [100, 250] and pastas.iteracoes(pasta / "processors4") == [100, 250]
    assert {p.name for p in pastas.dos_processos(pasta)} == {"processors4", "processors4_0-3", "processor0"}
    pastas.apagar_monitores(pasta, 250)
    assert {p.parent.name + "/" + p.name for p in (pasta / "postProcessing").glob("*/*")} == {"residuals/0", "residuals/100", "yPlus/0"}
    pastas.apagar_iteracoes(pasta, [250])
    assert pastas.iteracoes(pasta) == [100] and not any(p.name == "250" for p in pasta.rglob("*"))
    pastas.apagar_processos(pasta)
    assert not pastas.dos_processos(pasta) and (pasta / "100/U").exists()
    pastas.apagar_escoamento(pasta)
    assert _arquivos(pasta) == {*caso_disco.ARQUIVOS_DA_MALHA, "caso.json", "log.checkMesh", "log.simpleFoam", "CONVERGED", "STOP",
                                *(n for n in DO_ESCOAMENTO if n.startswith(("constant/", "system/")))}
    pastas.apagar_escoamento(pasta)                                    # sem nada para apagar, nada


def test_a_copia_para_medir(tmp_path):
    caso = _com_escoamento(tmp_path / "curva")
    antes = _arquivos(caso)
    copia = pastas.abrir_copia(caso)
    assert copia == tmp_path / "curva.test" and _arquivos(copia) == {*caso_disco.ARQUIVOS_DA_MALHA, "caso.json"}
    assert _marca(copia) == "malha" and caso_disco.ler_registro(copia) is None
    (copia / "250").mkdir()
    assert pastas.abrir_copia(caso) == copia and not (copia / "250").exists()          # a que sobrou de uma queda sai antes
    pastas.apagar_copia(caso)
    pastas.apagar_copia(caso)
    assert _arquivos(caso) == antes and [p.name for p in tmp_path.iterdir()] == ["curva"]
    copia.mkdir()
    (copia / "tese.docx").write_text("x", "utf-8")
    pastas.apagar_copia(caso)
    with pytest.raises(ErroExecucao):
        pastas.abrir_copia(caso)
    assert (copia / "tese.docx").exists()


# ---- a areia -----------------------------------------------------------------------------------------------------------------------
DA_EROSAO = ("erosao/erosao.json", "erosao/choques1.npz", "erosao/choques12.npz", "erosao/mapa.npz", "erosao/trajetorias.npz")


def _com_erosao(pasta: Path) -> Path:
    _com_escoamento(pasta)
    for nome in (*DA_EROSAO, "areia/tetra_pontos.npy", "areia/graos.npz", "areia/log.graos0", "log.graos"):
        (pasta / nome).parent.mkdir(parents=True, exist_ok=True)
        (pasta / nome).write_text(nome, "utf-8")
    return pasta


@pytest.mark.parametrize("nome, e", [
    *((n, True) for n in (*DA_EROSAO, "erosao/erosao.json.new", "erosao/trajetorias.npz.new", "areia/graos.npz", "log.graos")),
    *((n, False) for n in ("erosao/laudo.pdf", "erosao/choques.npz", "erosao/choques1.npz.bak", "erosao/sub/mapa.npz", "areias/x", "areia"))])
def test_o_que_e_da_erosao(nome, e):
    assert (pastas.DO_PROGRAMA.fullmatch(nome) is not None) == e


def test_a_erosao_sai_com_o_escoamento_ou_sozinha(tmp_path):
    pasta, antes = _com_erosao(tmp_path / "curva"), _arquivos(_com_escoamento(tmp_path / "sem")) | {"log.graos"}      # os logs ficam
    assert pastas.do_programa(pasta)
    pastas.apagar_erosao(pasta)
    assert _arquivos(pasta) == antes and "250/U" in antes
    pastas.apagar_escoamento(_com_erosao(tmp_path / "outra"))
    assert not [n for n in _arquivos(tmp_path / "outra") if n.startswith(("erosao/", "areia/", "250/"))]


def test_a_pasta_em_que_os_graos_correm_sai_sozinha(tmp_path):
    caso = _com_erosao(tmp_path / "curva")
    antes = _arquivos(caso)
    pastas.apagar_conta_da_areia(caso)
    pastas.apagar_conta_da_areia(caso)                                  # sem ela, nada
    assert _arquivos(caso) == {n for n in antes if not n.startswith("areia/")} != antes
    assert not (caso / "areia").exists()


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
