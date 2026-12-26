"""Textos en español de la carcasa exacta en el análisis de CFD (core/cfd/caso_carcaca.py, core/cfd/carcaca/, gui/dialogs/cfd_carcaca.py,
gui/tipos/linhas_carcaca.py). Las mismas claves y los mismos campos de pt_carcaca.py y en_carcaca.py; idiomas/__init__.py junta esta tabla a la de es.py."""

TEXTOS: dict[str, str] = {
    # ---- la ventana ----
    "ui.cfd.aba.carcaca": "Carcasa",
    "ui.cfd.carcaca.grupo.malha": "La carcasa en la malla",
    "ui.cfd.carcaca.grupo.passos": "El paso a lo largo del tubo",
    "ui.cfd.carcaca.exata": "Mallar la carcasa exacta",
    "ui.cfd.carcaca.espessura": "Espesor de la capa de la carcasa:",
    "ui.cfd.carcaca.dados": "Datos del fleje:",
    "ui.cfd.carcaca.tamanho": "Lado de las caras en los flejes, en el arco del gancho:",
    "ui.cfd.carcaca.disco": "Disco de la erosión en el fleje:",
    "ui.cfd.carcaca.nota.malha": "Sin la marca, la pared de la malla es la de un interior liso con el menor diámetro interno de la carcasa. Con "
                                 "ella, los flejes entrelazados entran en la malla con su forma, en hélice, en todo el corte. Las medidas son las "
                                 "del fabricante, y ninguna tiene valor sugerido. Sin la marca \"indicado\", el disco cubre solo la curva del fleje "
                                 "que recibe el flujo. El factor de geometría sale también con el disco de la página Arena, que es el que se compara con el "
                                 "modelo empírico.",
    "ui.cfd.carcaca.nota.do_riser": "El análisis del riser ya tiene la capa de la carcasa, y es la de allí la que vale.",
    "ui.cfd.carcaca.nota.passos": "El paso del fabricante, o el de un análisis estructural hecho fuera, en algunos lugares. La distancia se cuenta "
                                  "desde el comienzo del objetivo, positiva en el sentido del flujo, y el paso es el de un fleje al siguiente en la "
                                  "línea central. Entre dos lugares cambia en línea recta, y antes del primero y después del último queda como en "
                                  "ellos. Con la tabla vacía vale el paso del fleje.",
    "ui.cfd.carcaca.col.distancia": "Distancia al comienzo del objetivo [m]",
    "ui.cfd.carcaca.col.passo": "Paso [mm]",
    "ui.cfd.carcaca.adicionar": "Añadir lugar",
    "ui.cfd.carcaca.inserir": "Insertar lugar",
    "ui.cfd.carcaca.remover": "Quitar lugar",
    "ui.cfd.carcaca.importar": "Importar el paso de la carcasa",
    "ui.cfd.carcaca.csv_lido": "{n} lugares leídos de {caminho}. Las columnas del archivo son s, en metros, y pitch, en milímetros.",
    # ---- las entradas y la pestaña Results ----
    "ui.cfd.carcaca.ent.exata": "Carcasa exacta en la malla",
    "ui.cfd.carcaca.ent.do_riser": "los del análisis del riser",
    "ui.cfd.carcaca.ent.falta": "no informados",
    "ui.cfd.carcaca.ent.passo_em": "Paso a {s} m del comienzo del objetivo:",
    "ui.cfd.carcaca.conf.passo_menor": "Menor paso de la carcasa en el corte, en la línea central [mm]",
    "ui.cfd.carcaca.conf.passo_maior": "Mayor paso de la carcasa en el corte, en la línea central [mm]",
    "ui.cfd.carcaca.conf.folga_menor": "Menor holgura entre dos flejes [mm]",
    "ui.cfd.carcaca.conf.folga_maior": "Mayor holgura entre dos flejes [mm]",
    "ui.cfd.carcaca.conf.vao": "Profundidad del hueco entre dos flejes [mm]",
    "ui.cfd.carcaca.conf.tiras": "Flejes en el objetivo [-]",
    "ui.cfd.num.atrito_queda": "Factor de fricción en el tramo de entrada, por la caída de presión [-]",
    "ui.cfd.num.atrito_regra": "Factor de fricción de un tubo con la rugosidad de la regla práctica, D/250 [-]",
    "ui.cfd.carcaca.no_disco": "Mayor erosión en el objetivo, en un disco de {d} mm [{u}]",
    "ui.cfd.carcaca.no_disco_erro": "Error estadístico de la mayor erosión en el objetivo, en un disco de {d} mm [%]",
    "ui.cfd.carcaca.fator": "Factor de geometría de la carcasa por el CFD, en un disco de {d} mm [-]",
    "ui.cfd.carcaca.fator_base": "Factor de geometría de la carcasa, en el análisis de erosión [-]",
    "ui.cfd.carcaca.empirico": "El modelo empírico del análisis base, con el factor de geometría de la carcasa ({gf}), da {valor} mm/ton, y sin él, "
                               "{liso}. En el objetivo, el CFD da {no_duto} mm/ton en un disco de {d_duto} mm, {fator_duto} veces el modelo sin el "
                               "factor, y {pico} mm/ton en el disco de {d_tira} mm del fleje, {fator_tira} veces. La erosión se concentra en el borde del "
                               "fleje, y un disco menor la muestra mayor: el modelo se compara con el disco de {d_duto} mm, el de la página Arena.",
    "aviso.cfd.pico_fora_na_tira": "El punto de mayor erosión está fuera del objetivo, a {s} m de la entrada. La malla de los flejes es la misma allí. El "
                                   "factor de geometría y la pérdida en cada parte del fleje cuentan solo el objetivo.",
    # ---- la erosión de cada parte del fleje ----
    "ui.cfd.carcaca.parte.gancho": "gancho",
    "ui.cfd.carcaca.parte.face": "cara interior",
    "ui.cfd.carcaca.parte.dobra": "doblez hacia el alma",
    "ui.cfd.carcaca.parte.alma": "alma",
    "ui.cfd.carcaca.parte.fundo": "fondo del hueco",
    "ui.cfd.carcaca.lugar": "{s} m, {parte}",
    "ui.cfd.carcaca.onde": "Parte del fleje",
    "ui.log.cfd.erodido_carcaca": "Erosión de {nome}: {fim}. Pico: {pico} mm/ton, con error de {erro} %, a {s} m de la entrada. Parte del fleje: {parte}.",
    "ui.graf.cfd.parte_texto_carcaca": "Pérdida en cada parte del fleje de la carcasa, en el objetivo. El modelo empírico, con el factor de "
                                       "geometría de la carcasa: {empirico} mm/ton.",
    "ui.graf.cfd.erosao_na_tira": "Parte del fleje en que está el pico: {parte}. Las curvas juntan todas las partes; la erosión de cada una está en "
                                  "Erosión: cada parte.",
    # ---- los avisos ----
    "aviso.cfd.carcaca_camadas": "Con la carcasa exacta, el número de capas junto a la pared sale de la holgura entre los flejes, y las {n} pedidas no valen.",
    "aviso.cfd.disco_na_tira": "El disco de la erosión tiene {disco} mm, y la curva del fleje que recibe el flujo cabe en uno de {volta} mm: la "
                               "media toma también la pared de al lado, y el pico queda por debajo de lo que es allí.",
    # ---- lo que impide la malla ----
    "erro.cfd.carcaca_distancia": "Lugar {n} de la tabla del paso: la distancia ({valor} m) pasa de {maximo} m.",
    "erro.cfd.carcaca_ordem": "Lugar {n} de la tabla del paso: la distancia ({valor} m) tiene que ser mayor que la del lugar anterior ({anterior} m).",
    "erro.cfd.carcaca_passo": "Lugar {n} de la tabla del paso: el paso ({valor} mm) tiene que ser mayor que cero y como máximo {maximo} mm.",
    "erro.cfd.carcaca_texto": "Lugar {n} de la tabla del paso: \"{texto}\" no es un número. Use el punto decimal.",
    "erro.cfd.carcaca_sem_espessura": "Informe el espesor de la capa de la carcasa para guardar sus datos.",
    "erro.cfd.carcaca_sem_dados": "Faltan el espesor y los datos del fleje de la carcasa. Infórmelos en la página \"Carcasa\", o desactive la carcasa exacta.",
    "erro.cfd.carcaca_sem_dados_no_riser": "La capa de la carcasa del análisis del riser no tiene los datos del fleje. Infórmelos en ese análisis, "
                                           "en \"Datos de la capa…\", o desactive la carcasa exacta.",
    "erro.cfd.carcaca_falta": "Falta {param} (medidas del fleje que faltan: {n}), y sin todas ellas la carcasa exacta no entra en la malla.",
    "erro.cfd.carcaca_folga": "A {s} m del comienzo del objetivo la holgura entre dos flejes sería de {folga} mm, y el entrelazado solo deja de "
                              "{minimo} a {maximo} mm. Revise el radio de la curva, el paso allí y los límites de la holgura.",
    "erro.cfd.carcaca_vao": "Con la holgura de {folga} mm en un paso de {passo} mm, la boca del hueco entre dos flejes no deja lugar para la malla.",
    "erro.cfd.carcaca_grao": "El grano tiene {d} µm, y el hueco entre dos flejes solo deja pasar uno de hasta {maximo} µm: el cálculo de las "
                             "partículas no vale allí.",
    "erro.cfd.carcaca_curta": "El corte tiene {comprimento} m, y la carcasa exacta necesita al menos {minimo} m. Alargue el tramo antes o después "
                              "del objetivo.",
    "erro.cfd.carcaca_faces": "La malla tendría {n} millones de caras en la pared, y el máximo es {maximo} millones. Revise el paso de la carcasa y "
                              "aumente el lado de las caras en los flejes.",
    "erro.cfd.recuo_com_carcaca": "La pared que retrocede no se calcula con la carcasa exacta. Use la malla de interior liso, o compare la erosión "
                                  "de este análisis con el espesor del fleje.",
    "des3d.nota.cfd_fechos_do_vao": "En gris, las paredes que cierran los dos extremos del hueco, que el tubo no tiene: las celdas ahí son mucho "
                                    "mayores, y su y⁺ escondería el de los flejes.",
    "des.nota.cfd_secao_carcaca": "El plano de la sección atraviesa la hélice del fleje: dar la vuelta en el dibujo es avanzar a lo largo de su perfil, y "
                                  "por eso el hueco se abre de un lado y se cierra del otro.",
    "des.nota.cfd_metal": "En gris, el metal del fleje, con la forma exacta. El final del hueco, que se estrecha hasta que el gancho toca el fleje vecino, "
                          "no tiene malla.",
    "des.nota.cfd_metal_sem_largura": "Sin el ancho del fleje no se sabe la longitud de los brazos de los ganchos, y no aparecen.",
    "ui.rel.fig.mapa_de_perto": "Mapa de la erosión: alrededor del punto 1, con {largura} diámetros de ancho",
}
