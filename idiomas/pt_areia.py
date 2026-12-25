"""Textos em português da areia e da erosão por impacto do CFD (core/cfd/, execucao/simular_areia.py, execucao/estudar_malha.py,
gui/dialogs/cfd_areia.py, gui/tipos/erosao_cfd.py, gui/graficos/erosao_cfd.py, gui/relatorio_cfd.py). As mesmas chaves e os mesmos campos
de en_areia.py e es_areia.py; idiomas/__init__.py junta esta tabela à de pt.py."""

TEXTOS: dict[str, str] = {
    # ---- a página Areia ----
    "ui.cfd.aba.areia": "Areia",
    "ui.cfd.areia.grupo.particulas": "Partículas",
    "ui.cfd.areia.particulas": "Partículas por rodada:",
    "ui.cfd.areia.rodadas": "Máximo de rodadas:",
    "ui.cfd.areia.erro_pct": "Erro estatístico do pico, até:",
    "ui.cfd.areia.espalhamento": "Espalhamento do diâmetro (desvio padrão / d50):",
    "ui.cfd.areia.courant": "Passo máximo, em partes de uma célula:",
    "ui.cfd.areia.turbulencia": "Dispersão pela turbulência:",
    "ui.cfd.areia.turbulencia_marca": "incluída",
    "ui.cfd.areia.posicao": "Posição do componente:",
    "ui.cfd.areia.posicao.deitado": "Deitado: entrada e curva na horizontal",
    "ui.cfd.areia.posicao.entra_subindo": "O fluido entra subindo",
    "ui.cfd.areia.posicao.entra_descendo": "O fluido entra descendo",
    "ui.cfd.areia.posicao.vira_para_cima": "Entra na horizontal e vira para cima",
    "ui.cfd.areia.posicao.vira_para_baixo": "Entra na horizontal e vira para baixo",
    "ui.cfd.areia.nota_particulas": "O diâmetro d50 e a densidade da areia são os da análise de base. Cada partícula leva a mesma massa. "
                                    "O programa lança uma rodada de cada vez e para quando o pico assenta: o erro estatístico dele, um "
                                    "desvio padrão, fica abaixo do limite, e metade das partículas dá o mesmo pico que todas.",
    "ui.cfd.areia.grupo.parede": "Ricochete na parede",
    "ui.cfd.areia.ricochete": "Modelo do ricochete:",
    "ui.cfd.areia.ricochete.constante": "Restituições constantes",
    "ui.cfd.areia.ricochete.grant_tabakoff": "Medido, com sorteio (Grant e Tabakoff)",
    "ui.cfd.areia.ricochete.forder": "Medido, sem sorteio (Forder)",
    "ui.cfd.areia.e_normal": "Restituição perpendicular à parede:",
    "ui.cfd.areia.e_paralela": "Restituição ao longo da parede:",
    "ui.cfd.areia.aspereza": "Aspereza da parede, desvio da inclinação dela:",
    "ui.cfd.areia.nota_parede": "O modelo diz com que parte da velocidade a partícula volta. Os dois medidos vêm de ensaios com areia em metal e "
                                "mudam com o ângulo do choque; o primeiro também sorteia cada choque, como nos ensaios. As restituições "
                                "constantes começam com os valores da referência de cálculo. A aspereza inclina a parede ao acaso em cada "
                                "choque: 0 é uma parede lisa, e em aço sem acabamento já se mediram 3.7°. Onde a areia ricocheteia muito, a "
                                "erosão depende muito disto tudo. Não o ajuste para a conta dar o valor de um ensaio de erosão.",
    "ui.cfd.areia.grupo.medida": "Medida da erosão",
    "ui.cfd.areia.disco_d": "Diâmetro do disco da média:",
    "ui.cfd.areia.nota_medida": "A erosão num ponto é a média num disco em volta dele, com pelo menos 10 % do diâmetro do tubo. Num lugar "
                                "menor, ela dependeria de poucos choques. Mudar o disco ou o material não pede outra simulação: os "
                                "choques estão guardados.",
    "ui.cfd.areia.grupo.estudo": "Estudo de malha",
    "ui.cfd.areia.razao_malha": "Cada malha mais grossa, tamanhos vezes:",
    "ui.cfd.areia.razao_primeira": "Cada malha mais grossa, primeira célula vezes:",
    "ui.cfd.areia.nota_estudo": "O estudo repete a conta em duas malhas mais grossas que a desta análise. Com as duas razões iguais, as "
                                "malhas são semelhantes, e o programa calcula a ordem de convergência e a incerteza da malha.",
    # ---- a página Erosão ----
    "ui.cfd.aba.erosao": "Erosão",
    "ui.cfd.areia.grupo.erosao": "Erosão desta análise",
    "ui.cfd.areia.erodir": "Calcular a erosão",
    "ui.cfd.areia.relatorio": "Gravar relatório…",
    "ui.cfd.areia.estudar": "Fazer o estudo de malha",
    "ui.cfd.areia.grupo.pontos": "Pontos de maior erosão",
    "ui.cfd.areia.nota_erosao": "As partículas andam no escoamento já calculado, em segundo plano: dá para fechar esta janela e continuar "
                                "a trabalhar. O mapa da erosão e as trajetórias aparecem na aba Modelo, e os gráficos, na aba Gráficos. "
                                "Parar guarda as rodadas que já acabaram.",
    "ui.cfd.areia.nao_calculada": "ainda não foi calculada",
    "ui.cfd.areia.calculando": "sendo calculada agora",
    "ui.cfd.areia.sem_conta": "Calcule a análise para ver em que pé está a erosão dela.",
    "ui.cfd.areia.sem_escoamento": "A erosão precisa do escoamento desta análise. Simule-o antes, na página Simular.",
    "ui.cfd.areia.de_outras": "calculada em {quando} com outras entradas ou com outro escoamento: calcule de novo para usar os "
                              "de agora",
    "ui.cfd.areia.outra_medida": "os choques de {quando} servem, mas o material ou o disco da média mudou: calcule de novo, que leva "
                                 "segundos",
    "ui.cfd.areia.fim.assentou": "o pico assentou com {n} partículas, em {quando}",
    "ui.cfd.areia.fim.esgotou": "o pico não assentou: acabaram as rodadas, com {n} partículas, em {quando}. Continuar lança "
                                "mais",
    "ui.cfd.areia.fim.parou": "o pico não assentou: foi parada com {n} partículas, em {quando}. Continuar lança mais",
    "ui.cfd.areia.fim.interrompido": "interrompida no meio de uma conta começada em {quando}, com {n} partículas "
                                     "aproveitáveis. Continuar parte delas",
    "ui.cfd.areia.andamento": "rodada {rodada} de no máximo {ultima}: {lancadas} de {total} partículas lançadas, {fora} já saíram, {tempo}",
    "ui.cfd.areia.ate_agora": "com {n} partículas, o pico é {pico} mm/ton, com erro de {erro} %",
    "ui.cfd.areia.barra": "rodada {rodada} de no máximo {ultima}, {fora} de {total} partículas já saíram",
    "ui.cfd.areia.barra_malha": "malha {i} de {n}",
    "ui.cfd.areia.apagar_titulo": "Apagar a erosão calculada",
    "ui.cfd.areia.apagar_texto": "{nome} já tem uma erosão no disco: {resumo}. Isto a apaga, e o estudo de malha e a parede que "
                                 "recua dela também. Continuar? Para guardar as duas, duplique a análise antes.",
    "ui.cfd.areia.empirico": "O modelo empírico da análise de base dá {valor} mm/ton no alvo. A coluna CFD / empírico é a erosão do CFD "
                             "dividida por ele.",
    "ui.cfd.areia.nota_pontos": "s é a distância à entrada, na linha de centro. A volta é o ângulo em volta do tubo, contado do lado de "
                                "fora da curva ou do tê; sem nenhum no corte, de uma direção fixa da seção. Num choke, em vez de s vem a "
                                "parte dele e a altura z, contada do meio da galeria e positiva para longe da saída, e a volta é em torno do "
                                "eixo da gaiola, do lado da entrada. A aba Resultados dá também o lugar em x, y e z.",
    "ui.cfd.areia.nao_se_compara": "fora do alvo",
    "ui.cfd.areia.na_cega": "{s}, na perna cega",
    "ui.cfd.areia.sem_erosao": "nenhuma: as partículas não tiraram parede",
    "ui.cfd.areia.col.ponto": "Ponto",
    "ui.cfd.areia.col.mm_ton": "mm/ton",
    "ui.cfd.areia.col.mm_ano": "mm/ano",
    "ui.cfd.areia.col.erro": "Erro [%]",
    "ui.cfd.areia.col.choques": "Choques",
    "ui.cfd.areia.col.angulo": "Ângulo [°]",
    "ui.cfd.areia.col.velocidade": "Velocidade [m/s]",
    "ui.cfd.areia.col.vezes": "CFD / empírico",
    "ui.cfd.areia.col.s": "s [m]",
    "ui.cfd.areia.col.volta": "Volta [°]",
    "ui.cfd.areia.col.malha": "Malha",
    "ui.cfd.areia.col.celulas": "Células",
    "ui.cfd.areia.col.h1": "Primeira célula [µm]",
    "ui.cfd.areia.col.lugar_s": "Pico a [m]",
    "ui.cfd.areia.col.atrito": "Fator de atrito",
    # ---- o estudo de malha ----
    "ui.cfd.areia.estudo.da_analise": "A da análise",
    "ui.cfd.areia.estudo.grossa": "Mais grossa {n}",
    "ui.cfd.areia.estudo.malha": "Malha {i} de {n}: {celulas} células",
    "ui.cfd.areia.estudo.pico": "{n} células: {pico} mm/ton",
    "ui.cfd.areia.estudo.fazendo": "sendo feito agora",
    "ui.cfd.areia.estudo.nenhum": "Ainda não foi feito. Ele gera e simula duas malhas mais grossas, em pastas ao lado da desta "
                                    "análise; com a areia num escoamento que muda no tempo, simula-o em cada uma.",
    "ui.cfd.areia.estudo.de_outras": "O estudo que está no disco é de outras entradas ou de outra erosão. Faça-o de novo.",
    "ui.cfd.areia.estudo.parcial": "Estudo pela metade: {n} de {total} malhas. Fazer o estudo continua de onde ele parou.",
    "ui.cfd.areia.estudo.roache": "Ordem de convergência {ordem}. O valor para onde o pico vai é {extrapolado} mm/ton, e a incerteza da "
                                  "malha da análise é de {indice} %.",
    "ui.cfd.areia.estudo.dispersao": "Os três picos não vão para um valor só: a diferença entre o maior e o menor é {valor} % do pico da "
                                     "análise.",
    "ui.cfd.areia.estudo.no_ruido": "A diferença entre as duas malhas mais finas é do tamanho do erro estatístico das duas: não se "
                                    "distingue do acaso.",
    # ---- os números ----
    "ui.cfd.disco.situacao_erosao": "Erosão no disco",
    "ui.cfd.sec.erosao": "Erosão por impacto",
    "ui.cfd.sec.ponto_erosao": "Erosão: ponto {n}",
    "ui.cfd.sec.estudo_particulas": "Erosão: número de partículas",
    "ui.cfd.sec.estudo_malha": "Erosão: estudo de malha",
    "ui.cfd.areia.num.lancadas": "Partículas lançadas",
    "ui.cfd.areia.num.dentro": "Partículas que não saíram",
    "ui.cfd.areia.num.impactos": "Choques em toda a parede",
    "ui.cfd.areia.num.no_fundo": "Partículas a mais no fundo do tubo que no teto, à entrada do alvo [%]",
    "ui.cfd.areia.num.disco": "Diâmetro do disco da média [mm]",
    "ui.cfd.areia.num.media": "Perda média na parede do alvo",
    "ui.cfd.areia.num.empirico": "Perda pelo modelo empírico, no alvo",
    "ui.cfd.areia.num.celula_grao": "Primeira célula na parede / d50 [-]",
    "ui.cfd.areia.num.pico": "Pico da erosão",
    "ui.cfd.areia.num.erro_pico": "Erro estatístico do pico [%]",
    "ui.cfd.areia.num.com_particulas": "Pico com {n} partículas",
    "ui.cfd.areia.num.pico_e_erro": "{pico} mm/ton, com erro de {erro} %",
    "ui.cfd.areia.num.perda": "Perda",
    "ui.cfd.areia.num.vezes": "CFD / modelo empírico [-]",
    "ui.cfd.areia.num.erro": "Erro estatístico [%]",
    "ui.cfd.areia.num.s": "Distância à entrada, na linha de centro [m]",
    "ui.cfd.areia.num.volta": "Ângulo em volta do tubo [°]",
    "ui.cfd.areia.num.lugar": "Lugar, {eixo} [m]",
    "ui.cfd.areia.num.choques": "Choques no disco",
    "ui.cfd.areia.num.angulo": "Ângulo médio dos choques [°]",
    "ui.cfd.areia.num.velocidade": "Velocidade média dos choques [m/s]",
    "ui.cfd.areia.num.primeiros": "Parte da erosão dos primeiros choques [%]",
    "ui.cfd.areia.num.maior": "Parte da erosão da partícula que mais tirou [%]",
    "ui.cfd.areia.num.celulas": "células",
    "ui.cfd.areia.num.h1": "primeira célula [µm]",
    "ui.cfd.areia.num.lugar_s": "distância do pico à entrada [m]",
    "ui.cfd.areia.num.ordem": "Ordem de convergência [-]",
    "ui.cfd.areia.num.extrapolado": "Valor para onde o pico vai [mm/ton]",
    "ui.cfd.areia.num.indice": "Incerteza da malha da análise [%]",
    "ui.cfd.areia.num.dispersao": "Diferença entre o maior e o menor pico [%]",
    # ---- os passos ----
    "ui.cfd.passo.semear": "preparar a areia",
    "ui.cfd.passo.lancar": "lançar as partículas",
    "ui.cfd.passo.medir_erosao": "medir a erosão",
    "ui.cfd.passo.caminhos": "calcular as trajetórias",
    # ---- os gráficos ----
    "ui.graf.tipo.cfd_erosao_ao_longo": "Erosão: ao longo do tubo",
    "ui.graf.tipo.cfd_erosao_particulas": "Erosão: número de partículas",
    "ui.graf.tipo.cfd_erosao_malha": "Erosão: estudo de malha",
    "ui.graf.cfd.sem_erosao": "Esta análise não tem uma erosão calculada com as entradas de agora. Ela se calcula na página Erosão da "
                              "janela dela.",
    "ui.graf.cfd.sem_estudo_malha": "Esta análise não tem um estudo de malha com as entradas de agora. Ele se faz na página Erosão da "
                                    "janela dela.",
    "ui.graf.cfd.erosao_eixo": "Perda [mm/ton]",
    "ui.graf.cfd.erosao_maior": "Maior em volta do tubo",
    "ui.graf.cfd.erosao_media": "Média em volta do tubo",
    "ui.graf.cfd.erosao_empirica": "Modelo empírico, no alvo",
    "ui.graf.cfd.erosao_empirica_longe": "Modelo empírico, no alvo: {valor} mm/ton, acima deste gráfico",
    "ui.graf.cfd.erosao_ao_longo_texto": "As duas linhas são de valores com a média no disco de {d} D. A faixa clara é o alvo, e os números "
                                         "são os pontos de maior erosão.",
    "ui.graf.cfd.erosao_na_cega": "Na perna cega, fora do gráfico: {pontos}.",
    "ui.graf.cfd.erosao_pico": "Pico: {pico} mm/ton, a {s} m da entrada. Modelo empírico: {empirico} mm/ton. O pico é {vezes} vezes ele.",
    "ui.graf.cfd.erosao_pico_so": "Pico: {pico} mm/ton, a {s} m da entrada.",
    "ui.graf.cfd.erosao_n": "Partículas",
    "ui.graf.cfd.erosao_particulas_texto": "O pico com cada parte das partículas. As barras são um desvio padrão; a faixa clara, o limite "
                                           "de {erro} % em volta do último.",
    "ui.graf.cfd.erosao_particulas_linha": "{n} partículas: {pico} mm/ton, com erro de {erro} %",
    "ui.graf.cfd.erosao_passo": "Tamanho das células, contra o da malha da análise [-]",
    "ui.graf.cfd.erosao_pico_malha": "Pico, com o erro estatístico",
    "ui.graf.cfd.erosao_indice": "Incerteza da malha da análise",
    "ui.graf.cfd.erosao_extrapolado": "Valor para onde o pico vai",
    "ui.graf.cfd.erosao_malha_texto": "O pico em cada malha. O 1 é a malha desta análise.",
    "ui.graf.cfd.erosao_malha_linha": "{n} células, primeira de {h1} µm: {pico} mm/ton, com erro de {erro} %",
    # ---- os desenhos ----
    "ui.des.cfd.mapa_erosao": "Erosão: mapa na parede em 3D",
    "ui.des.cfd.caminhos": "Erosão: trajetórias das partículas em 3D",
    "ui.des.titulo_cfd.mapa_erosao": "Erosão na parede em 3D. Alvo: {alvo}",
    "ui.des.titulo_cfd.caminhos": "Trajetórias das partículas em 3D. Alvo: {alvo}",
    "des.cfd.ponto_erosao": "Ponto {n}",
    "des.leg.cfd.erosao": "Perda por tonelada de areia",
    "des.leg.cfd.erosao_minima": "Menor perda no desenho",
    "des.leg.cfd.erosao_maxima": "Maior perda no desenho",
    "des.leg.cfd.velocidade_areia": "Velocidade das partículas",
    "des.leg.cfd.velocidade_areia_minima": "Menor velocidade no desenho",
    "des.leg.cfd.velocidade_areia_maxima": "Maior velocidade no desenho",
    "des3d.nota.cfd_mapa": "O valor de cada face da parede é a perda média num disco de {d} D em volta dela.",
    "des3d.nota.cfd_mapa_pontos": "Os pontos numerados são os de maior erosão, os mesmos da aba Resultados.",
    "des3d.nota.cfd_caminhos": "Os caminhos de {n} partículas. A parede do lado de quem olha não aparece.",
    # ---- os avisos ----
    "aviso.cfd.areia_escoamento": "O escoamento em que as partículas andaram não convergiu: a erosão vale tanto quanto ele. Continue a "
                                  "simulação do escoamento e calcule a erosão de novo.",
    "aviso.cfd.areia_dentro": "{n} partículas ({parte} %) ainda não tinham saído do tubo no fim da conta. Os choques que elas dariam não "
                              "estão na erosão.",
    "aviso.cfd.areia_nao_assentou": "O pico da erosão não assentou: com {n} partículas, o erro estatístico dele é {erro} %, e o limite é "
                                    "{maximo} %; ou metade das partículas ainda dá outro pico. Continue a conta.",
    "aviso.cfd.restituicao": "As restituições são {normal} perpendicular à parede e {paralela} ao longo dela. A referência de cálculo "
                             "recomenda de {de} a {ate} e {referencia}.",
    "aviso.cfd.areia_no_fundo": "{parte} % das partículas chegam ao alvo pelo fundo do tubo, a {v} m/s, com o fluido a {u} m/s. O que elas "
                                "gastam ali depende de quanto o ricochete as levanta da parede, e a areia que só raspa não conta na erosão: a "
                                "conta pode dar várias vezes menos que um ensaio. Compare-a com a do modelo empírico, com outro modelo de "
                                "ricochete e com a aspereza da sua parede.",
    "aviso.cfd.ricochetes": "{parte} % da erosão do pico vêm de partículas que já tinham batido no alvo. O ricochete pesa aí tanto quanto o "
                            "material: de um modelo para outro o pico pode mudar duas vezes ou mais. Confira quanto ele muda com outro "
                            "modelo de ricochete.",
    "aviso.cfd.janela_curta": "O pico muda cerca de {erro} % com o pedaço do escoamento no tempo em que as partículas andam, mais que os {maximo} % pedidos. "
                              "Mais partículas não mudam isso: aumente a janela, na página No tempo, continue a simulação e refaça a erosão.",
    "aviso.cfd.pico_fora": "O ponto de maior erosão está fora do alvo, a {s} m da entrada, onde a malha é mais grossa. Faça uma análise "
                           "com o alvo nesse lugar.",
    "aviso.cfd.areia_carga": "A areia pesa {parte} % do fluido. Com essa carga os grãos também batem uns nos outros, e a conta não inclui "
                             "isso: o pico dela tende a sair maior que o real.",
    "aviso.cfd.sem_estudo_malha": "Falta o estudo de malha. Sem ele não se sabe quanto a erosão depende da malha, e a referência de "
                                  "cálculo o diz indispensável.",
    "aviso.cfd.estudo_malha_parcial": "O estudo de malha está pela metade, com {n} malha(s) das três.",
    "aviso.cfd.estudo_malha_nao_inteiro": "No estudo de malha, o escoamento não convergiu ou o pico não assentou na(s) malha(s) {malhas}, "
                                          "contadas da mais fina: a comparação vale menos.",
    "aviso.cfd.malha_nao_converge": "O estudo de malha não mostra o pico indo para um valor: a diferença entre as malhas é {dispersao} %. "
                                    "Refine a malha e repita, ou use essa diferença como a incerteza.",
    # ---- os erros ----
    "erro.cfd.razoes_um": "As duas razões do estudo de malha são 1, e as três malhas seriam a mesma. Aumente pelo menos uma.",
    "erro.cfd.sem_escoamento": "Esta análise não tem um escoamento calculado com as entradas de agora. Simule-o antes, na página Simular.",
    "erro.cfd.grao_grande": "O grão é grande demais para este tubo: o raio dele ({raio} µm) passa da distância entre a parede e o núcleo da "
                            "malha ({altura} µm). A conta das partículas supõe um grão pequeno.",
    "erro.cfd.sem_erosao": "Esta análise não tem uma erosão calculada com as entradas de agora. Calcule-a antes.",
    "erro.cfd.estudo_sem_erosao": "Numa das malhas do estudo as partículas não tiraram parede, e não há um pico para comparar.",
    "erro.cfd.graos_nao_abre": "A conta das partículas não abriu: {motivo}",
    "erro.cfd.graos": "A conta das partículas parou com o código {codigo}. O texto inteiro está em {log}, e acaba assim:\n{final}",
    # ---- o painel Mensagens ----
    "ui.log.cfd.erodindo": "Erosão de {nome}: começou o lançamento de {n} partículas por rodada, até {rodadas} rodada(s), em {processos} "
                           "processo(s), em {pasta}.",
    "ui.log.cfd.erodido": "Erosão de {nome}: {fim}. Pico: {pico} mm/ton, com erro de {erro} %, a {s} m da entrada.",
    "ui.log.cfd.erodido_sem": "Erosão de {nome}: {fim}. As partículas não tiraram parede.",
    "ui.log.cfd.erosao_falhou": "Erosão de {nome}: a conta falhou. {motivo}",
    "ui.log.cfd.erosao_parada": "Erosão de {nome}: a conta parou antes de acabar a primeira rodada.",
    "ui.log.cfd.estudando": "Estudo de malha de {nome}: começou, com {n} malhas. As mais grossas ficam em pastas ao lado da análise, em "
                            "{pasta}.",
    "ui.log.cfd.estudado": "Estudo de malha de {nome}: {picos}.",
    "ui.log.cfd.estudo_alongou": "Estudo de malha de {nome}: numa malha mais grossa, {refluxo} % da vazão voltava pela saída, e o "
                                 "comprimento a jusante dela passou a {l} D.",
    "ui.log.cfd.estudo_falhou": "Estudo de malha de {nome}: falhou. {motivo}",
    "ui.log.cfd.estudo_parado": "Estudo de malha de {nome}: parado. As malhas que já acabaram ficam guardadas.",
    "ui.log.cfd.relatorio": "Relatório de {nome} gravado em {arquivo}.",
    "ui.log.cfd.relatorio_falhou": "Relatório de {nome}: não se conseguiu gravar {arquivo}. {motivo}",
    # ---- o relatório ----
    "ui.rel.titulo_salvar": "Gravar o relatório da erosão",
    "ui.rel.filtro": "PDF (*.pdf);;Página HTML (*.html)",
    "ui.rel.extensao": "O relatório se grava em .pdf ou .html, e não em {extensao}.",
    "ui.rel.titulo": "Erosão por impacto de areia: relatório do CFD",
    "ui.rel.projeto": "Projeto",
    "ui.rel.analise": "Análise",
    "ui.rel.data": "Relatório feito em",
    "ui.rel.modelo": "Versão do modelo de cálculo",
    "ui.rel.solver": "Solver do escoamento",
    "ui.rel.numeros": "Números",
    "ui.rel.casas": "com {n} casas decimais; o programa guarda o valor inteiro",
    "ui.rel.casas_todas": "com todas as casas decimais",
    "ui.rel.erosao": "Resultado",
    "ui.rel.avisos": "Avisos",
    "ui.rel.figuras": "Desenhos e gráficos",
    "ui.rel.fig.mapa": "Mapa da erosão na parede",
    "ui.rel.fig.caminhos": "Trajetórias das partículas",
    "ui.rel.sem_3d": "Não está neste relatório: esta tela não tem OpenGL.",
    "ui.rel.limites": "O que esta conta não inclui",
    "ui.rel.limite.geometria": "A parede não muda de forma enquanto se gasta. Uma perda grande muda o escoamento e os choques, e a taxa "
                               "deixa de valer.",
    "ui.rel.limite.particulas": "Os grãos não se quebram nem se gastam, e a forma deles só entra pelo arrasto de uma esfera e pelo modelo "
                                "da erosão.",
    "ui.rel.limite.fluido": "A areia é pouca: ela não muda o escoamento, e um grão não bate noutro. O fluido é um só, a mistura da "
                            "análise de base. Com gás e líquido separados no tubo, a areia vai por outro caminho.",
    "ui.rel.limite.permanente": "O escoamento é o permanente: onde ele oscila sozinho, a conta não segue a oscilação.",
    "ui.rel.limite.rebote": "O ricochete é o do modelo das entradas: o medido com areia numa chapa de metal, ou duas restituições iguais "
                            "em todo choque. Quando a areia bate muitas vezes antes do ponto de maior erosão, o pico depende muito dele. A "
                            "areia que escorrega pela parede sem saltar não gasta nada nesta conta. Num líquido, o filme entre o grão e a "
                            "parede amortece o choque, e a conta não o inclui.",
    "ui.rel.limite.modelo": "A perda de cada choque vem da mesma fórmula e do mesmo material da análise de base, e tem as faixas dela.",
    "ui.rel.limite.incerteza": "O erro estatístico e a incerteza da malha não incluem os erros dos modelos da turbulência, do ricochete e "
                               "da erosão. Compare com um ensaio sempre que houver um parecido.",
    "ui.rel.entradas": "Entradas",
    "ui.rel.malha": "Malha",
    "ui.rel.escoamento": "Escoamento",
}
