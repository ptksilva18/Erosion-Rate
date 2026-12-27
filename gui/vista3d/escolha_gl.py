"""QUEM DESENHA a vista 3D neste computador (D-2026-12-27-5, BUGS.md §57): a placa de vídeo, o processador ou ninguém.

O driver da placa carrega-se dentro do programa, e o programa usa-o logo ao abrir. Um driver com defeito fecha o processo inteiro sem que nada o possa
impedir: nenhum `except` vê o fim de um processo. Por isso quem experimenta a placa é outro processo (gui/vista3d/prova_gl.py), que abre uma vista 3D
pequena fora da tela e confere o que saiu; se ele morrer, o programa abre na mesma, com o OpenGL por software que vem com o Qt (a mesma vista, desenhada
pelo processador), e, se nem esse servir, sem a vista 3D.

A prova leva alguns segundos e por isso não se repete a cada vez: o resultado fica nas configurações, com as placas, as versões dos drivers e a do programa.
Ela volta a fazer-se quando uma dessas coisas muda, e quando a última vez que o programa abriu não chegou ao fim (`CHAVE_ABRIU`): o que muda qual das duas
placas de um portátil serve o programa nem sempre se vê do lado de cá.

Só no Windows, que é onde o driver da placa vem do fabricante e onde o Qt traz o OpenGL por software; nos outros sistemas usa-se o do sistema, sem prova."""
from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass
from enum import StrEnum
from inspect import getattr_static
from pathlib import Path

from PyQt6.QtCore import QCoreApplication, QSettings, Qt

from gui.versao import VERSAO
from gui.vista3d import vista3d

RAIZ = Path(__file__).resolve().parents[2]
OPCAO = "--opengl-test"                       # a do executável empacotado (instalador/entrada.py)
CHAVE_QUEM, CHAVE_PLACAS = "video/desenha", "video/placas"
CHAVE_CODIGO, CHAVE_ABRIU = "video/codigo", "video/abriu"
LIMITE_S = 40.0                               # o que a prova pode levar: a primeira vez depois de instalar, com o antivírus a ler tudo, é a mais lenta
MONITORES = r"SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"     # a classe das placas de vídeo no registro do Windows
PREFERENCIAS = r"Software\Microsoft\DirectX\UserGpuPreferences"       # a placa que o usuário escolheu para cada programa, nas configurações do Windows
SESSAO_REMOTA = 0x1000                        # SM_REMOTESESSION


class Desenha(StrEnum):
    PLACA = "placa"
    PROCESSADOR = "processador"
    NINGUEM = "ninguem"


AVISOS = {Desenha.PROCESSADOR: "ui.log.video_processador", Desenha.NINGUEM: "ui.log.video_ninguem"}      # o que se diz no Messages


@dataclass(frozen=True)
class Escolha:
    quem: Desenha
    codigo: str = ""                          # o código com que a prova da placa acabou, quando ela não passou


# ---- as placas ----------------------------------------------------------------------------------------------------------------
def _valor(chave, nome: str) -> str:
    import winreg

    try:
        return str(winreg.QueryValueEx(chave, nome)[0])
    except OSError:
        return ""


def placas() -> str | None:
    """O que a prova depende: a versão do programa, as placas com a versão do driver de cada uma, a que o usuário escolheu para o programa e se a tela é a
    de outro computador. None onde não há prova."""
    if sys.platform != "win32":
        return None
    import ctypes
    import winreg

    dito = [VERSAO]
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, MONITORES) as classe:
            nomes = [winreg.EnumKey(classe, n) for n in range(winreg.QueryInfoKey(classe)[0])]
            for nome in (n for n in nomes if n.isdigit()):
                with winreg.OpenKey(classe, nome) as placa:
                    dito.append(f"{_valor(placa, 'DriverDesc')} {_valor(placa, 'DriverVersion')}")
    except OSError:
        dito.append("?")
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, PREFERENCIAS) as escolhidas:
            dito.append(_valor(escolhidas, sys.executable))
    except OSError:
        dito.append("")
    dito.append("remota" if ctypes.windll.user32.GetSystemMetrics(SESSAO_REMOTA) else "local")
    return " | ".join(dito)


# ---- a prova --------------------------------------------------------------------------------------------------------------------
def _comando(quem: Desenha) -> list[str]:
    """Empacotado, `sys.executable` é o programa, e não um python: ele reconhece a opção."""
    if getattr(sys, "frozen", False):
        return [sys.executable, OPCAO, quem.value]
    return [sys.executable, "-m", "gui.vista3d.prova_gl", quem.value]


