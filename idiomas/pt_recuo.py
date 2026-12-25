"""Textos em português da parede que recua com a erosão do CFD (core/cfd/recuo.py, execucao/recuar.py, gui/dialogs/cfd_recuo.py, gui/tipos/recuo_cfd.py,
gui/tipos/linhas_recuo.py, gui/graficos/recuo_cfd.py, gui/desenhos/vista_recuo.py). As mesmas chaves e os mesmos campos de en_recuo.py e es_recuo.py;
idiomas/__init__.py junta esta tabela à de pt.py."""

TEXTOS: dict[str, str] = {
    # ---- a página Parede que recua ----
    "ui.cfd.aba.recuo": "Parede que recua",
    "ui.cfd.recuo.grupo.entradas": "A parede que recua com a erosão",
    "ui.cfd.recuo.ligado": "Forma da parede:",
    "ui.cfd.recuo.ligado_marca": "recua com a erosão",
    "ui.cfd.recuo.desligado": "a de projeto, sempre",
    "ui.cfd.recuo.nota_ligado": "A erosão da página Erosão é a da parede de projeto, e a vida que sai dela supõe que a taxa não muda. Aqui, a parede "
                                "recua o que a areia lhe tira, e o escoamento e a erosão se calculam de novo na forma gasta, etapa por etapa.",
    "ui.cfd.recuo.horizonte": "Calcular até:",
    "ui.cfd.recuo.por": "Tamanho das etapas:",
    "ui.cfd.recuo.por.numero": "Pelo número delas, todas iguais",
    "ui.cfd.recuo.por.passo": "Pelo maior recuo em cada uma",
    "ui.cfd.recuo.etapas": "Número de etapas:",
    "ui.cfd.recuo.passo": "Maior recuo em cada etapa:",
    "ui.cfd.recuo.unidade_passo": "alturas da 1.ª célula",
    "ui.cfd.recuo.maximo": "Máximo de etapas:",
    "ui.cfd.recuo.espessura": "Espessura da parede do tubo:",
    "ui.cfd.recuo.sem_espessura": "não informada",
    "ui.cfd.recuo.nota_entradas": "O tempo conta-se com a vazão de areia da análise de base, sempre a mesma. A primeira etapa é a própria análise; cada uma "
                                  "das outras é uma simulação inteira do escoamento e da areia, guardada numa pasta ao lado da dela. Etapas mais curtas "
                                  "seguem melhor a cova: o programa diz quanto a profundidade ainda muda com elas. Com a espessura informada, a conta "
                                  "acaba quando a parede fura. A conta não vê a resistência do tubo: sob pressão, uma parede fina pode romper antes de furar, "
                                  "e isso confere-se à parte.",
    "ui.cfd.recuo.grupo.conta": "Conta desta análise",
    "ui.cfd.recuo.recuar": "Calcular a parede que recua",
    "ui.cfd.recuo.nota": "A conta roda em segundo plano: dá para fechar esta janela e continuar a trabalhar. Parar guarda as etapas que já acabaram. A parede "
                         "gasta e os cortes da cova aparecem na aba Modelo, e os dois gráficos, na aba Gráficos.",
    "ui.cfd.recuo.sem_conta": "Calcule a análise para ver em que pé está a conta da parede que recua.",
    "ui.cfd.recuo.sem_erosao": "A primeira etapa é a erosão desta análise. Calcule-a antes, na página Erosão.",
    "ui.cfd.recuo.nao_calculada": "ainda não foi calculada",
    "ui.cfd.recuo.calculando": "sendo calculada agora",
    "ui.cfd.recuo.de_outras": "calculada em {quando} com outras entradas ou com outra erosão: calcule de novo para usar as de agora",
    "ui.cfd.recuo.fim.horizonte": "chegou aos {tempo} anos pedidos, em {n} etapa(s), em {quando}",
    "ui.cfd.recuo.fim.perfurou": "a parede fura aos {tempo} anos, em {n} etapa(s), em {quando}",
    "ui.cfd.recuo.fim.atravessou": "uma peça dentro do escoamento fica gasta de um lado ao outro aos {tempo} anos, em {n} etapa(s), em {quando}",
    "ui.cfd.recuo.fim.limite": "chegou ao máximo de {n} etapa(s), aos {tempo} anos, em {quando}. Para ir mais longe, aumente o máximo ou o recuo de cada uma",
    "ui.cfd.recuo.fim.malha": "a malha não acompanha a parede para lá dos {tempo} anos, com {n} etapa(s) prontas, em {quando}. {motivo}",
    "ui.cfd.recuo.fim.parou": "foi parada aos {tempo} anos, com {n} etapa(s) prontas, em {quando}. Continuar parte dali",
    "ui.cfd.recuo.fim.interrompido": "interrompida depois de {n} etapa(s) prontas, aos {tempo} anos, em {quando}. Continuar parte dali",
    "ui.cfd.recuo.na_etapa": "etapa {k}: dos {inicio} anos em diante, de {horizonte}",
    "ui.cfd.recuo.barra_etapa": "etapa {k}",
    "ui.cfd.recuo.col.etapa": "Etapa",
    "ui.cfd.recuo.col.de": "De [anos]",
    "ui.cfd.recuo.col.ate": "Até [anos]",
    "ui.cfd.recuo.col.taxa": "Taxa maior [mm/ano]",
    "ui.cfd.recuo.col.erro": "Erro dela [%]",
    "ui.cfd.recuo.col.fundo": "Profundidade no fim [mm]",
    "ui.cfd.recuo.col.onde": "Onde",
    "ui.cfd.recuo.col.situacao": "Situação",
    "ui.cfd.recuo.a_s": "s = {s} m, a {volta}°",
    "ui.cfd.recuo.na_cega": "na perna cega, a {volta}°",
    "ui.cfd.recuo.assentou": "inteira",
    "ui.cfd.recuo.nao_convergiu": "o escoamento não convergiu",
    "ui.cfd.recuo.nao_assentou": "o pico não assentou",
    "ui.cfd.recuo.apagar_titulo": "Parede que recua já calculada",
    "ui.cfd.recuo.apagar_texto": "{nome} já tem uma conta da parede que recua no disco: {resumo}. Com isto ela deixa de valer. Continuar? Para guardar as "
                                 "duas, duplique a análise antes.",
    "ui.cfd.passo.recuar_parede": "recuar a parede e mover a malha",
    # ---- no disco ----
    "ui.cfd.sec.recuo": "Parede que recua com a erosão",
    "ui.cfd.sec.recuo_etapas": "Etapas da parede que recua",
    "ui.cfd.disco.situacao_recuo": "Parede que recua",
    "ui.cfd.recuo.num.tempo": "Tempo calculado [anos]",
    "ui.cfd.recuo.num.vida_com": "Vida da parede, a recuar [anos]",
    "ui.cfd.recuo.num.fundo": "Maior profundidade no fim [mm]",
    "ui.cfd.recuo.num.onde": "Lugar mais fundo",
    "ui.cfd.recuo.num.furo": "Lugar que fura",
    "ui.cfd.recuo.num.fundo_no_furo": "Profundidade nele [mm]",
    "ui.cfd.recuo.num.espessura": "Espessura informada [mm]",
    "ui.cfd.recuo.num.taxa_sem": "Sem o recuo: maior taxa, na parede de projeto [mm/ano]",
    "ui.cfd.recuo.num.perda_sem": "Sem o recuo: perda no mesmo tempo [mm]",
    "ui.cfd.recuo.num.vida_sem": "Sem o recuo: vida da parede [anos]",
    "ui.cfd.recuo.num.taxa_empirica": "Modelo empírico, no alvo: taxa [mm/ano]",
    "ui.cfd.recuo.num.erro_etapas": "Quanto a profundidade mudaria com etapas mais curtas [%]",
    "ui.cfd.recuo.num.na_malha": "Quanto da maior profundidade a malha mostra [%]",
    "ui.cfd.recuo.num.etapa_taxa": "Etapa {n}, dos {de} aos {ate} anos: maior taxa [mm/ano]",
    "ui.cfd.recuo.num.etapa_fundo": "Etapa {n}, aos {ate} anos: maior profundidade [mm]",
    # ---- os gráficos ----
    "ui.graf.tipo.cfd_recuo_no_tempo": "Parede que recua: profundidade no tempo",
    "ui.graf.tipo.cfd_recuo_ao_longo": "Parede que recua: ao longo do tubo",
    "ui.graf.cfd.sem_recuo": "Esta análise não tem uma conta da parede que recua com as entradas de agora. Ela se faz na página Parede que recua da janela dela.",
    "ui.graf.cfd.recuo_eixo": "Profundidade [mm]",
    "ui.graf.cfd.recuo_maior": "Maior da parede, a recuar",
    "ui.graf.cfd.recuo_ali": "No lugar que acaba mais fundo",
    "ui.graf.cfd.recuo_sem": "Sem o recuo: a taxa da parede de projeto",
    "ui.graf.cfd.recuo_empirico": "Modelo empírico, no alvo",
    "ui.graf.cfd.recuo_empirico_longe": "Modelo empírico, no alvo: {valor} mm/ano, acima deste gráfico",
    "ui.graf.cfd.recuo_espessura": "Espessura da parede",
    "ui.graf.cfd.recuo_espessura_longe": "Espessura da parede: {valor} mm, acima deste gráfico",
    "ui.graf.cfd.recuo_no_tempo_texto": "Aos {tempo} anos, a parede está {fundo} mm mais funda no lugar pior ({onde}).",
    "ui.graf.cfd.recuo_sem_texto": "Com a taxa da parede de projeto o tempo todo, {taxa} mm/ano, seriam {perda} mm.",
    "ui.graf.cfd.recuo_vidas": "A parede fura aos {com} anos. Sem o recuo, a conta daria {sem} anos.",
    "ui.graf.cfd.recuo_vida_sem": "Sem o recuo, a parede furaria aos {sem} anos.",
    "ui.graf.cfd.recuo_aos": "{tempo} anos",
    "ui.graf.cfd.recuo_ao_longo_texto": "A maior profundidade em volta do tubo, a cada distância da entrada, no fim das etapas. A faixa clara é o alvo.",
    "ui.graf.cfd.recuo_curvas": "Estão no gráfico {n} das {total} etapas, com a última.",
    "ui.graf.cfd.recuo_fora": "O lugar mais fundo está fora da linha de centro e não aparece aqui: {onde}, com {fundo} mm.",
    # ---- os desenhos ----
    "ui.des.cfd.parede_gasta": "Parede que recua: profundidade em 3D",
    "ui.des.cfd.cova_ao_longo": "Parede que recua: a cova, ao longo do escoamento",
    "ui.des.cfd.cova_atraves": "Parede que recua: a cova, de través",
    "ui.des.titulo_cfd.parede_gasta": "A parede gasta em 3D, com a cor da profundidade. Alvo: {alvo}",
    "ui.des.titulo_cfd.cova_ao_longo": "A cova cortada ao longo do escoamento, no lugar mais fundo. Alvo: {alvo}",
    "ui.des.titulo_cfd.cova_atraves": "A cova cortada de través, no lugar mais fundo. Alvo: {alvo}",
    "ui.des.cfd.etapa": "Fim da etapa {k} de {n}: {tempo} anos",
    "ui.des.cfd.etapa_zero": "Parede de projeto, antes da primeira etapa",
    "des.cfd.mais_fundo": "Mais fundo",
    "des.cfd.fundo_ali": "{valor} mm",
    "des.leg.cfd.profundidade": "Profundidade",
    "des.leg.cfd.profundidade_minima": "Menor profundidade em todas as etapas",
    "des.leg.cfd.profundidade_maxima": "Maior profundidade em todas as etapas",
    "des.leg.cfd.recuo_tempo": "Tempo",
    "des.leg.cfd.recuo_ali": "Profundidade no lugar que acaba mais fundo",
    "des.leg.cfd.recuo_maior": "Maior profundidade da parede",
    "des.leg.cfd.recuo_espessura": "Espessura da parede",
    "des3d.nota.cfd_recuo": "A parede tem a forma gasta, na escala do desenho. A cor é a profundidade que a conta dá a cada lugar, com a mesma "
                            "escala em todas as etapas; numa malha grossa para a cova, a forma mostra um pouco menos que ela. O ponto marca o lugar que "
                            "acaba mais fundo.",
    "des.nota.cfd_recuo_ao_longo": "O corte passa pelo lugar que acaba mais fundo, no plano do escoamento e da perpendicular à parede. O fluido está embaixo "
                                   "e vai para a direita.",
    "des.nota.cfd_recuo_atraves": "O corte passa pelo lugar que acaba mais fundo, de través ao escoamento, visto de montante. O fluido está embaixo.",
    "des.nota.cfd_recuo_de_frente": "O corte passa pelo lugar que acaba mais fundo, que está de frente para o escoamento. O fluido está embaixo.",
    "des.nota.cfd_recuo_onde": "A linha preta é a parede de projeto, e a vermelha, a gasta, na mesma escala nas duas direções.",
    "des.nota.cfd_recuo_de_fora": "A linha fina do outro lado do metal é a face externa do tubo, com a espessura informada.",
    # ---- os avisos ----
    "aviso.cfd.recuo_uma_etapa": "A conta da parede que recua tem uma etapa só: ela gasta a parede com a taxa da forma de projeto e não diz se a cova muda essa "
                                 "taxa. Peça mais etapas.",
    "aviso.cfd.recuo_etapas": "A taxa muda muito de uma etapa para a outra: com etapas mais curtas, a profundidade final mudaria cerca de {erro} %, mais que os "
                              "{maximo} % que o programa aceita sem avisar. Peça mais etapas ou um recuo menor em cada uma.",
    "aviso.cfd.recuo_nao_convergiu": "O escoamento não convergiu na(s) etapa(s) {etapas} da parede que recua: dali em diante, a cova vale tanto quanto ele.",
    "aviso.cfd.recuo_nao_assentou": "O pico da erosão não assentou na(s) etapa(s) {etapas} da parede que recua: dali em diante, a cova tem mais do acaso das "
                                    "partículas. Aumente o máximo de rodadas, na página Areia.",
    "aviso.cfd.recuo_cova_rasa": "A malha é grossa para a cova: ela só mostra {parte} % da maior profundidade, e as outras etapas calcularam o escoamento "
                                  "numa cova mais rasa que a da conta. Diminua o tamanho das células do alvo, na página Malha.",
    # ---- os erros ----
    "erro.cfd.parede_dobrada": "A parede gasta dobra-se sobre ela mesma: a cova é mais estreita do que a malha consegue seguir. Diminua o tamanho das células do "
                               "alvo ou o recuo de cada etapa.",
    "erro.cfd.recuo_sem_areia": "A análise de base não tem vazão de areia, e sem ela a parede não recua em tempo nenhum. Informe a areia na análise de erosão.",
    "erro.cfd.recuo_sem_erosao": "A primeira etapa da parede que recua é a erosão desta análise com as entradas de agora, e ela não está calculada, ou as "
                                 "partículas não tiraram parede. Calcule-a antes, na página Erosão.",
    # ---- o relatório ----
    "ui.rel.fig.parede_gasta": "A parede gasta aos {tempo} anos",
    "ui.rel.fig.sem_parede_gasta": "Os desenhos da parede gasta faltam.",
    "ui.rel.limite.geometria_recua": "A parede só muda de forma na conta da parede que recua. Ali, dentro de cada etapa, a taxa de cada lugar é a do começo dela. "
                                     "Os outros números deste relatório são os da parede de projeto.",
    # ---- o painel Mensagens ----
    "ui.log.cfd.recuando": "Parede que recua de {nome}: começou a conta, até {horizonte} anos, em {processos} processo(s), em {pasta}. As outras etapas ficam em "
                           "pastas ao lado desta.",
    "ui.log.cfd.recuo_etapa": "Parede que recua de {nome}: etapa {k}, dos {inicio} anos em diante.",
    "ui.log.cfd.recuado": "Parede que recua de {nome}: {fim}. Maior profundidade: {fundo} mm.",
    "ui.log.cfd.recuado_sem": "Parede que recua de {nome}: {fim}.",
    "ui.log.cfd.recuo_falhou": "Parede que recua de {nome}: a conta falhou. {motivo}",
    "ui.log.cfd.recuo_parado": "Parede que recua de {nome}: a conta parou antes de acabar a primeira etapa.",
}
