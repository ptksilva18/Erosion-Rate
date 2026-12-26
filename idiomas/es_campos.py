"""Español: los colores de los campos del CFD en la pestaña Model (gui/desenhos/comandos_cores.py, gui/dialogs/faixa_cores.py)."""
from __future__ import annotations

TEXTOS: dict[str, str] = {
    "ui.cores.botao": "Colores",
    "ui.cores.dica": "Los colores del campo: suaves o uno por celda, la paleta, el número de colores, las líneas de la malla, la escala y el rango "
                     "de valores",
    "ui.cores.menu": "Colores de los campos del CFD",
    "ui.cores.suave": "Valores suaves",
    "ui.cores.por_celula": "Un color por celda",
    "ui.cores.paleta": "Paleta",
    "ui.cores.paleta.azul_vermelho": "Azul a rojo",
    "ui.cores.paleta.viridis": "Morado a amarillo (se lee en blanco y negro)",
    "ui.cores.paleta.azul_branco_vermelho": "Azul, blanco, rojo",
    "ui.cores.paleta.cinza": "Gris",
    "ui.cores.numero": "Número de colores",
    "ui.cores.continua": "Continuo",
    "ui.cores.linhas": "Líneas de la malla",
    "ui.cores.logaritmica": "Escala logarítmica",
    "ui.cores.faixa": "Rango de valores…",
    "ui.cores.automatica": "Rango del dibujo",
    "ui.cores.janela.titulo": "Rango de colores",
    "ui.cores.janela.minimo": "Mínimo",
    "ui.cores.janela.maximo": "Máximo",
    "ui.cores.janela.minimo_do_desenho": "El menor del dibujo es {valor}",
    "ui.cores.janela.maximo_do_desenho": "El mayor del dibujo es {valor}",
    "ui.cores.janela.nota": "Sin la marca, vale el del dibujo. Un valor fuera del rango lleva el color del extremo más cercano. La elección es de "
                            "este dibujo y se guarda con el análisis; no cambia ningún cálculo.",
    "ui.cores.janela.ordem": "El máximo tiene que ser mayor que el mínimo.",
    "ui.cores.janela.logaritmica_positiva": "En la escala logarítmica los dos valores tienen que ser mayores que cero.",
    "des.nota.cfd_suave": "Los colores pasan de una celda a otra sin escalón: en el medio de cada una está el valor calculado en ella, y en cada "
                          "esquina, la media de las que se encuentran allí.",
    "des.nota.cfd_suave_parede": "Los colores pasan de una celda a otra sin escalón: en el medio de cada una está el valor calculado en ella, en "
                                 "cada esquina, la media de las que se encuentran allí, y en la pared la velocidad es cero.",
    "des.nota.cfd_suave_cortadas": "En las celdas que el plano corta fuera del centro, el color es el del lugar por donde pasa, entre el valor "
                                   "calculado en el centro de la celda y la media, en cada esquina de ella, de las que se encuentran allí.",
    "des.nota.cfd_por_celula": "Cada celda tiene un solo color, el del valor calculado en ella.",
    "des.nota.cfd_faixa_pedida": "El rango de colores es el que eligió usted: un valor fuera de él lleva el color del extremo más cercano.",
    "des.nota.cfd_log": "La escala de colores es logarítmica; un valor igual o menor que cero lleva el primer color.",
    "des.nota.cfd_sem_log": "La escala logarítmica necesita valores mayores que cero, y este campo no tiene ninguno: la escala es lineal.",
}
