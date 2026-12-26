"""Textos em português da simulação do escoamento do CFD (core/cfd/, execucao/simular.py, gui/dialogs/cfd_escoamento.py,
gui/tipos/escoamento_cfd.py, gui/graficos/escoamento_cfd.py). As mesmas chaves e os mesmos campos de en_escoamento.py e
es_escoamento.py; idiomas/__init__.py junta esta tabela à de pt.py."""

TEXTOS: dict[str, str] = {
    # ---- a página Escoamento ----
    "ui.cfd.aba.escoamento": "Escoamento",
    "ui.cfd.esc.grupo.modelo": "Escoamento",
    "ui.cfd.esc.modelo": "Modelo de turbulência:",
    "ui.cfd.esc.modelo.automatico": "Automático, pelo número de Reynolds",
    "ui.cfd.esc.modelo.k_omega_sst": "k-ω SST",
    "ui.cfd.esc.modelo.laminar": "Laminar",
    "ui.cfd.esc.rugosidade": "Rugosidade da parede (grão de areia equivalente):",
    "ui.cfd.esc.pressao": "Pressão absoluta:",
    "ui.cfd.esc.da_base": "a da análise de base",
    "ui.cfd.esc.nota_modelo": "O fluido é um só, a mistura da análise de base, com a densidade e a viscosidade dela. A rugosidade zero é "
                              "a parede lisa.",
    "ui.cfd.esc.grupo.fluido": "Fluido",
    "ui.cfd.esc.fluido": "A densidade:",
    "ui.cfd.esc.fluido.incompressivel": "Constante",
    "ui.cfd.esc.fluido.compressivel": "Muda com a pressão e a temperatura",
    "ui.cfd.esc.temperatura": "Temperatura:",
    "ui.cfd.esc.cp_gas": "Calor específico do gás:",
    "ui.cfd.esc.c_liquido": "Calor específico do líquido:",
    "ui.cfd.esc.nota_fluido": "A pressão e a temperatura são as da entrada do corte. Sem a marca \"informado\", valem as da base, quando ela as tem. "
                              "Com a densidade constante, a pressão só entra nas conferências do número de Mach e da mudança de densidade, "
                              "e o resto não se usa. Os calores específicos do começo são os do metano e da água.",
    "ui.cfd.esc.grupo.convergencia": "Quando a simulação acaba",
    "ui.cfd.esc.residuo": "Resíduo de cada equação, até:",
    "ui.cfd.esc.variacao": "Variação dos monitores, até:",
    "ui.cfd.esc.janela": "Janela dos monitores:",
    "ui.cfd.esc.iteracoes": "Máximo de iterações:",
    "ui.cfd.esc.unidade_iteracoes": "iterações",
    "ui.cfd.esc.nota_convergencia": "A simulação converge quando os resíduos ficam abaixo do limite e, na janela, três monitores param: a "
                                    "queda de pressão, a tensão média na parede do alvo e a vazão na saída. Uma simulação que chega ao "
                                    "máximo de iterações pode ser continuada.",
    "ui.cfd.esc.grupo.relaxacao": "Relaxação",
    "ui.cfd.esc.relaxacao_u": "Velocidade:",
    "ui.cfd.esc.relaxacao_p": "Pressão:",
    "ui.cfd.esc.relaxacao_k": "Turbulência:",
    "ui.cfd.esc.relaxacao_pc": "Pressão, se a densidade muda:",
    "ui.cfd.esc.relaxacao_rho": "Densidade, se ela muda:",
    "ui.cfd.esc.nota_relaxacao": "A parte da mudança que cada iteração aceita. Se a simulação diverge, ou se os resíduos sobem e descem sem "
                                 "cair, diminua a da pressão e a da velocidade: ela fica mais lenta e mais estável. Com os resíduos no "
                                 "alvo, o resultado quase não muda com elas.",
    "ui.cfd.esc.grupo.saida": "Refluxo na saída",
    "ui.cfd.esc.saida_passo": "Alongar a saída em:",
    "ui.cfd.esc.saida_tentativas": "Quantas vezes, no máximo:",
    "ui.cfd.esc.nota_saida": "Se o fluido volta pela saída, ela está perto demais do que perturba o escoamento. O programa alonga o tubo a "
                             "jusante, gera a malha de novo e continua do escoamento que já calculou. Com zero, ele só avisa.",
    "ui.cfd.esc.res.rho": "Densidade da mistura [kg/m³]",
    "ui.cfd.esc.res.mu": "Viscosidade da mistura [Pa·s]",
    "ui.cfd.esc.res.d": "Diâmetro na entrada [m]",
    "ui.cfd.esc.res.u": "Velocidade média na entrada [m/s]",
    "ui.cfd.esc.res.re": "Número de Reynolds na entrada [-]",
    "ui.cfd.esc.res.modelo": "Modelo de turbulência",
    "ui.cfd.esc.res.alfa": "Fração de gás [-]",
    "ui.cfd.esc.res.p": "Pressão absoluta [bara]",
    "ui.cfd.esc.res.t": "Temperatura na entrada [°C]",
    "ui.cfd.esc.res.m_sobre_z": "Massa molar do gás sobre o fator Z [kg/kmol]",
    "ui.cfd.esc.res.som": "Velocidade do som na entrada [m/s]",
    "ui.cfd.esc.res.mach": "Número de Mach no menor diâmetro [-]",
    "ui.cfd.esc.res.sem_pressao": "sem conta: falta a pressão",
    # ---- a página Simular ----
    "ui.cfd.aba.simular": "Simular",
    "ui.cfd.sim.grupo.processos": "Processos em paralelo",
    "ui.cfd.sim.processos": "Processos:",
    "ui.cfd.sim.maquina": "Este computador tem {nucleos} núcleos físicos, e esta malha se divide em até {maximo} processos. Sem a marca "
                          "\"informado\": {automatico}.",
    "ui.cfd.sim.medir": "Medir o melhor número",
    "ui.cfd.sim.nota_medir": "Mais processos nem sempre andam mais depressa. A medida roda as primeiras iterações com quatro números de "
                             "processos, numa cópia da malha, e escolhe o menor dos mais rápidos. Ela precisa da malha gerada, e do computador "
                             "sem outro programa pesado ao mesmo tempo.",
    "ui.cfd.sim.medindo_malha": "Medindo: preparando a cópia da malha.",
    "ui.cfd.sim.medindo": "Medindo com {n} processo(s).",
    "ui.cfd.sim.medida": "{n} processo(s): {segundos} s por iteração",
    "ui.cfd.sim.melhor": "Escolhido: {n} processo(s).",
    "ui.cfd.sim.nome_medida": "Medida dos processos em {nome}",
    "ui.cfd.sim.grupo.simulacao": "Escoamento desta análise",
    "ui.cfd.sim.simular": "Simular",
    "ui.cfd.sim.continuar": "Continuar",
    "ui.cfd.sim.recomecar": "Recomeçar do zero",
    "ui.cfd.sim.sem_conta": "Calcule a análise para ver em que pé está o escoamento dela. Simular também calcula.",
    "ui.cfd.sim.sem_projeto": "O projeto ainda não tem arquivo. Simular pergunta antes onde salvá-lo, porque a pasta do caso depende dele.",
    "ui.cfd.sim.simulando": "sendo simulado agora",
    "ui.cfd.sim.nao_simulado": "ainda não foi simulado",
    "ui.cfd.sim.de_outras": "simulado até {quando} com outras entradas ({solver}): simule de novo para usar as de agora",
    "ui.cfd.sim.fim.convergiu": "convergiu na iteração {n}, em {quando} ({solver})",
    "ui.cfd.sim.fim.esgotou": "não convergiu: chegou ao máximo de iterações, na {n}, em {quando} ({solver}). Continuar parte dela",
    "ui.cfd.sim.fim.parou": "não convergiu: foi parado na iteração {n}, em {quando} ({solver}). Continuar parte dela",
    "ui.cfd.sim.fim.interrompido": "interrompido no meio de uma simulação começada em {quando} ({solver}). Continuar parte da última "
                                   "gravação que se aproveita",
    "ui.cfd.sim.passo": "Passo {i} de {n}: {passo}",
    "ui.cfd.sim.parando": "Parando: o solver grava a iteração em que está e acaba.",
    "ui.cfd.sim.andamento": "iteração {i} de no máximo {n}",
    "ui.cfd.sim.andamento_tempo": "iteração {i} de no máximo {n}, {segundos} s cada uma, no máximo mais {falta}",
    "ui.cfd.sim.barra": "{nome}: {andamento}",
    "ui.cfd.sim.barra_parando": "{nome}: parando",
    "ui.cfd.sim.horas": "{h} h {m} min",
    "ui.cfd.sim.minutos": "{m} min {s} s",
    "ui.cfd.sim.segundos": "{s} s",
    "ui.cfd.sim.col.criterio": "Critério",
    "ui.cfd.sim.col.agora": "Agora",
    "ui.cfd.sim.col.alvo": "Limite",
    "ui.cfd.sim.residuo": "Resíduo: {nome}",
    "ui.cfd.sim.monitor.pressao": "Variação da queda de pressão",
    "ui.cfd.sim.monitor.tensao": "Variação da tensão no alvo",
    "ui.cfd.sim.monitor.vazao": "Vazão na saída contra a da entrada",
    "ui.cfd.sim.nota": "A simulação roda em segundo plano: dá para fechar esta janela e continuar a trabalhar. O andamento aparece na barra "
                       "de estado e na aba Gráficos, e o resultado, no painel Mensagens. Parar guarda o que já foi feito.",
    "ui.cfd.sim.apagar_titulo": "Apagar o escoamento calculado",
    "ui.cfd.sim.apagar_texto": "{nome} já tem um escoamento no disco: {resumo}. Isto o apaga, e a erosão calculada nele também, com a parede que "
                               "recua. Continuar? Para guardar os dois, duplique a análise antes.",
    "ui.cfd.passo.preparar": "escrever os arquivos do escoamento",
    "ui.cfd.passo.dividir": "dividir a malha entre os processos",
    "ui.cfd.passo.partir": "calcular o escoamento de partida",
    "ui.cfd.passo.resolver": "resolver o escoamento",
    "ui.cfd.passo.juntar": "juntar o resultado dos processos",
    "ui.cfd.passo.medir": "medir e conferir o resultado",
    "ui.cfd.fechar_espera": "Esperando o trabalho parar e largar os arquivos…",
    # ---- o escoamento no disco ----
    "ui.cfd.sec.fluido": "Fluido da simulação",
    "ui.cfd.sec.escoamento": "Escoamento no disco",
    "ui.cfd.disco.situacao_escoamento": "Escoamento no disco",
    "ui.cfd.num.media": "média",
    "ui.cfd.num.menor": "menor",
    "ui.cfd.num.maior": "maior",
    "ui.cfd.num.queda": "Queda de pressão, da entrada à saída [Pa]",
    "ui.cfd.num.velocidade": "Maior velocidade [m/s]",
    "ui.cfd.num.tensao": "Tensão na parede do alvo, {qual} [Pa]",
    "ui.cfd.num.pressao_maior": "Maior pressão, contada da saída [Pa]",
    "ui.cfd.num.pressao_menor": "Menor pressão, contada da saída [Pa]",
    "ui.cfd.num.y_mais": "y⁺ calculado na parede do alvo, {qual} [-]",
    "ui.cfd.num.atrito": "Fator de atrito no trecho de entrada [-]",
    "ui.cfd.num.atrito_tubo": "Fator de atrito de um tubo longo [-]",
    "ui.cfd.num.desvio_atrito": "Diferença entre os dois [%]",
    "ui.cfd.num.densidade": "Mudança de densidade que a pressão causaria [%]",
    "ui.cfd.num.mudanca": "Mudança de densidade no corte [%]",
    "ui.cfd.num.mach": "Maior número de Mach [-]",
    "ui.cfd.num.t_menor": "Menor temperatura [°C]",
    "ui.cfd.num.t_maior": "Maior temperatura [°C]",
    "ui.cfd.num.p_saida": "Pressão absoluta na saída [bara]",
    "ui.cfd.num.desvio_p": "Pressão da entrada, acima da pedida [%]",
    "ui.cfd.num.refluxo": "Vazão que volta pela saída [%]",
    "ui.cfd.num.sem_refluxo": "nenhuma",
    "ui.cfd.num.alongada": "Saída alongada: com {l} D a jusante, voltava pela saída [%]",
    "ui.cfd.num.aviso": "Aviso {n}",
    # ---- os gráficos ----
    "ui.graf.tipo.cfd_residuos": "Escoamento: resíduos",
    "ui.graf.tipo.cfd_monitores": "Escoamento: monitores",
    "ui.graf.tipo.cfd_ao_longo": "Escoamento: parede ao longo do tubo",
    "ui.graf.cfd.sem_conta": "Calcule a análise para ver o escoamento dela.",
    "ui.graf.cfd.sem_escoamento": "Esta análise não tem um escoamento calculado com as entradas de agora. Ele se simula na página Simular "
                                  "da janela dela.",
    "ui.graf.cfd.simulando": "O escoamento desta análise está sendo simulado. O gráfico começa com a primeira iteração.",
    "ui.graf.cfd.sem_iteracoes": "O solver ainda não fez nenhuma iteração.",
    "ui.graf.cfd.sem_resultado": "Este gráfico precisa do resultado: ele aparece quando a simulação acabar.",
    "ui.graf.cfd.iteracao": "Iteração",
    "ui.graf.cfd.residuo": "Resíduo [-]",
    "ui.graf.cfd.alvo_residuo": "limite",
    "ui.graf.cfd.eq.ux": "velocidade em x",
    "ui.graf.cfd.eq.uy": "velocidade em y",
    "ui.graf.cfd.eq.uz": "velocidade em z",
    "ui.graf.cfd.eq.p": "pressão",
    "ui.graf.cfd.eq.h": "energia",
    "ui.graf.cfd.eq.k": "k, a energia da turbulência",
    "ui.graf.cfd.eq.omega": "ω, a dissipação dela",
    "ui.graf.cfd.residuos_texto": "Iteração {iteracao}. O limite é {alvo}, e vale o maior resíduo das últimas {ultimas} iterações:",
    "ui.graf.cfd.residuo_linha": "{nome}: {valor}",
    "ui.graf.cfd.pressao_entrada": "Pressão na entrada, contada da saída",
    "ui.graf.cfd.tensao_alvo": "Tensão média no alvo",
    "ui.graf.cfd.monitores_texto": "Iteração {iteracao}. A faixa clara é a janela das últimas {janela} iterações, em que cada monitor pode "
                                   "variar até {variacao} %.",
    "ui.graf.cfd.monitor_linha": "{nome}: {valor} Pa",
    "ui.graf.cfd.pressao_parede": "Pressão na parede, contada da saída",
    "ui.graf.cfd.tensao_parede": "Tensão na parede",
    "ui.graf.cfd.s": "Distância da entrada, na linha de centro [m]",
    "ui.graf.cfd.ao_longo_texto": "Cada ponto é a média em volta do tubo, em uma camada de células. A faixa clara é o alvo.",
    "ui.graf.cfd.ao_longo_maior": "Maior tensão média: {tensao} Pa, a {s} m da entrada.",
    # ---- os desenhos ----
    "ui.des.cfd.campo_velocidade": "Escoamento: velocidade no corte",
    "ui.des.cfd.campo_pressao": "Escoamento: pressão no corte",
    "ui.des.cfd.campo_secao": "Escoamento: velocidade na seção",
    "ui.des.cfd.campo_tensao": "Escoamento: tensão na parede em 3D",
    "ui.des.cfd.campo_pressao_3d": "Escoamento: pressão na parede em 3D",
    "ui.des.cfd.campo_y_mais": "Escoamento: y⁺ na parede em 3D",
    "ui.des.titulo_cfd.campo_velocidade": "Velocidade em volta do alvo, no corte pelo eixo. Alvo: {alvo}",
    "ui.des.titulo_cfd.campo_pressao": "Pressão em volta do alvo, no corte pelo eixo. Alvo: {alvo}",
    "ui.des.titulo_cfd.campo_secao": "Velocidade na seção do meio do alvo. Alvo: {alvo}",
    "ui.des.titulo_cfd.campo_tensao": "Tensão na parede em 3D. Alvo: {alvo}",
    "ui.des.titulo_cfd.campo_pressao_3d": "Pressão na parede em 3D. Alvo: {alvo}",
    "ui.des.titulo_cfd.campo_y_mais": "y⁺ calculado na parede em 3D. Alvo: {alvo}",
    "des.leg.cfd.velocidade": "Velocidade",
    "des.leg.cfd.velocidade_minima": "Menor velocidade no desenho",
    "des.leg.cfd.velocidade_maxima": "Maior velocidade no desenho",
    "des.leg.cfd.pressao": "Pressão, contada da saída",
    "des.leg.cfd.pressao_minima": "Menor pressão no desenho",
    "des.leg.cfd.pressao_maxima": "Maior pressão no desenho",
    "des.leg.cfd.pressao_parede": "Pressão na parede, contada da saída",
    "des.leg.cfd.pressao_parede_minima": "Menor pressão na parede do desenho",
    "des.leg.cfd.pressao_parede_maxima": "Maior pressão na parede do desenho",
    "des.leg.cfd.tensao": "Tensão na parede",
    "des.leg.cfd.tensao_minima": "Menor tensão no desenho",
    "des.leg.cfd.tensao_maxima": "Maior tensão no desenho",
    "des.leg.cfd.y_calculado": "y⁺ no centro da primeira célula",
    "des.leg.cfd.y_calculado_minima": "Menor y⁺ no desenho",
    "des.leg.cfd.y_calculado_maxima": "Maior y⁺ no desenho",
    "des.nota.cfd_campo_corte": "Em escala, num plano que passa pelo eixo do tubo e por uma linha da malha. O valor de cada face "
                                "desenhada é a média das duas células que se encostam nela. Vermelho: a parede do alvo.",
    "des.nota.cfd_campo_esticado": "A linha de centro do alvo não cabe num plano que passe por uma linha da malha: ela aparece esticada, com "
                                   "a curva reta. O valor de cada face desenhada é a média das duas células que se encostam nela. "
                                   "Vermelho: a parede do alvo.",
    "des.nota.cfd_campo_secao": "O valor de cada face da seção é a média das duas camadas de células que se encostam nela.",
    "des.nota.cfd_campo_cortado": "No miolo da seção, o valor de cada face é a média das duas camadas de células que se encostam nela; junto das tiras, é o "
                                  "da célula que o plano corta.",
    "des.nota.cfd_pressao": "A pressão é a diferença para a da saída, sem o peso da coluna de fluido.",
    "des3d.nota.cfd_campo": "O campo é o calculado em cada face da parede.",
    # ---- os avisos ----
    "aviso.cfd.laminar_re_alto": "O número de Reynolds chega a {re} e o modelo escolhido é o laminar: acima de {maximo} o escoamento num tubo "
                                 "deixa de ser laminar.",
    "aviso.cfd.turbulento_re_baixo": "O número de Reynolds desce a {re} e o modelo é o turbulento: abaixo de {minimo} a turbulência ainda não "
                                     "está desenvolvida, e nem ele nem o laminar descreve bem o escoamento.",
    "aviso.cfd.sem_mach": "Não se sabe se a densidade do fluido pode ser tratada como constante, porque falta a pressão. Informe-a na "
                          "página Escoamento.",
    "aviso.cfd.mach": "O número de Mach da mistura chega a {mach}, acima de {maximo}: a densidade do fluido muda ao longo do escoamento, e a "
                      "simulação a trata como constante. Na página Escoamento há a opção em que ela muda.",
    "aviso.cfd.compressivel_sem_gas": "O fluido da análise de base não tem gás: a densidade dele não muda, e a simulação a trata como constante.",
    "aviso.cfd.massa_molar": "Com esta pressão e esta temperatura, a densidade do gás da análise de base dá uma massa molar sobre o fator de compressibilidade de {valor} kg/kmol. "
                             "Num gás natural ela fica entre {minimo} e {maximo}: confira a pressão, a temperatura e a densidade do gás.",
    "aviso.cfd.som_no_corte": "O gás chegaria à velocidade do som a {s} m da entrada do corte, que tem {comprimento} m, só com o atrito da parede: com esta "
                              "pressão na entrada, a vazão não deve passar. Confira a pressão, a vazão e os diâmetros.",
    "aviso.cfd.perto_do_som": "O número de Mach chega a {mach} só com o atrito da parede, e nesse lugar a vazão poderia crescer no máximo {folga} %. "
                              "As curvas, os tês e as quinas gastam parte dessa folga, e a vazão pode não passar.",
    "aviso.cfd.peso_do_fluido": "O peso do fluido mudaria a densidade dele em {valor} % entre o ponto mais baixo e o mais alto do corte, mais que os {maximo} % "
                                "aceitos, e a simulação não o conta. Um corte mais curto na vertical diminui essa diferença.",
    "aviso.cfd.transonico": "O número de Mach chega a {mach}: há um lugar em que o gás passa da velocidade do som, e a volta dele a uma velocidade menor é "
                            "um choque, que a malha espalha por algumas células.",
    "aviso.cfd.pressao_da_entrada": "A pressão na entrada ficou {desvio} % longe da pedida, mais que {maximo} %: continue a simulação.",
    "aviso.cfd.nao_assentou": "O escoamento não assentou: nas últimas {janela} iterações, a queda de pressão ainda variou {pressao} % e a tensão "
                              "média no alvo, {tensao} %. Os números e os desenhos são os da última iteração, e a seguinte daria outros. Continue a "
                              "simulação. Se a variação não cair, o próprio escoamento pode oscilar, como num tê de perna cega curta, e uma "
                              "simulação permanente não o representa.",
    "aviso.cfd.energia": "Num lugar da malha, o fluido tem {vezes} vezes a energia com que entrou, a {velocidade} m/s. Sem uma bomba, nenhum fluido a ganha: "
                         "é um erro da simulação, e o escoamento e a erosão perto dali não são de confiança. Veja se ela convergiu; se sim, refine a "
                         "malha, na página Malha, e simule de novo.",
    "aviso.cfd.refluxo": "O fluido volta pela saída: {parte} % da vazão. A saída está perto demais do que perturba o escoamento. Aumente o "
                         "comprimento a jusante ou deixe o programa alongá-lo, na página Escoamento.",
    "aviso.cfd.atrito": "O fator de atrito calculado no trecho de entrada ({calculado}) está a {desvio} % do de um tubo longo ({tubo}), mais "
                        "que os {maximo} % aceitos: a malha junto à parede não serve, ou a conta ainda não convergiu.",
    "aviso.cfd.y_calculado_baixo": "O y⁺ médio calculado na parede do alvo ({valor}) é menor que {minimo}: a primeira célula fica antes da "
                                   "região logarítmica. Aumente a altura dela.",
    "aviso.cfd.y_calculado_alto": "O y⁺ médio calculado na parede do alvo ({valor}) passa de {teto}, onde a região logarítmica acaba no "
                                  "lugar mais estreito. Diminua a altura da primeira célula.",
    "aviso.cfd.densidade": "A diferença de pressão calculada mudaria a densidade do fluido em {valor} %, mais que os {maximo} % aceitos: "
                           "a simulação a trata como constante. Na página Escoamento há a opção em que ela muda.",
    "aviso.cfd.sem_fluido": "Este escoamento não se simula. {motivo} O corte e os comprimentos continuam valendo.",
    # ---- os erros ----
    "erro.cfd.divergiu": "O escoamento divergiu na iteração {iteracao}: os valores cresceram sem limite. Diminua a relaxação da pressão e da "
                         "velocidade, na página Escoamento, e recomece. O texto do solver está em {log}.",
    "erro.cfd.compressivel_sem_pressao": "Falta a pressão na entrada: com a densidade que muda, informe-a na página Escoamento.",
    "erro.cfd.compressivel_sem_temperatura": "Falta a temperatura na entrada: com a densidade que muda, informe-a na página Escoamento.",
    "erro.cfd.compressivel_calor": "O calor específico da mistura a pressão constante, {cp} J/(kg·K), não passa do que a densidade do gás pede, {r} J/(kg·K): "
                                   "confira a densidade do gás, a pressão, a temperatura e os calores específicos.",
    "erro.cfd.entrada_sonica": "O fluido já entraria a {mach} vezes a velocidade do som: a vazão não passa por este tubo a esta pressão.",
    "erro.cfd.garganta_sonica": "A vazão não passa no lugar mais estreito: ele pede {pedida} vezes a vazão por área da entrada, e na velocidade do som cabem "
                                "{cabe}.",
    "erro.cfd.vazao_nao_passa": "A vazão não passa pelo corte: com a saída já à velocidade do som, a pressão da entrada subiu a "
                                "{entrada} bara, acima dos {pedida} bara "
                                "pedidos, e continuava subindo na iteração {iteracao}. Aumente a pressão ou diminua a vazão.",
    "erro.cfd.divergiu_no_tempo": "O escoamento no tempo divergiu em {instante} s: os valores cresceram sem limite. Diminua o número de Courant ou aumente as "
                                  "voltas de cada passo, e recomece. O texto do solver está em {log}.",
    "erro.cfd.sem_escoamento_no_tempo": "O escoamento no tempo desta análise ainda não foi simulado, ou é de outras entradas. Simule-o antes de lançar as "
                                        "partículas.",
    "erro.cfd.processos_demais": "{n} processos são demais para esta malha: ela se divide em até {maximo}.",
    "erro.cfd.sem_mpi": "O programa mpirun do solver não foi encontrado, e sem ele a simulação só roda em 1 processo. Instale o MPI do "
                        "solver ou escolha 1 processo.",
    "erro.cfd.sem_mpi_windows": "O MS-MPI não foi encontrado, e o solver não roda sem ele. Instale-o com o msmpisetup.exe da Microsoft.",
    "erro.cfd.medida_curta": "A medida com {n} processo(s) acabou depressa demais para se saber o tempo de uma iteração: numa malha deste "
                             "tamanho, qualquer número serve.",
    "erro.cfd.medir_sem_malha": "A medida roda na malha desta análise, e ela ainda não está pronta no disco. Gere-a antes, na página Gerar.",
    # ---- o painel Mensagens ----
    "ui.log.cfd.simulando": "Escoamento de {nome}: começou a simulação de {n} células em {processos} processo(s), em {pasta}.",
    "ui.log.cfd.simulado": "Escoamento de {nome}: {fim}. Pasta: {pasta}.",
    "ui.log.cfd.simulacao_falhou": "Escoamento de {nome}: a simulação falhou. {motivo}",
    "ui.log.cfd.simulacao_parada": "Escoamento de {nome}: a simulação parou antes de haver um resultado. O que havia antes dela no disco "
                                   "continua lá.",
    "ui.log.cfd.alongada": "Escoamento de {nome}: {refluxo} % da vazão voltava pela saída. O comprimento a jusante passou a {l} D, e a "
                           "simulação continua.",
    "ui.log.cfd.alongada_fora": "Escoamento de {nome}: a análise mudou desde o começo da simulação, e o comprimento a jusante dela ficou como "
                                "estava. O da simulação é {l} D.",
    "ui.log.cfd.medida": "Processos para o solver: {n}. Medidas: {medidas}.",
    "ui.log.cfd.medida_parada": "{nome}: interrompida.",
}
