"""OS DESENHOS da análise de CFD (core/cfd/desenho.py e core/cfd/cena.py), sem Qt: as paredes do corte refeitas à mão, o plano
do papel, as cotas que somam a linha de centro, os números que não caem uns por cima dos outros, um texto só no alvo, e a
cena 3D com o diâmetro e os comprimentos do domínio."""
from __future__ import annotations

import itertools
import math

import pytest

from core.cfd import desenho, dominio
from core.cfd.cena import cena_cfd
from core.cfd.linha_centro import TUBO, LinhaCentro, Reta, Segmento
from core.dnv import executor
from core.dnv.caso import Caso
from core.geometria import cena3d, isometrico
from core.geometria.primitivas import Arco, Cota, Junta, Linha, Marca, Poligono, Rotulo
from idiomas import LINGUAS, Tradutor
from tests.unit.test_cfd_dominio import BASE, D, LINHA, MEIO_CORDAO, _cfd, _no, _riser, _rota

R = 0.15    # a curva de 1.5 D
X = 0.7     # onde o alvo começa: os 5 D da reciclagem e os 2 D de folga
RAIZ3 = math.sqrt(3.0)


def _isolado(componente, **mudancas):
    caso = Caso(**{**BASE.para_dict(), "componente": componente, "mbr": 2.5})
    return dominio.calcular(_cfd(**mudancas), caso, executor.calcular(caso))


def _perto(a, b, tol=1e-12):
    return math.dist(a, b) <= tol


def _tem_linha(des, a, b, estilo="parede"):
    return any(p.estilo == estilo and (_perto(p.a, a) and _perto(p.b, b) or _perto(p.a, b) and _perto(p.b, a))
               for p in des.pecas if isinstance(p, Linha))


def _de(des, tipo):
    return [p for p in des.pecas if isinstance(p, tipo)]


# ---- o corte, em escala -------------------------------------------------------------------------------------------
def test_as_paredes_da_curva_isolada():
    """Entra por X = 0.7 m em x, vira 90° em volta de (X, 0.15) e sai por 1 m: as paredes a D/2 = 0.05 m da linha de centro."""
    des = desenho.desenhar_corte(_isolado("curva"))
    for a, b in (((0.0, 0.05), (X, 0.05)), ((0.0, -0.05), (X, -0.05)), ((X + 0.1, 0.15), (X + 0.1, 1.15)),
                 ((X + 0.2, 0.15), (X + 0.2, 1.15)), ((0.0, 0.05), (0.0, -0.05)), ((X + 0.1, 1.15), (X + 0.2, 1.15))):
        assert _tem_linha(des, a, b), (a, b)
    arcos = {round(p.raio, 12): p for p in _de(des, Arco)}
    assert sorted(arcos) == [0.10, 0.15, 0.20] and arcos[0.15].estilo == "eixo"
    for arco in arcos.values():
        assert _perto(arco.centro, (X, 0.15)) and math.isclose(arco.fim - arco.inicio, math.pi / 2.0, rel_tol=1e-12)
    assert _tem_linha(des, (0.5, 0.05), (0.5, -0.05), "trajetoria")   # o plano copiado, a 5 D = 0.5 m da entrada e 2 D antes do alvo
    # o impacto a α = 30° do começo da curva, no extradorso
    (marca,) = _de(des, Marca)
    assert _perto(marca.ponto, (X + 0.2 * 0.5, 0.15 - 0.2 * RAIZ3 / 2.0))
    assert des.notas == ["des.nota.cfd_plano", "des.nota.cfd_cotas"]


