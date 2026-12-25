"""English texts of the probe rod in the CFD analysis (core/cfd/haste.py, core/cfd/sonda/, gui/dialogs/cfd_sonda.py,
gui/tipos/linhas_haste.py). The same keys and the same fields as pt_sonda.py and es_sonda.py; idiomas/__init__.py joins this table to that of en.py."""

TEXTOS: dict[str, str] = {
    # ---- the window ----
    "ui.cfd.d_haste": "Probe rod diameter:",
    "ui.cfd.insercao": "Distance from the wall to the middle of the tip:",
    "ui.cfd.giro_haste": "Side where the rod enters:",
    "ui.cfd.haste.sem_diametro": "not given",
    "ui.cfd.nota_haste": "The rod is a straight cylinder that enters through the pipe wall. The tip face looks against the flow, at the "
                         "angle of the erosion analysis. The side is an angle round the pipe, counted from the top, clockwise when "
                         "looking where the fluid goes; in a vertical pipe, from the east. Without \"given\" ticked, the probe has no "
                         "shape, and the cut has no mesh.",
    # ---- the Results tab and the drawings ----
    "ui.cfd.conf.d_haste": "Probe rod diameter [m]",
    "ui.cfd.conf.insercao": "Distance from the wall to the middle of the probe tip [m]",
    "ui.cfd.conf.alfa_haste": "Angle between the probe tip face and the flow [°]",
    "ui.cfd.conf.giro_haste": "Side where the probe rod enters [°]",
    "ui.cfd.conf.area_ponta": "Area of the probe tip face [m²]",
    "des.leg.cfd.d_haste": "Probe rod diameter",
    "des.leg.cfd.insercao": "Distance from the wall to the middle of the tip",
    "des.leg.cfd.alfa_haste": "Angle between the tip face and the flow",
    "des.leg.cfd.giro_haste": "Side where the rod enters",
    "des.nota.cfd_corte_projetado": "The mesh lines beside the probe leave the plane of the cut a little: here they appear projected "
                                    "onto it.",
    "des3d.nota.cfd_haste": "Inside the pipe, the probe rod has its true size. The part that sticks out is schematic: it shows where the "
                            "rod is.",
    # ---- the erosion on the tip ----
    "ui.cfd.sec.ponta": "Erosion: probe tip face",
    "ui.cfd.areia.num.ponta": "Average loss on the probe tip face",
    "ui.cfd.areia.num.choques_ponta": "Impacts on the tip face",
    "ui.cfd.areia.num.captura": "Particles that hit the face / those it would see with the sand spread evenly over the section [-]",
    "ui.cfd.areia.compara_a_ponta": "compare the tip face",
    "ui.cfd.areia.empirico_ponta": "What a probe measures is the average loss on its tip face: by CFD, {ponta} mm/ton, with an error of "
                                   "{erro} %. The empirical model of the base analysis gives {valor} mm/ton for the same face. The CFD / "
                                   "empirical column does not apply to the points of the table, which are averages over a disc.",
    "ui.graf.cfd.erosao_ponta": "Average on the probe tip face",
    "ui.graf.cfd.erosao_ponta_texto": "Probe tip face: average of {ponta} mm/ton. Empirical model: {empirico} mm/ton. The average is "
                                      "{vezes} times it.",
    "ui.log.cfd.erodido_ponta": "Erosion of {nome}: {fim}. Average on the probe tip face: {ponta} mm/ton, with an error of {erro} %. "
                                "Peak: {pico} mm/ton.",
    "aviso.cfd.disco_na_haste": "The averaging disc ({disco} mm) is wider than the probe rod ({haste} mm): the peak joins walls from "
                                "both sides of it and may come out lower. The average on the tip face does not depend on the disc.",
    # ---- what prevents the mesh or the calculation ----
    "erro.cfd.sem_haste": "The cut has a probe without the rod diameter. Give it on the \"Hot spot\" page.",
    "erro.cfd.haste_larga": "The probe rod diameter ({valor} mm) must be smaller than that of the pipe ({d} mm).",
    "erro.cfd.haste_sem_corte": "In a rod that enters across the pipe, the tip face does not make {valor}° with the flow: in the base "
                                "erosion analysis, the probe angle must be smaller than 90°.",
    "erro.cfd.haste_fora": "With the middle of the tip {valor} D from the wall, its face, which extends {sobe} mm to each side of the "
                           "middle, does not fit in the pipe.",
    "erro.cfd.haste_angulo": "With a rod of {haste} mm in this pipe, the mesh round the probe is valid up to {maximo}° between the tip "
                             "face and the flow, and the base erosion analysis has {valor}°.",
    "erro.cfd.haste_diametro": "In this pipe, the mesh round a probe is valid for a rod of {minimo} to {maximo} mm in diameter, and "
                               "yours has {valor} mm.",
    "erro.cfd.haste_insercao": "With this rod and this angle, the mesh is valid with the middle of the tip {minimo} to {maximo} D from "
                               "the wall, and it is at {valor} D.",
    "erro.cfd.duas_sondas": "The cut has two probes, at nodes {n} and {outro}, and the mesh handles only one. Reduce the lengths until "
                            "one is left.",
    "erro.cfd.haste_perto": "The probe is too close to another component or to the end of the cut: the mesh round it needs {falta} m "
                            "more of pipe with an unchanged wall.",
    "erro.cfd.haste_na_curva": "The probe is in a curved piece of the pipe: the mesh round it needs straight pipe up to {meia} m from "
                               "the rod axis, on each side.",
    "erro.cfd.haste_girada": "In a cut with a tee, the mesh follows its plane, and the rod can only enter in that plane or at 90° to it. "
                             "The side given is {angulo}° from the nearest one.",
    "erro.cfd.malha_torcida": "Cell {celula} of the mesh is too distorted for the particle calculation. Reduce the size "
                              "of the target cells and generate the mesh again.",
    "erro.cfd.grao_entre_paredes": "A mesh cell touches more than two walls, and the particle calculation handles only two. Reduce the "
                                   "size of the target cells and generate the mesh again.",
}
