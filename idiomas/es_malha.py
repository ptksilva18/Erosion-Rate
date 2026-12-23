"""Textos em espanhol da malha do CFD e do solver que a gera (core/cfd/, execucao/, gui/tipos/malha_cfd.py). As mesmas chaves e os
mesmos campos de pt_malha.py e en_malha.py; idiomas/__init__.py junta esta tabela à de es.py.

O nome do solver só aparece na janela do ambiente e nos erros que mandam o usuário instalá-lo ou apontá-lo (a decisão D2)."""

TEXTOS: dict[str, str] = {
    "ui.acao.ambiente_cfd": "Entorno de CFD…",
    # ---- a página Malha ----
    "ui.cfd.aba.malha": "Malla",
    "ui.cfd.malha.grupo.parede": "Junto a la pared",
    "ui.cfd.malha.y_mais": "y⁺ de la primera celda:",
    "ui.cfd.malha.h1": "Altura de la primera celda:",
    "ui.cfd.malha.crescimento": "Razón de crecimiento:",
    "ui.cfd.malha.camadas": "Número de capas:",
    "ui.cfd.malha.nota_parede": "El y⁺ es el del centro de la primera celda, con la fricción de un tubo liso y largo. Con la "
                                "altura indicada, sale de ella. La razón de crecimiento es la mayor entre dos celdas vecinas. "
                                "Sin la marca \"indicado\", las capas siguen hasta que la celda llega al tamaño de las del medio "
                                "del tubo.",
    "ui.cfd.malha.grupo.tamanhos": "Tamaño de las celdas",
    "ui.cfd.malha.tamanho_alvo": "Caras en la pared del objetivo:",
    "ui.cfd.malha.margem": "Malla fina más allá del objetivo:",
    "ui.cfd.malha.tamanho_componentes": "A lo largo de los otros codos, tes y reducciones:",
    "ui.cfd.malha.tamanho_tubo": "A lo largo del tubo recto y del riser:",
    "ui.cfd.malha.nota_tamanhos": "Los tamaños son en diámetros del tubo, D. Los valores iniciales son un punto de partida: una "
                                  "simulación solo vale después de compararla con la de otra malla, más fina.",
    "ui.cfd.malha.sem_malha": "Sin malla",
    "ui.cfd.malha.sem_malha_motivo": "{nome}: {motivo}",
    "ui.cfd.malha.res.celulas": "Celdas de la malla",
    "ui.cfd.malha.res.h1": "Altura de la primera celda [mm]",
    "ui.cfd.malha.res.y_mais": "y⁺ en el centro de la primera celda [-]",
    "ui.cfd.malha.res.y_mais_estreito": "y⁺ de ella en el lugar más estrecho [-]",
    "ui.cfd.malha.res.sem_estimativa": "sin estimación: el flujo no es turbulento",
    "ui.cfd.malha.res.grao": "Altura de la primera celda, en diámetros del grano [-]",
    "ui.cfd.malha.res.camadas": "Capas junto a la pared",
    "ui.cfd.malha.res.espessura": "Espesor de las capas [mm]",
    "ui.cfd.malha.res.volta": "Caras alrededor del tubo",
    "ui.cfd.malha.res.ao_longo": "Celdas a lo largo del tubo",
    "ui.cfd.malha.res.cega": "Celdas a lo largo de la pierna ciega",
    "ui.cfd.malha.res.faces_alvo": "Caras en la pared del objetivo",
    "ui.cfd.malha.res.lado_ao_longo": "Caras del objetivo: mayor lado a lo largo del tubo [mm]",
    "ui.cfd.malha.res.lado_em_volta": "Caras del objetivo: mayor lado alrededor del tubo [mm]",
    "ui.cfd.malha.res.memoria_gerar": "Memoria estimada para generar la malla [GB]",
    "ui.cfd.malha.res.memoria_resolver": "Memoria estimada para simular el flujo [GB]",
    # ---- a malha no disco ----
    "ui.cfd.sec.malha": "Malla prevista",
    "ui.cfd.sec.malha_disco": "Malla en el disco",
    "ui.cfd.disco.situacao": "Malla en el disco",
    "ui.cfd.disco.pasta": "Carpeta de la malla",
    "ui.cfd.disco.nao_gerada": "todavía no se ha generado",
    "ui.cfd.disco.atual": "lista, generada el {quando} con las entradas de ahora ({solver})",
    "ui.cfd.disco.de_outras": "generada el {quando} con otras entradas ({solver}): genérela de nuevo para usar las de ahora",
    "ui.cfd.disco.incompleta": "incompleta: la generación no llegó al final, o falta un archivo de la malla",
    "ui.cfd.disco.ilegivel": "el registro de la carpeta no se puede leer: {motivo}",
    "ui.cfd.disco.sumiu": "la carpeta guardada en el proyecto ya no existe",
    "ui.cfd.qual.celulas": "Celdas contadas por el verificador",
    "ui.cfd.qual.nao_ortogonal": "Mayor no ortogonalidad, hasta {maximo} [°]",
    "ui.cfd.qual.nao_ortogonal_media": "No ortogonalidad media [°]",
    "ui.cfd.qual.distorcao": "Mayor distorsión, hasta {maximo} [-]",
    "ui.cfd.qual.aspecto": "Mayor relación de aspecto, hasta {maximo} [-]",
    "ui.cfd.qual.volume_minimo": "Menor celda [m³]",
    "ui.cfd.qual.volume_total": "Volumen de la malla [m³]",
    # ---- a página Gerar ----
    "ui.cfd.aba.gerar": "Generar",
    "ui.cfd.gerar.grupo.solver": "Solver",
    "ui.cfd.gerar.grupo.malha": "Malla de este análisis",
    "ui.cfd.gerar.gerar": "Generar malla",
    "ui.cfd.gerar.parar": "Parar",
    "ui.cfd.gerar.abrir_pasta": "Abrir carpeta",
    "ui.cfd.gerar.pasta": "Carpeta: {pasta}",
    "ui.cfd.gerar.pasta_nao_abriu": "La carpeta {pasta} no se abrió.",
    "ui.cfd.gerar.nota": "La malla se genera en segundo plano: puede cerrar esta ventana y seguir trabajando. El paso aparece en "
                         "la barra de estado, y el resultado, en el panel Mensajes. La malla anterior solo sale cuando la nueva "
                         "está lista y verificada.",
    "ui.cfd.gerar.sem_conta": "Calcule el análisis para ver en qué estado está su malla. Generar malla también lo calcula.",
    "ui.cfd.gerar.sem_projeto": "El proyecto todavía no tiene archivo. Generar malla pregunta antes dónde guardarlo, porque la "
                                "carpeta de la malla depende de él.",
    "ui.cfd.gerar.ocupado": "Solo se ejecuta un trabajo a la vez, y ahora es este: {nome}.",
    "ui.cfd.gerar.barra": "{nome}: paso {i} de {n}, {passo}",
    "ui.cfd.passo.escrever": "escribir los archivos del caso",
    "ui.cfd.passo.blocos": "generar los bloques",
    "ui.cfd.passo.pontos": "poner los puntos en su lugar",
    "ui.cfd.passo.verificar": "verificar la malla",
    "ui.cfd.passo.trocar": "guardar la malla",
    "ui.cfd.fechar_titulo": "Trabajo en curso",
    "ui.cfd.fechar_texto": "{nome}: el trabajo todavía no ha terminado. ¿Pararlo y cerrar el programa?",
    # ---- a janela do ambiente ----
    "ui.cfd.amb.titulo": "Entorno de CFD",
    "ui.cfd.amb.grupo.solver": "Solver",
    "ui.cfd.amb.nota_solver": "Las mallas las genera el OpenFOAM instalado en este ordenador, en la distribución de "
                              "www.openfoam.com (versiones como la v2606). No viene con Erosion Rate.",
    "ui.cfd.amb.automatica": "Automático: la más nueva encontrada, {versao}",
    "ui.cfd.amb.nenhuma": "Automático: ninguna encontrada",
    "ui.cfd.amb.sumiu": "no encontrada",
    "ui.cfd.amb.escolher": "Elegir la carpeta del solver…",
    "ui.cfd.amb.procurar": "Buscar de nuevo",
    "ui.cfd.amb.usada": "{versao}, en {pasta}",
    "ui.cfd.amb.provada": "El programa se probó con esta versión, la {versao}.",
    "ui.cfd.amb.nao_provada": "El programa se probó con la {versao}, y no con esta versión: pruébela antes de usarla.",
    "ui.cfd.amb.indices": "Índices de {n} bits. Con 32 bits, una malla tiene como máximo 178 millones de celdas.",
    "ui.cfd.amb.mpi": "MS-MPI en {pasta}.",
    "ui.cfd.amb.sem_mpi": "No se encontró el MS-MPI. El solver no se abre sin él, ni siquiera sin cálculo en paralelo: instálelo "
                          "con el msmpisetup.exe de Microsoft.",
    "ui.cfd.amb.grupo.teste": "Prueba",
    "ui.cfd.amb.nota_teste": "La prueba genera y verifica una malla pequeña en una carpeta temporal y simula en ella {iteracoes} "
                             "iteraciones, con los mismos pasos de un caso de verdad.",
    "ui.cfd.amb.testar": "Probar el solver",
    "ui.cfd.amb.testando": "Probando…",
    "ui.cfd.amb.passou": "Prueba aprobada: la {versao} generó y verificó una malla de {n} celdas y simuló en ella el flujo, en "
                          "{processos} proceso(s).",
    "ui.cfd.amb.falhou": "La prueba del solver falló. {motivo}",
    "ui.cfd.amb.parou": "La prueba del solver se interrumpió.",
    "ui.cfd.amb.prova": "Prueba del solver {versao}",
    "ui.cfd.amb.grupo.pasta": "Carpeta de los casos",
    "ui.cfd.amb.nota_pasta": "Cada proyecto tiene una carpeta con su nombre y el final _cfd, y dentro de ella una carpeta por "
                             "análisis. Las simulaciones ocupan mucho espacio: elija un disco con margen.",
    "ui.cfd.amb.outra_pasta": "Guardar en otra carpeta, y no al lado del archivo del proyecto",
    "ui.cfd.amb.escolher_pasta": "Elegir la carpeta de los casos…",
    "ui.cfd.amb.sem_pasta": "Elija la carpeta de los casos o quite la marca.",
    "ui.cfd.amb.ao_lado": "Al lado del archivo del proyecto, cuando se guarde.",
    "ui.cfd.amb.livre": "{pasta}: {livre} GB libres.",
    "ui.cfd.amb.pasta_ruim": "La carpeta {pasta} no sirve: {motivo}",
    "ui.cfd.amb.marca": "OpenFOAM® es una marca registrada de OpenCFD Ltd. Erosion Rate no está aprobado ni avalado por ella, ni "
                        "por Keysight Technologies, que publica OpenFOAM en www.openfoam.com.",
    # ---- o painel Mensagens ----
    "ui.log.cfd.gerando": "Malla de {nome}: empezó la generación de {n} celdas, en {pasta}.",
    "ui.log.cfd.gerada": "Malla de {nome}: {n} celdas, generadas y verificadas, en {pasta}.",
    "ui.log.cfd.falhou": "Malla de {nome}: no se generó. {motivo}",
    "ui.log.cfd.parada": "Malla de {nome}: generación interrumpida. La anterior, si existía, sigue como estaba.",
    "ui.log.cfd.outra_versao": "El solver en uso es la {versao}, y el programa se probó con la {provada}.",
    "ui.log.cfd.guardada": "La carpeta de la malla anterior tenía archivos que no son del programa. Se guardó en {pasta}.",
    "ui.log.cfd.anterior": "La malla anterior de este análisis sigue en {pasta}. Borre la carpeta si ya no la necesita.",
    "ui.log.cfd.pasta_fica": "La malla de {nome} sigue en el disco, en {pasta}. El programa no la borra.",
    # ---- os desenhos ----
    "ui.des.cfd.malha_corte": "Malla: corte por el eje",
    "ui.des.cfd.malha_secao": "Malla: sección",
    "ui.des.cfd.malha_3d": "Malla: pared en 3D",
    "ui.des.titulo_cfd_malha_corte": "Malla alrededor del objetivo, cortada por el eje. Objetivo: {alvo}",
    "ui.des.titulo_cfd_malha_secao":"Sección de la malla en el medio del objetivo. Objetivo: {alvo}",
    "ui.des.titulo_cfd_malha_3d": "Malla en la pared en 3D. Objetivo: {alvo}",
    "des.cfd.extradorso": "lado de afuera del codo",
    "des.cfd.ramal": "lado del ramal",
    "des.leg.cfd.h1": "Altura de la primera celda",
    "des.leg.cfd.y_mais": "y⁺ en el centro de la primera celda",
    "des.leg.cfd.y_mais_estreito": "y⁺ de ella en el lugar más estrecho",
    "des.leg.cfd.camadas": "Capas junto a la pared",
    "des.leg.cfd.espessura": "Espesor de las capas",
    "des.leg.cfd.volta": "Caras alrededor del tubo",
    "des.leg.cfd.ao_longo": "Celdas a lo largo del tubo",
    "des.leg.cfd.celulas": "Celdas de la malla",
    "des.leg.cfd.desenhado": "Longitud dibujada, a lo largo de la línea de centro",
    "des.nota.cfd_malha_corte": "A escala, en un plano que pasa por el eje del tubo y por una línea de la malla: el de la te o el del "
                                "codo del objetivo o, en un objetivo recto, el de simetría de la malla. Rojo: la pared del "
                                "objetivo. Acerque con la rueda para ver las capas junto a la pared.",
    "des.nota.cfd_malha_esticada": "La línea de centro del objetivo no cabe en un plano que pase por una línea de la malla: aparece "
                                   "estirada, con la curva recta y los dos lados de la misma longitud. Rojo: la pared del objetivo.",
    "des.nota.cfd_malha_secao": "A escala, vista en el sentido del flujo.",
    "des.nota.cfd_malha_prevista": "Es la malla de las entradas de ahora, calculada: aparece aquí antes de generarse.",
    "des3d.nota.cfd_malha": "Las caras de la malla en la pared del tubo y en la primera sección del dibujo.",
    "des3d.nota.cfd_malha_alvo": "Amarillo: la pared del objetivo.",
    "des3d.nota.cfd_malha_parte": "La malla es demasiado grande para aparecer entera: el dibujo muestra {desenhado} m de los "
                                  "{total} m, alrededor del objetivo.",
    "ui.des3d.ajuda_malha": "Arrastre para girar; Ctrl + arrastrar, o arrastrar con el botón central, para mover; la rueda acerca "
                            "y aleja. Ajustar a la vista vuelve al objetivo.",
    # ---- os avisos ----
    "aviso.cfd.sem_malha": "Esta geometría no tiene malla. {motivo} El corte y las longitudes siguen valiendo.",
    "aviso.cfd.malha_aspecto_volta": "Las caras de la pared miden hasta {face} mm alrededor del tubo, {razao} veces la altura de "
                                     "la primera celda, y el verificador no lo señala. Por encima de {maximo} veces el resultado "
                                     "puede no ser físico: disminuya las caras del objetivo o aumente la primera celda.",
    "aviso.cfd.malha_aspecto": "Las celdas se acortaron a lo largo del tubo: en la pared tienen como máximo {maior} mm, {razao} "
                               "veces la altura de la primera. Más largas, el verificador del solver rechazaría la malla.",
    "aviso.cfd.malha_64_bits": "La malla tiene {n} millones de celdas: solo se abre en un solver con índices de 64 bits.",
    "aviso.cfd.malha_simetria": "Los codos del corte no están todos en el mismo plano: la malla es simétrica respecto al plano del "
                                "codo del objetivo y queda girada hasta {angulo}° respecto al de otro.",
    "aviso.cfd.malha_simetria_te": "Una te y un codo del corte no están en el mismo plano: la malla es simétrica respecto al plano "
                                   "de la te y queda girada hasta {angulo}° respecto al del codo.",
    "aviso.cfd.malha_lisa": "La malla es la de un interior liso con el diámetro interno D: las ondas de la carcasa del tubo "
                            "flexible no están en ella.",
    "aviso.cfd.malha_re_alto": "El número de Reynolds ({re}) pasa de {maximo}, el mayor de los ensayos de la correlación de "
                               "fricción: el y⁺ es una extrapolación.",
    "aviso.cfd.malha_sem_log": "En este flujo la región logarítmica acaba en y⁺ = {teto}, antes de {minimo}, donde empieza: "
                               "ninguna primera celda sirve para la ley de pared.",
    "aviso.cfd.malha_y_baixo": "El y⁺ de la primera celda ({valor}) es menor que {minimo}: queda antes de la región logarítmica, "
                               "donde la ley de pared no vale.",
    "aviso.cfd.malha_y_alto": "El y⁺ de la primera celda ({valor}) pasa de {teto}: en el lugar más estrecho la región logarítmica "
                              "acaba antes de ella, y la ley de pared no vale.",
    "aviso.cfd.malha_grao_sem_y": "La primera celda ({h} µm) y el grano ({d} µm) son del mismo orden de magnitud: la razón es "
                                  "{razao}. Con eso el resultado puede no ser físico. Compare mallas con alturas diferentes.",
    "aviso.cfd.malha_grao": "La primera celda ({h} µm) y el grano ({d} µm) son del mismo orden de magnitud: la razón es {razao}. "
                            "Con eso el resultado puede no ser físico. La celda sale de ese rango con y⁺ por encima de {acima} o "
                            "por debajo de {abaixo}. Compare mallas con alturas diferentes.",
    "aviso.cfd.malha_grao_sem_teto": "La primera celda ({h} µm) y el grano ({d} µm) son del mismo orden de magnitud: la razón es "
                                     "{razao}. Con eso el resultado puede no ser físico. La celda solo saldría de ese rango con y⁺ "
                                     "por encima de {acima}, más allá del final de la región logarítmica ({teto}), o por debajo "
                                     "de {abaixo}. Compare mallas con alturas diferentes.",
    # ---- os erros da malha ----
    "erro.cfd.malha_peca": "{componente}: la malla todavía no sabe hacer este componente.",
    "erro.cfd.malha_te_perto": "La te no tiene espacio para su malla: faltan {falta} m de tubo entre la boca del ramal y lo que "
                               "viene antes o después.",
    "erro.cfd.malha_te_perto_no": "La te del nodo {n} no tiene espacio para su malla: faltan {falta} m de tubo entre la boca del "
                                  "ramal y lo que viene antes o después.",
    "erro.cfd.malha_tes_girados": "La te del nodo {n} sale {angulo}° fuera de las líneas de la malla: alrededor del tubo, los ramales "
                                  "de dos tes del mismo corte tienen que estar a un múltiplo de 90° uno del otro. Con longitudes "
                                  "menores aguas arriba o aguas abajo, tal vez solo una de ellas quede en el corte.",
    "erro.cfd.malha_te_angulo": "En la te del nodo {n}, la dirección cambia {angulo}°: la malla de una te va de {minimo}° a "
                                "{maximo}°.",
    "erro.cfd.malha_aspecto_fundo": "En el fondo de la pierna ciega de la te, las celdas tendrían una razón de aspecto de {valor}, "
                                    "por encima de {maximo}, el límite del verificador del solver: aumente la primera celda o "
                                    "disminuya las caras del objetivo.",
    "erro.cfd.malha_camadas":"{n} capa(s) con esta primera celda y esta razón de crecimiento ocupan {espessura} mm, y caben "
                              "{maximo} mm.",
    "erro.cfd.malha_h1": "La primera celda ({h} mm) no cabe en los {maximo} mm que las capas pueden ocupar: disminuya el y⁺ o la "
                         "altura.",
    "erro.cfd.malha_estacoes": "La malla tendría {n} celdas a lo largo del tubo, más que {maximo}: aumente los tamaños.",
    "erro.cfd.malha_re_baixo": "El número de Reynolds ({re}) es menor que {minimo}: el flujo no es turbulento, y la altura de la "
                               "primera celda no sale del y⁺. Indique la altura.",
    "erro.cfd.malha_outra": "La malla generada no es la prevista: el verificador contó {celulas} celdas, y el programa previó "
                            "{previstas}; o los puntos y las caras de las paredes difieren.",
    "erro.cfd.malha_reprovada": "El verificador del solver rechazó la malla: {motivo}",
    "erro.cfd.malha_volume": "El volumen de la malla generada ({valor} m³) no es el previsto ({previsto} m³).",
    "erro.cfd.malha_nao_ortogonal": "La malla generada tiene no ortogonalidad de hasta {valor}°, por encima del límite de "
                                    "{maximo}°.",
    "erro.cfd.malha_aspecto": "La malla generada tiene relación de aspecto de hasta {valor}, por encima del límite de {maximo}.",
    "erro.cfd.malha_distorcao": "La malla generada tiene distorsión de hasta {valor}, por encima del límite de {maximo}.",
    # ---- os erros do solver e do disco ----
    "erro.cfd.sem_instalacao": "No se encontró ninguna instalación de OpenFOAM en este ordenador. Instálelo o indique su carpeta "
                               "en Herramientas → Entorno de CFD…",
    "erro.cfd.sem_instalacao_em": "La carpeta {pasta} no tiene una instalación de OpenFOAM que el programa use: la de "
                                  "www.openfoam.com, de precisión doble. Indique otra en Herramientas → Entorno de CFD…",
    "erro.cfd.sem_bash": "No se encontró bash, y el solver lo necesita en Linux.",
    "erro.cfd.bashrc": "El archivo etc/bashrc del solver en {pasta} no montó el entorno: {motivo}",
    "erro.cfd.espaco": "El solver en {pasta} no acepta espacios en las rutas, y su archivo etc/controlDict no tiene la clave que "
                       "los permite: use carpetas sin espacios en el nombre.",
    "erro.cfd.nao_abre": "El programa {utilitario} del solver no se abrió: {motivo}",
    "erro.cfd.falta_dll": "El programa {utilitario} del solver no se abrió porque falta una DLL, casi siempre la del MS-MPI. Vea "
                          "Herramientas → Entorno de CFD…",
    "erro.cfd.passo": "El programa {utilitario} del solver se paró con el código {codigo}. El texto entero está en {log}, y acaba "
                      "así:\n{final}",
    "erro.cfd.arquivo_do_solver": "El archivo {arquivo} del solver no es el que el programa espera: {motivo}",
    "erro.cfd.pasta_alheia": "La carpeta {pasta} tiene archivos que no son del programa, y él no escribe en ella. Cambie la "
                             "carpeta de los casos o saque esos archivos de allí.",
    "erro.cfd.indices_32": "La malla tiene {n} millones de celdas, y el solver instalado, con índices de 32 bits, no la abre.",
    "erro.cfd.disco": "No se pudo leer o escribir en {pasta}: {motivo}",
    "erro.cfd.memoria": "Faltó memoria para poner los puntos de una malla de {n} millones de celdas.",
    "erro.cfd.inesperado": "El programa falló en este trabajo: {motivo}",
}