def test_as_paredes_do_te_cego_isolado():
    """O nó a X + D/2: a parede do lado do ramal acaba no canto de montante (X) e volta no de jusante (X + D); a outra e a perna
    cega vão ao fundo, 1 D depois da boca (X + 2·D); o ramal sobe entre x = X e x = X + D até D/2 + 1 m do nó."""
    des = desenho.desenhar_corte(_isolado("te_cego"))
    for a, b in (((0.0, 0.05), (X, 0.05)), ((0.0, -0.05), (X, -0.05)), ((X, -0.05), (X + 0.2, -0.05)),
                 ((X + 0.1, 0.05), (X + 0.2, 0.05)), ((X, 0.05), (X, 1.05)), ((X + 0.1, 0.05), (X + 0.1, 1.05)),
                 ((X, 1.05), (X + 0.1, 1.05))):
        assert _tem_linha(des, a, b), (a, b)
    assert _tem_linha(des, (X + 0.2, 0.05), (X + 0.2, -0.05), "erosao")      # o fundo cego, onde a areia bate
    assert _perto(_de(des, Marca)[0].ponto, (X + 0.2, 0.0))
    (perna,) = [x for x in des.legenda if x.chave == "des.leg.cfd.perna"]
    assert math.isclose(perna.valor, D, rel_tol=1e-12)


def test_o_cordao_da_solda_isolada():
    """O cordão começa em X e tem h = 2 mm no meio, a h/tan(30°) do pé: um arco em cada parede, para dentro do tubo."""
    des = desenho.desenhar_corte(_isolado("solda_face"))
    cordoes = _de(des, Poligono)
    assert len(cordoes) == 2
    for cordao, sinal in zip(cordoes, (1.0, -1.0)):
        x = [p[0] for p in cordao.pontos]
        altura = [D / 2.0 - sinal * p[1] for p in cordao.pontos]
        assert math.isclose(min(x), X, rel_tol=1e-12) and math.isclose(max(x), X + 2.0 * MEIO_CORDAO, rel_tol=1e-12)
        assert min(altura) >= -1e-15 and math.isclose(max(altura), 0.002, rel_tol=1e-12)
        raio = 0.002 / (1.0 - math.cos(math.radians(60.0)))         # h = R·(1 − cos 60°)
        for a, h in zip(x, altura):                                  # no arco de centro (o meio, R − h acima da parede)
            assert math.isclose(math.hypot(a - X - MEIO_CORDAO, h + raio - 0.002), raio, rel_tol=1e-9)
    legenda = {x.chave: x.valor for x in des.legenda}
    assert legenda["des.leg.cfd.h_cordao"] == 0.002 and legenda["des.leg.cfd.alfa_cordao"] == 60.0


def test_as_paredes_da_reducao():
    """O cone de D a D2 com o ângulo da base: o comprimento (D − D2)/(2·tan α) e as paredes de D/2 a D2/2."""
    res = _isolado("reducao")
    caso = res.caso
    cone = (caso.d - caso.d2) / 2.0 / math.tan(math.radians(caso.alfa_reducao))
    des = desenho.desenhar_corte(res)
    fim = X + cone
    for sinal in (1.0, -1.0):
        assert _tem_linha(des, (X, sinal * caso.d / 2.0), (fim, sinal * caso.d2 / 2.0))
        assert _tem_linha(des, (fim, sinal * caso.d2 / 2.0), (fim + 1.0, sinal * caso.d2 / 2.0))


def test_a_catenaria_tem_as_paredes_a_meio_diametro():
    """Cada ponto das paredes do corte no TDP a D/2 da linha de centro exata, medido na normal."""
    _e, res = _riser()
    r = dominio.calcular(_cfd(), _e, res)
    des, linha = desenho.desenhar_corte(r), r.dominio.linha
    plano = desenho.plano_da_linha(linha)
    vertices = {p for x in _de(des, Linha) if x.estilo == "parede" for p in (x.a, x.b)}
    centro = [plano.papel(linha.ponto(linha.comprimento * i / 40000)) for i in range(40001)]
    passo = linha.comprimento / 40000
    conferidos = 0
    for v in itertools.islice(sorted(vertices), 0, None, 7):
        distancia = min(math.dist(v, c) for c in centro)
        assert r.caso.d / 2.0 - 1e-12 <= distancia <= math.hypot(r.caso.d / 2.0, passo)
        conferidos += 1
    print(len(vertices), conferidos)
    assert conferidos >= 3


