"""English: the mouse, the keyboard and the standard views of the 3D view (gui/vista3d/)."""
from __future__ import annotations

TEXTOS: dict[str, str] = {
    "ui.des3d.ajuda": "Drag with the middle button to rotate about the point under the cursor ({mover} + drag moves, "
                      "{aproximar} + drag zooms); the left button also rotates. The wheel zooms, and the right button marks "
                      "the region to zoom into. Fit view shows the whole scene.",
    "ui.des3d.ajuda_malha": "Drag with the middle button to rotate about the point under the cursor ({mover} + drag moves, "
                            "{aproximar} + drag zooms); the left button also rotates. The wheel zooms, and the right button "
                            "marks the region to zoom into. Fit view goes back to the target.",
    "ui.v3d.menu": "3D view",
    "ui.v3d.isometrica": "Isometric",
    "ui.v3d.frente": "Front",
    "ui.v3d.tras": "Back",
    "ui.v3d.esquerda": "Left",
    "ui.v3d.direita": "Right",
    "ui.v3d.cima": "Top",
    "ui.v3d.baixo": "Bottom",
    "ui.v3d.inicial": "Starting view",
    "ui.v3d.anterior": "Previous view",
    "ui.v3d.seguinte": "Next view",
    "ui.v3d.ajustar": "Fit view",
    "ui.v3d.centro_do_modelo": "Rotation centre in the middle of the scene",
    "ui.v3d.dica.isometrica": "Isometric view (0)",
    "ui.v3d.dica.frente": "Front: X to the right, Z up (1)",
    "ui.v3d.dica.tras": "Back (9)",
    "ui.v3d.dica.esquerda": "Left (7)",
    "ui.v3d.dica.direita": "Right (3)",
    "ui.v3d.dica.cima": "Top: X to the right, Y up (8)",
    "ui.v3d.dica.baixo": "Bottom (2)",
    "ui.v3d.dica.inicial": "The whole scene, as it opened (H)",
    "ui.v3d.dica.anterior": "Previous view (4)",
    "ui.v3d.dica.seguinte": "Next view (6)",
    "ui.v3d.dica.ajustar": "The whole scene, from the current direction (F7)",
    "ui.v3d.dica.centro_do_modelo": "Clears the point marked with a click",
    "ui.v3d.esquema.ctrl_move": "Ctrl + drag moves, Shift + drag zooms",
    "ui.v3d.esquema.shift_move": "Shift + drag moves, Ctrl + drag zooms",
    "ui.v3d.giro_por_lugar": "The place of the cursor chooses the rotation axis",
    "ui.v3d.dica.giro_por_lugar": "Near the middle the rotation is free; by the sides, about the vertical axis of the screen; "
                                  "by the top and the bottom, about the horizontal one; elsewhere, about the axis that comes "
                                  "out of the screen.",
    "ui.v3d.ortografica": "Orthographic projection",
    "ui.v3d.dica.ortografica": "Orthographic projection: no perspective, parallel lines stay parallel",
    "ui.v3d.dica.mouse": "The mouse in the 3D view. Middle button: rotates about the point under the cursor. Left button: "
                         "rotates about the rotation centre; a click on the model marks it, and one off the model puts it "
                         "back in the middle of the scene. Right button: a drag marks the region to zoom into, and a click "
                         "opens the menu. Wheel: zooms in and out. Keyboard: arrows move, Ctrl + arrows rotate, 0 isometric, "
                         "1 front, 2 bottom, 3 right, 7 left, 8 top, 9 back, 4 and 6 previous and next view, F7 the whole "
                         "scene, H the starting view, . keeps the current view in key 0 and 5 undoes that. The axes in the "
                         "corner: a click on a tip turns that axis to face you, and one on the ball gives the isometric view.",
}
