"""QUEM DESENHA a vista 3D (gui/vista3d/escolha_gl.py e prova_gl.py, D-2026-12-27-5): um driver de vídeo com defeito não pode impedir o programa de abrir.

A escolha confere-se com as placas e as provas fingidas, em qualquer sistema; a prova, num processo à parte com o OpenGL de verdade (no Linux, num X
virtual); e o começo do programa, noutro processo, com a janela principal inteira."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from PyQt6.QtCore import QSettings

from gui.vista3d import escolha_gl, prova_gl
from gui.vista3d.escolha_gl import Desenha, Escolha
from idiomas import LINGUAS, Tradutor
from tests.unit.test_imagem_3d import _ambiente_nativo

RAIZ = Path(__file__).resolve().parents[2]
GUARDA = 0xC0000409                          # o código com que o Windows fechava o programa (BUGS.md §57)
PC = "1.0.1 | Intel 22.20.16.4691 | local"


class Fingido:
    """As placas e as provas de um computador, e quantas vezes cada uma se fez."""

    def __init__(self, monkeypatch, tmp_path: Path) -> None:
        self.placas: str | None = PC
        self.codigos: dict[Desenha, int | None] = {Desenha.PLACA: 0, Desenha.PROCESSADOR: 0}
        self.feitas: list[Desenha] = []
        self.arquivo = str(tmp_path / "configuracoes.ini")
        monkeypatch.setattr(escolha_gl, "placas", lambda: self.placas)
        monkeypatch.setattr(escolha_gl, "provar", self._provar)

    def _provar(self, quem: Desenha) -> int | None:
        self.feitas.append(quem)
        return self.codigos[quem]

    def abrir(self, ate_ao_fim: bool = True) -> Escolha:
        """O programa abre outra vez: as configurações leem-se do disco. `ate_ao_fim`: a janela chegou a abrir."""
        self.feitas.clear()
        configuracoes = QSettings(self.arquivo, QSettings.Format.IniFormat)
        escolha = escolha_gl.escolher(configuracoes)
        if ate_ao_fim:
            escolha_gl.abriu(configuracoes)
        return escolha


@pytest.fixture
def pc(monkeypatch, tmp_path) -> Fingido:
    return Fingido(monkeypatch, tmp_path)


# ---- a escolha ------------------------------------------------------------------------------------------------------------------
def test_uma_placa_boa_prova_se_uma_vez_so(pc):
    assert pc.abrir() == Escolha(Desenha.PLACA) and pc.feitas == [Desenha.PLACA]
    assert pc.abrir() == Escolha(Desenha.PLACA) and pc.feitas == []


def test_uma_placa_que_derruba_a_prova_passa_ao_processador(pc):
    pc.codigos[Desenha.PLACA] = GUARDA
    esperada = Escolha(Desenha.PROCESSADOR, "0xc0000409")
    assert pc.abrir() == esperada and pc.feitas == [Desenha.PLACA, Desenha.PROCESSADOR]
    assert pc.abrir() == esperada and pc.feitas == []                 # e lembra-se, com o código, para o dizer outra vez


def test_sem_ninguem_que_a_desenhe_o_programa_abre_sem_ela(pc):
    pc.codigos = {Desenha.PLACA: 1, Desenha.PROCESSADOR: GUARDA}
    assert pc.abrir() == Escolha(Desenha.NINGUEM, "1")
    assert pc.abrir() == Escolha(Desenha.NINGUEM, "1") and pc.feitas == []


def test_outro_driver_prova_se_de_novo(pc):
    pc.codigos[Desenha.PLACA] = GUARDA
    pc.abrir()
    pc.placas, pc.codigos[Desenha.PLACA] = PC.replace("22.20.16.4691", "31.0.101.2111"), 0
    assert pc.abrir() == Escolha(Desenha.PLACA) and pc.feitas == [Desenha.PLACA]
    pc.placas, pc.codigos[Desenha.PLACA] = PC.replace("local", "remota"), 1
    assert pc.abrir().quem is Desenha.PROCESSADOR


def test_se_da_ultima_vez_nao_abriu_prova_se_de_novo(pc):
    """O que mudou pode não se ver daqui, como a placa que o painel do fabricante escolhe para o programa."""
    pc.abrir()
    assert pc.abrir(ate_ao_fim=False).quem is Desenha.PLACA and pc.feitas == []
    pc.codigos[Desenha.PLACA] = GUARDA
    assert pc.abrir().quem is Desenha.PROCESSADOR and pc.feitas == [Desenha.PLACA, Desenha.PROCESSADOR]


@pytest.mark.parametrize("sem_resposta", list(escolha_gl.AVISOS))
def test_uma_prova_que_nao_respondeu_nao_se_guarda(pc, sem_resposta):
    """Um computador ocupado não é uma placa com defeito: vale para esta vez, e na próxima prova-se outra vez."""
    pc.codigos = {Desenha.PLACA: None, Desenha.PROCESSADOR: 0} if sem_resposta is Desenha.PROCESSADOR else {Desenha.PLACA: 1, Desenha.PROCESSADOR: None}
    assert pc.abrir().quem is sem_resposta
    pc.codigos = {Desenha.PLACA: 0, Desenha.PROCESSADOR: 0}
    assert pc.abrir() == Escolha(Desenha.PLACA)


def test_configuracoes_estragadas_provam_se_de_novo(pc):
    pc.abrir()
    estragadas = QSettings(pc.arquivo, QSettings.Format.IniFormat)
    estragadas.setValue(escolha_gl.CHAVE_QUEM, "outra coisa")
    estragadas.sync()
    assert pc.abrir() == Escolha(Desenha.PLACA) and pc.feitas == [Desenha.PLACA]


def test_fora_do_windows_nao_ha_prova(pc):
    pc.placas = None
    assert pc.abrir(ate_ao_fim=False) == Escolha(Desenha.PLACA) and pc.feitas == [] and not Path(pc.arquivo).exists()


def test_as_placas_deste_computador():
    dito = escolha_gl.placas()
    assert dito == escolha_gl.placas()                                # duas leituras seguidas dizem o mesmo: senão, provava-se a cada vez
    if sys.platform != "win32":
        assert dito is None
        return
    assert dito.startswith(f"{escolha_gl.VERSAO} | ") and dito.endswith((" | local", " | remota"))


def test_o_que_se_diz_de_cada_caso():
    assert set(escolha_gl.AVISOS) == set(Desenha) - {Desenha.PLACA}
    for chave in escolha_gl.AVISOS.values():
        for lingua in LINGUAS:
            assert "(" in Tradutor(lingua)(chave, codigo="0xc0000409") and "0xc0000409" in Tradutor(lingua)(chave, codigo="0xc0000409")


# ---- a prova, com o OpenGL de verdade ---------------------------------------------------------------------------------------------
def _codigo(monkeypatch, quem: Desenha, ambiente: dict[str, str]) -> int | None:
    """A prova herda o ambiente deste processo: põe-se nele o pedido, variável a variável (trocar o `os.environ` por outro dicionário não chega a ela)."""
    for nome in set(os.environ) - set(ambiente):
        monkeypatch.delenv(nome)
    for nome, valor in ambiente.items():
        monkeypatch.setenv(nome, valor)
    return escolha_gl.provar(quem)


def test_a_prova_desenha_com_a_placa_e_com_o_processador(monkeypatch):
    with _ambiente_nativo() as ambiente:
        assert [_codigo(monkeypatch, quem, ambiente) for quem in (Desenha.PLACA, Desenha.PROCESSADOR)] == [0, 0]


def test_com_o_processador_o_pyopengl_muda_inteiro_de_biblioteca(monkeypatch):
    """A classe do PyOpenGL para o Windows, a de verdade, em qualquer sistema. Ao importar-se, ela já perguntou à biblioteca da placa qual é o contexto: sem
    a trocar também aí, a resposta era sempre «nenhum», e a vista desenhada pelo processador saía sem a malha (BUGS.md §57)."""
    import ctypes
    import importlib
    from types import SimpleNamespace

    def dll(nome: str) -> SimpleNamespace:
        return SimpleNamespace(nome=nome, wglGetCurrentContext=lambda: nome, wglGetProcAddress=lambda pedido: (nome, pedido))

    if sys.platform != "win32":                                         # o módulo só se importa com estes dois nomes, que são do Windows
        monkeypatch.setattr(ctypes, "windll", SimpleNamespace(gdi32=dll("gdi32")), raising=False)
        monkeypatch.setattr(ctypes, "WINFUNCTYPE", ctypes.CFUNCTYPE, raising=False)
        monkeypatch.delitem(sys.modules, "OpenGL.platform.win32", raising=False)
    plataforma = importlib.import_module("OpenGL.platform.win32").Win32Platform()
    if sys.platform != "win32":
        monkeypatch.delitem(sys.modules, "OpenGL.platform.win32")
    nomes: dict = {}
    plataforma.GL = dll("placa")
    plataforma.install(nomes)                                           # o que acontece ao importar o OpenGL.platform
    assert plataforma.OpenGL.nome == nomes["GetCurrentContext"]() == nomes["CurrentContextIsValid"]() == "placa"
    escolha_gl.trocar_biblioteca(plataforma, nomes, dll("processador"))
    assert nomes["PLATFORM"] is plataforma and plataforma.OpenGL.nome == plataforma.GL.nome == "processador"
    assert nomes["GetCurrentContext"]() == nomes["CurrentContextIsValid"]() == plataforma.GetCurrentContext() == "processador"
    assert plataforma.getExtensionProcedure(b"glVertexAttribPointer")[0] == "processador"


def test_ninguem_importa_o_opengl_antes_da_escolha():
    """O OpenGL.GL prende-se, ao importar-se, à biblioteca que encontra: tem de ser depois do `aplicar`."""
    codigo = "import sys; import gui.main, instalador.prova; sys.exit(any(m.split('.')[0] == 'OpenGL' for m in sys.modules))"
    assert subprocess.run([sys.executable, "-c", codigo], cwd=RAIZ, timeout=120).returncode == 0


def test_a_prova_nao_passa_sem_opengl(monkeypatch):
    assert _codigo(monkeypatch, Desenha.PLACA, {**os.environ, "QT_QPA_PLATFORM": "offscreen"}) == 1


SEM_MALHA = """
import sys
from gui.vista3d import prova_gl
from gui.vista3d.vista3d import Vista3D