@pytest.mark.parametrize("componente", ["curva", "te_cego", "reducao", "tubo_reto", "flexivel", "solda_face", "solda_jusante"])
def test_as_cotas_somam_a_linha_de_centro(componente):
    res = _isolado(componente)
    des = desenho.desenhar_corte(res)
    cotas = _de(des, Cota)
    assert [c.chave for c in cotas] == [chave for _ident, chave in desenho.COTAS]
    assert math.isclose(math.fsum(c.valor for c in cotas), res.dominio.linha.comprimento, rel_tol=1e-14)
    assert _perto(cotas[0].b, cotas[1].a) and _perto(cotas[1].b, cotas[2].a)
    # a do alvo do outro lado das duas, com o texto para longe do tubo
    assert cotas[0].deslocamento == cotas[2].deslocamento == -cotas[1].deslocamento != 0.0


def test_a_sonda_isolada_nao_tem_cota_do_alvo():
    """O tamanho do elemento da sonda não é uma entrada: ela é um ponto da linha, e a nota o diz."""
    des = desenho.desenhar_corte(_isolado("sonda"))
    assert [c.chave for c in _de(des, Cota)] == ["des.cota.cfd.montante", "des.cota.cfd.jusante"]
    assert "des.nota.cfd_sem_medida" in des.notas
    assert "des.nota.cfd_sem_medida" not in desenho.desenhar_corte(_isolado("solda_face")).notas


# ---- o plano do papel ---------------------------------------------------------------------------------------------
def _linha(*pontos):
    segmentos = []
    for a, b in zip(pontos, pontos[1:]):
        comprimento = math.dist(a, b)
        reta = Reta(a, tuple((y - x) / comprimento for x, y in zip(a, b)), comprimento)
        segmentos.append(Segmento(reta, TUBO, None, D, D))
    return LinhaCentro(segmentos)


@pytest.mark.parametrize("pontos, x, y", [
    (((0, 0, 0), (1, 0, 0), (1, 0, 1)), (1, 0, 0), (0, 0, 1)),                       # vertical: a vertical para cima
    (((0, 0, 1), (-1, 0, 1), (-1, 0, 0)), (-1, 0, 0), (0, 0, 1)),                    # escoando para −x: ainda para a direita
    (((0, 0, 0), (0, 1, 0), (1, 1, 0)), (0, 1, 0), (-1, 0, 0)),                      # horizontal: a entrada para a direita
    (((0, 0, 0), (0, 0, 2)), None, (0, 0, 1)),                                       # uma reta vertical sobe no papel
    (((0, 0, 0), (0.6, 0.8, 0)), (0.6, 0.8, 0), (0, 0, 1)),                          # uma reta horizontal: o plano vertical
], ids=["vertical", "vertical_para_tras", "horizontal", "reta_vertical", "reta_horizontal"])
def test_o_plano_da_linha(pontos, x, y):
    plano = desenho.plano_da_linha(_linha(*(tuple(map(float, p)) for p in pontos)))
    if x is not None:
        assert _perto(plano.x, x)
    assert _perto(plano.y, y)
    assert abs(sum(a * b for a, b in zip(plano.x, plano.y))) <= 1e-15


def test_a_linha_fora_de_um_plano_sai_isometrica():
    rota, conta = _rota(*LINHA)
    r = dominio.calcular(_cfd(("no", 3, "te_cego"), l_montante_d=205.0, l_jusante_d=205.0), rota, conta)
    assert desenho.plano_da_linha(r.dominio.linha) is None
    des = desenho.desenhar_corte(r)
    assert des.notas[0] == "des.nota.cfd_isometrico"
    linha = r.dominio.linha
    assert _perto(_de(des, Junta)[0].ponto, isometrico.projetar(linha.ponto(0.0)))
    assert math.isclose(math.fsum(c.valor for c in _de(des, Cota)), linha.comprimento, rel_tol=1e-14)
    # o tê é o alvo: um texto só, com o número e o nome; as duas curvas, o nome
    textos = [(p.chave, dict(p.campos)) for p in _de(des, Rotulo)]
    assert textos == [("des.cfd.componente_no", {"componente": "curva", "n": 2}),
                      ("des.cfd.componente_no", {"componente": "curva", "n": 4}),
                      ("des.cfd.alvo_componente_no", {"n": r.alvo.posicao, "componente": "te_cego", "no": 3})]


