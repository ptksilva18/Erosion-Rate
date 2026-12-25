"""Textos em português da haste da sonda na análise de CFD (core/cfd/haste.py, core/cfd/sonda/, gui/dialogs/cfd_sonda.py,
gui/tipos/linhas_haste.py). As mesmas chaves e os mesmos campos de en_sonda.py e es_sonda.py; idiomas/__init__.py junta esta tabela à de pt.py."""

TEXTOS: dict[str, str] = {
    # ---- a janela ----
    "ui.cfd.d_haste": "Diâmetro da haste da sonda:",
    "ui.cfd.insercao": "Distância da parede ao meio da ponta:",
    "ui.cfd.giro_haste": "Lado por onde a haste entra:",
    "ui.cfd.haste.sem_diametro": "não informado",
    "ui.cfd.nota_haste": "A haste é um cilindro reto que entra pela parede do tubo. A face da ponta olha contra o escoamento, com o "
                         "ângulo da análise de erosão. O lado é um ângulo em volta do tubo, contado a partir de cima no sentido horário "
                         "de quem olha para onde o fluido vai; num tubo vertical, a partir do leste. Sem a marca \"informado\", a sonda "
                         "não tem forma, e o corte fica sem malha.",
    # ---- a aba Results e os desenhos ----
    "ui.cfd.conf.d_haste": "Diâmetro da haste da sonda [m]",
    "ui.cfd.conf.insercao": "Distância da parede ao meio da ponta da sonda [m]",
    "ui.cfd.conf.alfa_haste": "Ângulo entre a face da ponta da sonda e o escoamento [°]",
    "ui.cfd.conf.giro_haste": "Lado por onde a haste da sonda entra [°]",
    "ui.cfd.conf.area_ponta": "Área da face da ponta da sonda [m²]",
    "des.leg.cfd.d_haste": "Diâmetro da haste da sonda",
    "des.leg.cfd.insercao": "Distância da parede ao meio da ponta",
    "des.leg.cfd.alfa_haste": "Ângulo entre a face da ponta e o escoamento",
    "des.leg.cfd.giro_haste": "Lado por onde a haste entra",
    "des.nota.cfd_corte_projetado": "As linhas da malha ao lado da sonda saem um pouco do plano do corte: aqui elas aparecem projetadas "
                                    "nele.",
    "des3d.nota.cfd_haste": "Dentro do tubo, a haste da sonda tem o tamanho verdadeiro. O pedaço que sai dele é esquemático: mostra onde "
                            "ela está.",
    # ---- a erosão na ponta ----
    "ui.cfd.sec.ponta": "Erosão: face da ponta da sonda",
    "ui.cfd.areia.num.ponta": "Perda média na face da ponta da sonda",
    "ui.cfd.areia.num.choques_ponta": "Choques na face da ponta",
    "ui.cfd.areia.num.captura": "Partículas que batem na face / as que ela veria com a areia por igual na seção [-]",
    "ui.cfd.areia.compara_a_ponta": "compare a face da ponta",
    "ui.cfd.areia.empirico_ponta": "O que uma sonda mede é a perda média na face da ponta: pelo CFD, {ponta} mm/ton, com erro de {erro} "
                                   "%. O modelo empírico da análise de base dá para a mesma face {valor} mm/ton. A coluna CFD / empírico "
                                   "não vale para os pontos da tabela, que são médias num disco.",
    "ui.graf.cfd.erosao_ponta": "Média na face da ponta da sonda",
    "ui.graf.cfd.erosao_ponta_texto": "Face da ponta da sonda: média de {ponta} mm/ton. Modelo empírico: {empirico} mm/ton. A média é "
                                      "{vezes} vezes ele.",
    "ui.log.cfd.erodido_ponta": "Erosão de {nome}: {fim}. Média na face da ponta da sonda: {ponta} mm/ton, com erro de {erro} %. Pico: "
                                "{pico} mm/ton.",
    "aviso.cfd.disco_na_haste": "O disco da média ({disco} mm) é mais largo que a haste da sonda ({haste} mm): o pico junta paredes dos "
                                "dois lados dela e pode sair menor. A média na face da ponta não depende do disco.",
    # ---- o que impede a malha ou a conta ----
    "erro.cfd.sem_haste": "O corte tem uma sonda sem o diâmetro da haste. Informe-o na página \"Ponto quente\".",
    "erro.cfd.haste_larga": "O diâmetro da haste da sonda ({valor} mm) tem de ser menor que o do tubo ({d} mm).",
    "erro.cfd.haste_sem_corte": "Numa haste que entra atravessada no tubo, a face da ponta não faz {valor}° com o escoamento: na análise "
                                "de erosão da base, o ângulo da sonda tem de ser menor que 90°.",
    "erro.cfd.haste_fora": "Com o meio da ponta a {valor} D da parede, a face dela, que passa {sobe} mm para cada lado do meio, não cabe "
                           "no tubo.",
    "erro.cfd.haste_angulo": "Com uma haste de {haste} mm neste tubo, a malha em volta da sonda vale até {maximo}° entre a face da "
                             "ponta e o escoamento, e a análise de erosão da base tem {valor}°.",
    "erro.cfd.haste_diametro": "Neste tubo, a malha em volta de uma sonda vale para uma haste de {minimo} a {maximo} mm de diâmetro, e a "
                               "sua tem {valor} mm.",
    "erro.cfd.haste_insercao": "Com esta haste e este ângulo, a malha vale com o meio da ponta de {minimo} a {maximo} D da parede, e ele "
                               "está a {valor} D.",
    "erro.cfd.duas_sondas": "O corte tem duas sondas, nos nós {n} e {outro}, e a malha só faz uma. Diminua os comprimentos até sobrar "
                            "uma.",
    "erro.cfd.haste_perto": "A sonda está perto demais de outro componente ou da ponta do corte: a malha em volta dela precisa de mais "
                            "{falta} m de tubo sem mudar a parede.",
    "erro.cfd.haste_na_curva": "A sonda está num pedaço curvo do tubo: a malha em volta dela precisa de tubo reto até {meia} m do eixo "
                               "da haste, para cada lado.",
    "erro.cfd.haste_girada": "Num corte com um tê, a malha segue o plano dele, e a haste só entra nesse plano ou a 90° dele. O lado "
                             "informado está a {angulo}° do mais perto.",
    "erro.cfd.malha_torcida": "A célula {celula} da malha está torcida demais para a conta das partículas. Diminua o "
                              "tamanho das células do alvo e gere a malha de novo.",
    "erro.cfd.grao_entre_paredes": "Uma célula da malha encosta em mais de duas paredes, e a conta das partículas só leva em conta duas. "
                                   "Diminua o tamanho das células do alvo e gere a malha de novo.",
}
