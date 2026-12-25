"""Textos en español de la arena y de la erosión por impacto del CFD (core/cfd/, execucao/simular_areia.py, execucao/estudar_malha.py,
gui/dialogs/cfd_areia.py, gui/tipos/erosao_cfd.py, gui/graficos/erosao_cfd.py, gui/relatorio_cfd.py). Las mismas claves y los mismos campos
de pt_areia.py y en_areia.py; idiomas/__init__.py junta esta tabla a la de es.py."""

TEXTOS: dict[str, str] = {
    # ---- la página Arena ----
    "ui.cfd.aba.areia": "Arena",
    "ui.cfd.areia.grupo.particulas": "Partículas",
    "ui.cfd.areia.particulas": "Partículas por ronda:",
    "ui.cfd.areia.rodadas": "Máximo de rondas:",
    "ui.cfd.areia.erro_pct": "Error estadístico del pico, hasta:",
    "ui.cfd.areia.espalhamento": "Dispersión del diámetro (desviación típica / d50):",
    "ui.cfd.areia.courant": "Paso máximo, en partes de una celda:",
    "ui.cfd.areia.turbulencia": "Dispersión por la turbulencia:",
    "ui.cfd.areia.turbulencia_marca": "incluida",
    "ui.cfd.areia.posicao": "Posición del componente:",
    "ui.cfd.areia.posicao.deitado": "Tumbado: entrada y curva en horizontal",
    "ui.cfd.areia.posicao.entra_subindo": "El fluido entra subiendo",
    "ui.cfd.areia.posicao.entra_descendo": "El fluido entra bajando",
    "ui.cfd.areia.posicao.vira_para_cima": "Entra en horizontal y gira hacia arriba",
    "ui.cfd.areia.posicao.vira_para_baixo": "Entra en horizontal y gira hacia abajo",
    "ui.cfd.areia.nota_particulas": "El diámetro d50 y la densidad de la arena son los del análisis base. Cada partícula lleva la misma "
                                    "masa. El programa lanza una ronda cada vez y se detiene cuando el pico se asienta: su error "
                                    "estadístico, una desviación típica, queda por debajo del límite, y la mitad de las partículas da el "
                                    "mismo pico que todas.",
    "ui.cfd.areia.grupo.parede": "Rebote en la pared",
    "ui.cfd.areia.ricochete": "Modelo del rebote:",
    "ui.cfd.areia.ricochete.constante": "Restituciones constantes",
    "ui.cfd.areia.ricochete.grant_tabakoff": "Medido, con sorteo (Grant y Tabakoff)",
    "ui.cfd.areia.ricochete.forder": "Medido, sin sorteo (Forder)",
    "ui.cfd.areia.e_normal": "Restitución perpendicular a la pared:",
    "ui.cfd.areia.e_paralela": "Restitución a lo largo de la pared:",
    "ui.cfd.areia.aspereza": "Rugosidad de la pared, desviación de su inclinación:",
    "ui.cfd.areia.nota_parede": "El modelo dice con qué parte de la velocidad vuelve la partícula. Los dos medidos vienen de ensayos con arena "
                                "en metal y cambian con el ángulo del choque; el primero además sortea cada choque, como en los ensayos. Las "
                                "restituciones constantes empiezan con los valores de la referencia de cálculo. La rugosidad inclina la "
                                "pared al azar en cada choque: 0 es una pared lisa, y en acero sin acabado ya se midieron 3.7°. Donde la "
                                "arena rebota mucho, la erosión depende mucho de todo esto. No lo ajuste para que el cálculo dé el valor de "
                                "un ensayo de erosión.",
    "ui.cfd.areia.grupo.medida": "Medida de la erosión",
    "ui.cfd.areia.disco_d": "Diámetro del disco de la media:",
    "ui.cfd.areia.nota_medida": "La erosión en un punto es la media en un disco a su alrededor, de al menos el 10 % del diámetro del "
                                "tubo. En un área menor dependería de pocos choques. Cambiar el disco o el material no pide otra "
                                "simulación: los choques están guardados.",
    "ui.cfd.areia.grupo.estudo": "Estudio de malla",
    "ui.cfd.areia.razao_malha": "Cada malla más gruesa, tamaños por:",
    "ui.cfd.areia.razao_primeira": "Cada malla más gruesa, primera celda por:",
    "ui.cfd.areia.nota_estudo": "El estudio repite el cálculo en dos mallas más gruesas que la de este análisis. Con las dos razones "
                                "iguales, las mallas son semejantes, y el programa calcula el orden de convergencia y la incertidumbre de "
                                "la malla.",
    # ---- la página Erosión ----
    "ui.cfd.aba.erosao": "Erosión",
    "ui.cfd.areia.grupo.erosao": "Erosión de este análisis",
    "ui.cfd.areia.erodir": "Calcular la erosión",
    "ui.cfd.areia.relatorio": "Guardar informe…",
    "ui.cfd.areia.estudar": "Hacer el estudio de malla",
    "ui.cfd.areia.grupo.pontos": "Puntos de mayor erosión",
    "ui.cfd.areia.nota_erosao": "Las partículas viajan en el flujo ya calculado, en segundo plano: puede cerrar esta ventana y seguir "
                                "trabajando. El mapa de la erosión y las trayectorias aparecen en la pestaña Modelo, y los gráficos, en "
                                "la pestaña Gráficos. Parar guarda las rondas que ya acabaron.",
    "ui.cfd.areia.nao_calculada": "todavía no se calculó",
    "ui.cfd.areia.calculando": "calculándose ahora",
    "ui.cfd.areia.sem_conta": "Calcule el análisis para ver en qué punto está su erosión.",
    "ui.cfd.areia.sem_escoamento": "La erosión necesita el flujo de este análisis. Simúlelo antes, en la página Simular.",
    "ui.cfd.areia.de_outras": "calculada el {quando} con otras entradas o con otro flujo: calcúlela de nuevo para usar los de "
                              "ahora",
    "ui.cfd.areia.outra_medida": "los choques del {quando} sirven, pero el material o el disco de la media cambió: calcúlela de nuevo, "
                                 "que tarda segundos",
    "ui.cfd.areia.fim.assentou": "el pico se asentó con {n} partículas, el {quando}",
    "ui.cfd.areia.fim.esgotou": "el pico no se asentó: se acabaron las rondas, con {n} partículas, el {quando}. Continuar "
                                "lanza más",
    "ui.cfd.areia.fim.parou": "el pico no se asentó: se detuvo con {n} partículas, el {quando}. Continuar lanza más",
    "ui.cfd.areia.fim.interrompido": "interrumpida en medio de un cálculo empezado el {quando}, con {n} partículas "
                                     "aprovechables. Continuar parte de ellas",
    "ui.cfd.areia.andamento": "ronda {rodada} de como máximo {ultima}: {lancadas} de {total} partículas lanzadas, {fora} ya salieron, "
                              "{tempo}",
    "ui.cfd.areia.ate_agora": "con {n} partículas, el pico es {pico} mm/ton, con error de {erro} %",
    "ui.cfd.areia.barra": "ronda {rodada} de como máximo {ultima}, {fora} de {total} partículas ya salieron",
    "ui.cfd.areia.barra_malha": "malla {i} de {n}",
    "ui.cfd.areia.apagar_titulo": "Borrar la erosión calculada",
    "ui.cfd.areia.apagar_texto": "{nome} ya tiene una erosión en el disco: {resumo}. Esto la borra, y también su estudio de malla y su pared que "
                                 "retrocede. ¿Continuar? Para guardar las dos, duplique el análisis antes.",
    "ui.cfd.areia.empirico": "El modelo empírico del análisis base da {valor} mm/ton en el objetivo. La columna CFD / empírico es la "
                             "erosión del CFD dividida por él.",
    "ui.cfd.areia.nota_pontos": "s es la distancia a la entrada, en la línea central. La vuelta es el ángulo alrededor del tubo, contado "
                                "desde el lado de fuera de la curva o de la te; sin ninguna en el corte, desde una dirección fija de la "
                                "sección. En un estrangulador, en vez de s viene su parte y la altura z, contada desde el medio de la "
                                "galería y positiva hacia lejos de la salida, y la vuelta es alrededor del eje de la jaula, desde el lado de "
                                "la entrada. La pestaña Resultados da también el lugar en x, y y z.",
    "ui.cfd.areia.nao_se_compara": "fuera del objetivo",
    "ui.cfd.areia.na_cega": "{s}, en la pierna ciega",
    "ui.cfd.areia.sem_erosao": "ninguna: las partículas no quitaron pared",
    "ui.cfd.areia.col.ponto": "Punto",
    "ui.cfd.areia.col.mm_ton": "mm/ton",
    "ui.cfd.areia.col.mm_ano": "mm/año",
    "ui.cfd.areia.col.erro": "Error [%]",
    "ui.cfd.areia.col.choques": "Choques",
    "ui.cfd.areia.col.angulo": "Ángulo [°]",
    "ui.cfd.areia.col.velocidade": "Velocidad [m/s]",
    "ui.cfd.areia.col.vezes": "CFD / empírico",
    "ui.cfd.areia.col.s": "s [m]",
    "ui.cfd.areia.col.volta": "Vuelta [°]",
    "ui.cfd.areia.col.malha": "Malla",
    "ui.cfd.areia.col.celulas": "Celdas",
    "ui.cfd.areia.col.h1": "Primera celda [µm]",
    "ui.cfd.areia.col.lugar_s": "Pico a [m]",
    "ui.cfd.areia.col.atrito": "Factor de fricción",
    # ---- el estudio de malla ----
    "ui.cfd.areia.estudo.da_analise": "La del análisis",
    "ui.cfd.areia.estudo.grossa": "Más gruesa {n}",
    "ui.cfd.areia.estudo.malha": "Malla {i} de {n}: {celulas} celdas",
    "ui.cfd.areia.estudo.pico": "{n} celdas: {pico} mm/ton",
    "ui.cfd.areia.estudo.fazendo": "haciéndose ahora",
    "ui.cfd.areia.estudo.nenhum": "Todavía no se hizo. Genera y simula dos mallas más gruesas, en carpetas al lado de la de este "
                                    "análisis; con la arena en un flujo que cambia en el tiempo, lo simula en cada una.",
    "ui.cfd.areia.estudo.de_outras": "El estudio que está en el disco es de otras entradas o de otra erosión. Hágalo de nuevo.",
    "ui.cfd.areia.estudo.parcial": "Estudio a medias: {n} de {total} mallas. Hacer el estudio continúa donde se detuvo.",
    "ui.cfd.areia.estudo.roache": "Orden de convergencia {ordem}. El valor al que va el pico es {extrapolado} mm/ton, y la incertidumbre "
                                  "de la malla del análisis es de {indice} %.",
    "ui.cfd.areia.estudo.dispersao": "Los tres picos no van a un solo valor: la diferencia entre el mayor y el menor es {valor} % del "
                                     "pico del análisis.",
    "ui.cfd.areia.estudo.no_ruido": "La diferencia entre las dos mallas más finas es del tamaño del error estadístico de las dos: no se "
                                    "distingue del azar.",
    # ---- los números ----
    "ui.cfd.disco.situacao_erosao": "Erosión en el disco",
    "ui.cfd.sec.erosao": "Erosión por impacto",
    "ui.cfd.sec.ponto_erosao": "Erosión: punto {n}",
    "ui.cfd.sec.estudo_particulas": "Erosión: número de partículas",
    "ui.cfd.sec.estudo_malha": "Erosión: estudio de malla",
    "ui.cfd.areia.num.lancadas": "Partículas lanzadas",
    "ui.cfd.areia.num.dentro": "Partículas que no salieron",
    "ui.cfd.areia.num.impactos": "Choques en toda la pared",
    "ui.cfd.areia.num.no_fundo": "Partículas de más en el fondo del tubo que en el techo, a la entrada del objetivo [%]",
    "ui.cfd.areia.num.disco": "Diámetro del disco de la media [mm]",
    "ui.cfd.areia.num.media": "Pérdida media en la pared del objetivo",
    "ui.cfd.areia.num.empirico": "Pérdida por el modelo empírico, en el objetivo",
    "ui.cfd.areia.num.celula_grao": "Primera celda en la pared / d50 [-]",
    "ui.cfd.areia.num.pico": "Pico de la erosión",
    "ui.cfd.areia.num.erro_pico": "Error estadístico del pico [%]",
    "ui.cfd.areia.num.com_particulas": "Pico con {n} partículas",
    "ui.cfd.areia.num.pico_e_erro": "{pico} mm/ton, con error de {erro} %",
    "ui.cfd.areia.num.perda": "Pérdida",
    "ui.cfd.areia.num.vezes": "CFD / modelo empírico [-]",
    "ui.cfd.areia.num.erro": "Error estadístico [%]",
    "ui.cfd.areia.num.s": "Distancia a la entrada, en la línea central [m]",
    "ui.cfd.areia.num.volta": "Ángulo alrededor del tubo [°]",
    "ui.cfd.areia.num.lugar": "Lugar, {eixo} [m]",
    "ui.cfd.areia.num.choques": "Choques en el disco",
    "ui.cfd.areia.num.angulo": "Ángulo medio de los choques [°]",
    "ui.cfd.areia.num.velocidade": "Velocidad media de los choques [m/s]",
    "ui.cfd.areia.num.primeiros": "Parte de la erosión de los primeros choques [%]",
    "ui.cfd.areia.num.maior": "Parte de la erosión de la partícula que más quitó [%]",
    "ui.cfd.areia.num.celulas": "celdas",
    "ui.cfd.areia.num.h1": "primera celda [µm]",
    "ui.cfd.areia.num.lugar_s": "distancia del pico a la entrada [m]",
    "ui.cfd.areia.num.ordem": "Orden de convergencia [-]",
    "ui.cfd.areia.num.extrapolado": "Valor al que va el pico [mm/ton]",
    "ui.cfd.areia.num.indice": "Incertidumbre de la malla del análisis [%]",
    "ui.cfd.areia.num.dispersao": "Diferencia entre el mayor y el menor pico [%]",
    # ---- los pasos ----
    "ui.cfd.passo.semear": "preparar la arena",
    "ui.cfd.passo.lancar": "lanzar las partículas",
    "ui.cfd.passo.medir_erosao": "medir la erosión",
    "ui.cfd.passo.caminhos": "calcular las trayectorias",
    # ---- los gráficos ----
    "ui.graf.tipo.cfd_erosao_ao_longo": "Erosión: a lo largo del tubo",
    "ui.graf.tipo.cfd_erosao_particulas": "Erosión: número de partículas",
    "ui.graf.tipo.cfd_erosao_malha": "Erosión: estudio de malla",
    "ui.graf.cfd.sem_erosao": "Este análisis no tiene una erosión calculada con las entradas de ahora. Se calcula en la página Erosión de "
                              "su ventana.",
    "ui.graf.cfd.sem_estudo_malha": "Este análisis no tiene un estudio de malla con las entradas de ahora. Se hace en la página Erosión "
                                    "de su ventana.",
    "ui.graf.cfd.erosao_eixo": "Pérdida [mm/ton]",
    "ui.graf.cfd.erosao_maior": "Mayor alrededor del tubo",
    "ui.graf.cfd.erosao_media": "Media alrededor del tubo",
    "ui.graf.cfd.erosao_empirica": "Modelo empírico, en el objetivo",
    "ui.graf.cfd.erosao_empirica_longe": "Modelo empírico, en el objetivo: {valor} mm/ton, por encima de este gráfico",
    "ui.graf.cfd.erosao_ao_longo_texto": "Las dos líneas son de valores con la media en el disco de {d} D. La franja clara es el objetivo, y "
                                         "los números son los puntos de mayor erosión.",
    "ui.graf.cfd.erosao_na_cega": "En la pierna ciega, fuera del gráfico: {pontos}.",
    "ui.graf.cfd.erosao_pico": "Pico: {pico} mm/ton, a {s} m de la entrada. Modelo empírico: {empirico} mm/ton. El pico es {vezes} veces "
                               "ese valor.",
    "ui.graf.cfd.erosao_pico_so": "Pico: {pico} mm/ton, a {s} m de la entrada.",
    "ui.graf.cfd.erosao_n": "Partículas",
    "ui.graf.cfd.erosao_particulas_texto": "El pico con cada parte de las partículas. Las barras son una desviación típica; la franja "
                                           "clara, el límite de {erro} % alrededor del último.",
    "ui.graf.cfd.erosao_particulas_linha": "{n} partículas: {pico} mm/ton, con error de {erro} %",
    "ui.graf.cfd.erosao_passo": "Tamaño de las celdas, frente al de la malla del análisis [-]",
    "ui.graf.cfd.erosao_pico_malha": "Pico, con el error estadístico",
    "ui.graf.cfd.erosao_indice": "Incertidumbre de la malla del análisis",
    "ui.graf.cfd.erosao_extrapolado": "Valor al que va el pico",
    "ui.graf.cfd.erosao_malha_texto": "El pico en cada malla. El 1 es la malla de este análisis.",
    "ui.graf.cfd.erosao_malha_linha": "{n} celdas, primera de {h1} µm: {pico} mm/ton, con error de {erro} %",
    # ---- los dibujos ----
    "ui.des.cfd.mapa_erosao": "Erosión: mapa en la pared en 3D",
    "ui.des.cfd.caminhos": "Erosión: trayectorias de las partículas en 3D",
    "ui.des.titulo_cfd.mapa_erosao": "Erosión en la pared en 3D. Objetivo: {alvo}",
    "ui.des.titulo_cfd.caminhos": "Trayectorias de las partículas en 3D. Objetivo: {alvo}",
    "des.cfd.ponto_erosao": "Punto {n}",
    "des.leg.cfd.erosao": "Pérdida por tonelada de arena",
    "des.leg.cfd.erosao_minima": "Menor pérdida en el dibujo",
    "des.leg.cfd.erosao_maxima": "Mayor pérdida en el dibujo",
    "des.leg.cfd.velocidade_areia": "Velocidad de las partículas",
    "des.leg.cfd.velocidade_areia_minima": "Menor velocidad en el dibujo",
    "des.leg.cfd.velocidade_areia_maxima": "Mayor velocidad en el dibujo",
    "des3d.nota.cfd_mapa": "El valor de cada cara de la pared es la pérdida media en un disco de {d} D a su alrededor.",
    "des3d.nota.cfd_mapa_pontos": "Los puntos numerados son los de mayor erosión, los mismos de la pestaña Resultados.",
    "des3d.nota.cfd_caminhos": "Los caminos de {n} partículas. La pared del lado de quien mira no aparece.",
    # ---- las advertencias ----
    "aviso.cfd.areia_escoamento": "El flujo en que viajaron las partículas no convergió: la erosión vale tanto como él. Continúe la "
                                  "simulación del flujo y calcule la erosión de nuevo.",
    "aviso.cfd.areia_dentro": "{n} partículas ({parte} %) todavía no habían salido del tubo al final del cálculo. Los choques que darían "
                              "no están en la erosión.",
    "aviso.cfd.areia_nao_assentou": "El pico de la erosión no se asentó: con {n} partículas, su error estadístico es {erro} %, y el "
                                    "límite es {maximo} %; o la mitad de las partículas todavía da otro pico. Continúe el cálculo.",
    "aviso.cfd.restituicao": "Las restituciones son {normal} perpendicular a la pared y {paralela} a lo largo de ella. La referencia de "
                             "cálculo recomienda de {de} a {ate} y {referencia}.",
    "aviso.cfd.areia_no_fundo": "El {parte} % de las partículas llega al objetivo por el fondo del tubo, a {v} m/s, con el fluido a {u} "
                                "m/s. Lo que desgastan allí depende de cuánto las levanta de la pared el rebote, y la arena que solo raspa no "
                                "cuenta en la erosión: el cálculo puede dar varias veces menos que un ensayo. Compárelo con el del modelo "
                                "empírico, con otro modelo de rebote y con la rugosidad de su pared.",
    "aviso.cfd.ricochetes": "El {parte} % de la erosión del pico viene de partículas que ya habían golpeado el objetivo. Ahí el rebote pesa "
                            "tanto como el material: de un modelo a otro el pico puede cambiar dos veces o más. Compruebe cuánto cambia "
                            "con otro modelo de rebote.",
    "aviso.cfd.janela_curta": "El pico cambia cerca de un {erro} % con el tramo del flujo en el tiempo en que andan las partículas, más que el {maximo} % "
                              "pedido. Más partículas no cambian eso: aumente la ventana, en la página En el tiempo, continúe la simulación y vuelva a "
                              "calcular la erosión.",
    "aviso.cfd.pico_fora": "El punto de mayor erosión está fuera del objetivo, a {s} m de la entrada, donde la malla es más gruesa. Haga "
                           "un análisis con el objetivo en ese lugar.",
    "aviso.cfd.areia_carga": "La arena pesa el {parte} % del fluido. Con esa carga los granos también chocan unos con otros, y el cálculo no "
                             "lo incluye: su pico tiende a salir mayor que el real.",
    "aviso.cfd.sem_estudo_malha": "Falta el estudio de malla. Sin él no se sabe cuánto depende la erosión de la malla, y la referencia de "
                                  "cálculo lo llama indispensable.",
    "aviso.cfd.estudo_malha_parcial": "El estudio de malla está a medias, con {n} malla(s) de las tres.",
    "aviso.cfd.estudo_malha_nao_inteiro": "En el estudio de malla, el flujo no convergió o el pico no se asentó en la(s) malla(s) "
                                          "{malhas}, contadas desde la más fina: la comparación vale menos.",
    "aviso.cfd.malha_nao_converge": "El estudio de malla no muestra el pico yendo a un valor: la diferencia entre las mallas es "
                                    "{dispersao} %. Refine la malla y repítalo, o use esa diferencia como la incertidumbre.",
    # ---- los errores ----
    "erro.cfd.razoes_um": "Las dos razones del estudio de malla son 1, y las tres mallas serían la misma. Aumente al menos una.",
    "erro.cfd.sem_escoamento": "Este análisis no tiene un flujo calculado con las entradas de ahora. Simúlelo antes, en la página Simular.",
    "erro.cfd.grao_grande": "El grano es demasiado grande para este tubo: su radio ({raio} µm) supera la distancia entre la pared y el núcleo "
                            "de la malla ({altura} µm). El cálculo de las partículas supone un grano pequeño.",
    "erro.cfd.sem_erosao": "Este análisis no tiene una erosión calculada con las entradas de ahora. Calcúlela antes.",
    "erro.cfd.estudo_sem_erosao": "En una de las mallas del estudio las partículas no quitaron pared, y no hay un pico que comparar.",
    "erro.cfd.graos_nao_abre": "El cálculo de las partículas no se abrió: {motivo}",
    "erro.cfd.graos": "El cálculo de las partículas se paró con el código {codigo}. El texto entero está en {log}, y acaba así:\n{final}",
    # ---- el panel Mensajes ----
    "ui.log.cfd.erodindo": "Erosión de {nome}: empezó el lanzamiento de {n} partículas por ronda, hasta {rodadas} ronda(s), en "
                           "{processos} proceso(s), en {pasta}.",
    "ui.log.cfd.erodido": "Erosión de {nome}: {fim}. Pico: {pico} mm/ton, con error de {erro} %, a {s} m de la entrada.",
    "ui.log.cfd.erodido_sem": "Erosión de {nome}: {fim}. Las partículas no quitaron pared.",
    "ui.log.cfd.erosao_falhou": "Erosión de {nome}: el cálculo falló. {motivo}",
    "ui.log.cfd.erosao_parada": "Erosión de {nome}: el cálculo se detuvo antes de acabar la primera ronda.",
    "ui.log.cfd.estudando": "Estudio de malla de {nome}: empezó, con {n} mallas. Las más gruesas quedan en carpetas al lado de la del "
                            "análisis, en {pasta}.",
    "ui.log.cfd.estudado": "Estudio de malla de {nome}: {picos}.",
    "ui.log.cfd.estudo_alongou": "Estudio de malla de {nome}: en una malla más gruesa, el {refluxo} % del caudal volvía por la salida, y "
                                 "su longitud aguas abajo pasó a {l} D.",
    "ui.log.cfd.estudo_falhou": "Estudio de malla de {nome}: falló. {motivo}",
    "ui.log.cfd.estudo_parado": "Estudio de malla de {nome}: detenido. Las mallas que ya acabaron quedan guardadas.",
    "ui.log.cfd.relatorio": "Informe de {nome} guardado en {arquivo}.",
    "ui.log.cfd.relatorio_falhou": "Informe de {nome}: no se pudo guardar {arquivo}. {motivo}",
    # ---- el informe ----
    "ui.rel.titulo_salvar": "Guardar el informe de la erosión",
    "ui.rel.filtro": "PDF (*.pdf);;Página HTML (*.html)",
    "ui.rel.extensao": "El informe se guarda en .pdf o .html, y no en {extensao}.",
    "ui.rel.titulo": "Erosión por impacto de arena: informe del CFD",
    "ui.rel.projeto": "Proyecto",
    "ui.rel.analise": "Análisis",
    "ui.rel.data": "Informe hecho el",
    "ui.rel.modelo": "Versión del modelo de cálculo",
    "ui.rel.solver": "Solver del flujo",
    "ui.rel.numeros": "Números",
    "ui.rel.casas": "con {n} decimales; el programa guarda el valor entero",
    "ui.rel.casas_todas": "con todos los decimales",
    "ui.rel.erosao": "Resultado",
    "ui.rel.avisos": "Advertencias",
    "ui.rel.figuras": "Dibujos y gráficos",
    "ui.rel.fig.mapa": "Mapa de la erosión en la pared",
    "ui.rel.fig.caminhos": "Trayectorias de las partículas",
    "ui.rel.sem_3d": "No está en este informe: esta pantalla no tiene OpenGL.",
    "ui.rel.limites": "Lo que este cálculo no incluye",
    "ui.rel.limite.geometria": "La pared no cambia de forma mientras se gasta. Una pérdida grande cambia el flujo y los choques, y la "
                               "tasa deja de valer.",
    "ui.rel.limite.particulas": "Los granos no se rompen ni se gastan, y su forma solo entra por el arrastre de una esfera y por el "
                                "modelo de la erosión.",
    "ui.rel.limite.fluido": "La arena es poca: no cambia el flujo, y un grano no choca con otro. El fluido es uno solo, la mezcla del "
                            "análisis base. Con gas y líquido separados en el tubo, la arena va por otro camino.",
    "ui.rel.limite.permanente": "El flujo es el permanente: donde él oscila solo, el cálculo no sigue la oscilación.",
    "ui.rel.limite.rebote": "El rebote es el del modelo de las entradas: el medido con arena en una chapa de metal, o dos restituciones "
                            "iguales en todos los choques. Cuando la arena golpea la pared muchas veces antes del punto de mayor erosión, "
                            "el pico depende mucho de él. La arena que se desliza por la pared sin saltar no desgasta nada en este cálculo. "
                            "En un líquido, la película entre el grano y la pared amortigua el choque, y el cálculo no la incluye.",
    "ui.rel.limite.modelo": "La pérdida de cada choque viene de la misma fórmula y del mismo material del análisis base, y tiene sus "
                            "rangos.",
    "ui.rel.limite.incerteza": "El error estadístico y la incertidumbre de la malla no incluyen los errores de los modelos de la "
                               "turbulencia, del rebote y de la erosión. Compare con un ensayo siempre que haya uno parecido.",
    "ui.rel.entradas": "Entradas",
    "ui.rel.malha": "Malla",
    "ui.rel.escoamento": "Flujo",
}
