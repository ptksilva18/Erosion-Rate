"""A PROVA de quem desenha a vista 3D, num processo à parte (gui/vista3d/escolha_gl.py):

    python -m gui.vista3d.prova_gl placa|processador            (empacotado: ErosionRate.exe --opengl-test placa|processador)

Faz o que o programa faz ao abrir, com a mesma vista: os contextos divididos, a janela com o OpenGL dentro, os programas de desenho compilados e uma curva
desenhada. A janela é de verdade, porque um driver pode falhar só ao mostrar a imagem numa, e abre na borda da tela, quase toda fora dela, sem tomar o foco. A parede da curva tem
uma cor que nada mais na vista tem: os textos e os eixos pintam-se por outro caminho, e podem sair numa placa que não desenha a malha. O código de saída é
0 quando a imagem tem a parede e 1 quando não tem; se o driver derrubar o processo, é o código do sistema."""
from __future__ import annotations

import os
import sys
import time

LADO = 320
QUADROS, ESPERA_S = 2, 5.0                    # quantas imagens se mostram na janela, e até quando se espera por elas
PASSO = 4                                     # confere-se um ponto em cada PASSO, nas duas direções
COR = "#ff00ff"                               # a da parede: a luz escurece-a, e o verde continua a faltar
VERDE, OUTRAS = 40, 80                        # [0 a 255] o verde que um ponto da parede tem no máximo, e o vermelho e o azul que tem no mínimo
PARTE = 0.02                                  # da imagem que a parede ocupa, no mínimo: numa vista certa ocupa mais do dobro (0.058), e sem a malha, nada
SEM_JANELAS_DE_ERRO = 0x0001 | 0x0002 | 0x8000     # SEM_FAILCRITICALERRORS, SEM_NOGPFAULTERRORBOX, SEM_NOOPENFILEERRORBOX


def pintados(imagem) -> int:
    """Quantos dos pontos conferidos não têm a cor do canto: uma vista que não desenhou nada sai toda da cor do fundo."""
    return sum(imagem.pixel(x, y) != imagem.pixel(0, 0) for x in range(0, imagem.width(), PASSO) for y in range(0, imagem.height(), PASSO))


def da_parede(imagem) -> float:
    """Que parte dos pontos conferidos é da parede da curva."""
    pontos = [imagem.pixelColor(x, y) for x in range(0, imagem.width(), PASSO) for y in range(0, imagem.height(), PASSO)]
    return sum(c.green() <= VERDE and min(c.red(), c.blue()) >= OUTRAS for c in pontos) / max(1, len(pontos))


def desenhar(quem: str):
    """A imagem da vista (QImage), ou None se ela não tem OpenGL, e quantas vezes a janela a mostrou. Uma janela que não a mostra não reprova a placa: só
    faz a prova esperar o tempo todo."""
    from PyQt6.QtCore import Qt
    from PyQt6.QtWidgets import QApplication

    from core.dnv.caso import Caso
    from core.geometria.componente_3d import PAREDE, cena_componente
    from gui.vista3d import escolha_gl
    from gui.vista3d.vista3d import Vista3D
    from idiomas import PADRAO, Tradutor

    escolha_gl.aplicar(escolha_gl.Desenha(quem))
    app = QApplication(sys.argv[:1])
    vista = Vista3D(Tradutor(PADRAO))
    if vista.gl is None:
        return None, 0
    vista.setWindowFlags(Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowDoesNotAcceptFocus)
    vista.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
    # um ponto dentro da tela mais à direita, e o resto fora: o Windows não pinta uma janela que está toda fora, e a imagem dela nunca se mostraria
    tela = max((t.geometry() for t in app.screens()), key=lambda g: g.right())
    vista.setGeometry(tela.right(), tela.top(), LADO, LADO)
    vista.mostrar(cena_componente(Caso(componente="curva", d=0.1, r=1.5)), {PAREDE: COR})
    mostrados: list[None] = []
    vista.gl.frameSwapped.connect(lambda: mostrados.append(None))
    vista.show()
    limite = time.monotonic() + ESPERA_S
    while len(mostrados) < QUADROS and time.monotonic() < limite:
        vista.gl.update()
        app.processEvents()
        time.sleep(0.01)
    return vista.gl.grabFramebuffer(), len(mostrados)


def main(argumentos: list[str]) -> int:
    if sys.platform == "win32":
        import ctypes

        ctypes.windll.kernel32.SetErrorMode(SEM_JANELAS_DE_ERRO)          # se o driver a derrubar, a prova acaba calada: quem fala é o programa
    imagem, _ = desenhar(argumentos[0])
    return 0 if imagem is not None and da_parede(imagem) >= PARTE else 1


if __name__ == "__main__":
    # sem passar pelo fim do Qt e do Python: o que se quer saber é se a imagem saiu
    os._exit(main(sys.argv[1:]))