# ---- os textos ----------------------------------------------------------------------------------------------------
def test_o_lado_de_fora():
    """Numa dobra, o oposto do lado para que a linha vira; numa reta, para cima; numa vertical, para a esquerda."""
    meio = math.sqrt(0.5)
    assert _perto(desenho.para_fora((1.0, 0.0), (0.0, 1.0)), (meio, -meio))
    assert _perto(desenho.para_fora((1.0, 0.0), (0.0, -1.0)), (meio, meio))
    assert desenho.para_fora((2.0, 0.0), (1.0, 0.0)) == (0.0, 1.0) == desenho.para_fora((-1.0, 0.0), (-1.0, 0.0))
    assert desenho.para_fora((0.0, 3.0), (0.0, 1.0)) == (-1.0, 0.0) == desenho.para_fora((0.0, -1.0), (0.0, -1.0))
    # o texto cresce para longe: à direita do ponto, a caixa começa nele e fica centrada na altura; acima, acaba nele
    assert desenho.encaixe((1.0, 0.0)) == (0.0, 0.5) and desenho.encaixe((-1.0, 0.0)) == (1.0, 0.5)
    assert desenho.encaixe((0.0, 1.0)) == (0.5, 1.0) and desenho.encaixe((0.0, -1.0)) == (0.5, 0.0)


@pytest.mark.parametrize("alvo", [None, ("ponto", 12, "flexivel")], ids=["o_primeiro", "o_do_meio"])
def test_os_numeros_do_riser_nao_se_encostam(alvo):
    e, conta = _riser()
    r = dominio.calcular(_cfd(alvo), e, conta)
    des = desenho.desenhar_registro(r)
    numeros = [p for p in _de(des, Rotulo) if p.ident.startswith("quente:")]
    papel = [(p.u, p.z) for p in conta.perfil.pontos]
    escala = isometrico.extensao(papel, 0.0)   # menor que a do desenho, que tem o corte a mais
    print([dict(p.campos)["n"] for p in numeros], len(r.registro))
    assert 1 < len(numeros) <= desenho.N_MARCADOS < len(r.registro)
    for a, b in itertools.combinations(numeros, 2):
        assert math.dist(a.ponto, b.ponto) >= desenho.FRACAO_ENTRE * escala * (1.0 - 1e-12)
    assert [p.ident for p in numeros if p.chave == "des.cfd.alvo"] == [desenho.ident_ponto(r.alvo)]
    assert len(_de(des, Marca)) == 1 and _perto(_de(des, Marca)[0].ponto, papel[r.alvo.identidade.inicio - 1])


def test_todos_os_pontos_de_uma_rota_curta_tem_numero():
    rota, conta = _rota(*LINHA)
    r = dominio.calcular(_cfd(), rota, conta)
    des = desenho.desenhar_registro(r)
    numeros = [p for p in _de(des, Rotulo) if p.ident.startswith("quente:")]
    assert sorted(dict(p.campos)["n"] for p in numeros) == [p.posicao for p in r.registro]
    # o número do nó em que há um ponto quente fica do outro lado dele, à mesma distância; o de um nó sem ele, onde a rota o põe
    quentes = {p.ident: p for p in numeros}
    nos = {p.ident: p for p in _de(des, Rotulo) if p.ident.startswith("no:")}
    da_rota = {p.ident: p for p in _de(isometrico.desenhar(r.base.rota), Rotulo)}
    com_ponto = {p.identidade.inicio for p in r.registro if p.identidade.tipo == "no"}
    assert com_ponto == {1, 2, 3, 4} and nos["no:5"] == da_rota["no:5"]
    for n in com_ponto:
        no, quente = nos[f"no:{n}"], quentes[f"quente:no:{n}"]
        assert no.ponto == da_rota[f"no:{n}"].ponto and no.campos == da_rota[f"no:{n}"].campos
        do_no = (no.ponto[0] + no.afastamento[0], no.ponto[1] + no.afastamento[1])
        do_ponto = (quente.ponto[0] + quente.afastamento[0], quente.ponto[1] + quente.afastamento[1])
        assert _perto(((do_no[0] + do_ponto[0]) / 2.0, (do_no[1] + do_ponto[1]) / 2.0), quente.ponto)
        assert no.encaixe == pytest.approx((1.0 - quente.encaixe[0], 1.0 - quente.encaixe[1]))


