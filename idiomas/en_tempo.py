"""English texts of the CFD flow in time (core/cfd/caso_tempo.py, execucao/simular_tempo.py, gui/dialogs/cfd_tempo.py, gui/tipos/tempo_cfd.py,
gui/graficos/tempo_cfd.py, gui/desenhos/vista_instantes.py). The same keys and the same fields as pt_tempo.py and es_tempo.py; idiomas/__init__.py
joins this table to that of en.py."""

TEXTOS: dict[str, str] = {
    # ---- a página No tempo ----
    "ui.cfd.aba.tempo": "In time",
    "ui.cfd.tempo.grupo.entradas": "Flow in time",
    "ui.cfd.tempo.ligado": "Flow that carries the sand:",
    "ui.cfd.tempo.ligado_marca": "changes in time",
    "ui.cfd.tempo.nota_ligado": "Unchecked, the sand travels in the steady flow of the Simulate page. Checked, the program goes on from that steady flow, "
                                "now in time, and the sand travels in the flow that changes. Use it when the flow oscillates by itself, as in a tee "
                                "with a short blind leg: there the steady flow represents no instant, nor the average of them.",
    "ui.cfd.tempo.courant": "Largest Courant number:",
    "ui.cfd.tempo.voltas": "Loops in each step:",
    "ui.cfd.tempo.descarte": "Start that never counts:",
    "ui.cfd.tempo.janela": "Window in which the sand travels:",
    "ui.cfd.tempo.quadro": "Save the flow every:",
    "ui.cfd.tempo.erro_pct": "Error of the averages, up to:",
    "ui.cfd.tempo.duracao": "Advance, at most:",
    "ui.cfd.tempo.nota_entradas": "Time is measured in D/U: what the fluid takes to travel one pipe diameter. The simulation ends when the average of the "
                                  "pressure drop and that of the stress on the target are known within the error asked for and, after the start, a "
                                  "whole window has passed. The Courant number is how many cells the fluid crosses in one step, where it crosses the "
                                  "most: a smaller one follows fast changes better, and takes longer. With a single loop, ask for one close to 1. The start "
                                  "that never counts gives time to an oscillation that is born by itself: until it grows, the flow stays almost still, and "
                                  "the averages seem to be known already.",
    "ui.cfd.tempo.tamanho": "In this analysis, D/U is {du} s, and the fluid takes {passagem} D/U to go through the geometry. The window has "
                            "{n} saved instants. While the simulation runs, it takes up to about {gb} GB "
                            "on disk, and the sand, while it travels, about {areia} GB more.",
    "ui.cfd.tempo.grupo.simulacao": "Simulation in time of this analysis",
    "ui.cfd.tempo.sem_conta": "Calculate the analysis to see where its flow in time stands. Simulate also calculates it.",
    "ui.cfd.tempo.desligado": "the sand of this analysis travels in the steady flow",
    "ui.cfd.tempo.sem_permanente": "First simulate the steady flow, on the Simulate page: the simulation in time starts from it, also when it does not "
                                   "converge.",
    "ui.cfd.tempo.nao_simulado": "not simulated in time yet",
    "ui.cfd.tempo.simulando": "being simulated in time now",
    "ui.cfd.tempo.de_outras": "simulated in time until {quando} with other inputs or from another steady flow ({solver}): simulate it again",
    "ui.cfd.tempo.fim.assentou": "the averages settled at {tempo} D/U, on {quando} ({solver})",
    "ui.cfd.tempo.fim.esgotou": "the averages did not settle: it reached the maximum, at {tempo} D/U, on {quando} ({solver}). Continue starts from there",
    "ui.cfd.tempo.fim.parou": "the averages did not settle: it was stopped at {tempo} D/U, on {quando} ({solver}). Continue starts from there",
    "ui.cfd.tempo.fim.interrompido": "interrupted in the middle of a simulation started on {quando} ({solver}). Continue starts from the last saved instant "
                                     "that can be used",
    "ui.cfd.tempo.andamento": "{agora} of at most {ultimo} D/U",
    "ui.cfd.tempo.andamento_tempo": "{agora} of at most {ultimo} D/U, {segundos} s for each D/U, at most {falta} more",
    "ui.cfd.tempo.medias": "Error of the average: {pressao} % in the pressure drop and {tensao} % in the stress on the target, for at most {maximo} %. The "
                           "start, up to {comeco} D/U, does not count.",
    "ui.cfd.tempo.nota": "The simulation runs in the background, like that of the steady flow. The chart has the two monitors from the start; the light band "
                         "is the window in which the sand travels.",
    "ui.cfd.tempo.apagar_titulo": "Delete the flow in time",
    "ui.cfd.tempo.apagar_texto": "{nome} already has a flow in time on disk: {resumo}. This deletes it, and any erosion computed in it, "
                                 "with its receding wall. Continue?",
    "ui.cfd.tempo.semeando": "instant {k} of {n} of the flow ready for the sand",
    "ui.cfd.passo.preparar_tempo": "write the files of the flow in time",
    "ui.cfd.passo.dividir_tempo": "divide the flow among the processes",
    "ui.cfd.passo.resolver_tempo": "solve the flow in time",
    "ui.cfd.passo.juntar_tempo": "join the instants of the processes",
    "ui.cfd.passo.medir_tempo": "measure the averages",
    # ---- no disco ----
    "ui.cfd.sec.tempo": "Flow in time on disk",
    "ui.cfd.disco.situacao_tempo": "Flow in time",
    "ui.cfd.tempo.num.ate": "Time simulated [D/U]",
    "ui.cfd.tempo.num.comeco": "Start that does not count in the averages [D/U]",
    "ui.cfd.tempo.num.janela": "Window in which the sand travels [D/U]",
    "ui.cfd.tempo.num.instantes": "Instants saved in the window",
    "ui.cfd.tempo.num.queda": "Pressure drop, from inlet to outlet, average in time [Pa]",
    "ui.cfd.tempo.num.tensao": "Mean shear stress on the target wall, average in time [Pa]",
    "ui.cfd.tempo.num.erro": "Error of that average [%]",
    "ui.cfd.tempo.num.desvio": "How much it oscillates about the average, one standard deviation [%]",
    "ui.cfd.tempo.num.na_janela": "How far the average of the window alone is from it [%]",
    "ui.cfd.tempo.num.refluxo": "Flow rate that comes back through the outlet, average in time [%]",
    "ui.cfd.tempo.num.desvio_p": "Pressure at the inlet, average in time, above the one asked for [%]",
    "ui.cfd.tempo.num.erro_janela": "Error of the peak, measured between the pieces of the window [%]",
    # ---- o gráfico ----
    "ui.graf.tipo.cfd_no_tempo": "Flow in time: monitors",
    "ui.graf.cfd.tempo": "Time [D/U]",
    "ui.graf.cfd.sem_tempo": "This analysis has no flow in time simulated with the current inputs. It is simulated on the In time page of its window.",
    "ui.graf.cfd.sem_passos": "The solver has not done any step yet.",
    "ui.graf.cfd.media_tempo": "average, with its error",
    "ui.graf.cfd.tempo_texto": "Time of {agora} D/U, which is {segundos} s. The light band is the window in which the sand travels.",
    "ui.graf.cfd.tempo_sem_media": "The averages appear when there are enough instants for them.",
    "ui.graf.cfd.tempo_comeco": "The averages count from {comeco} D/U on.",
    "ui.graf.cfd.tempo_linha": "{nome}: average of {media} Pa, with an error of {erro} %.",
    "ui.graf.cfd.tempo_arranque": "{nome}: off the scale, at the start (the first D/U), from {minimo} to {maximo} Pa.",
    # ---- a aba Model ----
    "ui.des.cfd.tempo_instante": "Flow in time: velocity at an instant",
    "ui.des.cfd.tempo_media": "Flow in time: average velocity",
    "ui.des.cfd.tempo_oscilacao": "Flow in time: how much the velocity oscillates",
    "ui.des.titulo_cfd.tempo_instante": "Velocity around the target at an instant, on the section through the axis. Target: {alvo}",
    "ui.des.titulo_cfd.tempo_media": "Average velocity in time around the target, on the section through the axis. Target: {alvo}",
    "ui.des.titulo_cfd.tempo_oscilacao": "How much the velocity oscillates around the target, on the section through the axis. Target: {alvo}",
    "ui.des.cfd.lendo": "Reading the instants of the flow in time: {k} of {n}…",
    "ui.des.cfd.instante": "Instant {k} of {n}: {tempo} D/U, {segundos} s",
    "ui.des.cfd.andar": "Play",
    "ui.des.cfd.parar": "Stop",
    "des.leg.cfd.velocidade_janela": "Velocity",
    "des.leg.cfd.velocidade_janela_minima": "Lowest velocity in all instants",
    "des.leg.cfd.velocidade_janela_maxima": "Highest velocity in all instants",
    "des.leg.cfd.velocidade_media": "Average velocity in time",
    "des.leg.cfd.velocidade_media_minima": "Lowest average velocity in the drawing",
    "des.leg.cfd.velocidade_media_maxima": "Highest average velocity in the drawing",
    "des.leg.cfd.oscilacao": "Oscillation of the velocity",
    "des.leg.cfd.oscilacao_minima": "Lowest oscillation in the drawing",
    "des.leg.cfd.oscilacao_maxima": "Highest oscillation in the drawing",
    "des.nota.cfd_tempo_instante": "The colour scale is the same in all instants: it goes from the lowest to the highest velocity of the window in which the "
                                   "sand travels.",
    "des.nota.cfd_tempo_media": "The average of the instants saved in the window in which the sand travels.",
    "des.nota.cfd_tempo_oscilacao": "The standard deviation of the velocity at each place, over the instants saved in the window in which the sand travels: "
                                    "where it is higher, the flow changes more. Only what the simulation shows changing counts; the turbulence that the "
                                    "model represents does not.",
    # ---- os avisos ----
    "aviso.cfd.tempo_comeco": "The start that never counts lasts {comeco} D/U, and the fluid takes {passagem} D/U to go through the geometry: when the averages "
                              "begin to count, there is still some of the starting flow near the outlet. Make this start longer, on the In time page.",
    "aviso.cfd.tempo_janela_curta": "The window in which the sand travels lasts {janela} D/U, and the fluid takes {passagem} D/U to go through the geometry. The slowest "
                                    "oscillations of the flow can last as long as that, and the erosion would be that of one moment, and not the average. Make the window "
                                    "longer, on the In time page: the starting value is {inicio} D/U.",
    "aviso.cfd.tempo_nao_assentou": "The averages of the flow in time did not settle: the error is {pressao} % in the pressure drop and {tensao} % in the "
                                    "stress on the target, for at most {maximo} %, or the start has not passed yet. Continue the simulation, on the In "
                                    "time page.",
    "aviso.cfd.tempo_janela": "The window in which the sand travels does not represent the flow well: in it, the average pressure drop is {pressao} % away from the "
                              "whole average, and the stress on the target, {tensao} %, more than the {maximo} % asked for. The flow alternates more slowly than "
                              "the window lasts. Make it longer, on the In time page, and continue the simulation.",
    "aviso.cfd.tempo_refluxo": "In time, the fluid comes back through the outlet: {parte} % of the flow rate, on average. The outlet is too close to what "
                               "disturbs the flow. Increase the downstream length, on the Lengths page.",
    "aviso.cfd.tempo_pressao": "In time, the average pressure at the inlet ended {desvio} % away from the one asked for, more than {maximo} %: "
                               "so did the density and the mass "
                               "flow rate. Continue the simulation with a longer duration.",
    "aviso.cfd.tempo_pressao_cortada": "In time, the simulation had to cut the pressure somewhere in the mesh, during {parte} % of the time that counts: there it left "
                                       "the range that the simulation accepts, and the flow and the erosion of those instants are not to be trusted. Lower the "
                                       "largest Courant number, on the In time page, and simulate again.",
    "aviso.cfd.tempo_energia": "In time, there is an instant and a place of the mesh where the fluid has {vezes} times the energy with which it came in, at {velocidade} "
                               "m/s. Without a pump, no fluid gains it: it is an error of the simulation, which appears when the step is too large for the thin "
                               "cells, and the erosion of the grains that go through that place is not to be trusted. Lower the largest Courant number, on the In "
                               "time page, and simulate again.",
    "aviso.cfd.tempo_courant": "The largest Courant number is {courant}, and the fluid compresses: above {maximo}, the pressure may leave the range that the "
                               "simulation accepts at some places, and the simulation may diverge after a long calculation. Lower it, on the In time page.",
    "erro.cfd.tempo_janela": "The window in which the sand travels ({janela} D/U) has to be between two saved instants ({minimo} D/U) and the most the simulation "
                             "advances ({maximo} D/U).",
    "erro.cfd.tempo_nao_cabe": "The start that never counts ({descarte} D/U) and the window in which the sand travels ({janela} D/U) together are longer than the most "
                               "the simulation advances ({duracao} D/U).",
    "erro.cfd.sem_espaco": "The disk of {pasta} has {livre} GB free, and this job needs about {precisa} GB while it runs. Free some space, choose another folder "
                           "for the cases or, on the In time page, ask for a shorter window or save the flow at longer intervals.",
    # ---- o relatório ----
    "ui.rel.limite.no_tempo": "The sand travels in the recorded stretch of the flow in time and, when it ends, goes back to its beginning: what "
                              "changes more slowly than the length of that stretch is not included. The turbulence that the model represents "
                              "comes in through its intensity, as in the steady flow.",
    # ---- o painel Mensagens ----
    "ui.log.cfd.tempo_simulando": "Flow in time of {nome}: the simulation of {n} cells in {processos} process(es) started, in {pasta}.",
    "ui.log.cfd.tempo_simulado": "Flow in time of {nome}: {fim}. Folder: {pasta}.",
    "ui.log.cfd.tempo_falhou": "Flow in time of {nome}: the simulation failed. {motivo}",
    "ui.log.cfd.tempo_parado": "Flow in time of {nome}: the simulation stopped before there were enough instants for the averages.",
}
