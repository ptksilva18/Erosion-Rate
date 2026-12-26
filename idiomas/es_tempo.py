"""Textos en español del flujo en el tiempo del CFD (core/cfd/caso_tempo.py, execucao/simular_tempo.py, gui/dialogs/cfd_tempo.py,
gui/tipos/tempo_cfd.py, gui/graficos/tempo_cfd.py, gui/desenhos/vista_instantes.py). Las mismas claves y los mismos campos de pt_tempo.py y
en_tempo.py; idiomas/__init__.py une esta tabla a la de es.py."""

TEXTOS: dict[str, str] = {
    # ---- a página No tempo ----
    "ui.cfd.aba.tempo": "En el tiempo",
    "ui.cfd.tempo.grupo.entradas": "Flujo en el tiempo",
    "ui.cfd.tempo.ligado": "Flujo de la arena:",
    "ui.cfd.tempo.ligado_marca": "cambia en el tiempo",
    "ui.cfd.tempo.nota_ligado": "Sin la marca, la arena anda en el flujo permanente de la página Simular. Con ella, el programa sigue desde ese permanente, "
                                "ahora en el tiempo, y la arena anda en el flujo que cambia. Sirve cuando oscila por sí solo, como en una te con la "
                                "pierna ciega corta: ahí el permanente no representa ningún instante, ni la media de ellos.",
    "ui.cfd.tempo.courant": "Mayor número de Courant:",
    "ui.cfd.tempo.voltas": "Vueltas en cada paso:",
    "ui.cfd.tempo.descarte": "Comienzo que nunca cuenta:",
    "ui.cfd.tempo.janela": "Ventana en la que anda la arena:",
    "ui.cfd.tempo.quadro": "Grabar el flujo cada:",
    "ui.cfd.tempo.erro_pct": "Error de las medias, hasta:",
    "ui.cfd.tempo.duracao": "Avanzar, como máximo:",
    "ui.cfd.tempo.nota_entradas": "El tiempo se mide en D/U: lo que tarda el fluido en andar un diámetro del tubo. La simulación termina cuando la media de la "
                                  "caída de presión y la de la tensión en el objetivo se conocen con el error pedido y, después del comienzo, ya pasó una "
                                  "ventana entera. El número de Courant es cuántas celdas cruza el fluido en un paso, donde cruza más: uno menor sigue "
                                  "mejor lo que cambia deprisa, y tarda más. Con una sola vuelta, pida uno cercano a 1. El comienzo que nunca cuenta da tiempo a "
                                  "una oscilación que nace sola: hasta que crece, el flujo queda casi quieto, y las medias parecen ya conocidas.",
    "ui.cfd.tempo.tamanho": "En este análisis, D/U es {du} s, y el fluido tarda {passagem} D/U en atravesar la geometría. La ventana tiene {n} "
                            "instantes grabados. Mientras la simulación corre, ocupa hasta cerca de "
                            "{gb} GB en el disco, y la arena, mientras se mueve, cerca de {areia} GB más.",
    "ui.cfd.tempo.grupo.simulacao": "Simulación en el tiempo de este análisis",
    "ui.cfd.tempo.sem_conta": "Calcule el análisis para ver en qué punto está su flujo en el tiempo. Simular también calcula.",
    "ui.cfd.tempo.desligado": "la arena de este análisis anda en el flujo permanente",
    "ui.cfd.tempo.sem_permanente": "Primero simule el flujo permanente, en la página Simular: la simulación en el tiempo parte de él, también cuando no "
                                   "converge.",
    "ui.cfd.tempo.nao_simulado": "todavía no se simuló en el tiempo",
    "ui.cfd.tempo.simulando": "simulándose en el tiempo ahora",
    "ui.cfd.tempo.de_outras": "simulado en el tiempo hasta el {quando} con otras entradas o a partir de otro permanente ({solver}): simúlelo de nuevo",
    "ui.cfd.tempo.fim.assentou": "las medias se asentaron en {tempo} D/U, el {quando} ({solver})",
    "ui.cfd.tempo.fim.esgotou": "las medias no se asentaron: llegó al máximo, en {tempo} D/U, el {quando} ({solver}). Continuar parte de ahí",
    "ui.cfd.tempo.fim.parou": "las medias no se asentaron: se detuvo en {tempo} D/U, el {quando} ({solver}). Continuar parte de ahí",
    "ui.cfd.tempo.fim.interrompido": "interrumpido en medio de una simulación empezada el {quando} ({solver}). Continuar parte del último instante grabado "
                                     "aprovechable",
    "ui.cfd.tempo.andamento": "{agora} de como máximo {ultimo} D/U",
    "ui.cfd.tempo.andamento_tempo": "{agora} de como máximo {ultimo} D/U, {segundos} s cada D/U, como máximo {falta} más",
    "ui.cfd.tempo.medias": "Error de la media: {pressao} % en la caída de presión y {tensao} % en la tensión en el objetivo, para como máximo {maximo} %. El "
                           "comienzo, hasta {comeco} D/U, no cuenta.",
    "ui.cfd.tempo.nota": "La simulación corre en segundo plano, como la del permanente. El gráfico tiene los dos monitores desde el comienzo; la banda clara es "
                         "la ventana en la que anda la arena.",
    "ui.cfd.tempo.apagar_titulo": "Borrar el flujo en el tiempo",
    "ui.cfd.tempo.apagar_texto": "{nome} ya tiene un flujo en el tiempo en el disco: {resumo}. Esto lo borra, y también la erosión calculada en él, con su "
                                 "pared que retrocede. ¿Continuar?",
    "ui.cfd.tempo.semeando": "instante {k} de {n} del flujo listo para la arena",
    "ui.cfd.passo.preparar_tempo": "escribir los archivos del flujo en el tiempo",
    "ui.cfd.passo.dividir_tempo": "dividir el flujo entre los procesos",
    "ui.cfd.passo.resolver_tempo": "resolver el flujo en el tiempo",
    "ui.cfd.passo.juntar_tempo": "juntar los instantes de los procesos",
    "ui.cfd.passo.medir_tempo": "medir las medias",
    # ---- no disco ----
    "ui.cfd.sec.tempo": "Flujo en el tiempo en el disco",
    "ui.cfd.disco.situacao_tempo": "Flujo en el tiempo",
    "ui.cfd.tempo.num.ate": "Tiempo simulado [D/U]",
    "ui.cfd.tempo.num.comeco": "Comienzo que no cuenta en las medias [D/U]",
    "ui.cfd.tempo.num.janela": "Ventana en la que anda la arena [D/U]",
    "ui.cfd.tempo.num.instantes": "Instantes grabados en la ventana",
    "ui.cfd.tempo.num.queda": "Caída de presión, de la entrada a la salida, media en el tiempo [Pa]",
    "ui.cfd.tempo.num.tensao": "Tensión media en la pared del objetivo, media en el tiempo [Pa]",
    "ui.cfd.tempo.num.erro": "Error de esa media [%]",
    "ui.cfd.tempo.num.desvio": "Cuánto oscila alrededor de la media, una desviación estándar [%]",
    "ui.cfd.tempo.num.na_janela": "Cuánto se aparta de ella la media de la ventana sola [%]",
    "ui.cfd.tempo.num.refluxo": "Caudal que vuelve por la salida, media en el tiempo [%]",
    "ui.cfd.tempo.num.desvio_p": "Presión de la entrada, media en el tiempo, por encima de la pedida [%]",
    "ui.cfd.tempo.num.erro_janela": "Error del pico, medido entre los tramos de la ventana [%]",
    # ---- o gráfico ----
    "ui.graf.tipo.cfd_no_tempo": "Flujo en el tiempo: monitores",
    "ui.graf.cfd.tempo": "Tiempo [D/U]",
    "ui.graf.cfd.sem_tempo": "Este análisis no tiene un flujo en el tiempo simulado con las entradas de ahora. Se simula en la página En el tiempo de su "
                             "ventana.",
    "ui.graf.cfd.sem_passos": "El solver todavía no hizo ningún paso.",
    "ui.graf.cfd.media_tempo": "media, con su error",
    "ui.graf.cfd.tempo_texto": "Tiempo de {agora} D/U, que son {segundos} s. La banda clara es la ventana en la que anda la arena.",
    "ui.graf.cfd.tempo_sem_media": "Las medias aparecen cuando haya instantes suficientes para ellas.",
    "ui.graf.cfd.tempo_comeco": "Las medias cuentan a partir de {comeco} D/U.",
    "ui.graf.cfd.tempo_linha": "{nome}: media de {media} Pa, con error de {erro} %.",
    "ui.graf.cfd.tempo_arranque": "{nome}: fuera de la escala, en el arranque (el primer D/U), de {minimo} a {maximo} Pa.",
    # ---- a aba Model ----
    "ui.des.cfd.tempo_instante": "Flujo en el tiempo: velocidad en un instante",
    "ui.des.cfd.tempo_media": "Flujo en el tiempo: velocidad media",
    "ui.des.cfd.tempo_oscilacao": "Flujo en el tiempo: cuánto oscila la velocidad",
    "ui.des.titulo_cfd.tempo_instante": "Velocidad alrededor del objetivo en un instante, en el corte por el eje. Objetivo: {alvo}",
    "ui.des.titulo_cfd.tempo_media": "Velocidad media en el tiempo alrededor del objetivo, en el corte por el eje. Objetivo: {alvo}",
    "ui.des.titulo_cfd.tempo_oscilacao": "Cuánto oscila la velocidad alrededor del objetivo, en el corte por el eje. Objetivo: {alvo}",
    "ui.des.cfd.lendo": "Leyendo los instantes del flujo en el tiempo: {k} de {n}…",
    "ui.des.cfd.instante": "Instante {k} de {n}: {tempo} D/U, {segundos} s",
    "ui.des.cfd.andar": "Pasar",
    "ui.des.cfd.parar": "Parar",
    "des.leg.cfd.velocidade_janela": "Velocidad",
    "des.leg.cfd.velocidade_janela_minima": "Menor velocidad en todos los instantes",
    "des.leg.cfd.velocidade_janela_maxima": "Mayor velocidad en todos los instantes",
    "des.leg.cfd.velocidade_media": "Velocidad media en el tiempo",
    "des.leg.cfd.velocidade_media_minima": "Menor velocidad media en el dibujo",
    "des.leg.cfd.velocidade_media_maxima": "Mayor velocidad media en el dibujo",
    "des.leg.cfd.oscilacao": "Oscilación de la velocidad",
    "des.leg.cfd.oscilacao_minima": "Menor oscilación en el dibujo",
    "des.leg.cfd.oscilacao_maxima": "Mayor oscilación en el dibujo",
    "des.nota.cfd_tempo_instante": "La escala de colores es la misma en todos los instantes: va de la menor a la mayor velocidad de la ventana en la que anda "
                                   "la arena.",
    "des.nota.cfd_tempo_media": "La media de los instantes grabados en la ventana en la que anda la arena.",
    "des.nota.cfd_tempo_oscilacao": "La desviación estándar de la velocidad en cada lugar, en los instantes grabados en la ventana en la que anda la arena: "
                                    "donde es mayor, el flujo cambia más. Solo cuenta lo que la simulación muestra cambiando; la turbulencia que el modelo "
                                    "representa no entra.",
    # ---- os avisos ----
    "aviso.cfd.tempo_comeco": "El comienzo que nunca cuenta dura {comeco} D/U, y el fluido tarda {passagem} D/U en atravesar la geometría: cuando las medias "
                              "empiezan a contar, cerca de la salida todavía queda flujo de partida. Aumente ese comienzo, en la página En el tiempo.",
    "aviso.cfd.tempo_janela_curta": "La ventana en la que anda la arena dura {janela} D/U, y el fluido tarda {passagem} D/U en atravesar la geometría. Las oscilaciones más lentas del "
                                    "flujo pueden durar tanto como eso, y la erosión sería la de un momento, y no la media. Aumente la ventana, en la página "
                                    "En el tiempo: el valor inicial es {inicio} D/U.",
    "aviso.cfd.tempo_nao_assentou": "Las medias del flujo en el tiempo no se asentaron: el error es de {pressao} % en la caída de presión y de {tensao} % en la "
                                    "tensión en el objetivo, para como máximo {maximo} %, o el comienzo todavía no pasó. Continúe la simulación, en la página "
                                    "En el tiempo.",
    "aviso.cfd.tempo_janela": "La ventana en que anda la arena no representa bien el flujo: en ella, la caída de presión media está a {pressao} % de la media "
                              "entera, y la tensión en el objetivo, a {tensao} %, más que los {maximo} % pedidos. El flujo alterna más despacio de lo que dura la "
                              "ventana. Auméntela, en la página En el tiempo, y continúe la simulación.",
    "aviso.cfd.tempo_refluxo": "En el tiempo, el fluido vuelve por la salida: {parte} % del caudal, de media. La salida está demasiado cerca de lo que perturba "
                               "el flujo. Aumente la longitud aguas abajo, en la página Longitudes.",
    "aviso.cfd.tempo_pressao": "En el tiempo, la presión media en la entrada quedó a {desvio} % de la pedida, más que {maximo} %: también "
                               "la densidad y el caudal másico. "
                               "Continúe la simulación con una duración mayor.",
    "aviso.cfd.tempo_pressao_cortada": "En el tiempo, la simulación tuvo que cortar la presión en algún lugar de la malla, durante el {parte} % del tiempo que cuenta: "
                                       "allí salió del intervalo que la simulación acepta, y el flujo y la erosión de esos instantes no son de confianza. Baje el "
                                       "mayor número de Courant, en la página En el tiempo, y simule de nuevo.",
    "aviso.cfd.tempo_energia": "En el tiempo, hay un instante y un lugar de la malla en que el fluido tiene {vezes} veces la energía con la que entró, a {velocidade} m/s. "
                               "Sin una bomba, ningún fluido la gana: es un error de la simulación, que aparece cuando el paso es demasiado grande para las celdas "
                               "finas, y la erosión de los granos que pasan por allí no es de confianza. Baje el mayor número de Courant, en la página En el "
                               "tiempo, y simule de nuevo.",
    "aviso.cfd.tempo_courant": "El mayor número de Courant es {courant}, y el fluido se comprime: por encima de {maximo}, la presión puede salir del intervalo que la "
                               "simulación acepta en algunos lugares, y la simulación divergir tras mucho tiempo de cálculo. Bájelo, en la página En el tiempo.",
    "erro.cfd.tempo_janela": "La ventana en la que anda la arena ({janela} D/U) tiene que quedar entre dos instantes grabados ({minimo} D/U) y el máximo que avanza la "
                             "simulación ({maximo} D/U).",
    "erro.cfd.tempo_nao_cabe": "El comienzo que nunca cuenta ({descarte} D/U) y la ventana en la que anda la arena ({janela} D/U), juntos, pasan del máximo que avanza la "
                               "simulación ({duracao} D/U).",
    "erro.cfd.sem_espaco": "El disco de {pasta} tiene {livre} GB libres, y este trabajo necesita cerca de {precisa} GB mientras corre. Libere espacio, elija otra "
                           "carpeta para los casos o, en la página En el tiempo, pida una ventana menor o grabe el flujo a intervalos mayores.",
    # ---- o relatório ----
    "ui.rel.limite.no_tempo": "La arena anda en el tramo grabado del flujo en el tiempo y, cuando termina, vuelve a su comienzo: lo que cambia más "
                              "despacio que la duración de ese tramo no entra. La turbulencia que el modelo representa entra por su "
                              "intensidad, como en el permanente.",
    # ---- o painel Mensagens ----
    "ui.log.cfd.tempo_simulando": "Flujo en el tiempo de {nome}: empezó la simulación de {n} celdas en {processos} proceso(s), en {pasta}.",
    "ui.log.cfd.tempo_simulado": "Flujo en el tiempo de {nome}: {fim}. Carpeta: {pasta}.",
    "ui.log.cfd.tempo_falhou": "Flujo en el tiempo de {nome}: la simulación falló. {motivo}",
    "ui.log.cfd.tempo_parado": "Flujo en el tiempo de {nome}: la simulación se detuvo antes de haber instantes suficientes para las medias.",
}
