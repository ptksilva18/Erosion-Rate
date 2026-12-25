"""Português: a vista 3D dos componentes da análise de erosão (core/geometria/componente_3d.py)."""
from __future__ import annotations

TEXTOS: dict[str, str] = {
    "ui.des.componente.cotado": "Desenho cotado",
    "ui.des.componente.vista3d": "Vista 3D",
    "ui.des.titulo_componente_3d": "{componente} — vista 3D",
    "des3d.componente.impacto": "impacto, α = {alfa}°",
    "des3d.componente.gaiola": "gaiola",
    "des3d.componente.corpo": "corpo",
    "des3d.nota.componente": "Vermelho: onde a conta dá a perda. A parede do lado de quem olha não aparece. As medidas da análise estão em "
                             "escala; o comprimento dos trechos retos é esquemático.",
    "des3d.nota.componente_te": "O ramal tem o diâmetro do tronco, e o comprimento da perna cega é esquemático.",
    "des3d.nota.componente_cordao": "A análise não tem a altura do cordão: a do desenho é esquemática.",
    "des3d.nota.componente_sonda": "O tamanho do elemento da sonda é esquemático; o ângulo da face dele é o da análise.",
    "des3d.nota.componente_choke": "A gaiola aparece fechada: as janelas dela não entram na conta da galeria.",
    "ui.des3d.ajuda_componente": "Arraste para girar; Ctrl + arrastar, ou arrastar com o botão do meio, para mover; a roda aproxima e "
                                 "afasta. Ajustar à vista volta ao componente inteiro.",
}
