"""Textos em espanhol da simulação do escoamento do CFD (core/cfd/, execucao/simular.py, gui/dialogs/cfd_escoamento.py,
gui/tipos/escoamento_cfd.py, gui/graficos/escoamento_cfd.py). As mesmas chaves e os mesmos campos de pt_escoamento.py e
en_escoamento.py; idiomas/__init__.py junta esta tabela à de es.py."""

TEXTOS: dict[str, str] = {
    # ---- a página Escoamento ----
    "ui.cfd.aba.escoamento": "Flujo",
    "ui.cfd.esc.grupo.modelo": "Flujo",
    "ui.cfd.esc.modelo": "Modelo de turbulencia:",
    "ui.cfd.esc.modelo.automatico": "Automático, por el número de Reynolds",
    "ui.cfd.esc.modelo.k_omega_sst": "k-ω SST",
    "ui.cfd.esc.modelo.laminar": "Laminar",
    "ui.cfd.esc.rugosidade": "Rugosidad de la pared (grano de arena equivalente):",
    "ui.cfd.esc.pressao": "Presión absoluta:",
    "ui.cfd.esc.da_base": "la del análisis de base",
    "ui.cfd.esc.nota_modelo": "El fluido es uno solo, la mezcla del análisis de base, con su densidad y su viscosidad. La rugosidad cero es la "
                              "pared lisa.",
    "ui.cfd.esc.grupo.fluido": "Fluido",
    "ui.cfd.esc.fluido": "La densidad:",
    "ui.cfd.esc.fluido.incompressivel": "Constante",
    "ui.cfd.esc.fluido.compressivel": "Cambia con la presión y la temperatura",
    "ui.cfd.esc.temperatura": "Temperatura:",
    "ui.cfd.esc.cp_gas": "Calor específico del gas:",
    "ui.cfd.esc.c_liquido": "Calor específico del líquido:",
    "ui.cfd.esc.nota_fluido": "La presión y la temperatura son las de la entrada del corte. Sin la marca \"indicado\", valen las de la base, cuando ella las "
                              "tiene. Con la densidad constante, la presión solo entra en las comprobaciones del número de Mach y del cambio de "
                              "densidad, y lo demás no se usa. Los calores específicos del comienzo son los del metano y del agua.",
    "ui.cfd.esc.grupo.convergencia": "Cuándo termina la simulación",
    "ui.cfd.esc.residuo": "Residuo de cada ecuación, hasta:",
    "ui.cfd.esc.variacao": "Variación de los monitores, hasta:",
    "ui.cfd.esc.janela": "Ventana de los monitores:",
    "ui.cfd.esc.iteracoes": "Máximo de iteraciones:",
    "ui.cfd.esc.unidade_iteracoes": "iteraciones",
    "ui.cfd.esc.nota_convergencia": "La simulación converge cuando los residuos quedan por debajo del límite y, en la ventana, tres monitores "
                                    "se detienen: la caída de presión, la tensión media en la pared del objetivo y el caudal en la salida. "
                                    "Una simulación que llega al máximo de iteraciones se puede continuar.",
    "ui.cfd.esc.grupo.relaxacao": "Relajación",
    "ui.cfd.esc.relaxacao_u": "Velocidad:",
    "ui.cfd.esc.relaxacao_p": "Presión:",
    "ui.cfd.esc.relaxacao_k": "Turbulencia:",
    "ui.cfd.esc.relaxacao_pc": "Presión, si la densidad cambia:",
    "ui.cfd.esc.relaxacao_rho": "Densidad, si ella cambia:",
    "ui.cfd.esc.nota_relaxacao": "La parte del cambio que cada iteración acepta. Si la simulación diverge, o si los residuos suben y bajan sin "
                                 "caer, disminuya la de la presión y la de la velocidad: se vuelve más lenta y más estable. Con los "
                                 "residuos en el objetivo, el resultado casi no cambia con ellas.",
    "ui.cfd.esc.grupo.saida": "Reflujo en la salida",
    "ui.cfd.esc.saida_passo": "Alargar la salida en:",
    "ui.cfd.esc.saida_tentativas": "Cuántas veces, como máximo:",
    "ui.cfd.esc.nota_saida": "Si el fluido vuelve por la salida, ella está demasiado cerca de lo que perturba el flujo. El programa alarga el "
                             "tubo aguas abajo, genera la malla de nuevo y sigue desde el flujo que ya calculó. Con cero, solo avisa.",
    "ui.cfd.esc.res.rho": "Densidad de la mezcla [kg/m³]",
    "ui.cfd.esc.res.mu": "Viscosidad de la mezcla [Pa·s]",
    "ui.cfd.esc.res.d": "Diámetro en la entrada [m]",
    "ui.cfd.esc.res.u": "Velocidad media en la entrada [m/s]",
    "ui.cfd.esc.res.re": "Número de Reynolds en la entrada [-]",
    "ui.cfd.esc.res.modelo": "Modelo de turbulencia",
    "ui.cfd.esc.res.alfa": "Fracción de gas [-]",
    "ui.cfd.esc.res.p": "Presión absoluta [bara]",
    "ui.cfd.esc.res.t": "Temperatura en la entrada [°C]",
    "ui.cfd.esc.res.m_sobre_z": "Masa molar del gas sobre el factor Z [kg/kmol]",
    "ui.cfd.esc.res.som": "Velocidad del sonido en la entrada [m/s]",
    "ui.cfd.esc.res.mach": "Número de Mach en el menor diámetro [-]",
    "ui.cfd.esc.res.sem_pressao": "sin cuenta: falta la presión",
    # ---- a página Simular ----
    "ui.cfd.aba.simular": "Simular",
    "ui.cfd.sim.grupo.processos": "Procesos en paralelo",
    "ui.cfd.sim.processos": "Procesos:",
    "ui.cfd.sim.maquina": "Este ordenador tiene {nucleos} núcleos físicos, y esta malla se divide en hasta {maximo} procesos. Sin la marca "
                          "\"indicado\": {automatico}.",
    "ui.cfd.sim.medir": "Medir el mejor número",
    "ui.cfd.sim.nota_medir": "Más procesos no siempre van más rápido. La medida ejecuta las primeras iteraciones con cuatro números de "
                             "procesos, en una copia de la malla, y elige el menor de los más rápidos. Necesita la malla generada, y el "
                             "ordenador sin otro programa pesado al mismo tiempo.",
    "ui.cfd.sim.medindo_malha": "Midiendo: preparando la copia de la malla.",
    "ui.cfd.sim.medindo": "Midiendo con {n} proceso(s).",
    "ui.cfd.sim.medida": "{n} proceso(s): {segundos} s por iteración",
    "ui.cfd.sim.melhor": "Elegido: {n} proceso(s).",
    "ui.cfd.sim.nome_medida": "Medida de los procesos en {nome}",
    "ui.cfd.sim.grupo.simulacao": "Flujo de este análisis",
    "ui.cfd.sim.simular": "Simular",
    "ui.cfd.sim.continuar": "Continuar",
    "ui.cfd.sim.recomecar": "Empezar de cero",
    "ui.cfd.sim.sem_conta": "Calcule el análisis para ver en qué punto está su flujo. Simular también calcula.",
    "ui.cfd.sim.sem_projeto": "El proyecto todavía no tiene archivo. Simular pregunta antes dónde guardarlo, porque la carpeta del caso "
                              "depende de él.",
    "ui.cfd.sim.simulando": "simulándose ahora",
    "ui.cfd.sim.nao_simulado": "todavía no se simuló",
    "ui.cfd.sim.de_outras": "simulado hasta el {quando} con otras entradas ({solver}): simúlelo de nuevo para usar las de ahora",
    "ui.cfd.sim.fim.convergiu": "convergió en la iteración {n}, el {quando} ({solver})",
    "ui.cfd.sim.fim.esgotou": "no convergió: llegó al máximo de iteraciones, en la {n}, el {quando} ({solver}). Continuar parte de ella",
    "ui.cfd.sim.fim.parou": "no convergió: se detuvo en la iteración {n}, el {quando} ({solver}). Continuar parte de ella",
    "ui.cfd.sim.fim.interrompido": "interrumpido en medio de una simulación empezada el {quando} ({solver}). Continuar parte de la última "
                                   "grabación aprovechable",
    "ui.cfd.sim.passo": "Paso {i} de {n}: {passo}",
    "ui.cfd.sim.parando": "Deteniendo: el solver graba la iteración en la que está y termina.",
    "ui.cfd.sim.andamento": "iteración {i} de como máximo {n}",
    "ui.cfd.sim.andamento_tempo": "iteración {i} de como máximo {n}, {segundos} s cada una, como máximo {falta} más",
    "ui.cfd.sim.barra": "{nome}: {andamento}",
    "ui.cfd.sim.barra_parando": "{nome}: deteniendo",
    "ui.cfd.sim.horas": "{h} h {m} min",
    "ui.cfd.sim.minutos": "{m} min {s} s",
    "ui.cfd.sim.segundos": "{s} s",
    "ui.cfd.sim.col.criterio": "Criterio",
    "ui.cfd.sim.col.agora": "Ahora",
    "ui.cfd.sim.col.alvo": "Límite",
    "ui.cfd.sim.residuo": "Residuo: {nome}",
    "ui.cfd.sim.monitor.pressao": "Variación de la caída de presión",
    "ui.cfd.sim.monitor.tensao": "Variación de la tensión en el objetivo",
    "ui.cfd.sim.monitor.vazao": "Caudal en la salida contra el de la entrada",
    "ui.cfd.sim.nota": "La simulación corre en segundo plano: puede cerrar esta ventana y seguir trabajando. El avance aparece en la barra de "
                       "estado y en la pestaña Gráficos, y el resultado, en el panel Mensajes. Parar guarda lo que ya se hizo.",
    "ui.cfd.sim.apagar_titulo": "Borrar el flujo calculado",
    "ui.cfd.sim.apagar_texto": "{nome} ya tiene un flujo en el disco: {resumo}. Esto lo borra, y también la erosión calculada en él, con su pared que retrocede. "
                               "¿Continuar? Para guardar los dos, duplique el análisis antes.",
    "ui.cfd.passo.preparar": "escribir los archivos del flujo",
    "ui.cfd.passo.dividir": "dividir la malla entre los procesos",
    "ui.cfd.passo.partir": "calcular el flujo de partida",
    "ui.cfd.passo.resolver": "resolver el flujo",
    "ui.cfd.passo.juntar": "juntar el resultado de los procesos",
    "ui.cfd.passo.medir": "medir y verificar el resultado",
    "ui.cfd.fechar_espera": "Esperando que el trabajo se detenga y suelte los archivos…",
    # ---- o escoamento no disco ----
    "ui.cfd.sec.fluido": "Fluido de la simulación",
    "ui.cfd.sec.escoamento": "Flujo en el disco",
    "ui.cfd.disco.situacao_escoamento": "Flujo en el disco",
    "ui.cfd.num.media": "media",
    "ui.cfd.num.menor": "menor",
    "ui.cfd.num.maior": "mayor",
    "ui.cfd.num.queda": "Caída de presión, de la entrada a la salida [Pa]",
    "ui.cfd.num.velocidade": "Mayor velocidad [m/s]",
    "ui.cfd.num.tensao": "Tensión en la pared del objetivo, {qual} [Pa]",
    "ui.cfd.num.pressao_maior": "Mayor presión, contada desde la salida [Pa]",
    "ui.cfd.num.pressao_menor": "Menor presión, contada desde la salida [Pa]",
    "ui.cfd.num.y_mais": "y⁺ calculado en la pared del objetivo, {qual} [-]",
    "ui.cfd.num.atrito": "Factor de fricción en el tramo de entrada [-]",
    "ui.cfd.num.atrito_tubo": "Factor de fricción de un tubo largo [-]",
    "ui.cfd.num.desvio_atrito": "Diferencia entre los dos [%]",
    "ui.cfd.num.densidade": "Cambio de densidad que la presión causaría [%]",
    "ui.cfd.num.mudanca": "Cambio de densidad en el corte [%]",
    "ui.cfd.num.mach": "Mayor número de Mach [-]",
    "ui.cfd.num.t_menor": "Menor temperatura [°C]",
    "ui.cfd.num.t_maior": "Mayor temperatura [°C]",
    "ui.cfd.num.p_saida": "Presión absoluta en la salida [bara]",
    "ui.cfd.num.desvio_p": "Presión de la entrada, por encima de la pedida [%]",
    "ui.cfd.num.refluxo": "Caudal que vuelve por la salida [%]",
    "ui.cfd.num.sem_refluxo": "ninguno",
    "ui.cfd.num.alongada": "Salida alargada: con {l} D aguas abajo, volvía por la salida [%]",
    "ui.cfd.num.aviso": "Aviso {n}",
    # ---- os gráficos ----
    "ui.graf.tipo.cfd_residuos": "Flujo: residuos",
    "ui.graf.tipo.cfd_monitores": "Flujo: monitores",
    "ui.graf.tipo.cfd_ao_longo": "Flujo: pared a lo largo del tubo",
    "ui.graf.cfd.sem_conta": "Calcule el análisis para ver su flujo.",
    "ui.graf.cfd.sem_escoamento": "Este análisis no tiene un flujo calculado con las entradas de ahora. Se simula en la página Simular de su "
                                  "ventana.",
    "ui.graf.cfd.simulando": "El flujo de este análisis se está simulando. El gráfico empieza con la primera iteración.",
    "ui.graf.cfd.sem_iteracoes": "El solver todavía no hizo ninguna iteración.",
    "ui.graf.cfd.sem_resultado": "Este gráfico necesita el resultado: aparece cuando la simulación termine.",
    "ui.graf.cfd.iteracao": "Iteración",
    "ui.graf.cfd.residuo": "Residuo [-]",
    "ui.graf.cfd.alvo_residuo": "límite",
    "ui.graf.cfd.eq.ux": "velocidad en x",
    "ui.graf.cfd.eq.uy": "velocidad en y",
    "ui.graf.cfd.eq.uz": "velocidad en z",
    "ui.graf.cfd.eq.p": "presión",
    "ui.graf.cfd.eq.h": "energía",
    "ui.graf.cfd.eq.k": "k, la energía de la turbulencia",
    "ui.graf.cfd.eq.omega": "ω, su disipación",
    "ui.graf.cfd.residuos_texto": "Iteración {iteracao}. El límite es {alvo}, y vale el mayor residuo de las últimas {ultimas} iteraciones:",
    "ui.graf.cfd.residuo_linha": "{nome}: {valor}",
    "ui.graf.cfd.pressao_entrada": "Presión en la entrada, contada desde la salida",
    "ui.graf.cfd.tensao_alvo": "Tensión media en el objetivo",
    "ui.graf.cfd.monitores_texto": "Iteración {iteracao}. La franja clara es la ventana de las últimas {janela} iteraciones, en la que cada "
                                   "monitor puede variar hasta {variacao} %.",
    "ui.graf.cfd.monitor_linha": "{nome}: {valor} Pa",
    "ui.graf.cfd.pressao_parede": "Presión en la pared, contada desde la salida",
    "ui.graf.cfd.tensao_parede": "Tensión en la pared",
    "ui.graf.cfd.s": "Distancia desde la entrada, en la línea central [m]",
    "ui.graf.cfd.ao_longo_texto": "Cada punto es la media alrededor del tubo, en una capa de celdas. La franja clara es el objetivo.",
    "ui.graf.cfd.ao_longo_maior": "Mayor tensión media: {tensao} Pa, a {s} m de la entrada.",
    # ---- os desenhos ----
    "ui.des.cfd.campo_velocidade": "Flujo: velocidad en el corte",
    "ui.des.cfd.campo_pressao": "Flujo: presión en el corte",
    "ui.des.cfd.campo_secao": "Flujo: velocidad en la sección",
    "ui.des.cfd.campo_tensao": "Flujo: tensión en la pared en 3D",
    "ui.des.cfd.campo_pressao_3d": "Flujo: presión en la pared en 3D",
    "ui.des.cfd.campo_y_mais": "Flujo: y⁺ en la pared en 3D",
    "ui.des.titulo_cfd.campo_velocidade": "Velocidad alrededor del objetivo, en el corte por el eje. Objetivo: {alvo}",
    "ui.des.titulo_cfd.campo_pressao": "Presión alrededor del objetivo, en el corte por el eje. Objetivo: {alvo}",
    "ui.des.titulo_cfd.campo_secao": "Velocidad en la sección del medio del objetivo. Objetivo: {alvo}",
    "ui.des.titulo_cfd.campo_tensao": "Tensión en la pared en 3D. Objetivo: {alvo}",
    "ui.des.titulo_cfd.campo_pressao_3d": "Presión en la pared en 3D. Objetivo: {alvo}",
    "ui.des.titulo_cfd.campo_y_mais": "y⁺ calculado en la pared en 3D. Objetivo: {alvo}",
    "des.leg.cfd.velocidade": "Velocidad",
    "des.leg.cfd.velocidade_minima": "Menor velocidad en el dibujo",
    "des.leg.cfd.velocidade_maxima": "Mayor velocidad en el dibujo",
    "des.leg.cfd.pressao": "Presión, contada desde la salida",
    "des.leg.cfd.pressao_minima": "Menor presión en el dibujo",
    "des.leg.cfd.pressao_maxima": "Mayor presión en el dibujo",
    "des.leg.cfd.pressao_parede": "Presión en la pared, contada desde la salida",
    "des.leg.cfd.pressao_parede_minima": "Menor presión en la pared del dibujo",
    "des.leg.cfd.pressao_parede_maxima": "Mayor presión en la pared del dibujo",
    "des.leg.cfd.tensao": "Tensión en la pared",
    "des.leg.cfd.tensao_minima": "Menor tensión en el dibujo",
    "des.leg.cfd.tensao_maxima": "Mayor tensión en el dibujo",
    "des.leg.cfd.y_calculado": "y⁺ en el centro de la primera celda",
    "des.leg.cfd.y_calculado_minima": "Menor y⁺ en el dibujo",
    "des.leg.cfd.y_calculado_maxima": "Mayor y⁺ en el dibujo",
    "des.nota.cfd_campo_corte": "A escala, en un plano que pasa por el eje del tubo y por una línea de la malla. El valor de cada cara "
                                "dibujada es la media de las dos celdas que la tocan. Rojo: la pared del objetivo.",
    "des.nota.cfd_campo_esticado": "La línea central del objetivo no cabe en un plano que pase por una línea de la malla: aparece estirada, con "
                                   "el codo recto. El valor de cada cara dibujada es la media de las dos celdas que la tocan. "
                                   "Rojo: la pared del objetivo.",
    "des.nota.cfd_campo_secao": "El valor de cada cara de la sección es la media de las dos capas de celdas que la tocan.",
    "des.nota.cfd_campo_cortado": "En el núcleo de la sección, el valor de cada cara es la media de las dos capas de celdas que la tocan; junto a los flejes, "
                                  "es el de la celda que el plano corta.",
    "des.nota.cfd_pressao": "La presión es la diferencia con la de la salida, sin el peso de la columna de fluido.",
    "des3d.nota.cfd_campo": "El campo es el calculado en cada cara de la pared.",
    # ---- os avisos ----
    "aviso.cfd.laminar_re_alto": "El número de Reynolds llega a {re} y el modelo elegido es el laminar: por encima de {maximo} el flujo en un "
                                 "tubo deja de ser laminar.",
    "aviso.cfd.turbulento_re_baixo": "El número de Reynolds baja a {re} y el modelo es el turbulento: por debajo de {minimo} la turbulencia "
                                     "todavía no está desarrollada, y ni él ni el laminar describen bien el flujo.",
    "aviso.cfd.sem_mach": "No se sabe si la densidad del fluido se puede tratar como constante, porque falta la presión. Indíquela en la "
                          "página Flujo.",
    "aviso.cfd.mach": "El número de Mach de la mezcla llega a {mach}, por encima de {maximo}: la densidad del fluido cambia a lo largo del "
                      "flujo, y la simulación la trata como constante. En la página Flujo está la opción en la que ella cambia.",
    "aviso.cfd.compressivel_sem_gas": "El fluido del análisis de base no tiene gas: su densidad no cambia, y la simulación la trata como constante.",
    "aviso.cfd.massa_molar": "Con esta presión y esta temperatura, la densidad del gas del análisis de base da una masa molar sobre el factor de compresibilidad de {valor} kg/kmol. "
                             "En un gas natural queda entre {minimo} y {maximo}: revise la presión, la temperatura y la densidad del gas.",
    "aviso.cfd.som_no_corte": "El gas llegaría a la velocidad del sonido a {s} m de la entrada del corte, que tiene {comprimento} m, solo con la fricción de la "
                              "pared: con esta presión en la entrada, el caudal no debería pasar. Revise la presión, el caudal y los diámetros.",
    "aviso.cfd.perto_do_som": "El número de Mach llega a {mach} solo con la fricción de la pared, y en ese lugar el caudal podría crecer como máximo "
                              "{folga} %. Las curvas, las tes y las esquinas gastan parte de ese margen, y el caudal puede no pasar.",
    "aviso.cfd.peso_do_fluido": "El peso del fluido cambiaría su densidad en {valor} % entre el punto más bajo y el más alto del corte, más que el {maximo} % "
                                "aceptado, y la simulación no lo cuenta. Un corte más corto en vertical reduce esa diferencia.",
    "aviso.cfd.transonico": "El número de Mach llega a {mach}: hay un lugar en el que el gas pasa de la velocidad del sonido, y su vuelta a una velocidad "
                            "menor es un choque, que la malla reparte en algunas celdas.",
    "aviso.cfd.pressao_da_entrada": "La presión en la entrada quedó a {desvio} % de la pedida, más que {maximo} %: continúe la simulación.",
    "aviso.cfd.nao_assentou": "El flujo no se asentó: en las últimas {janela} iteraciones, la caída de presión todavía varió {pressao} % y la "
                              "tensión media en el objetivo, {tensao} %. Los números y los dibujos son los de la última iteración, y la "
                              "siguiente daría otros. Continúe la simulación. Si la variación no baja, el propio flujo puede oscilar, como "
                              "en una te con la pierna ciega corta, y una simulación permanente no lo representa.",
    "aviso.cfd.energia": "En un lugar de la malla, el fluido tiene {vezes} veces la energía con la que entró, a {velocidade} m/s. Sin una bomba, ningún fluido la gana: "
                         "es un error de la simulación, y el flujo y la erosión cerca de allí no son de confianza. Vea si convergió; si es así, refine la "
                         "malla, en la página Malla, y simule de nuevo.",
    "aviso.cfd.refluxo": "El fluido vuelve por la salida: {parte} % del caudal. La salida está demasiado cerca de lo que perturba el flujo. "
                         "Aumente la longitud aguas abajo o deje que el programa la alargue, en la página Flujo.",
    "aviso.cfd.atrito": "El factor de fricción calculado en el tramo de entrada ({calculado}) está a {desvio} % del de un tubo largo ({tubo}), "
                        "más que el {maximo} % aceptado: la malla junto a la pared no sirve, o la cuenta todavía no convergió.",
    "aviso.cfd.y_calculado_baixo": "El y⁺ medio calculado en la pared del objetivo ({valor}) es menor que {minimo}: la primera celda queda "
                                   "antes de la región logarítmica. Aumente su altura.",
    "aviso.cfd.y_calculado_alto": "El y⁺ medio calculado en la pared del objetivo ({valor}) pasa de {teto}, donde la región logarítmica termina "
                                  "en el lugar más estrecho. Disminuya la altura de la primera celda.",
    "aviso.cfd.densidade": "La diferencia de presión calculada cambiaría la densidad del fluido en {valor} %, más que el {maximo} % "
                           "aceptado: la simulación la trata como constante. En la página Flujo está la opción en la que ella cambia.",
    "aviso.cfd.sem_fluido": "Este flujo no se simula. {motivo} El corte y las longitudes siguen valiendo.",
    # ---- os erros ----
    "erro.cfd.divergiu": "El flujo divergió en la iteración {iteracao}: los valores crecieron sin límite. Disminuya la relajación de la presión "
                         "y de la velocidad, en la página Flujo, y empiece de cero. El texto del solver está en {log}.",
    "erro.cfd.compressivel_sem_pressao": "Falta la presión en la entrada: con la densidad que cambia, indíquela en la página Flujo.",
    "erro.cfd.compressivel_sem_temperatura": "Falta la temperatura en la entrada: con la densidad que cambia, indíquela en la página Flujo.",
    "erro.cfd.compressivel_calor": "El calor específico de la mezcla a presión constante, {cp} J/(kg·K), no pasa del que la densidad del gas pide, {r} J/(kg·K): "
                                   "revise la densidad del gas, la presión, la temperatura y los calores específicos.",
    "erro.cfd.entrada_sonica": "El fluido ya entraría a {mach} veces la velocidad del sonido: el caudal no pasa por este tubo a esta presión.",
    "erro.cfd.garganta_sonica": "El caudal no pasa en el lugar más estrecho: pide {pedida} veces el caudal por área de la entrada, y a la velocidad del sonido "
                                "caben {cabe}.",
    "erro.cfd.vazao_nao_passa": "El caudal no pasa por el corte: con la salida ya a la velocidad del sonido, la presión de la entrada subió a "
                                "{entrada} bara, por encima "
                                "de los {pedida} bara pedidos, y seguía subiendo en la iteración {iteracao}. Aumente la presión o disminuya el caudal.",
    "erro.cfd.divergiu_no_tempo": "El flujo en el tiempo divergió en {instante} s: los valores crecieron sin límite. Disminuya el número de Courant o aumente "
                                  "las vueltas de cada paso, y vuelva a empezar. El texto del solver está en {log}.",
    "erro.cfd.sem_escoamento_no_tempo": "El flujo en el tiempo de este análisis aún no se ha simulado, o es de otras entradas. Simúlelo antes de lanzar las "
                                        "partículas.",
    "erro.cfd.processos_demais": "{n} procesos son demasiados para esta malla: se divide en hasta {maximo}.",
    "erro.cfd.sem_mpi": "No se encontró el programa mpirun del solver, y sin él la simulación solo corre en 1 proceso. Instale el MPI del "
                        "solver o elija 1 proceso.",
    "erro.cfd.sem_mpi_windows": "No se encontró el MS-MPI, y el solver no corre sin él. Instálelo con el msmpisetup.exe de Microsoft.",
    "erro.cfd.medida_curta": "La medida con {n} proceso(s) terminó demasiado rápido para saber el tiempo de una iteración: en una malla de este "
                             "tamaño, cualquier número sirve.",
    "erro.cfd.medir_sem_malha": "La medida corre en la malla de este análisis, y ella todavía no está lista en el disco. Génerela antes, en la "
                                "página Generar.",
    # ---- o painel Mensagens ----
    "ui.log.cfd.simulando": "Flujo de {nome}: empezó la simulación de {n} celdas en {processos} proceso(s), en {pasta}.",
    "ui.log.cfd.simulado": "Flujo de {nome}: {fim}. Carpeta: {pasta}.",
    "ui.log.cfd.simulacao_falhou": "Flujo de {nome}: la simulación falló. {motivo}",
    "ui.log.cfd.simulacao_parada": "Flujo de {nome}: la simulación se detuvo antes de haber un resultado. Lo que había antes en el disco sigue "
                                   "allí.",
    "ui.log.cfd.alongada": "Flujo de {nome}: {refluxo} % del caudal volvía por la salida. La longitud aguas abajo pasó a {l} D, y la simulación "
                           "sigue.",
    "ui.log.cfd.alongada_fora": "Flujo de {nome}: el análisis cambió desde el comienzo de la simulación, y su longitud aguas abajo quedó como "
                                "estaba. La de la simulación es {l} D.",
    "ui.log.cfd.medida": "Procesos para el solver: {n}. Medidas: {medidas}.",
    "ui.log.cfd.medida_parada": "{nome}: interrumpida.",
}
