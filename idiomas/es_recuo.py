"""Textos em espanhol da parede que recua com a erosão do CFD. As mesmas chaves e os mesmos campos de pt_recuo.py."""

TEXTOS: dict[str, str] = {
    # ---- a página Pared que retrocede ----
    "ui.cfd.passo.recuar_parede": "retroceder la pared y mover la malla",
    # ---- os desenhos ----
    "des.cfd.mais_fundo": "Más profundo",
    "des.cfd.fundo_ali": "{valor} mm",
    "des.leg.cfd.profundidade": "Profundidad",
    "des.leg.cfd.profundidade_minima": "Menor profundidad en todas las etapas",
    "des.leg.cfd.profundidade_maxima": "Mayor profundidad en todas las etapas",
    "des.leg.cfd.recuo_tempo": "Tiempo",
    "des.leg.cfd.recuo_ali": "Profundidad en el lugar que acaba más profundo",
    "des.leg.cfd.recuo_maior": "Mayor profundidad de la pared",
    "des.leg.cfd.recuo_espessura": "Espesor de la pared",
    "des3d.nota.cfd_recuo": "La pared tiene la forma gastada, a la escala del dibujo. El color es la profundidad que el cálculo da a cada lugar, con la "
                            "misma escala en todas las etapas; en una malla gruesa para la cavidad, la forma muestra un poco menos que ella. El punto marca "
                            "el lugar que acaba más profundo.",
    "des.nota.cfd_recuo_ao_longo": "El corte pasa por el lugar que acaba más profundo, en el plano del flujo y de la perpendicular a la pared. El fluido está abajo y va "
                                   "hacia la derecha.",
    "des.nota.cfd_recuo_atraves": "El corte pasa por el lugar que acaba más profundo, de través al flujo, visto desde aguas arriba. El fluido está abajo.",
    "des.nota.cfd_recuo_de_frente": "El corte pasa por el lugar que acaba más profundo, que está de frente al flujo. El fluido está abajo.",
    "des.nota.cfd_recuo_onde": "La línea negra es la pared de proyecto, y la roja, la gastada, a la misma escala en las dos direcciones.",
    "des.nota.cfd_recuo_de_fora": "La línea fina al otro lado del metal es la cara externa del tubo, con el espesor indicado.",
    # ---- os avisos ----
    "aviso.cfd.recuo_uma_etapa": "El cálculo de la pared que retrocede tiene una sola etapa: gasta la pared con la tasa de la forma de proyecto y no dice si la cavidad "
                                 "cambia esa tasa. Pida más etapas.",
    "aviso.cfd.recuo_etapas": "La tasa cambia mucho de una etapa a otra: con etapas más cortas, la profundidad final cambiaría cerca de {erro} %, más que el {maximo} % que "
                              "el programa acepta sin avisar. Pida más etapas o un retroceso menor en cada una.",
    "aviso.cfd.recuo_nao_convergiu": "El flujo no convergió en la(s) etapa(s) {etapas} de la pared que retrocede: de ahí en adelante, la cavidad vale tanto como él.",
    "aviso.cfd.recuo_nao_assentou": "El pico de la erosión no se asentó en la(s) etapa(s) {etapas} de la pared que retrocede: de ahí en adelante, la cavidad tiene más del "
                                    "azar de las partículas. Aumente el máximo de rondas, en la página Arena.",
    "aviso.cfd.recuo_cova_rasa": "La malla es gruesa para la cavidad: solo muestra el {parte} % de la mayor profundidad, y las otras etapas calcularon el flujo "
                                  "en una cavidad menos profunda que la del cálculo. Disminuya el tamaño de las celdas del objetivo, en la página Malla.",
    # ---- os erros ----
    "erro.cfd.parede_dobrada": "La pared gastada se dobla sobre sí misma: la cavidad es más estrecha de lo que la malla puede seguir. Disminuya el tamaño de las celdas del "
                               "objetivo o el retroceso de cada etapa.",
    "erro.cfd.recuo_sem_areia": "El análisis de base no tiene caudal de arena, y sin él la pared no retrocede nunca. Indique la arena en el análisis de erosión.",
    "erro.cfd.recuo_sem_erosao": "La primera etapa de la pared que retrocede es la erosión de este análisis con las entradas de ahora, y no está calculada, o las partículas "
                                 "no quitaron pared. Calcúlela antes, en la página Erosión.",
}
