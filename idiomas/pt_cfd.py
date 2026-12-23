"""Textos em português da preparação do CFD (core/cfd/, gui/dialogs/cfd.py). As mesmas chaves e os mesmos campos de
en_cfd.py e es_cfd.py; idiomas/__init__.py junta esta tabela à de pt.py."""

TEXTOS: dict[str, str] = {
    # ---- o menu, o tipo e a janela ----
    "ui.acao.cfd": "Nova análise de preparação de CFD…",
    "ui.analise.tipo.cfd": "Preparação de CFD",
    "ui.cfd.titulo": "Preparação de CFD: ponto quente e geometria cortada",
    "ui.cfd.aba.alvo": "Ponto quente",
    "ui.cfd.aba.comprimentos": "Comprimentos",
    "ui.cfd.grupo.base": "Base",
    "ui.cfd.base": "Análise base:",
    "ui.cfd.nota_base": "Os pontos quentes, a geometria, o escoamento e a areia vêm da análise base: uma rota, um riser ou a "
                        "análise de erosão de um componente (menos a galeria de choke). Calcular também calcula a base, "
                        "se ela não estiver calculada.",
    "ui.cfd.sem_base": "O projeto ainda não tem análise que sirva de base: crie uma em Ferramentas → Nova análise de "
                       "erosão… e, para a linha inteira, uma análise de rota ou de riser por cima dela.",
    "ui.cfd.grupo.alvo": "Ponto quente a simular",
    "ui.cfd.alvo": "Ponto quente:",
    "ui.cfd.alvo_automatico": "O primeiro da lista (automático)",
    "ui.cfd.alvo_ausente": "{nome} (não está mais na base)",
    "ui.cfd.lista.sem_conta": "A lista dos pontos quentes sai da conta da base: Calcular a preenche.",
    "ui.cfd.lista.ordem": "{n} ponto(s) quente(s), da maior perda para a menor.",
    "ui.cfd.lista.ordem_raio": "{n} ponto(s) quente(s), do menor raio de curvatura do perfil para o maior: com o MBR de "
                               "projeto, a perda calculada é a mesma na linha inteira.",
    "ui.cfd.lista.cortada": "Aqui aparecem os {n} primeiros de {total}; a aba Resultados tem todos.",
    "ui.cfd.lugar.ponto": "Ponto {n} do perfil",
    "ui.cfd.raio": "Raio de curvatura",
    "ui.cfd.deflexao": "Deflexão da curva:",
    "ui.cfd.sentido": "Sentido do escoamento:",
    "ui.cfd.sentido.subindo": "Subindo (do fundo para o topo)",
    "ui.cfd.sentido.descendo": "Descendo (do topo para o fundo)",
    "ui.cfd.perna_cega": "Perna cega do tê, além do ramal:",
    "ui.cfd.h_cordao": "Altura do cordão da solda:",
    "ui.cfd.alfa_cordao": "Ângulo do cordão da solda:",
    "ui.cfd.cordao.da_base": "o da análise de erosão",
    "ui.cfd.nota_cordao": "O cordão dá a volta no tubo por dentro. Ele sobe da parede com este ângulo, tem esta altura no meio, e "
                          "o perfil é um arco de círculo. Sem a marca \"informado\", as medidas são as da análise de erosão: a "
                          "conta da face só usa o ângulo, e a do lado a jusante, só a altura, então confira a outra. Com altura "
                          "zero, a parede é a do tubo.",
    # ---- os comprimentos ----
    "ui.cfd.grupo.montante": "A montante do alvo",
    "ui.cfd.l_reciclo": "Distância de reciclagem:",
    "ui.cfd.n_tempos": "Constantes de tempo, N:",
    "ui.cfd.l_montante": "Comprimento a montante:",
    "ui.cfd.nota_montante": "Sem a marca \"informado\", o comprimento a montante é o maior de dois: a distância de "
                            "reciclagem com 2 diâmetros de folga, e a distância que a areia, solta parada, precisa para alcançar "
                            "o escoamento, até a diferença de velocidade cair a e^(−N) do valor inicial. Reciclagem: a entrada "
                            "copia o escoamento de um plano a essa distância dela, até ele não mudar mais. A folga separa o plano do "
                            "primeiro componente, que já mexe no escoamento antes dele.",
    "ui.cfd.grupo.jusante": "A jusante do alvo",
    "ui.cfd.l_jusante": "Comprimento a jusante:",
    "ui.cfd.nota_jusante": "Sem a marca \"informado\", valem 10 diâmetros. É um ponto de partida: depois da simulação, "
                           "confira se não há refluxo na saída.",
    "ui.cfd.grupo.regiao": "Região do alvo",
    "ui.cfd.l_alvo": "Comprimento do alvo:",
    "ui.cfd.nota_regiao": "Só vale para um trecho reto e para um ponto de riser, que não têm comprimento próprio. Sem a "
                          "marca \"informado\": 10 diâmetros no trecho reto e, no ponto de um riser, o arco debaixo da maior "
                          "reta que cabe dentro do tubo. O alvo de uma solda é o cordão e 1 diâmetro de tubo depois dele, sem "
                          "entrar no componente seguinte.",
    "ui.cfd.automatico": "automático",
    # ---- o resultado ----
    "ui.cfd.res.alvo": "Alvo",
    "ui.cfd.res.motivo": "Por que este ponto",
    "ui.cfd.res.parede": "Impacto esperado",
    "ui.cfd.res.montante": "Trecho a montante [m]",
    "ui.cfd.res.l_alvo": "Trecho do alvo [m]",
    "ui.cfd.res.jusante": "Trecho a jusante [m]",
    "ui.cfd.res.total": "Comprimento total [m]",
    "ui.cfd.motivo.maior_perda": "A maior perda da base",
    "ui.cfd.motivo.perda": "Escolhido: não é o de maior perda",
    "ui.cfd.motivo.menor_raio": "O menor raio de curvatura do perfil",
    "ui.cfd.motivo.raio": "Escolhido: não é o de menor raio",
    "ui.cfd.motivo.isolado": "O único componente da base",
    "ui.cfd.parede.extradorso": "Parede de fora da curva",
    "ui.cfd.parede.carcaca": "Carcaça, no lado de fora da curva",
    "ui.cfd.parede.fundo_cego": "Fundo cego do tê",
    "ui.cfd.parede.cone": "Cone da redução, em volta",
    "ui.cfd.parede.em_volta": "Parede do tubo, em volta",
    "ui.cfd.parede.face_solda": "Face da solda voltada para o escoamento",
    "ui.cfd.parede.jusante_solda": "Parede do tubo logo depois da solda",
    "ui.cfd.parede.face_sonda": "Face da sonda voltada para o escoamento",
    "ui.cfd.sec.alvo": "Alvo e geometria cortada",
    "ui.cfd.sec.registro": "Pontos quentes, na ordem",
    "ui.cfd.sec.comprimentos": "Comprimentos",
    "ui.cfd.sec.pecas": "Peças da geometria cortada: comprimento [m]",
    "ui.cfd.sec.conferencia": "Conferência",
    "ui.cfd.comp.reciclo": "Distância de reciclagem [m]",
    "ui.cfd.comp.folga": "Folga entre o plano copiado e o primeiro componente [m]",
    "ui.cfd.comp.particula": "Distância para a areia alcançar o escoamento [m]",
    "ui.cfd.comp.minimo": "Mínimo a montante: a reciclagem com a folga ou a areia, o maior [m]",
    "ui.cfd.comp.pedido_montante": "Comprimento a montante informado [m]",
    "ui.cfd.comp.piso": "Mínimo a jusante [m]",
    "ui.cfd.comp.pedido_jusante": "Comprimento a jusante informado [m]",
    "ui.cfd.comp.desenvolvimento": "Comprimento de entrada sem reciclagem, só para comparar [m]",
    "ui.cfd.comp.fora": "Da entrada ao componente mais perto que ficou de fora: {componente}, nó {n} [m]",
    "ui.cfd.peca.tubo": "Tubo reto",
    "ui.cfd.peca.curva": "Curva",
    "ui.cfd.peca.reducao": "Redução",
    "ui.cfd.peca.riser": "Riser",
    "ui.cfd.peca.extensao": "Tubo reto acrescentado",
    "ui.cfd.peca.diametros": "(de {d0} para {d1} m)",
    "ui.cfd.peca.raio": "(raio {r} m)",
    "ui.cfd.peca.menor_raio": "(menor raio {r} m)",
    "ui.cfd.conf.raio_conta": "Raio de curvatura da conta [m]",
    "ui.cfd.conf.menor_raio": "Menor raio da linha de centro no alvo [m]",
    "ui.cfd.conf.fundo": "Do cruzamento dos eixos do tê ao fundo da perna cega [m]",
    "ui.cfd.conf.fundo_no": "Nó {n}: do cruzamento dos eixos do tê ao fundo da perna cega [m]",
    "ui.cfd.conf.h_cordao": "Altura do cordão da solda [m]",
    "ui.cfd.conf.alfa_cordao": "Ângulo do cordão da solda [°]",
    "ui.cfd.conf.largura_cordao": "Largura do cordão da solda, ao longo do tubo [m]",
    "ui.cfd.conf.lugar":"Lugar esperado do impacto, {eixo} [m]",
    "ui.cfd.conf.u": "Velocidade do escoamento [m/s]",
    "ui.cfd.conf.re_d": "Número de Reynolds do tubo [-]",
    "ui.cfd.conf.re_p": "Número de Reynolds do grão solto parado [-]",
    "ui.cfd.conf.tau": "Constante de tempo de Stokes do grão [s]",
    "ui.cfd.conf.tempo": "Tempo para a areia alcançar o escoamento [s]",
    # ---- os desenhos ----
    "ui.des.cfd.registro": "Pontos quentes",
    "ui.des.cfd.corte": "Geometria cortada",
    "ui.des.cfd.vista3d": "Vista 3D",
    "ui.des.cfd.sem_conta": "Calcule esta análise para ver os pontos quentes e a geometria cortada: Editar entradas…, depois "
                            "Calcular.",
    "ui.des.titulo_cfd_registro": "Pontos quentes. Alvo: {alvo}",
    "ui.des.titulo_cfd_corte": "Geometria cortada. Alvo: {alvo}",
    "ui.des.titulo_cfd_3d": "Geometria cortada em 3D. Alvo: {alvo}",
    "des.cfd.ponto": "#{n}",
    "des.cfd.alvo": "#{n} (alvo)",
    "des.cfd.alvo_componente": "#{n} (alvo): {componente}",
    "des.cfd.alvo_componente_no": "#{n} (alvo): {componente}, nó {no}",
    "des.cfd.componente": "{componente}",
    "des.cfd.componente_no": "{componente} (nó {n})",
    "des.cfd.entrada": "entrada",
    "des.cfd.saida": "saída",
    "des.cota.cfd.montante": "montante",
    "des.cota.cfd.alvo": "alvo",
    "des.cota.cfd.jusante": "jusante",
    "des.leg.cfd.montante": "Comprimento a montante do alvo",
    "des.leg.cfd.alvo": "Comprimento do alvo",
    "des.leg.cfd.jusante": "Comprimento a jusante do alvo",
    "des.leg.cfd.total": "Comprimento total da linha de centro",
    "des.leg.cfd.raio_conta": "Raio de curvatura da conta",
    "des.leg.cfd.menor_raio": "Menor raio da linha de centro no alvo",
    "des.leg.cfd.perna": "Perna cega do tê, além do ramal",
    "des.leg.cfd.h_cordao": "Altura do cordão da solda",
    "des.leg.cfd.alfa_cordao": "Ângulo do cordão da solda",
    "des.nota.cfd_faixa": "A faixa larga é o pedaço cortado, com o tubo reto acrescentado onde a linha acaba antes.",
    "des.nota.cfd_clique": "Clique num número para fazer dele o alvo: a análise é calculada de novo. Onde os números não "
                           "cabem, só parte dos pontos tem um; a lista inteira está em Editar entradas….",
    "des.nota.cfd_cores": "Cor: a perda anual de cada ponto quente, da menor (azul) à maior (vermelho) desta base.",
    "des.nota.cfd_sem_cor": "Sem cor: a base não tem perda anual, e a ordem é a da perda relativa.",
    "des.nota.cfd_sem_cor_mbr": "Sem cor: com o MBR de projeto a perda é a mesma na linha inteira, e a ordem é a do raio de "
                                "curvatura do perfil.",
    "des.nota.cfd_plano": "Em escala, no plano da linha de centro. Traços que atravessam o tubo: pontilhado, as pontas do "
                          "alvo; tracejado azul, o plano de onde a entrada copia o escoamento.",
    "des.nota.cfd_isometrico": "A linha de centro não cabe num plano: projeção isométrica, sem as paredes. A vista 3D mostra o "
                               "tubo.",
    "des.nota.cfd_cotas": "As cotas são comprimentos ao longo da linha de centro: numa curva, maiores que a distância entre as "
                          "duas pontas.",
    "des.nota.cfd_sem_medida": "A sonda aparece só como marca, sem a forma dela.",
    "des3d.nota.cfd_cordao": "O cordão da solda fica por dentro do tubo: o anel por fora mostra o lugar e a largura dele.",
    "des3d.nota.cfd_marcas": "A sonda e a solda sem cordão aparecem como um anel de tamanho esquemático.",
    # ---- os avisos ----
    "aviso.cfd.montante_curto": "O comprimento a montante informado ({valor} m) é menor que o mínimo ({minimo} m): o "
                                "escoamento ou a areia podem chegar ao alvo sem estar prontos.",
    "aviso.cfd.jusante_curto": "O comprimento a jusante informado ({valor} m) é menor que o mínimo ({minimo} m): a saída pode "
                               "mexer no escoamento do alvo.",
    "aviso.cfd.re_baixo": "O número de Reynolds do tubo ({valor}) está abaixo de {minimo}: o escoamento não é turbulento de "
                          "todo, e o comprimento de entrada usado para comparar não vale.",
    "aviso.cfd.montante_alongado": "O corte ficou {mais} m mais comprido a montante: nenhum componente pode ser cortado no meio, "
                                   "e a reciclagem precisa de {reto} m de tubo reto na entrada, sem componente.",
    "aviso.cfd.jusante_alongado": "O corte ficou {mais} m mais comprido a jusante: nenhum componente pode ser cortado no meio, "
                                  "e o último precisa do comprimento a jusante inteiro depois dele.",
    "aviso.cfd.isolado": "A base é um componente sozinho: o que vem antes e depois dele na linha não é conhecido. O corte usa "
                         "tubo reto dos dois lados.",
    "aviso.cfd.extensao_montante": "A linha começa depois da entrada do corte: {valor} m de tubo reto foram acrescentados antes "
                                   "dela.",
    "aviso.cfd.extensao_jusante": "A linha acaba antes da saída do corte: {valor} m de tubo reto foram acrescentados depois "
                                  "dela.",
    "aviso.cfd.reto_entrada": "O riser é curvo: {valor} m de tubo reto, tangente a ele, foram acrescentados na entrada, para a "
                              "reciclagem.",
    "aviso.cfd.fora_perto": "{componente} (nó {n}) ficou de fora, {distancia} m antes da entrada, mais perto que o comprimento "
                            "de entrada de um escoamento turbulento ({l_h} m). A entrada dá o escoamento de um tubo reto longo, "
                            "sem a perturbação desse componente. Com {traz} D a montante, ele entra no corte.",
    "aviso.cfd.alem_da_curva": "O ângulo de impacto do modelo ({alfa}°) é maior que a deflexão da curva: uma partícula que segue "
                               "reta passa da curva e bate no tubo depois dela. O lugar do impacto foi posto no fim da curva.",
    "aviso.cfd.raio_do_perfil": "A conta da base usa o MBR de projeto ({mbr} m) na linha inteira; a geometria cortada segue a "
                                "curva do perfil, com raio de {r} m no alvo.",
    # ---- os erros ----
    "erro.cfd.base_tipo": "A base tem de ser uma análise de rota, de riser ou de erosão do projeto.",
    "erro.cfd.base_choke": "A galeria de choke não serve de base: a análise não tem as medidas da gaiola.",
    "erro.cfd.alvo_sumiu": "O ponto quente escolhido ({componente}, posição {n}) não está mais na base: escolha outro.",
    "erro.cfd.nao_cabe": "Os componentes dos nós {de} e {ate} não cabem no trecho entre eles: faltam {falta} m.",
    "erro.cfd.cordao_alto": "Um cordão de solda de {h} mm fecha o tubo (D = {d} m): a altura tem de ser menor que metade de D.",
    "erro.cfd.raio_furo": "O raio de curvatura da linha de centro ({r} m) não é maior que metade do diâmetro interno (D = {d} "
                          "m): não existe tubo com essa forma.",
    "erro.cfd.reducao_brusca": "A redução com ângulo de {alfa}° não tem comprimento: a geometria cortada precisa de um cone, com "
                               "ângulo menor que 90°.",
    "erro.cfd.riser_volta": "O perfil do riser volta sobre si mesmo no ponto {ponto}: não há curva que passe por ele.",
}
