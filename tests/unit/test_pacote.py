"""O PACOTE DO WINDOWS (instalador/): o que dá para conferir sem montá-lo, em qualquer sistema. Montado, quem o confere é a prova dele mesmo
(instalador/prova.py), que estas réguas também olham."""
from __future__ import annotations

import ast
import json
import re
from pathlib import Path

import pytest

from execucao import ambiente, levar_graos
from gui.versao import VERSAO
from instalador import licencas, montar, prova, solver
from instalador.baixar import baixar, sha256

RAIZ = Path(__file__).resolve().parents[2]
PASTA = RAIZ / "instalador"
RECEITA = (PASTA / "erosion_rate.iss").read_text("utf-8")
AVISOS = (RAIZ / "THIRD_PARTY_NOTICES.txt").read_text("utf-8")


# ---- as versões e as licenças --------------------------------------------------------------------------------------------------
def test_a_versao():
    assert re.fullmatch(r"\d+\.\d+\.\d+", VERSAO)
    assert montar.INFO_VERSAO.format(n=", ".join(VERSAO.split(".")), v=VERSAO).count(VERSAO) == 2


def test_a_licenca_e_a_gpl_versao_3():
    texto = (RAIZ / "LICENSE").read_text("utf-8")
    assert "GNU GENERAL PUBLIC LICENSE" in texto and "Version 3, 29 June 2007" in texto and "END OF TERMS AND CONDITIONS" in texto


def test_cada_biblioteca_do_pacote_esta_nos_avisos_com_a_versao_dela():
    nas_linhas = {tuple(linha.split()[:2]) for linha in AVISOS.splitlines()}
    faltam = {par for par in licencas.bibliotecas().items() if par not in nas_linhas}
    assert not faltam


def test_o_que_o_programa_pede_vai_no_pacote_em_versao_que_serve():
    """requirements.txt é o mínimo; requisitos.txt, as versões exatas do pacote."""
    exatas = {nome.lower(): versao for nome, versao in licencas.bibliotecas().items()}
    pedidas = dict(re.findall(r"(?m)^([\w-]+)>=([\d.]+)", (RAIZ / "requirements.txt").read_text("utf-8")))
    assert pedidas
    for nome, minimo in pedidas.items():
        assert [int(n) for n in exatas[nome.lower()].split(".")] >= [int(n) for n in minimo.split(".")], nome


def test_as_ferramentas_da_montagem_estao_nos_avisos():
    pyinstaller = re.search(r"(?mi)^pyinstaller==(\S+)$", (PASTA / "requisitos_montagem.txt").read_text("utf-8"))
    inno = re.search(r"innosetup/([\d.]+)/", montar.INNO[0])
    assert pyinstaller and f"PyInstaller {pyinstaller.group(1)}:" in AVISOS
    assert inno and f"Inno Setup {inno.group(1)}:" in AVISOS


# ---- o que vai dentro ------------------------------------------------------------------------------------------------------------
def _dados_da_receita() -> set[str]:
    """A lista LIDOS do erosion_rate.spec, que só o PyInstaller sabe executar."""
    arvore = ast.parse((PASTA / "erosion_rate.spec").read_text("utf-8"))
    lista = next(no.value for no in arvore.body if isinstance(no, ast.Assign) and no.targets[0].id == "LIDOS")
    return set(eval(compile(ast.Expression(lista), "LIDOS", "eval")))


def test_os_arquivos_que_o_programa_le_vao_no_pacote():
    assert set(prova._arquivos()) == _dados_da_receita()


def test_o_solver_do_pacote_tem_o_que_o_programa_roda():
    """Cada nome de executável do solver escrito em core/ e em execucao/ está na lista, e não há executável a mais."""
    texto = "".join(p.read_text("utf-8") for pasta in ("core", "execucao") for p in (RAIZ / pasta).rglob("*.py"))
    rodados = set(re.findall(r'"([a-z]\w*Foam|blockMesh|checkMesh|decomposePar|reconstructPar)"', texto))
    executaveis = {Path(nome).stem for nome in solver.lista()["arquivos"] if nome.endswith(".exe")}
    assert ambiente.UTILITARIO in rodados and rodados == executaveis
    assert solver.lista()["versao"] == f"v{ambiente.VERSAO_PROVADA}"


def test_o_solver_do_pacote_tem_as_bibliotecas_que_ele_abre_pelo_nome():
    """Não estão entre as que os executáveis importam: a primeira montagem saiu sem duas delas, e o CFD do pacote parava (BUGS.md §54)."""
    achadas = {Path(nome).stem for nome in solver.lista()["arquivos"] if nome.endswith(".dll")}
    assert {f"lib{nome}" for nome in ("genericPatchFields", "thermoTools", "atmosphericModels", "regionFaModels", "topoChangerFvMesh",
                                      "fieldFunctionObjects", "utilityFunctionObjects")} <= achadas
    assert not any("scotch" in nome.lower() for nome in achadas)


def test_a_fonte_do_solver_que_os_avisos_dao_e_a_da_lista():
    """A GPL pede que quem recebe os executáveis saiba onde está o código deles."""
    fonte = solver.lista()["fonte"]
    assert fonte["url"] in AVISOS and fonte["sha256"] in AVISOS


def test_a_conferencia_do_solver(tmp_path, monkeypatch):
    (tmp_path / "bin").mkdir()
    (tmp_path / "bin" / "a.exe").write_bytes(b"a")
    lista = {"arquivos": {"bin/a.exe": sha256(tmp_path / "bin" / "a.exe")}}
    monkeypatch.setattr(solver, "lista", lambda: lista)
    solver.conferir(tmp_path)
    (tmp_path / "bin" / "b.exe").write_bytes(b"b")
    with pytest.raises(SystemExit, match="a mais ou a menos.*b.exe"):
        solver.conferir(tmp_path)
    (tmp_path / "bin" / "b.exe").unlink()
    (tmp_path / "bin" / "a.exe").write_bytes(b"outro")
    with pytest.raises(SystemExit, match="não é o da lista"):
        solver.conferir(tmp_path)


