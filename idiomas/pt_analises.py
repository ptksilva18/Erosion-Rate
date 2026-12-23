"""Textos em português das análises de ensaio, de sonda, de gestão de areia e de diagnóstico de choke. As mesmas chaves
e os mesmos campos de en_analises.py e es_analises.py; idiomas/__init__.py junta esta tabela à de pt.py."""

TEXTOS: dict[str, str] = {
    # ---- os menus e os tipos ----
    "ui.acao.ensaio_material": "Nova análise de ensaio de material (K e n)…",
    "ui.acao.sonda_inversa": "Nova análise de vazão de areia pela sonda…",
    "ui.acao.gestao_areia": "Nova análise de gestão de areia…",
    "ui.acao.choke_diagnostico": "Nova análise de diagnóstico de falha de choke…",
    "ui.analise.tipo.ensaio_material": "Ensaio de material",
    "ui.analise.tipo.sonda_inversa": "Areia pela sonda",
    "ui.analise.tipo.gestao_areia": "Gestão de areia",
    "ui.analise.tipo.choke_diagnostico": "Diagnóstico de choke",
    "ui.graf.sem_conta": "Calcule esta análise ({tipo}) para ver o gráfico dela: Editar entradas…, depois Calcular.",
    "ui.des.nota_base": "O desenho é o do componente da análise de erosão base ({nome}).",
    "unidade.m3_ano": "m³/ano",
    # ---- o ensaio de material ----
    "ui.ens.titulo": "Ensaio de material: ajuste de K e n",
    "ui.ens.grupo.pontos": "Pontos do ensaio",
    "ui.ens.col.u_p": "U_p [m/s]",
    "ui.ens.col.e": "E [kg/kg]",
    "ui.ens.adicionar": "Adicionar velocidade",
    "ui.ens.inserir": "Inserir velocidade",
    "ui.ens.remover": "Remover velocidade",
    "ui.ens.nota_pontos": "Para cada velocidade de impacto U_p, a perda de massa do material dividida pela massa de "
                          "areia que o atingiu, E em kg/kg (1 mg/g = 0.001 kg/kg). Meça no ângulo em que F(α) = 1: 90° "
                          "num material frágil, perto de 35° num dúctil. Num dúctil, a perda a 90° serve para o n, mas "
                          "dá um K 40 % mais baixo que o certo. Use pelo menos três velocidades bem espaçadas (por "
                          "exemplo 20, 50 e 200 m/s), com a mesma areia e o mesmo ângulo. Ponto decimal, sem separador "
                          "de milhar.",
    "ui.ens.grupo.comparacao": "Comparação",
    "ui.ens.material": "Material da biblioteca:",
    "ui.ens.nota": "O n é a média das inclinações de ln E contra ln U_p entre velocidades vizinhas, e o K, a média de "
                   "E / U_p^n. O ajuste não muda a biblioteca de materiais. Uma análise de erosão usa este K e este n "
                   "quando o material dela é o Material do usuário e o K e o n vêm desta análise de ensaio.",
    "ui.ens.sec.ajuste": "Ajuste",
    "ui.ens.sec.ajustada": "Perda ajustada K·U_p^n [kg/kg]",
    "ui.ens.sec.razao": "Perda medida / ajustada [-]",
    "ui.ens.sec.razao_ref": "Perda medida / material da biblioteca [-]",
    "ui.ens.sec.local": "Expoente entre velocidades vizinhas [-]",
    "ui.ens.res.n": "Expoente de velocidade n [-]",
    "ui.ens.res.k": "Constante de erosão K [(m/s)^−n]",
    "ui.ens.res.n_ref": "n da biblioteca [-]: {material}",
    "ui.ens.res.k_ref": "K da biblioteca [(m/s)^−n]: {material}",
    "ui.ens.res.ponto": "U_p = {u!r} m/s",
    "ui.ens.res.par": "De {de!r} a {ate!r} m/s",
    "ui.ens.prop.u_p": "Ponto {n}, U_p:",
    "ui.ens.prop.e": "Ponto {n}, E:",
    "ui.graf.tipo.ensaio_curva": "Ensaio: perda contra a velocidade de impacto",
    "ui.ens.eixo_x": "Velocidade de impacto U_p [m/s]",
    "ui.ens.eixo_y": "Perda de massa E [kg/kg]",
    "ui.ens.leg.medida": "Ensaio",
    "ui.ens.leg.ajuste": "Ajuste K·U_p^n",
    "ui.ens.leg.ref": "Biblioteca: {material}",
    "ui.ens.graf.ajuste": "Ajuste: n = {n!r}, K = {k!r} (m/s)^−n, com ensaios de {inicio!r} a {fim!r} m/s.",
    "ui.ens.graf.ref": "Biblioteca, {material}: n = {n!r}, K = {k!r} (m/s)^−n. As duas curvas valem para F(α) = 1.",
    # ---- o material do usuário na análise de erosão ----
    "material.usuario": "Material do usuário",
    "ui.campo.mat_fonte": "K e n do material:",
    "ui.campo.mat_ensaio": "Análise de ensaio:",
    "ui.campo.mat_k": "Constante de erosão K:",
    "ui.campo.mat_n": "Expoente de velocidade n:",
    "ui.campo.mat_rho_t": "Densidade do material:",
    "ui.campo.mat_ductilidade": "Curva de ângulo F(α):",
    "ui.ero.mat_fonte.digitados": "digitados aqui",
    "ui.ero.mat_fonte.ensaio": "de uma análise de ensaio do projeto",
    "ui.ero.mat_sem_ensaio": "nenhuma no projeto",
    "ui.ero.ductilidade.ductil": "dúctil",
    "ui.ero.ductilidade.fragil": "frágil",
    "ui.ero.mat_nota": "O K é o do ângulo em que F(α) = 1: 90° num material frágil, perto de 35° num dúctil. Num dúctil, "
                       "um K medido a 90° dá uma erosão 40 % mais baixa que a certa. O K e o n valem para a areia do "
                       "ensaio.",
    "inter.n": "Expoente de velocidade do material n",
    "inter.rho_t": "Densidade do material ρ_t",
    "aviso.material.angulo": "O K do material do usuário tem de ser o do ângulo em que F(α) = 1 (perto de 35° num material "
                             "dúctil). Um K medido a 90° dá uma erosão 40 % mais baixa que a certa.",
    "aviso.material.fora_do_ensaio": "A velocidade de impacto {u_p!r} m/s está fora das velocidades do ensaio do material "
                                     "({inicio!r} a {fim!r} m/s): a perda nela é uma extrapolação do ajuste.",
    "aviso.material.angulo_fragil": "O K do material do usuário tem de ser o do ângulo em que F(α) = 1 (90° num material "
                                    "frágil). Um K medido a 30° dá um terço da erosão certa.",
    "aviso.modelo_so_aco_usuario": "Este modelo foi estabelecido para aço: confira se o material do usuário é um aço.",
    "aviso.agente_so_aco_usuario": "Para {agente}, só há orientação sobre aço: confira se o material do usuário é um aço.",
    # ---- a correção do tamanho do grão na curva ----
    "aviso.curva_correcao_grao": "A correção do tamanho do grão divide a erosão desta curva por {reducao!r}, como se a areia "
                                 "acompanhasse o fluido. Aqui um grão anda {parada_d!r} diâmetros antes de parar no fluido, e "
                                 "por isso bate na curva. Em ensaios publicados com ar e areia nesta condição, a erosão medida "
                                 "foi de 13 a 65 vezes a desta fórmula: o número mostrado pode estar muito abaixo do real.",
    # ---- as equações sem K: o tubo reto e o lado a jusante da solda ----
    "aviso.equacao_de_aco": "A equação deste componente é a de um tubo de aço e não usa o K do material. Com «{material}», "
                            "o número mostrado continua o do aço. À velocidade desta conta, a perda desse material é a de "
                            "um aço.",
    "aviso.equacao_de_aco_baixa": "A equação deste componente é a de um tubo de aço e não usa o K do material. Com "
                                  "«{material}», o número mostrado continua o do aço. Com o mesmo impacto, à velocidade "
                                  "desta conta, esse material perde mais espessura que o aço: a erosão esperada é maior que "
                                  "a mostrada.",
    "aviso.equacao_de_aco_alta": "A equação deste componente é a de um tubo de aço e não usa o K do material. Com "
                                 "«{material}», o número mostrado continua o do aço. Com o mesmo impacto, à velocidade "
                                 "desta conta, esse material perde menos espessura que o aço: a erosão esperada é menor que "
                                 "a mostrada.",
    "aviso.equacao_de_aco_fragil": "A equação deste componente é a de um tubo de aço e não usa o K do material. Com "
                                   "«{material}», o número mostrado continua o do aço. A perda de um material frágil muda "
                                   "com o ângulo do impacto de outro modo, e a equação não dá esse ângulo: o programa não "
                                   "diz para que lado o número erra.",
    "aviso.equacao_de_aco_usuario": "A equação deste componente é a de um tubo de aço e não usa o K do material: o número "
                                    "mostrado é o do aço. Confira se o material do usuário é um aço: se não é, o programa "
                                    "não diz para que lado o número erra.",
    "aviso.equacao_de_quartzo_baixa": "A equação deste componente é a da areia de quartzo e não usa o K do agente. Com "
                                      "{agente}, o aço erode mais que com quartzo (K = {k!r}, contra {k_quartzo!r}): num "
                                      "tubo de aço, a erosão esperada é maior que a mostrada.",
    "aviso.equacao_de_quartzo_alta": "A equação deste componente é a da areia de quartzo e não usa o K do agente. Com "
                                     "{agente}, o aço erode menos que com quartzo (K = {k!r}, contra {k_quartzo!r}): num "
                                     "tubo de aço, a erosão esperada é menor que a mostrada.",
    "erro.material.falta": "O material do usuário precisa de {nome}.",
    "erro.material.sem_ensaio": "Escolha a análise de ensaio de onde vêm o K e o n do material (crie uma em Ferramentas → "
                                "Nova análise de ensaio de material (K e n)…).",
    "erro.material.um_ensaio": "O K e o n do material têm de vir de exatamente uma análise de ensaio (a análise depende "
                               "de {n}).",
    "erro.material.ensaio_tipo": "O K e o n do material têm de vir de uma análise de ensaio de material do projeto.",
    "erro.material.ensaio_nao_calculado": "Faltam o K e o n do material: a análise de ensaio de onde eles vêm não está "
                                          "calculada (recalcule-a ou corrija as entradas dela) ou não foi escolhida.",
    # ---- a vazão de areia pela sonda ----
    "ui.sin.titulo": "Vazão de areia pela sonda de erosão",
    "ui.sin.sem_base": "O projeto ainda não tem análise de erosão de sonda: crie uma em Ferramentas → Nova análise de "
                       "erosão… com o componente Sonda intrusiva de erosão.",
    "ui.sin.nota_base": "Vêm da análise de erosão base: o tubo, o escoamento, a partícula, o material e o ângulo da "
                        "sonda. A carga de areia digitada na base não entra na conta: ela só se compara com a deduzida.",
    "ui.sin.grupo.medida": "Medida da sonda",
    "ui.sin.e_medida": "Perda de espessura medida:",
    "ui.sin.nota": "A areia deduzida é a que, na análise base, dá exatamente a perda medida. Não use o resultado com o "
                   "escoamento abaixo de 5 m/s: a distribuição da areia na seção do tubo fica incerta. A conta supõe a "
                   "areia distribuída por igual na seção: confira se a orientação do tubo e o trecho antes da sonda "
                   "permitem isso.",
    "ui.sin.sec.areia": "Areia deduzida",
    "ui.sin.sec.conferencia": "Conferência: a base com a areia deduzida",
    "ui.sin.res.areia": "Areia deduzida",
    "ui.sin.res.base": "Areia digitada na base",
    "ui.sin.res.razao": "Areia deduzida / digitada na base [-]",
    "ui.graf.tipo.sonda_curva": "Sonda: areia deduzida contra a velocidade",
    "ui.sin.leg.curva": "Areia que dá a perda medida",
    "ui.sin.leg.limite": "Menor velocidade para usar a sonda ({limite!r} m/s)",
    "ui.sin.graf.ponto": "Ponto de operação: V_m = {v!r} m/s, perda medida de {e!r} mm/ano, areia deduzida de {ton!r} "
                         "ton/ano.",
    "ui.sin.graf.nota": "A curva mantém a perda medida e a mistura da base e muda só a velocidade, com todas as vazões "
                        "na mesma proporção.",
    "ui.sin.graf.abaixo": "A velocidade da base está abaixo de {limite!r} m/s: a areia deduzida não deve ser usada.",
    # ---- a gestão de areia ----
    "ui.ges.titulo": "Gestão de areia",
    "ui.ges.aba.areia": "Areia aceitável",
    "ui.ges.aba.risco": "Risco e salvaguardas",
    "ui.ges.sem_base": "O projeto ainda não tem análise de erosão que sirva de base: crie uma em Ferramentas → Nova "
                       "análise de erosão…, com qualquer componente menos a sonda.",
    "ui.ges.nota_base": "Vêm da análise de erosão base: a perda por tonelada de areia do componente, a velocidade do "
                        "escoamento e a areia produzida hoje. Use o componente mais crítico da linha.",
    "ui.ges.grupo.erosao": "Erosão aceitável",
    "ui.ges.e_adm": "Sobre-espessura de erosão:",
    "ui.ges.vida": "Vida restante:",
    "ui.ges.nota_erosao": "Use a sobre-espessura que ainda resta hoje, sem a parte que a erosão já gastou, com a vida que "
                          "ainda falta.",
    "ui.ges.grupo.capacidade": "Capacidade de tratar a areia",
    "ui.ges.capacidade": "Capacidade:",
    "ui.ges.capacidade.nao_informada": "Não informada",
    "ui.ges.capacidade.por_ano": "Volume por ano",
    "ui.ges.capacidade.por_acumulo": "Volume acumulado entre remoções",
    "ui.ges.volume_ano": "Volume de areia por ano:",
    "ui.ges.volume_acumulo": "Volume aceito antes de remover:",
    "ui.ges.intervalo": "Intervalo entre remoções:",
    "ui.ges.rho_saturada": "Densidade da areia saturada de água:",
    "ui.ges.rho_agua": "Densidade da água:",
    "ui.ges.nota_capacidade": "O volume é o da areia assentada no vaso, saturada de água. A massa de areia seca sai do "
                              "balanço de volumes entre os grãos e a água. Se o vaso recebe outros poços ou linhas, "
                              "informe só a parte da capacidade que cabe a esta linha.",
    "ui.ges.grupo.risco": "Nível de risco",
    "ui.ges.risco_sem": "Sem as salvaguardas:",
    "ui.ges.risco_com": "Com as salvaguardas:",
    "ui.ges.risco.nao_avaliado": "Não avaliado",
    "ui.ges.risco.baixo": "Baixo",
    "ui.ges.risco.medio": "Médio",
    "ui.ges.risco.alto": "Alto",
    "ui.ges.nota_risco": "O nível de risco é a sua avaliação: ele depende das consequências de uma falha e dos critérios "
                         "da operação, que o programa não conhece. O programa só confere se as respostas combinam entre "
                         "si e com a classe de serviço calculada.",
    "ui.ges.grupo.salvaguardas": "Salvaguardas em uso",
    "ui.ges.salvaguarda.controle_mecanico": "Contenção mecânica da areia no poço",
    "ui.ges.salvaguarda.controle_drawdown": "Controle do diferencial de pressão do poço (drawdown)",
    "ui.ges.salvaguarda.elevacao_artificial": "Elevação artificial ajustada para a areia",
    "ui.ges.salvaguarda.teste_valvulas": "Teste periódico das válvulas críticas de segurança",
    "ui.ges.salvaguarda.monitor_areia": "Medição contínua da areia produzida",
    "ui.ges.salvaguarda.amostragem": "Amostragem pontual da areia produzida",
    "ui.ges.salvaguarda.modelo_erosao": "Cálculo de erosão com um modelo",
    "ui.ges.salvaguarda.monitor_erosao": "Medição contínua da erosão (sondas)",
    "ui.ges.salvaguarda.controle_velocidade": "Controle da velocidade do escoamento por cálculo",
    "ui.ges.salvaguarda.monitor_choke": "Acompanhamento do estado e da operação do choke",
    "ui.ges.salvaguarda.acumulo_vasos": "Medição da areia acumulada nos vasos",
    "ui.ges.salvaguarda.desareador": "Separador de areia na cabeça do poço ou na linha",
    "ui.ges.salvaguarda.remocao_vasos": "Remoção da areia dos vasos",
    "ui.ges.salvaguarda.velocidade_liquidos": "Controle da velocidade nas linhas de líquido tratado",
    "ui.ges.salvaguarda.pig": "Passagem de pig ou lavagem das linhas de produção",
    "ui.ges.salvaguarda.ndt_online": "Medição de espessura em operação",
    "ui.ges.salvaguarda.inspecao": "Inspeção programada",
    "ui.ges.sec.areia": "Areia aceitável",
    "ui.ges.sec.capacidade": "Capacidade",
    "ui.ges.sec.risco": "Risco e salvaguardas",
    "ui.ges.res.aceitavel": "Areia aceitável",
    "ui.ges.res.limite": "O que limita",
    "ui.ges.limite.erosao": "A erosão",
    "ui.ges.limite.capacidade": "A capacidade de tratar a areia",
    "ui.ges.limite.nenhum": "Nada limita",
    "ui.ges.res.atual": "Areia da análise base",
    "ui.ges.res.utilizacao": "Areia da base / aceitável [-]",
    "ui.ges.res.erosao": "Areia aceita pela erosão",
    "ui.ges.res.capacidade": "Areia aceita pela capacidade",
    "ui.ges.res.taxa": "Perda anual aceitável",
    "ui.ges.res.vida": "Vida com a areia da base",
    "ui.ges.res.vida_infinita": "Sem fim: a perda não avança",
    "ui.ges.res.v": "Velocidade do escoamento",
    "ui.ges.res.classe": "Classe de serviço erosivo",
    "ui.ges.classe": "Classe {n} (de {inicio!r} a {fim!r} m/s)",
    "ui.ges.classe_acima": "Acima da última classe ({fim!r} m/s)",
    "ui.ges.res.potencial": "Potencial de erosão da classe, em ordem de grandeza (classe 1 = 1) [-]",
    "ui.ges.res.volume": "Volume de areia assentada",
    "ui.ges.res.rho_seca": "Areia seca por volume assentado [kg/m³]",
    "ui.ges.res.salvaguardas": "Salvaguardas marcadas",
    "ui.ges.nenhuma": "Nenhuma",
    "ui.graf.tipo.gestao_curva": "Areia aceitável contra a velocidade",
    "ui.ges.eixo_x": "Velocidade do escoamento [m/s]",
    "ui.ges.eixo_y": "Areia",
    "ui.ges.leg.erosao": "Aceita pela erosão",
    "ui.ges.leg.capacidade": "Aceita pela capacidade",
    "ui.ges.leg.atual": "Areia da análise base",
    "ui.ges.leg.classes": "Limites das classes de serviço",
    "ui.ges.graf.ponto": "Ponto de operação: V = {v!r} m/s com {atual!r} ton/ano de areia; aceitável, {aceitavel!r} "
                         "ton/ano.",
    "ui.ges.graf.sem_limite": "Ponto de operação: V = {v!r} m/s com {atual!r} ton/ano de areia; nada limita a areia.",
    "ui.ges.graf.sem_areia": "Sem areia na análise base: o ponto de operação não aparece na escala logarítmica.",
    "ui.ges.graf.nota": "A curva mantém a mistura da base e muda só a velocidade, com todas as vazões na mesma "
                        "proporção.",
    # ---- o diagnóstico de falha de choke ----
    "ui.dgc.titulo": "Diagnóstico de falha de choke",
    "ui.dgc.grupo.sintomas": "O que foi observado",
    "ui.dgc.sintoma.nao_abre": "O choke não chega a abrir por completo",
    "ui.dgc.sintoma.nao_fecha": "O choke não chega a fechar",
    "ui.dgc.sintoma.vazao_fechado": "Passa vazão com o choke fechado",
    "ui.dgc.sintoma.vazao_menor": "Vazão menor que a calculada para a queda de pressão",
    "ui.dgc.sintoma.vazao_maior": "Vazão maior que a calculada para a queda de pressão",
    "ui.dgc.sintoma.vazamento": "Vazamento para fora",
    "ui.dgc.nota": "As causas aparecem na ordem de quantos sintomas marcados cada uma explica. É uma leitura de uma "
                   "tabela de orientação, não uma probabilidade: confirme a causa com a inspeção do choke.",
    "ui.dgc.nota_abertura": "Se a causa for erosão dos internos, a análise de abertura mínima de choke dá a menor "
                            "abertura recomendada para a queda de pressão e a carga de areia.",
    "ui.dgc.causa.acionamento": "Falha mecânica do acionamento",
    "ui.dgc.causa.colapso_gaiola": "Colapso da gaiola ou do bocal",
    "ui.dgc.causa.erosao_corpo": "Erosão do corpo ou do flange",
    "ui.dgc.causa.objeto_preso": "Objeto estranho preso na gaiola, travando a luva ou o obturador",
    "ui.dgc.causa.erosao_furos": "Erosão dos furos da gaiola",
    "ui.dgc.causa.erosao_sede": "Erosão da ponta do obturador ou da luva, ou da sede",
    "ui.dgc.causa.entupimento_gaiola": "Entupimento da gaiola ou do bocal",
    "ui.dgc.causa.entupimento_equilibrio": "Entupimento da câmara de equilíbrio de pressão",
    "ui.dgc.causa.fratura_fragil": "Fratura frágil da ponta do obturador ou da gaiola",
    "ui.dgc.causa.areia_vedacoes": "Dano da areia na vedação de equilíbrio ou nas superfícies de vedação móveis",
    "ui.dgc.origem.material_fragil": "tenacidade baixa do material",
    "ui.dgc.origem.carga_acionamento": "carga alta do acionamento",
    "ui.dgc.origem.impacto": "impacto de um objeto pesado",
    "ui.dgc.origem.corpo_pequeno": "corpo do choke pequeno demais",
    "ui.dgc.origem.vazao_alta": "vazão alta",
    "ui.dgc.origem.p_montante_baixa": "pressão a montante baixa",
    "ui.dgc.origem.areia_alta": "carga de areia alta",
    "ui.dgc.origem.furos_pequenos": "furos da gaiola pequenos demais",
    "ui.dgc.origem.limpeza_poco": "limpeza malfeita do poço",
    "ui.dgc.origem.abertura_baixa": "operação com pouca abertura",
    "ui.dgc.origem.queda_alta": "queda de pressão alta",
    "ui.dgc.origem.fluido_leve": "densidade baixa do fluido",
    "ui.dgc.origem.carboneto_ruim": "carboneto de tungstênio de qualidade ruim",
    "ui.dgc.origem.areia_no_equilibrio": "areia que sobe pelos furos de equilíbrio de pressão",
    "ui.dgc.origem.vibracao": "vibração",
    "ui.dgc.origem.choque_termico": "choque térmico",
    "ui.dgc.col.item": "Item",
    "ui.dgc.col.resultado": "Resultado",
    "ui.dgc.sec.causas": "Causas",
    "ui.dgc.res.conta": "explica {n} de {total} sintomas",
    "ui.dgc.res.conta_possivel": "explica {n} de {total} sintomas ({possiveis} só como possível)",
    "ui.dgc.res.explica": "Explica",
    "ui.dgc.res.nao_explica": "Não explica",
    "ui.dgc.res.conferir": "Confira também",
    "ui.dgc.res.origens": "Origens típicas",
    "ui.dgc.res.sem_origem": "a tabela de orientação não dá",
    "ui.dgc.res.possivel": "{sintoma} (possível)",
    "ui.dgc.prop.sintoma": "Sintoma {n}",
    # ---- os avisos ----
    "aviso.ensaio.poucas_velocidades": "O ajuste usa {n} velocidades de impacto; o recomendado é pelo menos {minimo}.",
    "aviso.ensaio.n_nao_positivo": "O expoente ajustado é n = {n!r}: a perda não cresce com a velocidade. Confira os "
                                   "dados do ensaio.",
    "aviso.ensaio.perda_alta": "A maior perda é {valor!r} kg/kg, acima de {maximo!r} kg/kg: o material perdeu mais massa "
                               "que a areia que o atingiu. Confira a unidade dos dados (1 mg/g = 0.001 kg/kg).",
    "aviso.sonda_inversa.f_conservador": "A análise base usa F(α) = 1, conservador para a erosão, mas não para a areia "
                                         "deduzida: ela sai {deduzida!r} ton/ano. Com o F(α) da curva, {f!r}, a mesma perda "
                                         "medida dá {da_curva!r} ton/ano. Desmarque o F(α) = 1 na análise base.",
    "aviso.gestao.acima": "A areia da análise base, {atual!r} ton/ano, passa da aceitável, {aceitavel!r} ton/ano.",
    "aviso.gestao.sem_capacidade": "A capacidade de tratar a areia não foi informada: só a erosão limita a areia "
                                   "aceitável.",
    "aviso.gestao.e_adm_pequena": "A sobre-espessura de erosão de {valor!r} mm é menor que {minimo!r} mm, a menor "
                                  "recomendada para tubulação de aço (a medida de espessura não é mais precisa que isso).",
    "aviso.gestao.fabricante": "A sobre-espessura de erosão do componente {componente} tem de vir do fabricante ou de um "
                               "critério de integridade próprio.",
    "aviso.gestao.carcaca_acima": "A sobre-espessura de erosão de {valor!r} mm passa da erosão tolerável da carcaça, "
                                  "{toleravel!r} mm pela espessura da fita da análise base: a areia aceitável sai alta "
                                  "demais. Use a tolerável, a não ser que o fabricante dê outra.",
    "aviso.gestao.carcaca_sem_fita": "A análise base não traz a espessura da fita da carcaça, e a sobre-espessura não foi "
                                     "conferida. Sem um valor do fabricante, ela não deve passar de {fracao!r} vez a "
                                     "espessura da fita.",
    "aviso.gestao.solda_face": "A erosão na face da solda arredonda a solda e em geral não limita a linha: confira também "
                               "o lado a jusante da solda e o componente mais crítico.",
    "aviso.gestao.acima_das_classes": "A velocidade de {valor!r} m/s passa da última classe de serviço erosivo "
                                      "({maximo!r} m/s).",
    "aviso.gestao.risco_incoerente": "O nível de risco com as salvaguardas está maior que o sem elas: confira as "
                                     "respostas.",
    "aviso.gestao.reducao_sem_salvaguarda": "O nível de risco baixa com as salvaguardas, mas nenhuma está marcada.",
    "aviso.gestao.risco_alto": "Risco alto: o sistema não deve operar assim sem mudar o projeto ou os procedimentos, ou "
                               "sem mais salvaguardas.",
    "aviso.gestao.risco_medio": "Risco médio: avalie mais medição ou mais salvaguardas, até onde for razoável.",
    "aviso.gestao.classe_sem_monitoramento": "Nesta classe de serviço erosivo a erosão tem de ser medida de forma "
                                             "contínua, e esta salvaguarda não está marcada.",
    "aviso.gestao.areia_sem_monitoramento": "A areia aceitável só vale se a areia produzida for medida de forma "
                                            "contínua, e esta salvaguarda não está marcada.",
    "aviso.diagnostico.vazoes_opostas": "Vazão menor e vazão maior que a calculada estão marcadas juntas: são sintomas "
                                        "opostos. Confira se são da mesma abertura e da mesma época.",
    "aviso.diagnostico.nenhuma_explica_todos": "Nenhuma causa explica sozinha todos os sintomas marcados: pode haver "
                                               "mais de uma falha.",
    # ---- os erros ----
    "erro.analise.opcao": "A entrada \"{campo}\" tem um valor desconhecido (\"{valor}\").",
    "erro.analise.opcao_repetida": "A entrada \"{campo}\" tem um valor repetido.",
    "erro.ensaio.celula": "Linha {linha}: {campo} \"{texto}\" não é um número (use ponto decimal, sem separador de "
                          "milhar).",
    "erro.ensaio_expoente": "As velocidades do ensaio estão próximas demais para a diferença entre as perdas: o expoente "
                            "n sai fora do que se pode calcular. Use velocidades mais espaçadas.",
    "erro.sonda_inversa.base_componente": "A análise base é do componente {componente}: esta análise precisa de uma "
                                          "análise de erosão de sonda intrusiva.",
    "erro.gestao.base_componente": "A análise base é do componente {componente}, que não serve de base à gestão de "
                                   "areia: escolha um componente da linha.",
    "erro.gestao.densidades": "A densidade da areia saturada ({saturada!r} kg/m³) tem de ficar entre a da água "
                              "({agua!r} kg/m³) e a do grão ({areia!r} kg/m³).",
    "erro.diagnostico.sem_sintoma": "Marque pelo menos um sintoma.",
}
