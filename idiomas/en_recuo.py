"""Textos em inglês da parede que recua com a erosão do CFD. As mesmas chaves e os mesmos campos de pt_recuo.py."""

TEXTOS: dict[str, str] = {
    # ---- a página Receding wall ----
    "ui.cfd.passo.recuar_parede": "recede the wall and move the mesh",
    # ---- os desenhos ----
    "des.cfd.mais_fundo": "Deepest",
    "des.cfd.fundo_ali": "{valor} mm",
    "des.leg.cfd.profundidade": "Depth",
    "des.leg.cfd.profundidade_minima": "Smallest depth in all the stages",
    "des.leg.cfd.profundidade_maxima": "Greatest depth in all the stages",
    "des.leg.cfd.recuo_tempo": "Time",
    "des.leg.cfd.recuo_ali": "Depth at the place that ends deepest",
    "des.leg.cfd.recuo_maior": "Greatest depth of the wall",
    "des.leg.cfd.recuo_espessura": "Wall thickness",
    "des3d.nota.cfd_recuo": "The wall has its worn shape, to the scale of the drawing. The colour is the depth the calculation gives each place, with the same "
                            "scale in all the stages; on a mesh too coarse for the pit, the shape shows a little less than that. The dot marks the place "
                            "that ends deepest.",
    "des.nota.cfd_recuo_ao_longo": "The section passes through the place that ends deepest, in the plane of the flow and of the normal to the wall. The fluid is below "
                                   "and moves to the right.",
    "des.nota.cfd_recuo_atraves": "The section passes through the place that ends deepest, across the flow, seen from upstream. The fluid is below.",
    "des.nota.cfd_recuo_de_frente": "The section passes through the place that ends deepest, which faces the flow. The fluid is below.",
    "des.nota.cfd_recuo_onde": "The black line is the design wall, and the red one the worn wall, to the same scale in both directions.",
    "des.nota.cfd_recuo_de_fora": "The thin line on the other side of the metal is the outer face of the pipe, with the thickness given.",
    # ---- os avisos ----
    "aviso.cfd.recuo_uma_etapa": "The receding wall computation has a single stage: it wears the wall at the rate of the design shape and does not say whether the "
                                 "cavity changes that rate. Ask for more stages.",
    "aviso.cfd.recuo_etapas": "The rate changes a lot from one stage to the next: with shorter stages, the final depth would change by about {erro} %, more than the "
                              "{maximo} % the program accepts without a warning. Ask for more stages or for a smaller recession in each one.",
    "aviso.cfd.recuo_nao_convergiu": "The flow did not converge in stage(s) {etapas} of the receding wall: from there on, the cavity is worth as much as the flow is.",
    "aviso.cfd.recuo_nao_assentou": "The erosion peak did not settle in stage(s) {etapas} of the receding wall: from there on, the cavity carries more of the chance "
                                    "of the particles. Raise the maximum number of rounds, on the Sand page.",
    "aviso.cfd.recuo_cova_rasa": "The mesh is coarse for the cavity: it shows only {parte} % of the greatest depth, and the other stages computed the flow in a "
                                  "cavity shallower than the computed one. Reduce the size of the target cells, on the Mesh page.",
    # ---- os erros ----
    "erro.cfd.parede_dobrada": "The worn wall folds over itself: the cavity is narrower than the mesh can follow. Reduce the size of the target cells or the recession "
                               "of each stage.",
    "erro.cfd.recuo_sem_areia": "The base analysis has no sand rate, and without it the wall never recedes. Give the sand in the erosion analysis.",
    "erro.cfd.recuo_sem_erosao": "The first stage of the receding wall is the erosion of this analysis with the current inputs, and it is not computed, or the "
                                 "particles took off no wall. Compute it first, on the Erosion page.",
}
