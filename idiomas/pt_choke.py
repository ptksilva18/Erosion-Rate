"""Textos em português do choke na análise de CFD (core/cfd/caso_choke.py, core/cfd/guarnicao.py, core/cfd/choke/, gui/dialogs/cfd_choke.py,
gui/tipos/linhas_choke.py). As mesmas chaves e os mesmos campos de en_choke.py e es_choke.py; idiomas/__init__.py junta esta tabela à de pt.py."""

TEXTOS: dict[str, str] = {
    # ---- a janela ----
    "ui.cfd.aba.choke": "Choke",
    "ui.cfd.choke.grupo.corpo": "Corpo e saída",
    "ui.cfd.choke.grupo.gaiola": "Gaiola e janelas",
    "ui.cfd.choke.grupo.obturador": "Obturador",
    "ui.cfd.choke.altura": "Altura da galeria:",
    "ui.cfd.choke.l_furo": "Comprimento do furo abaixo da galeria:",
    "ui.cfd.choke.d_saida": "Diâmetro da linha de saída:",
    "ui.cfd.choke.alfa_saida": "Meio ângulo do cone da saída:",
    "ui.cfd.choke.d_furo": "Diâmetro interno da gaiola:",
    "ui.cfd.choke.n_janelas": "Janelas em cada fileira:",
    "ui.cfd.choke.n_fileiras": "Fileiras de janelas:",
    "ui.cfd.choke.d_janela": "Diâmetro de uma janela:",
    "ui.cfd.choke.passo": "Distância entre os centros de duas fileiras:",
    "ui.cfd.choke.base": "Do piso da galeria ao centro da primeira fileira:",
    "ui.cfd.choke.giro": "Ângulo entre a entrada e o centro de uma janela:",
    "ui.cfd.choke.abertura": "Abertura do obturador:",
    "ui.cfd.choke.nota.corpo": "O diâmetro da linha de entrada, o raio da gaiola por fora e a folga até o corpo são os da análise de erosão. "
                               "Sem a marca \"informado\", a altura da galeria também é a dela, e a linha de saída tem o diâmetro interno da "
                               "gaiola. O ângulo do cone só vale quando os dois diâmetros são diferentes.",
    "ui.cfd.choke.nota.gaiola": "As janelas são furos redondos e iguais, em fileiras uma em cima da outra e nos mesmos ângulos. A distância "
                                "entre fileiras só vale com mais de uma. Sem a altura da primeira, as fileiras ficam no meio da galeria.",
    "ui.cfd.choke.nota.obturador": "O obturador corre justo dentro da gaiola e tapa as janelas de cima para baixo. A abertura vai da borda "
                                   "de baixo da primeira fileira até a borda dele: com zero, o choke está fechado. As medidas são as do "
                                   "fabricante, e sem uma delas não há corte. Num choke, o escoamento é sempre simulado no tempo.",
    "ui.cfd.choke.falta": "não informado",
    "ui.cfd.choke.da_erosao": "a da análise de erosão",
    "ui.cfd.choke.no_meio": "as fileiras no meio da galeria",
    "ui.cfd.choke.a_do_furo": "o diâmetro interno da gaiola",
    "param.choke_d_furo": "o diâmetro interno da gaiola",
    "param.choke_n_janelas": "o número de janelas em cada fileira",
    "param.choke_d_janela": "o diâmetro das janelas",
    "param.choke_passo": "a distância entre as fileiras",
    "param.choke_abertura": "a abertura do obturador",
    "param.choke_l_furo": "o comprimento do furo abaixo da galeria",
    "param.choke_alfa_saida": "o ângulo do cone da saída",
    # ---- a aba Results e os desenhos ----
    "ui.cfd.peca.choke": "Choke",
    "ui.cfd.parede.choke": "Corpo, gaiola, janelas e furo do choke",
    "ui.cfd.choke.conf.d_corpo": "Diâmetro interno do corpo do choke [m]",
    "ui.cfd.choke.conf.area_aberta": "Área aberta das janelas [m²]",
    "ui.cfd.choke.conf.fileiras_abertas": "Área aberta, em fileiras inteiras [-]",
    "ui.cfd.choke.conf.u_janelas": "Velocidade média nas janelas abertas, com a densidade da entrada [m/s]",
    "ui.cfd.choke.conf.u_furo": "Velocidade média no furo, com a densidade da entrada [m/s]",
    "ui.cfd.choke.conf.cone": "Comprimento do cone da saída [m]",
    "des.leg.cfd.choke.d_corpo": "Diâmetro interno do corpo",
    "des.leg.cfd.choke.d_gaiola": "Diâmetro da gaiola por fora",
    "des.leg.cfd.choke.h_galeria": "Altura da galeria",
    "des.leg.cfd.choke.d_furo": "Diâmetro interno da gaiola",
    "des.leg.cfd.choke.d_janela": "Diâmetro de uma janela",
    "des.leg.cfd.choke.abertura": "Abertura do obturador",
    "des.leg.cfd.choke.area_aberta": "Área aberta das janelas",
    "des.nota.cfd_secao_choke": "A seção é um plano perpendicular ao eixo da gaiola, no meio da parte aberta da primeira fileira de janelas. "
                                "O escoamento chega pela esquerda.",
    "des3d.nota.cfd_choke": "O corpo do choke aparece cortado pela metade, para a gaiola (azul), as janelas (escuras) e o obturador (amarelo) "
                            "se verem. A espessura da parede dele é esquemática.",
    # ---- a erosão de cada parte ----
    "ui.cfd.choke.parte.entrada": "boca da entrada",
    "ui.cfd.choke.parte.corpo": "corpo",
    "ui.cfd.choke.parte.gaiola": "gaiola, por fora",
    "ui.cfd.choke.parte.janelas": "janelas",
    "ui.cfd.choke.parte.obturador": "obturador",
    "ui.cfd.choke.parte.furo": "furo",
    "ui.cfd.choke.lugar": "Parte do choke",
    "ui.cfd.choke.lugar.janela": "janela {janela} da fileira {fileira}, z {z} m",
    "ui.cfd.choke.lugar.altura": "{parte}, z {z} m",
    "ui.cfd.choke.volta": "Ângulo em volta do eixo da gaiola, do lado da entrada [°]",
    "ui.cfd.choke.fora_da_galeria": "fora da galeria",
    "ui.cfd.sec.partes": "Erosão: cada parte",
    "ui.cfd.choke.maior": "perda no ponto que mais perde",
    "ui.cfd.choke.media": "perda média",
    "ui.cfd.choke.choques": "choques",
    "ui.cfd.choke.empirico": "O modelo empírico da análise de base é o da galeria, entre o corpo e a gaiola, e dá {valor} mm/ton. Ali, o maior "
                             "ponto do CFD tem {galeria} mm/ton. A coluna CFD / empírico só vale para os pontos do corpo e da gaiola por fora.",
    "ui.log.cfd.erodido_choke": "Erosão de {nome}: {fim}. Pico: {pico} mm/ton, com erro de {erro} %. Parte do choke: {parte}.",
    "ui.graf.tipo.cfd_erosao_partes": "Erosão: cada parte",
    "ui.graf.cfd.parte_maior": "No ponto que mais perde",
    "ui.graf.cfd.parte_media": "Média da parte",
    "ui.graf.cfd.parte_empirica": "Modelo empírico, na galeria",
    "ui.graf.cfd.parte_texto": "Perda em cada parte do choke. O modelo empírico é o da galeria, entre o corpo e a gaiola: {empirico} mm/ton.",
    "ui.graf.cfd.parte_linha": "{parte}: {maior} mm/ton no ponto que mais perde, {media} mm/ton em média, {choques} choques.",
    "ui.graf.cfd.erosao_no_choke": "O corpo do choke não é um tubo e as curvas param nele. A erosão das partes dele está em "
                                   "Erosão: cada parte.",
    "ui.graf.cfd.erosao_pico_choke": "Pico: {pico} mm/ton, em {lugar}. Modelo empírico, na galeria: {empirico} mm/ton.",
    "ui.graf.cfd.ao_longo_choke": "O corpo do choke não é um tubo e as curvas param nele: a aba Modelo mostra a pressão e a tensão na parede "
                                  "dele.",
    # ---- os avisos ----
    "aviso.cfd.som_no_choke": "O gás chegaria à velocidade do som nas janelas ou no furo do choke: com esta pressão na entrada, a vazão não deve passar. "
                              "Confira a pressão, a vazão e a abertura do obturador.",
    "aviso.cfd.perto_do_som_choke": "Com o jato a encher as janelas abertas do choke, a vazão poderia crescer {folga} % até o gás chegar nelas à velocidade do "
                                    "som. O jato aperta depois da quina e pode encher só {cheio} % delas: há o risco de a vazão não passar, ou de haver "
                                    "ali um lugar mais rápido que o som, que a simulação não descreve bem.",
    "aviso.cfd.choke_quebra": "Um grão que passa por um choke pode quebrar, e os pedaços gastam menos cada um. A conta não tem isso: cada grão "
                              "atravessa o corte inteiro com o tamanho da entrada.",
    "aviso.cfd.choke_janela": "A janela em que a areia anda dura {janela} D/U. Num choke o escoamento muda devagar: no do projeto de exemplo, o pico da erosão "
                              "de uma janela de 100 D/U chegou a quase 1.5 vez o de outra, mais do que o erro entre os pedaços de uma janela diz. Use uma de "
                              "{longa} D/U, na página No tempo. Até com ela o pico pode errar uns 10 %.",
    # ---- o que impede o corte ou a malha ----
    "erro.cfd.choke_falta": "Falta {param} (medidas que faltam: {n}). Informe-as na página \"Choke\".",
    "erro.cfd.choke_parede": "O diâmetro interno da gaiola ({furo} mm) tem de ser menor que o de fora ({gaiola} mm).",
    "erro.cfd.choke_entrada": "A linha de entrada tem {d} mm e a galeria, {altura} mm de altura: a malha precisa de uma galeria de pelo menos "
                              "{minimo} mm.",
    "erro.cfd.choke_entrada_larga": "A linha de entrada ({d} mm) tem de ser mais estreita que o corpo do choke ({corpo} mm).",
    "erro.cfd.choke_janela_larga": "O diâmetro de uma janela ({d} mm) tem de ser menor que o interno da gaiola ({furo} mm).",
    "erro.cfd.choke_janelas_juntas": "Com {n} janelas de {d} mm em cada fileira, sobram {sobra} mm de parede entre duas delas, por dentro da "
                                     "gaiola. A malha precisa de {minimo} mm.",
    "erro.cfd.choke_fileiras_juntas": "A distância entre os centros de duas fileiras ({passo} mm) tem de ser de pelo menos {minimo} mm.",
    "erro.cfd.choke_fora_da_galeria": "As janelas ficam a {embaixo} mm do piso e a {em_cima} mm do teto da galeria, e a malha precisa de "
                                      "{minimo} mm.",
    "erro.cfd.choke_curso": "Com {valor} mm de abertura, o obturador passa do teto da galeria. A maior abertura é {maximo} mm.",
    "erro.cfd.choke_fresta": "Com {valor} mm de abertura, a borda do obturador para quase na borda das janelas da fileira {fileira}, e a "
                             "fresta não cabe na malha. Use uma abertura de até {antes} mm ou de {depois} mm para cima.",
    "erro.cfd.choke_quase_fechado": "Com {valor} mm de abertura, o choke está quase fechado: a fresta embaixo das janelas da primeira fileira não cabe na malha. "
                                    "Use uma abertura de {minimo} mm para cima.",
    "erro.cfd.choke_furo_curto": "O furo abaixo da galeria tem {valor} mm, e a malha precisa de pelo menos {minimo} mm.",
    "erro.cfd.choke_folga_estreita": "Entre a gaiola e o corpo do choke há {folga} mm, e a malha só põe {n} células ali: ela precisa de pelo menos {minimo}. Diminua o y⁺ ou a "
                                     "altura da primeira célula, que tem {h} mm, ou o tamanho das células do alvo.",
    "erro.cfd.choke_sem_linhas": "O programa não consegue traçar a malha da galeria com estas janelas. Afaste as janelas umas das outras ou "
                                 "diminua o tamanho das células do alvo.",
    "erro.cfd.choke_janela_h1": "A primeira célula das janelas ({h} mm) é alta demais para uma janela de {d} mm: o máximo é {maximo} mm. "
                                "Diminua o y⁺ ou a altura da primeira célula.",
}
