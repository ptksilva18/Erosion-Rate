"""A PROVA DO PROGRAMA EMPACOTADO: `ErosionRate.exe --self-test <pasta>` faz, sem mostrar janela nenhuma, o que um pacote mal montado quebra, e escreve
o que achou em <pasta>/prova.json. O código de saída é 0 quando tudo passou. As configurações e os projetos do usuário não se tocam.

  as telas        a janela principal com o projeto de exemplo: cada análise se calcula, desenha e exporta, o Model em .png, .svg e .pdf, e o Charts também;
                  e a janela Sobre, com o texto inteiro das licenças
  a vista 3D      se a placa de vídeo e o processador a desenham, cada um num processo à parte; e a imagem dela, com o primeiro que a desenhou. Uma placa que
                  não serve não é um defeito do pacote; o processador, no Windows, tem de servir, porque o OpenGL dele vai dentro
  os arquivos     os que o programa lê: os textos das licenças, os manuais, os ensaios medidos, o projeto de exemplo
  o solver        o que se acha primeiro nesta máquina: a malha e o escoamento permanente em dois processos, a areia em dois processos, o escoamento no
                  tempo, e um fluido que se comprime, permanente e no tempo. Empacotado, ele tem de ser o do pacote
Com `--no-solver` depois da pasta, o último fica de fora (o instalador deixa escolher o programa sem o CFD).

Aqui não se confere número: as réguas em tests/ fazem isso, contra soluções exatas e ensaios. Cada parte é independente: uma que falha não esconde as
outras, e o erro dela vai inteiro no arquivo."""
from __future__ import annotations

import json
import os
import platform
import sys
import tempfile
import time
import traceback
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from threading import Event
from typing import Any

from core.cfd import dominio
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_escoamento import COMPRESSIVEL, CasoEscoamento
from core.cfd.caso_malha import CasoMalha
from core.cfd.caso_tempo import CasoTempo
from core.cfd.dominio import ResultadoCFD
from core.dnv import executor, validacao
from core.dnv.caso import Caso
from execucao import ambiente, processadores, simular, simular_areia, simular_tempo
from gui import ajuda
from gui.versao import VERSAO
from gui.vista3d import escolha_gl, prova_gl
from gui.vista3d.escolha_gl import Desenha

ARQUIVO = "prova.json"
OPCAO, SEM_SOLVER = "--self-test", "--no-solver"
RAIZ = Path(__file__).resolve().parents[1]
EXEMPLO = RAIZ / "docs" / "manual" / "exemplos" / "projeto_exemplo.json"
PROCESSOS = 2                                      # um só, na máquina que tem um núcleo só
CASO = Caso(componente="curva", d=0.1, r=1.5, v_ls=0.0, v_gs=30.0, rho_g=30.0, mu_g=1.5e-5, d_p_um=280.0)
CFD = CasoCFD(l_reciclo_d=1.0, l_montante_d=2.0, l_jusante_d=1.0,
              malha=CasoMalha(y_mais=300.0, crescimento=1.4, tamanho_alvo_d=0.15, tamanho_componentes_d=0.2, tamanho_tubo_d=0.3, margem_d=0.0),
              escoamento=CasoEscoamento(iteracoes=100, saida_tentativas=0), areia=CasoAreia(particulas=2000, rodadas=1),
              tempo=CasoTempo(ligado=True, descarte=0.0, courant=2.0, quadro=0.1, janela=0.5, erro_pct=5.0, duracao=1.0))


# ---- os arquivos ------------------------------------------------------------------------------------------------------------
def _arquivos() -> dict[str, Any]:
    lidos = [RAIZ / "LICENSE", RAIZ / "THIRD_PARTY_NOTICES.txt", validacao.ACERVO, EXEMPLO,
             *(ajuda.caminho_manual(qual, lingua) for qual in ajuda.ARQUIVOS for lingua in ajuda.LINGUA_DO_MANUAL)]
    return {arquivo.relative_to(RAIZ).as_posix(): len(arquivo.read_bytes()) for arquivo in lidos}


