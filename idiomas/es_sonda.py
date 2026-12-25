"""Textos en español de la varilla de la sonda en el análisis de CFD (core/cfd/haste.py, core/cfd/sonda/, gui/dialogs/cfd_sonda.py,
gui/tipos/linhas_haste.py). Las mismas claves y los mismos campos de pt_sonda.py y en_sonda.py; idiomas/__init__.py junta esta tabla a la de es.py."""

TEXTOS: dict[str, str] = {
    # ---- la ventana ----
    "ui.cfd.d_haste": "Diámetro de la varilla de la sonda:",
    "ui.cfd.insercao": "Distancia de la pared al medio de la punta:",
    "ui.cfd.giro_haste": "Lado por donde entra la varilla:",
    "ui.cfd.haste.sem_diametro": "no indicado",
    "ui.cfd.nota_haste": "La varilla es un cilindro recto que entra por la pared del tubo. La cara de la punta mira contra el flujo, con "
                         "el ángulo del análisis de erosión. El lado es un ángulo alrededor del tubo, contado desde arriba en el sentido "
                         "horario de quien mira hacia donde va el fluido; en un tubo vertical, desde el este. Sin la marca \"indicado\", "
                         "la sonda no tiene forma, y el corte queda sin malla.",
    # ---- la pestaña Results y los dibujos ----
    "ui.cfd.conf.d_haste": "Diámetro de la varilla de la sonda [m]",
    "ui.cfd.conf.insercao": "Distancia de la pared al medio de la punta de la sonda [m]",
    "ui.cfd.conf.alfa_haste": "Ángulo entre la cara de la punta de la sonda y el flujo [°]",
    "ui.cfd.conf.giro_haste": "Lado por donde entra la varilla de la sonda [°]",
    "ui.cfd.conf.area_ponta": "Área de la cara de la punta de la sonda [m²]",
    "des.leg.cfd.d_haste": "Diámetro de la varilla de la sonda",
    "des.leg.cfd.insercao": "Distancia de la pared al medio de la punta",
    "des.leg.cfd.alfa_haste": "Ángulo entre la cara de la punta y el flujo",
    "des.leg.cfd.giro_haste": "Lado por donde entra la varilla",
    "des.nota.cfd_corte_projetado": "Las líneas de la malla al lado de la sonda salen un poco del plano del corte: aquí aparecen "
                                    "proyectadas en él.",
    "des3d.nota.cfd_haste": "Dentro del tubo, la varilla de la sonda tiene su tamaño verdadero. La parte que sale de él es esquemática: "
                            "muestra dónde está.",
    # ---- la erosión en la punta ----
    "ui.cfd.sec.ponta": "Erosión: cara de la punta de la sonda",
    "ui.cfd.areia.num.ponta": "Pérdida media en la cara de la punta de la sonda",
    "ui.cfd.areia.num.choques_ponta": "Choques en la cara de la punta",
    "ui.cfd.areia.num.captura": "Partículas que chocan con la cara / las que ella vería con la arena por igual en la sección [-]",
    "ui.cfd.areia.compara_a_ponta": "compare la cara de la punta",
    "ui.cfd.areia.empirico_ponta": "Lo que mide una sonda es la pérdida media en la cara de la punta: por el CFD, {ponta} mm/ton, con "
                                   "error de {erro} %. El modelo empírico del análisis base da para la misma cara {valor} mm/ton. La "
                                   "columna CFD / empírico no vale para los puntos de la tabla, que son medias en un disco.",
    "ui.graf.cfd.erosao_ponta": "Media en la cara de la punta de la sonda",
    "ui.graf.cfd.erosao_ponta_texto": "Cara de la punta de la sonda: media de {ponta} mm/ton. Modelo empírico: {empirico} mm/ton. La "
                                      "media es {vezes} veces ese valor.",
    "ui.log.cfd.erodido_ponta": "Erosión de {nome}: {fim}. Media en la cara de la punta de la sonda: {ponta} mm/ton, con error de {erro} "
                                "%. Pico: {pico} mm/ton.",
    "aviso.cfd.disco_na_haste": "El disco de la media ({disco} mm) es más ancho que la varilla de la sonda ({haste} mm): el pico junta "
                                "paredes de los dos lados de ella y puede salir menor. La media en la cara de la punta no depende del "
                                "disco.",
    # ---- lo que impide la malla o el cálculo ----
    "erro.cfd.sem_haste": "El corte tiene una sonda sin el diámetro de la varilla. Indíquelo en la página \"Punto caliente\".",
    "erro.cfd.haste_larga": "El diámetro de la varilla de la sonda ({valor} mm) tiene que ser menor que el del tubo ({d} mm).",
    "erro.cfd.haste_sem_corte": "En una varilla que entra atravesada en el tubo, la cara de la punta no forma {valor}° con el flujo: en "
                                "el análisis de erosión de la base, el ángulo de la sonda tiene que ser menor que 90°.",
    "erro.cfd.haste_fora": "Con el medio de la punta a {valor} D de la pared, su cara, que pasa {sobe} mm a cada lado del medio, no cabe "
                           "en el tubo.",
    "erro.cfd.haste_angulo": "Con una varilla de {haste} mm en este tubo, la malla alrededor de la sonda vale hasta {maximo}° entre la "
                             "cara de la punta y el flujo, y el análisis de erosión de la base tiene {valor}°.",
    "erro.cfd.haste_diametro": "En este tubo, la malla alrededor de una sonda vale para una varilla de {minimo} a {maximo} mm de "
                               "diámetro, y la suya tiene {valor} mm.",
    "erro.cfd.haste_insercao": "Con esta varilla y este ángulo, la malla vale con el medio de la punta de {minimo} a {maximo} D de la "
                               "pared, y está a {valor} D.",
    "erro.cfd.duas_sondas": "El corte tiene dos sondas, en los nodos {n} y {outro}, y la malla solo hace una. Disminuya las longitudes "
                            "hasta que quede una.",
    "erro.cfd.haste_perto": "La sonda está demasiado cerca de otro componente o de la punta del corte: la malla alrededor de ella "
                            "necesita {falta} m más de tubo sin que cambie la pared.",
    "erro.cfd.haste_na_curva": "La sonda está en una parte curva del tubo: la malla alrededor de ella necesita tubo recto hasta {meia} m "
                               "del eje de la varilla, hacia cada lado.",
    "erro.cfd.haste_girada": "En un corte con una te, la malla sigue su plano, y la varilla solo entra en ese plano o a 90° de él. El "
                             "lado indicado está a {angulo}° del más cercano.",
    "erro.cfd.malha_torcida": "La celda {celula} de la malla está demasiado torcida para el cálculo de las "
                              "partículas. Disminuya el tamaño de las celdas del objetivo y genere la malla de nuevo.",
    "erro.cfd.grao_entre_paredes": "Una celda de la malla toca más de dos paredes, y el cálculo de las partículas solo tiene en cuenta "
                                   "dos. Disminuya el tamaño de las celdas del objetivo y genere la malla de nuevo.",
}