def provar(quem: Desenha) -> int | None:
    """O código com que a prova acabou (0: desenhou), ou None se ela não respondeu a tempo ou não abriu."""
    try:
        return subprocess.run(_comando(quem), cwd=None if getattr(sys, "frozen", False) else RAIZ, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, timeout=LIMITE_S, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).returncode
    except (OSError, subprocess.TimeoutExpired):
        return None


def _escrito(codigo: int | None) -> str:
    if codigo is None:
        return "?"
    return f"{codigo:#010x}" if codigo > 0xFF else str(codigo)      # os do Windows leem-se em hexadecimal: 0xc0000409


def escolher(configuracoes: QSettings) -> Escolha:
    """Antes de criar a QApplication. Quem chama diz depois, com `abriu`, que a janela abriu."""
    agora = placas()
    if agora is None:
        return Escolha(Desenha.PLACA)
    guardado = configuracoes.value(CHAVE_QUEM)
    if configuracoes.value(CHAVE_PLACAS) == agora and configuracoes.value(CHAVE_ABRIU, False, type=bool) and guardado in list(Desenha):
        escolha = Escolha(Desenha(guardado), str(configuracoes.value(CHAVE_CODIGO, "")))
    else:
        codigo = provar(Desenha.PLACA)
        sem_resposta = codigo is None
        if codigo == 0:
            escolha = Escolha(Desenha.PLACA)
        else:
            do_processador = provar(Desenha.PROCESSADOR)
            sem_resposta = sem_resposta or do_processador is None
            escolha = Escolha(Desenha.PROCESSADOR if do_processador == 0 else Desenha.NINGUEM, _escrito(codigo))
        configuracoes.setValue(CHAVE_QUEM, escolha.quem.value)
        configuracoes.setValue(CHAVE_CODIGO, escolha.codigo)
        # uma prova que não respondeu a tempo não diz nada da placa: vale para esta vez, e na próxima faz-se outra
        configuracoes.setValue(CHAVE_PLACAS, "" if sem_resposta else agora)
    configuracoes.setValue(CHAVE_ABRIU, False)
    configuracoes.sync()                      # já no disco, se o programa morrer daqui para a frente
    return escolha


def abriu(configuracoes: QSettings) -> None:
    """A janela abriu e ficou aberta: da próxima vez não é preciso provar."""
    configuracoes.setValue(CHAVE_ABRIU, True)
    configuracoes.sync()


# ---- a escolha feita -------------------------------------------------------------------------------------------------------------
def _biblioteca_do_qt() -> Path:
    import PyQt6

    return Path(PyQt6.__file__).parent / "Qt6" / "bin" / "opengl32sw.dll"


def trocar_biblioteca(plataforma, nomes: dict, biblioteca) -> None:
    """Põe o PyOpenGL inteiro na `biblioteca`. A plataforma dele guarda o que já leu da biblioteca de antes, e o módulo `OpenGL.platform` (os `nomes`)
    guarda uma cópia desde que se importa: a função que diz qual é o contexto atual é uma dessas, e a da biblioteca da placa responde que não há nenhum.
    Por isso esquece-se tudo o que se leu e instala-se a plataforma outra vez, como o PyOpenGL faz ao importar-se."""
    from OpenGL.platform.baseplatform import lazy_property

    for nome in [n for n in vars(plataforma) if isinstance(getattr_static(type(plataforma), n, None), lazy_property)]:
        delattr(plataforma, nome)
    plataforma.GL = biblioteca
    plataforma.install(nomes)


def aplicar(quem: Desenha) -> None:
    """Antes de criar a QApplication e de importar o OpenGL.GL, que se prende à biblioteca que encontra. Com o processador, o Qt e o PyOpenGL têm de usar a
    mesma: o PyOpenGL carregaria a do sistema, que é a da placa, e nela não há contexto nenhum."""
    if quem is Desenha.NINGUEM:
        vista3d.sem_opengl()
        return
    if quem is Desenha.PROCESSADOR:
        QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_UseSoftwareOpenGL)
        if sys.platform == "win32":
            import ctypes

            from OpenGL import platform

            trocar_biblioteca(platform.PLATFORM, vars(platform), ctypes.WinDLL(str(_biblioteca_do_qt())))
    vista3d.dividir_opengl()
