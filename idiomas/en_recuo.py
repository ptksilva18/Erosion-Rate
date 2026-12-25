"""Textos em inglês da parede que recua com a erosão do CFD. As mesmas chaves e os mesmos campos de pt_recuo.py."""

TEXTOS: dict[str, str] = {
    # ---- a página Receding wall ----
    "ui.cfd.aba.recuo": "Receding wall",
    "ui.cfd.recuo.grupo.entradas": "The wall that recedes with the erosion",
    "ui.cfd.recuo.ligado": "Shape of the wall:",
    "ui.cfd.recuo.ligado_marca": "recedes with the erosion",
    "ui.cfd.recuo.desligado": "the design one, always",
    "ui.cfd.recuo.nota_ligado": "The erosion of the Erosion page is that of the design wall, and the life drawn from it assumes that the rate does not change. "
                                "Here the wall recedes by what the sand takes off it, and the flow and the erosion are computed again on the worn shape, stage "
                                "by stage.",
    "ui.cfd.recuo.horizonte": "Compute up to:",
    "ui.cfd.recuo.por": "Size of the stages:",
    "ui.cfd.recuo.por.numero": "By their number, all equal",
    "ui.cfd.recuo.por.passo": "By the largest recession in each",
    "ui.cfd.recuo.etapas": "Number of stages:",
    "ui.cfd.recuo.passo": "Largest recession per stage:",
    "ui.cfd.recuo.unidade_passo": "first cell heights",
    "ui.cfd.recuo.maximo": "Maximum number of stages:",
    "ui.cfd.recuo.espessura": "Pipe wall thickness:",
    "ui.cfd.recuo.sem_espessura": "not given",
    "ui.cfd.recuo.nota_entradas": "Time is counted with the sand rate of the base analysis, always the same. The first stage is the analysis itself; each of the "
                                  "others is a whole simulation of the flow and the sand, kept in a folder beside the analysis one. Shorter stages follow the "
                                  "cavity better: the program says how much the depth still changes with them. With the thickness given, the computation "
                                  "ends when the wall is perforated. The strength of the pipe is not looked at: under pressure, a thin wall may burst before "
                                  "it is perforated, and that is checked separately.",
    "ui.cfd.recuo.grupo.conta": "Computation of this analysis",
    "ui.cfd.recuo.recuar": "Compute the receding wall",
    "ui.cfd.recuo.nota": "The computation runs in the background: you can close this window and go on working. Stopping keeps the stages already finished. The worn "
                         "wall and the sections of the cavity are in the Model tab, and the two charts in the Charts tab.",
    "ui.cfd.recuo.sem_conta": "Calculate the analysis to see where the receding wall computation stands.",
    "ui.cfd.recuo.sem_erosao": "The first stage is the erosion of this analysis. Compute it first, on the Erosion page.",
    "ui.cfd.recuo.nao_calculada": "not computed yet",
    "ui.cfd.recuo.calculando": "being computed now",
    "ui.cfd.recuo.de_outras": "computed on {quando} with other inputs or with another erosion: compute it again to use the current ones",
    "ui.cfd.recuo.fim.horizonte": "reached the {tempo} years asked for, in {n} stage(s), on {quando}",
    "ui.cfd.recuo.fim.perfurou": "the wall is perforated at {tempo} years, in {n} stage(s), on {quando}",
    "ui.cfd.recuo.fim.atravessou": "a part inside the flow is worn through from one side to the other at {tempo} years, in {n} stage(s), on {quando}",
    "ui.cfd.recuo.fim.limite": "reached the maximum of {n} stage(s), at {tempo} years, on {quando}. To go further, raise the maximum or the recession of each one",
    "ui.cfd.recuo.fim.malha": "the mesh does not follow the wall beyond {tempo} years, with {n} stage(s) finished, on {quando}. {motivo}",
    "ui.cfd.recuo.fim.parou": "stopped at {tempo} years, with {n} stage(s) finished, on {quando}. Continue goes on from there",
    "ui.cfd.recuo.fim.interrompido": "interrupted after {n} finished stage(s), at {tempo} years, on {quando}. Continue goes on from there",
    "ui.cfd.recuo.na_etapa": "stage {k}: from {inicio} years on, of {horizonte}",
    "ui.cfd.recuo.barra_etapa": "stage {k}",
    "ui.cfd.recuo.col.etapa": "Stage",
    "ui.cfd.recuo.col.de": "From [years]",
    "ui.cfd.recuo.col.ate": "To [years]",
    "ui.cfd.recuo.col.taxa": "Highest rate [mm/year]",
    "ui.cfd.recuo.col.erro": "Its error [%]",
    "ui.cfd.recuo.col.fundo": "Depth at the end [mm]",
    "ui.cfd.recuo.col.onde": "Where",
    "ui.cfd.recuo.col.situacao": "Status",
    "ui.cfd.recuo.a_s": "s = {s} m, at {volta}°",
    "ui.cfd.recuo.na_cega": "in the blind leg, at {volta}°",
    "ui.cfd.recuo.assentou": "complete",
    "ui.cfd.recuo.nao_convergiu": "the flow did not converge",
    "ui.cfd.recuo.nao_assentou": "the peak did not settle",
    "ui.cfd.recuo.apagar_titulo": "Receding wall already computed",
    "ui.cfd.recuo.apagar_texto": "{nome} already has a receding wall computation on disk: {resumo}. This makes it no longer valid. Continue? To keep both, "
                                 "duplicate the analysis first.",
    "ui.cfd.passo.recuar_parede": "recede the wall and move the mesh",
    # ---- no disco ----
    "ui.cfd.sec.recuo": "Wall receding with the erosion",
    "ui.cfd.sec.recuo_etapas": "Stages of the receding wall",
    "ui.cfd.disco.situacao_recuo": "Receding wall",
    "ui.cfd.recuo.num.tempo": "Time computed [years]",
    "ui.cfd.recuo.num.vida_com": "Life of the wall, receding [years]",
    "ui.cfd.recuo.num.fundo": "Greatest depth at the end [mm]",
    "ui.cfd.recuo.num.onde": "Deepest place",
    "ui.cfd.recuo.num.furo": "Place that is perforated",
    "ui.cfd.recuo.num.fundo_no_furo": "Depth there [mm]",
    "ui.cfd.recuo.num.espessura": "Thickness given [mm]",
    "ui.cfd.recuo.num.taxa_sem": "Without the recession: highest rate, on the design wall [mm/year]",
    "ui.cfd.recuo.num.perda_sem": "Without the recession: loss in the same time [mm]",
    "ui.cfd.recuo.num.vida_sem": "Without the recession: life of the wall [years]",
    "ui.cfd.recuo.num.taxa_empirica": "Empirical model, at the target: rate [mm/year]",
    "ui.cfd.recuo.num.erro_etapas": "How much the depth would change with shorter stages [%]",
    "ui.cfd.recuo.num.na_malha": "How much of the greatest depth the mesh shows [%]",
    "ui.cfd.recuo.num.etapa_taxa": "Stage {n}, from {de} to {ate} years: highest rate [mm/year]",
    "ui.cfd.recuo.num.etapa_fundo": "Stage {n}, at {ate} years: greatest depth [mm]",
    # ---- os gráficos ----
    "ui.graf.tipo.cfd_recuo_no_tempo": "Receding wall: depth over time",
    "ui.graf.tipo.cfd_recuo_ao_longo": "Receding wall: along the pipe",
    "ui.graf.cfd.sem_recuo": "This analysis has no receding wall computation with the current inputs. It is made on the Receding wall page of its window.",
    "ui.graf.cfd.recuo_eixo": "Depth [mm]",
    "ui.graf.cfd.recuo_maior": "Greatest of the wall, receding",
    "ui.graf.cfd.recuo_ali": "At the place that ends deepest",
    "ui.graf.cfd.recuo_sem": "Without the recession: the rate of the design wall",
    "ui.graf.cfd.recuo_empirico": "Empirical model, at the target",
    "ui.graf.cfd.recuo_empirico_longe": "Empirical model, at the target: {valor} mm/year, above this chart",
    "ui.graf.cfd.recuo_espessura": "Wall thickness",
    "ui.graf.cfd.recuo_espessura_longe": "Wall thickness: {valor} mm, above this chart",
    "ui.graf.cfd.recuo_no_tempo_texto": "At {tempo} years the wall is {fundo} mm deeper at the worst place ({onde}).",
    "ui.graf.cfd.recuo_sem_texto": "With the rate of the design wall all the time, {taxa} mm/year, it would be {perda} mm.",
    "ui.graf.cfd.recuo_vidas": "The wall is perforated at {com} years. Without the recession, the computation would give {sem} years.",
    "ui.graf.cfd.recuo_vida_sem": "Without the recession, the wall would be perforated at {sem} years.",
    "ui.graf.cfd.recuo_aos": "{tempo} years",
    "ui.graf.cfd.recuo_ao_longo_texto": "The greatest depth around the pipe, at each distance from the inlet, at the end of the stages. The light band is the "
                                        "target.",
    "ui.graf.cfd.recuo_curvas": "The chart shows {n} of the {total} stages, with the last one.",
    "ui.graf.cfd.recuo_fora": "The deepest place is off the centre line and does not show here: {onde}, with {fundo} mm.",
    # ---- os desenhos ----
    "ui.des.cfd.parede_gasta": "Receding wall: depth in 3D",
    "ui.des.cfd.cova_ao_longo": "Receding wall: the cavity, along the flow",
    "ui.des.cfd.cova_atraves": "Receding wall: the cavity, across the flow",
    "ui.des.titulo_cfd.parede_gasta": "The worn wall in 3D, coloured by depth. Target: {alvo}",
    "ui.des.titulo_cfd.cova_ao_longo": "The cavity cut along the flow, at the deepest place. Target: {alvo}",
    "ui.des.titulo_cfd.cova_atraves": "The cavity cut across the flow, at the deepest place. Target: {alvo}",
    "ui.des.cfd.etapa": "End of stage {k} of {n}: {tempo} years",
    "ui.des.cfd.etapa_zero": "Design wall, before the first stage",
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
    # ---- o relatório ----
    "ui.rel.fig.parede_gasta": "The worn wall at {tempo} years",
    "ui.rel.fig.sem_parede_gasta": "The drawings of the worn wall are missing.",
    "ui.rel.limite.geometria_recua": "The wall changes shape only in the receding wall computation. There, within each stage, the rate of each place is that of its "
                                     "beginning. The other numbers of this report are those of the design wall.",
    # ---- o painel Messages ----
    "ui.log.cfd.recuando": "Receding wall of {nome}: the computation started, up to {horizonte} years, on {processos} process(es), in {pasta}. The other stages are "
                           "kept in folders beside this one.",
    "ui.log.cfd.recuo_etapa": "Receding wall of {nome}: stage {k}, from {inicio} years on.",
    "ui.log.cfd.recuado": "Receding wall of {nome}: {fim}. Greatest depth: {fundo} mm.",
    "ui.log.cfd.recuado_sem": "Receding wall of {nome}: {fim}.",
    "ui.log.cfd.recuo_falhou": "Receding wall of {nome}: the computation failed. {motivo}",
    "ui.log.cfd.recuo_parado": "Receding wall of {nome}: the computation stopped before the first stage was finished.",
}
