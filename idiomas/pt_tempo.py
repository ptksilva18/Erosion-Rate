"""Textos em português do escoamento no tempo do CFD (core/cfd/caso_tempo.py, execucao/simular_tempo.py, gui/dialogs/cfd_tempo.py,
gui/tipos/tempo_cfd.py, gui/graficos/tempo_cfd.py, gui/desenhos/vista_instantes.py). As mesmas chaves e os mesmos campos de en_tempo.py e
es_tempo.py; idiomas/__init__.py junta esta tabela à de pt.py."""

TEXTOS: dict[str, str] = {
    # ---- a página No tempo ----
    "ui.cfd.aba.tempo": "No tempo",
    "ui.cfd.tempo.grupo.entradas": "Escoamento no tempo",
    "ui.cfd.tempo.ligado": "Escoamento da areia:",
    "ui.cfd.tempo.ligado_marca": "muda no tempo",
    "ui.cfd.tempo.nota_ligado": "Sem a marca, a areia anda no escoamento permanente da página Simular. Com ela, o programa continua desse "
                                "permanente, agora no tempo, e a areia anda no escoamento que muda. Serve quando ele oscila sozinho, como num tê de "
                                "perna cega curta: aí o permanente não representa nenhum instante, nem a média deles.",
    "ui.cfd.tempo.courant": "Maior número de Courant:",
    "ui.cfd.tempo.voltas": "Voltas em cada passo:",
    "ui.cfd.tempo.descarte": "Começo que nunca conta:",
    "ui.cfd.tempo.janela": "Janela em que a areia anda:",
    "ui.cfd.tempo.quadro": "Gravar o escoamento a cada:",
    "ui.cfd.tempo.erro_pct": "Erro das médias, até:",
    "ui.cfd.tempo.duracao": "Avançar, no máximo:",
    "ui.cfd.tempo.nota_entradas": "O tempo mede-se em D/U: o que o fluido leva para andar um diâmetro do tubo. A simulação acaba quando a média da queda "
                                  "de pressão e a da tensão no alvo se sabem com o erro pedido e, depois do começo, já passou uma janela inteira. O "
                                  "número de Courant é quantas células o fluido atravessa num passo, no lugar em que atravessa mais: um menor segue "
                                  "melhor o que muda depressa, e demora mais. Com uma volta só, peça um perto de 1. O começo que nunca conta dá tempo a uma "
                                  "oscilação que nasce sozinha: até ela crescer, o escoamento fica quase parado, e as médias parecem já sabidas.",
    "ui.cfd.tempo.tamanho": "Nesta análise, D/U é {du} s, e o fluido leva {passagem} D/U para atravessar a geometria. A janela tem {n} instantes "
                            "gravados. Enquanto a simulação corre, ela ocupa até cerca de "
                            "{gb} GB no disco, e a areia, enquanto anda, mais cerca de {areia} GB.",
    "ui.cfd.tempo.grupo.simulacao": "Simulação no tempo desta análise",
    "ui.cfd.tempo.sem_conta": "Calcule a análise para ver em que pé está o escoamento no tempo. Simular também calcula.",
    "ui.cfd.tempo.desligado": "a areia desta análise anda no escoamento permanente",
    "ui.cfd.tempo.sem_permanente": "Primeiro simule o escoamento permanente, na página Simular: a simulação no tempo parte dele, também quando ele não "
                                   "converge.",
    "ui.cfd.tempo.nao_simulado": "ainda não foi simulado no tempo",
    "ui.cfd.tempo.simulando": "sendo simulado no tempo agora",
    "ui.cfd.tempo.de_outras": "simulado no tempo até {quando} com outras entradas ou a partir de outro permanente ({solver}): simule de novo",
    "ui.cfd.tempo.fim.assentou": "as médias assentaram em {tempo} D/U, em {quando} ({solver})",
    "ui.cfd.tempo.fim.esgotou": "as médias não assentaram: chegou ao máximo, em {tempo} D/U, em {quando} ({solver}). Continuar parte dali",
    "ui.cfd.tempo.fim.parou": "as médias não assentaram: foi parado em {tempo} D/U, em {quando} ({solver}). Continuar parte dali",
    "ui.cfd.tempo.fim.interrompido": "interrompido no meio de uma simulação começada em {quando} ({solver}). Continuar parte do último instante gravado "
                                     "que se aproveita",
    "ui.cfd.tempo.andamento": "{agora} de no máximo {ultimo} D/U",
    "ui.cfd.tempo.andamento_tempo": "{agora} de no máximo {ultimo} D/U, {segundos} s cada D/U, no máximo mais {falta}",
    "ui.cfd.tempo.medias": "Erro da média: {pressao} % na queda de pressão e {tensao} % na tensão no alvo, para no máximo {maximo} %. O começo, até "
                           "{comeco} D/U, não conta.",
    "ui.cfd.tempo.nota": "A simulação roda em segundo plano, como a do permanente. O gráfico tem os dois monitores desde o começo; a faixa clara é a "
                         "janela em que a areia anda.",
    "ui.cfd.tempo.apagar_titulo": "Apagar o escoamento no tempo",
    "ui.cfd.tempo.apagar_texto": "{nome} já tem um escoamento no tempo no disco: {resumo}. Isto o apaga, e a erosão calculada nele também, "
                                 "com a parede que recua. Continuar?",
    "ui.cfd.tempo.semeando": "instante {k} de {n} do escoamento pronto para a areia",
    "ui.cfd.passo.preparar_tempo": "escrever os arquivos do escoamento no tempo",
    "ui.cfd.passo.dividir_tempo": "dividir o escoamento entre os processos",
    "ui.cfd.passo.resolver_tempo": "resolver o escoamento no tempo",
    "ui.cfd.passo.juntar_tempo": "juntar os instantes dos processos",
    "ui.cfd.passo.medir_tempo": "medir as médias",
    # ---- no disco ----
    "ui.cfd.sec.tempo": "Escoamento no tempo no disco",
    "ui.cfd.disco.situacao_tempo": "Escoamento no tempo",
    "ui.cfd.tempo.num.ate": "Tempo simulado [D/U]",
    "ui.cfd.tempo.num.comeco": "Começo que não conta nas médias [D/U]",
    "ui.cfd.tempo.num.janela": "Janela em que a areia anda [D/U]",
    "ui.cfd.tempo.num.instantes": "Instantes gravados na janela",
    "ui.cfd.tempo.num.queda": "Queda de pressão, da entrada à saída, média no tempo [Pa]",
    "ui.cfd.tempo.num.tensao": "Tensão média na parede do alvo, média no tempo [Pa]",
    "ui.cfd.tempo.num.erro": "Erro dessa média [%]",
    "ui.cfd.tempo.num.desvio": "Quanto ela oscila em volta da média, um desvio padrão [%]",
    "ui.cfd.tempo.num.na_janela": "Quanto a média só da janela se afasta dela [%]",
    "ui.cfd.tempo.num.refluxo": "Vazão que volta pela saída, média no tempo [%]",
    "ui.cfd.tempo.num.desvio_p": "Pressão da entrada, média no tempo, acima da pedida [%]",
    "ui.cfd.tempo.num.erro_janela": "Erro do pico, medido entre os pedaços da janela [%]",
    # ---- o gráfico ----
    "ui.graf.tipo.cfd_no_tempo": "Escoamento no tempo: monitores",
    "ui.graf.cfd.tempo": "Tempo [D/U]",
    "ui.graf.cfd.sem_tempo": "Esta análise não tem um escoamento no tempo simulado com as entradas de agora. Ele se simula na página No tempo da janela "
                             "dela.",
    "ui.graf.cfd.sem_passos": "O solver ainda não fez nenhum passo.",
    "ui.graf.cfd.media_tempo": "média, com o erro dela",
    "ui.graf.cfd.tempo_texto": "Tempo de {agora} D/U, que são {segundos} s. A faixa clara é a janela em que a areia anda.",
    "ui.graf.cfd.tempo_sem_media": "As médias aparecem quando houver instantes que cheguem para elas.",
    "ui.graf.cfd.tempo_comeco": "As médias contam a partir de {comeco} D/U.",
    "ui.graf.cfd.tempo_linha": "{nome}: média de {media} Pa, com erro de {erro} %.",
    "ui.graf.cfd.tempo_arranque": "{nome}: fora da escala, no arranque (o primeiro D/U), de {minimo} a {maximo} Pa.",
    # ---- a aba Model ----
    "ui.des.cfd.tempo_instante": "Escoamento no tempo: velocidade num instante",
    "ui.des.cfd.tempo_media": "Escoamento no tempo: velocidade média",
    "ui.des.cfd.tempo_oscilacao": "Escoamento no tempo: quanto a velocidade oscila",
    "ui.des.titulo_cfd.tempo_instante": "Velocidade em volta do alvo num instante, no corte pelo eixo. Alvo: {alvo}",
    "ui.des.titulo_cfd.tempo_media": "Velocidade média no tempo em volta do alvo, no corte pelo eixo. Alvo: {alvo}",
    "ui.des.titulo_cfd.tempo_oscilacao": "Quanto a velocidade oscila em volta do alvo, no corte pelo eixo. Alvo: {alvo}",
    "ui.des.cfd.lendo": "Lendo os instantes do escoamento no tempo: {k} de {n}…",
    "ui.des.cfd.instante": "Instante {k} de {n}: {tempo} D/U, {segundos} s",
    "ui.des.cfd.andar": "Passar",
    "ui.des.cfd.parar": "Parar",
    "des.leg.cfd.velocidade_janela": "Velocidade",
    "des.leg.cfd.velocidade_janela_minima": "Menor velocidade em todos os instantes",
    "des.leg.cfd.velocidade_janela_maxima": "Maior velocidade em todos os instantes",
    "des.leg.cfd.velocidade_media": "Velocidade média no tempo",
    "des.leg.cfd.velocidade_media_minima": "Menor velocidade média no desenho",
    "des.leg.cfd.velocidade_media_maxima": "Maior velocidade média no desenho",
    "des.leg.cfd.oscilacao": "Oscilação da velocidade",
    "des.leg.cfd.oscilacao_minima": "Menor oscilação no desenho",
    "des.leg.cfd.oscilacao_maxima": "Maior oscilação no desenho",
    "des.nota.cfd_tempo_instante": "A escala de cores é a mesma em todos os instantes: vai da menor à maior velocidade da janela em que a areia anda.",
    "des.nota.cfd_tempo_media": "A média dos instantes gravados na janela em que a areia anda.",
    "des.nota.cfd_tempo_oscilacao": "O desvio padrão da velocidade em cada lugar, nos instantes gravados na janela em que a areia anda: onde é maior, o "
                                    "escoamento muda mais. Só conta o que a simulação mostra a mudar; a turbulência que o modelo representa não entra.",
    # ---- os avisos ----
    "aviso.cfd.tempo_comeco": "O começo que nunca conta dura {comeco} D/U, e o fluido leva {passagem} D/U para atravessar a geometria: quando as médias começam a "
                              "contar, perto da saída ainda há do escoamento de partida. Aumente esse começo, na página No tempo.",
    "aviso.cfd.tempo_janela_curta": "A janela em que a areia anda dura {janela} D/U, e o fluido leva {passagem} D/U para atravessar a geometria. As oscilações mais lentas do "
                                    "escoamento podem durar tanto quanto isso, e a erosão seria a de um momento, e não a média. Aumente a janela, na página No tempo: "
                                    "o valor de início é {inicio} D/U.",
    "aviso.cfd.tempo_nao_assentou": "As médias do escoamento no tempo não assentaram: o erro é de {pressao} % na queda de pressão e de {tensao} % na tensão "
                                    "no alvo, para no máximo {maximo} %, ou o começo ainda não passou. Continue a simulação, na página No tempo.",
    "aviso.cfd.tempo_janela": "A janela em que a areia anda não representa bem o escoamento: nela, a queda de pressão média está a {pressao} % da média inteira, e "
                              "a tensão no alvo, a {tensao} %, mais que os {maximo} % pedidos. Ele alterna mais devagar do que a janela dura. Aumente-a, na página "
                              "No tempo, e continue a simulação.",
    "aviso.cfd.tempo_refluxo": "No tempo, o fluido volta pela saída: {parte} % da vazão, em média. A saída está perto demais do que perturba o "
                               "escoamento. Aumente o comprimento a jusante, na página Comprimentos.",
    "aviso.cfd.tempo_pressao": "No tempo, a pressão média na entrada ficou {desvio} % longe da pedida, mais que {maximo} %: a densidade "
                               "e a vazão em massa também ficaram. "
                               "Continue a simulação com uma duração maior.",
    "aviso.cfd.tempo_pressao_cortada": "No tempo, a simulação teve de cortar a pressão em algum lugar da malha, em {parte} % do tempo que conta: ali ela saiu da "
                                       "faixa que a simulação aceita, e o escoamento e a erosão desses instantes não são de confiança. Baixe o maior número de "
                                       "Courant, na página No tempo, e simule de novo.",
    "aviso.cfd.tempo_energia": "No tempo, há um instante e um lugar da malha em que o fluido tem {vezes} vezes a energia com que entrou, a {velocidade} m/s. Sem uma "
                               "bomba, nenhum fluido a ganha: é um erro da simulação, que aparece quando o passo é grande demais para as células finas, e a "
                               "erosão dos grãos que passam ali não é de confiança. Baixe o maior número de Courant, na página No tempo, e simule de novo.",
    "aviso.cfd.tempo_courant": "O maior número de Courant é {courant}: acima de {maximo}, a pressão pode cair, nas células finas, a valores que não existem, com "
                               "jatos que nenhum fluido faz, ou a simulação divergir depois de muito tempo de cálculo. Baixe-o, na página No tempo.",
    "erro.cfd.tempo_janela": "A janela em que a areia anda ({janela} D/U) tem de ficar entre dois instantes gravados ({minimo} D/U) e o máximo que a simulação avança "
                             "({maximo} D/U).",
    "erro.cfd.tempo_nao_cabe": "O começo que nunca conta ({descarte} D/U) e a janela em que a areia anda ({janela} D/U), juntos, passam do máximo que a simulação avança "
                               "({duracao} D/U).",
    "erro.cfd.sem_espaco": "O disco de {pasta} tem {livre} GB livres, e este trabalho precisa de cerca de {precisa} GB enquanto corre. Libere espaço, escolha "
                           "outra pasta para os casos ou, na página No tempo, peça uma janela menor ou grave o escoamento a intervalos maiores.",
    # ---- o relatório ----
    "ui.rel.limite.no_tempo": "A areia anda no pedaço gravado do escoamento no tempo e, quando ele acaba, volta ao começo dele: o que muda mais "
                              "devagar do que a duração desse pedaço não entra. A turbulência que o modelo representa entra pela intensidade "
                              "dela, como no permanente.",
    # ---- o painel Mensagens ----
    "ui.log.cfd.tempo_simulando": "Escoamento no tempo de {nome}: começou a simulação de {n} células em {processos} processo(s), em {pasta}.",
    "ui.log.cfd.tempo_simulado": "Escoamento no tempo de {nome}: {fim}. Pasta: {pasta}.",
    "ui.log.cfd.tempo_falhou": "Escoamento no tempo de {nome}: a simulação falhou. {motivo}",
    "ui.log.cfd.tempo_parado": "Escoamento no tempo de {nome}: a simulação parou antes de haver instantes que cheguem para as médias.",
}