# ---- quem desenha a vista 3D ----------------------------------------------------------------------------------------------------
def _video() -> dict[str, int | None]:
    """O código da prova da placa de vídeo e o da do processador (0: desenhou), cada uma no processo dela, como quando o programa abre. A placa pode não
    servir nesta máquina, e o programa abre na mesma; o OpenGL do processador vem no pacote do Windows, e esse tem de servir sempre."""
    codigos = {quem.value: escolha_gl.provar(quem) for quem in (Desenha.PLACA, Desenha.PROCESSADOR)}
    if sys.platform == "win32" and codigos[Desenha.PROCESSADOR.value] != 0:
        raise RuntimeError(f"o OpenGL por software não desenhou: {codigos}")
    return codigos


def _quem(codigos: dict[str, int | None] | None) -> Desenha:
    return next((quem for quem in (Desenha.PLACA, Desenha.PROCESSADOR) if codigos and codigos[quem.value] == 0), Desenha.NINGUEM)


# ---- as telas ---------------------------------------------------------------------------------------------------------------
def _telas(pasta: Path, quem: Desenha) -> dict[str, Any]:
    from PyQt6.QtCore import QSettings, Qt
    from PyQt6.QtWidgets import QApplication

    from gui.dialogs.sobre import JanelaSobre
    from gui.graficos import tela
    from gui.main import MainWindow

    escolha_gl.aplicar(quem)
    app = QApplication.instance() or QApplication(sys.argv[:1])
    janela = MainWindow(QSettings(str(pasta / "configuracoes.ini"), QSettings.Format.IniFormat))
    janela.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)          # aberta de verdade, com as medidas dela, e sem aparecer
    janela.show()
    janela.abrir_arquivo(EXEMPLO)
    if not janela.projeto.analises:
        raise RuntimeError("o projeto de exemplo não abriu")
    dito, gravados = {}, 0
    for n, analise in enumerate(janela.projeto.analises):
        janela.selecionar(analise.id)
        janela.recalcular_analise()
        app.processEvents()
        calculo = janela.calculos.get(analise.id)
        if calculo is None or calculo.erro is not None:
            raise RuntimeError(f"a análise {analise.id} ({analise.tipo}) não se calculou: {calculo and calculo.erro!r}")
        for sufixo in (".png", ".svg", ".pdf"):
            for nome, exportar in ((f"{n}_model{sufixo}", janela.vista_modelo.exportar),
                                   (f"{n}_charts{sufixo}", lambda p: tela.exportar(janela.graficos.tela.figura, p))):
                if nome.endswith(("_model.svg", "_model.pdf")) and janela.vista_modelo.em_3d():
                    continue                           # a vista 3D só se exporta em .png
                exportar(pasta / nome)
                if (pasta / nome).stat().st_size < 500:
                    raise RuntimeError(f"{nome} saiu vazio")
                gravados += 1
        dito[analise.id] = f"{analise.tipo}: {janela.estado(analise)}"
    com_3d = _tres_d(janela, pasta, app.processEvents)
    for nome, texto in JanelaSobre(janela.t, "Erosion Rate", janela).textos.items():
        if texto.toPlainText() != (RAIZ / nome).read_text(encoding="utf-8"):
            raise RuntimeError(f"a janela Sobre não mostra o {nome}")
    janela.deleteLater()
    app.processEvents()
    return {"plataforma": app.platformName(), "analises": dito, "imagens": gravados, "vista_3d": com_3d}


def _tres_d(janela: Any, pasta: Path, atender: Callable[[], None]) -> str:
    """A imagem da rota em 3D: uma que saia toda da cor do fundo é uma vista que não desenhou."""
    from PyQt6.QtGui import QImage

    vista = janela.vista_modelo
    janela.selecionar(next(a.id for a in janela.projeto.analises if a.tipo == "rota"))
    vista.escolha_desenho.setCurrentIndex(vista.escolha_desenho.findData("vista3d"))
    atender()
    if not vista.em_3d():
        raise RuntimeError("a vista 3D da rota não abriu")
    if vista.vista3d.gl is None:
        return "sem OpenGL nesta sessão"
    arquivo = pasta / "vista_3d.png"
    vista.exportar(arquivo)
    imagem = QImage(str(arquivo))
    pintados = prova_gl.pintados(imagem)
    if not pintados:
        raise RuntimeError("a vista 3D saiu vazia")
    return f"{imagem.width()} × {imagem.height()}, {pintados} pontos pintados de cada {prova_gl.PASSO ** 2}"


# ---- o solver ---------------------------------------------------------------------------------------------------------------
def _conta(cfd: CasoCFD, caso: Caso = CASO) -> ResultadoCFD:
    return dominio.calcular(cfd, caso, executor.calcular(caso))


