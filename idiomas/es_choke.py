"""Textos en español del estrangulador en el análisis de CFD (core/cfd/caso_choke.py, core/cfd/guarnicao.py, core/cfd/choke/, gui/dialogs/cfd_choke.py,
gui/tipos/linhas_choke.py). Las mismas claves y los mismos campos de pt_choke.py y en_choke.py; idiomas/__init__.py une esta tabla a la de es.py."""

TEXTOS: dict[str, str] = {
    # ---- la ventana ----
    "ui.cfd.aba.choke": "Estrangulador",
    "ui.cfd.choke.grupo.corpo": "Cuerpo y salida",
    "ui.cfd.choke.grupo.gaiola": "Jaula y ventanas",
    "ui.cfd.choke.grupo.obturador": "Obturador",
    "ui.cfd.choke.altura": "Altura de la galería:",
    "ui.cfd.choke.l_furo": "Longitud del orificio debajo de la galería:",
    "ui.cfd.choke.d_saida": "Diámetro de la línea de salida:",
    "ui.cfd.choke.alfa_saida": "Semiángulo del cono de salida:",
    "ui.cfd.choke.d_furo": "Diámetro interior de la jaula:",
    "ui.cfd.choke.n_janelas": "Ventanas en cada fila:",
    "ui.cfd.choke.n_fileiras": "Filas de ventanas:",
    "ui.cfd.choke.d_janela": "Diámetro de una ventana:",
    "ui.cfd.choke.passo": "Distancia entre los centros de dos filas:",
    "ui.cfd.choke.base": "Del piso de la galería al centro de la primera fila:",
    "ui.cfd.choke.giro": "Ángulo entre la entrada y el centro de una ventana:",
    "ui.cfd.choke.abertura": "Apertura del obturador:",
    "ui.cfd.choke.nota.corpo": "El diámetro de la línea de entrada, el radio exterior de la jaula y la holgura hasta el cuerpo son los del análisis "
                               "de erosión. Sin la marca \"indicado\", la altura de la galería también es la de ese análisis, y la línea de salida tiene el "
                               "diámetro interior de la jaula. El ángulo del cono solo vale cuando los dos diámetros son distintos.",
    "ui.cfd.choke.nota.gaiola": "Las ventanas son orificios redondos e iguales, en filas una encima de otra y en los mismos ángulos. La distancia "
                                "entre filas solo vale con más de una. Sin la altura de la primera, las filas quedan en el medio de la galería.",
    "ui.cfd.choke.nota.obturador": "El obturador corre ajustado dentro de la jaula y tapa las ventanas de arriba abajo. La apertura va del borde "
                                   "inferior de la primera fila al borde de él: con cero, el estrangulador está cerrado. Las medidas son las del "
                                   "fabricante, y sin una de ellas no hay corte. En un estrangulador, el flujo siempre se simula en el tiempo.",
    "ui.cfd.choke.falta": "no indicado",
    "ui.cfd.choke.da_erosao": "la del análisis de erosión",
    "ui.cfd.choke.no_meio": "las filas en el medio de la galería",
    "ui.cfd.choke.a_do_furo": "el diámetro interior de la jaula",
    "param.choke_d_furo": "el diámetro interior de la jaula",
    "param.choke_n_janelas": "el número de ventanas en cada fila",
    "param.choke_d_janela": "el diámetro de las ventanas",
    "param.choke_passo": "la distancia entre las filas",
    "param.choke_abertura": "la apertura del obturador",
    "param.choke_l_furo": "la longitud del orificio debajo de la galería",
    "param.choke_alfa_saida": "el ángulo del cono de salida",
    # ---- la pestaña Results y los dibujos ----
    "ui.cfd.peca.choke": "Estrangulador",
    "ui.cfd.parede.choke": "Cuerpo, jaula, ventanas y orificio del estrangulador",
    "ui.cfd.choke.conf.d_corpo": "Diámetro interior del cuerpo del estrangulador [m]",
    "ui.cfd.choke.conf.area_aberta": "Área abierta de las ventanas [m²]",
    "ui.cfd.choke.conf.fileiras_abertas": "Área abierta, en filas enteras [-]",
    "ui.cfd.choke.conf.u_janelas": "Velocidad media en las ventanas abiertas, con la densidad de la entrada [m/s]",
    "ui.cfd.choke.conf.u_furo": "Velocidad media en el orificio, con la densidad de la entrada [m/s]",
    "ui.cfd.choke.conf.cone": "Longitud del cono de salida [m]",
    "des.leg.cfd.choke.d_corpo": "Diámetro interior del cuerpo",
    "des.leg.cfd.choke.d_gaiola": "Diámetro exterior de la jaula",
    "des.leg.cfd.choke.h_galeria": "Altura de la galería",
    "des.leg.cfd.choke.d_furo": "Diámetro interior de la jaula",
    "des.leg.cfd.choke.d_janela": "Diámetro de una ventana",
    "des.leg.cfd.choke.abertura": "Apertura del obturador",
    "des.leg.cfd.choke.area_aberta": "Área abierta de las ventanas",
    "des.nota.cfd_secao_choke": "La sección es un plano perpendicular al eje de la jaula, en el medio de la parte abierta de la primera fila de "
                                "ventanas. El flujo llega por la izquierda.",
    "des3d.nota.cfd_choke": "El cuerpo del estrangulador aparece cortado por la mitad, para que se vean la jaula (azul), las ventanas (oscuras) y el "
                            "obturador (amarillo). El espesor de su pared es esquemático.",
    # ---- la erosión de cada parte ----
    "ui.cfd.choke.parte.entrada": "boca de la entrada",
    "ui.cfd.choke.parte.corpo": "cuerpo",
    "ui.cfd.choke.parte.gaiola": "jaula, por fuera",
    "ui.cfd.choke.parte.janelas": "ventanas",
    "ui.cfd.choke.parte.obturador": "obturador",
    "ui.cfd.choke.parte.furo": "orificio",
    "ui.cfd.choke.lugar": "Parte del estrangulador",
    "ui.cfd.choke.lugar.janela": "ventana {janela} de la fila {fileira}, z {z} m",
    "ui.cfd.choke.lugar.altura": "{parte}, z {z} m",
    "ui.cfd.choke.volta": "Ángulo alrededor del eje de la jaula, desde el lado de la entrada [°]",
    "ui.cfd.choke.fora_da_galeria": "fuera de la galería",
    "ui.cfd.sec.partes": "Erosión: cada parte",
    "ui.cfd.choke.maior": "pérdida en el punto que más pierde",
    "ui.cfd.choke.media": "pérdida media",
    "ui.cfd.choke.choques": "choques",
    "ui.cfd.choke.empirico": "El modelo empírico del análisis base es el de la galería, entre el cuerpo y la jaula, y da {valor} mm/ton. Allí, el "
                             "mayor punto del CFD tiene {galeria} mm/ton. La columna CFD / empírico solo vale para los puntos del cuerpo y de la "
                             "jaula por fuera.",
    "ui.log.cfd.erodido_choke": "Erosión de {nome}: {fim}. Pico: {pico} mm/ton, con un error de {erro} %. Parte del estrangulador: {parte}.",
    "ui.graf.tipo.cfd_erosao_partes": "Erosión: cada parte",
    "ui.graf.cfd.parte_maior": "En el punto que más pierde",
    "ui.graf.cfd.parte_media": "Media de la parte",
    "ui.graf.cfd.parte_empirica": "Modelo empírico, en la galería",
    "ui.graf.cfd.parte_texto": "Pérdida en cada parte del estrangulador. El modelo empírico es el de la galería, entre el cuerpo y la jaula: "
                               "{empirico} mm/ton.",
    "ui.graf.cfd.parte_linha": "{parte}: {maior} mm/ton en el punto que más pierde, {media} mm/ton de media, {choques} choques.",
    "ui.graf.cfd.erosao_no_choke": "El cuerpo del estrangulador no es un tubo y las curvas paran en él. La erosión de sus partes está en "
                                   "Erosión: cada parte.",
    "ui.graf.cfd.erosao_pico_choke": "Pico: {pico} mm/ton, en {lugar}. Modelo empírico, en la galería: {empirico} mm/ton.",
    "ui.graf.cfd.ao_longo_choke": "El cuerpo del estrangulador no es un tubo y las curvas paran en él: la pestaña Modelo muestra la presión y la "
                                  "tensión en su pared.",
    # ---- los avisos ----
    "aviso.cfd.som_no_choke": "El gas llegaría a la velocidad del sonido en las ventanas o en el orificio del estrangulador: con esta presión en la entrada, el "
                              "caudal no debería pasar. Revise la presión, el caudal y la apertura del obturador.",
    "aviso.cfd.perto_do_som_choke": "Con el chorro llenando las ventanas abiertas del estrangulador, el caudal podría crecer {folga} % hasta que el gas llegue en "
                                    "ellas a la velocidad del sonido. El chorro se estrecha después del borde y puede llenar solo {cheio} % de ellas: hay "
                                    "riesgo de que el caudal no pase, o de que haya allí un lugar más rápido que el sonido, que la simulación no describe bien.",
    "aviso.cfd.choke_quebra": "Un grano que pasa por un estrangulador puede romperse, y cada trozo desgasta menos. El cálculo no lo tiene en cuenta: "
                              "cada grano atraviesa todo el corte con el tamaño de la entrada.",
    "aviso.cfd.choke_janela": "La ventana en la que anda la arena dura {janela} D/U. En un estrangulador el flujo cambia despacio: en el del proyecto de "
                              "ejemplo, el pico de la erosión de una ventana de 100 D/U llegó a casi 1.5 veces el de otra, más de lo que dice el error "
                              "entre los tramos de una ventana. Use una de {longa} D/U, en la página En el tiempo. Incluso con ella el pico puede errar "
                              "en torno a un 10 %.",
    # ---- lo que impide el corte o la malla ----
    "erro.cfd.choke_falta": "Falta {param} (medidas que faltan: {n}). Infórmelas en la página \"Estrangulador\".",
    "erro.cfd.choke_parede": "El diámetro interior de la jaula ({furo} mm) tiene que ser menor que el exterior ({gaiola} mm).",
    "erro.cfd.choke_entrada": "La línea de entrada tiene {d} mm y la galería, {altura} mm de altura: la malla necesita una galería de al menos "
                              "{minimo} mm.",
    "erro.cfd.choke_entrada_larga": "La línea de entrada ({d} mm) tiene que ser más estrecha que el cuerpo del estrangulador ({corpo} mm).",
    "erro.cfd.choke_janela_larga": "El diámetro de una ventana ({d} mm) tiene que ser menor que el interior de la jaula ({furo} mm).",
    "erro.cfd.choke_janelas_juntas": "Con {n} ventanas de {d} mm en cada fila, sobran {sobra} mm de pared entre dos de ellas, por dentro de la jaula. "
                                     "La malla necesita {minimo} mm.",
    "erro.cfd.choke_fileiras_juntas": "La distancia entre los centros de dos filas ({passo} mm) tiene que ser de al menos {minimo} mm.",
    "erro.cfd.choke_fora_da_galeria": "Las ventanas quedan a {embaixo} mm del piso y a {em_cima} mm del techo de la galería, y la malla necesita "
                                      "{minimo} mm.",
    "erro.cfd.choke_curso": "Con {valor} mm de apertura, el obturador pasa del techo de la galería. La mayor apertura es {maximo} mm.",
    "erro.cfd.choke_fresta": "Con {valor} mm de apertura, el borde del obturador para casi en el borde de las ventanas de la fila {fileira}, y la "
                             "rendija no cabe en la malla. Use una apertura de hasta {antes} mm o de {depois} mm en adelante.",
    "erro.cfd.choke_quase_fechado": "Con {valor} mm de apertura, el estrangulador está casi cerrado: la rendija de debajo de las ventanas de la primera fila no cabe en "
                                    "la malla. Use una apertura de {minimo} mm en adelante.",
    "erro.cfd.choke_furo_curto": "El orificio debajo de la galería tiene {valor} mm, y la malla necesita al menos {minimo} mm.",
    "erro.cfd.choke_folga_estreita": "Entre la jaula y el cuerpo del estrangulador hay {folga} mm, y la malla solo pone {n} celdas ahí: necesita al menos {minimo}. "
                                     "Disminuya el y⁺ o la altura de la primera celda, que tiene {h} mm, o el tamaño de las celdas del objetivo.",
    "erro.cfd.choke_sem_linhas": "El programa no consigue trazar la malla de la galería con estas ventanas. Separe las ventanas o disminuya el tamaño "
                                 "de las celdas del objetivo.",
    "erro.cfd.choke_janela_h1": "La primera celda de las ventanas ({h} mm) es demasiado alta para una ventana de {d} mm: el máximo es {maximo} mm. "
                                "Disminuya el y⁺ o la altura de la primera celda.",
}