montar = Vista3D._montar
def sem_malha(vista):
    montar(vista)
    for item in [i for i in vista.gl.items if type(i).__name__ == "GLMeshItem"]:
        vista.gl.removeItem(item)
if sys.argv[1] == "sem":
    Vista3D._montar = sem_malha
imagem, mostrados = prova_gl.desenhar("placa")
print(prova_gl.da_parede(imagem), prova_gl.pintados(imagem), mostrados, flush=True)
import os
os._exit(0)
"""


def test_a_prova_confere_a_malha_e_nao_os_textos():
    """Numa placa que não compila os programas de desenho, os textos e os eixos do canto continuam a sair: a imagem não está vazia, e não serve. E a janela
    da prova mostra mesmo a imagem: no Windows, uma que esteja toda fora da tela não se pinta, e a prova esperava o tempo todo a cada placa."""
    def medir(malha: str, ambiente: dict[str, str]) -> tuple[float, int]:
        feito = subprocess.run([sys.executable, "-c", SEM_MALHA, malha], cwd=RAIZ, env=ambiente, capture_output=True, text=True, timeout=120)
        assert feito.returncode == 0, feito.stderr
        parte, pintados, mostrados = feito.stdout.split()[-3:]
        assert int(mostrados) >= prova_gl.QUADROS
        return float(parte), int(pintados)

    with _ambiente_nativo() as ambiente:
        (com, _), (sem, pintados) = medir("com", ambiente), medir("sem", ambiente)
    print(f"a parte da parede: {com!r} com a malha, {sem!r} sem ela ({pintados} pontos pintados)")
    assert com > 2.0 * prova_gl.PARTE and sem < 0.5 * prova_gl.PARTE and pintados > 0


def test_uma_prova_que_morre_nao_leva_o_programa(monkeypatch):
    """O que um driver faz a um processo, feito de propósito: o fim dele sem exceção nenhuma."""
    monkeypatch.setattr(escolha_gl, "_comando", lambda quem: [sys.executable, "-c", "import os; os.abort()"])
    assert escolha_gl.provar(Desenha.PLACA) not in (0, None)
    monkeypatch.setattr(escolha_gl, "_comando", lambda quem: [sys.executable, "-c", "import time; time.sleep(60)"])
    monkeypatch.setattr(escolha_gl, "LIMITE_S", 0.5)
    assert escolha_gl.provar(Desenha.PLACA) is None
    monkeypatch.setattr(escolha_gl, "_comando", lambda quem: [str(RAIZ / "não existe")])
    assert escolha_gl.provar(Desenha.PLACA) is None


def test_empacotado_quem_prova_e_o_proprio_executavel(monkeypatch):
    monkeypatch.setattr(escolha_gl.sys, "frozen", True, raising=False)
    assert escolha_gl._comando(Desenha.PLACA) == [sys.executable, "--opengl-test", "placa"]
    entrada = (RAIZ / "instalador" / "entrada.py").read_text("utf-8")
    assert "sys.argv[1] == escolha_gl.OPCAO" in entrada and entrada.index("escolha_gl.OPCAO") < entrada.index("from gui.main import main")


# ---- o começo do programa -----------------------------------------------------------------------------------------------------------
ARRANQUE = """
import json, sys, time
from PyQt6.QtCore import QSettings
from PyQt6.QtGui import QOpenGLContext
from PyQt6.QtWidgets import QApplication
from gui import main as principal
from gui.vista3d import escolha_gl