def test_o_que_se_baixa_so_fica_se_for_o_esperado(tmp_path):
    origem, destino = tmp_path / "origem", tmp_path / "baixados" / "arquivo"
    origem.write_bytes(b"o esperado")
    certo = sha256(origem)
    with pytest.raises(SystemExit, match="veio com o sha256"):
        baixar(origem.as_uri(), "0" * 64, destino)
    assert not destino.exists()
    assert baixar(origem.as_uri(), certo, destino).read_bytes() == b"o esperado"
    origem.unlink()                                                      # o que já está conferido não se baixa de novo
    assert baixar(origem.as_uri(), certo, destino) == destino


# ---- o instalador ------------------------------------------------------------------------------------------------------------------
def test_o_instalador_fala_as_tres_linguas():
    linguas = re.findall(r'(?m)^Name: "(\w\w)"; MessagesFile: .*InfoBeforeFile: "(\S+)"', RECEITA)
    assert {lingua for lingua, _arquivo in linguas} == {"pt", "en", "es"}
    for _lingua, arquivo in linguas:
        texto = (PASTA / arquivo).read_bytes()
        assert texto.isascii() and texto.startswith(b"{\\rtf1") and b"OpenFOAM" in texto
    textos = re.findall(r"(?m)^(en|pt|es)\.(\w+)=(.+)$", RECEITA)
    por_chave: dict[str, dict[str, str]] = {}
    for lingua, chave, texto in textos:
        por_chave.setdefault(chave, {})[lingua] = texto
    usados = set(re.findall(r"\{cm:(\w+)", RECEITA)) | set(re.findall(r"CustomMessage\('(\w+)'\)", RECEITA))
    assert usados - set(por_chave) == {"CreateDesktopIcon", "LaunchProgram"}, "só os do próprio Inno Setup ficam de fora"
    for chave, em in por_chave.items():
        assert set(em) == {"pt", "en", "es"} and chave in usados, chave
        assert len({(t.count("%n"), t.count("%1")) for t in em.values()}) == 1, chave


def test_o_instalador_e_o_programa_usam_os_mesmos_nomes():
    from gui import main

    nome = re.search(r'(?m)^#define Nome "(.+)"$', RECEITA)
    assert nome and nome.group(1) == main.TITULO == main.ORGANIZACAO            # a chave das configurações, que o desinstalador tira
    assert rf'DestDir: "{{app}}\{ambiente.PASTA_DO_PACOTE}"' in RECEITA
    assert "GRAOS_EMPACOTADO" in (PASTA / "erosion_rate.spec").read_text("utf-8") and levar_graos.GRAOS_EMPACOTADO.endswith(".exe")
    assert f"-{{#Versao}}-windows-x64-setup" in RECEITA


def test_o_mpi_vem_da_microsoft_e_confere_se():
    url, resumo = re.search(r'#define MpiUrl "(.+)"', RECEITA), re.search(r'#define MpiSha "(.+)"', RECEITA)
    assert url and url.group(1).startswith("https://download.microsoft.com/")
    assert resumo and re.fullmatch(r"[0-9a-f]{64}", resumo.group(1))


def test_o_desinstalador_nao_toca_nos_projetos():
    """Nada de apagar pastas além do que o instalador pôs."""
    assert "[UninstallDelete]" not in RECEITA and "DelTree" not in RECEITA
    assert set(re.findall(r'(?m)^Type: \w+; Name: "(.+)"', RECEITA)) == {rf"{{app}}\{p}" for p in ("_internal", "solver", "licenses")}


# ---- a prova do pacote ---------------------------------------------------------------------------------------------------------------
def test_a_prova_diz_o_que_falhou_e_faz_o_resto(tmp_path, monkeypatch):
    def cai(_pasta):
        raise RuntimeError("faltou uma biblioteca")

    monkeypatch.setattr(prova, "_telas", cai)
    assert prova.main([str(tmp_path / "saida"), prova.SEM_SOLVER]) == 1
    lido = json.loads((tmp_path / "saida" / prova.ARQUIVO).read_text("utf-8"))
    assert lido["falhas"] == ["telas"] and "faltou uma biblioteca" in lido["partes"]["telas"]["erro"]
    assert lido["partes"]["arquivos"]["ok"] and "solver" not in lido["partes"] and lido["versao"] == VERSAO
    monkeypatch.setattr(prova, "_telas", lambda _pasta: {})
    assert prova.main([str(tmp_path / "saida"), prova.SEM_SOLVER]) == 0


def test_a_prova_nao_aceita_outro_solver_no_lugar_do_do_pacote(tmp_path, monkeypatch):
    def achada(raiz: Path) -> ambiente.Instalacao:
        return ambiente.Instalacao(raiz, raiz / "bin", 2606, 32, True)

    monkeypatch.setattr(prova.sys, "executable", str(tmp_path / "app" / "ErosionRate.exe"))
    monkeypatch.setattr(prova.sys, "frozen", True, raising=False)
    monkeypatch.setattr(prova.ambiente, "procurar", lambda: [achada(tmp_path / "outro")])
    with pytest.raises(RuntimeError, match="não é o do pacote"):
        prova._achado()
    monkeypatch.setattr(prova.ambiente, "procurar", lambda: [achada(tmp_path / "app" / "solver" / "OpenFOAM-v2606")])
    assert prova._achado().versao == 2606
