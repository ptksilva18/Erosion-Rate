"""Textos em português da carcaça exata na análise de CFD (core/cfd/caso_carcaca.py, core/cfd/carcaca/, gui/dialogs/cfd_carcaca.py,
gui/tipos/linhas_carcaca.py). As mesmas chaves e os mesmos campos de en_carcaca.py e es_carcaca.py; idiomas/__init__.py junta esta tabela à de pt.py."""

TEXTOS: dict[str, str] = {
    # ---- a janela ----
    "ui.cfd.aba.carcaca": "Carcaça",
    "ui.cfd.carcaca.grupo.malha": "A carcaça na malha",
    "ui.cfd.carcaca.grupo.passos": "O passo ao longo do duto",
    "ui.cfd.carcaca.exata": "Malhar a carcaça exata",
    "ui.cfd.carcaca.espessura": "Espessura da camada da carcaça:",
    "ui.cfd.carcaca.dados": "Dados da tira:",
    "ui.cfd.carcaca.tamanho": "Lado das faces nas tiras, no arco do gancho:",
    "ui.cfd.carcaca.disco": "Disco da erosão na tira:",
    "ui.cfd.carcaca.nota.malha": "Sem a marca, a parede da malha é a de um furo liso com o menor diâmetro interno da carcaça. Com ela, as tiras "
                                 "intertravadas entram na malha com a forma delas, em hélice, no corte inteiro. As medidas são as do fabricante, e nenhuma tem "
                                 "valor sugerido. Sem a marca \"informado\", o disco cobre só a volta da tira que recebe o escoamento. "
                                 "O fator de geometria sai também com o disco da página Areia, que é o que se compara com o modelo empírico.",
    "ui.cfd.carcaca.nota.do_riser": "A análise do riser já tem a camada da carcaça, e é a de lá que vale.",
    "ui.cfd.carcaca.nota.passos": "O passo do fabricante, ou o de uma análise estrutural feita fora, em alguns lugares. A distância conta-se do "
                                  "começo do alvo, positiva no sentido do escoamento, e o passo é o de uma tira até a seguinte na linha de centro. "
                                  "Entre dois lugares ele muda em linha reta, e antes do primeiro e depois do último fica como neles. Com a tabela "
                                  "vazia vale o passo da tira.",
    "ui.cfd.carcaca.col.distancia": "Distância do começo do alvo [m]",
    "ui.cfd.carcaca.col.passo": "Passo [mm]",
    "ui.cfd.carcaca.adicionar": "Adicionar lugar",
    "ui.cfd.carcaca.inserir": "Inserir lugar",
    "ui.cfd.carcaca.remover": "Remover lugar",
    "ui.cfd.carcaca.importar": "Importar o passo da carcaça",
    "ui.cfd.carcaca.csv_lido": "{n} lugares lidos de {caminho}. As colunas do arquivo são s, em metros, e pitch, em milímetros.",
    # ---- as entradas e a aba Results ----
    "ui.cfd.carcaca.ent.exata": "Carcaça exata na malha",
    "ui.cfd.carcaca.ent.do_riser": "a da análise do riser",
    "ui.cfd.carcaca.ent.falta": "não informados",
    "ui.cfd.carcaca.ent.passo_em": "Passo a {s} m do começo do alvo:",
    "ui.cfd.carcaca.conf.passo_menor": "Menor passo da carcaça no corte, na linha de centro [mm]",
    "ui.cfd.carcaca.conf.passo_maior": "Maior passo da carcaça no corte, na linha de centro [mm]",
    "ui.cfd.carcaca.conf.folga_menor": "Menor folga entre duas tiras [mm]",
    "ui.cfd.carcaca.conf.folga_maior": "Maior folga entre duas tiras [mm]",
    "ui.cfd.carcaca.conf.vao": "Fundo do vão entre duas tiras [mm]",
    "ui.cfd.carcaca.conf.tiras": "Tiras no alvo [-]",
    "ui.cfd.num.atrito_queda": "Fator de atrito no trecho de entrada, pela queda de pressão [-]",
    "ui.cfd.num.atrito_regra": "Fator de atrito de um tubo com a rugosidade da regra prática, D/250 [-]",
    "ui.cfd.carcaca.no_disco": "Maior erosão no alvo, num disco de {d} mm [{u}]",
    "ui.cfd.carcaca.no_disco_erro": "Erro estatístico da maior erosão no alvo, num disco de {d} mm [%]",
    "ui.cfd.carcaca.fator": "Fator de geometria da carcaça pelo CFD, num disco de {d} mm [-]",
    "ui.cfd.carcaca.fator_base": "Fator de geometria da carcaça, na análise de erosão [-]",
    "ui.cfd.carcaca.empirico": "O modelo empírico da análise de base, com o fator de geometria da carcaça ({gf}), dá {valor} mm/ton, e sem ele, {liso}. O "
                               "CFD dá, no alvo, {no_duto} mm/ton num disco de {d_duto} mm, {fator_duto} vezes o modelo sem o fator, e {pico} mm/ton no "
                               "disco de {d_tira} mm da tira, {fator_tira} vezes. A erosão junta-se na borda da tira, e um disco menor mostra-a maior: "
                               "o modelo compara-se com o disco de {d_duto} mm, o da página Areia.",
    "aviso.cfd.pico_fora_na_tira": "O ponto de maior erosão está fora do alvo, a {s} m da entrada. A malha das tiras é a mesma ali. O fator de geometria "
                                   "e a perda em cada parte da tira contam só o alvo.",
    # ---- a erosão de cada parte da tira ----
    "ui.cfd.carcaca.parte.gancho": "gancho",
    "ui.cfd.carcaca.parte.face": "face de dentro",
    "ui.cfd.carcaca.parte.dobra": "dobra para a alma",
    "ui.cfd.carcaca.parte.alma": "alma",
    "ui.cfd.carcaca.parte.fundo": "fundo do vão",
    "ui.cfd.carcaca.lugar": "{s} m, {parte}",
    "ui.cfd.carcaca.onde": "Parte da tira",
    "ui.log.cfd.erodido_carcaca": "Erosão de {nome}: {fim}. Pico: {pico} mm/ton, com erro de {erro} %, a {s} m da entrada. Parte da tira: {parte}.",
    "ui.graf.cfd.parte_texto_carcaca": "Perda em cada parte da tira da carcaça, no alvo. O modelo empírico, com o fator de geometria da carcaça: "
                                       "{empirico} mm/ton.",
    "ui.graf.cfd.erosao_na_tira": "Parte da tira em que está o pico: {parte}. As curvas somam todas as partes; a erosão de cada uma está em Erosão: "
                                  "cada parte.",
    # ---- os avisos ----
    "aviso.cfd.carcaca_camadas": "Com a carcaça exata, o número de camadas junto da parede sai da folga do vão, e as {n} pedidas não valem.",
    "aviso.cfd.disco_na_tira": "O disco da erosão tem {disco} mm, e a volta da tira que recebe o escoamento cabe num de {volta} mm: a média apanha "
                               "também a parede ao lado, e o pico fica abaixo do que ele é ali.",
    # ---- o que impede a malha ----
    "erro.cfd.carcaca_distancia": "Lugar {n} da tabela do passo: a distância ({valor} m) passa de {maximo} m.",
    "erro.cfd.carcaca_ordem": "Lugar {n} da tabela do passo: a distância ({valor} m) tem de ser maior que a do lugar anterior ({anterior} m).",
    "erro.cfd.carcaca_passo": "Lugar {n} da tabela do passo: o passo ({valor} mm) tem de ser maior que zero e no máximo {maximo} mm.",
    "erro.cfd.carcaca_texto": "Lugar {n} da tabela do passo: \"{texto}\" não é um número. Use o ponto decimal.",
    "erro.cfd.carcaca_sem_espessura": "Informe a espessura da camada da carcaça para guardar os dados dela.",
    "erro.cfd.carcaca_sem_dados": "Faltam a espessura e os dados da tira da carcaça. Informe-os na página \"Carcaça\", ou desligue a carcaça exata.",
    "erro.cfd.carcaca_sem_dados_no_riser": "A camada da carcaça da análise do riser não tem os dados da tira. Informe-os naquela análise, em "
                                           "\"Dados da camada…\", ou desligue a carcaça exata.",
    "erro.cfd.carcaca_falta": "Falta {param} (medidas da tira que faltam: {n}), e sem todas elas a carcaça exata não entra na malha.",
    "erro.cfd.carcaca_folga": "A {s} m do começo do alvo a folga entre duas tiras seria de {folga} mm, e o intertravamento só deixa de {minimo} a {maximo} mm. "
                              "Confira o raio da curva, o passo ali e os limites da folga.",
    "erro.cfd.carcaca_vao": "Com a folga de {folga} mm num passo de {passo} mm, a boca do vão entre duas tiras não deixa lugar para a malha.",
    "erro.cfd.carcaca_grao": "O grão tem {d} µm, e o vão entre duas tiras só deixa passar um de até {maximo} µm: a conta das partículas não vale ali.",
    "erro.cfd.carcaca_curta": "O corte tem {comprimento} m, e a carcaça exata precisa de pelo menos {minimo} m. Alongue o trecho antes ou depois do alvo.",
    "erro.cfd.carcaca_faces": "A malha teria {n} milhões de faces na parede, e o máximo é {maximo} milhões. Confira o passo da carcaça e aumente o "
                              "lado das faces nas tiras.",
    "erro.cfd.recuo_com_carcaca": "A parede que recua não se calcula com a carcaça exata. Use a malha de furo liso, ou compare a erosão desta análise com a "
                                  "espessura da tira.",
    "des3d.nota.cfd_fechos_do_vao": "Em cinzento, as paredes que fecham as duas pontas do vão, que o duto não tem: as células ali são muito maiores, e o "
                                    "y⁺ delas esconderia o das tiras.",
    "des.nota.cfd_secao_carcaca": "O plano da seção atravessa a hélice da tira: dar a volta no desenho é andar ao longo do perfil dela, e por isso o vão "
                                  "abre de um lado e fecha do outro.",
    "des.nota.cfd_metal": "Em cinzento, o metal da tira, com a forma exata. O fim do vão, que estreita até o gancho encostar na tira vizinha, não tem "
                          "malha.",
    "des.nota.cfd_metal_sem_largura": "Sem a largura da tira não se sabe o comprimento dos braços dos ganchos, e eles não aparecem.",
    "ui.rel.fig.mapa_de_perto": "Mapa da erosão: em volta do ponto 1, com {largura} diâmetros de largura",
}
