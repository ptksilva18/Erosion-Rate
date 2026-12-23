"""Textos em espanhol das análises de ensaio, de sonda, de gestão de areia e de diagnóstico de choke. As mesmas chaves e
os mesmos campos de pt_analises.py e en_analises.py; idiomas/__init__.py junta esta tabela à de es.py."""

TEXTOS: dict[str, str] = {
    # ---- os menus e os tipos ----
    "ui.acao.ensaio_material": "Nuevo análisis de ensayo de material (K y n)…",
    "ui.acao.sonda_inversa": "Nuevo análisis de caudal de arena por la sonda…",
    "ui.acao.gestao_areia": "Nuevo análisis de gestión de arena…",
    "ui.acao.choke_diagnostico": "Nuevo análisis de diagnóstico de falla del estrangulador…",
    "ui.analise.tipo.ensaio_material": "Ensayo de material",
    "ui.analise.tipo.sonda_inversa": "Arena por la sonda",
    "ui.analise.tipo.gestao_areia": "Gestión de arena",
    "ui.analise.tipo.choke_diagnostico": "Diagnóstico del estrangulador",
    "ui.graf.sem_conta": "Calcule este análisis ({tipo}) para ver su gráfico: Editar entradas…, después Calcular.",
    "ui.des.nota_base": "El dibujo es el del componente del análisis de erosión base ({nome}).",
    "unidade.m3_ano": "m³/año",
    # ---- o ensaio de material ----
    "ui.ens.titulo": "Ensayo de material: ajuste de K y n",
    "ui.ens.grupo.pontos": "Puntos del ensayo",
    "ui.ens.col.u_p": "U_p [m/s]",
    "ui.ens.col.e": "E [kg/kg]",
    "ui.ens.adicionar": "Añadir velocidad",
    "ui.ens.inserir": "Insertar velocidad",
    "ui.ens.remover": "Quitar velocidad",
    "ui.ens.nota_pontos": "Para cada velocidad de impacto U_p, la pérdida de masa del material dividida por la masa de "
                          "arena que lo golpeó, E en kg/kg (1 mg/g = 0.001 kg/kg). Mida en el ángulo en que F(α) = 1: "
                          "90° en un material frágil, cerca de 35° en uno dúctil. En uno dúctil, la pérdida a 90° sirve "
                          "para el n, pero da un K 40 % más bajo que el correcto. Use por lo menos tres velocidades bien "
                          "espaciadas (por ejemplo 20, 50 y 200 m/s), con la misma arena y el mismo ángulo. Punto "
                          "decimal, sin separador de miles.",
    "ui.ens.grupo.comparacao": "Comparación",
    "ui.ens.material": "Material de la biblioteca:",
    "ui.ens.nota": "El n es la media de las pendientes de ln E frente a ln U_p entre velocidades vecinas, y el K, la media "
                   "de E / U_p^n. El ajuste no cambia la biblioteca de materiales. Un análisis de erosión usa este K y "
                   "este n cuando su material es el Material del usuario y el K y el n vienen de este análisis de ensayo.",
    "ui.ens.sec.ajuste": "Ajuste",
    "ui.ens.sec.ajustada": "Pérdida ajustada K·U_p^n [kg/kg]",
    "ui.ens.sec.razao": "Pérdida medida / ajustada [-]",
    "ui.ens.sec.razao_ref": "Pérdida medida / material de la biblioteca [-]",
    "ui.ens.sec.local": "Exponente entre velocidades vecinas [-]",
    "ui.ens.res.n": "Exponente de velocidad n [-]",
    "ui.ens.res.k": "Constante de erosión K [(m/s)^−n]",
    "ui.ens.res.n_ref": "n de la biblioteca [-]: {material}",
    "ui.ens.res.k_ref": "K de la biblioteca [(m/s)^−n]: {material}",
    "ui.ens.res.ponto": "U_p = {u!r} m/s",
    "ui.ens.res.par": "De {de!r} a {ate!r} m/s",
    "ui.ens.prop.u_p": "Punto {n}, U_p:",
    "ui.ens.prop.e": "Punto {n}, E:",
    "ui.graf.tipo.ensaio_curva": "Ensayo: pérdida frente a la velocidad de impacto",
    "ui.ens.eixo_x": "Velocidad de impacto U_p [m/s]",
    "ui.ens.eixo_y": "Pérdida de masa E [kg/kg]",
    "ui.ens.leg.medida": "Ensayo",
    "ui.ens.leg.ajuste": "Ajuste K·U_p^n",
    "ui.ens.leg.ref": "Biblioteca: {material}",
    "ui.ens.graf.ajuste": "Ajuste: n = {n!r}, K = {k!r} (m/s)^−n, con ensayos de {inicio!r} a {fim!r} m/s.",
    "ui.ens.graf.ref": "Biblioteca, {material}: n = {n!r}, K = {k!r} (m/s)^−n. Las dos curvas valen para F(α) = 1.",
    # ---- o material do usuário na análise de erosão ----
    "material.usuario": "Material del usuario",
    "ui.campo.mat_fonte": "K y n del material:",
    "ui.campo.mat_ensaio": "Análisis de ensayo:",
    "ui.campo.mat_k": "Constante de erosión K:",
    "ui.campo.mat_n": "Exponente de velocidad n:",
    "ui.campo.mat_rho_t": "Densidad del material:",
    "ui.campo.mat_ductilidade": "Curva de ángulo F(α):",
    "ui.ero.mat_fonte.digitados": "escritos aquí",
    "ui.ero.mat_fonte.ensaio": "de un análisis de ensayo del proyecto",
    "ui.ero.mat_sem_ensaio": "ninguno en el proyecto",
    "ui.ero.ductilidade.ductil": "dúctil",
    "ui.ero.ductilidade.fragil": "frágil",
    "ui.ero.mat_nota": "El K es el del ángulo en que F(α) = 1: 90° en un material frágil, cerca de 35° en uno dúctil. En "
                       "uno dúctil, un K medido a 90° da una erosión 40 % más baja que la correcta. El K y el n valen para "
                       "la arena del ensayo.",
    "inter.n": "Exponente de velocidad del material n",
    "inter.rho_t": "Densidad del material ρ_t",
    "aviso.material.angulo": "El K del material del usuario tiene que ser el del ángulo en que F(α) = 1 (cerca de 35° en un "
                             "material dúctil). Un K medido a 90° da una erosión 40 % más baja que la correcta.",
    "aviso.material.fora_do_ensaio": "La velocidad de impacto {u_p!r} m/s está fuera de las velocidades del ensayo del "
                                     "material ({inicio!r} a {fim!r} m/s): la pérdida en ella es una extrapolación del "
                                     "ajuste.",
    "aviso.material.angulo_fragil": "El K del material del usuario tiene que ser el del ángulo en que F(α) = 1 (90° en un "
                                    "material frágil). Un K medido a 30° da un tercio de la erosión correcta.",
    "aviso.modelo_so_aco_usuario": "Este modelo se estableció para acero: compruebe si el material del usuario es un "
                                   "acero.",
    "aviso.agente_so_aco_usuario": "Para {agente}, solo hay orientación sobre acero: compruebe si el material del usuario es "
                                   "un acero.",
    # ---- la corrección del tamaño del grano en la curva ----
    "aviso.curva_correcao_grao": "La corrección del tamaño del grano divide la erosión de esta curva por {reducao!r}, como si la "
                                 "arena acompañara al fluido. Aquí un grano recorre {parada_d!r} diámetros antes de detenerse en "
                                 "el fluido, y por eso choca con la curva. En ensayos publicados con aire y arena en esta "
                                 "condición, la erosión medida fue de 13 a 65 veces la de esta fórmula: el número mostrado puede "
                                 "estar muy por debajo del real.",
    # ---- as equações sem K: o tubo reto e o lado a jusante da solda ----
    "aviso.equacao_de_aco": "La ecuación de este componente es la de una tubería de acero y no usa el K del material. Con "
                            "«{material}», el número mostrado sigue siendo el del acero. A la velocidad de este cálculo, la "
                            "pérdida de ese material es la de un acero.",
    "aviso.equacao_de_aco_baixa": "La ecuación de este componente es la de una tubería de acero y no usa el K del material. "
                                  "Con «{material}», el número mostrado sigue siendo el del acero. Con el mismo impacto, a la "
                                  "velocidad de este cálculo, ese material pierde más espesor que el acero: la erosión "
                                  "esperada es mayor que la mostrada.",
    "aviso.equacao_de_aco_alta": "La ecuación de este componente es la de una tubería de acero y no usa el K del material. "
                                 "Con «{material}», el número mostrado sigue siendo el del acero. Con el mismo impacto, a la "
                                 "velocidad de este cálculo, ese material pierde menos espesor que el acero: la erosión "
                                 "esperada es menor que la mostrada.",
    "aviso.equacao_de_aco_fragil": "La ecuación de este componente es la de una tubería de acero y no usa el K del material. "
                                   "Con «{material}», el número mostrado sigue siendo el del acero. La pérdida de un material "
                                   "frágil cambia con el ángulo de impacto de otro modo, y la ecuación no da ese ángulo: el "
                                   "programa no dice hacia qué lado yerra el número.",
    "aviso.equacao_de_aco_usuario": "La ecuación de este componente es la de una tubería de acero y no usa el K del "
                                    "material: el número mostrado es el del acero. Compruebe si el material del usuario es "
                                    "un acero: si no lo es, el programa no dice hacia qué lado yerra el número.",
    "aviso.equacao_de_quartzo_baixa": "La ecuación de este componente es la de la arena de cuarzo y no usa el K del agente. "
                                      "Con {agente}, el acero se erosiona más que con cuarzo (K = {k!r}, contra "
                                      "{k_quartzo!r}): en una tubería de acero, la erosión esperada es mayor que la "
                                      "mostrada.",
    "aviso.equacao_de_quartzo_alta": "La ecuación de este componente es la de la arena de cuarzo y no usa el K del agente. "
                                     "Con {agente}, el acero se erosiona menos que con cuarzo (K = {k!r}, contra "
                                     "{k_quartzo!r}): en una tubería de acero, la erosión esperada es menor que la "
                                     "mostrada.",
    "erro.material.falta": "El material del usuario necesita {nome}.",
    "erro.material.sem_ensaio": "Elija el análisis de ensayo de donde vienen el K y el n del material (cree uno en "
                                "Herramientas → Nuevo análisis de ensayo de material (K y n)…).",
    "erro.material.um_ensaio": "El K y el n del material tienen que venir de exactamente un análisis de ensayo (el "
                               "análisis depende de {n}).",
    "erro.material.ensaio_tipo": "El K y el n del material tienen que venir de un análisis de ensayo de material del "
                                 "proyecto.",
    "erro.material.ensaio_nao_calculado": "Faltan el K y el n del material: el análisis de ensayo de donde vienen no está "
                                          "calculado (recalcúlelo o corrija sus entradas) o no se eligió.",
    # ---- a vazão de areia pela sonda ----
    "ui.sin.titulo": "Caudal de arena por la sonda de erosión",
    "ui.sin.sem_base": "El proyecto aún no tiene un análisis de erosión de sonda: cree uno en Herramientas → Nuevo "
                       "análisis de erosión… con el componente Sonda intrusiva de erosión.",
    "ui.sin.nota_base": "Vienen del análisis de erosión base: la tubería, el flujo, la partícula, el material y el ángulo "
                        "de la sonda. La carga de arena escrita en la base no entra en el cálculo: solo se compara con la "
                        "deducida.",
    "ui.sin.grupo.medida": "Medida de la sonda",
    "ui.sin.e_medida": "Pérdida de espesor medida:",
    "ui.sin.nota": "La arena deducida es la que, en el análisis base, da exactamente la pérdida medida. No use el resultado "
                   "con el flujo por debajo de 5 m/s: la distribución de la arena en la sección de la tubería es incierta. "
                   "El cálculo supone la arena distribuida por igual en la sección: compruebe si la orientación de la "
                   "tubería y el tramo antes de la sonda lo permiten.",
    "ui.sin.sec.areia": "Arena deducida",
    "ui.sin.sec.conferencia": "Comprobación: la base con la arena deducida",
    "ui.sin.res.areia": "Arena deducida",
    "ui.sin.res.base": "Arena escrita en la base",
    "ui.sin.res.razao": "Arena deducida / escrita en la base [-]",
    "ui.graf.tipo.sonda_curva": "Sonda: arena deducida frente a la velocidad",
    "ui.sin.leg.curva": "Arena que da la pérdida medida",
    "ui.sin.leg.limite": "Menor velocidad para usar la sonda ({limite!r} m/s)",
    "ui.sin.graf.ponto": "Punto de operación: V_m = {v!r} m/s, pérdida medida de {e!r} mm/año, arena deducida de {ton!r} "
                         "t/año.",
    "ui.sin.graf.nota": "La curva mantiene la pérdida medida y la mezcla de la base y cambia solo la velocidad, con todos "
                        "los caudales en la misma proporción.",
    "ui.sin.graf.abaixo": "La velocidad de la base está por debajo de {limite!r} m/s: la arena deducida no debe usarse.",
    # ---- a gestão de areia ----
    "ui.ges.titulo": "Gestión de arena",
    "ui.ges.aba.areia": "Arena aceptable",
    "ui.ges.aba.risco": "Riesgo y salvaguardas",
    "ui.ges.sem_base": "El proyecto aún no tiene un análisis de erosión que sirva de base: cree uno en Herramientas → "
                       "Nuevo análisis de erosión…, con cualquier componente menos la sonda.",
    "ui.ges.nota_base": "Vienen del análisis de erosión base: la pérdida por tonelada de arena del componente, la velocidad "
                        "del flujo y la arena producida hoy. Use el componente más crítico de la línea.",
    "ui.ges.grupo.erosao": "Erosión aceptable",
    "ui.ges.e_adm": "Sobreespesor de erosión:",
    "ui.ges.vida": "Vida restante:",
    "ui.ges.nota_erosao": "Use el sobreespesor que todavía queda hoy, sin la parte que la erosión ya gastó, con la vida que "
                          "todavía falta.",
    "ui.ges.grupo.capacidade": "Capacidad de tratar la arena",
    "ui.ges.capacidade": "Capacidad:",
    "ui.ges.capacidade.nao_informada": "No informada",
    "ui.ges.capacidade.por_ano": "Volumen por año",
    "ui.ges.capacidade.por_acumulo": "Volumen acumulado entre remociones",
    "ui.ges.volume_ano": "Volumen de arena por año:",
    "ui.ges.volume_acumulo": "Volumen aceptado antes de remover:",
    "ui.ges.intervalo": "Intervalo entre remociones:",
    "ui.ges.rho_saturada": "Densidad de la arena saturada de agua:",
    "ui.ges.rho_agua": "Densidad del agua:",
    "ui.ges.nota_capacidade": "El volumen es el de la arena asentada en el recipiente, saturada de agua. La masa de arena "
                              "seca sale del balance de volúmenes entre los granos y el agua. Si el recipiente recibe otros "
                              "pozos o líneas, informe solo la parte de la capacidad que corresponde a esta línea.",
    "ui.ges.grupo.risco": "Nivel de riesgo",
    "ui.ges.risco_sem": "Sin las salvaguardas:",
    "ui.ges.risco_com": "Con las salvaguardas:",
    "ui.ges.risco.nao_avaliado": "No evaluado",
    "ui.ges.risco.baixo": "Bajo",
    "ui.ges.risco.medio": "Medio",
    "ui.ges.risco.alto": "Alto",
    "ui.ges.nota_risco": "El nivel de riesgo es su evaluación: depende de las consecuencias de una falla y de los "
                         "criterios de la operación, que el programa no conoce. El programa solo comprueba si las "
                         "respuestas concuerdan entre sí y con la clase de servicio calculada.",
    "ui.ges.grupo.salvaguardas": "Salvaguardas en uso",
    "ui.ges.salvaguarda.controle_mecanico": "Contención mecánica de la arena en el pozo",
    "ui.ges.salvaguarda.controle_drawdown": "Control del diferencial de presión del pozo (drawdown)",
    "ui.ges.salvaguarda.elevacao_artificial": "Levantamiento artificial ajustado para la arena",
    "ui.ges.salvaguarda.teste_valvulas": "Prueba periódica de las válvulas críticas de seguridad",
    "ui.ges.salvaguarda.monitor_areia": "Medición continua de la arena producida",
    "ui.ges.salvaguarda.amostragem": "Muestreo puntual de la arena producida",
    "ui.ges.salvaguarda.modelo_erosao": "Cálculo de erosión con un modelo",
    "ui.ges.salvaguarda.monitor_erosao": "Medición continua de la erosión (sondas)",
    "ui.ges.salvaguarda.controle_velocidade": "Control de la velocidad del flujo por cálculo",
    "ui.ges.salvaguarda.monitor_choke": "Seguimiento del estado y de la operación del estrangulador",
    "ui.ges.salvaguarda.acumulo_vasos": "Medición de la arena acumulada en los recipientes",
    "ui.ges.salvaguarda.desareador": "Separador de arena en el cabezal del pozo o en la línea",
    "ui.ges.salvaguarda.remocao_vasos": "Remoción de la arena de los recipientes",
    "ui.ges.salvaguarda.velocidade_liquidos": "Control de la velocidad en las líneas de líquido tratado",
    "ui.ges.salvaguarda.pig": "Paso de pig o lavado de las líneas de producción",
    "ui.ges.salvaguarda.ndt_online": "Medición de espesor en operación",
    "ui.ges.salvaguarda.inspecao": "Inspección programada",
    "ui.ges.sec.areia": "Arena aceptable",
    "ui.ges.sec.capacidade": "Capacidad",
    "ui.ges.sec.risco": "Riesgo y salvaguardas",
    "ui.ges.res.aceitavel": "Arena aceptable",
    "ui.ges.res.limite": "Lo que limita",
    "ui.ges.limite.erosao": "La erosión",
    "ui.ges.limite.capacidade": "La capacidad de tratar la arena",
    "ui.ges.limite.nenhum": "Nada limita",
    "ui.ges.res.atual": "Arena del análisis base",
    "ui.ges.res.utilizacao": "Arena de la base / aceptable [-]",
    "ui.ges.res.erosao": "Arena aceptada por la erosión",
    "ui.ges.res.capacidade": "Arena aceptada por la capacidad",
    "ui.ges.res.taxa": "Pérdida anual aceptable",
    "ui.ges.res.vida": "Vida con la arena de la base",
    "ui.ges.res.vida_infinita": "Sin fin: la pérdida no avanza",
    "ui.ges.res.v": "Velocidad del flujo",
    "ui.ges.res.classe": "Clase de servicio erosivo",
    "ui.ges.classe": "Clase {n} (de {inicio!r} a {fim!r} m/s)",
    "ui.ges.classe_acima": "Por encima de la última clase ({fim!r} m/s)",
    "ui.ges.res.potencial": "Potencial de erosión de la clase, en orden de magnitud (clase 1 = 1) [-]",
    "ui.ges.res.volume": "Volumen de arena asentada",
    "ui.ges.res.rho_seca": "Arena seca por volumen asentado [kg/m³]",
    "ui.ges.res.salvaguardas": "Salvaguardas marcadas",
    "ui.ges.nenhuma": "Ninguna",
    "ui.graf.tipo.gestao_curva": "Arena aceptable frente a la velocidad",
    "ui.ges.eixo_x": "Velocidad del flujo [m/s]",
    "ui.ges.eixo_y": "Arena",
    "ui.ges.leg.erosao": "Aceptada por la erosión",
    "ui.ges.leg.capacidade": "Aceptada por la capacidad",
    "ui.ges.leg.atual": "Arena del análisis base",
    "ui.ges.leg.classes": "Límites de las clases de servicio",
    "ui.ges.graf.ponto": "Punto de operación: V = {v!r} m/s con {atual!r} t/año de arena; aceptable, {aceitavel!r} t/año.",
    "ui.ges.graf.sem_limite": "Punto de operación: V = {v!r} m/s con {atual!r} t/año de arena; nada limita la arena.",
    "ui.ges.graf.sem_areia": "Sin arena en el análisis base: el punto de operación no aparece en la escala logarítmica.",
    "ui.ges.graf.nota": "La curva mantiene la mezcla de la base y cambia solo la velocidad, con todos los caudales en la "
                        "misma proporción.",
    # ---- o diagnóstico de falha de choke ----
    "ui.dgc.titulo": "Diagnóstico de falla del estrangulador",
    "ui.dgc.grupo.sintomas": "Lo que se observó",
    "ui.dgc.sintoma.nao_abre": "El estrangulador no llega a abrir por completo",
    "ui.dgc.sintoma.nao_fecha": "El estrangulador no llega a cerrar",
    "ui.dgc.sintoma.vazao_fechado": "Pasa caudal con el estrangulador cerrado",
    "ui.dgc.sintoma.vazao_menor": "Caudal menor que el calculado para la caída de presión",
    "ui.dgc.sintoma.vazao_maior": "Caudal mayor que el calculado para la caída de presión",
    "ui.dgc.sintoma.vazamento": "Fuga hacia afuera",
    "ui.dgc.nota": "Las causas aparecen en el orden de cuántos síntomas marcados explica cada una. Es una lectura de una "
                   "tabla de orientación, no una probabilidad: confirme la causa con la inspección del estrangulador.",
    "ui.dgc.nota_abertura": "Si la causa es la erosión de los internos, el análisis de apertura mínima del estrangulador da "
                            "la menor apertura recomendada para la caída de presión y la carga de arena.",
    "ui.dgc.causa.acionamento": "Falla mecánica del accionamiento",
    "ui.dgc.causa.colapso_gaiola": "Colapso de la jaula o de la boquilla",
    "ui.dgc.causa.erosao_corpo": "Erosión del cuerpo o de la brida",
    "ui.dgc.causa.objeto_preso": "Objeto extraño atascado en la jaula, que traba la camisa o el obturador",
    "ui.dgc.causa.erosao_furos": "Erosión de los orificios de la jaula",
    "ui.dgc.causa.erosao_sede": "Erosión de la punta del obturador o de la camisa, o del asiento",
    "ui.dgc.causa.entupimento_gaiola": "Obstrucción de la jaula o de la boquilla",
    "ui.dgc.causa.entupimento_equilibrio": "Obstrucción de la cámara de equilibrio de presión",
    "ui.dgc.causa.fratura_fragil": "Fractura frágil de la punta del obturador o de la jaula",
    "ui.dgc.causa.areia_vedacoes": "Daño de la arena en el sello de equilibrio o en las superficies de sello móviles",
    "ui.dgc.origem.material_fragil": "tenacidad baja del material",
    "ui.dgc.origem.carga_acionamento": "carga alta del accionamiento",
    "ui.dgc.origem.impacto": "impacto de un objeto pesado",
    "ui.dgc.origem.corpo_pequeno": "cuerpo del estrangulador demasiado pequeño",
    "ui.dgc.origem.vazao_alta": "caudal alto",
    "ui.dgc.origem.p_montante_baixa": "presión aguas arriba baja",
    "ui.dgc.origem.areia_alta": "carga de arena alta",
    "ui.dgc.origem.furos_pequenos": "orificios de la jaula demasiado pequeños",
    "ui.dgc.origem.limpeza_poco": "limpieza mal hecha del pozo",
    "ui.dgc.origem.abertura_baixa": "operación con poca apertura",
    "ui.dgc.origem.queda_alta": "caída de presión alta",
    "ui.dgc.origem.fluido_leve": "densidad baja del fluido",
    "ui.dgc.origem.carboneto_ruim": "carburo de tungsteno de mala calidad",
    "ui.dgc.origem.areia_no_equilibrio": "arena que sube por los orificios de equilibrio de presión",
    "ui.dgc.origem.vibracao": "vibración",
    "ui.dgc.origem.choque_termico": "choque térmico",
    "ui.dgc.col.item": "Ítem",
    "ui.dgc.col.resultado": "Resultado",
    "ui.dgc.sec.causas": "Causas",
    "ui.dgc.res.conta": "explica {n} de {total} síntomas",
    "ui.dgc.res.conta_possivel": "explica {n} de {total} síntomas ({possiveis} solo como posible)",
    "ui.dgc.res.explica": "Explica",
    "ui.dgc.res.nao_explica": "No explica",
    "ui.dgc.res.conferir": "Compruebe también",
    "ui.dgc.res.origens": "Orígenes típicos",
    "ui.dgc.res.sem_origem": "la tabla de orientación no los da",
    "ui.dgc.res.possivel": "{sintoma} (posible)",
    "ui.dgc.prop.sintoma": "Síntoma {n}",
    # ---- os avisos ----
    "aviso.ensaio.poucas_velocidades": "El ajuste usa {n} velocidades de impacto; se recomiendan por lo menos {minimo}.",
    "aviso.ensaio.n_nao_positivo": "El exponente ajustado es n = {n!r}: la pérdida no crece con la velocidad. Revise los "
                                   "datos del ensayo.",
    "aviso.ensaio.perda_alta": "La mayor pérdida es {valor!r} kg/kg, por encima de {maximo!r} kg/kg: el material perdió "
                               "más masa que la arena que lo golpeó. Revise la unidad de los datos (1 mg/g = 0.001 "
                               "kg/kg).",
    "aviso.sonda_inversa.f_conservador": "El análisis base usa F(α) = 1, conservador para la erosión, pero no para la arena "
                                         "deducida: sale {deduzida!r} t/año. Con el F(α) de la curva, {f!r}, la misma "
                                         "pérdida medida da {da_curva!r} t/año. Desmarque F(α) = 1 en el análisis base.",
    "aviso.gestao.acima": "La arena del análisis base, {atual!r} t/año, supera la aceptable, {aceitavel!r} t/año.",
    "aviso.gestao.sem_capacidade": "No se informó la capacidad de tratar la arena: solo la erosión limita la arena "
                                   "aceptable.",
    "aviso.gestao.e_adm_pequena": "El sobreespesor de erosión de {valor!r} mm es menor que {minimo!r} mm, el menor "
                                  "recomendado para tubería de acero (la medida de espesor no es más precisa que eso).",
    "aviso.gestao.fabricante": "El sobreespesor de erosión del componente {componente} tiene que venir del fabricante o de "
                               "un criterio de integridad propio.",
    "aviso.gestao.carcaca_acima": "El sobreespesor de erosión de {valor!r} mm supera la erosión tolerable de la carcasa, "
                                  "{toleravel!r} mm por el espesor del fleje del análisis base: la arena aceptable sale "
                                  "demasiado alta. Use la tolerable, a menos que el fabricante dé otra.",
    "aviso.gestao.carcaca_sem_fita": "El análisis base no trae el espesor del fleje de la carcasa, y el sobreespesor no se "
                                     "comprobó. Sin un valor del fabricante, no debe pasar de {fracao!r} veces el espesor "
                                     "del fleje.",
    "aviso.gestao.solda_face": "La erosión en la cara de la soldadura redondea la soldadura y en general no limita la línea: "
                               "compruebe también el lado aguas abajo de la soldadura y el componente más crítico.",
    "aviso.gestao.acima_das_classes": "La velocidad de {valor!r} m/s supera la última clase de servicio erosivo "
                                      "({maximo!r} m/s).",
    "aviso.gestao.risco_incoerente": "El nivel de riesgo con las salvaguardas es mayor que sin ellas: revise las "
                                     "respuestas.",
    "aviso.gestao.reducao_sem_salvaguarda": "El nivel de riesgo baja con las salvaguardas, pero ninguna está marcada.",
    "aviso.gestao.risco_alto": "Riesgo alto: el sistema no debe operar así sin cambiar el proyecto o los procedimientos, o "
                               "sin más salvaguardas.",
    "aviso.gestao.risco_medio": "Riesgo medio: evalúe más medición o más salvaguardas, hasta donde sea razonable.",
    "aviso.gestao.classe_sem_monitoramento": "En esta clase de servicio erosivo la erosión tiene que medirse de forma "
                                             "continua, y esta salvaguarda no está marcada.",
    "aviso.gestao.areia_sem_monitoramento": "La arena aceptable solo vale si la arena producida se mide de forma continua, "
                                            "y esta salvaguarda no está marcada.",
    "aviso.diagnostico.vazoes_opostas": "Caudal menor y caudal mayor que el calculado están marcados juntos: son síntomas "
                                        "opuestos. Compruebe si son de la misma apertura y de la misma época.",
    "aviso.diagnostico.nenhuma_explica_todos": "Ninguna causa explica por sí sola todos los síntomas marcados: puede haber "
                                               "más de una falla.",
    # ---- os erros ----
    "erro.analise.opcao": "La entrada \"{campo}\" tiene un valor desconocido (\"{valor}\").",
    "erro.analise.opcao_repetida": "La entrada \"{campo}\" tiene un valor repetido.",
    "erro.ensaio.celula": "Fila {linha}: {campo} \"{texto}\" no es un número (use punto decimal, sin separador de miles).",
    "erro.ensaio_expoente": "Las velocidades del ensayo están demasiado próximas para la diferencia entre las pérdidas: el "
                            "exponente n queda fuera de lo que se puede calcular. Use velocidades más espaciadas.",
    "erro.sonda_inversa.base_componente": "El análisis base es del componente {componente}: este análisis necesita un "
                                          "análisis de erosión de sonda intrusiva.",
    "erro.gestao.base_componente": "El análisis base es del componente {componente}, que no sirve de base para la gestión "
                                   "de arena: elija un componente de la línea.",
    "erro.gestao.densidades": "La densidad de la arena saturada ({saturada!r} kg/m³) tiene que estar entre la del agua "
                              "({agua!r} kg/m³) y la del grano ({areia!r} kg/m³).",
    "erro.diagnostico.sem_sintoma": "Marque por lo menos un síntoma.",
}