def _achado() -> ambiente.Instalacao:
    achadas = ambiente.procurar()
    if not achadas:
        raise RuntimeError("nenhum solver nesta máquina")
    primeira = achadas[0]
    if getattr(sys, "frozen", False) and Path(sys.executable).parent not in primeira.raiz.parents:
        raise RuntimeError(f"o solver que se acha primeiro não é o do pacote: {primeira.raiz}")
    return primeira


def _processos() -> int:
    return min(PROCESSOS, processadores.nucleos())


def _escoamento(solver: ambiente.Instalacao, pasta: Path, conta: ResultadoCFD) -> str:
    fim = simular.simular(simular.Pedido(conta, _processos(), True, lambda _l_jusante_d: conta), solver, pasta, lambda _aviso: None, Event())
    return f"{fim.escoamento.fim}, {fim.escoamento.iteracao} iterações, {conta.malha.n_celulas} células"


def _areia(pasta: Path, conta: ResultadoCFD) -> str:
    gravada = simular_areia.erodir(simular_areia.Pedido(conta, _processos(), True), pasta, lambda _aviso: None, Event()).gravada
    if gravada.numeros is None or gravada.lancadas != conta.entradas.areia.particulas:
        raise RuntimeError(f"a areia não acabou: {gravada}")
    return f"{gravada.fim}, {gravada.lancadas} grãos"


def _no_tempo(solver: ambiente.Instalacao, pasta: Path, conta: ResultadoCFD) -> str:
    gravado = simular_tempo.simular(simular_tempo.Pedido(conta, _processos(), True), solver, pasta, lambda _aviso: None, Event())
    return f"{gravado.fim}, {gravado.ultimo} quadros"


# ---- a prova ----------------------------------------------------------------------------------------------------------------
def provar(pasta: Path, com_solver: bool) -> dict[str, Any]:
    """O que cada parte disse; a chave `falhas` tem o nome das que não passaram."""
    partes: dict[str, Any] = {}
    falhas: list[str] = []

    def fazer(nome: str, parte: Callable[[], Any]) -> Any:
        antes = time.perf_counter()
        try:
            saiu = parte()
            partes[nome] = {"ok": True, "segundos": round(time.perf_counter() - antes, 1),
                            "disse": saiu if isinstance(saiu, (dict, str)) else str(saiu)}
            return saiu
        except Exception:                              # o erro vai inteiro ao arquivo, e as outras partes seguem
            partes[nome] = {"ok": False, "segundos": round(time.perf_counter() - antes, 1), "erro": traceback.format_exc()}
            falhas.append(nome)
            return None

    fazer("arquivos", _arquivos)
    quem = _quem(fazer("quem desenha a vista 3D", _video))
    fazer("telas", lambda: _telas(pasta, quem))
    solver = fazer("solver", _achado) if com_solver else None
    if solver is not None:
        parado, apertado = _conta(CFD), _conta(replace(CFD, escoamento=replace(CFD.escoamento, fluido=COMPRESSIVEL, p_bara=50.0, t_c=46.85)))
        with tempfile.TemporaryDirectory(prefix="erosion rate ", ignore_cleanup_errors=True) as provisoria:
            for nome, conta in (("incompressível", parado), ("compressível", apertado)):
                caso = Path(provisoria) / f"caso {nome}"
                if fazer(f"{nome}: escoamento", lambda: _escoamento(solver, caso, conta)) is None:
                    continue
                if conta is parado:
                    fazer(f"{nome}: areia", lambda: _areia(caso, _conta(replace(CFD, tempo=CasoTempo()))))
                fazer(f"{nome}: no tempo", lambda: _no_tempo(solver, caso, conta))
    return {"versao": VERSAO, "empacotado": bool(getattr(sys, "frozen", False)), "python": platform.python_version(),
            "sistema": platform.platform(), "processos": _processos(), "partes": partes, "falhas": falhas}


def main(argumentos: list[str]) -> int:
    pasta = Path(argumentos[0]).resolve()
    pasta.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("MPLBACKEND", "QtAgg")
    resultado = provar(pasta, SEM_SOLVER not in argumentos[1:])
    (pasta / ARQUIVO).write_text(json.dumps(resultado, ensure_ascii=False, indent=1) + "\n", "utf-8")
    return 1 if resultado["falhas"] else 0