arquivo, codigos = sys.argv[1], json.loads(sys.argv[2])
configuracoes = QSettings(arquivo, QSettings.Format.IniFormat)
principal.QSettings = lambda *_nomes: configuracoes
escolha_gl.placas = lambda: "um computador"
escolha_gl.provar = lambda quem: codigos[quem.value]
sys.argv = ["programa"]
dito = {}

def atender():
    app = QApplication.instance()
    janela = next(j for j in app.topLevelWidgets() if isinstance(j, principal.MainWindow))
    dito.update(cedo=configuracoes.value(escolha_gl.CHAVE_ABRIU, None, type=bool), visivel=janela.isVisible(),
                mensagens=[m.texto for m in janela.mensagens.mensagens], partilhado=QOpenGLContext.globalShareContext() is not None,
                com_gl=janela.vista_modelo.vista3d.gl is not None)
    limite = time.monotonic() + 1.5 * principal.ABERTA_MS / 1000.0
    while time.monotonic() < limite:
        app.processEvents()
        time.sleep(0.01)
    dito["depois"] = configuracoes.value(escolha_gl.CHAVE_ABRIU, None, type=bool)
    return 0

principal.QApplication.exec = staticmethod(atender)
codigo = principal.main()
print(json.dumps(dito))
sys.stdout.flush()
import os
os._exit(codigo)
"""


def _arranque(tmp_path: Path, codigos: dict[str, int], ambiente: dict[str, str]) -> dict:
    feito = subprocess.run([sys.executable, "-c", ARRANQUE, str(tmp_path / "c.ini"), json.dumps(codigos)], cwd=RAIZ, env=ambiente, capture_output=True,
                           text=True, encoding="utf-8", timeout=120)
    assert feito.returncode == 0, (feito.returncode, feito.stdout, feito.stderr)
    return json.loads(feito.stdout.strip().splitlines()[-1])


def test_com_uma_placa_que_nao_serve_o_programa_abre_e_diz(tmp_path):
    with _ambiente_nativo() as ambiente:
        dito = _arranque(tmp_path, {"placa": GUARDA, "processador": 1}, {**ambiente, "PYTHONIOENCODING": "utf-8"})
    assert dito["visivel"] and not dito["cedo"] and dito["depois"]
    assert not dito["com_gl"] and not dito["partilhado"], "sem ninguém que a desenhe, o programa não toca no OpenGL"
    assert Tradutor("en")("ui.log.video_ninguem", codigo="0xc0000409") in dito["mensagens"]


def test_com_uma_placa_boa_o_programa_abre_sem_dizer_nada(tmp_path):
    with _ambiente_nativo() as ambiente:
        dito = _arranque(tmp_path, {"placa": 0}, {**ambiente, "PYTHONIOENCODING": "utf-8"})
    assert dito["visivel"] and dito["com_gl"] and dito["partilhado"] and dito["depois"]
    assert not any("0x" in texto or "graphics card" in texto for texto in dito["mensagens"])
