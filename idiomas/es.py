"""Textos en español. Las mismas claves y los mismos campos de formato que en.py y pt.py (test_idiomas.py)."""

TEXTOS: dict[str, str] = {
    # ---- ventana principal ----
    "ui.menu.arquivo": "&Archivo",
    "ui.menu.editar": "&Editar",
    "ui.menu.exibir": "&Ver",
    "ui.menu.ferramentas": "&Herramientas",
    "ui.menu.ajuda": "A&yuda",
    "ui.menu.idioma": "&Idioma",
    "ui.menu.casas": "&Decimales",
    "ui.menu.casas.todas": "Todos los dígitos (valor exacto)",
    "ui.num.copiar_exato": "Copiar el valor exacto",
    "ui.acao.novo": "&Nuevo",
    "ui.acao.abrir": "&Abrir…",
    "ui.acao.salvar": "&Guardar",
    "ui.acao.salvar_como": "Guardar &como…",
    "ui.acao.sair": "&Salir",
    "ui.acao.sobre": "A&cerca de",
    "ui.acao.manual_usuario": "Manual de &usuario",
    "ui.acao.manual_tecnico": "Manual &técnico",
    "ui.acao.exemplo": "Abrir proyecto de e&jemplo",
    "ui.exemplo.nome": "Proyecto de ejemplo",
    "ui.log.exemplo": "Proyecto de ejemplo abierto. Todavía no está en un archivo: Guardar pregunta dónde.",
    "ui.acao.erosao": "Nuevo análisis de erosión…",
    "ui.acao.choke": "Nuevo análisis de apertura mínima del estrangulador…",
    "ui.acao.editar": "Editar &entradas…",
    "ui.acao.recalcular": "&Recalcular",
    "ui.acao.duplicar": "&Duplicar",
    "ui.acao.renomear": "Re&nombrar…",
    "ui.acao.apagar": "&Eliminar",
    "ui.dock.projeto": "Proyecto",
    "ui.dock.propriedades": "Propiedades",
    "ui.dock.mensagens": "Mensajes",
    "ui.aba.modelo": "Modelo",
    "ui.aba.resultados": "Resultados",
    "ui.selecione_objeto": "Seleccione un análisis en el árbol del proyecto para ver sus propiedades.",
    "ui.status.pronto": "Listo",
    "ui.status.projeto": "Proyecto: {nome}",
    "ui.status.unidades": "Unidades: {unidades}",
    "ui.log.novo": "Proyecto nuevo.",
    "ui.log.aberto": "Abierto {caminho}.",
    "ui.log.salvo": "Guardado {caminho}.",
    "ui.log.calculado": "Calculado: {nome}.",
    "ui.log.idioma": "Idioma: {nome}.",
    "ui.dlg.abrir": "Abrir proyecto",
    "ui.dlg.salvar": "Guardar proyecto",
    "ui.dlg.filtro": "Proyecto (*.json)",
    "ui.dlg.erro_abrir": "No se pudo abrir {nome}: {erro}",
    "ui.dlg.erro_salvar": "No se pudo guardar {nome}: {erro}\nEl archivo en el disco no se modificó.",
    "ui.dlg.alteracoes_titulo": "Cambios sin guardar",
    "ui.dlg.alteracoes_texto": "El proyecto {nome} tiene cambios que no se han guardado. ¿Guardarlos antes de "
                               "continuar?",
    "ui.log.entradas_ilegiveis": "Las entradas guardadas de {nome} no se pudieron leer ({erro}). Se mantienen "
                                 "intactas en el archivo hasta que se confirmen entradas nuevas en su ventana.",
    "ui.log.tipo_desconhecido": "{nome}: esta versión no conoce el tipo de análisis \"{tipo}\". Se mantiene intacto "
                                "en el archivo.",
    "ui.log.entradas_padrao": "La ventana de {nome} se abrió con las entradas predeterminadas, porque las entradas "
                              "guardadas no se pudieron leer. Las guardadas siguen en el proyecto hasta que pulse "
                              "OK o Calcular.",
    "ui.log.migrado": "El archivo usaba el formato de proyecto {antigo} y se leyó como formato {novo}. El archivo "
                      "en el disco no cambia hasta que lo guarde; entonces se escribe en el formato {novo}.",
    "ui.log.analise_criada": "Nuevo análisis: {nome}.",
    "ui.log.duplicada": "{original} duplicado como {nome}.",
    "ui.log.renomeada": "{antigo} renombrado como {nome}.",
    "ui.log.apagada": "Eliminado: {nome}.",
    "ui.log.apagar_recusado": "{nome} no se puede eliminar porque otros análisis dependen de él: {dependentes}. "
                              "Elimine esos primero.",
    "ui.log.nao_guardado": "Las entradas no se guardaron: {erro}",
    "ui.log.manual_aberto": "Manual abierto: {caminho}.",
    "ui.log.manual_ausente": "No se encontró el archivo del manual {caminho}. Los manuales vienen con el programa, "
                             "en docs/manual/.",
    "ui.log.manual_nao_abriu": "El sistema no pudo abrir {caminho}: ¿hay un lector de PDF instalado?",
    "ui.log.video_processador": "En este ordenador la vista 3D la dibuja el procesador, más despacio: la tarjeta gráfica "
                                "no pasó la prueba que el programa hace antes de usarla (código {codigo}). Los cálculos "
                                "son los mismos. Un controlador más nuevo de la tarjeta puede resolverlo, y el programa "
                                "prueba de nuevo cuando este cambie.",
    "ui.log.video_ninguem": "La vista 3D está apagada en este ordenador: ni la tarjeta gráfica ni el procesador la "
                            "dibujaron en la prueba que el programa hace antes de usarlos (código {codigo}). El resto del "
                            "programa funciona igual. Un controlador más nuevo de la tarjeta puede resolverlo, y el "
                            "programa prueba de nuevo cuando este cambie.",
    "ui.dlg.renomear_titulo": "Renombrar análisis",
    "ui.dlg.renomear_texto": "Nombre (vacío = el nombre automático):",
    "ui.dlg.apagar_titulo": "Eliminar análisis",
    "ui.dlg.apagar_texto": "¿Eliminar {nome} del proyecto? Sus entradas salen del proyecto; el archivo en el disco "
                           "solo cambia cuando lo guarde.",
    "ui.sobre.titulo": "Acerca de",
    "ui.sobre.fechar": "Cerrar",
    "ui.sobre.aba.programa": "Programa",
    "ui.sobre.aba.licenca": "Licencia",
    "ui.sobre.aba.terceiros": "Avisos de terceros",
    "ui.sobre.versao": "Versión {versao}",
    "ui.sobre.modelo": "Versión del modelo de cálculo {versao}",
    "ui.sobre.partes": "Python {python} · Qt {qt} · PyQt {pyqt}",
    "ui.sobre.resumo": "Erosión por partículas de arena en componentes de tubería.",
    "ui.sobre.independencia": "Erosion Rate es un proyecto independiente: no está afiliado a quien publica la referencia de cálculo, ni "
                              "respaldado, patrocinado o aprobado por ella. La referencia y los términos de uso están en el archivo "
                              "README que viene con el programa.",
    "ui.sobre.responsabilidade": "Los resultados son responsabilidad de quien los usa: compárelos con la referencia de cálculo antes de "
                                 "cualquier decisión de diseño o integridad.",
    "ui.sobre.codigo": "Código fuente: {endereco}",
    "ui.sobre.ausente": "Este archivo no vino con el programa: {caminho}",
    "ui.resultados.variavel": "Variable:",
    "ui.resultados.posicao": "Posición",
    "ui.resultados.valor": "Valor",
    "ui.resultados.grandeza": "Magnitud",
    "ui.resultados.saidas": "Erosión",
    "ui.resultados.intermediarios": "Valores intermedios",
    "ui.msg.filtro": "Mostrar:",
    "ui.msg.filtro.todas": "Todos",
    "ui.msg.filtro.info": "Información",
    "ui.msg.filtro.aviso": "Advertencias",
    "ui.msg.filtro.erro": "Errores",
    "ui.msg.gravidade.info": "Info",
    "ui.msg.gravidade.aviso": "Advertencia",
    "ui.msg.gravidade.erro": "Error",
    "ui.msg.col.hora": "Hora",
    "ui.msg.col.gravidade": "Gravedad",
    "ui.msg.col.origem": "Origen",
    "ui.msg.col.texto": "Mensaje",
    "ui.msg.copiar": "Copiar",
    "ui.msg.exportar": "Exportar…",
    "ui.msg.limpar": "Borrar",
    "ui.msg.exportar_titulo": "Exportar mensajes",
    "ui.msg.exportar_filtro": "Archivo de texto (*.txt)",
    "ui.msg.erro_exportar": "No se pudo exportar {nome}: {erro}",
    "ui.msg.exportado": "Mensajes exportados a {caminho}.",
    # ---- análisis (árbol del proyecto y Properties) ----
    "ui.arvore.col.nome": "Nombre",
    "ui.arvore.col.estado": "Estado",
    "ui.analise.tipo.erosao": "Erosión",
    "ui.analise.tipo.choke_abertura": "Apertura mínima del estrangulador",
    "ui.analise.nome.erosao": "Erosión {n} — {componente}",
    "ui.analise.nome.automatico": "{tipo} {n}",
    "ui.analise.nome.desconhecido": "Análisis {n} de tipo desconocido \"{tipo}\"",
    "ui.analise.estado.nao_calculada": "No calculado",
    "ui.analise.estado.calculada": "Calculado",
    "ui.analise.estado.desatualizada": "Desactualizado",
    "ui.analise.estado.erro_entrada": "Error de entrada",
    "ui.analise.estado.erro_calculo": "Error de cálculo",
    "ui.analise.estado.tipo_desconhecido": "Tipo desconocido",
    "ui.analise.motivo.tipo": "Esta versión no conoce el tipo de análisis \"{tipo}\". Se mantiene intacto en el "
                              "archivo.",
    "ui.analise.motivo.desatualizada": "Las entradas, o un análisis del que depende, cambiaron después del último "
                                       "cálculo. Recalcule para actualizar los resultados.",
    "ui.prop.grupo.projeto": "Proyecto",
    "ui.prop.grupo.analise": "Análisis",
    "ui.prop.grupo.entradas": "Entradas",
    "ui.prop.grupo.resultados": "Resultados",
    "ui.prop.grupo.avisos": "Advertencias (último cálculo)",
    "ui.prop.grupo.cadeia": "Cadena",
    "ui.prop.tipo": "Tipo:",
    "ui.prop.nome": "Nombre:",
    "ui.prop.estado": "Estado:",
    "ui.prop.motivo": "Motivo:",
    "ui.prop.arquivo": "Archivo:",
    "ui.prop.sem_arquivo": "(todavía no guardado)",
    "ui.prop.unidades": "Unidades:",
    "ui.prop.n_analises": "Análisis:",
    "ui.prop.depende_de": "Depende de:",
    "ui.prop.usada_por": "Usado por:",
    "ui.prop.nenhuma": "ninguno",
    "ui.prop.sim": "sí",
    "ui.prop.nao": "no",
    "ui.prop.nao_informado": "no informado",
    "ui.aba.graficos": "Gráficos",
    "ui.exportar.filtro": "Imagen PNG (*.png);;Dibujo SVG (*.svg);;Documento PDF (*.pdf)",
    # ---- pestaña Modelo (dibujo del componente) ----
    "ui.des.titulo": "{componente} — dibujo acotado",
    "ui.des.sem_caso": "Ningún análisis de erosión seleccionado. Seleccione uno en el árbol del proyecto, o cree "
                       "uno en Herramientas → Nuevo análisis de erosión…",
    "ui.des.erro": "No se puede hacer el dibujo: {erro}",
    "ui.des.ajustar": "Ajustar a la vista",
    "ui.des.exportar": "Exportar…",
    "ui.des.exportar_titulo": "Exportar dibujo",
    "ui.des.unidade": "Unidad",
    "des.cota.d": "D",
    "des.cota.d1": "D1",
    "des.cota.d2": "D2",
    "des.cota.d_choke": "d",
    "des.cota.r_c": "R·D",
    "des.cota.alfa": "α",
    "des.cota.h": "h",
    "des.cota.r_galeria": "R",
    "des.cota.folga": "D (holgura)",
    "des.leg.d": "Diámetro interno D",
    "des.leg.d1": "Diámetro aguas arriba D1",
    "des.leg.d2": "Diámetro aguas abajo D2",
    "des.leg.r": "Radio de curvatura R (en diámetros)",
    "des.leg.r_c": "Radio de la línea central R·D",
    "des.leg.alfa": "Ángulo de impacto α",
    "des.leg.l_cone": "Longitud del cono (D1 − D2)/(2·tan α)",
    "des.leg.h": "Altura de la soldadura h",
    "des.leg.mbr": "Menor radio de curvatura en operación",
    "des.leg.gf_carcaca": "Factor de la carcasa",
    "des.leg.d_choke": "Diámetro interno del tubo aguas arriba d",
    "des.leg.r_galeria": "Radio de la galería R",
    "des.leg.folga": "Holgura jaula-cuerpo D",
    "des.leg.h_galeria": "Altura de la galería H",
    "des.leg.a_g": "Área de la galería A_g = 2·H·D",
    "des.leg.r_diametros": "R/D (radio en anchos de holgura)",
    "des.nota.esquematico": "Lo acotado está a escala; lo que no tiene cota es esquemático.",
    "des.nota.curva_90": "El codo se dibuja con deflexión de 90°: el modelo de codo no usa el ángulo de "
                         "deflexión. Los tramos rectos son esquemáticos. Punto rojo: el punto de impacto, con el "
                         "ángulo α, en la pared externa.",
    "des.nota.raio_interno": "R ≤ 0,5 diámetros: el codo no tiene pared interna (R·D ≤ D/2).",
    "des.nota.alfa_padrao": "El ángulo de impacto en la soldadura es desconocido: se usa y se dibuja el "
                            "conservador de 60°.",
    "des.nota.f_conservador": "La sonda usa el F(α) = 1 conservador; el ángulo aún define el área de impacto.",
    "des.nota.vista_cima": "Vista superior: la jaula (gris) y la pared del cuerpo alrededor de la galería (rojo). "
                           "La altura H de la galería está en la tabla.",
    "des.nota.entrada_maior": "El tubo aguas arriba es más ancho que el cuerpo del choke: la entrada no se dibuja.",
    # ---- pestaña Gráficos ----
    "ui.graf.grupo.grafico": "Gráfico",
    "ui.graf.grupo.sensibilidade": "Sensibilidad",
    "ui.graf.grupo.vida": "Vida del espesor",
    "ui.graf.tipo": "Gráfico:",
    "ui.graf.tipo.sensibilidade": "Sensibilidad a una entrada",
    "ui.graf.tipo.vida": "Pérdida acumulada y vida",
    "ui.graf.tipo.f_alfa": "Función del ángulo de impacto F(α)",
    "ui.graf.tipo.validacao": "Ensayos de validación",
    "ui.graf.campo": "Entrada variada:",
    "ui.graf.saida": "Resultado en el gráfico:",
    "ui.graf.inicio": "Desde:",
    "ui.graf.fim": "Hasta:",
    "ui.graf.n": "Número de puntos:",
    "ui.graf.espessura": "Sobreespesor de erosión:",
    "ui.graf.horizonte": "Período:",
    "ui.graf.desenhar": "Dibujar",
    "ui.graf.sem_caso": "Ningún análisis de erosión seleccionado. Seleccione uno en el árbol del proyecto, o cree "
                        "uno en Herramientas → Nuevo análisis de erosión…",
    "ui.graf.aperte_desenhar": "Pulse Dibujar para calcular y trazar este caso.",
    "ui.graf.erro": "No se puede trazar el gráfico: {erro}",
    "ui.graf.curva_modelo": "Modelo de erosión",
    "ui.graf.ponto_operacao": "Punto de operación",
    "ui.graf.ponto_texto": "Punto de operación: x = {x!r}, y = {y!r}",
    "ui.graf.recusados": "{n} de {total} puntos fueron rechazados por el cálculo y quedaron como hueco "
                         "(el primero: {erro})",
    "ui.graf.sem_saida": "{n} puntos no tienen valor para este resultado (requiere una entrada no indicada).",
    "ui.graf.fora_de_faixa": "{n} de {total} puntos están fuera de un rango: el de aplicación del modelo o el de las "
                             "velocidades del ensayo del material.",
    "ui.graf.sem_taxa": "Este caso no tiene pérdida anual E_L,y.",
    "ui.graf.tempo": "Tiempo",
    "ui.graf.perda": "Pérdida acumulada E(t) = E_L,y·t",
    "ui.graf.limite": "Sobreespesor de erosión",
    "ui.graf.vida": "Vida",
    "ui.graf.taxa_texto": "Pérdida anual E_L,y = {taxa!r} mm/año",
    "ui.graf.vida_texto": "Vida para consumir {e_adm!r} mm: {anos!r} años",
    "ui.graf.vida_infinita": "E_L,y = 0: la pérdida no avanza (no hay vida finita).",
    "ui.graf.vida_alem": "La vida supera el período mostrado ({horizonte!r} años).",
    "ui.graf.f_nao_usa": "El modelo de {componente} no usa la función del ángulo de impacto F(α).",
    "ui.graf.f_material": "F(α) — {material}",
    "ui.graf.f_texto": "Caso: α = {alfa!r}°, F(α) = {f!r}",
    "ui.graf.f_conservador": "El caso usa el F(α) = {f!r} conservador (la curva queda como referencia).",
    "ui.graf.val.eixo_x": "Tasa de erosión medida",
    "ui.graf.val.eixo_y": "Tasa de erosión calculada",
    "ui.graf.val.programa": "Este programa",
    "ui.graf.val.impresso": "Referencia (impreso)",
    "ui.graf.val.igual": "Calculado = medido",
    "ui.graf.val.fator": "Factor 2",
    "ui.graf.val.resumo": "{dentro} de {total} ensayos dentro del factor 2 del valor medido (programa / medido de "
                          "{minimo!r} a {maximo!r}).",
    "ui.graf.val.linha": "{ensaio}: programa {programa!r}, medido {medido!r}, razón {razao!r} (cálculo impreso "
                         "{impresso!r}) mm/ton",
    "ui.graf.val.fora": "— fuera del factor 2",
    "ui.graf.val.nota": "Valor medido: la profundidad de erosión dividida por la masa de arena del ensayo, exacta (los "
                        "ensayos multifásicos en codo dan la tasa medida directamente). El criterio de validación de "
                        "la referencia de cálculo, «dentro de ±2 del resultado del ensayo», se lee como un factor 2. "
                        "Son los ensayos de validación de la referencia de cálculo; no usan el caso del proyecto.",
    "ui.val.ensaio.E_1": "Codo, gas natural, 4 pulg. (escala real)",
    "ui.val.ensaio.E_2": "Codo, aire, 5 pulg.",
    "ui.val.ensaio.E_3": "Codo, aire, 2 pulg. (escala reducida)",
    "ui.val.ensaio.E_4": "Codo, gas–líquido, 1 pulg., caso {caso}",
    "ui.val.ensaio.E_5_F_alfa": "Sonda intrusiva, gas natural, 4 pulg., F(α)",
    "ui.val.ensaio.E_5_F_1": "Sonda intrusiva, gas natural, 4 pulg., F = 1",
    "ui.graf.dica.inicio": "Volver a la vista inicial",
    "ui.graf.dica.voltar": "Vista anterior",
    "ui.graf.dica.avancar": "Vista siguiente",
    "ui.graf.dica.mover": "Mover (botón izquierdo) y acercar (botón derecho)",
    "ui.graf.dica.zoom": "Acercar un rectángulo",
    "ui.graf.dica.exportar": "Exportar el gráfico (PNG, SVG, PDF)",
    "ui.graf.exportar_titulo": "Exportar gráfico",
    # ---- ventana de erosión ----
    "ui.ero.titulo": "Cálculo de erosión",
    "ui.ero.aba.componente": "Componente",
    "ui.ero.aba.fluido": "Fluido",
    "ui.ero.aba.areia": "Arena",
    "ui.ero.aba.resultados": "Resultados",
    "ui.ero.grupo.componente": "Componente y material",
    "ui.ero.grupo.geometria": "Geometría",
    "ui.ero.grupo.modo": "Entrada del flujo",
    "ui.ero.grupo.fases": "Fases",
    "ui.ero.grupo.black_oil": "Modelo black oil",
    "ui.ero.grupo.particula": "Partículas",
    "ui.ero.grupo.carga": "Carga de arena",
    "ui.ero.calcular": "Calcular",
    "ui.ero.n_avisos": "{n} advertencia(s) — vea el panel Mensajes.",
    "ui.ero.sem_avisos": "Sin advertencias.",
    "ui.ero.erro": "No se puede calcular: {erro}",
    "ui.ero.informado": "indicado",
    "ui.ero.nota_precisao": "Los resultados se muestran con los decimales elegidos en Ver → Decimales; el valor "
                            "exacto está en la ayuda emergente y en Copiar. La exactitud del modelo es la que "
                            "declara la referencia de cálculo para cada componente.",
    "ui.chk.titulo": "Apertura mínima del estrangulador",
    "ui.chk.grupo.escoamento": "Presiones y densidades de la mezcla",
    "ui.chk.p1": "Presión aguas arriba P1:",
    "ui.chk.p2": "Presión aguas abajo P2:",
    "ui.chk.rho1": "Densidad de la mezcla aguas arriba ρ1,m:",
    "ui.chk.rho2": "Densidad de la mezcla aguas abajo ρ2,m:",
    "ui.chk.grupo.areia": "Carga de arena",
    "ui.chk.unidade": "Unidad de la carga:",
    "ui.chk.carga": "Carga de arena:",
    "ui.chk.res.v_c": "Velocidad de estrangulamiento V_c [m/s]",
    "ui.chk.res.carga_g_s": "Carga de arena [g/s]",
    "ui.chk.res.abertura": "Apertura mínima [% del Cv máximo de la jaula]",
    "ui.chk.faixa": "Rango de operación recomendado: de {abertura} % a 100 % del Cv máximo de la jaula.",
    "ui.chk.fora": "La velocidad de estrangulamiento está por encima de la tabla de orientación: no hay apertura "
                   "mínima.",
    "ui.chk.grupo.tabela": "Tabla de orientación: apertura mínima [% del Cv máximo de la jaula]",
    "ui.chk.col": "{inicio} ≤ V_c < {fim} m/s",
    "ui.chk.col_ultima": "{inicio} ≤ V_c ≤ {fim} m/s",
    "ui.chk.lin_primeira": "arena < {fim} g/s",
    "ui.chk.lin": "{inicio} ≤ arena < {fim} g/s",
    "ui.chk.lin_ultima": "arena ≥ {inicio} g/s",
    "ui.chk.nota": "V_c = (4·(P1 − P2) / (ρ1,m + ρ2,m))^0,5, con las presiones en Pa. La tabla se lee con la carga "
                   "de arena en g/s; una carga en kg/s o ton/año se convierte exactamente (0,1 g/s = 3,1536 "
                   "ton/año). Cada rango incluye su límite inferior y excluye el superior: un valor sobre el límite "
                   "recibe la apertura mayor. La tabla es un ejemplo: ajústela a las recomendaciones del fabricante "
                   "del estrangulador.",
    "ui.campo.componente": "Componente:",
    "ui.campo.material": "Material del blanco:",
    "ui.campo.agente": "Agente erosivo:",
    "ui.campo.arranjo": "Disposición de la tubería:",
    "ui.campo.gf_valor": "Factor de geometría:",
    "ui.campo.d": "Diámetro interno:",
    "ui.campo.d1": "Diámetro aguas arriba D1:",
    "ui.campo.d_flexivel": "Menor diámetro interno de la carcasa:",
    "ui.campo.d_choke": "Diámetro interno del tubo aguas arriba:",
    "ui.campo.r": "Radio de curvatura (en diámetros):",
    "ui.campo.d2": "Diámetro aguas abajo D2:",
    "ui.campo.alfa_reducao": "Ángulo del cono de la reducción:",
    "ui.campo.alfa_solda": "Ángulo de impacto en la soldadura:",
    "ui.campo.h_solda": "Altura de la soldadura:",
    "ui.campo.alfa_sonda": "Ángulo de la sonda:",
    "ui.campo.f_conservador": "F(α) = 1 (conservador)",
    "ui.campo.mbr": "Menor radio de curvatura en operación:",
    "ui.campo.gf_carcaca": "Factor de la carcasa:",
    "ui.campo.t_fita": "Espesor del fleje de la carcasa:",
    "ui.campo.fracao_toleravel": "Fracción tolerable del fleje:",
    "ui.campo.r_galeria": "Radio de la galería:",
    "ui.campo.folga": "Holgura jaula–cuerpo:",
    "ui.campo.h_galeria": "Altura de la galería:",
    "ui.campo.modo_fluido": "Entrada:",
    "ui.campo.v_ls": "Velocidad superficial del líquido:",
    "ui.campo.v_gs": "Velocidad superficial del gas:",
    "ui.campo.m_l": "Caudal másico de líquido:",
    "ui.campo.m_g": "Caudal másico de gas:",
    "ui.campo.rho_l": "Densidad del líquido:",
    "ui.campo.rho_g": "Densidad del gas:",
    "ui.campo.mu_l": "Viscosidad del líquido:",
    "ui.campo.mu_g": "Viscosidad del gas:",
    "ui.campo.q_o": "Caudal de petróleo (estándar):",
    "ui.campo.wc": "Corte de agua:",
    "ui.campo.gor": "Relación gas–petróleo:",
    "ui.campo.p_bara": "Presión:",
    "ui.campo.t_c": "Temperatura:",
    "ui.campo.rho_o": "Densidad del petróleo (estándar):",
    "ui.campo.rho_w": "Densidad del agua (estándar):",
    "ui.campo.mw": "Masa molar del gas:",
    "ui.campo.z": "Factor de compresibilidad del gas:",
    "ui.campo.mu_o": "Viscosidad del petróleo:",
    "ui.campo.mu_w": "Viscosidad del agua:",
    "ui.campo.mu_g_bo": "Viscosidad del gas (black oil):",
    "ui.campo.d_p": "Diámetro de partícula (d50):",
    "ui.campo.rho_p": "Densidad de partícula:",
    "ui.campo.unidade_areia": "Unidad de la carga:",
    "ui.campo.carga": "Carga de arena:",
    "ui.campo.massa_total": "Masa total de arena:",
    "modo.velocidades": "Velocidades superficiales",
    "modo.vazoes": "Caudales másicos",
    "modo.black_oil": "Modelo black oil",
    "unidade.kg_s": "kg/s",
    "unidade.g_s": "g/s",
    "unidade.ton_ano": "t/año",
    "unidade.ppmw": "ppmW",
    "unidade.ppmv": "ppmV",
    "unidade.ano": "años",
    "unidade.mm_ano": "mm/año",
    # ---- resultados ----
    "res.e_lm_mm_ton": "Pérdida de espesor relativa E_L,m",
    "res.e_ly_mm_ano": "Pérdida de espesor anual E_L,y",
    "res.e_mm": "Pérdida de espesor acumulada E",
    "inter.alpha_graus": "Ángulo de impacto α",
    "inter.grupo_A": "Grupo adimensional A",
    "inter.beta": "Relación de densidades β",
    "inter.gama": "Relación partícula/diámetro γ",
    "inter.gama_c": "Relación crítica γc",
    "inter.G": "Corrección por tamaño de partícula G",
    "inter.A_t": "Área expuesta a la erosión A_t",
    "inter.F_alpha": "Función de ángulo F(α)",
    "inter.C1": "Factor de modelo C1",
    "inter.GF": "Factor de geometría GF",
    "inter.U_p": "Velocidad de impacto U_p",
    "inter.Re_D": "Número de Reynolds Re_D",
    "inter.b": "Exponente b",
    "inter.c": "Exponente c",
    "inter.A_ratio": "Relación de áreas A_ratio",
    "inter.C2": "Corrección de partícula C2",
    "inter.E_Lm_x_carga_anual": "E_L,m × carga anual de arena",
    "inter.h": "Altura de la soldadura h",
    "inter.R_diametros": "Radio de curvatura (diámetros)",
    "inter.GF_carcaca": "Factor de la carcasa",
    "inter.erosao_toleravel_mm": "Erosión tolerable de la carcasa",
    "inter.vida_anos": "Vida de la carcasa a la erosión",
    "inter.A_g": "Área de la galería A_g",
    "inter.V_ls": "Velocidad superficial del líquido V_ls",
    "inter.V_gs": "Velocidad superficial del gas V_gs",
    "inter.V_m": "Velocidad de la mezcla V_m",
    "inter.rho_m": "Densidad de la mezcla ρ_m",
    "inter.mu_m": "Viscosidad de la mezcla μ_m",
    "inter.Q_m": "Caudal real Q_m",
    "inter.m_p": "Caudal másico de arena m_p",
    "inter.K": "Constante de erosión del material K",
    # ---- componentes ----
    "componente.curva": "Codo",
    "componente.te_cego": "Te ciega",
    "componente.reducao": "Reducción",
    "componente.tubo_reto": "Tubo recto y liso",
    "componente.solda_face": "Junta soldada — cara hacia el flujo",
    "componente.solda_jusante": "Junta soldada — lado aguas abajo",
    "componente.sonda": "Sonda intrusiva de erosión",
    "componente.flexivel": "Tubería flexible (carcasa entrelazada)",
    "componente.choke_galeria": "Galería de estrangulador",
    # ---- materiales ----
    "material.aco_carbono": "Acero al carbono",
    "material.duplex": "Acero inoxidable dúplex",
    "material.ss316": "Acero inoxidable SS316",
    "material.liga_niquel": "Aleación a base de níquel",
    "material.grp_epoxi": "PRFV/epoxi",
    "material.grp_vinil_ester": "PRFV/éster vinílico",
    "material.pead": "PEAD",
    "material.aluminio": "Aluminio",
    "material.wc_dc05": "Carburo de tungsteno DC-05",
    "material.wc_cs10": "Carburo de tungsteno CS-10",
    "material.wc_cr37": "Carburo de tungsteno CR-37",
    "material.al2o3_95": "Óxido de aluminio 95% Al2O3",
    "material.al2o3_995": "Óxido de aluminio 99,5% Al2O3",
    "material.zirconia_psz": "Cerámica de circonia PSZ",
    "material.zirconia_zro2_y3": "Cerámica de circonia ZrO2-Y3",
    "material.sic": "Carburo de silicio SiC",
    "material.si3n4": "Nitruro de silicio Si3N4",
    "material.tib2": "Diboruro de titanio TiB2",
    "material.b4c": "Carburo de boro B4C",
    "material.sisic": "Cerámica de carburo de silicio SiSiC",
    # ---- agentes erosivos ----
    "agente.quartzo": "Arena de cuarzo",
    "agente.calcita": "Calcita",
    "agente.barita": "Barita",
    "agente.propante_inteiro": "Apuntalante (entero)",
    "agente.propante_triturado": "Apuntalante (triturado)",
    "agente.cavaco_metalico": "Virutas metálicas",
    # ---- disposiciones ----
    "arranjo.isolado": "Componente aislado (> 10 D aguas arriba)",
    "arranjo.mesmo_plano": "Componentes en el mismo plano (< 10 D)",
    "arranjo.fora_do_plano": "Componentes fuera del plano (< 10 D)",
    "arranjo.desconhecido": "Disposición desconocida",
    "arranjo.personalizado": "Factor indicado",
    # ---- parámetros de los límites de aplicación ----
    "param.d_p_mm": "diámetro de partícula",
    "param.rho_p": "densidad de partícula",
    "param.d": "diámetro interno del tubo",
    "param.r_curvatura": "radio de curvatura",
    "param.rho_t": "densidad del material del tubo",
    "param.v_ls": "velocidad superficial del líquido",
    "param.v_gs": "velocidad superficial del gas",
    "param.rho_l": "densidad del líquido",
    "param.rho_g": "densidad del gas",
    "param.mu_l": "viscosidad del líquido",
    "param.mu_g": "viscosidad del gas",
    "param.ppmv": "concentración de partículas",
    # ---- advertencias ----
    "aviso.fora_tabela_4_1": "El parámetro {param} ({valor!r} {unidade}) está fuera del rango de aplicación "
                             "del modelo [{minimo!r}, {maximo!r}] {unidade}.",
    "aviso.reducao_angulo": "El ángulo de la reducción {valor!r}° está fuera del rango de validez del modelo "
                            "[{minimo!r}, {maximo!r}]°.",
    "aviso.solda_angulo_padrao": "Ángulo de impacto en la soldadura desconocido: se usó el valor conservador "
                                 "{valor!r}°.",
    "aviso.modelo_so_aco": "Este modelo se estableció para acero; el material «{material}» está fuera de su base.",
    "aviso.sonda_angulo": "El ángulo de la sonda {valor!r}° está fuera del rango del modelo "
                          "[{minimo!r}, {maximo!r}]°.",
    "aviso.sonda_inversa_v_baixa": "Velocidad de flujo {valor!r} m/s por debajo de {minimo!r} m/s: no debe "
                                   "usarse el caudal de arena obtenido de la lectura de la sonda.",
    "aviso.flexivel_r_maximo": "Radio de curvatura de {valor!r} diámetros por encima de {maximo!r}: el modelo "
                               "de codo no se aplica a la tubería flexible.",
    "aviso.riser.r_abaixo_mbr": "El perfil tiene un radio de curvatura de {r!r} m en el punto {ponto} (s = {s!r} m), "
                                "menor que el MBR de diseño de {mbr!r} m usado en el cálculo.",
    "aviso.riser.r_do_perfil": "Se eligió el radio local del perfil para el cálculo. La referencia de cálculo pide el "
                               "menor radio de curvatura en operación, considerando también el comportamiento "
                               "dinámico; el MBR de diseño es el valor conservador.",
    "aviso.riser.catenaria_estatica": "Catenaria estática: sin rigidez a la flexión, sin corriente, sin movimiento de "
                                      "la unidad, sin dinámica, fondo plano. Es un perfil de referencia, no un "
                                      "análisis global.",
    "aviso.riser.r_acima_mbr": "El menor radio del perfil ({r!r} m) es mayor que el MBR de diseño ({mbr!r} m): la "
                               "pérdida sale menor que con el MBR de diseño (menos conservadora).",
    "aviso.riser.r_acima_50d": "{n} puntos tienen radio de curvatura por encima de {maximo!r} diámetros (hasta "
                               "{maior!r}): allí el modelo de codo no se aplica a la tubería flexible.",
    "aviso.secao.falta.carcaca": "Sección transversal: la familia {familia} tiene carcasa, y las capas no la tienen.",
    "aviso.secao.falta.barreira_pressao": "Sección transversal: la familia {familia} tiene barrera de presión "
                                          "interna, y las capas no la tienen.",
    "aviso.secao.falta.armadura_pressao": "Sección transversal: la familia {familia} tiene armadura de presión, y "
                                          "las capas no la tienen.",
    "aviso.secao.falta.armadura_tracao": "Sección transversal: la familia {familia} tiene armaduras de tracción, y "
                                         "las capas no las tienen.",
    "aviso.secao.falta.capa_externa": "Sección transversal: la familia {familia} tiene cubierta externa, y las capas "
                                      "no la tienen.",
    "aviso.secao.pressao_na_ii": "Sección transversal: la capa {camada} es una armadura de presión, y la familia II "
                                 "no la tiene (en ella, las armaduras de tracción llevan el esfuerzo circunferencial).",
    "aviso.secao.tracao_impar": "Sección transversal: número impar de capas de armadura de tracción ({n}); las "
                                "armaduras de tracción se enrollan cruzadas, en pares (en general dos o cuatro).",
    "aviso.secao.ordem.barreira_armadura_pressao": "Sección transversal: la capa {dentro} (barrera de presión "
                                                   "interna) está fuera de la capa {fora} (armadura de presión); la "
                                                   "armadura de presión apoya la barrera de presión interna por "
                                                   "fuera.",
    "aviso.secao.ordem.barreira_anticolapso": "Sección transversal: la capa {dentro} (barrera de presión interna) "
                                              "está fuera de la capa {fora} (cubierta anticolapso); la cubierta "
                                              "anticolapso quita la presión del mar de encima de la barrera de "
                                              "presión interna, por fuera.",
    "aviso.secao.ordem.barreira_intermediaria": "Sección transversal: la capa {dentro} (barrera de presión interna) "
                                                "está fuera de la capa {fora} (cubierta intermedia); la cubierta "
                                                "intermedia va entre la barrera de presión interna y la cubierta "
                                                "externa.",
    "aviso.secao.ordem.barreira_tracao": "Sección transversal: la capa {dentro} (barrera de presión interna) está "
                                         "fuera de la capa {fora} (armadura de tracción); las armaduras van por "
                                         "fuera de la barrera de presión interna.",
    "aviso.secao.ordem.pressao_tracao": "Sección transversal: la capa {dentro} (armadura de presión) está fuera de "
                                        "la capa {fora} (armadura de tracción); la armadura de presión va por dentro "
                                        "de las armaduras de tracción.",
    "aviso.secao.ordem.tracao_antiflambagem": "Sección transversal: la capa {dentro} (armadura de tracción) está "
                                              "fuera de la capa {fora} (capa antipandeo); la capa antipandeo sujeta "
                                              "las armaduras de tracción por fuera.",
    "aviso.secao.ordem.tracao_isolamento": "Sección transversal: la capa {dentro} (armadura de tracción) está fuera "
                                           "de la capa {fora} (aislamiento); el aislamiento va entre las armaduras "
                                           "de tracción y la cubierta externa.",
    "aviso.secao.ordem.tracao_capa_externa": "Sección transversal: la capa {dentro} (armadura de tracción) está "
                                             "fuera de la capa {fora} (cubierta externa); la cubierta externa va "
                                             "sobre las armaduras de tracción.",
    "aviso.secao.ordem.anticolapso_capa_externa": "Sección transversal: la capa {dentro} (cubierta anticolapso) "
                                                  "está fuera de la cubierta externa más exterior (capa {fora}); la "
                                                  "cubierta anticolapso va por debajo de la cubierta externa.",
    "aviso.secao.ordem.intermediaria_capa_externa": "Sección transversal: la capa {dentro} (cubierta intermedia) "
                                                    "está fuera de la cubierta externa más exterior (capa {fora}); la "
                                                    "cubierta intermedia va entre la barrera de presión interna y la "
                                                    "cubierta externa.",
    "aviso.secao.ordem.antiflambagem_capa_externa": "Sección transversal: la capa {dentro} (capa antipandeo) está "
                                                    "fuera de la cubierta externa más exterior (capa {fora}); la capa "
                                                    "antipandeo va por debajo de la cubierta externa.",
    "aviso.secao.ordem.isolamento_capa_externa": "Sección transversal: la capa {dentro} (aislamiento) está fuera de "
                                                 "la cubierta externa más exterior (capa {fora}); el aislamiento va "
                                                 "entre las armaduras de tracción y la cubierta externa.",
    "aviso.secao.ordem.capa_externa_camada_externa": "Sección transversal: la capa {dentro} (cubierta externa) está "
                                                     "fuera de la capa {fora} (capa externa de protección); la capa "
                                                     "de protección va sobre la cubierta externa.",
    "aviso.choke_incerteza": "El modelo de la galería del estrangulador no es más preciso que un factor "
                             "±{fator!r} en la tasa de erosión prevista.",
    "aviso.choke_vc_fora": "Velocidad de estrangulamiento {valor!r} m/s por encima de la tabla de orientación "
                           "({maximo!r} m/s).",
    "aviso.choke_exemplo": "La orientación de apertura del estrangulador es un ejemplo; ajústela a las "
                           "recomendaciones del fabricante.",
    # ---- errores ----
    "erro.nao_finito": "{nome} debe ser un número finito (recibido {valor}).",
    "erro.nao_positivo": "{nome} debe ser mayor que cero (recibido {valor}).",
    "erro.negativo": "{nome} no puede ser negativo (recibido {valor}).",
    "erro.fora_do_dominio": "{nome} = {valor} está fuera de [{minimo}, {maximo}].",
    "erro.caixa.numero": "{campo} \"{texto}\" no es un número (use punto decimal, sin separador de miles).",
    "erro.caixa.faixa": "{campo} \"{texto}\" está fuera del rango que acepta el campo, de {minimo} a {maximo}.",
    "erro.material_desconhecido": "Material desconocido: {chave}.",
    "erro.agente_desconhecido": "Agente erosivo desconocido: {chave}.",
    "erro.agente_sem_dado_para_material": "No hay orientación para {agente} sobre {material}: la práctica "
                                          "recomendada solo la da para acero.",
    "erro.gf_sem_valor": "El factor de geometría indicado necesita un valor.",
    "erro.gf_menor_que_um": "El factor de geometría debe ser al menos 1 (recibido {valor}).",
    "erro.sem_escoamento": "No hay flujo: líquido y gas son ambos cero.",
    "erro.falta_propriedade": "La propiedad {nome} es obligatoria para una fase que fluye.",
    "erro.black_oil_sem_oleo": "El modelo black oil necesita petróleo (corte de agua menor que 1).",
    "erro.reynolds_baixo": "Número de Reynolds {re!r} demasiado bajo para el modelo (requiere flujo turbulento).",
    "erro.reducao_d2_maior": "El diámetro aguas abajo D2 ({d2}) debe ser menor que D1 ({d1}).",
    "erro.gf_carcaca_minimo": "El factor de la carcasa debe ser al menos {minimo!r} (recibido {valor}).",
    "erro.ensaio_tamanhos": "Datos de ensayo: {n_u} velocidades para {n_e} pérdidas.",
    "erro.ensaio_poucos": "Datos de ensayo: se necesitan al menos 2 velocidades (recibidas {n}).",
    "erro.ensaio_velocidades_repetidas": "Datos de ensayo: las velocidades deben ser distintas.",
    "erro.caso_chave_desconhecida": "Campo(s) desconocido(s) en el caso: {chaves}.",
    "erro.projeto.raiz": "el contenido no es un proyecto (el archivo debe contener un objeto JSON)",
    "erro.projeto.formato": "el formato de proyecto {formato} no es compatible (esta versión lee el formato "
                            "{esperado})",
    "erro.projeto.campo": "el campo \"{campo}\" del proyecto tiene el tipo incorrecto",
    "erro.projeto.codificacao": "el archivo no es texto UTF-8 (byte inválido en la posición {posicao})",
    "erro.projeto.json": "el archivo no es JSON válido (línea {linha}, columna {coluna})",
    "erro.projeto.chave_repetida": "la clave \"{chave}\" aparece dos veces en el mismo objeto, y el archivo queda "
                                   "ambiguo",
    "erro.projeto.nao_finito": "el archivo contiene {valor}, que no es un número JSON válido",
    "erro.componente_desconhecido": "Componente desconocido: {chave}.",
    "erro.modo_fluido_desconhecido": "Entrada de flujo desconocida: {chave}.",
    "erro.rho_p_obrigatoria": "La densidad de partícula debe indicarse para {agente}.",
    "erro.sensibilidade_campo": "La entrada {campo} no se puede variar para este componente.",
    "erro.sensibilidade_campo_vazio": "La entrada {campo} no tiene valor en este caso.",
    "erro.sensibilidade_faixa": "El inicio del rango ({inicio}) debe ser menor que el final ({fim}).",
    "erro.sensibilidade_pontos": "El número de puntos debe estar entre {minimo} y {maximo} (recibido {n}).",
    "erro.choke_unidade_desconhecida": "Unidad de carga de arena desconocida: {chave}.",
    "erro.analise.campo_faltando": "Falta la entrada \"{campo}\".",
    "erro.analise.entradas": "Las entradas guardadas tienen el tipo equivocado ({tipo}).",
    "erro.projeto.analise": "un análisis del archivo tiene el campo \"{detalhe}\" inválido",
    "erro.projeto.id_repetido": "dos análisis del archivo tienen el mismo identificador \"{detalhe}\"",
    "erro.projeto.dependencia": "el análisis \"{detalhe}\" depende de sí mismo o de un análisis que no está en el "
                                "archivo",
    "erro.projeto.ciclo": "los análisis dependen unos de otros en ciclo (en \"{detalhe}\")",
    # ---- la ruta (línea de producción y línea de anular) y el isométrico ----
    "ui.acao.rota": "Nuevo análisis de ruta…",
    "ui.analise.tipo.rota": "Ruta",
    "ui.analise.nome.detalhe": "{tipo} {n} — {detalhe}",
    "ui.rota.titulo": "Ruta",
    "ui.rota.grupo.linha": "Línea",
    "ui.rota.linha": "Línea:",
    "ui.rota.linha.producao": "Línea de producción",
    "ui.rota.linha.anular": "Línea de anular",
    "ui.rota.base": "Análisis de erosión base:",
    "ui.rota.sem_base": "El proyecto aún no tiene análisis de erosión: cree uno en Herramientas → Nuevo análisis "
                        "de erosión… Este da a la ruta el flujo, la arena y el material.",
    "ui.rota.nota_base": "Vienen del análisis de erosión base, iguales para todos los componentes de la línea: el "
                         "diámetro interno, el flujo, la arena, el material, el arreglo de impacto y la geometría "
                         "de la soldadura, de la sonda y de la reducción. El componente del propio análisis base "
                         "no se usa.",
    "ui.rota.grupo.nos": "Nodos (flujo del primero al último)",
    "ui.rota.nota_nos": "Coordenadas en metros: x hacia el este, y hacia el norte, z hacia arriba; punto decimal, "
                        "sin separador de miles. Un tubo recto une cada par de nodos. Un codo o una te ciega va en "
                        "un nodo interno donde cambia la dirección (el codo pide R en diámetros del tubo); una "
                        "soldadura o una sonda va en un nodo donde la dirección no cambia; una reducción solo en el "
                        "último nodo. Un archivo CSV tiene el encabezado x, y, z, component, r y las claves de los "
                        "componentes: curva, te_cego, solda_face, solda_jusante, sonda, reducao (vacío = ninguno).",
    "ui.rota.col.item": "Componente",
    "ui.rota.col.x": "x [m]",
    "ui.rota.col.y": "y [m]",
    "ui.rota.col.z": "z [m]",
    "ui.rota.col.componente": "Componente en el nodo",
    "ui.rota.col.r": "R [D]",
    "ui.rota.adicionar": "Agregar nodo",
    "ui.rota.inserir": "Insertar nodo",
    "ui.rota.remover": "Quitar nodo",
    "ui.rota.importar": "Importar CSV…",
    "ui.rota.inverter": "Invertir el sentido",
    "ui.des.restaurar": "Restaurar disposición",
    "ui.des.nota_arrastar": "Arrastre el número de un nodo, el nombre de un eje, el texto de una cota o la línea de una "
                            "cota para moverlo: "
                            "el texto queda unido a su punto por una línea discontinua, y la línea de cota solo se "
                            "mueve en perpendicular a su tubo. Restaurar disposición vuelve todo a su lugar. La "
                            "disposición se guarda en el proyecto y no cambia ningún cálculo.",
    "ui.rota.sem_componente": "(ninguno)",
    "ui.rota.importar_titulo": "Importar los nodos de la ruta",
    "ui.rota.filtro_csv": "Archivo CSV (*.csv);;Archivo de texto (*.txt)",
    "ui.rota.csv_ilegivel": "El archivo {caminho} no se pudo leer: {erro}",
    "ui.rota.csv_lido": "{n} nodos leídos de {caminho}.",
    "ui.rota.pior": "Mayor pérdida anual: {item}, {valor} mm/año.",
    "ui.rota.zero": "Todos los componentes tienen pérdida anual cero (sin arena en el análisis base).",
    "ui.rota.item.trecho": "Tubo recto {de}–{ate}",
    "ui.rota.item.no": "Nodo {n} — {componente}",
    "ui.rota.prop.n_nos": "Número de nodos",
    "ui.rota.prop.no": "Nodo {n}",
    "ui.rota.prop.resumo": "Resumen",
    "ui.rota.prop.trecho": "Tubo {de}–{ate}",
    "ui.rota.leg.deflexao": "Deflexión en el nodo {n} (el modelo de codo no la usa)",
    "ui.des.titulo_rota": "{linha} — isométrico",
    "ui.des.titulo_rota_3d": "{linha} — vista 3D",
    "ui.graf.tipo.rota": "Ruta: pérdida por componente",
    "ui.graf.sem_rota": "Seleccione un análisis de ruta calculado para ver la pérdida de cada componente.",
    "ui.graf.rota_linha": "{item}: {valor}",
    "des.cota.l": "L",
    "des.rota.no": "{n}",
    "des.rota.no_entrada": "{n} (entrada)",
    "des.rota.no_saida": "{n} (salida)",
    "des.rota.eixo_x": "E (x)",
    "des.rota.eixo_y": "N (y)",
    "des.rota.eixo_z": "Arriba (z)",
    "des.leg.rota.comprimento": "Longitud total de la ruta (verdadera)",
    "des.nota.rota_iso": "Proyección isométrica (ejes horizontales a 30°): las longitudes en el papel no son las "
                         "verdaderas; cada cota L es la longitud verdadera, en 3D, del tubo recto.",
    "des.nota.rota_deflexao": "El modelo de codo usa solo el radio R: la deflexión de un codo se muestra, pero no "
                              "entra en el cálculo.",
    "des.nota.rota_um_estado": "Una línea usa un estado de flujo (el del análisis base): no hay hidráulica a lo "
                               "largo de la ruta. Para presión y velocidad que cambian a lo largo de una línea, "
                               "divídala en rutas, cada una con su análisis base.",
    "des.nota.rota_cores": "Color: la pérdida anual de cada componente, de la menor (azul) a la mayor (rojo) de "
                           "esta ruta; los valores exactos están en la leyenda.",
    "des.nota.rota_sem_cor": "No calculado: los componentes aparecen sin el color de la pérdida.",
    # ---- el riser flexible (el perfil, la sección, el radio y la pérdida a lo largo del riser) ----
    "ui.acao.riser": "Nuevo análisis de riser flexible…",
    "ui.analise.tipo.riser": "Riser flexible",
    "ui.riser.titulo": "Riser flexible",
    "ui.riser.grupo.base": "Base",
    "ui.riser.base": "Análisis de erosión base:",
    "ui.riser.sem_base": "El proyecto aún no tiene un análisis de erosión de tubería flexible: cree uno en "
                         "Herramientas → Nuevo análisis de erosión… con el componente Tubería flexible. Da al riser el "
                         "diámetro interno, el menor radio de curvatura de diseño, el flujo, la arena y la carcasa.",
    "ui.riser.nota_base": "Vienen del análisis de erosión base: el menor diámetro interno de la carcasa D, el menor "
                          "radio de curvatura en operación de diseño (MBR), el flujo, la arena, el factor de la "
                          "carcasa y el espesor de la cinta. La base tiene que ser un análisis de erosión de tubería "
                          "flexible.",
    "ui.riser.grupo.perfil": "Perfil",
    "ui.riser.fonte": "Origen del perfil:",
    "ui.riser.fonte.pontos": "Puntos (tabla o archivo CSV)",
    "ui.riser.fonte.catenaria": "Catenaria estática",
    "ui.riser.nota_pontos": "Puntos en metros, de la parte superior hacia abajo: x e y horizontales, z hacia arriba; "
                            "punto decimal, sin separador de miles. El radio de curvatura en cada punto interior es el "
                            "del círculo que pasa por él y por sus dos vecinos; el primer y el último punto no tienen "
                            "radio. Un archivo CSV tiene el encabezado x, y, z.",
    "ui.riser.h": "Altura de la parte superior sobre el fondo h:",
    "ui.riser.theta": "Ángulo superior con la vertical θ:",
    "ui.riser.passo": "Espaciado de los puntos a lo largo del riser Δs:",
    "ui.riser.nota_catenaria": "Catenaria estática desde la parte superior hasta el punto de contacto (TDP) en un "
                               "fondo plano, tangente al fondo en el TDP: el parámetro de la catenaria es "
                               "a = h·sen θ/(1 − sen θ), y el menor radio, a, está en el TDP. Puntos cada Δs a lo "
                               "largo del riser desde el TDP, y la parte superior. Punto decimal, sin separador de "
                               "miles.",
    "ui.riser.r_do_perfil": "Usar el radio local del perfil en el cálculo (en lugar del MBR de diseño)",
    "ui.riser.nota_r": "Por defecto el cálculo usa el menor radio de curvatura de diseño del análisis base, el valor "
                       "conservador, el mismo en todo el riser. Marcada, cada punto con radio finito se calcula con "
                       "su propio radio y el punto de mayor pérdida anual gobierna; los avisos dicen dónde el radio "
                       "del perfil es menor o mayor que el MBR de diseño.",
    "ui.riser.grupo.secao": "Capas",
    "ui.riser.nota_secao": "Capas de dentro hacia fuera, cada una con el espesor que usted escriba y, si quiere, sus "
                           "datos: el fleje, los alambres, los perfiles, las cintas o las subcapas. Se dibujan desde "
                           "el diámetro interno D de la base hacia fuera. No se supone nada, y las capas no entran en "
                           "la fórmula de la erosión.",
    "ui.riser.col.ponto": "Punto",
    "ui.riser.col.s": "s [m]",
    "ui.riser.col.r": "R [m]",
    "ui.riser.col.e_ly": "E_L,y",
    "ui.riser.col.camada": "Capa",
    "ui.riser.col.espessura": "Espesor [mm]",
    "ui.riser.adicionar_ponto": "Agregar punto",
    "ui.riser.inserir_ponto": "Insertar punto",
    "ui.riser.remover_ponto": "Quitar punto",
    "ui.riser.adicionar_camada": "Agregar capa",
    "ui.riser.inserir_camada": "Insertar capa",
    "ui.riser.remover_camada": "Quitar capa",
    "ui.riser.importar_titulo": "Importar los puntos del riser",
    "ui.riser.csv_lido": "{n} puntos leídos de {caminho}.",
    "ui.riser.r_local": "Radio local del perfil",
    "ui.riser.r_mbr": "MBR de diseño de la base",
    "ui.riser.resumo_mbr": "MBR de diseño: pérdida anual de {taxa!r} mm/año, la misma en todo el riser.",
    "ui.riser.resumo_local": "Radio local: mayor pérdida anual de {taxa!r} mm/año en el punto {ponto} (s = {s!r} m, "
                             "R = {r!r} m).",
    "ui.riser.resumo_sem_taxa": "Sin pérdida anual: el análisis base no tiene el caudal de arena (la pérdida por "
                                "tonelada de arena está en la pestaña Results).",
    "ui.riser.prop.n_pontos": "Número de puntos",
    "ui.riser.prop.camada": "Capa {n}",
    "ui.riser.res.saidas_ponto": "Salidas en el punto que gobierna, {ponto}",
    "ui.riser.res.ponto": "Punto {ponto} (s = {s!r} m, R = {r!r} m)",
    "ui.riser.familia": "Familia del producto",
    "ui.riser.familia.nenhuma": "No indicada",
    "ui.riser.familia.ii": "II — Tubo de interior rugoso",
    "ui.riser.familia.iii": "III — Tubo de interior rugoso reforzado",
    "ui.riser.preencher_pilha": "Rellenar capas típicas",
    "ui.riser.pilha_preenchida": "{n} capas típicas de la familia {familia} rellenadas: escriba los espesores.",
    "ui.riser.nota_familia": "La familia rellena las capas típicas de un tubo no adherido de interior rugoso (solo "
                             "con la tabla de capas vacía; los espesores son suyos) y las capas se comprueban contra "
                             "ella: los avisos dicen lo que falta o está fuera del orden usual. Las capas opcionales "
                             "y no estructurales (aislamiento, antipandeo, antidesgaste, capa externa de protección) "
                             "no se rellenan: añádalas cuando el tubo las tenga. Sin familia, solo se comprueban el "
                             "orden y los pares de armaduras de tracción.",
    "camada.carcaca": "Carcasa",
    "camada.barreira_pressao": "Barrera de presión interna",
    "camada.armadura_pressao": "Armadura de presión",
    "camada.anticolapso": "Cubierta anticolapso",
    "camada.capa_intermediaria": "Cubierta intermedia",
    "camada.fita_antidesgaste": "Capa antidesgaste",
    "camada.armadura_tracao": "Armadura de tracción",
    "camada.antiflambagem": "Capa antipandeo",
    "camada.isolamento": "Aislamiento",
    "camada.capa_externa": "Cubierta externa",
    "camada.camada_externa": "Capa externa de protección",
    "ui.des.riser.perfil": "Perfil",
    "ui.des.riser.secao": "Sección transversal",
    "ui.des.riser.sem_base": "La sección transversal necesita el análisis de erosión base (su diámetro interno D).",
    "ui.des.riser.vista3d": "Vista 3D",
    "ui.des.rota.isometrico": "Isométrico",
    "ui.des.rota.vista3d": "Vista 3D",
    "ui.exportar.filtro_png": "Imagen PNG (*.png)",
    "ui.des3d.sem_opengl": "La vista 3D necesita OpenGL, que esta pantalla no ofrece. Elija el dibujo 2D en la caja "
                           "junto al título: él y la leyenda muestran los mismos datos.",
    "des3d.leg.d_rota": "Diámetro del tubo dibujado (el diámetro interno D de la base)",
    "des3d.leg.d_riser_externo": "Diámetro del tubo dibujado (el externo, sobre las capas)",
    "des3d.leg.d_riser_d": "Diámetro del tubo dibujado (el diámetro interno D de la carcasa: sin capas)",
    "des3d.nota.sem_d": "Sin el análisis de erosión base (su diámetro D), solo se dibuja la línea de centro.",
    "des3d.nota.escala": "Vista 3D a escala real: el tubo tiene su diámetro real. La línea de centro, del mismo color, "
                         "tiene ancho fijo en la pantalla y sigue a la vista cuando el tubo es demasiado delgado para "
                         "verse.",
    "des3d.nota.rota_curvas": "Cada curva es el arco de radio R·D tangente a sus dos tramos rectos (el nodo es donde se "
                              "cruzan sus líneas de centro), dibujado en cuerdas de como máximo {passo!r}°.",
    "des3d.nota.nao_cabem": "La curva del/de los nodo(s) {nos} no cabe entre sus vecinos con su propio radio (la "
                            "tangente R·D·tan(δ/2) es mayor que el tramo recto): se dibuja como esquina. El cálculo usa "
                            "el R tal como se ingresó.",
    "des3d.nota.marcas": "Las soldaduras, las sondas, el lado cerrado de la te ciega y la reducción se dibujan como "
                         "marcas de tamaño esquemático, en el color de su pérdida calculada.",
    "des3d.nota.riser_fundo": "Catenaria estática: la línea está en un plano vertical y la rejilla es el fondo marino, "
                              "el plano horizontal que pasa por el TDP.",
    "ui.des.titulo_riser": "Riser flexible — perfil",
    "ui.des.titulo_riser_3d": "Riser flexible — vista 3D",
    "ui.des.titulo_secao": "Riser flexible — sección transversal",
    "ui.des.nota_arrastar_riser": "Arrastre un texto o la línea de una cota para moverlo: el texto queda unido a su "
                                  "punto por una línea discontinua. Restablecer disposición lo devuelve todo. La "
                                  "disposición se guarda con el proyecto y no cambia ningún cálculo.",
    "ui.graf.tipo.riser_raio": "Riser: radio de curvatura a lo largo del riser",
    "ui.graf.tipo.riser_perda": "Riser: pérdida anual a lo largo del riser",
    "ui.graf.sem_riser": "Seleccione un análisis de riser flexible calculado para ver el radio y la pérdida a lo "
                         "largo del riser.",
    "ui.graf.riser.s": "Longitud a lo largo del riser desde la parte superior s [m]",
    "ui.graf.riser.r": "Radio de curvatura R [m]",
    "ui.graf.riser.mbr": "MBR de diseño",
    "ui.graf.riser.mbr_texto": "MBR de diseño de la base: {mbr!r} m.",
    "ui.graf.riser.r_min_texto": "Menor radio del perfil: {r!r} m en el punto {ponto} (s = {s!r} m).",
    "ui.graf.riser.sem_raio": "Ningún punto del perfil tiene radio de curvatura finito (perfil recto).",
    "ui.graf.riser.perda_mbr": "MBR de diseño: una sola pérdida anual en todo el riser, {taxa!r} mm/año.",
    "ui.graf.riser.perda_texto": "Mayor pérdida anual: {taxa!r} mm/año en el punto {ponto} (s = {s!r} m, "
                                 "R = {r!r} m).",
    "ui.graf.riser.caso_mbr": "Riser flexible: el caso del análisis de erosión base con el MBR de diseño ({mbr!r} m), "
                              "el mismo en todo el riser.",
    "ui.graf.riser.caso_ponto": "Riser flexible: el caso del punto que gobierna {ponto} (s = {s!r} m), con su radio "
                                "local R = {r!r} m en lugar del MBR; los demás puntos no entran en este gráfico.",
    "des.cota.h_riser": "h",
    "des.cota.x_riser": "X",
    "des.cota.d_min": "D",
    "des.riser.topo": "Superior",
    "des.riser.tdp": "TDP",
    "des.riser.fim": "Inferior",
    "des.riser.r_min": "R mín = {r!r} m",
    "des.riser.tdp_r_min": "TDP · R mín = {r!r} m",
    "des.riser.fim_r_min": "Inferior · R mín = {r!r} m",
    "des.leg.riser.comprimento_arco": "Longitud del riser desde la parte superior hasta el TDP (arco)",
    "des.leg.riser.a": "Parámetro de la catenaria a (el menor radio, en el TDP)",
    "des.leg.riser.alcance": "Distancia horizontal desde la parte superior hasta el TDP X",
    "des.leg.riser.comprimento_poligonal": "Longitud del riser (suma de las cuerdas entre los puntos)",
    "des.leg.riser.r_min": "Menor radio de curvatura del perfil",
    "des.leg.riser.s_r_min": "Posición del menor radio desde la parte superior s",
    "des.leg.riser.d_min": "Menor diámetro interno de la carcasa D",
    "des.leg.riser.d_externo": "Diámetro externo (D + 2 × las capas)",
    "des.leg.riser.mbr": "Menor radio de curvatura de diseño (MBR) de la base",
    "des.leg.riser.r_conta": "Radio usado en el cálculo",
    "des.leg.riser.governa": "punto que gobierna",
    "des.nota.riser_desenvolvido": "Vista desarrollada: el eje horizontal es la distancia horizontal a lo largo del "
                                   "riser desde la parte superior, el vertical es la altura z; un perfil que gira en "
                                   "planta aparece desenrollado.",
    "des.nota.riser_catenaria": "Catenaria estática: el radio en cada punto es el de la propia catenaria, "
                                "R = (a² + s²)/a, con s la longitud de arco desde el TDP.",
    "des.nota.riser_menger": "Puntos: el radio en cada punto interior es el del círculo que pasa por él y por sus dos "
                             "vecinos; el primer y el último punto no tienen.",
    "des.nota.secao_usuario": "Espesores de las capas escritos por el usuario, dibujados a escala; no entran en la "
                              "fórmula de la erosión.",
    "des.nota.riser_cores": "Color: la pérdida anual de cada punto calculado con su propio radio, de la menor (azul) "
                            "a la mayor (rojo); cada tramo lleva el color de su punto de abajo. Los valores exactos "
                            "están en la pestaña Results.",
    "des.nota.riser_sem_cor": "Sin color: no calculado, o calculado con el MBR de diseño (una sola pérdida para todo "
                              "el riser).",
    "erro.base.sem_base": "Elija el análisis base.",
    "erro.base.uma_so": "El análisis tiene que depender de exactamente un análisis base (depende de {n}).",
    "erro.base.tipo": "La base tiene que ser un análisis de erosión del proyecto.",
    "erro.base.nao_calculada": "El análisis base no está calculado: recalcúlelo (o corrija sus entradas).",
    "erro.rota.linha": "Tipo de línea desconocido \"{chave}\".",
    "erro.rota.poucos_nos": "Una ruta necesita al menos 2 nodos (hay {n}).",
    "erro.rota.no_campos": "Nodo {no}: campos erróneos ({chaves}).",
    "erro.rota.numero": "Nodo {no}: {campo} tiene que ser un número finito (vino {valor}).",
    "erro.rota.componente": "Nodo {no}: componente desconocido \"{chave}\".",
    "erro.rota.r_obrigatorio": "Nodo {no}: el codo necesita el radio R en diámetros del tubo.",
    "erro.rota.r_positivo": "Nodo {no}: el radio R del codo tiene que ser mayor que cero (vino {valor}).",
    "erro.rota.r_sem_curva": "Nodo {no}: R es solo para el codo.",
    "erro.rota.nos_iguais": "Los nodos {de} y {ate} están en el mismo punto.",
    "erro.rota.componente_na_ponta": "Nodo {no}: un codo o una te ciega necesita tubo a los dos lados (no en el "
                                     "primer ni en el último nodo).",
    "erro.rota.sem_deflexao": "Nodo {no}: la dirección no cambia aquí, así que no cabe codo ni te ciega.",
    "erro.rota.deflexao_sem_componente": "Nodo {no}: la dirección cambia {delta}° sin codo ni te ciega (revise las "
                                         "coordenadas si la línea debía ser recta).",
    "erro.rota.reducao_no_fim": "Nodo {no}: la reducción solo cabe en el último nodo (aguas abajo de ella el "
                                "diámetro es otro: empiece otra ruta).",
    "erro.rota.base_componente": "El análisis base es un(a) {componente}: su diámetro no es el diámetro interno del "
                                 "tubo. Elija una base con un componente de tubo.",
    "erro.rota.item_no": "Nodo {no}: {erro}",
    "erro.rota.item_trecho": "Tubo recto {de}–{ate}: {erro}",
    "erro.riser.numero": "{campo} tiene que ser un número finito (llegó {valor!r}).",
    "erro.riser.fonte": "Fuente de perfil desconocida \"{chave}\".",
    "erro.riser.pontos_lista": "Los puntos tienen que ser una lista (llegó {tipo}).",
    "erro.riser.ponto_campos": "Punto {ponto}: campos erróneos ({chaves}).",
    "erro.riser.pontos_iguais": "Los puntos {de} y {ate} están en la misma posición.",
    "erro.riser.poucos_pontos": "El perfil necesita al menos {minimo} puntos para tener radio de curvatura (hay {n}).",
    "erro.riser.camadas_lista": "Las capas tienen que ser una lista (llegó {tipo}).",
    "erro.riser.camada_campos": "Capa {camada}: campos erróneos ({chaves}).",
    "erro.riser.camada_tipo": "Capa {camada}: tipo de capa desconocido \"{chave}\".",
    "erro.riser.camada_espessura": "Capa {camada}: el espesor tiene que ser mayor que cero (llegó {valor!r} mm).",
    "erro.riser.carcaca_dentro": "Capa {camada}: la carcasa solo puede ser la capa interior.",
    "erro.riser.familia": "Familia del producto desconocida \"{chave}\" (II o III).",
    "erro.riser.catenaria_campo": "La catenaria necesita {campo}.",
    "erro.riser.base_componente": "El análisis base es un(a) {componente}: el riser necesita un análisis de erosión "
                                  "de tubería flexible como base.",
    "erro.riser.sem_raio": "Ningún punto del perfil tiene radio de curvatura finito (el perfil es recto): no se puede "
                           "usar el radio local.",
    "erro.riser.ponto": "Punto {ponto}: {erro}",
    "erro.riser.celula_ponto": "Punto {ponto}: {campo} \"{texto}\" no es un número (use punto decimal, sin separador "
                               "de miles).",
    "erro.riser.celula_camada": "Capa {camada}: el espesor \"{texto}\" no es un número (use punto decimal, sin "
                                "separador de miles).",
    "erro.riser.campo_texto": "{campo} \"{texto}\" no es un número (use punto decimal, sin separador de miles).",
    "erro.catenaria.altura": "La altura de la parte superior sobre el fondo tiene que ser mayor que cero (llegó "
                             "{valor!r} m).",
    "erro.catenaria.angulo": "El ángulo superior con la vertical tiene que estar entre 0° y 90°, sin incluirlos "
                             "(llegó {valor!r}°).",
    "erro.catenaria.passo": "El espaciado de los puntos tiene que ser mayor que cero (llegó {valor!r} m).",
    "erro.catenaria.pontos_demais": "Este espaciado da {n} puntos, más que {maximo}: use un espaciado mayor.",
    "erro.rota.celula": "Nodo {no}: {campo} \"{texto}\" no es un número (use punto decimal, sin separador de "
                        "miles).",
    "erro.csv.vazio": "El archivo está vacío.",
    "erro.csv.cabecalho": "Línea {linha}: el encabezado tiene que tener las columnas {esperado}.",
    "erro.csv.colunas": "Línea {linha}: {n} columnas en vez de {esperado}.",
    "erro.csv.numero": "Línea {linha}: {coluna} \"{texto}\" no es un número (use punto decimal, sin separador de "
                       "miles).",
    "erro.csv.componente": "Línea {linha}: componente desconocido \"{texto}\".",
    # ---- la apertura mínima de choke en las pestañas Model y Charts (BUGS.md §24) ----
    "ui.des.choke.corte": "Corte esquemático",
    "ui.des.choke.vista3d": "Vista 3D",
    "ui.des.titulo_choke": "Apertura mínima de choke — corte esquemático de un choke de jaula",
    "ui.des.titulo_choke_3d": "Apertura mínima de choke — vista 3D de un choke de jaula (esquema)",
    "ui.des.sem_desenho_tipo": "Este análisis ({tipo}) no tiene dibujo.",
    "des.choke.entrada": "Entrada · P1 = {p1} bara",
    "des.choke.saida": "Salida · P2 = {p2} bara",
    "des.choke.corpo": "Cuerpo",
    "des.choke.gaiola": "Jaula",
    "des.choke.obturador": "Obturador y vástago",
    "des.choke.janelas": "Ventanas de la jaula (estrangulamiento: V_c)",
    "des.nota.choke_esquema": "Esquema de un choke de jaula en ángulo, sin escala y sin dimensiones: el análisis no "
                              "tiene dimensiones del choke, solo las presiones, las densidades de la mezcla y la carga "
                              "de arena. P1 es aguas arriba (entrada), P2 aguas abajo (salida); el flujo se estrangula "
                              "en las ventanas de la jaula, donde vale la V_c.",
    "des.nota.choke_obturador": "La posición del obturador es ilustrativa y no muestra la apertura: el Cv de la jaula "
                                "frente a la carrera del obturador depende del diseño del trim.",
    "des3d.nota.choke_corte": "El cuerpo y la jaula aparecen cortados (sin la mitad delantera) para mostrar el "
                              "obturador y las ventanas.",
    "des.nota.choke_sem_conta": "Calcule el análisis para ver la V_c y la apertura mínima.",
    "des.leg.choke.p1": "Presión aguas arriba P1",
    "des.leg.choke.p2": "Presión aguas abajo P2",
    "des.leg.choke.rho1": "Densidad de la mezcla aguas arriba ρ1,m",
    "des.leg.choke.rho2": "Densidad de la mezcla aguas abajo ρ2,m",
    "des.leg.choke.carga": "Carga de arena",
    "des.leg.choke.v_c": "Velocidad de estrangulamiento V_c",
    "des.leg.choke.carga_g_s": "Carga de arena en la unidad de la tabla de orientación",
    "des.leg.choke.abertura": "Apertura mínima (del Cv máximo de la jaula)",
    "des.leg.choke.fora": "por encima de la tabla de orientación",
    "ui.graf.tipo.choke_abertura": "Choke: apertura mínima frente a la V_c",
    "ui.graf.tipo.choke_vc": "Choke: V_c frente a la caída de presión",
    "ui.graf.sem_choke": "Calcule este análisis de apertura mínima de choke (Editar entradas…, luego Calcular) para "
                         "ver sus gráficos.",
    "ui.graf.sem_grafico_tipo": "Este análisis ({tipo}) no tiene gráficos propios; el gráfico de validación no depende "
                                "del análisis seleccionado.",
    "ui.graf.choke.v_c": "Velocidad de estrangulamiento V_c",
    "ui.graf.choke.abertura": "Apertura [% del Cv máximo de la jaula]",
    "ui.graf.choke.faixa": "Rango de operación recomendado",
    "ui.graf.choke.minima": "Apertura mínima para la carga de arena del caso",
    "ui.graf.choke.fora_legenda": "V_c del caso (por encima de la tabla de orientación)",
    "ui.graf.choke.ponto": "Punto de operación: V_c = {v_c} m/s con una carga de arena de {carga} g/s.",
    "ui.graf.choke.degraus_nota": "Cada rango de velocidad incluye su extremo inferior y excluye el superior (el "
                                  "último también incluye {maximo} m/s): en la frontera vale la apertura mayor. "
                                  "Círculo lleno: el extremo pertenece al rango; círculo hueco: no pertenece.",
    "ui.graf.choke.exemplo": "La tabla de orientación es un ejemplo: ajústela a las recomendaciones del fabricante del "
                             "choke.",
    "ui.graf.choke.queda": "Caída de presión P1 − P2",
    "ui.graf.choke.curva": "V_c = (4·(P1 − P2) / (ρ1,m + ρ2,m))^0.5",
    "ui.graf.choke.fronteiras": "Límites de velocidad de la tabla de orientación",
    "ui.graf.choke.ponto_queda": "Punto de operación: P1 − P2 = {dp} bar, V_c = {v_c} m/s.",
    "ui.graf.choke.cruza": "La V_c llega a {v} m/s con P1 − P2 = {dp} bar.",
    "ui.graf.choke.nao_cruza": "La V_c llegaría a {v} m/s con P1 − P2 = {dp} bar, por encima de P1 = {p1} bara: no se "
                               "alcanza con esta presión aguas arriba.",
    "ui.graf.choke.curva_nota": "La curva mantiene ρ1,m = {rho1} kg/m³, ρ2,m = {rho2} kg/m³ y P1 = {p1} bara del caso "
                                "y baja P2 de P1 a cero (el final del eje). En una línea real ρ2,m cambia con P2: la "
                                "curva es la ecuación con los números del caso, no un modelo del flujo.",
}
