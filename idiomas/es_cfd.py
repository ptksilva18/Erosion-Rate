"""Textos em espanhol da preparação do CFD (core/cfd/, gui/dialogs/cfd.py). As mesmas chaves e os mesmos campos de
pt_cfd.py e en_cfd.py; idiomas/__init__.py junta esta tabela à de es.py."""

TEXTOS: dict[str, str] = {
    # ---- o menu, o tipo e a janela ----
    "ui.acao.cfd": "Nuevo análisis de preparación de CFD…",
    "ui.analise.tipo.cfd": "Preparación de CFD",
    "ui.cfd.titulo": "Preparación de CFD: punto caliente y geometría cortada",
    "ui.cfd.aba.alvo": "Punto caliente",
    "ui.cfd.aba.comprimentos": "Longitudes",
    "ui.cfd.grupo.base": "Base",
    "ui.cfd.base": "Análisis base:",
    "ui.cfd.nota_base": "Los puntos calientes, la geometría, el flujo y la arena vienen del análisis base: una ruta, un riser o "
                        "el análisis de erosión de un componente (menos la galería de estrangulador). Calcular también "
                        "calcula la base, si no está calculada.",
    "ui.cfd.sem_base": "El proyecto aún no tiene un análisis que sirva de base: cree uno en Herramientas → Nuevo análisis de "
                       "erosión… y, para la línea entera, un análisis de ruta o de riser por encima de él.",
    "ui.cfd.grupo.alvo": "Punto caliente que se va a simular",
    "ui.cfd.alvo": "Punto caliente:",
    "ui.cfd.alvo_automatico": "El primero de la lista (automático)",
    "ui.cfd.alvo_ausente": "{nome} (ya no está en la base)",
    "ui.cfd.lista.sem_conta": "La lista de puntos calientes sale del cálculo de la base: Calcular la rellena.",
    "ui.cfd.lista.ordem": "{n} punto(s) caliente(s), de la mayor pérdida a la menor.",
    "ui.cfd.lista.ordem_raio": "{n} punto(s) caliente(s), del menor radio de curvatura del perfil al mayor: con el MBR de "
                               "diseño, la pérdida calculada es la misma en toda la línea.",
    "ui.cfd.lista.cortada": "Aquí aparecen los {n} primeros de {total}; la pestaña Resultados los tiene todos.",
    "ui.cfd.lugar.ponto": "Punto {n} del perfil",
    "ui.cfd.raio": "Radio de curvatura",
    "ui.cfd.deflexao": "Deflexión del codo:",
    "ui.cfd.sentido": "Sentido del flujo:",
    "ui.cfd.sentido.subindo": "Hacia arriba (del fondo a la cima)",
    "ui.cfd.sentido.descendo": "Hacia abajo (de la cima al fondo)",
    "ui.cfd.perna_cega": "Pierna ciega de la te, más allá del ramal:",
    "ui.cfd.h_cordao": "Altura del cordón de la soldadura:",
    "ui.cfd.alfa_cordao": "Ángulo del cordón de la soldadura:",
    "ui.cfd.cordao.da_base": "el del análisis de erosión",
    "ui.cfd.nota_cordao": "El cordón da la vuelta al tubo por dentro. Sube de la pared con este ángulo, tiene esta altura en el "
                          "medio, y su perfil es un arco de círculo. Sin la marca \"indicado\", las medidas son las del análisis de "
                          "erosión: el cálculo de la cara solo usa el ángulo, y el del lado aguas abajo, solo la altura, así que "
                          "compruebe la otra. Con altura cero, la pared es la del tubo.",
    # ---- os comprimentos ----
    "ui.cfd.grupo.montante": "Aguas arriba del objetivo",
    "ui.cfd.l_reciclo": "Distancia de reciclaje:",
    "ui.cfd.n_tempos": "Constantes de tiempo, N:",
    "ui.cfd.l_montante": "Longitud aguas arriba:",
    "ui.cfd.nota_montante": "Sin la marca \"indicado\", la longitud aguas arriba es la mayor de dos: la distancia de reciclaje con 2 "
                            "diámetros de holgura, y la distancia que la arena, soltada en reposo, necesita para alcanzar el "
                            "flujo, hasta que la diferencia de velocidad baje a e^(−N) de su valor inicial. Reciclaje: la entrada "
                            "copia el flujo de un plano a esa distancia, hasta que deja de cambiar. La holgura separa el plano del "
                            "primer componente, que ya altera el flujo antes de él.",
    "ui.cfd.grupo.jusante": "Aguas abajo del objetivo",
    "ui.cfd.l_jusante": "Longitud aguas abajo:",
    "ui.cfd.nota_jusante": "Sin la marca \"indicado\", son 10 diámetros. Es un punto de partida: después de la simulación, "
                           "compruebe que no haya reflujo en la salida.",
    "ui.cfd.grupo.regiao": "Región del objetivo",
    "ui.cfd.l_alvo": "Longitud del objetivo:",
    "ui.cfd.nota_regiao": "Solo vale para un tramo recto y para un punto de riser, que no tienen longitud propia. Sin la marca "
                          "\"indicado\": 10 diámetros en el tramo recto y, en el punto de un riser, el arco bajo la recta más "
                          "larga que cabe dentro del tubo. El objetivo de una soldadura es el cordón y 1 diámetro de tubo después "
                          "de él, sin entrar en el componente siguiente.",
    "ui.cfd.automatico": "automático",
    # ---- o resultado ----
    "ui.cfd.res.alvo": "Objetivo",
    "ui.cfd.res.motivo": "Por qué este punto",
    "ui.cfd.res.parede": "Impacto esperado",
    "ui.cfd.res.montante": "Tramo aguas arriba [m]",
    "ui.cfd.res.l_alvo": "Tramo del objetivo [m]",
    "ui.cfd.res.jusante": "Tramo aguas abajo [m]",
    "ui.cfd.res.total": "Longitud total [m]",
    "ui.cfd.motivo.maior_perda": "La mayor pérdida de la base",
    "ui.cfd.motivo.perda": "Elegido: no es el de mayor pérdida",
    "ui.cfd.motivo.menor_raio": "El menor radio de curvatura del perfil",
    "ui.cfd.motivo.raio": "Elegido: no es el de menor radio",
    "ui.cfd.motivo.isolado": "El único componente de la base",
    "ui.cfd.parede.extradorso": "Pared exterior del codo",
    "ui.cfd.parede.carcaca": "Carcasa, en el lado exterior de la curva",
    "ui.cfd.parede.fundo_cego": "Fondo ciego de la te",
    "ui.cfd.parede.cone": "Cono de la reducción, alrededor",
    "ui.cfd.parede.em_volta": "Pared del tubo, alrededor",
    "ui.cfd.parede.face_solda": "Cara de la soldadura hacia el flujo",
    "ui.cfd.parede.jusante_solda": "Pared del tubo justo después de la soldadura",
    "ui.cfd.parede.face_sonda": "Cara de la sonda hacia el flujo",
    "ui.cfd.sec.alvo": "Objetivo y geometría cortada",
    "ui.cfd.sec.registro": "Puntos calientes, en orden",
    "ui.cfd.sec.comprimentos": "Longitudes",
    "ui.cfd.sec.pecas": "Piezas de la geometría cortada: longitud [m]",
    "ui.cfd.sec.conferencia": "Comprobación",
    "ui.cfd.comp.reciclo": "Distancia de reciclaje [m]",
    "ui.cfd.comp.folga": "Holgura entre el plano copiado y el primer componente [m]",
    "ui.cfd.comp.particula": "Distancia para que la arena alcance el flujo [m]",
    "ui.cfd.comp.minimo": "Mínimo aguas arriba: el reciclaje con la holgura o la arena, el mayor [m]",
    "ui.cfd.comp.pedido_montante": "Longitud aguas arriba indicada [m]",
    "ui.cfd.comp.piso": "Mínimo aguas abajo [m]",
    "ui.cfd.comp.pedido_jusante": "Longitud aguas abajo indicada [m]",
    "ui.cfd.comp.desenvolvimento": "Longitud de entrada sin reciclaje, solo para comparar [m]",
    "ui.cfd.comp.fora": "De la entrada al componente más cercano que quedó fuera: {componente}, nodo {n} [m]",
    "ui.cfd.peca.tubo": "Tubo recto",
    "ui.cfd.peca.curva": "Codo",
    "ui.cfd.peca.reducao": "Reducción",
    "ui.cfd.peca.riser": "Riser",
    "ui.cfd.peca.extensao": "Tubo recto añadido",
    "ui.cfd.peca.diametros": "(de {d0} a {d1} m)",
    "ui.cfd.peca.raio": "(radio {r} m)",
    "ui.cfd.peca.menor_raio": "(menor radio {r} m)",
    "ui.cfd.conf.raio_conta": "Radio de curvatura del cálculo [m]",
    "ui.cfd.conf.menor_raio": "Menor radio de la línea de centro en el objetivo [m]",
    "ui.cfd.conf.fundo": "Del cruce de los ejes de la te al fondo de la pierna ciega [m]",
    "ui.cfd.conf.fundo_no": "Nodo {n}: del cruce de los ejes de la te al fondo de la pierna ciega [m]",
    "ui.cfd.conf.h_cordao": "Altura del cordón de la soldadura [m]",
    "ui.cfd.conf.alfa_cordao": "Ángulo del cordón de la soldadura [°]",
    "ui.cfd.conf.largura_cordao": "Ancho del cordón de la soldadura, a lo largo del tubo [m]",
    "ui.cfd.conf.lugar":"Lugar esperado del impacto, {eixo} [m]",
    "ui.cfd.conf.u": "Velocidad del flujo [m/s]",
    "ui.cfd.conf.re_d": "Número de Reynolds del tubo [-]",
    "ui.cfd.conf.re_p": "Número de Reynolds del grano soltado en reposo [-]",
    "ui.cfd.conf.tau": "Constante de tiempo de Stokes del grano [s]",
    "ui.cfd.conf.tempo": "Tiempo para que la arena alcance el flujo [s]",
    # ---- os desenhos ----
    "ui.des.cfd.registro": "Puntos calientes",
    "ui.des.cfd.corte": "Geometría cortada",
    "ui.des.cfd.vista3d": "Vista 3D",
    "ui.des.cfd.sem_conta": "Calcule este análisis para ver los puntos calientes y la geometría cortada: Editar entradas…, "
                            "después Calcular.",
    "ui.des.titulo_cfd_registro": "Puntos calientes. Objetivo: {alvo}",
    "ui.des.titulo_cfd_corte": "Geometría cortada. Objetivo: {alvo}",
    "ui.des.titulo_cfd_3d": "Geometría cortada en 3D. Objetivo: {alvo}",
    "des.cfd.ponto": "#{n}",
    "des.cfd.alvo": "#{n} (objetivo)",
    "des.cfd.alvo_componente": "#{n} (objetivo): {componente}",
    "des.cfd.alvo_componente_no": "#{n} (objetivo): {componente}, nodo {no}",
    "des.cfd.componente": "{componente}",
    "des.cfd.componente_no": "{componente} (nodo {n})",
    "des.cfd.entrada": "entrada",
    "des.cfd.saida": "salida",
    "des.cota.cfd.montante": "aguas arriba",
    "des.cota.cfd.alvo": "objetivo",
    "des.cota.cfd.jusante": "aguas abajo",
    "des.leg.cfd.montante": "Longitud aguas arriba del objetivo",
    "des.leg.cfd.alvo": "Longitud del objetivo",
    "des.leg.cfd.jusante": "Longitud aguas abajo del objetivo",
    "des.leg.cfd.total": "Longitud total de la línea de centro",
    "des.leg.cfd.raio_conta": "Radio de curvatura del cálculo",
    "des.leg.cfd.menor_raio": "Menor radio de la línea de centro en el objetivo",
    "des.leg.cfd.perna": "Pierna ciega de la te, más allá del ramal",
    "des.leg.cfd.h_cordao": "Altura del cordón de la soldadura",
    "des.leg.cfd.alfa_cordao": "Ángulo del cordón de la soldadura",
    "des.nota.cfd_faixa": "La banda ancha es el pedazo cortado, con el tubo recto añadido donde la línea acaba antes.",
    "des.nota.cfd_clique": "Haga clic en un número para que sea el objetivo: el análisis se calcula de nuevo. Donde los números "
                           "no caben, solo parte de los puntos tiene uno; la lista entera está en Editar entradas….",
    "des.nota.cfd_cores": "Color: la pérdida anual de cada punto caliente, de la menor (azul) a la mayor (rojo) de esta base.",
    "des.nota.cfd_sem_cor": "Sin color: la base no tiene pérdida anual, y el orden es el de la pérdida relativa.",
    "des.nota.cfd_sem_cor_mbr": "Sin color: con el MBR de diseño la pérdida es la misma en toda la línea, y el orden es el del "
                                "radio de curvatura del perfil.",
    "des.nota.cfd_plano": "A escala, en el plano de la línea de centro. Trazos que cruzan el tubo: de puntos, los extremos del "
                          "objetivo; discontinuo azul, el plano del que la entrada copia el flujo.",
    "des.nota.cfd_isometrico": "La línea de centro no cabe en un plano: proyección isométrica, sin las paredes. La vista 3D "
                               "muestra el tubo.",
    "des.nota.cfd_cotas": "Las cotas son longitudes a lo largo de la línea de centro: en una curva, mayores que la distancia "
                          "entre los dos extremos.",
    "des.nota.cfd_sem_medida": "La sonda aparece solo como marca, sin su forma.",
    "des3d.nota.cfd_cordao": "El cordón de la soldadura está dentro del tubo: el anillo por fuera muestra su lugar y su ancho.",
    "des3d.nota.cfd_marcas": "La sonda y la soldadura sin cordón aparecen como un anillo de tamaño esquemático.",
    # ---- os avisos ----
    "aviso.cfd.montante_curto": "La longitud aguas arriba indicada ({valor} m) es menor que el mínimo ({minimo} m): el flujo o "
                                "la arena pueden llegar al objetivo sin estar listos.",
    "aviso.cfd.jusante_curto": "La longitud aguas abajo indicada ({valor} m) es menor que el mínimo ({minimo} m): la salida puede "
                               "alterar el flujo en el objetivo.",
    "aviso.cfd.re_baixo": "El número de Reynolds del tubo ({valor}) está por debajo de {minimo}: el flujo no es del todo "
                          "turbulento, y la longitud de entrada usada para comparar no vale.",
    "aviso.cfd.montante_alongado": "El corte quedó {mais} m más largo aguas arriba: ningún componente puede cortarse por la mitad, "
                                   "y el reciclaje necesita {reto} m de tubo recto en la entrada, sin componentes.",
    "aviso.cfd.jusante_alongado": "El corte quedó {mais} m más largo aguas abajo: ningún componente puede cortarse por la mitad, y "
                                  "el último necesita la longitud aguas abajo entera después de él.",
    "aviso.cfd.isolado": "La base es un componente solo: lo que viene antes y después de él en la línea no se conoce. El corte usa "
                         "tubo recto a los dos lados.",
    "aviso.cfd.extensao_montante": "La línea empieza después de la entrada del corte: se añadieron {valor} m de tubo recto antes "
                                   "de ella.",
    "aviso.cfd.extensao_jusante": "La línea acaba antes de la salida del corte: se añadieron {valor} m de tubo recto después de "
                                  "ella.",
    "aviso.cfd.reto_entrada": "El riser es curvo: se añadieron {valor} m de tubo recto, tangente a él, en la entrada, para el "
                              "reciclaje.",
    "aviso.cfd.fora_perto": "{componente} (nodo {n}) quedó fuera, {distancia} m antes de la entrada, más cerca que la longitud de "
                            "entrada de un flujo turbulento ({l_h} m). La entrada da el flujo de un tubo recto largo, sin la "
                            "perturbación de ese componente. Con {traz} D aguas arriba, entra en el corte.",
    "aviso.cfd.alem_da_curva": "El ángulo de impacto del modelo ({alfa}°) es mayor que la deflexión del codo: una partícula que "
                               "sigue recta pasa el codo y golpea el tubo después de él. El lugar del impacto se puso al final "
                               "del codo.",
    "aviso.cfd.raio_do_perfil": "El cálculo de la base usa el MBR de diseño ({mbr} m) en toda la línea; la geometría cortada sigue "
                                "la curva del perfil, con un radio de {r} m en el objetivo.",
    # ---- os erros ----
    "erro.cfd.base_tipo": "La base tiene que ser un análisis de ruta, de riser o de erosión del proyecto.",
    "erro.cfd.base_choke": "La galería de estrangulador no sirve de base: el análisis no tiene las medidas de la jaula.",
    "erro.cfd.alvo_sumiu": "El punto caliente elegido ({componente}, posición {n}) ya no está en la base: elija otro.",
    "erro.cfd.nao_cabe": "Los componentes de los nodos {de} y {ate} no caben en el tramo entre ellos: faltan {falta} m.",
    "erro.cfd.cordao_alto": "Un cordón de soldadura de {h} mm cierra el tubo (D = {d} m): la altura tiene que ser menor que la "
                            "mitad de D.",
    "erro.cfd.raio_furo": "El radio de curvatura de la línea de centro ({r} m) no es mayor que la mitad del diámetro interno (D = "
                          "{d} m): no existe un tubo con esa forma.",
    "erro.cfd.reducao_brusca": "La reducción con un ángulo de {alfa}° no tiene longitud: la geometría cortada necesita un cono, con "
                               "un ángulo menor que 90°.",
    "erro.cfd.riser_volta": "El perfil del riser vuelve sobre sí mismo en el punto {ponto}: no hay curva que pase por él.",
}
