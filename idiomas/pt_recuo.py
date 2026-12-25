"""Textos em português da parede que recua com a erosão do CFD (core/cfd/recuo.py, execucao/recuar.py, gui/dialogs/cfd_recuo.py, gui/tipos/recuo_cfd.py,
gui/tipos/linhas_recuo.py, gui/graficos/recuo_cfd.py, gui/desenhos/vista_recuo.py). As mesmas chaves e os mesmos campos de en_recuo.py e es_recuo.py;
idiomas/__init__.py junta esta tabela à de pt.py."""

TEXTOS: dict[str, str] = {
    # ---- a página Parede que recua ----
    "ui.cfd.passo.recuar_parede": "recuar a parede e mover a malha",
    # ---- os desenhos ----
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
}
