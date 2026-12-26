"""English texts of the exact carcass in the CFD analysis (core/cfd/caso_carcaca.py, core/cfd/carcaca/, gui/dialogs/cfd_carcaca.py,
gui/tipos/linhas_carcaca.py). The same keys and the same fields as pt_carcaca.py and es_carcaca.py; idiomas/__init__.py joins this table to en.py."""

TEXTOS: dict[str, str] = {
    # ---- the window ----
    "ui.cfd.aba.carcaca": "Carcass",
    "ui.cfd.carcaca.grupo.malha": "The carcass in the mesh",
    "ui.cfd.carcaca.grupo.passos": "The pitch along the pipe",
    "ui.cfd.carcaca.exata": "Mesh the exact carcass",
    "ui.cfd.carcaca.espessura": "Thickness of the carcass layer:",
    "ui.cfd.carcaca.dados": "Strip data:",
    "ui.cfd.carcaca.tamanho": "Side of the faces on the strips, on the hook arc:",
    "ui.cfd.carcaca.disco": "Erosion disc on the strip:",
    "ui.cfd.carcaca.nota.malha": "Without the mark, the wall of the mesh is that of a smooth bore with the smallest inner diameter of the carcass. "
                                 "With it, the interlocked strips enter the mesh with their own shape, as a helix, along the whole cut. The "
                                 "dimensions are the manufacturer's, and none has a suggested value. Without the \"given\" mark, the disc covers "
                                 "only the bend of the strip that faces the flow. The geometry factor is also found with the disc of the Sand page, the "
                                 "one that compares with the empirical model.",
    "ui.cfd.carcaca.nota.do_riser": "The riser analysis already has the carcass layer, and that is the one used.",
    "ui.cfd.carcaca.nota.passos": "The manufacturer's pitch, or that of a structural analysis made elsewhere, at some places. The distance is "
                                  "counted from the start of the target, positive in the flow direction, and the pitch is that from one strip to "
                                  "the next on the centreline. Between two places it changes in a straight line, and before the first and after the "
                                  "last it stays as there. With an empty table the pitch of the strip is used.",
    "ui.cfd.carcaca.col.distancia": "Distance from the start of the target [m]",
    "ui.cfd.carcaca.col.passo": "Pitch [mm]",
    "ui.cfd.carcaca.adicionar": "Add place",
    "ui.cfd.carcaca.inserir": "Insert place",
    "ui.cfd.carcaca.remover": "Remove place",
    "ui.cfd.carcaca.importar": "Import the carcass pitch",
    "ui.cfd.carcaca.csv_lido": "{n} places read from {caminho}. The columns of the file are s, in metres, and pitch, in millimetres.",
    # ---- the inputs and the Results tab ----
    "ui.cfd.carcaca.ent.exata": "Exact carcass in the mesh",
    "ui.cfd.carcaca.ent.do_riser": "those of the riser analysis",
    "ui.cfd.carcaca.ent.falta": "not given",
    "ui.cfd.carcaca.ent.passo_em": "Pitch at {s} m from the start of the target:",
    "ui.cfd.carcaca.conf.passo_menor": "Smallest carcass pitch in the cut, on the centreline [mm]",
    "ui.cfd.carcaca.conf.passo_maior": "Largest carcass pitch in the cut, on the centreline [mm]",
    "ui.cfd.carcaca.conf.folga_menor": "Smallest gap between two strips [mm]",
    "ui.cfd.carcaca.conf.folga_maior": "Largest gap between two strips [mm]",
    "ui.cfd.carcaca.conf.vao": "Depth of the groove between two strips [mm]",
    "ui.cfd.carcaca.conf.tiras": "Strips in the target [-]",
    "ui.cfd.num.atrito_queda": "Friction factor in the inlet stretch, from the pressure drop [-]",
    "ui.cfd.num.atrito_regra": "Friction factor of a pipe with the rule-of-thumb roughness, D/250 [-]",
    "ui.cfd.carcaca.no_disco": "Highest erosion in the target, in a {d} mm disc [{u}]",
    "ui.cfd.carcaca.no_disco_erro": "Statistical error of the highest erosion in the target, in a {d} mm disc [%]",
    "ui.cfd.carcaca.fator": "Geometry factor of the carcass by CFD, in a {d} mm disc [-]",
    "ui.cfd.carcaca.fator_base": "Geometry factor of the carcass, in the erosion analysis [-]",
    "ui.cfd.carcaca.empirico": "The empirical model of the base analysis, with the geometry factor of the carcass ({gf}), gives {valor} mm/ton, and {liso} "
                               "without it. In the target, the CFD gives {no_duto} mm/ton in a {d_duto} mm disc, {fator_duto} times the model without the "
                               "factor, and {pico} mm/ton in the {d_tira} mm disc of the strip, {fator_tira} times. The erosion gathers at the edge of "
                               "the strip, and a smaller disc shows it higher: the model compares with the {d_duto} mm disc, the one on the Sand page.",
    "aviso.cfd.pico_fora_na_tira": "The point of highest erosion is off the target, {s} m from the inlet. The mesh of the strips is the same there. The "
                                   "geometry factor and the loss in each part of the strip count the target only.",
    # ---- the erosion of each part of the strip ----
    "ui.cfd.carcaca.parte.gancho": "hook",
    "ui.cfd.carcaca.parte.face": "inner face",
    "ui.cfd.carcaca.parte.dobra": "bend to the web",
    "ui.cfd.carcaca.parte.alma": "web",
    "ui.cfd.carcaca.parte.fundo": "groove bottom",
    "ui.cfd.carcaca.lugar": "{s} m, {parte}",
    "ui.cfd.carcaca.onde": "Part of the strip",
    "ui.log.cfd.erodido_carcaca": "Erosion of {nome}: {fim}. Peak: {pico} mm/ton, with an error of {erro} %, {s} m from the inlet. Part of the strip: {parte}.",
    "ui.graf.cfd.parte_texto_carcaca": "Loss on each part of the carcass strip, in the target. The empirical model, with the geometry factor of the "
                                       "carcass: {empirico} mm/ton.",
    "ui.graf.cfd.erosao_na_tira": "Part of the strip where the peak is: {parte}. The curves join all the parts; the erosion of each one is in "
                                  "Erosion: each part.",
    # ---- the warnings ----
    "aviso.cfd.carcaca_camadas": "With the exact carcass, the number of layers at the wall comes from the gap between strips, and the {n} asked for "
                                 "are not used.",
    "aviso.cfd.disco_na_tira": "The erosion disc is {disco} mm wide, and the bend of the strip that faces the flow fits in one of {volta} mm: the "
                               "average also takes the wall beside it, and the peak comes out below what it is there.",
    # ---- what prevents the mesh ----
    "erro.cfd.carcaca_distancia": "Place {n} of the pitch table: the distance ({valor} m) is above {maximo} m.",
    "erro.cfd.carcaca_ordem": "Place {n} of the pitch table: the distance ({valor} m) must be larger than that of the place before it ({anterior} m).",
    "erro.cfd.carcaca_passo": "Place {n} of the pitch table: the pitch ({valor} mm) must be above zero and at most {maximo} mm.",
    "erro.cfd.carcaca_texto": "Place {n} of the pitch table: \"{texto}\" is not a number. Use the decimal point.",
    "erro.cfd.carcaca_sem_espessura": "Give the thickness of the carcass layer to keep its data.",
    "erro.cfd.carcaca_sem_dados": "The thickness and the strip data of the carcass are missing. Give them on the \"Carcass\" page, or turn the "
                                  "exact carcass off.",
    "erro.cfd.carcaca_sem_dados_no_riser": "The carcass layer of the riser analysis has no strip data. Give them in that analysis, in \"Layer "
                                           "data…\", or turn the exact carcass off.",
    "erro.cfd.carcaca_falta": "{param} is missing (missing strip dimensions: {n}), and without all of them the exact carcass does not enter the mesh.",
    "erro.cfd.carcaca_folga": "At {s} m from the start of the target the gap between two strips would be {folga} mm, and the interlock only allows "
                              "{minimo} to {maximo} mm. Check the bend radius, the pitch there and the limits of the gap.",
    "erro.cfd.carcaca_vao": "With a gap of {folga} mm in a pitch of {passo} mm, the mouth of the groove between two strips leaves no room for the mesh.",
    "erro.cfd.carcaca_grao": "The grain is {d} µm, and the groove between two strips only lets one of up to {maximo} µm through: the particle "
                             "calculation does not hold there.",
    "erro.cfd.carcaca_curta": "The cut is {comprimento} m long, and the exact carcass needs at least {minimo} m. Make the stretch before or after "
                              "the target longer.",
    "erro.cfd.carcaca_faces": "The mesh would have {n} million wall faces, and the limit is {maximo} million. Check the carcass pitch and increase "
                              "the side of the faces on the strips.",
    "erro.cfd.recuo_com_carcaca": "The receding wall is not calculated with the exact carcass. Use the smooth-bore mesh, or compare the erosion of "
                                  "this analysis with the strip thickness.",
    "des3d.nota.cfd_fechos_do_vao": "In grey, the walls that close the two ends of the groove, which the pipe does not have: the cells there are much "
                                    "larger, and their y⁺ would hide that of the strips.",
    "des.nota.cfd_secao_carcaca": "The plane of the section crosses the helix of the strip: going round the drawing is moving along its profile, which is "
                                  "why the groove opens on one side and closes on the other.",
    "des.nota.cfd_metal": "In grey, the metal of the strip, in its exact shape. The end of the groove, which narrows until the hook touches the next strip, "
                          "has no mesh.",
    "des.nota.cfd_metal_sem_largura": "Without the width of the strip, the length of the arms of the hooks is not known, and they are not shown.",
    "ui.rel.fig.mapa_de_perto": "Erosion map: around point 1, {largura} diameters wide",
}
