"""English: the 3D view of the components of the erosion analysis (core/geometria/componente_3d.py)."""
from __future__ import annotations

TEXTOS: dict[str, str] = {
    "ui.des.componente.cotado": "Dimensioned drawing",
    "ui.des.componente.vista3d": "3D view",
    "ui.des.titulo_componente_3d": "{componente} — 3D view",
    "des3d.componente.impacto": "impact, α = {alfa}°",
    "des3d.componente.gaiola": "cage",
    "des3d.componente.corpo": "body",
    "des3d.nota.componente": "Red: where the calculation gives the wall loss. The wall on the side of the viewer is not shown. The "
                             "dimensions of the analysis are to scale; the length of the straight pipe is schematic.",
    "des3d.nota.componente_te": "The branch has the diameter of the run, and the length of the blind leg is schematic.",
    "des3d.nota.componente_cordao": "The analysis does not have the height of the weld bead: the one drawn is schematic.",
    "des3d.nota.componente_sonda": "The size of the probe element is schematic; the angle of its face is the one of the analysis.",
    "des3d.nota.componente_choke": "The cage is shown closed: its windows are not part of the gallery calculation.",
    "ui.des3d.ajuda_componente": "Drag to rotate; Ctrl + drag, or drag with the middle button, to move; the wheel zooms in and out. Fit "
                                 "view returns to the whole component.",
}