@pytest.mark.parametrize("solda", ["solda_face", "solda_jusante"])
@pytest.mark.parametrize("n", [1, 3])
def test_a_solda_na_ponta_da_rota(solda, n):
    """O nó da ponta fica no meio do cordão: o pé dele passa meia largura da linha da rota, e o registro, o corte e a cena
    saem do mesmo jeito que com ela no meio."""
    nos = [_no(0, 0, 0), _no(10, 0, 0, "curva", 1.5), _no(10, 10, 0)]
    nos[n - 1]["componente"] = solda
    rota, conta = _rota(*nos)
    for alvo in ((("no", n, solda)), ("no", 2, "curva")):
        r = dominio.calcular(_cfd(alvo), rota, conta)
        numeros = [p for p in _de(desenho.desenhar_registro(r), Rotulo) if p.ident.startswith("quente:")]
        assert sorted(dict(p.campos)["n"] for p in numeros) == [p.posicao for p in r.registro] and len(numeros) == 4
        assert _de(desenho.desenhar_corte(r), Cota) and cena_cfd(r).pecas
    solda_ = next(p for p in r.registro if p.identidade.inicio == n and p.identidade.tipo == "no")
    fora = r.tracado.linha.comprimento + MEIO_CORDAO if n == 3 else -MEIO_CORDAO
    assert math.isclose(solda_.s0 if n == 1 else r.tracado.componentes[-1].s1, fora, rel_tol=1e-12)


def test_o_corte_no_registro_cobre_o_que_o_corte_tem():
    """A faixa do corte, no isométrico, vai da entrada à saída do domínio; no riser, do prolongamento horizontal ao arco."""
    rota, conta = _rota(*LINHA)
    r = dominio.calcular(_cfd(("no", 3, "te_cego")), rota, conta)
    faixa = [p for p in _de(desenho.desenhar_registro(r), Linha) if p.estilo == desenho.CORTE]
    linha = r.dominio.linha
    assert _perto(faixa[0].a, isometrico.projetar(linha.ponto(0.0)))
    assert _perto(faixa[-1].b, isometrico.projetar(linha.ponto(linha.comprimento)))
    e, conta = _riser()
    r = dominio.calcular(_cfd(), e, conta)
    faixa = [p for p in _de(desenho.desenhar_registro(r), Linha) if p.estilo == desenho.CORTE]
    fundo = conta.perfil.pontos[-1]
    assert _perto(faixa[0].a, (fundo.u + r.dominio.extensao_montante, 0.0), 1e-9)


def test_um_componente_sozinho_nao_tem_registro_a_desenhar():
    assert desenho.desenhar_registro(_isolado("curva")) is None


def test_cada_texto_tem_um_nome_so_e_cada_alvo_o_seu_arranjo():
    """O arranjo do usuário vai pelo nome: dois textos com o mesmo nome andariam juntos, e um texto arrastado no corte de um
    alvo apareceria fora do lugar no corte de outro."""
    rota, conta = _rota(*LINHA)
    nomes = []
    for alvo in (("no", 2, "curva"), ("no", 3, "te_cego")):
        r = dominio.calcular(_cfd(alvo), rota, conta)
        for des in (desenho.desenhar_registro(r), desenho.desenhar_corte(r)):
            idents = [p.ident for p in des.pecas if isinstance(p, (Rotulo, Cota)) and p.ident]
            assert len(set(idents)) == len(idents) > 0
        nomes.append(set(idents))
    assert not nomes[0] & nomes[1]


