"""English texts of the choke in the CFD analysis (core/cfd/caso_choke.py, core/cfd/guarnicao.py, core/cfd/choke/, gui/dialogs/cfd_choke.py,
gui/tipos/linhas_choke.py). The same keys and fields as pt_choke.py and es_choke.py; idiomas/__init__.py joins this table to the one in en.py."""

TEXTOS: dict[str, str] = {
    # ---- the window ----
    "ui.cfd.aba.choke": "Choke",
    "ui.cfd.choke.grupo.corpo": "Body and outlet",
    "ui.cfd.choke.grupo.gaiola": "Cage and windows",
    "ui.cfd.choke.grupo.obturador": "Plug",
    "ui.cfd.choke.altura": "Gallery height:",
    "ui.cfd.choke.l_furo": "Length of the bore below the gallery:",
    "ui.cfd.choke.d_saida": "Outlet pipe diameter:",
    "ui.cfd.choke.alfa_saida": "Half angle of the outlet cone:",
    "ui.cfd.choke.d_furo": "Cage inner diameter:",
    "ui.cfd.choke.n_janelas": "Windows in each row:",
    "ui.cfd.choke.n_fileiras": "Rows of windows:",
    "ui.cfd.choke.d_janela": "Diameter of a window:",
    "ui.cfd.choke.passo": "Distance between the centres of two rows:",
    "ui.cfd.choke.base": "From the gallery floor to the centre of the first row:",
    "ui.cfd.choke.giro": "Angle between the inlet and the centre of a window:",
    "ui.cfd.choke.abertura": "Plug opening:",
    "ui.cfd.choke.nota.corpo": "The inlet pipe diameter, the outer radius of the cage and the gap to the body are those of the erosion analysis. "
                               "Without the \"given\" mark, the gallery height is also the one there, and the outlet pipe has the inner diameter "
                               "of the cage. The cone angle only applies when the two diameters differ.",
    "ui.cfd.choke.nota.gaiola": "The windows are equal round holes, in rows one above the other and at the same angles. The distance between rows "
                                "only applies with more than one. Without the height of the first row, the rows sit in the middle of the gallery.",
    "ui.cfd.choke.nota.obturador": "The plug fits closely inside the cage and covers the windows from the top down. The opening goes from the lower "
                                   "edge of the first row to the edge of the plug: at zero, the choke is closed. The dimensions are those of the "
                                   "manufacturer, and without one of them there is no cut. In a choke, the flow is always simulated in time.",
    "ui.cfd.choke.falta": "not given",
    "ui.cfd.choke.da_erosao": "the one of the erosion analysis",
    "ui.cfd.choke.no_meio": "the rows in the middle of the gallery",
    "ui.cfd.choke.a_do_furo": "the inner diameter of the cage",
    "param.choke_d_furo": "the inner diameter of the cage",
    "param.choke_n_janelas": "the number of windows in each row",
    "param.choke_d_janela": "the diameter of the windows",
    "param.choke_passo": "the distance between the rows",
    "param.choke_abertura": "the plug opening",
    "param.choke_l_furo": "the length of the bore below the gallery",
    "param.choke_alfa_saida": "the angle of the outlet cone",
    # ---- the Results tab and the drawings ----
    "ui.cfd.peca.choke": "Choke",
    "ui.cfd.parede.choke": "Body, cage, windows and bore of the choke",
    "ui.cfd.choke.conf.d_corpo": "Inner diameter of the choke body [m]",
    "ui.cfd.choke.conf.area_aberta": "Open area of the windows [m²]",
    "ui.cfd.choke.conf.fileiras_abertas": "Open area, in whole rows [-]",
    "ui.cfd.choke.conf.u_janelas": "Mean velocity in the open windows, at the inlet density [m/s]",
    "ui.cfd.choke.conf.u_furo": "Mean velocity in the bore, at the inlet density [m/s]",
    "ui.cfd.choke.conf.cone": "Length of the outlet cone [m]",
    "des.leg.cfd.choke.d_corpo": "Body inner diameter",
    "des.leg.cfd.choke.d_gaiola": "Cage outer diameter",
    "des.leg.cfd.choke.h_galeria": "Gallery height",
    "des.leg.cfd.choke.d_furo": "Cage inner diameter",
    "des.leg.cfd.choke.d_janela": "Diameter of a window",
    "des.leg.cfd.choke.abertura": "Plug opening",
    "des.leg.cfd.choke.area_aberta": "Open area of the windows",
    "des.nota.cfd_secao_choke": "The section is a plane perpendicular to the cage axis, in the middle of the open part of the first row of windows. "
                                "The flow arrives from the left.",
    "des3d.nota.cfd_choke": "The choke body is shown cut in half, so that the cage (blue), the windows (dark) and the plug (yellow) can be seen. "
                            "The thickness of its wall is schematic.",
    # ---- the erosion of each part ----
    "ui.cfd.choke.parte.entrada": "inlet mouth",
    "ui.cfd.choke.parte.corpo": "body",
    "ui.cfd.choke.parte.gaiola": "outside of the cage",
    "ui.cfd.choke.parte.janelas": "windows",
    "ui.cfd.choke.parte.obturador": "plug",
    "ui.cfd.choke.parte.furo": "bore",
    "ui.cfd.choke.lugar": "Part of the choke",
    "ui.cfd.choke.lugar.janela": "window {janela} of row {fileira}, z {z} m",
    "ui.cfd.choke.lugar.altura": "{parte}, z {z} m",
    "ui.cfd.choke.volta": "Angle around the cage axis, from the inlet side [°]",
    "ui.cfd.choke.fora_da_galeria": "outside the gallery",
    "ui.cfd.sec.partes": "Erosion: each part",
    "ui.cfd.choke.maior": "loss at the point that loses most",
    "ui.cfd.choke.media": "mean loss",
    "ui.cfd.choke.choques": "impacts",
    "ui.cfd.choke.empirico": "The empirical model of the base analysis is that of the gallery, between the body and the cage, and gives {valor} "
                             "mm/ton. There, the highest CFD point has {galeria} mm/ton. The CFD / empirical column only applies to the points on "
                             "the body and on the outside of the cage.",
    "ui.log.cfd.erodido_choke": "Erosion of {nome}: {fim}. Peak: {pico} mm/ton, with an error of {erro} %. Part of the choke: {parte}.",
    "ui.graf.tipo.cfd_erosao_partes": "Erosion: each part",
    "ui.graf.cfd.parte_maior": "At the point that loses most",
    "ui.graf.cfd.parte_media": "Mean over the part",
    "ui.graf.cfd.parte_empirica": "Empirical model, in the gallery",
    "ui.graf.cfd.parte_texto": "Loss in each part of the choke. The empirical model is that of the gallery, between the body and the cage: "
                               "{empirico} mm/ton.",
    "ui.graf.cfd.parte_linha": "{parte}: {maior} mm/ton at the point that loses most, {media} mm/ton on average, {choques} impacts.",
    "ui.graf.cfd.erosao_no_choke": "The choke body is not a pipe, and the curves stop there. The erosion of its parts is in "
                                   "Erosion: each part.",
    "ui.graf.cfd.erosao_pico_choke": "Peak: {pico} mm/ton, at {lugar}. Empirical model, in the gallery: {empirico} mm/ton.",
    "ui.graf.cfd.ao_longo_choke": "The choke body is not a pipe, and the curves stop there: the Model tab shows the pressure and the shear stress "
                                  "on its wall.",
    # ---- the warnings ----
    "aviso.cfd.som_no_choke": "The gas would reach the speed of sound in the windows or in the bore of the choke: with this inlet pressure, the flow rate "
                              "should not pass. Check the pressure, the flow rate and the plug opening.",
    "aviso.cfd.perto_do_som_choke": "With the jet filling the open windows of the choke, the flow rate could grow by {folga} % before the gas reaches the speed "
                                    "of sound there. The jet narrows after the edge and may fill only {cheio} % of them: the flow rate may not pass, or "
                                    "there may be a place faster than sound, which the simulation does not describe well.",
    "aviso.cfd.choke_quebra": "A grain that goes through a choke may break, and each piece wears less. The calculation does not include this: each "
                              "grain crosses the whole cut with its size at the inlet.",
    "aviso.cfd.choke_janela": "The window in which the sand travels lasts {janela} D/U. In a choke the flow changes slowly: in the one of the example project, "
                              "the erosion peak of one window of 100 D/U was almost 1.5 times that of another, more than the error between the pieces of a "
                              "window says. Use one of {longa} D/U, on the In time page. Even then the peak can be off by about 10 %.",
    # ---- what prevents the cut or the mesh ----
    "erro.cfd.choke_falta": "Missing: {param} (missing dimensions: {n}). Give them on the \"Choke\" page.",
    "erro.cfd.choke_parede": "The inner diameter of the cage ({furo} mm) must be smaller than the outer one ({gaiola} mm).",
    "erro.cfd.choke_entrada": "The inlet pipe is {d} mm wide and the gallery is {altura} mm high: the mesh needs a gallery of at least {minimo} mm.",
    "erro.cfd.choke_entrada_larga": "The inlet pipe ({d} mm) must be narrower than the choke body ({corpo} mm).",
    "erro.cfd.choke_janela_larga": "The diameter of a window ({d} mm) must be smaller than the inner diameter of the cage ({furo} mm).",
    "erro.cfd.choke_janelas_juntas": "With {n} windows of {d} mm in each row, {sobra} mm of wall are left between two of them on the inside of the "
                                     "cage. The mesh needs {minimo} mm.",
    "erro.cfd.choke_fileiras_juntas": "The distance between the centres of two rows ({passo} mm) must be at least {minimo} mm.",
    "erro.cfd.choke_fora_da_galeria": "The windows are {embaixo} mm from the floor and {em_cima} mm from the ceiling of the gallery, and the mesh "
                                      "needs {minimo} mm.",
    "erro.cfd.choke_curso": "With an opening of {valor} mm, the plug goes past the ceiling of the gallery. The largest opening is {maximo} mm.",
    "erro.cfd.choke_fresta": "With an opening of {valor} mm, the edge of the plug stops almost at the edge of the windows of row {fileira}, and the "
                             "gap does not fit in the mesh. Use an opening of up to {antes} mm, or of {depois} mm and above.",
    "erro.cfd.choke_quase_fechado": "With an opening of {valor} mm, the choke is almost closed: the gap at the bottom of the windows of the first row does not fit in "
                                    "the mesh. Use an opening of {minimo} mm and above.",
    "erro.cfd.choke_furo_curto": "The bore below the gallery is {valor} mm long, and the mesh needs at least {minimo} mm.",
    "erro.cfd.choke_folga_estreita": "There are {folga} mm between the cage and the body of the choke, and the mesh only puts {n} cells there: it needs at least {minimo}. "
                                     "Reduce the y⁺ or the height of the first cell, which is {h} mm, or the size of the target cells.",
    "erro.cfd.choke_sem_linhas": "The program cannot lay out the gallery mesh with these windows. Move the windows apart or make the target cells "
                                 "smaller.",
    "erro.cfd.choke_janela_h1": "The first cell of the windows ({h} mm) is too high for a window of {d} mm: the maximum is {maximo} mm. Reduce the "
                                "y⁺ or the height of the first cell.",
}
