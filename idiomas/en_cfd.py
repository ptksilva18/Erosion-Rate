"""Textos em inglês da preparação do CFD (core/cfd/, gui/dialogs/cfd.py). As mesmas chaves e os mesmos campos de
pt_cfd.py e es_cfd.py; idiomas/__init__.py junta esta tabela à de en.py."""

TEXTOS: dict[str, str] = {
    # ---- o menu, o tipo e a janela ----
    "ui.acao.cfd": "New CFD setup analysis…",
    "ui.analise.tipo.cfd": "CFD setup",
    "ui.cfd.titulo": "CFD setup: hot spot and cut geometry",
    "ui.cfd.aba.alvo": "Hot spot",
    "ui.cfd.aba.comprimentos": "Lengths",
    "ui.cfd.grupo.base": "Base",
    "ui.cfd.base": "Base analysis:",
    "ui.cfd.nota_base": "The hot spots, the geometry, the flow and the sand come from the base analysis: a route, a riser or "
                        "the erosion analysis of one component (except the choke gallery). Calculate also calculates the "
                        "base, if it is not calculated yet.",
    "ui.cfd.sem_base": "The project has no analysis that can be the base yet: create one in Tools → New erosion analysis… and, "
                       "for the whole line, a route or riser analysis on top of it.",
    "ui.cfd.grupo.alvo": "Hot spot to simulate",
    "ui.cfd.alvo": "Hot spot:",
    "ui.cfd.alvo_automatico": "The first of the list (automatic)",
    "ui.cfd.alvo_ausente": "{nome} (no longer in the base)",
    "ui.cfd.lista.sem_conta": "The list of hot spots comes from the calculation of the base: Calculate fills it.",
    "ui.cfd.lista.ordem": "{n} hot spot(s), from the largest loss to the smallest.",
    "ui.cfd.lista.ordem_raio": "{n} hot spot(s), from the smallest bend radius of the profile to the largest: with the design "
                               "MBR, the calculated loss is the same along the whole line.",
    "ui.cfd.lista.cortada": "The first {n} of {total} are shown here; the Results tab has all of them.",
    "ui.cfd.lugar.ponto": "Profile point {n}",
    "ui.cfd.raio": "Bend radius",
    "ui.cfd.deflexao": "Bend deflection:",
    "ui.cfd.sentido": "Flow direction:",
    "ui.cfd.sentido.subindo": "Upwards (from the bottom to the top)",
    "ui.cfd.sentido.descendo": "Downwards (from the top to the bottom)",
    "ui.cfd.perna_cega": "Blind leg of the tee, beyond the branch:",
    "ui.cfd.h_cordao": "Weld bead height:",
    "ui.cfd.alfa_cordao": "Weld bead angle:",
    "ui.cfd.cordao.da_base": "that of the erosion analysis",
    "ui.cfd.nota_cordao": "The bead goes all the way round the inside of the pipe. It rises from the wall at this angle, has this "
                          "height in the middle, and its profile is an arc of a circle. Without \"given\" ticked, the dimensions are "
                          "those of the erosion analysis: the calculation of the flow-facing side uses only the angle, and that of "
                          "the downstream side only the height, so check the other one. With zero height, the wall is that of the "
                          "pipe.",
    # ---- os comprimentos ----
    "ui.cfd.grupo.montante": "Upstream of the target",
    "ui.cfd.l_reciclo": "Recycling distance:",
    "ui.cfd.n_tempos": "Time constants, N:",
    "ui.cfd.l_montante": "Upstream length:",
    "ui.cfd.nota_montante": "Without \"given\" ticked, the upstream length is the larger of two: the recycling distance plus a "
                            "gap of 2 diameters, and the distance the sand, released at rest, needs to catch up with the flow, "
                            "until the velocity difference falls to e^(−N) of its initial value. Recycling: the inlet copies the "
                            "flow from a plane at that distance from it, until the flow stops changing. The gap keeps the plane "
                            "away from the first component, which already disturbs the flow before it.",
    "ui.cfd.grupo.jusante": "Downstream of the target",
    "ui.cfd.l_jusante": "Downstream length:",
    "ui.cfd.nota_jusante": "Without \"given\" ticked, it is 10 diameters. This is a starting point: after the simulation, check "
                           "that there is no backflow at the outlet.",
    "ui.cfd.grupo.regiao": "Target region",
    "ui.cfd.l_alvo": "Target length:",
    "ui.cfd.nota_regiao": "Used only for a straight run and for a riser point, which have no length of their own. Without "
                          "\"given\" ticked: 10 diameters in a straight run and, at a riser point, the arc under the longest "
                          "straight line that fits inside the pipe. The target of a weld is the bead and 1 diameter of pipe after "
                          "it, without entering the next component.",
    "ui.cfd.automatico": "automatic",
    # ---- o resultado ----
    "ui.cfd.res.alvo": "Target",
    "ui.cfd.res.motivo": "Why this point",
    "ui.cfd.res.parede": "Expected impact",
    "ui.cfd.res.montante": "Upstream length [m]",
    "ui.cfd.res.l_alvo": "Target length [m]",
    "ui.cfd.res.jusante": "Downstream length [m]",
    "ui.cfd.res.total": "Total length [m]",
    "ui.cfd.motivo.maior_perda": "The largest loss of the base",
    "ui.cfd.motivo.perda": "Chosen: not the largest loss",
    "ui.cfd.motivo.menor_raio": "The smallest bend radius of the profile",
    "ui.cfd.motivo.raio": "Chosen: not the smallest radius",
    "ui.cfd.motivo.isolado": "The only component of the base",
    "ui.cfd.parede.extradorso": "Outer wall of the bend",
    "ui.cfd.parede.carcaca": "Carcass, on the outer side of the curve",
    "ui.cfd.parede.fundo_cego": "Blind end of the tee",
    "ui.cfd.parede.cone": "Reducer cone, all around",
    "ui.cfd.parede.em_volta": "Pipe wall, all around",
    "ui.cfd.parede.face_solda": "Weld face towards the flow",
    "ui.cfd.parede.jusante_solda": "Pipe wall just after the weld",
    "ui.cfd.parede.face_sonda": "Probe face towards the flow",
    "ui.cfd.sec.alvo": "Target and cut geometry",
    "ui.cfd.sec.registro": "Hot spots, in order",
    "ui.cfd.sec.comprimentos": "Lengths",
    "ui.cfd.sec.pecas": "Pieces of the cut geometry: length [m]",
    "ui.cfd.sec.conferencia": "Check",
    "ui.cfd.comp.reciclo": "Recycling distance [m]",
    "ui.cfd.comp.folga": "Gap between the copied plane and the first component [m]",
    "ui.cfd.comp.particula": "Distance for the sand to catch up with the flow [m]",
    "ui.cfd.comp.minimo": "Upstream minimum: recycling with the gap, or the sand, the larger [m]",
    "ui.cfd.comp.pedido_montante": "Upstream length given [m]",
    "ui.cfd.comp.piso": "Downstream minimum [m]",
    "ui.cfd.comp.pedido_jusante": "Downstream length given [m]",
    "ui.cfd.comp.desenvolvimento": "Entrance length without recycling, for comparison only [m]",
    "ui.cfd.comp.fora": "From the inlet to the nearest component left out: {componente}, node {n} [m]",
    "ui.cfd.peca.tubo": "Straight pipe",
    "ui.cfd.peca.curva": "Bend",
    "ui.cfd.peca.reducao": "Reducer",
    "ui.cfd.peca.riser": "Riser",
    "ui.cfd.peca.extensao": "Added straight pipe",
    "ui.cfd.peca.diametros": "(from {d0} to {d1} m)",
    "ui.cfd.peca.raio": "(radius {r} m)",
    "ui.cfd.peca.menor_raio": "(smallest radius {r} m)",
    "ui.cfd.conf.raio_conta": "Bend radius of the calculation [m]",
    "ui.cfd.conf.menor_raio": "Smallest centre line radius in the target [m]",
    "ui.cfd.conf.fundo": "From the crossing of the tee axes to the end of the blind leg [m]",
    "ui.cfd.conf.fundo_no": "Node {n}: from the crossing of the tee axes to the end of the blind leg [m]",
    "ui.cfd.conf.h_cordao": "Weld bead height [m]",
    "ui.cfd.conf.alfa_cordao": "Weld bead angle [°]",
    "ui.cfd.conf.largura_cordao": "Weld bead width, along the pipe [m]",
    "ui.cfd.conf.lugar":"Expected place of the impact, {eixo} [m]",
    "ui.cfd.conf.u": "Flow velocity [m/s]",
    "ui.cfd.conf.re_d": "Reynolds number of the pipe [-]",
    "ui.cfd.conf.re_p": "Reynolds number of a grain released at rest [-]",
    "ui.cfd.conf.tau": "Stokes time constant of the grain [s]",
    "ui.cfd.conf.tempo": "Time for the sand to catch up with the flow [s]",
    # ---- os desenhos ----
    "ui.des.cfd.registro": "Hot spots",
    "ui.des.cfd.corte": "Cut geometry",
    "ui.des.cfd.vista3d": "3D view",
    "ui.des.cfd.sem_conta": "Calculate this analysis to see the hot spots and the cut geometry: Edit inputs…, then Calculate.",
    "ui.des.titulo_cfd_registro": "Hot spots. Target: {alvo}",
    "ui.des.titulo_cfd_corte": "Cut geometry. Target: {alvo}",
    "ui.des.titulo_cfd_3d": "Cut geometry in 3D. Target: {alvo}",
    "des.cfd.ponto": "#{n}",
    "des.cfd.alvo": "#{n} (target)",
    "des.cfd.alvo_componente": "#{n} (target): {componente}",
    "des.cfd.alvo_componente_no": "#{n} (target): {componente}, node {no}",
    "des.cfd.componente": "{componente}",
    "des.cfd.componente_no": "{componente} (node {n})",
    "des.cfd.entrada": "inlet",
    "des.cfd.saida": "outlet",
    "des.cota.cfd.montante": "upstream",
    "des.cota.cfd.alvo": "target",
    "des.cota.cfd.jusante": "downstream",
    "des.leg.cfd.montante": "Length upstream of the target",
    "des.leg.cfd.alvo": "Target length",
    "des.leg.cfd.jusante": "Length downstream of the target",
    "des.leg.cfd.total": "Total length of the centre line",
    "des.leg.cfd.raio_conta": "Bend radius of the calculation",
    "des.leg.cfd.menor_raio": "Smallest centre line radius in the target",
    "des.leg.cfd.perna": "Blind leg of the tee, beyond the branch",
    "des.leg.cfd.h_cordao": "Weld bead height",
    "des.leg.cfd.alfa_cordao": "Weld bead angle",
    "des.nota.cfd_faixa": "The wide band is the piece that is cut, with the straight pipe added where the line ends before it.",
    "des.nota.cfd_clique": "Click a number to make it the target: the analysis is calculated again. Where the numbers do not "
                           "fit, only some of the points have one; the whole list is in Edit inputs….",
    "des.nota.cfd_cores": "Colour: annual loss of each hot spot, from the lowest (blue) to the highest (red) of this base.",
    "des.nota.cfd_sem_cor": "No colour: the base has no annual loss, and the order is that of the relative loss.",
    "des.nota.cfd_sem_cor_mbr": "No colour: with the design MBR the loss is the same along the whole line, and the order is that "
                                "of the bend radius of the profile.",
    "des.nota.cfd_plano": "True scale, in the plane of the centre line. Lines across the pipe: dotted, the ends of the target; "
                          "dashed blue, the plane from which the inlet copies the flow.",
    "des.nota.cfd_isometrico": "The centre line does not fit in one plane: isometric projection, without the walls. The 3D view "
                               "shows the pipe.",
    "des.nota.cfd_cotas": "The dimensions are lengths along the centre line: in a curve, longer than the distance between the "
                          "two ends.",
    "des.nota.cfd_sem_medida": "The probe appears only as a mark, without its shape.",
    "des3d.nota.cfd_cordao": "The weld bead is inside the pipe: the ring outside shows its place and its width.",
    "des3d.nota.cfd_marcas": "The probe and a weld without a bead appear as a ring of schematic size.",
    # ---- os avisos ----
    "aviso.cfd.montante_curto": "The upstream length given ({valor} m) is below the minimum ({minimo} m): the flow or the sand "
                                "may reach the target before they are settled.",
    "aviso.cfd.jusante_curto": "The downstream length given ({valor} m) is below the minimum ({minimo} m): the outlet may "
                               "disturb the flow in the target.",
    "aviso.cfd.re_baixo": "The Reynolds number of the pipe ({valor}) is below {minimo}: the flow is not fully turbulent, and the "
                          "entrance length used for comparison does not apply.",
    "aviso.cfd.montante_alongado": "The cut is {mais} m longer upstream: no component can be cut in the middle, and the "
                                   "recycling needs {reto} m of straight pipe at the inlet, with no component.",
    "aviso.cfd.jusante_alongado": "The cut is {mais} m longer downstream: no component can be cut in the middle, and the last "
                                  "one needs the whole downstream length after it.",
    "aviso.cfd.isolado": "The base is a single component: what comes before and after it in the line is not known. The cut uses "
                         "straight pipe on both sides.",
    "aviso.cfd.extensao_montante": "The line starts after the inlet of the cut: {valor} m of straight pipe were added before it.",
    "aviso.cfd.extensao_jusante": "The line ends before the outlet of the cut: {valor} m of straight pipe were added after it.",
    "aviso.cfd.reto_entrada": "The riser is curved: {valor} m of straight pipe, tangent to it, were added at the inlet for the "
                              "recycling.",
    "aviso.cfd.fora_perto": "{componente} (node {n}) was left out, {distancia} m before the inlet, closer than the entrance "
                            "length of a turbulent flow ({l_h} m). The inlet gives the flow of a long straight pipe, without the "
                            "disturbance of that component. With {traz} D upstream, it enters the cut.",
    "aviso.cfd.alem_da_curva": "The impact angle of the model ({alfa}°) is larger than the deflection of the bend: a particle "
                               "that goes straight passes the bend and hits the pipe after it. The place of the impact was put "
                               "at the end of the bend.",
    "aviso.cfd.raio_do_perfil": "The base calculation uses the design MBR ({mbr} m) for the whole line; the cut geometry follows "
                                "the curve of the profile, with a radius of {r} m at the target.",
    # ---- os erros ----
    "erro.cfd.base_tipo": "The base must be a route, riser or erosion analysis of the project.",
    "erro.cfd.base_choke": "The choke gallery cannot be the base: the analysis does not have the dimensions of the cage.",
    "erro.cfd.alvo_sumiu": "The chosen hot spot ({componente}, position {n}) is no longer in the base: choose another one.",
    "erro.cfd.nao_cabe": "The components of nodes {de} and {ate} do not fit in the run between them: {falta} m are missing.",
    "erro.cfd.cordao_alto": "A weld bead of {h} mm closes the pipe (D = {d} m): the height must be less than half of D.",
    "erro.cfd.raio_furo": "The bend radius of the centre line ({r} m) is not larger than half of the inner diameter (D = {d} m): "
                          "no pipe has that shape.",
    "erro.cfd.reducao_brusca": "The reducer with an angle of {alfa}° has no length: the cut geometry needs a cone, with an angle "
                               "below 90°.",
    "erro.cfd.riser_volta": "The riser profile folds back on itself at point {ponto}: no curve passes through it.",
}