@pytest.mark.parametrize("lingua", LINGUAS)
def test_os_textos_dos_desenhos_nas_linguas(lingua):
    t = Tradutor(lingua)
    rota, conta = _rota(*LINHA)
    resultados = [dominio.calcular(_cfd(), rota, conta), _isolado("sonda"), _isolado("curva")]
    for r in resultados:
        cena = cena_cfd(r)
        chaves = [(p.chave, dict(p.campos)) for p in desenho.desenhar_corte(r).pecas if isinstance(p, Rotulo)]
        chaves += [(p.chave, dict(p.campos)) for p in cena.rotulos] + [(c, dict(k)) for c, k in cena.notas]
        chaves += [(c, {}) for c in desenho.desenhar_corte(r).notas]
        for chave, campos in chaves:
            texto = t(chave, **campos)
            assert "⟦" not in texto and "{" not in texto and texto, (chave, texto)


# ---- a cena 3D ----------------------------------------------------------------------------------------------------
def test_a_cena_da_curva_tem_o_tamanho_verdadeiro():
    res = _isolado("curva")
    cena, linha = cena_cfd(res), res.dominio.linha
    vertices = [v for p in cena.pecas for v in p.malha.vertices]
    # da entrada em x = −X ao extradorso em x = R + D/2; da parede de baixo ao fim, em R + 1 m
    assert math.isclose(min(v[0] for v in vertices), -X, rel_tol=1e-12)
    assert math.isclose(max(v[0] for v in vertices), R + D / 2.0, rel_tol=1e-12)
    assert math.isclose(max(v[1] for v in vertices), R + 1.0, rel_tol=1e-12)
    assert math.isclose(max(v[2] for v in vertices), D / 2.0, rel_tol=1e-12)
    for v in vertices:   # nas emendas em mitra das cordas de 5°, D/2 dividido por cos 2.5° no máximo
        perto = min(math.dist(v, linha.ponto(linha.comprimento * i / 2000)) for i in range(2001))
        assert D / 2.0 * math.cos(math.radians(2.5)) - 1e-12 <= perto <= D / 2.0 / math.cos(math.radians(2.5)) + 1e-4
    assert {p.item for p in cena.pecas if p.tipo == cena3d.CURVA} == {0}
    assert {p.item for p in cena.pecas if p.tipo == cena3d.TUBO} == {None}   # o tubo acrescentado: sem cor
    assert [m.ponto for m in cena.marcas] == [res.alvo.lugar]


def test_a_cena_da_reducao_e_do_te():
    res = _isolado("reducao")
    cone = next(p for p in cena_cfd(res).pecas if p.tipo == cena3d.REDUCAO)
    d, d2 = res.caso.d, res.caso.d2
    comprimento = (d - d2) / 2.0 / math.tan(math.radians(res.caso.alfa_reducao))
    raios = {(round(v[0], 12), round(math.hypot(v[1], v[2]), 12)) for v in cone.malha.vertices}
    assert raios == {(0.0, round(d / 2.0, 12)), (round(comprimento, 12), round(d2 / 2.0, 12))}
    te = cena_cfd(_isolado("te_cego"))
    tampa = next(p for p in te.pecas if p.tipo == cena3d.TAMPA)
    # o nó a D/2 da entrada do alvo; a boca acaba D/2 depois, e a perna cega tem 1 D
    assert {round(v[0], 12) for v in tampa.malha.vertices} == {0.2}


def test_a_cena_diz_o_alvo_uma_vez():
    rota, conta = _rota(*LINHA)
    r = dominio.calcular(_cfd(("no", 3, "te_cego"), l_montante_d=205.0, l_jusante_d=205.0), rota, conta)
    textos = [p.chave for p in cena_cfd(r).rotulos if p.chave.startswith("des.cfd.")]
    assert textos == ["des.cfd.componente_no"] * 2 + ["des.cfd.entrada", "des.cfd.saida", "des.cfd.alvo_componente_no"]
