"""O PACOTE DO WINDOWS (instalador/): o que dá para conferir sem montá-lo, em qualquer sistema. Montado, quem o confere é a prova dele mesmo
(instalador/prova.py), que estas réguas também olham."""
from __future__ import annotations

import ast
import json
import re
import struct
from pathlib import Path

import pytest

from execucao import ambiente, levar_graos
from gui.versao import VERSAO
from gui.vista3d.escolha_gl import Desenha
from instalador import ensaio, licencas, montar, prova, sem_cfg, solver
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
    def cai(_pasta, _quem):
        raise RuntimeError("faltou uma biblioteca")

    monkeypatch.setattr(prova.escolha_gl, "provar", lambda _quem: 0)
    monkeypatch.setattr(prova, "_telas", cai)
    assert prova.main([str(tmp_path / "saida"), prova.SEM_SOLVER]) == 1
    lido = json.loads((tmp_path / "saida" / prova.ARQUIVO).read_text("utf-8"))
    assert lido["falhas"] == ["telas"] and "faltou uma biblioteca" in lido["partes"]["telas"]["erro"]
    assert lido["partes"]["arquivos"]["ok"] and "solver" not in lido["partes"] and lido["versao"] == VERSAO
    monkeypatch.setattr(prova, "_telas", lambda _pasta, _quem: {})
    assert prova.main([str(tmp_path / "saida"), prova.SEM_SOLVER]) == 0


def test_a_prova_usa_o_primeiro_que_desenha_a_vista_3d(monkeypatch):
    """Uma placa que não serve não é um defeito do pacote; no Windows, o OpenGL por software que vai dentro dele tem de servir."""
    codigos = {Desenha.PLACA: 0, Desenha.PROCESSADOR: 0}
    monkeypatch.setattr(prova.escolha_gl, "provar", codigos.__getitem__)
    assert prova._quem(prova._video()) is Desenha.PLACA
    codigos[Desenha.PLACA] = 0xC0000409
    assert prova._video() == {"placa": 0xC0000409, "processador": 0} and prova._quem(prova._video()) is Desenha.PROCESSADOR
    codigos[Desenha.PROCESSADOR] = None
    monkeypatch.setattr(prova.sys, "platform", "linux")
    assert prova._quem(prova._video()) is Desenha.NINGUEM
    monkeypatch.setattr(prova.sys, "platform", "win32")
    with pytest.raises(RuntimeError, match="por software não desenhou"):
        prova._video()
    assert prova._quem(None) is Desenha.NINGUEM


# ---- o Control Flow Guard (BUGS.md §57) ------------------------------------------------------------------------------------------------
def _executavel(caracteristicas: int, formato: int = 0x20B) -> bytes:
    """Um arquivo com o cabeçalho de um executável do Windows, escrito aqui campo a campo, e um resto ímpar qualquer."""
    inicio = 0x90
    dados = bytearray(inicio + 24 + 240) + bytes(range(7, 250, 3)) * 5
    dados[:2] = b"MZ"
    struct.pack_into("<I", dados, 0x3C, inicio)
    dados[inicio:inicio + 4] = b"PE\0\0"
    struct.pack_into("<H", dados, inicio + 24, formato)
    struct.pack_into("<I", dados, inicio + 24 + 64, 0xDEADBEEF)            # uma soma errada, que não pode entrar na conta
    struct.pack_into("<H", dados, inicio + 24 + 70, caracteristicas)
    assert len(dados) % 2
    return bytes(dados)


def _soma_a_mao(dados: bytes, campo: int) -> int:
    total = 0
    for n in range(0, len(dados), 2):
        par = 0 if campo <= n < campo + 4 else dados[n] + 256 * (dados[n + 1] if n + 1 < len(dados) else 0)
        total += par
        total = total % 65536 + total // 65536
    return total + len(dados)


@pytest.mark.parametrize("formato", (0x10B, 0x20B))
def test_tirar_o_control_flow_guard_so_muda_o_bit_e_a_soma(tmp_path, formato):
    arquivo, antes = tmp_path / "programa.exe", _executavel(0xC160, formato)      # as características do ErosionRate.exe da versão 1.0.0
    arquivo.write_bytes(antes)
    assert sem_cfg.ligado(antes)
    sem_cfg.tirar(arquivo)
    depois, campo = arquivo.read_bytes(), 0x90 + 24
    assert not sem_cfg.ligado(depois) and struct.unpack_from("<H", depois, campo + 70)[0] == 0x8160
    assert struct.unpack_from("<I", depois, campo + 64)[0] == _soma_a_mao(depois, campo + 64)
    mudaram = {n for n in range(len(antes)) if antes[n] != depois[n]}
    assert len(antes) == len(depois) and mudaram <= {*range(campo + 64, campo + 68), campo + 71} and campo + 71 in mudaram
    assert sem_cfg.sem(depois) == depois                                           # e um que já não o pede fica igual


@pytest.mark.parametrize("dados", (b"", b"MZ", b"\x7fELF" + bytes(200), _executavel(0, 0x107), _executavel(0).replace(b"PE\0\0", b"XX\0\0")))
def test_o_que_nao_e_um_executavel_do_windows_recusa_se(dados):
    with pytest.raises(ValueError):
        sem_cfg.ligado(dados)


def test_a_montagem_tira_o_control_flow_guard_dos_dois_executaveis(tmp_path, monkeypatch):
    def pyinstaller(*comando, **_ambiente):
        pasta = Path(comando[comando.index("--distpath") + 1]) / "ErosionRate"
        (pasta / "_internal").mkdir(parents=True)
        for nome in ("ErosionRate.exe", "ErosionRateSand.exe"):
            (pasta / nome).write_bytes(_executavel(0xC160))

    monkeypatch.setattr(montar, "BUILD", tmp_path)
    monkeypatch.setattr(montar, "rodar", pyinstaller)
    pasta = montar.empacotar(Path("python"))
    assert {p.name: sem_cfg.ligado(p.read_bytes()) for p in pasta.glob("*.exe")} == {"ErosionRate.exe": False, "ErosionRateSand.exe": False}


def test_o_ensaio_compara_so_as_configuracoes_do_usuario():
    raiz = rb"HKEY_CURRENT_USER\Software\Erosion Rate\Erosion Rate"
    dele = raiz + b"\r\n    idioma    REG_SZ    pt"
    da_placa = raiz + b"\\video\r\n    desenha    REG_SZ    placa\r\n    abriu    REG_SZ    true"
    vista = raiz + b"\\vista3d\r\n    projecao    REG_SZ    paralela"
    juntas = [b"\r\n" + b"\r\n\r\n".join(blocos) + b"\r\n\r\n" for blocos in ((dele, vista), (dele, da_placa, vista), (dele, da_placa), ())]
    antes, com_a_placa, sem_a_vista, nada = map(ensaio.do_usuario, juntas)
    assert antes == com_a_placa and len(antes) == 2 and antes != sem_a_vista and nada == set()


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
