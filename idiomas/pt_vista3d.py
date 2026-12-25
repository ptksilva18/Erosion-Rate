"""Português: o mouse, o teclado e as vistas padrão da vista 3D (gui/vista3d/)."""
from __future__ import annotations

TEXTOS: dict[str, str] = {
    "ui.des3d.ajuda": "Arraste com o botão do meio para girar em volta do ponto debaixo do cursor ({mover} + arrastar move, "
                      "{aproximar} + arrastar aproxima); o botão esquerdo também gira. A roda aproxima, e o botão direito "
                      "marca a região a aproximar. Ajustar à vista mostra a cena inteira.",
    "ui.des3d.ajuda_malha": "Arraste com o botão do meio para girar em volta do ponto debaixo do cursor ({mover} + arrastar "
                            "move, {aproximar} + arrastar aproxima); o botão esquerdo também gira. A roda aproxima, e o botão "
                            "direito marca a região a aproximar. Ajustar à vista volta ao alvo.",
    "ui.v3d.menu": "Vista 3D",
    "ui.v3d.isometrica": "Isométrica",
    "ui.v3d.frente": "Frente",
    "ui.v3d.tras": "Trás",
    "ui.v3d.esquerda": "Esquerda",
    "ui.v3d.direita": "Direita",
    "ui.v3d.cima": "Cima",
    "ui.v3d.baixo": "Baixo",
    "ui.v3d.inicial": "Vista do começo",
    "ui.v3d.anterior": "Vista anterior",
    "ui.v3d.seguinte": "Vista seguinte",
    "ui.v3d.ajustar": "Ajustar à vista",
    "ui.v3d.centro_do_modelo": "Centro de giro no meio da cena",
    "ui.v3d.dica.isometrica": "Vista isométrica (0)",
    "ui.v3d.dica.frente": "De frente: X para a direita, Z para cima (1)",
    "ui.v3d.dica.tras": "De trás (9)",
    "ui.v3d.dica.esquerda": "Da esquerda (7)",
    "ui.v3d.dica.direita": "Da direita (3)",
    "ui.v3d.dica.cima": "De cima: X para a direita, Y para cima (8)",
    "ui.v3d.dica.baixo": "De baixo (2)",
    "ui.v3d.dica.inicial": "A cena inteira, como ela abriu (H)",
    "ui.v3d.dica.anterior": "Vista anterior (4)",
    "ui.v3d.dica.seguinte": "Vista seguinte (6)",
    "ui.v3d.dica.ajustar": "A cena inteira, da direção em que se está a olhar (F7)",
    "ui.v3d.dica.centro_do_modelo": "Desfaz o ponto marcado com um clique",
    "ui.v3d.esquema.ctrl_move": "Ctrl + arrastar move, Shift + arrastar aproxima",
    "ui.v3d.esquema.shift_move": "Shift + arrastar move, Ctrl + arrastar aproxima",
    "ui.v3d.giro_por_lugar": "O lugar do cursor escolhe o eixo de giro",
    "ui.v3d.dica.giro_por_lugar": "Perto do meio, o giro é livre; junto dos lados, em volta do eixo vertical da tela; junto "
                                  "do alto e de baixo, em volta do horizontal; no resto, em volta do eixo que sai da tela.",
    "ui.v3d.ortografica": "Projeção ortográfica",
    "ui.v3d.dica.ortografica": "Projeção ortográfica: sem perspectiva, as paralelas ficam paralelas",
    "ui.v3d.dica.mouse": "O mouse na vista 3D. Botão do meio: gira em volta do ponto debaixo do cursor. Botão esquerdo: gira "
                         "em volta do centro de giro; um clique no modelo marca-o, e um fora do modelo devolve-o ao meio da "
                         "cena. Botão direito: arrastar marca a região a aproximar, e um clique abre o menu. Roda: aproxima e "
                         "afasta. Teclado: setas movem, Ctrl + setas giram, 0 isométrica, 1 frente, 2 baixo, 3 direita, 7 "
                         "esquerda, 8 cima, 9 trás, 4 e 6 vista anterior e seguinte, F7 a cena inteira, H a vista do começo, "
                         ". guarda a vista de agora na tecla 0 e 5 desfaz isso. Os eixos no canto: um clique numa ponta põe "
                         "aquele eixo de frente, e um na bola, a isométrica.",
}
