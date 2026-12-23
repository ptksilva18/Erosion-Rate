"""Textos em inglês das análises de ensaio, de sonda, de gestão de areia e de diagnóstico de choke. As mesmas chaves e
os mesmos campos de pt_analises.py e es_analises.py; idiomas/__init__.py junta esta tabela à de en.py."""

TEXTOS: dict[str, str] = {
    # ---- os menus e os tipos ----
    "ui.acao.ensaio_material": "New material test analysis (K and n)…",
    "ui.acao.sonda_inversa": "New sand rate from probe analysis…",
    "ui.acao.gestao_areia": "New sand management analysis…",
    "ui.acao.choke_diagnostico": "New choke failure diagnosis…",
    "ui.analise.tipo.ensaio_material": "Material test",
    "ui.analise.tipo.sonda_inversa": "Sand rate from probe",
    "ui.analise.tipo.gestao_areia": "Sand management",
    "ui.analise.tipo.choke_diagnostico": "Choke diagnosis",
    "ui.graf.sem_conta": "Calculate this analysis ({tipo}) to see its chart: Edit inputs…, then Calculate.",
    "ui.des.nota_base": "The drawing shows the component of the base erosion analysis ({nome}).",
    "unidade.m3_ano": "m³/year",
    # ---- o ensaio de material ----
    "ui.ens.titulo": "Material test: fit of K and n",
    "ui.ens.grupo.pontos": "Test points",
    "ui.ens.col.u_p": "U_p [m/s]",
    "ui.ens.col.e": "E [kg/kg]",
    "ui.ens.adicionar": "Add velocity",
    "ui.ens.inserir": "Insert velocity",
    "ui.ens.remover": "Remove velocity",
    "ui.ens.nota_pontos": "For each impact velocity U_p, enter the mass lost by the material divided by the mass of sand "
                          "that hit it, E in kg/kg (1 mg/g = 0.001 kg/kg). Measure it at the angle where F(α) = 1: 90° "
                          "for a brittle material, close to 35° for a ductile one. For a ductile material, the loss at "
                          "90° is good for n, but it gives a K 40 % lower than the right one. Use at least three "
                          "well-spaced velocities (for example 20, 50 and 200 m/s), with the same sand and the same "
                          "angle. Decimal point, no thousands separator.",
    "ui.ens.grupo.comparacao": "Comparison",
    "ui.ens.material": "Library material:",
    "ui.ens.nota": "n is the mean of the slopes of ln E against ln U_p between neighbouring velocities, and K is the mean "
                   "of E / U_p^n. The fit does not change the material library. An erosion analysis uses this K and this "
                   "n when its material is the User-defined material and K and n come from this test analysis.",
    "ui.ens.sec.ajuste": "Fit",
    "ui.ens.sec.ajustada": "Fitted loss K·U_p^n [kg/kg]",
    "ui.ens.sec.razao": "Measured / fitted loss [-]",
    "ui.ens.sec.razao_ref": "Measured loss / library material [-]",
    "ui.ens.sec.local": "Exponent between neighbouring velocities [-]",
    "ui.ens.res.n": "Velocity exponent n [-]",
    "ui.ens.res.k": "Erosion constant K [(m/s)^−n]",
    "ui.ens.res.n_ref": "Library n [-]: {material}",
    "ui.ens.res.k_ref": "Library K [(m/s)^−n]: {material}",
    "ui.ens.res.ponto": "U_p = {u!r} m/s",
    "ui.ens.res.par": "From {de!r} to {ate!r} m/s",
    "ui.ens.prop.u_p": "Point {n}, U_p:",
    "ui.ens.prop.e": "Point {n}, E:",
    "ui.graf.tipo.ensaio_curva": "Test: loss against impact velocity",
    "ui.ens.eixo_x": "Impact velocity U_p [m/s]",
    "ui.ens.eixo_y": "Mass loss E [kg/kg]",
    "ui.ens.leg.medida": "Test",
    "ui.ens.leg.ajuste": "Fit K·U_p^n",
    "ui.ens.leg.ref": "Library: {material}",
    "ui.ens.graf.ajuste": "Fit: n = {n!r}, K = {k!r} (m/s)^−n, from tests between {inicio!r} and {fim!r} m/s.",
    "ui.ens.graf.ref": "Library, {material}: n = {n!r}, K = {k!r} (m/s)^−n. Both curves are for F(α) = 1.",
    # ---- o material do usuário na análise de erosão ----
    "material.usuario": "User-defined material",
    "ui.campo.mat_fonte": "Material K and n:",
    "ui.campo.mat_ensaio": "Material test:",
    "ui.campo.mat_k": "Erosion constant K:",
    "ui.campo.mat_n": "Velocity exponent n:",
    "ui.campo.mat_rho_t": "Material density:",
    "ui.campo.mat_ductilidade": "Angle curve F(α):",
    "ui.ero.mat_fonte.digitados": "typed here",
    "ui.ero.mat_fonte.ensaio": "from a material test analysis of the project",
    "ui.ero.mat_sem_ensaio": "none in the project",
    "ui.ero.ductilidade.ductil": "ductile",
    "ui.ero.ductilidade.fragil": "brittle",
    "ui.ero.mat_nota": "K is the one at the angle where F(α) = 1: 90° for a brittle material, close to 35° for a ductile "
                       "one. For a ductile material, a K measured at 90° gives an erosion 40 % lower than the right one. "
                       "K and n are valid for the sand of the test.",
    "inter.n": "Material velocity exponent n",
    "inter.rho_t": "Material density ρ_t",
    "aviso.material.angulo": "The K of the user-defined material must be the one at the angle where F(α) = 1 (close to 35° "
                             "for a ductile material). A K measured at 90° gives an erosion 40 % lower than the right one.",
    "aviso.material.fora_do_ensaio": "The impact velocity of {u_p!r} m/s is outside the velocities of the material test "
                                     "({inicio!r} to {fim!r} m/s): the loss there is an extrapolation of the fit.",
    "aviso.material.angulo_fragil": "The K of the user-defined material must be the one at the angle where F(α) = 1 (90° "
                                    "for a brittle material). A K measured at 30° gives one third of the right erosion.",
    "aviso.modelo_so_aco_usuario": "This model was established for steel: check that the user-defined material is a steel.",
    "aviso.agente_so_aco_usuario": "For {agente}, there is guidance on steel only: check that the user-defined material is a "
                                   "steel.",
    # ---- the grain size correction of the bend ----
    "aviso.curva_correcao_grao": "The grain size correction divides the erosion of this bend by {reducao!r}, as if the sand "
                                 "followed the fluid. Here a grain travels {parada_d!r} diameters before it stops in the fluid, "
                                 "so it does hit the bend. In published tests with air and sand in this condition, the measured "
                                 "erosion was 13 to 65 times that of this formula: the number shown can be far below the real "
                                 "one.",
    # ---- as equações sem K: o tubo reto e o lado a jusante da solda ----
    "aviso.equacao_de_aco": "The equation of this component is that of a steel pipe and does not use the material K. With "
                            "«{material}», the number shown is still the one for steel. At the velocity of this calculation, "
                            "the loss of this material is that of a steel.",
    "aviso.equacao_de_aco_baixa": "The equation of this component is that of a steel pipe and does not use the material K. "
                                  "With «{material}», the number shown is still the one for steel. For the same impact, at "
                                  "the velocity of this calculation, this material loses more thickness than steel: the "
                                  "expected erosion is higher than the one shown.",
    "aviso.equacao_de_aco_alta": "The equation of this component is that of a steel pipe and does not use the material K. "
                                 "With «{material}», the number shown is still the one for steel. For the same impact, at "
                                 "the velocity of this calculation, this material loses less thickness than steel: the "
                                 "expected erosion is lower than the one shown.",
    "aviso.equacao_de_aco_fragil": "The equation of this component is that of a steel pipe and does not use the material K. "
                                   "With «{material}», the number shown is still the one for steel. The loss of a brittle "
                                   "material changes with the impact angle in another way, and the equation does not give "
                                   "that angle: the program does not say to which side the number errs.",
    "aviso.equacao_de_aco_usuario": "The equation of this component is that of a steel pipe and does not use the material "
                                    "K: the number shown is the one for steel. Check that the user-defined material is a "
                                    "steel: if it is not, the program does not say to which side the number errs.",
    "aviso.equacao_de_quartzo_baixa": "The equation of this component is that of quartz sand and does not use the agent K. "
                                      "With {agente}, steel erodes more than with quartz (K = {k!r}, against "
                                      "{k_quartzo!r}): in a steel pipe, the expected erosion is higher than the one shown.",
    "aviso.equacao_de_quartzo_alta": "The equation of this component is that of quartz sand and does not use the agent K. "
                                     "With {agente}, steel erodes less than with quartz (K = {k!r}, against "
                                     "{k_quartzo!r}): in a steel pipe, the expected erosion is lower than the one shown.",
    "erro.material.falta": "The user-defined material needs {nome}.",
    "erro.material.sem_ensaio": "Choose the test analysis that the material K and n come from (create one in Tools → New "
                                "material test analysis (K and n)…).",
    "erro.material.um_ensaio": "The material K and n must come from exactly one test analysis (the analysis depends on "
                               "{n}).",
    "erro.material.ensaio_tipo": "The material K and n must come from a material test analysis of the project.",
    "erro.material.ensaio_nao_calculado": "The material K and n are missing: the test analysis that they come from is not "
                                          "calculated (recalculate it or correct its inputs) or was not chosen.",
    # ---- a vazão de areia pela sonda ----
    "ui.sin.titulo": "Sand rate from the erosion probe",
    "ui.sin.sem_base": "The project has no probe erosion analysis yet: create one in Tools → New erosion analysis… with "
                       "the component Intrusive erosion probe.",
    "ui.sin.nota_base": "The pipe, the flow, the particle, the material and the probe angle come from the base erosion "
                        "analysis. The sand load typed in the base is not used in the calculation: it is only compared "
                        "with the deduced one.",
    "ui.sin.grupo.medida": "Probe reading",
    "ui.sin.e_medida": "Measured thickness loss:",
    "ui.sin.nota": "The deduced sand is the one that gives exactly the measured loss in the base analysis. Do not use the "
                   "result with a flow velocity below 5 m/s: the sand distribution over the pipe section is uncertain. "
                   "The calculation assumes sand evenly distributed over the section: check that the pipe orientation "
                   "and the piping upstream of the probe allow this.",
    "ui.sin.sec.areia": "Deduced sand",
    "ui.sin.sec.conferencia": "Check: the base with the deduced sand",
    "ui.sin.res.areia": "Deduced sand",
    "ui.sin.res.base": "Sand typed in the base",
    "ui.sin.res.razao": "Deduced sand / typed in the base [-]",
    "ui.graf.tipo.sonda_curva": "Probe: deduced sand against velocity",
    "ui.sin.leg.curva": "Sand that gives the measured loss",
    "ui.sin.leg.limite": "Lowest velocity for using the probe ({limite!r} m/s)",
    "ui.sin.graf.ponto": "Operating point: V_m = {v!r} m/s, measured loss of {e!r} mm/year, deduced sand of {ton!r} "
                         "ton/year.",
    "ui.sin.graf.nota": "The curve keeps the measured loss and the mixture of the base and changes only the velocity, "
                        "with all flow rates in the same proportion.",
    "ui.sin.graf.abaixo": "The velocity of the base is below {limite!r} m/s: the deduced sand should not be used.",
    # ---- a gestão de areia ----
    "ui.ges.titulo": "Sand management",
    "ui.ges.aba.areia": "Acceptable sand",
    "ui.ges.aba.risco": "Risk and safeguards",
    "ui.ges.sem_base": "The project has no erosion analysis that can be the base yet: create one in Tools → New erosion "
                       "analysis…, with any component except the probe.",
    "ui.ges.nota_base": "The component's loss per ton of sand, the flow velocity and the sand produced today come from "
                        "the base erosion analysis. Use the most critical component of the line.",
    "ui.ges.grupo.erosao": "Acceptable erosion",
    "ui.ges.e_adm": "Erosion allowance:",
    "ui.ges.vida": "Remaining life:",
    "ui.ges.nota_erosao": "Use the allowance that is still left today, without the part that erosion has already consumed, "
                          "with the life that still remains.",
    "ui.ges.grupo.capacidade": "Sand handling capacity",
    "ui.ges.capacidade": "Capacity:",
    "ui.ges.capacidade.nao_informada": "Not given",
    "ui.ges.capacidade.por_ano": "Volume per year",
    "ui.ges.capacidade.por_acumulo": "Volume accumulated between removals",
    "ui.ges.volume_ano": "Sand volume per year:",
    "ui.ges.volume_acumulo": "Volume accepted before removal:",
    "ui.ges.intervalo": "Interval between removals:",
    "ui.ges.rho_saturada": "Density of water-saturated sand:",
    "ui.ges.rho_agua": "Water density:",
    "ui.ges.nota_capacidade": "The volume is that of the sand settled in the vessel, saturated with water. The mass of dry "
                              "sand comes from the volume balance between the grains and the water. If the vessel "
                              "receives other wells or lines, enter only the share of the capacity that belongs to this "
                              "line.",
    "ui.ges.grupo.risco": "Risk level",
    "ui.ges.risco_sem": "Without the safeguards:",
    "ui.ges.risco_com": "With the safeguards:",
    "ui.ges.risco.nao_avaliado": "Not assessed",
    "ui.ges.risco.baixo": "Low",
    "ui.ges.risco.medio": "Medium",
    "ui.ges.risco.alto": "High",
    "ui.ges.nota_risco": "The risk level is your own assessment: it depends on the consequences of a failure and on the "
                         "operator's criteria, which the program does not know. The program only checks whether the "
                         "answers agree with each other and with the calculated service class.",
    "ui.ges.grupo.salvaguardas": "Safeguards in use",
    "ui.ges.salvaguarda.controle_mecanico": "Mechanical sand control in the well",
    "ui.ges.salvaguarda.controle_drawdown": "Well pressure drawdown control",
    "ui.ges.salvaguarda.elevacao_artificial": "Artificial lift adjusted for sand",
    "ui.ges.salvaguarda.teste_valvulas": "Regular testing of critical safety valves",
    "ui.ges.salvaguarda.monitor_areia": "Continuous measurement of produced sand",
    "ui.ges.salvaguarda.amostragem": "Spot sampling of produced sand",
    "ui.ges.salvaguarda.modelo_erosao": "Erosion calculation with a model",
    "ui.ges.salvaguarda.monitor_erosao": "Continuous erosion measurement (probes)",
    "ui.ges.salvaguarda.controle_velocidade": "Flow velocity control by calculation",
    "ui.ges.salvaguarda.monitor_choke": "Follow-up of choke condition and operation",
    "ui.ges.salvaguarda.acumulo_vasos": "Measurement of sand accumulated in vessels",
    "ui.ges.salvaguarda.desareador": "Sand separator at the wellhead or in the line",
    "ui.ges.salvaguarda.remocao_vasos": "Sand removal from vessels",
    "ui.ges.salvaguarda.velocidade_liquidos": "Velocity control in treated liquid lines",
    "ui.ges.salvaguarda.pig": "Pigging or flushing of production lines",
    "ui.ges.salvaguarda.ndt_online": "Wall thickness measurement in operation",
    "ui.ges.salvaguarda.inspecao": "Scheduled inspection",
    "ui.ges.sec.areia": "Acceptable sand",
    "ui.ges.sec.capacidade": "Capacity",
    "ui.ges.sec.risco": "Risk and safeguards",
    "ui.ges.res.aceitavel": "Acceptable sand",
    "ui.ges.res.limite": "What limits it",
    "ui.ges.limite.erosao": "Erosion",
    "ui.ges.limite.capacidade": "The sand handling capacity",
    "ui.ges.limite.nenhum": "Nothing limits it",
    "ui.ges.res.atual": "Sand of the base analysis",
    "ui.ges.res.utilizacao": "Sand of the base / acceptable [-]",
    "ui.ges.res.erosao": "Sand accepted by erosion",
    "ui.ges.res.capacidade": "Sand accepted by the capacity",
    "ui.ges.res.taxa": "Acceptable annual loss",
    "ui.ges.res.vida": "Life with the sand of the base",
    "ui.ges.res.vida_infinita": "Endless: the loss does not grow",
    "ui.ges.res.v": "Flow velocity",
    "ui.ges.res.classe": "Erosive service class",
    "ui.ges.classe": "Class {n} ({inicio!r} to {fim!r} m/s)",
    "ui.ges.classe_acima": "Above the last class ({fim!r} m/s)",
    "ui.ges.res.potencial": "Erosion potential of the class, order of magnitude (class 1 = 1) [-]",
    "ui.ges.res.volume": "Settled sand volume",
    "ui.ges.res.rho_seca": "Dry sand per settled volume [kg/m³]",
    "ui.ges.res.salvaguardas": "Safeguards selected",
    "ui.ges.nenhuma": "None",
    "ui.graf.tipo.gestao_curva": "Acceptable sand against velocity",
    "ui.ges.eixo_x": "Flow velocity [m/s]",
    "ui.ges.eixo_y": "Sand",
    "ui.ges.leg.erosao": "Accepted by erosion",
    "ui.ges.leg.capacidade": "Accepted by the capacity",
    "ui.ges.leg.atual": "Sand of the base analysis",
    "ui.ges.leg.classes": "Service class limits",
    "ui.ges.graf.ponto": "Operating point: V = {v!r} m/s with {atual!r} ton/year of sand; acceptable, {aceitavel!r} "
                         "ton/year.",
    "ui.ges.graf.sem_limite": "Operating point: V = {v!r} m/s with {atual!r} ton/year of sand; nothing limits the sand.",
    "ui.ges.graf.sem_areia": "No sand in the base analysis: the operating point does not show on the logarithmic scale.",
    "ui.ges.graf.nota": "The curve keeps the mixture of the base and changes only the velocity, with all flow rates in "
                        "the same proportion.",
    # ---- o diagnóstico de falha de choke ----
    "ui.dgc.titulo": "Choke failure diagnosis",
    "ui.dgc.grupo.sintomas": "What was observed",
    "ui.dgc.sintoma.nao_abre": "The choke does not open fully",
    "ui.dgc.sintoma.nao_fecha": "The choke does not close",
    "ui.dgc.sintoma.vazao_fechado": "Flow passes with the choke closed",
    "ui.dgc.sintoma.vazao_menor": "Less flow than calculated for the pressure drop",
    "ui.dgc.sintoma.vazao_maior": "More flow than calculated for the pressure drop",
    "ui.dgc.sintoma.vazamento": "Leak to the outside",
    "ui.dgc.nota": "The causes are listed by how many of the selected symptoms each one explains. This reads a guidance "
                   "table, it is not a probability: confirm the cause by inspecting the choke.",
    "ui.dgc.nota_abertura": "If the cause is erosion of the internals, the minimum choke opening analysis gives the "
                            "smallest recommended opening for the pressure drop and the sand load.",
    "ui.dgc.causa.acionamento": "Mechanical failure of the actuation",
    "ui.dgc.causa.colapso_gaiola": "Collapse of the cage or of the nozzle",
    "ui.dgc.causa.erosao_corpo": "Erosion of the body or of the flange",
    "ui.dgc.causa.objeto_preso": "Foreign object stuck in the cage, blocking the sleeve or the plug",
    "ui.dgc.causa.erosao_furos": "Erosion of the cage holes",
    "ui.dgc.causa.erosao_sede": "Erosion of the plug or sleeve tip, or of the seat",
    "ui.dgc.causa.entupimento_gaiola": "Clogging of the cage or of the nozzle",
    "ui.dgc.causa.entupimento_equilibrio": "Clogging of the pressure balance chamber",
    "ui.dgc.causa.fratura_fragil": "Brittle fracture of the plug tip or of the cage",
    "ui.dgc.causa.areia_vedacoes": "Sand damage to the balance seal or to the moving seal surfaces",
    "ui.dgc.origem.material_fragil": "low toughness of the material",
    "ui.dgc.origem.carga_acionamento": "high actuation load",
    "ui.dgc.origem.impacto": "impact of a heavy object",
    "ui.dgc.origem.corpo_pequeno": "choke body too small",
    "ui.dgc.origem.vazao_alta": "high flow rate",
    "ui.dgc.origem.p_montante_baixa": "low upstream pressure",
    "ui.dgc.origem.areia_alta": "high sand load",
    "ui.dgc.origem.furos_pequenos": "cage holes too small",
    "ui.dgc.origem.limpeza_poco": "poorly done well clean-up",
    "ui.dgc.origem.abertura_baixa": "operation at a small opening",
    "ui.dgc.origem.queda_alta": "high pressure drop",
    "ui.dgc.origem.fluido_leve": "low fluid density",
    "ui.dgc.origem.carboneto_ruim": "poor quality tungsten carbide",
    "ui.dgc.origem.areia_no_equilibrio": "sand moving up through the pressure balance holes",
    "ui.dgc.origem.vibracao": "vibration",
    "ui.dgc.origem.choque_termico": "thermal shock",
    "ui.dgc.col.item": "Item",
    "ui.dgc.col.resultado": "Result",
    "ui.dgc.sec.causas": "Causes",
    "ui.dgc.res.conta": "explains {n} of {total} symptoms",
    "ui.dgc.res.conta_possivel": "explains {n} of {total} symptoms ({possiveis} only as possible)",
    "ui.dgc.res.explica": "Explains",
    "ui.dgc.res.nao_explica": "Does not explain",
    "ui.dgc.res.conferir": "Also check",
    "ui.dgc.res.origens": "Typical origins",
    "ui.dgc.res.sem_origem": "not given by the guidance table",
    "ui.dgc.res.possivel": "{sintoma} (possible)",
    "ui.dgc.prop.sintoma": "Symptom {n}",
    # ---- os avisos ----
    "aviso.ensaio.poucas_velocidades": "The fit uses {n} impact velocities; at least {minimo} are recommended.",
    "aviso.ensaio.n_nao_positivo": "The fitted exponent is n = {n!r}: the loss does not grow with the velocity. Check the "
                                   "test data.",
    "aviso.ensaio.perda_alta": "The highest loss is {valor!r} kg/kg, above {maximo!r} kg/kg: the material lost more mass "
                               "than the sand that hit it. Check the unit of the data (1 mg/g = 0.001 kg/kg).",
    "aviso.sonda_inversa.f_conservador": "The base analysis uses F(α) = 1, conservative for the erosion but not for the "
                                         "deduced sand, which comes out as {deduzida!r} ton/year. With the F(α) of the "
                                         "curve, {f!r}, the same measured loss gives {da_curva!r} ton/year. Clear F(α) = 1 "
                                         "in the base analysis.",
    "aviso.gestao.acima": "The sand of the base analysis, {atual!r} ton/year, exceeds the acceptable sand, {aceitavel!r} "
                          "ton/year.",
    "aviso.gestao.sem_capacidade": "The sand handling capacity was not given: only erosion limits the acceptable sand.",
    "aviso.gestao.e_adm_pequena": "The erosion allowance of {valor!r} mm is smaller than {minimo!r} mm, the smallest "
                                  "recommended for steel piping (wall thickness measurement is not more accurate than "
                                  "that).",
    "aviso.gestao.fabricante": "The erosion allowance of the component {componente} has to come from the manufacturer or "
                               "from its own integrity criterion.",
    "aviso.gestao.carcaca_acima": "The erosion allowance of {valor!r} mm exceeds the tolerable erosion of the carcass, "
                                  "{toleravel!r} mm from the strip thickness of the base analysis: the acceptable sand "
                                  "comes out too high. Use the tolerable one, unless the manufacturer gives another.",
    "aviso.gestao.carcaca_sem_fita": "The base analysis does not give the carcass strip thickness, and the allowance was not "
                                     "checked. Without a value from the manufacturer, it should not exceed {fracao!r} times "
                                     "the strip thickness.",
    "aviso.gestao.solda_face": "Erosion of the flow-facing side of the weld rounds the weld and usually does not limit the "
                               "line: also check the downstream side of the weld and the most critical component.",
    "aviso.gestao.acima_das_classes": "The velocity of {valor!r} m/s is above the last erosive service class "
                                      "({maximo!r} m/s).",
    "aviso.gestao.risco_incoerente": "The risk level with the safeguards is higher than without them: check the answers.",
    "aviso.gestao.reducao_sem_salvaguarda": "The risk level drops with the safeguards, but none is selected.",
    "aviso.gestao.risco_alto": "High risk: the system should not operate like this without changing the design or the "
                               "procedures, or without more safeguards.",
    "aviso.gestao.risco_medio": "Medium risk: consider more measurement or more safeguards, as far as reasonable.",
    "aviso.gestao.classe_sem_monitoramento": "In this erosive service class the erosion has to be measured continuously, "
                                             "and that safeguard is not selected.",
    "aviso.gestao.areia_sem_monitoramento": "The acceptable sand only holds if the produced sand is measured "
                                            "continuously, and that safeguard is not selected.",
    "aviso.diagnostico.vazoes_opostas": "Less and more flow than calculated are both selected: they are opposite symptoms. "
                                        "Check whether they are from the same opening and the same period.",
    "aviso.diagnostico.nenhuma_explica_todos": "No single cause explains all the selected symptoms: there may be more "
                                               "than one failure.",
    # ---- os erros ----
    "erro.analise.opcao": "The input \"{campo}\" has an unknown value (\"{valor}\").",
    "erro.analise.opcao_repetida": "The input \"{campo}\" has a repeated value.",
    "erro.ensaio.celula": "Row {linha}: {campo} \"{texto}\" is not a number (use a decimal point, no thousands "
                          "separator).",
    "erro.ensaio_expoente": "The test velocities are too close to each other for the difference between the losses: the "
                            "exponent n falls outside what can be calculated. Use velocities further apart.",
    "erro.sonda_inversa.base_componente": "The base analysis is of the component {componente}: this analysis needs an "
                                          "intrusive probe erosion analysis.",
    "erro.gestao.base_componente": "The base analysis is of the component {componente}, which cannot be the base of the "
                                   "sand management: choose a component of the line.",
    "erro.gestao.densidades": "The density of the saturated sand ({saturada!r} kg/m³) has to be between that of the water "
                              "({agua!r} kg/m³) and that of the grain ({areia!r} kg/m³).",
    "erro.diagnostico.sem_sintoma": "Select at least one symptom.",
}
