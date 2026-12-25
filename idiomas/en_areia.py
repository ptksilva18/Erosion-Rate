"""English texts of the sand and the impact erosion of the CFD (core/cfd/, execucao/simular_areia.py, execucao/estudar_malha.py,
gui/dialogs/cfd_areia.py, gui/tipos/erosao_cfd.py, gui/graficos/erosao_cfd.py, gui/relatorio_cfd.py). Same keys and same fields as
pt_areia.py and es_areia.py; idiomas/__init__.py joins this table to the one in en.py."""

TEXTOS: dict[str, str] = {
    # ---- the Sand page ----
    "ui.cfd.aba.areia": "Sand",
    "ui.cfd.areia.grupo.particulas": "Particles",
    "ui.cfd.areia.particulas": "Particles per round:",
    "ui.cfd.areia.rodadas": "Maximum number of rounds:",
    "ui.cfd.areia.erro_pct": "Statistical error of the peak, down to:",
    "ui.cfd.areia.espalhamento": "Spread of the diameter (standard deviation / d50):",
    "ui.cfd.areia.courant": "Largest step, as a fraction of a cell:",
    "ui.cfd.areia.turbulencia": "Turbulent dispersion:",
    "ui.cfd.areia.turbulencia_marca": "included",
    "ui.cfd.areia.posicao": "Position of the component:",
    "ui.cfd.areia.posicao.deitado": "Flat: inlet and bend horizontal",
    "ui.cfd.areia.posicao.entra_subindo": "The fluid enters going up",
    "ui.cfd.areia.posicao.entra_descendo": "The fluid enters going down",
    "ui.cfd.areia.posicao.vira_para_cima": "Enters horizontally and turns up",
    "ui.cfd.areia.posicao.vira_para_baixo": "Enters horizontally and turns down",
    "ui.cfd.areia.nota_particulas": "The d50 and the density of the sand are the ones of the base analysis. Every particle carries the "
                                    "same mass. The program releases one round at a time and stops when the peak settles: its statistical "
                                    "error, one standard deviation, is below the limit, and half of the particles give the same peak as "
                                    "all of them.",
    "ui.cfd.areia.grupo.parede": "Rebound at the wall",
    "ui.cfd.areia.ricochete": "Rebound model:",
    "ui.cfd.areia.ricochete.constante": "Constant restitutions",
    "ui.cfd.areia.ricochete.grant_tabakoff": "Measured, random (Grant and Tabakoff)",
    "ui.cfd.areia.ricochete.forder": "Measured, not random (Forder)",
    "ui.cfd.areia.e_normal": "Restitution perpendicular to the wall:",
    "ui.cfd.areia.e_paralela": "Restitution along the wall:",
    "ui.cfd.areia.aspereza": "Wall roughness, deviation of its slope:",
    "ui.cfd.areia.nota_parede": "The model gives the fraction of the velocity the particle keeps when it rebounds. The two measured ones come "
                                "from tests with sand on metal and change with the impact angle; the first also draws each impact at random, "
                                "as in the tests. The constant restitutions start with the values of the calculation reference. The "
                                "roughness tilts the wall at random at each impact: 0 is a smooth wall, and 3.7° has been measured on "
                                "unfinished steel. Where the sand rebounds a lot, the erosion depends strongly on all this. Do not adjust it "
                                "to make the calculation match an erosion test.",
    "ui.cfd.areia.grupo.medida": "Erosion measure",
    "ui.cfd.areia.disco_d": "Diameter of the averaging disc:",
    "ui.cfd.areia.nota_medida": "The erosion at a point is the average over a disc around it, of at least 10 % of the pipe diameter. Over "
                                "a smaller area it would depend on a few impacts. Changing the disc or the material does not need another "
                                "simulation: the impacts are kept.",
    "ui.cfd.areia.grupo.estudo": "Mesh study",
    "ui.cfd.areia.razao_malha": "Each coarser mesh, sizes times:",
    "ui.cfd.areia.razao_primeira": "Each coarser mesh, first cell times:",
    "ui.cfd.areia.nota_estudo": "The study repeats the calculation on two meshes coarser than the one of this analysis. With the two "
                                "ratios equal, the meshes are similar, and the program computes the order of convergence and the "
                                "uncertainty of the mesh.",
    # ---- the Erosion page ----
    "ui.cfd.aba.erosao": "Erosion",
    "ui.cfd.areia.grupo.erosao": "Erosion of this analysis",
    "ui.cfd.areia.erodir": "Compute the erosion",
    "ui.cfd.areia.relatorio": "Save report…",
    "ui.cfd.areia.estudar": "Run the mesh study",
    "ui.cfd.areia.grupo.pontos": "Points of highest erosion",
    "ui.cfd.areia.nota_erosao": "The particles travel in the flow already computed, in the background: you can close this window and keep "
                                "working. The erosion map and the trajectories appear on the Model tab, and the charts, on the Charts "
                                "tab. Stop keeps the rounds that have finished.",
    "ui.cfd.areia.nao_calculada": "not computed yet",
    "ui.cfd.areia.calculando": "being computed now",
    "ui.cfd.areia.sem_conta": "Calculate the analysis to see where its erosion stands.",
    "ui.cfd.areia.sem_escoamento": "The erosion needs the flow of this analysis. Simulate it first, on the Simulate page.",
    "ui.cfd.areia.de_outras": "computed on {quando} with other inputs or another flow: compute it again to use the current ones",
    "ui.cfd.areia.outra_medida": "the impacts of {quando} still apply, but the material or the averaging disc changed: compute it again, "
                                 "it takes seconds",
    "ui.cfd.areia.fim.assentou": "the peak settled with {n} particles, on {quando}",
    "ui.cfd.areia.fim.esgotou": "the peak did not settle: the rounds ended, with {n} particles, on {quando}. Continue releases "
                                "more",
    "ui.cfd.areia.fim.parou": "the peak did not settle: it was stopped with {n} particles, on {quando}. Continue releases more",
    "ui.cfd.areia.fim.interrompido": "interrupted in the middle of a calculation started on {quando}, with {n} usable "
                                     "particles. Continue starts from them",
    "ui.cfd.areia.andamento": "round {rodada} of at most {ultima}: {lancadas} of {total} particles released, {fora} have left, {tempo}",
    "ui.cfd.areia.ate_agora": "with {n} particles, the peak is {pico} mm/ton, with an error of {erro} %",
    "ui.cfd.areia.barra": "round {rodada} of at most {ultima}, {fora} of {total} particles have left",
    "ui.cfd.areia.barra_malha": "mesh {i} of {n}",
    "ui.cfd.areia.apagar_titulo": "Delete the computed erosion",
    "ui.cfd.areia.apagar_texto": "{nome} already has an erosion on disk: {resumo}. This deletes it, and its mesh study and its "
                                 "receding wall too. Continue? To keep both, duplicate the analysis first.",
    "ui.cfd.areia.empirico": "The empirical model of the base analysis gives {valor} mm/ton at the target. The CFD / empirical column is "
                             "the CFD erosion divided by it.",
    "ui.cfd.areia.nota_pontos": "s is the distance to the inlet along the centreline. Around is the angle around the pipe, counted from "
                                "the outer side of the bend or tee; with none in the cut, from a fixed direction of the section. In a "
                                "choke, s gives way to its part and the height z, counted from the middle of the gallery and positive away "
                                "from the outlet, and around is about the cage axis, from the inlet side. The Results tab also gives the "
                                "place in x, y and z.",
    "ui.cfd.areia.nao_se_compara": "off the target",
    "ui.cfd.areia.na_cega": "{s}, in the blind leg",
    "ui.cfd.areia.sem_erosao": "none: the particles removed no wall",
    "ui.cfd.areia.col.ponto": "Point",
    "ui.cfd.areia.col.mm_ton": "mm/ton",
    "ui.cfd.areia.col.mm_ano": "mm/year",
    "ui.cfd.areia.col.erro": "Error [%]",
    "ui.cfd.areia.col.choques": "Impacts",
    "ui.cfd.areia.col.angulo": "Angle [°]",
    "ui.cfd.areia.col.velocidade": "Velocity [m/s]",
    "ui.cfd.areia.col.vezes": "CFD / empirical",
    "ui.cfd.areia.col.s": "s [m]",
    "ui.cfd.areia.col.volta": "Around [°]",
    "ui.cfd.areia.col.malha": "Mesh",
    "ui.cfd.areia.col.celulas": "Cells",
    "ui.cfd.areia.col.h1": "First cell [µm]",
    "ui.cfd.areia.col.lugar_s": "Peak at [m]",
    "ui.cfd.areia.col.atrito": "Friction factor",
    # ---- the mesh study ----
    "ui.cfd.areia.estudo.da_analise": "Of the analysis",
    "ui.cfd.areia.estudo.grossa": "Coarser {n}",
    "ui.cfd.areia.estudo.malha": "Mesh {i} of {n}: {celulas} cells",
    "ui.cfd.areia.estudo.pico": "{n} cells: {pico} mm/ton",
    "ui.cfd.areia.estudo.fazendo": "running now",
    "ui.cfd.areia.estudo.nenhum": "Not run yet. It generates and simulates two coarser meshes, in folders beside the one of "
                                    "this analysis; with the sand in a flow that changes in time, it simulates that flow on each.",
    "ui.cfd.areia.estudo.de_outras": "The study on disk belongs to other inputs or to another erosion. Run it again.",
    "ui.cfd.areia.estudo.parcial": "Unfinished study: {n} of {total} meshes. Running the study continues from where it stopped.",
    "ui.cfd.areia.estudo.roache": "Order of convergence {ordem}. The value the peak goes to is {extrapolado} mm/ton, and the uncertainty "
                                  "of the mesh of the analysis is {indice} %.",
    "ui.cfd.areia.estudo.dispersao": "The three peaks do not go to a single value: the difference between the highest and the lowest is "
                                     "{valor} % of the peak of the analysis.",
    "ui.cfd.areia.estudo.no_ruido": "The difference between the two finest meshes is of the size of their statistical errors: it cannot "
                                    "be told from chance.",
    # ---- the numbers ----
    "ui.cfd.disco.situacao_erosao": "Erosion on disk",
    "ui.cfd.sec.erosao": "Impact erosion",
    "ui.cfd.sec.ponto_erosao": "Erosion: point {n}",
    "ui.cfd.sec.estudo_particulas": "Erosion: number of particles",
    "ui.cfd.sec.estudo_malha": "Erosion: mesh study",
    "ui.cfd.areia.num.lancadas": "Particles released",
    "ui.cfd.areia.num.dentro": "Particles that did not leave",
    "ui.cfd.areia.num.impactos": "Impacts on the whole wall",
    "ui.cfd.areia.num.no_fundo": "Particles in excess at the bottom of the pipe over the top, at the inlet of the target [%]",
    "ui.cfd.areia.num.disco": "Diameter of the averaging disc [mm]",
    "ui.cfd.areia.num.media": "Average loss on the target wall",
    "ui.cfd.areia.num.empirico": "Loss by the empirical model, at the target",
    "ui.cfd.areia.num.celula_grao": "First cell at the wall / d50 [-]",
    "ui.cfd.areia.num.pico": "Erosion peak",
    "ui.cfd.areia.num.erro_pico": "Statistical error of the peak [%]",
    "ui.cfd.areia.num.com_particulas": "Peak with {n} particles",
    "ui.cfd.areia.num.pico_e_erro": "{pico} mm/ton, with an error of {erro} %",
    "ui.cfd.areia.num.perda": "Loss",
    "ui.cfd.areia.num.vezes": "CFD / empirical model [-]",
    "ui.cfd.areia.num.erro": "Statistical error [%]",
    "ui.cfd.areia.num.s": "Distance to the inlet, along the centreline [m]",
    "ui.cfd.areia.num.volta": "Angle around the pipe [°]",
    "ui.cfd.areia.num.lugar": "Place, {eixo} [m]",
    "ui.cfd.areia.num.choques": "Impacts in the disc",
    "ui.cfd.areia.num.angulo": "Mean angle of the impacts [°]",
    "ui.cfd.areia.num.velocidade": "Mean velocity of the impacts [m/s]",
    "ui.cfd.areia.num.primeiros": "Share of the erosion from first impacts [%]",
    "ui.cfd.areia.num.maior": "Share of the erosion from the particle that removed most [%]",
    "ui.cfd.areia.num.celulas": "cells",
    "ui.cfd.areia.num.h1": "first cell [µm]",
    "ui.cfd.areia.num.lugar_s": "distance from the peak to the inlet [m]",
    "ui.cfd.areia.num.ordem": "Order of convergence [-]",
    "ui.cfd.areia.num.extrapolado": "Value the peak goes to [mm/ton]",
    "ui.cfd.areia.num.indice": "Uncertainty of the mesh of the analysis [%]",
    "ui.cfd.areia.num.dispersao": "Difference between the highest and the lowest peak [%]",
    # ---- the steps ----
    "ui.cfd.passo.semear": "prepare the sand",
    "ui.cfd.passo.lancar": "release the particles",
    "ui.cfd.passo.medir_erosao": "measure the erosion",
    "ui.cfd.passo.caminhos": "compute the trajectories",
    # ---- the charts ----
    "ui.graf.tipo.cfd_erosao_ao_longo": "Erosion: along the pipe",
    "ui.graf.tipo.cfd_erosao_particulas": "Erosion: number of particles",
    "ui.graf.tipo.cfd_erosao_malha": "Erosion: mesh study",
    "ui.graf.cfd.sem_erosao": "This analysis has no erosion computed with the current inputs. It is computed on the Erosion page of its "
                              "window.",
    "ui.graf.cfd.sem_estudo_malha": "This analysis has no mesh study with the current inputs. It is run on the Erosion page of its window.",
    "ui.graf.cfd.erosao_eixo": "Loss [mm/ton]",
    "ui.graf.cfd.erosao_maior": "Highest around the pipe",
    "ui.graf.cfd.erosao_media": "Average around the pipe",
    "ui.graf.cfd.erosao_empirica": "Empirical model, at the target",
    "ui.graf.cfd.erosao_empirica_longe": "Empirical model, at the target: {valor} mm/ton, above this chart",
    "ui.graf.cfd.erosao_ao_longo_texto": "Both lines use values averaged over the {d} D disc. The light band is the target, and the numbers "
                                         "are the points of highest erosion.",
    "ui.graf.cfd.erosao_na_cega": "In the blind leg, outside the chart: {pontos}.",
    "ui.graf.cfd.erosao_pico": "Peak: {pico} mm/ton, {s} m from the inlet. Empirical model: {empirico} mm/ton. The peak is {vezes} times "
                               "it.",
    "ui.graf.cfd.erosao_pico_so": "Peak: {pico} mm/ton, {s} m from the inlet.",
    "ui.graf.cfd.erosao_n": "Particles",
    "ui.graf.cfd.erosao_particulas_texto": "The peak with each fraction of the particles. The bars are one standard deviation; the light "
                                           "band, the limit of {erro} % around the last one.",
    "ui.graf.cfd.erosao_particulas_linha": "{n} particles: {pico} mm/ton, with an error of {erro} %",
    "ui.graf.cfd.erosao_passo": "Cell size, against the one of the mesh of the analysis [-]",
    "ui.graf.cfd.erosao_pico_malha": "Peak, with its statistical error",
    "ui.graf.cfd.erosao_indice": "Uncertainty of the mesh of the analysis",
    "ui.graf.cfd.erosao_extrapolado": "Value the peak goes to",
    "ui.graf.cfd.erosao_malha_texto": "The peak on each mesh. 1 is the mesh of this analysis.",
    "ui.graf.cfd.erosao_malha_linha": "{n} cells, first one of {h1} µm: {pico} mm/ton, with an error of {erro} %",
    # ---- the drawings ----
    "ui.des.cfd.mapa_erosao": "Erosion: wall map in 3D",
    "ui.des.cfd.caminhos": "Erosion: particle trajectories in 3D",
    "ui.des.titulo_cfd.mapa_erosao": "Erosion on the wall in 3D. Target: {alvo}",
    "ui.des.titulo_cfd.caminhos": "Particle trajectories in 3D. Target: {alvo}",
    "des.cfd.ponto_erosao": "Point {n}",
    "des.leg.cfd.erosao": "Loss per tonne of sand",
    "des.leg.cfd.erosao_minima": "Lowest loss in the drawing",
    "des.leg.cfd.erosao_maxima": "Highest loss in the drawing",
    "des.leg.cfd.velocidade_areia": "Velocity of the particles",
    "des.leg.cfd.velocidade_areia_minima": "Lowest velocity in the drawing",
    "des.leg.cfd.velocidade_areia_maxima": "Highest velocity in the drawing",
    "des3d.nota.cfd_mapa": "The value of each wall face is the average loss over a disc of {d} D around it.",
    "des3d.nota.cfd_mapa_pontos": "The numbered points are the ones of highest erosion, the same as on the Results tab.",
    "des3d.nota.cfd_caminhos": "The paths of {n} particles. The wall on the side of the viewer is not shown.",
    # ---- the warnings ----
    "aviso.cfd.areia_escoamento": "The flow in which the particles travelled did not converge: the erosion is worth as much as it is. "
                                  "Continue the flow simulation and compute the erosion again.",
    "aviso.cfd.areia_dentro": "{n} particles ({parte} %) had not left the pipe at the end of the calculation. The impacts they would make "
                              "are not in the erosion.",
    "aviso.cfd.areia_nao_assentou": "The erosion peak did not settle: with {n} particles, its statistical error is {erro} %, and the "
                                    "limit is {maximo} %; or half of the particles still give another peak. Continue the calculation.",
    "aviso.cfd.restituicao": "The restitutions are {normal} perpendicular to the wall and {paralela} along it. The calculation reference "
                             "recommends {de} to {ate} and {referencia}.",
    "aviso.cfd.areia_no_fundo": "{parte} % of the particles reach the target along the bottom of the pipe, at {v} m/s, with the fluid at "
                                "{u} m/s. What they wear away there depends on how much the rebound lifts them from the wall, and sand that "
                                "only scrapes does not count in the erosion: the calculation can give several times less than a test. "
                                "Compare it with that of the empirical model, with another rebound model and with the roughness of your wall.",
    "aviso.cfd.ricochetes": "{parte} % of the erosion of the peak comes from particles that had already hit the target. There the rebound "
                            "weighs as much as the material: from one model to another the peak can change by a factor of two or more. "
                            "Check how much it changes with another rebound model.",
    "aviso.cfd.janela_curta": "The peak changes by about {erro} % with the stretch of the flow in time in which the particles travel, more than the {maximo} % "
                              "asked for. More particles do not change this: make the window longer, on the In time page, continue the simulation and "
                              "calculate the erosion again.",
    "aviso.cfd.pico_fora": "The point of highest erosion is off the target, {s} m from the inlet, where the mesh is coarser. Make an "
                           "analysis with the target at that place.",
    "aviso.cfd.areia_carga": "The sand weighs {parte} % of the fluid. With this load the grains also hit one another, and the calculation "
                             "does not include that: its peak tends to come out higher than the real one.",
    "aviso.cfd.sem_estudo_malha": "The mesh study is missing. Without it, it is not known how much the erosion depends on the mesh, and "
                                  "the calculation reference calls it indispensable.",
    "aviso.cfd.estudo_malha_parcial": "The mesh study is unfinished, with {n} of the three mesh(es).",
    "aviso.cfd.estudo_malha_nao_inteiro": "In the mesh study, the flow did not converge or the peak did not settle on mesh(es) {malhas}, "
                                          "counted from the finest: the comparison is worth less.",
    "aviso.cfd.malha_nao_converge": "The mesh study does not show the peak going to a value: the difference between the meshes is "
                                    "{dispersao} %. Refine the mesh and repeat it, or take that difference as the uncertainty.",
    # ---- the errors ----
    "erro.cfd.razoes_um": "The two ratios of the mesh study are 1, and the three meshes would be the same. Increase at least one.",
    "erro.cfd.sem_escoamento": "This analysis has no flow computed with the current inputs. Simulate it first, on the Simulate page.",
    "erro.cfd.grao_grande": "The grain is too large for this pipe: its radius ({raio} µm) exceeds the distance between the wall and the core of "
                            "the mesh ({altura} µm). The particle calculation assumes a small grain.",
    "erro.cfd.sem_erosao": "This analysis has no erosion computed with the current inputs. Compute it first.",
    "erro.cfd.estudo_sem_erosao": "On one of the meshes of the study the particles removed no wall, and there is no peak to compare.",
    "erro.cfd.graos_nao_abre": "The particle calculation did not open: {motivo}",
    "erro.cfd.graos": "The particle calculation stopped with code {codigo}. The whole text is in {log}, and it ends like this:\n{final}",
    # ---- the Messages panel ----
    "ui.log.cfd.erodindo": "Erosion of {nome}: started releasing {n} particles per round, up to {rodadas} round(s), in {processos} "
                           "process(es), in {pasta}.",
    "ui.log.cfd.erodido": "Erosion of {nome}: {fim}. Peak: {pico} mm/ton, with an error of {erro} %, {s} m from the inlet.",
    "ui.log.cfd.erodido_sem": "Erosion of {nome}: {fim}. The particles removed no wall.",
    "ui.log.cfd.erosao_falhou": "Erosion of {nome}: the calculation failed. {motivo}",
    "ui.log.cfd.erosao_parada": "Erosion of {nome}: the calculation stopped before the first round ended.",
    "ui.log.cfd.estudando": "Mesh study of {nome}: started, with {n} meshes. The coarser ones go to folders beside the one of the "
                            "analysis, in {pasta}.",
    "ui.log.cfd.estudado": "Mesh study of {nome}: {picos}.",
    "ui.log.cfd.estudo_alongou": "Mesh study of {nome}: on a coarser mesh, {refluxo} % of the flow rate came back through the outlet, and "
                                 "its downstream length is now {l} D.",
    "ui.log.cfd.estudo_falhou": "Mesh study of {nome}: failed. {motivo}",
    "ui.log.cfd.estudo_parado": "Mesh study of {nome}: stopped. The meshes that have finished are kept.",
    "ui.log.cfd.relatorio": "Report of {nome} saved to {arquivo}.",
    "ui.log.cfd.relatorio_falhou": "Report of {nome}: {arquivo} could not be saved. {motivo}",
    # ---- the report ----
    "ui.rel.titulo_salvar": "Save the erosion report",
    "ui.rel.filtro": "PDF (*.pdf);;HTML page (*.html)",
    "ui.rel.extensao": "The report is saved as .pdf or .html, not as {extensao}.",
    "ui.rel.titulo": "Sand impact erosion: CFD report",
    "ui.rel.projeto": "Project",
    "ui.rel.analise": "Analysis",
    "ui.rel.data": "Report made on",
    "ui.rel.modelo": "Version of the calculation model",
    "ui.rel.solver": "Solver of the flow",
    "ui.rel.numeros": "Numbers",
    "ui.rel.casas": "with {n} decimal places; the program keeps the full value",
    "ui.rel.casas_todas": "with all the decimal places",
    "ui.rel.erosao": "Result",
    "ui.rel.avisos": "Warnings",
    "ui.rel.figuras": "Drawings and charts",
    "ui.rel.fig.mapa": "Erosion map on the wall",
    "ui.rel.fig.caminhos": "Particle trajectories",
    "ui.rel.sem_3d": "Not in this report: this screen has no OpenGL.",
    "ui.rel.limites": "What this calculation does not include",
    "ui.rel.limite.geometria": "The wall does not change shape as it wears. A large loss changes the flow and the impacts, and the rate "
                               "no longer holds.",
    "ui.rel.limite.particulas": "The grains do not break or wear, and their shape only enters through the drag of a sphere and the "
                                "erosion model.",
    "ui.rel.limite.fluido": "The sand is dilute: it does not change the flow, and one grain does not hit another. The fluid is a single "
                            "one, the mixture of the base analysis. With gas and liquid separated in the pipe, the sand takes another path.",
    "ui.rel.limite.permanente": "The flow is the steady one: where it oscillates by itself, the calculation does not follow the oscillation.",
    "ui.rel.limite.rebote": "The rebound is that of the model in the inputs: the one measured with sand on a metal plate, or two "
                            "restitutions that are the same at every impact. When the sand hits the wall many times before the point of "
                            "highest erosion, the peak depends strongly on it. Sand that slides along the wall without hopping wears "
                            "nothing away in this calculation. In a liquid, the film between the grain and the wall cushions the impact, "
                            "and the calculation does not include it.",
    "ui.rel.limite.modelo": "The loss of each impact comes from the same formula and the same material as the base analysis, and has "
                            "their ranges.",
    "ui.rel.limite.incerteza": "The statistical error and the uncertainty of the mesh do not include the errors of the turbulence, "
                               "rebound and erosion models. Compare with a test whenever there is a similar one.",
    "ui.rel.entradas": "Inputs",
    "ui.rel.malha": "Mesh",
    "ui.rel.escoamento": "Flow",
}
