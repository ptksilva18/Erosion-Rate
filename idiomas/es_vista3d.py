"""Español: el ratón, el teclado y las vistas estándar de la vista 3D (gui/vista3d/)."""
from __future__ import annotations

TEXTOS: dict[str, str] = {
    "ui.des3d.ajuda": "Arrastre con el botón central para girar alrededor del punto bajo el cursor ({mover} + arrastrar "
                      "mueve, {aproximar} + arrastrar acerca); el botón izquierdo también gira. La rueda acerca, y el botón "
                      "derecho marca la región que se quiere acercar. Ajustar a la vista muestra la escena entera.",
    "ui.des3d.ajuda_malha": "Arrastre con el botón central para girar alrededor del punto bajo el cursor ({mover} + arrastrar "
                            "mueve, {aproximar} + arrastrar acerca); el botón izquierdo también gira. La rueda acerca, y el "
                            "botón derecho marca la región que se quiere acercar. Ajustar a la vista vuelve al objetivo.",
    "ui.v3d.menu": "Vista 3D",
    "ui.v3d.isometrica": "Isométrica",
    "ui.v3d.frente": "Frente",
    "ui.v3d.tras": "Atrás",
    "ui.v3d.esquerda": "Izquierda",
    "ui.v3d.direita": "Derecha",
    "ui.v3d.cima": "Arriba",
    "ui.v3d.baixo": "Abajo",
    "ui.v3d.inicial": "Vista inicial",
    "ui.v3d.anterior": "Vista anterior",
    "ui.v3d.seguinte": "Vista siguiente",
    "ui.v3d.ajustar": "Ajustar a la vista",
    "ui.v3d.centro_do_modelo": "Centro de giro en el medio de la escena",
    "ui.v3d.dica.isometrica": "Vista isométrica (0)",
    "ui.v3d.dica.frente": "De frente: X a la derecha, Z hacia arriba (1)",
    "ui.v3d.dica.tras": "Desde atrás (9)",
    "ui.v3d.dica.esquerda": "Desde la izquierda (7)",
    "ui.v3d.dica.direita": "Desde la derecha (3)",
    "ui.v3d.dica.cima": "Desde arriba: X a la derecha, Y hacia arriba (8)",
    "ui.v3d.dica.baixo": "Desde abajo (2)",
    "ui.v3d.dica.inicial": "La escena entera, como se abrió (H)",
    "ui.v3d.dica.anterior": "Vista anterior (4)",
    "ui.v3d.dica.seguinte": "Vista siguiente (6)",
    "ui.v3d.dica.ajustar": "La escena entera, desde la dirección actual (F7)",
    "ui.v3d.dica.centro_do_modelo": "Quita el punto marcado con un clic",
    "ui.v3d.esquema.ctrl_move": "Ctrl + arrastrar mueve, Shift + arrastrar acerca",
    "ui.v3d.esquema.shift_move": "Shift + arrastrar mueve, Ctrl + arrastrar acerca",
    "ui.v3d.giro_por_lugar": "El lugar del cursor elige el eje de giro",
    "ui.v3d.dica.giro_por_lugar": "Cerca del centro, el giro es libre; junto a los lados, alrededor del eje vertical de la "
                                  "pantalla; junto al borde de arriba y al de abajo, alrededor del horizontal; en el resto, "
                                  "alrededor del eje que sale de la pantalla.",
    "ui.v3d.ortografica": "Proyección ortográfica",
    "ui.v3d.dica.ortografica": "Proyección ortográfica: sin perspectiva, las paralelas siguen paralelas",
    "ui.v3d.dica.mouse": "El ratón en la vista 3D. Botón central: gira alrededor del punto bajo el cursor. Botón izquierdo: "
                         "gira alrededor del centro de giro; un clic en el modelo lo marca, y uno fuera del modelo lo "
                         "devuelve al medio de la escena. Botón derecho: arrastrar marca la región que se quiere acercar, y "
                         "un clic abre el menú. Rueda: acerca y aleja. Teclado: las flechas mueven, Ctrl + flechas giran, 0 "
                         "isométrica, 1 frente, 2 abajo, 3 derecha, 7 izquierda, 8 arriba, 9 atrás, 4 y 6 vista anterior y "
                         "siguiente, F7 la escena entera, H la vista inicial, . guarda la vista actual en la tecla 0 y 5 lo "
                         "deshace. Los ejes de la esquina: un clic en una punta pone ese eje de frente, y uno en la bola, la "
                         "isométrica.",
}
