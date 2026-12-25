"""Textos em espanhol da parede que recua com a erosão do CFD. As mesmas chaves e os mesmos campos de pt_recuo.py."""

TEXTOS: dict[str, str] = {
    # ---- a página Pared que retrocede ----
    "ui.cfd.aba.recuo": "Pared que retrocede",
    "ui.cfd.recuo.grupo.entradas": "La pared que retrocede con la erosión",
    "ui.cfd.recuo.ligado": "Forma de la pared:",
    "ui.cfd.recuo.ligado_marca": "retrocede con la erosión",
    "ui.cfd.recuo.desligado": "la de proyecto, siempre",
    "ui.cfd.recuo.nota_ligado": "La erosión de la página Erosión es la de la pared de proyecto, y la vida que sale de ella supone que la tasa no cambia. Aquí la pared "
                                "retrocede lo que la arena le quita, y el flujo y la erosión se calculan de nuevo en la forma gastada, etapa por etapa.",
    "ui.cfd.recuo.horizonte": "Calcular hasta:",
    "ui.cfd.recuo.por": "Tamaño de las etapas:",
    "ui.cfd.recuo.por.numero": "Por su número, todas iguales",
    "ui.cfd.recuo.por.passo": "Por el mayor retroceso en cada una",
    "ui.cfd.recuo.etapas": "Número de etapas:",
    "ui.cfd.recuo.passo": "Mayor retroceso en cada etapa:",
    "ui.cfd.recuo.unidade_passo": "alturas de la 1.ª celda",
    "ui.cfd.recuo.maximo": "Máximo de etapas:",
    "ui.cfd.recuo.espessura": "Espesor de la pared del tubo:",
    "ui.cfd.recuo.sem_espessura": "no indicado",
    "ui.cfd.recuo.nota_entradas": "El tiempo se cuenta con el caudal de arena del análisis de base, siempre el mismo. La primera etapa es el propio análisis; cada una "
                                  "de las otras es una simulación entera del flujo y de la arena, guardada en una carpeta al lado de la suya. Con etapas más "
                                  "cortas se sigue mejor la cavidad: el programa dice cuánto cambia todavía la profundidad con ellas. Con el espesor indicado, "
                                  "el cálculo acaba cuando la pared se perfora. No se mira la resistencia del tubo: con presión, una pared fina puede romperse "
                                  "antes de perforarse, y eso se comprueba aparte.",
    "ui.cfd.recuo.grupo.conta": "Cálculo de este análisis",
    "ui.cfd.recuo.recuar": "Calcular la pared que retrocede",
    "ui.cfd.recuo.nota": "El cálculo corre en segundo plano: se puede cerrar esta ventana y seguir trabajando. Parar guarda las etapas ya acabadas. La pared gastada y "
                         "los cortes de la cavidad están en la pestaña Modelo, y los dos gráficos, en la pestaña Gráficos.",
    "ui.cfd.recuo.sem_conta": "Calcule el análisis para ver en qué estado está el cálculo de la pared que retrocede.",
    "ui.cfd.recuo.sem_erosao": "La primera etapa es la erosión de este análisis. Calcúlela antes, en la página Erosión.",
    "ui.cfd.recuo.nao_calculada": "todavía no se ha calculado",
    "ui.cfd.recuo.calculando": "calculándose ahora",
    "ui.cfd.recuo.de_outras": "calculada el {quando} con otras entradas o con otra erosión: calcúlela de nuevo para usar las de ahora",
    "ui.cfd.recuo.fim.horizonte": "llegó a los {tempo} años pedidos, en {n} etapa(s), el {quando}",
    "ui.cfd.recuo.fim.perfurou": "la pared se perfora a los {tempo} años, en {n} etapa(s), el {quando}",
    "ui.cfd.recuo.fim.atravessou": "una pieza dentro del flujo queda gastada de un lado al otro a los {tempo} años, en {n} etapa(s), el {quando}",
    "ui.cfd.recuo.fim.limite": "llegó al máximo de {n} etapa(s), a los {tempo} años, el {quando}. Para ir más lejos, aumente el máximo o el retroceso de cada una",
    "ui.cfd.recuo.fim.malha": "la malla no sigue a la pared más allá de los {tempo} años, con {n} etapa(s) acabadas, el {quando}. {motivo}",
    "ui.cfd.recuo.fim.parou": "se paró a los {tempo} años, con {n} etapa(s) acabadas, el {quando}. Continuar parte de ahí",
    "ui.cfd.recuo.fim.interrompido": "interrumpida después de {n} etapa(s) acabadas, a los {tempo} años, el {quando}. Continuar parte de ahí",
    "ui.cfd.recuo.na_etapa": "etapa {k}: de los {inicio} años en adelante, de {horizonte}",
    "ui.cfd.recuo.barra_etapa": "etapa {k}",
    "ui.cfd.recuo.col.etapa": "Etapa",
    "ui.cfd.recuo.col.de": "De [años]",
    "ui.cfd.recuo.col.ate": "Hasta [años]",
    "ui.cfd.recuo.col.taxa": "Tasa mayor [mm/año]",
    "ui.cfd.recuo.col.erro": "Su error [%]",
    "ui.cfd.recuo.col.fundo": "Profundidad al final [mm]",
    "ui.cfd.recuo.col.onde": "Dónde",
    "ui.cfd.recuo.col.situacao": "Estado",
    "ui.cfd.recuo.a_s": "s = {s} m, a {volta}°",
    "ui.cfd.recuo.na_cega": "en la pierna ciega, a {volta}°",
    "ui.cfd.recuo.assentou": "entera",
    "ui.cfd.recuo.nao_convergiu": "el flujo no convergió",
    "ui.cfd.recuo.nao_assentou": "el pico no se asentó",
    "ui.cfd.recuo.apagar_titulo": "Pared que retrocede ya calculada",
    "ui.cfd.recuo.apagar_texto": "{nome} ya tiene un cálculo de la pared que retrocede en el disco: {resumo}. Con esto deja de valer. ¿Continuar? Para guardar los dos, "
                                 "duplique el análisis antes.",
    "ui.cfd.passo.recuar_parede": "retroceder la pared y mover la malla",
    # ---- no disco ----
    "ui.cfd.sec.recuo": "Pared que retrocede con la erosión",
    "ui.cfd.sec.recuo_etapas": "Etapas de la pared que retrocede",
    "ui.cfd.disco.situacao_recuo": "Pared que retrocede",
    "ui.cfd.recuo.num.tempo": "Tiempo calculado [años]",
    "ui.cfd.recuo.num.vida_com": "Vida de la pared, al retroceder [años]",
    "ui.cfd.recuo.num.fundo": "Mayor profundidad al final [mm]",
    "ui.cfd.recuo.num.onde": "Lugar más profundo",
    "ui.cfd.recuo.num.furo": "Lugar que se perfora",
    "ui.cfd.recuo.num.fundo_no_furo": "Profundidad en él [mm]",
    "ui.cfd.recuo.num.espessura": "Espesor indicado [mm]",
    "ui.cfd.recuo.num.taxa_sem": "Sin el retroceso: mayor tasa, en la pared de proyecto [mm/año]",
    "ui.cfd.recuo.num.perda_sem": "Sin el retroceso: pérdida en el mismo tiempo [mm]",
    "ui.cfd.recuo.num.vida_sem": "Sin el retroceso: vida de la pared [años]",
    "ui.cfd.recuo.num.taxa_empirica": "Modelo empírico, en el objetivo: tasa [mm/año]",
    "ui.cfd.recuo.num.erro_etapas": "Cuánto cambiaría la profundidad con etapas más cortas [%]",
    "ui.cfd.recuo.num.na_malha": "Cuánto de la mayor profundidad muestra la malla [%]",
    "ui.cfd.recuo.num.etapa_taxa": "Etapa {n}, de los {de} a los {ate} años: mayor tasa [mm/año]",
    "ui.cfd.recuo.num.etapa_fundo": "Etapa {n}, a los {ate} años: mayor profundidad [mm]",
    # ---- os gráficos ----
    "ui.graf.tipo.cfd_recuo_no_tempo": "Pared que retrocede: profundidad en el tiempo",
    "ui.graf.tipo.cfd_recuo_ao_longo": "Pared que retrocede: a lo largo del tubo",
    "ui.graf.cfd.sem_recuo": "Este análisis no tiene un cálculo de la pared que retrocede con las entradas de ahora. Se hace en la página Pared que retrocede de su "
                             "ventana.",
    "ui.graf.cfd.recuo_eixo": "Profundidad [mm]",
    "ui.graf.cfd.recuo_maior": "Mayor de la pared, al retroceder",
    "ui.graf.cfd.recuo_ali": "En el lugar que acaba más profundo",
    "ui.graf.cfd.recuo_sem": "Sin el retroceso: la tasa de la pared de proyecto",
    "ui.graf.cfd.recuo_empirico": "Modelo empírico, en el objetivo",
    "ui.graf.cfd.recuo_empirico_longe": "Modelo empírico, en el objetivo: {valor} mm/año, por encima de este gráfico",
    "ui.graf.cfd.recuo_espessura": "Espesor de la pared",
    "ui.graf.cfd.recuo_espessura_longe": "Espesor de la pared: {valor} mm, por encima de este gráfico",
    "ui.graf.cfd.recuo_no_tempo_texto": "A los {tempo} años, la pared está {fundo} mm más profunda en el peor lugar ({onde}).",
    "ui.graf.cfd.recuo_sem_texto": "Con la tasa de la pared de proyecto todo el tiempo, {taxa} mm/año, serían {perda} mm.",
    "ui.graf.cfd.recuo_vidas": "La pared se perfora a los {com} años. Sin el retroceso, el cálculo daría {sem} años.",
    "ui.graf.cfd.recuo_vida_sem": "Sin el retroceso, la pared se perforaría a los {sem} años.",
    "ui.graf.cfd.recuo_aos": "{tempo} años",
    "ui.graf.cfd.recuo_ao_longo_texto": "La mayor profundidad alrededor del tubo, a cada distancia de la entrada, al final de las etapas. La franja clara es el objetivo.",
    "ui.graf.cfd.recuo_curvas": "En el gráfico están {n} de las {total} etapas, con la última.",
    "ui.graf.cfd.recuo_fora": "El lugar más profundo está fuera de la línea de centro y no aparece aquí: {onde}, con {fundo} mm.",
    # ---- os desenhos ----
    "ui.des.cfd.parede_gasta": "Pared que retrocede: profundidad en 3D",
    "ui.des.cfd.cova_ao_longo": "Pared que retrocede: la cavidad, a lo largo del flujo",
    "ui.des.cfd.cova_atraves": "Pared que retrocede: la cavidad, de través",
    "ui.des.titulo_cfd.parede_gasta": "La pared gastada en 3D, con el color de la profundidad. Objetivo: {alvo}",
    "ui.des.titulo_cfd.cova_ao_longo": "La cavidad cortada a lo largo del flujo, en el lugar más profundo. Objetivo: {alvo}",
    "ui.des.titulo_cfd.cova_atraves": "La cavidad cortada de través, en el lugar más profundo. Objetivo: {alvo}",
    "ui.des.cfd.etapa": "Final de la etapa {k} de {n}: {tempo} años",
    "ui.des.cfd.etapa_zero": "Pared de proyecto, antes de la primera etapa",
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
    # ---- o relatório ----
    "ui.rel.fig.parede_gasta": "La pared gastada a los {tempo} años",
    "ui.rel.fig.sem_parede_gasta": "Faltan los dibujos de la pared gastada.",
    "ui.rel.limite.geometria_recua": "La pared solo cambia de forma en el cálculo de la pared que retrocede. Allí, dentro de cada etapa, la tasa de cada lugar es la de su "
                                     "comienzo. Los otros números de este informe son los de la pared de proyecto.",
    # ---- o painel Mensajes ----
    "ui.log.cfd.recuando": "Pared que retrocede de {nome}: comenzó el cálculo, hasta {horizonte} años, en {processos} proceso(s), en {pasta}. Las otras etapas quedan en "
                           "carpetas al lado de esta.",
    "ui.log.cfd.recuo_etapa": "Pared que retrocede de {nome}: etapa {k}, de los {inicio} años en adelante.",
    "ui.log.cfd.recuado": "Pared que retrocede de {nome}: {fim}. Mayor profundidad: {fundo} mm.",
    "ui.log.cfd.recuado_sem": "Pared que retrocede de {nome}: {fim}.",
    "ui.log.cfd.recuo_falhou": "Pared que retrocede de {nome}: el cálculo falló. {motivo}",
    "ui.log.cfd.recuo_parado": "Pared que retrocede de {nome}: el cálculo se paró antes de acabar la primera etapa.",
}
