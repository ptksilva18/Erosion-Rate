"""Español: la vista 3D de los componentes del análisis de erosión (core/geometria/componente_3d.py)."""
from __future__ import annotations

TEXTOS: dict[str, str] = {
    "ui.des.componente.cotado": "Dibujo acotado",
    "ui.des.componente.vista3d": "Vista 3D",
    "ui.des.titulo_componente_3d": "{componente} — vista 3D",
    "des3d.componente.impacto": "impacto, α = {alfa}°",
    "des3d.componente.gaiola": "jaula",
    "des3d.componente.corpo": "cuerpo",
    "des3d.nota.componente": "Rojo: donde el cálculo da la pérdida. La pared del lado de quien mira no aparece. Las medidas del análisis "
                             "están a escala; la longitud de los tramos rectos es esquemática.",
    "des3d.nota.componente_te": "El ramal tiene el diámetro del tronco, y la longitud de la pierna ciega es esquemática.",
    "des3d.nota.componente_cordao": "El análisis no tiene la altura del cordón: la del dibujo es esquemática.",
    "des3d.nota.componente_sonda": "El tamaño del elemento de la sonda es esquemático; el ángulo de su cara es el del análisis.",
    "des3d.nota.componente_choke": "La jaula aparece cerrada: sus ventanas no entran en el cálculo de la galería.",
    "ui.des3d.ajuda_componente": "Arrastre para girar; Ctrl + arrastrar, o arrastrar con el botón central, para mover; la rueda acerca y "
                                 "aleja. Ajustar a la vista vuelve al componente entero.",
}
