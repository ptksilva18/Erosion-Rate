"""Textos em inglês da simulação do escoamento do CFD (core/cfd/, execucao/simular.py, gui/dialogs/cfd_escoamento.py,
gui/tipos/escoamento_cfd.py, gui/graficos/escoamento_cfd.py). As mesmas chaves e os mesmos campos de pt_escoamento.py e
es_escoamento.py; idiomas/__init__.py junta esta tabela à de en.py."""

TEXTOS: dict[str, str] = {
    # ---- a página Escoamento ----
    "ui.cfd.aba.escoamento": "Flow",
    "ui.cfd.esc.grupo.modelo": "Flow",
    "ui.cfd.esc.modelo": "Turbulence model:",
    "ui.cfd.esc.modelo.automatico": "Automatic, from the Reynolds number",
    "ui.cfd.esc.modelo.k_omega_sst": "k-ω SST",
    "ui.cfd.esc.modelo.laminar": "Laminar",
    "ui.cfd.esc.rugosidade": "Wall roughness (equivalent sand grain):",
    "ui.cfd.esc.pressao": "Absolute pressure:",
    "ui.cfd.esc.da_base": "the one of the base analysis",
    "ui.cfd.esc.nota_modelo": "The fluid is a single one, the mixture of the base analysis, with its density and viscosity. A zero roughness "
                              "is a smooth wall.",
    "ui.cfd.esc.grupo.fluido": "Fluid",
    "ui.cfd.esc.fluido": "The density:",
    "ui.cfd.esc.fluido.incompressivel": "Constant",
    "ui.cfd.esc.fluido.compressivel": "Changes with pressure and temperature",
    "ui.cfd.esc.temperatura": "Temperature:",
    "ui.cfd.esc.cp_gas": "Specific heat of the gas:",
    "ui.cfd.esc.c_liquido": "Specific heat of the liquid:",
    "ui.cfd.esc.nota_fluido": "The pressure and the temperature are the ones at the inlet of the cut. Without the \"given\" mark, they are the ones of the "
                              "base, when the base has them. With a constant density, the pressure is only used to check the Mach number "
                              "and the change of density, and the others are not used. The specific heats at the start are the ones of methane and water.",
    "ui.cfd.esc.grupo.convergencia": "When the simulation ends",
    "ui.cfd.esc.residuo": "Residual of each equation, up to:",
    "ui.cfd.esc.variacao": "Variation of the monitors, up to:",
    "ui.cfd.esc.janela": "Window of the monitors:",
    "ui.cfd.esc.iteracoes": "Maximum number of iterations:",
    "ui.cfd.esc.unidade_iteracoes": "iterations",
    "ui.cfd.esc.nota_convergencia": "The simulation converges when the residuals stay below the limit and, over the window, three monitors "
                                    "settle: the pressure drop, the average shear stress on the target wall and the flow rate at the "
                                    "outlet. A simulation that reaches the maximum number of iterations can be continued.",
    "ui.cfd.esc.grupo.relaxacao": "Relaxation",
    "ui.cfd.esc.relaxacao_u": "Velocity:",
    "ui.cfd.esc.relaxacao_p": "Pressure:",
    "ui.cfd.esc.relaxacao_k": "Turbulence:",
    "ui.cfd.esc.relaxacao_pc": "Pressure, if the density changes:",
    "ui.cfd.esc.relaxacao_rho": "Density, if it changes:",
    "ui.cfd.esc.nota_relaxacao": "The share of the change that each iteration accepts. If the simulation diverges, or if the residuals go up "
                                 "and down without falling, lower the ones of the pressure and the velocity: it becomes slower and more "
                                 "stable. Once the residuals reach the target, the result hardly changes with them.",
    "ui.cfd.esc.grupo.saida": "Backflow at the outlet",
    "ui.cfd.esc.saida_passo": "Lengthen the outlet by:",
    "ui.cfd.esc.saida_tentativas": "How many times, at most:",
    "ui.cfd.esc.nota_saida": "If the fluid comes back through the outlet, the outlet is too close to what disturbs the flow. The program "
                             "lengthens the downstream pipe, generates the mesh again and goes on from the flow it has already computed. "
                             "With zero, it only warns.",
    "ui.cfd.esc.res.rho": "Mixture density [kg/m³]",
    "ui.cfd.esc.res.mu": "Mixture viscosity [Pa·s]",
    "ui.cfd.esc.res.d": "Diameter at the inlet [m]",
    "ui.cfd.esc.res.u": "Average velocity at the inlet [m/s]",
    "ui.cfd.esc.res.re": "Reynolds number at the inlet [-]",
    "ui.cfd.esc.res.modelo": "Turbulence model",
    "ui.cfd.esc.res.alfa": "Gas fraction [-]",
    "ui.cfd.esc.res.p": "Absolute pressure [bara]",
    "ui.cfd.esc.res.t": "Temperature at the inlet [°C]",
    "ui.cfd.esc.res.m_sobre_z": "Molar mass of the gas over the Z factor [kg/kmol]",
    "ui.cfd.esc.res.som": "Speed of sound at the inlet [m/s]",
    "ui.cfd.esc.res.mach": "Mach number at the smallest diameter [-]",
    "ui.cfd.esc.res.sem_pressao": "not computed: the pressure is missing",
    # ---- a página Simular ----
    "ui.cfd.aba.simular": "Simulate",
    "ui.cfd.sim.grupo.processos": "Parallel processes",
    "ui.cfd.sim.processos": "Processes:",
    "ui.cfd.sim.maquina": "This computer has {nucleos} physical cores, and this mesh can be divided among up to {maximo} processes. Without "
                          "the \"given\" mark: {automatico}.",
    "ui.cfd.sim.medir": "Measure the best number",
    "ui.cfd.sim.nota_medir": "More processes are not always faster. The measurement runs the first iterations with four numbers of processes, "
                             "on a copy of the mesh, and picks the smallest of the fastest ones. It needs the mesh to be generated, and the "
                             "computer free of other heavy programs meanwhile.",
    "ui.cfd.sim.medindo_malha": "Measuring: preparing the copy of the mesh.",
    "ui.cfd.sim.medindo": "Measuring with {n} process(es).",
    "ui.cfd.sim.medida": "{n} process(es): {segundos} s per iteration",
    "ui.cfd.sim.melhor": "Chosen: {n} process(es).",
    "ui.cfd.sim.nome_medida": "Measurement of the processes on {nome}",
    "ui.cfd.sim.grupo.simulacao": "Flow of this analysis",
    "ui.cfd.sim.simular": "Simulate",
    "ui.cfd.sim.continuar": "Continue",
    "ui.cfd.sim.recomecar": "Start over",
    "ui.cfd.sim.sem_conta": "Calculate the analysis to see where its flow stands. Simulate also calculates it.",
    "ui.cfd.sim.sem_projeto": "The project has no file yet. Simulate first asks where to save it, because the case folder depends on it.",
    "ui.cfd.sim.simulando": "being simulated now",
    "ui.cfd.sim.nao_simulado": "not simulated yet",
    "ui.cfd.sim.de_outras": "simulated until {quando} with other inputs ({solver}): simulate it again to use the current ones",
    "ui.cfd.sim.fim.convergiu": "converged at iteration {n}, on {quando} ({solver})",
    "ui.cfd.sim.fim.esgotou": "did not converge: it reached the maximum number of iterations, at {n}, on {quando} ({solver}). Continue starts "
                              "from it",
    "ui.cfd.sim.fim.parou": "did not converge: it was stopped at iteration {n}, on {quando} ({solver}). Continue starts from it",
    "ui.cfd.sim.fim.interrompido": "interrupted in the middle of a simulation started on {quando} ({solver}). Continue starts from the last "
                                   "usable save",
    "ui.cfd.sim.passo": "Step {i} of {n}: {passo}",
    "ui.cfd.sim.parando": "Stopping: the solver saves the iteration it is at and ends.",
    "ui.cfd.sim.andamento": "iteration {i} of at most {n}",
    "ui.cfd.sim.andamento_tempo": "iteration {i} of at most {n}, {segundos} s each, at most {falta} more",
    "ui.cfd.sim.barra": "{nome}: {andamento}",
    "ui.cfd.sim.barra_parando": "{nome}: stopping",
    "ui.cfd.sim.horas": "{h} h {m} min",
    "ui.cfd.sim.minutos": "{m} min {s} s",
    "ui.cfd.sim.segundos": "{s} s",
    "ui.cfd.sim.col.criterio": "Criterion",
    "ui.cfd.sim.col.agora": "Now",
    "ui.cfd.sim.col.alvo": "Limit",
    "ui.cfd.sim.residuo": "Residual: {nome}",
    "ui.cfd.sim.monitor.pressao": "Variation of the pressure drop",
    "ui.cfd.sim.monitor.tensao": "Variation of the shear stress on the target",
    "ui.cfd.sim.monitor.vazao": "Flow rate at the outlet against the inlet",
    "ui.cfd.sim.nota": "The simulation runs in the background: you can close this window and keep working. The progress appears in the status "
                       "bar and on the Charts tab, and the result, in the Messages panel. Stop keeps what has already been done.",
    "ui.cfd.sim.apagar_titulo": "Delete the computed flow",
    "ui.cfd.sim.apagar_texto": "{nome} already has a flow on disk: {resumo}. This deletes it, and any erosion computed in it, with its receding wall. "
                               "Continue? To keep both, duplicate the analysis first.",
    "ui.cfd.passo.preparar": "write the flow files",
    "ui.cfd.passo.dividir": "divide the mesh among the processes",
    "ui.cfd.passo.partir": "compute the starting flow",
    "ui.cfd.passo.resolver": "solve the flow",
    "ui.cfd.passo.juntar": "put the results of the processes together",
    "ui.cfd.passo.medir": "measure and check the result",
    "ui.cfd.fechar_espera": "Waiting for the job to stop and release the files…",
    # ---- o escoamento no disco ----
    "ui.cfd.sec.fluido": "Fluid of the simulation",
    "ui.cfd.sec.escoamento": "Flow on disk",
    "ui.cfd.disco.situacao_escoamento": "Flow on disk",
    "ui.cfd.num.media": "average",
    "ui.cfd.num.menor": "smallest",
    "ui.cfd.num.maior": "largest",
    "ui.cfd.num.queda": "Pressure drop, from inlet to outlet [Pa]",
    "ui.cfd.num.velocidade": "Highest velocity [m/s]",
    "ui.cfd.num.tensao": "Shear stress on the target wall, {qual} [Pa]",
    "ui.cfd.num.pressao_maior": "Highest pressure, relative to the outlet [Pa]",
    "ui.cfd.num.pressao_menor": "Lowest pressure, relative to the outlet [Pa]",
    "ui.cfd.num.y_mais": "Computed y⁺ on the target wall, {qual} [-]",
    "ui.cfd.num.atrito": "Friction factor in the inlet pipe [-]",
    "ui.cfd.num.atrito_tubo": "Friction factor of a long pipe [-]",
    "ui.cfd.num.desvio_atrito": "Difference between the two [%]",
    "ui.cfd.num.densidade": "Density change that the pressure would cause [%]",
    "ui.cfd.num.mudanca": "Density change in the cut [%]",
    "ui.cfd.num.mach": "Highest Mach number [-]",
    "ui.cfd.num.t_menor": "Lowest temperature [°C]",
    "ui.cfd.num.t_maior": "Highest temperature [°C]",
    "ui.cfd.num.p_saida": "Absolute pressure at the outlet [bara]",
    "ui.cfd.num.desvio_p": "Pressure at the inlet, above the one asked for [%]",
    "ui.cfd.num.refluxo": "Flow rate coming back through the outlet [%]",
    "ui.cfd.num.sem_refluxo": "none",
    "ui.cfd.num.alongada": "Outlet lengthened: with {l} D downstream, coming back through the outlet [%]",
    "ui.cfd.num.aviso": "Warning {n}",
    # ---- os gráficos ----
    "ui.graf.tipo.cfd_residuos": "Flow: residuals",
    "ui.graf.tipo.cfd_monitores": "Flow: monitors",
    "ui.graf.tipo.cfd_ao_longo": "Flow: wall along the pipe",
    "ui.graf.cfd.sem_conta": "Calculate the analysis to see its flow.",
    "ui.graf.cfd.sem_escoamento": "This analysis has no flow computed with the current inputs. It is simulated on the Simulate page of its "
                                  "window.",
    "ui.graf.cfd.simulando": "The flow of this analysis is being simulated. The chart starts with the first iteration.",
    "ui.graf.cfd.sem_iteracoes": "The solver has not made any iteration yet.",
    "ui.graf.cfd.sem_resultado": "This chart needs the result: it appears when the simulation ends.",
    "ui.graf.cfd.iteracao": "Iteration",
    "ui.graf.cfd.residuo": "Residual [-]",
    "ui.graf.cfd.alvo_residuo": "limit",
    "ui.graf.cfd.eq.ux": "velocity in x",
    "ui.graf.cfd.eq.uy": "velocity in y",
    "ui.graf.cfd.eq.uz": "velocity in z",
    "ui.graf.cfd.eq.p": "pressure",
    "ui.graf.cfd.eq.h": "energy",
    "ui.graf.cfd.eq.k": "k, the energy of the turbulence",
    "ui.graf.cfd.eq.omega": "ω, its dissipation",
    "ui.graf.cfd.residuos_texto": "Iteration {iteracao}. The limit is {alvo}, and the largest residual of the last {ultimas} iterations "
                                  "counts:",
    "ui.graf.cfd.residuo_linha": "{nome}: {valor}",
    "ui.graf.cfd.pressao_entrada": "Pressure at the inlet, relative to the outlet",
    "ui.graf.cfd.tensao_alvo": "Average shear stress on the target",
    "ui.graf.cfd.monitores_texto": "Iteration {iteracao}. The light band is the window of the last {janela} iterations, over which each "
                                   "monitor may vary by up to {variacao} %.",
    "ui.graf.cfd.monitor_linha": "{nome}: {valor} Pa",
    "ui.graf.cfd.pressao_parede": "Pressure on the wall, relative to the outlet",
    "ui.graf.cfd.tensao_parede": "Shear stress on the wall",
    "ui.graf.cfd.s": "Distance from the inlet, along the centreline [m]",
    "ui.graf.cfd.ao_longo_texto": "Each point is the average around the pipe, over one layer of cells. The light band is the target.",
    "ui.graf.cfd.ao_longo_maior": "Largest average shear stress: {tensao} Pa, {s} m from the inlet.",
    # ---- os desenhos ----
    "ui.des.cfd.campo_velocidade": "Flow: velocity on the section",
    "ui.des.cfd.campo_pressao": "Flow: pressure on the section",
    "ui.des.cfd.campo_secao": "Flow: velocity on the cross section",
    "ui.des.cfd.campo_tensao": "Flow: wall shear stress in 3D",
    "ui.des.cfd.campo_pressao_3d": "Flow: wall pressure in 3D",
    "ui.des.cfd.campo_y_mais": "Flow: y⁺ on the wall in 3D",
    "ui.des.titulo_cfd.campo_velocidade": "Velocity around the target, on the section through the axis. Target: {alvo}",
    "ui.des.titulo_cfd.campo_pressao": "Pressure around the target, on the section through the axis. Target: {alvo}",
    "ui.des.titulo_cfd.campo_secao": "Velocity on the cross section at the middle of the target. Target: {alvo}",
    "ui.des.titulo_cfd.campo_tensao": "Wall shear stress in 3D. Target: {alvo}",
    "ui.des.titulo_cfd.campo_pressao_3d": "Wall pressure in 3D. Target: {alvo}",
    "ui.des.titulo_cfd.campo_y_mais": "Computed y⁺ on the wall in 3D. Target: {alvo}",
    "des.leg.cfd.velocidade": "Velocity",
    "des.leg.cfd.velocidade_minima": "Lowest velocity in the drawing",
    "des.leg.cfd.velocidade_maxima": "Highest velocity in the drawing",
    "des.leg.cfd.pressao": "Pressure, relative to the outlet",
    "des.leg.cfd.pressao_minima": "Lowest pressure in the drawing",
    "des.leg.cfd.pressao_maxima": "Highest pressure in the drawing",
    "des.leg.cfd.pressao_parede": "Wall pressure, relative to the outlet",
    "des.leg.cfd.pressao_parede_minima": "Lowest pressure on the wall of the drawing",
    "des.leg.cfd.pressao_parede_maxima": "Highest pressure on the wall of the drawing",
    "des.leg.cfd.tensao": "Wall shear stress",
    "des.leg.cfd.tensao_minima": "Lowest shear stress in the drawing",
    "des.leg.cfd.tensao_maxima": "Highest shear stress in the drawing",
    "des.leg.cfd.y_calculado": "y⁺ at the centre of the first cell",
    "des.leg.cfd.y_calculado_minima": "Lowest y⁺ in the drawing",
    "des.leg.cfd.y_calculado_maxima": "Highest y⁺ in the drawing",
    "des.nota.cfd_campo_corte": "To scale, on a plane that contains the pipe axis and a line of the mesh. The value of each face "
                                "drawn is the average of the two cells that touch it. Red: the target wall.",
    "des.nota.cfd_campo_esticado": "The centreline of the target does not fit in a plane that contains a line of the mesh: it is shown "
                                   "stretched, with the bend straight. The value of each face drawn is the average of the two cells that "
                                   "touch it. Red: the target wall.",
    "des.nota.cfd_campo_secao": "The value of each face of the cross section is the average of the two layers of cells that touch it.",
    "des.nota.cfd_campo_cortado": "In the core of the section, the value of each face is the average of the two layers of cells that touch it; near the strips, "
                                  "it is that of the cell the plane cuts.",
    "des.nota.cfd_pressao": "The pressure is the difference from the one at the outlet, without the weight of the fluid column.",
    "des3d.nota.cfd_campo": "The field is the one computed on each face of the wall.",
    # ---- os avisos ----
    "aviso.cfd.laminar_re_alto": "The Reynolds number reaches {re} and the chosen model is the laminar one: above {maximo} the flow in a pipe "
                                 "is no longer laminar.",
    "aviso.cfd.turbulento_re_baixo": "The Reynolds number drops to {re} and the model is the turbulent one: below {minimo} the turbulence is "
                                     "not developed yet, and neither it nor the laminar one describes the flow well.",
    "aviso.cfd.sem_mach": "It is not known whether the density of the fluid can be treated as constant, because the pressure is missing. "
                          "Give it on the Flow page.",
    "aviso.cfd.mach": "The Mach number of the mixture reaches {mach}, above {maximo}: the density of the fluid changes along the flow, and "
                      "the simulation treats it as constant. The Flow page has the option in which it changes.",
    "aviso.cfd.compressivel_sem_gas": "The fluid of the base analysis has no gas: its density does not change, and the simulation treats it as constant.",
    "aviso.cfd.massa_molar": "With this pressure and this temperature, the gas density of the base analysis gives a molar mass over the compressibility factor of {valor} kg/kmol. "
                             "In a natural gas it lies between {minimo} and {maximo}: check the pressure, the temperature and the gas density.",
    "aviso.cfd.som_no_corte": "The gas would reach the speed of sound {s} m from the inlet of the cut, which is {comprimento} m long, with the wall friction "
                              "alone: at this inlet pressure, the flow rate should not pass. Check the pressure, the flow rate and the diameters.",
    "aviso.cfd.perto_do_som": "The Mach number reaches {mach} with the wall friction alone, and at that place the flow rate could grow by {folga} % at "
                              "most. Bends, tees and corners use up part of that margin, and the flow rate may not pass.",
    "aviso.cfd.peso_do_fluido": "The weight of the fluid would change its density by {valor} % between the lowest and the highest point of the cut, more than "
                                "the {maximo} % accepted, and the simulation does not take it into account. A cut that is shorter vertically reduces this difference.",
    "aviso.cfd.transonico": "The Mach number reaches {mach}: there is a place where the gas goes past the speed of sound, and its return to a lower "
                            "velocity is a shock, which the mesh spreads over a few cells.",
    "aviso.cfd.pressao_da_entrada": "The pressure at the inlet ended {desvio} % away from the one asked for, more than {maximo} %: continue the simulation.",
    "aviso.cfd.nao_assentou": "The flow did not settle: over the last {janela} iterations, the pressure drop still varied by {pressao} % and the "
                              "average shear stress on the target by {tensao} %. The numbers and the drawings are those of the last "
                              "iteration, and the next one would give others. Continue the simulation. If the variation does not fall, "
                              "the flow itself may oscillate, as in a tee with a short blind leg, and a steady simulation does not "
                              "represent it.",
    "aviso.cfd.energia": "At one place of the mesh, the fluid has {vezes} times the energy with which it came in, at {velocidade} m/s. Without a pump, no fluid gains "
                         "it: it is an error of the simulation, and the flow and the erosion near that place are not to be trusted. See whether it converged; if "
                         "so, refine the mesh, on the Mesh page, and simulate again.",
    "aviso.cfd.refluxo": "The fluid comes back through the outlet: {parte} % of the flow rate. The outlet is too close to what disturbs the "
                         "flow. Increase the downstream length or let the program lengthen it, on the Flow page.",
    "aviso.cfd.atrito": "The friction factor computed in the inlet pipe ({calculado}) is {desvio} % away from the one of a long pipe "
                        "({tubo}), more than the {maximo} % accepted: the mesh near the wall is not suitable, or the calculation has not "
                        "converged yet.",
    "aviso.cfd.y_calculado_baixo": "The average y⁺ computed on the target wall ({valor}) is lower than {minimo}: the first cell lies before "
                                   "the logarithmic region. Increase its height.",
    "aviso.cfd.y_calculado_alto": "The average y⁺ computed on the target wall ({valor}) is above {teto}, where the logarithmic region ends at "
                                  "the narrowest place. Decrease the height of the first cell.",
    "aviso.cfd.densidade": "The computed pressure difference would change the density of the fluid by {valor} %, more than the {maximo} % "
                           "accepted: the simulation treats it as constant. The Flow page has the option in which it changes.",
    "aviso.cfd.sem_fluido": "This flow is not simulated. {motivo} The cut and the lengths are still valid.",
    # ---- os erros ----
    "erro.cfd.divergiu": "The flow diverged at iteration {iteracao}: the values grew without limit. Lower the relaxation of the pressure and of "
                         "the velocity, on the Flow page, and start over. The text of the solver is in {log}.",
    "erro.cfd.compressivel_sem_pressao": "The pressure at the inlet is missing: with a density that changes, give it on the Flow page.",
    "erro.cfd.compressivel_sem_temperatura": "The temperature at the inlet is missing: with a density that changes, give it on the Flow page.",
    "erro.cfd.compressivel_calor": "The specific heat of the mixture at constant pressure, {cp} J/(kg·K), is not above what the density of the gas requires, "
                                   "{r} J/(kg·K): check the gas density, the pressure, the temperature and the specific heats.",
    "erro.cfd.entrada_sonica": "The fluid would already enter at {mach} times the speed of sound: the flow rate does not pass through this pipe at this pressure.",
    "erro.cfd.garganta_sonica": "The flow rate does not pass at the narrowest place: it needs {pedida} times the flow rate per area of the inlet, and at the "
                                "speed of sound only {cabe} fit.",
    "erro.cfd.vazao_nao_passa": "The flow rate does not pass through the cut: with the outlet already at the speed of sound, the inlet pressure rose "
                                "to {entrada} bara, "
                                "above the {pedida} bara asked for, and it was still rising at iteration {iteracao}. Raise the pressure or lower the flow rate.",
    "erro.cfd.divergiu_no_tempo": "The flow in time diverged at {instante} s: the values grew without limit. Lower the Courant number or raise the loops "
                                  "of each step, and start again. The solver's text is in {log}.",
    "erro.cfd.sem_escoamento_no_tempo": "The flow in time of this analysis has not been simulated yet, or it belongs to other inputs. Simulate it before "
                                        "releasing the particles.",
    "erro.cfd.processos_demais": "{n} processes are too many for this mesh: it can be divided among up to {maximo}.",
    "erro.cfd.sem_mpi": "The solver's mpirun program was not found, and without it the simulation only runs in 1 process. Install the "
                        "solver's MPI or choose 1 process.",
    "erro.cfd.sem_mpi_windows": "MS-MPI was not found, and the solver does not run without it. Install it with Microsoft's msmpisetup.exe.",
    "erro.cfd.medida_curta": "The measurement with {n} process(es) ended too soon to tell the time of an iteration: on a mesh of this size, "
                             "any number will do.",
    "erro.cfd.medir_sem_malha": "The measurement runs on the mesh of this analysis, and it is not ready on disk yet. Generate it first, on the "
                                "Generate page.",
    # ---- o painel Mensagens ----
    "ui.log.cfd.simulando": "Flow of {nome}: the simulation of {n} cells in {processos} process(es) started, in {pasta}.",
    "ui.log.cfd.simulado": "Flow of {nome}: {fim}. Folder: {pasta}.",
    "ui.log.cfd.simulacao_falhou": "Flow of {nome}: the simulation failed. {motivo}",
    "ui.log.cfd.simulacao_parada": "Flow of {nome}: the simulation stopped before there was a result. What was on disk before it is still "
                                   "there.",
    "ui.log.cfd.alongada": "Flow of {nome}: {refluxo} % of the flow rate was coming back through the outlet. The downstream length is now {l} "
                           "D, and the simulation goes on.",
    "ui.log.cfd.alongada_fora": "Flow of {nome}: the analysis changed since the simulation started, and its downstream length was left as it "
                                "was. The one of the simulation is {l} D.",
    "ui.log.cfd.medida": "Processes for the solver: {n}. Measurements: {medidas}.",
    "ui.log.cfd.medida_parada": "{nome}: interrupted.",
}
