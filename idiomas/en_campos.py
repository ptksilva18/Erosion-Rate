"""English: the colours of the CFD fields on the Model tab (gui/desenhos/comandos_cores.py, gui/dialogs/faixa_cores.py)."""
from __future__ import annotations

TEXTOS: dict[str, str] = {
    "ui.cores.botao": "Colours",
    "ui.cores.dica": "The colours of the field: smooth or one per cell, the palette, the number of colours, the mesh lines, the scale and the range "
                     "of values",
    "ui.cores.menu": "Colours of the CFD fields",
    "ui.cores.suave": "Smooth values",
    "ui.cores.por_celula": "One colour per cell",
    "ui.cores.paleta": "Palette",
    "ui.cores.paleta.azul_vermelho": "Blue to red",
    "ui.cores.paleta.viridis": "Purple to yellow (readable in black and white)",
    "ui.cores.paleta.azul_branco_vermelho": "Blue, white, red",
    "ui.cores.paleta.cinza": "Grey",
    "ui.cores.numero": "Number of colours",
    "ui.cores.continua": "Continuous",
    "ui.cores.linhas": "Mesh lines",
    "ui.cores.logaritmica": "Logarithmic scale",
    "ui.cores.faixa": "Range of values…",
    "ui.cores.automatica": "Range of the drawing",
    "ui.cores.janela.titulo": "Colour range",
    "ui.cores.janela.minimo": "Minimum",
    "ui.cores.janela.maximo": "Maximum",
    "ui.cores.janela.minimo_do_desenho": "The lowest in the drawing is {valor}",
    "ui.cores.janela.maximo_do_desenho": "The highest in the drawing is {valor}",
    "ui.cores.janela.nota": "Without the mark, the one of the drawing is used. A value outside the range has the colour of the nearest end. The "
                            "choice belongs to this drawing and is saved with the analysis; it changes no calculation.",
    "ui.cores.janela.ordem": "The maximum must be higher than the minimum.",
    "ui.cores.janela.logaritmica_positiva": "On the logarithmic scale both values must be higher than zero.",
    "des.nota.cfd_suave": "The colours go from one cell to the next with no step: the middle of each cell has the value computed in it, and each "
                          "corner, the average of the cells that meet there.",
    "des.nota.cfd_suave_parede": "The colours go from one cell to the next with no step: the middle of each cell has the value computed in it, each "
                                 "corner, the average of the cells that meet there, and at the wall the velocity is zero.",
    "des.nota.cfd_suave_cortadas": "In the cells that the plane cuts away from the centre, the colour is that of the place where it passes, between "
                                   "the value computed at the centre of the cell and, at each corner of it, the average of the cells that meet there.",
    "des.nota.cfd_por_celula": "Each cell has a single colour, that of the value computed in it.",
    "des.nota.cfd_faixa_pedida": "The colour range is the one you chose: a value outside it has the colour of the nearest end.",
    "des.nota.cfd_log": "The colour scale is logarithmic; a value equal to or lower than zero has the first colour.",
    "des.nota.cfd_sem_log": "The logarithmic scale needs values higher than zero, and this field has none: the scale is linear.",
}
