"""Textos em inglês da malha do CFD e do solver que a gera (core/cfd/, execucao/, gui/tipos/malha_cfd.py). As mesmas chaves e os
mesmos campos de pt_malha.py e es_malha.py; idiomas/__init__.py junta esta tabela à de en.py.

O nome do solver só aparece na janela do ambiente e nos erros que mandam o usuário instalá-lo ou apontá-lo (a decisão D2)."""

TEXTOS: dict[str, str] = {
    "ui.acao.ambiente_cfd": "CFD environment…",
    # ---- a página Malha ----
    "ui.cfd.aba.malha": "Mesh",
    "ui.cfd.malha.grupo.parede": "Near the wall",
    "ui.cfd.malha.y_mais": "y⁺ of the first cell:",
    "ui.cfd.malha.h1": "Height of the first cell:",
    "ui.cfd.malha.crescimento": "Growth ratio:",
    "ui.cfd.malha.camadas": "Number of layers:",
    "ui.cfd.malha.nota_parede": "The y⁺ is the one at the centre of the first cell, with the friction of a long smooth pipe. With "
                                "a given height, it comes from that height. The growth ratio is the largest between two "
                                "neighbouring cells. Without the \"given\" mark, the layers go on until the cell reaches the size "
                                "of those in the middle of the pipe.",
    "ui.cfd.malha.grupo.tamanhos": "Cell sizes",
    "ui.cfd.malha.tamanho_alvo": "Faces on the target wall:",
    "ui.cfd.malha.margem": "Fine mesh beyond the target:",
    "ui.cfd.malha.tamanho_componentes": "Along the other bends, tees and reducers:",
    "ui.cfd.malha.tamanho_tubo": "Along the straight pipe and the riser:",
    "ui.cfd.malha.nota_tamanhos": "The sizes are in pipe diameters, D. The initial values are a starting point: a simulation only "
                                  "counts after being compared with the one on another, finer mesh.",
    "ui.cfd.malha.sem_malha": "No mesh",
    "ui.cfd.malha.sem_malha_motivo": "{nome}: {motivo}",
    "ui.cfd.malha.res.celulas": "Mesh cells",
    "ui.cfd.malha.res.h1": "Height of the first cell [mm]",
    "ui.cfd.malha.res.y_mais": "y⁺ at the centre of the first cell [-]",
    "ui.cfd.malha.res.y_mais_estreito": "y⁺ of that cell at the narrowest place [-]",
    "ui.cfd.malha.res.sem_estimativa": "no estimate: the flow is not turbulent",
    "ui.cfd.malha.res.grao": "Height of the first cell, in grain diameters [-]",
    "ui.cfd.malha.res.camadas": "Layers near the wall",
    "ui.cfd.malha.res.espessura": "Thickness of the layers [mm]",
    "ui.cfd.malha.res.volta": "Faces around the pipe",
    "ui.cfd.malha.res.ao_longo": "Cells along the pipe",
    "ui.cfd.malha.res.cega": "Cells along the blind leg",
    "ui.cfd.malha.res.faces_alvo": "Faces on the target wall",
    "ui.cfd.malha.res.lado_ao_longo": "Target faces: longest side along the pipe [mm]",
    "ui.cfd.malha.res.lado_em_volta": "Target faces: longest side around the pipe [mm]",
    "ui.cfd.malha.res.memoria_gerar": "Estimated memory to generate the mesh [GB]",
    "ui.cfd.malha.res.memoria_resolver": "Estimated memory to simulate the flow [GB]",
    # ---- a malha no disco ----
    "ui.cfd.sec.malha": "Predicted mesh",
    "ui.cfd.sec.malha_disco": "Mesh on disk",
    "ui.cfd.disco.situacao": "Mesh on disk",
    "ui.cfd.disco.pasta": "Mesh folder",
    "ui.cfd.disco.nao_gerada": "not generated yet",
    "ui.cfd.disco.atual": "ready, generated on {quando} with the current inputs ({solver})",
    "ui.cfd.disco.de_outras": "generated on {quando} with other inputs ({solver}): generate it again to use the current ones",
    "ui.cfd.disco.incompleta": "incomplete: the generation did not reach the end, or a mesh file is missing",
    "ui.cfd.disco.ilegivel": "the folder record cannot be read: {motivo}",
    "ui.cfd.disco.sumiu": "the folder recorded in the project no longer exists",
    "ui.cfd.qual.celulas": "Cells counted by the checker",
    "ui.cfd.qual.nao_ortogonal": "Largest non-orthogonality, up to {maximo} [°]",
    "ui.cfd.qual.nao_ortogonal_media": "Average non-orthogonality [°]",
    "ui.cfd.qual.distorcao": "Largest skewness, up to {maximo} [-]",
    "ui.cfd.qual.aspecto": "Largest aspect ratio, up to {maximo} [-]",
    "ui.cfd.qual.volume_minimo": "Smallest cell [m³]",
    "ui.cfd.qual.volume_total": "Mesh volume [m³]",
    # ---- a página Gerar ----
    "ui.cfd.aba.gerar": "Generate",
    "ui.cfd.gerar.grupo.solver": "Solver",
    "ui.cfd.gerar.grupo.malha": "Mesh of this analysis",
    "ui.cfd.gerar.gerar": "Generate mesh",
    "ui.cfd.gerar.parar": "Stop",
    "ui.cfd.gerar.abrir_pasta": "Open folder",
    "ui.cfd.gerar.pasta": "Folder: {pasta}",
    "ui.cfd.gerar.pasta_nao_abriu": "The folder {pasta} did not open.",
    "ui.cfd.gerar.nota": "The mesh is generated in the background: you can close this window and keep working. The step appears in "
                         "the status bar, and the result in the Messages panel. The previous mesh only goes away when the new one "
                         "is ready and checked.",
    "ui.cfd.gerar.sem_conta": "Calculate the analysis to see where its mesh stands. Generate mesh also calculates it.",
    "ui.cfd.gerar.sem_projeto": "The project has no file yet. Generate mesh first asks where to save it, because the mesh folder "
                                "depends on it.",
    "ui.cfd.gerar.ocupado": "Only one job runs at a time, and right now it is this one: {nome}.",
    "ui.cfd.gerar.barra": "{nome}: step {i} of {n}, {passo}",
    "ui.cfd.passo.escrever": "write the case files",
    "ui.cfd.passo.blocos": "generate the blocks",
    "ui.cfd.passo.pontos": "put the points in place",
    "ui.cfd.passo.verificar": "check the mesh",
    "ui.cfd.passo.trocar": "store the mesh",
    "ui.cfd.fechar_titulo": "Job in progress",
    "ui.cfd.fechar_texto": "{nome}: the job is not finished. Stop it and close the program?",
    # ---- a janela do ambiente ----
    "ui.cfd.amb.titulo": "CFD environment",
    "ui.cfd.amb.grupo.solver": "Solver",
    "ui.cfd.amb.nota_solver": "The meshes are generated by the OpenFOAM installed on this computer, in the distribution from "
                              "www.openfoam.com (versions such as v2606). It does not come with Erosion Rate.",
    "ui.cfd.amb.automatica": "Automatic: the newest found, {versao}",
    "ui.cfd.amb.nenhuma": "Automatic: none found",
    "ui.cfd.amb.sumiu": "not found",
    "ui.cfd.amb.escolher": "Choose the solver folder…",
    "ui.cfd.amb.procurar": "Search again",
    "ui.cfd.amb.usada": "{versao}, in {pasta}",
    "ui.cfd.amb.provada": "The program was proven with this version, {versao}.",
    "ui.cfd.amb.nao_provada": "The program was proven with {versao}, not with this version: test it before using it.",
    "ui.cfd.amb.indices": "{n}-bit indices. With 32 bits, a mesh has at most 178 million cells.",
    "ui.cfd.amb.mpi": "MS-MPI in {pasta}.",
    "ui.cfd.amb.sem_mpi": "MS-MPI was not found. The solver does not open without it, not even without parallel calculation: "
                          "install it with msmpisetup.exe from Microsoft.",
    "ui.cfd.amb.grupo.teste": "Test",
    "ui.cfd.amb.nota_teste": "The test generates and checks a small mesh in a temporary folder and simulates {iteracoes} iterations on "
                             "it, with the same steps as a real case.",
    "ui.cfd.amb.testar": "Test the solver",
    "ui.cfd.amb.testando": "Testing…",
    "ui.cfd.amb.passou": "Test passed: {versao} generated and checked a mesh of {n} cells and simulated the flow on it, in "
                          "{processos} process(es).",
    "ui.cfd.amb.falhou": "The solver test failed. {motivo}",
    "ui.cfd.amb.parou": "The solver test was stopped.",
    "ui.cfd.amb.prova": "Test of the solver {versao}",
    "ui.cfd.amb.grupo.pasta": "Case folder",
    "ui.cfd.amb.nota_pasta": "Each project has a folder with its name and the ending _cfd, and inside it one folder per analysis. "
                             "Simulations take a lot of space: choose a disk with room to spare.",
    "ui.cfd.amb.outra_pasta": "Store in another folder, not next to the project file",
    "ui.cfd.amb.escolher_pasta": "Choose the case folder…",
    "ui.cfd.amb.sem_pasta": "Choose the case folder or clear the mark.",
    "ui.cfd.amb.ao_lado": "Next to the project file, once it is saved.",
    "ui.cfd.amb.livre": "{pasta}: {livre} GB free.",
    "ui.cfd.amb.pasta_ruim": "The folder {pasta} cannot be used: {motivo}",
    "ui.cfd.amb.marca": "OpenFOAM® is a registered trademark of OpenCFD Ltd. Erosion Rate is not approved or endorsed by it, nor "
                        "by Keysight Technologies, which releases OpenFOAM at www.openfoam.com.",
    # ---- o painel Mensagens ----
    "ui.log.cfd.gerando": "Mesh of {nome}: started generating {n} cells, in {pasta}.",
    "ui.log.cfd.gerada": "Mesh of {nome}: {n} cells, generated and checked, in {pasta}.",
    "ui.log.cfd.falhou": "Mesh of {nome}: not generated. {motivo}",
    "ui.log.cfd.parada": "Mesh of {nome}: generation stopped. The previous one, if any, stays as it was.",
    "ui.log.cfd.outra_versao": "The solver in use is {versao}, and the program was proven with {provada}.",
    "ui.log.cfd.guardada": "The folder of the previous mesh had files that are not from the program. It was kept in {pasta}.",
    "ui.log.cfd.anterior": "The previous mesh of this analysis is still in {pasta}. Delete the folder if you no longer need it.",
    "ui.log.cfd.pasta_fica": "The mesh of {nome} is still on disk, in {pasta}. The program does not delete it.",
    # ---- os desenhos ----
    "ui.des.cfd.malha_corte": "Mesh: cut along the axis",
    "ui.des.cfd.malha_secao": "Mesh: section",
    "ui.des.cfd.malha_3d": "Mesh: wall in 3D",
    "ui.des.titulo_cfd_malha_corte": "Mesh around the target, cut along the axis. Target: {alvo}",
    "ui.des.titulo_cfd_malha_secao":"Mesh section at the middle of the target. Target: {alvo}",
    "ui.des.titulo_cfd_malha_3d": "Mesh on the wall in 3D. Target: {alvo}",
    "des.cfd.extradorso": "outer side of the bend",
    "des.cfd.ramal": "branch side",
    "des.leg.cfd.h1": "Height of the first cell",
    "des.leg.cfd.y_mais": "y⁺ at the centre of the first cell",
    "des.leg.cfd.y_mais_estreito": "y⁺ of that cell at the narrowest place",
    "des.leg.cfd.camadas": "Layers near the wall",
    "des.leg.cfd.espessura": "Thickness of the layers",
    "des.leg.cfd.volta": "Faces around the pipe",
    "des.leg.cfd.ao_longo": "Cells along the pipe",
    "des.leg.cfd.celulas": "Mesh cells",
    "des.leg.cfd.desenhado": "Length drawn, along the centre line",
    "des.nota.cfd_malha_corte": "To scale, in a plane that goes through the pipe axis and a mesh line: that of the target tee or "
                                "bend or, for a straight target, the symmetry plane of the mesh. Red: the target wall. Zoom in "
                                "with the wheel to see the layers near the wall.",
    "des.nota.cfd_malha_esticada": "The centre line of the target does not fit in a plane that goes through a mesh line: it is "
                                   "drawn stretched out, with the curve straight and both sides of the same length. Red: the "
                                   "target wall.",
    "des.nota.cfd_malha_secao": "To scale, seen in the flow direction.",
    "des.nota.cfd_malha_prevista": "This is the mesh of the current inputs, as calculated: it appears here before being generated.",
    "des3d.nota.cfd_malha": "The mesh faces on the pipe wall and on the first section of the drawing.",
    "des3d.nota.cfd_malha_alvo": "Yellow: the target wall.",
    "des3d.nota.cfd_malha_parte": "The mesh is too large to appear whole: the drawing shows {desenhado} m of the {total} m, around "
                                  "the target.",
    "ui.des3d.ajuda_malha": "Drag to rotate; Ctrl + drag, or drag with the middle button, to move; the wheel zooms in and out. "
                            "Fit view goes back to the target.",
    # ---- os avisos ----
    "aviso.cfd.sem_malha": "This geometry has no mesh. {motivo} The cut and the lengths are still valid.",
    "aviso.cfd.malha_aspecto_volta": "The wall faces measure up to {face} mm around the pipe, {razao} times the height of the "
                                     "first cell, and the checker does not flag it. Above {maximo} times the result may be "
                                     "unphysical: reduce the target faces or increase the first cell.",
    "aviso.cfd.malha_aspecto": "The cells were shortened along the pipe: on the wall they are at most {maior} mm long, {razao} "
                               "times the height of the first one. If they were longer, the solver checker would reject the mesh.",
    "aviso.cfd.malha_64_bits": "The mesh has {n} million cells: it only opens in a solver with 64-bit indices.",
    "aviso.cfd.malha_simetria": "The bends of the cut are not all in the same plane: the mesh is symmetric about the plane of the "
                                "target bend and is rotated by up to {angulo}° relative to that of another one.",
    "aviso.cfd.malha_simetria_te": "A tee and a bend of the cut are not in the same plane: the mesh is symmetric about the plane of "
                                   "the tee and is rotated by up to {angulo}° relative to that of the bend.",
    "aviso.cfd.malha_lisa":"The mesh is that of a smooth bore with the inner diameter D: the carcass waves of the flexible pipe "
                            "are not in it.",
    "aviso.cfd.malha_re_alto": "The Reynolds number ({re}) is above {maximo}, the largest in the tests of the friction "
                               "correlation: the y⁺ is an extrapolation.",
    "aviso.cfd.malha_sem_log": "In this flow the logarithmic region ends at y⁺ = {teto}, before {minimo}, where it starts: no "
                               "first cell suits the wall law.",
    "aviso.cfd.malha_y_baixo": "The y⁺ of the first cell ({valor}) is below {minimo}: it lies before the logarithmic region, where "
                               "the wall law does not hold.",
    "aviso.cfd.malha_y_alto": "The y⁺ of the first cell ({valor}) is above {teto}: at the narrowest place the logarithmic region "
                              "ends before it, and the wall law does not hold.",
    "aviso.cfd.malha_grao_sem_y": "The first cell ({h} µm) and the grain ({d} µm) are of the same order of magnitude: the ratio is "
                                  "{razao}. The result may then be unphysical. Compare meshes with different heights.",
    "aviso.cfd.malha_grao": "The first cell ({h} µm) and the grain ({d} µm) are of the same order of magnitude: the ratio is "
                            "{razao}. The result may then be unphysical. The cell leaves this range with y⁺ above {acima} or "
                            "below {abaixo}. Compare meshes with different heights.",
    "aviso.cfd.malha_grao_sem_teto": "The first cell ({h} µm) and the grain ({d} µm) are of the same order of magnitude: the ratio "
                                     "is {razao}. The result may then be unphysical. The cell would only leave this range with y⁺ "
                                     "above {acima}, beyond the end of the logarithmic region ({teto}), or below {abaixo}. "
                                     "Compare meshes with different heights.",
    # ---- os erros da malha ----
    "erro.cfd.malha_peca": "{componente}: the mesh cannot handle this component yet.",
    "erro.cfd.malha_te_perto": "The tee has no room for its mesh: {falta} m of pipe are missing between the branch opening and what "
                               "comes before or after it.",
    "erro.cfd.malha_te_perto_no": "The tee at node {n} has no room for its mesh: {falta} m of pipe are missing between the branch "
                                  "opening and what comes before or after it.",
    "erro.cfd.malha_tes_girados": "The tee at node {n} is {angulo}° off the mesh lines: around the pipe, the branches of two tees "
                                  "in the same cut must be a multiple of 90° from each other. With shorter lengths upstream or "
                                  "downstream, only one of them may stay in the cut.",
    "erro.cfd.malha_te_angulo": "At the tee of node {n} the direction changes by {angulo}°: the mesh of a tee goes from {minimo}° to "
                                "{maximo}°.",
    "erro.cfd.malha_aspecto_fundo": "At the end of the blind leg of the tee, the cells would have an aspect ratio of {valor}, above "
                                    "{maximo}, the limit of the solver checker: increase the first cell or reduce the target "
                                    "faces.",
    "erro.cfd.malha_camadas":"{n} layer(s) with this first cell and this growth ratio take {espessura} mm, and {maximo} mm fit.",
    "erro.cfd.malha_h1": "The first cell ({h} mm) does not fit in the {maximo} mm that the layers can take: reduce the y⁺ or the "
                         "height.",
    "erro.cfd.malha_estacoes": "The mesh would have {n} cells along the pipe, more than {maximo}: increase the sizes.",
    "erro.cfd.malha_re_baixo": "The Reynolds number ({re}) is below {minimo}: the flow is not turbulent, and the height of the "
                               "first cell cannot come from the y⁺. Give the height.",
    "erro.cfd.malha_outra": "The generated mesh is not the predicted one: the checker counted {celulas} cells, and the program "
                            "predicted {previstas}; or the points and the wall faces differ.",
    "erro.cfd.malha_reprovada": "The solver checker rejected the mesh: {motivo}",
    "erro.cfd.malha_volume": "The volume of the generated mesh ({valor} m³) is not the predicted one ({previsto} m³).",
    "erro.cfd.malha_nao_ortogonal": "The generated mesh has non-orthogonality of up to {valor}°, above the limit of {maximo}°.",
    "erro.cfd.malha_aspecto": "The generated mesh has an aspect ratio of up to {valor}, above the limit of {maximo}.",
    "erro.cfd.malha_distorcao": "The generated mesh has skewness of up to {valor}, above the limit of {maximo}.",
    # ---- os erros do solver e do disco ----
    "erro.cfd.sem_instalacao": "No OpenFOAM installation was found on this computer. Install it or point to its folder in Tools → "
                               "CFD environment…",
    "erro.cfd.sem_instalacao_em": "The folder {pasta} has no OpenFOAM installation that the program can use: the one from "
                                  "www.openfoam.com, in double precision. Point to another in Tools → CFD environment…",
    "erro.cfd.sem_bash": "bash was not found, and the solver needs it on Linux.",
    "erro.cfd.bashrc": "The etc/bashrc file of the solver in {pasta} did not set up the environment: {motivo}",
    "erro.cfd.espaco": "The solver in {pasta} does not accept spaces in paths, and its etc/controlDict file lacks the switch that "
                       "allows them: use folders without spaces in their names.",
    "erro.cfd.nao_abre": "The solver program {utilitario} did not open: {motivo}",
    "erro.cfd.falta_dll": "The solver program {utilitario} did not open because a DLL is missing, almost always the MS-MPI one. "
                          "See Tools → CFD environment…",
    "erro.cfd.passo": "The solver program {utilitario} stopped with code {codigo}. The whole text is in {log}, and it ends like "
                      "this:\n{final}",
    "erro.cfd.arquivo_do_solver": "The solver file {arquivo} is not what the program expects: {motivo}",
    "erro.cfd.pasta_alheia": "The folder {pasta} has files that are not from the program, and it does not write there. Change the "
                             "case folder or move those files away.",
    "erro.cfd.indices_32": "The mesh has {n} million cells, and the installed solver, with 32-bit indices, cannot open it.",
    "erro.cfd.disco": "Could not read or write in {pasta}: {motivo}",
    "erro.cfd.memoria": "Not enough memory to place the points of a mesh of {n} million cells.",
    "erro.cfd.inesperado": "The program failed in this job: {motivo}",
}
