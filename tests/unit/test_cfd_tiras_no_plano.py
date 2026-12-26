"""O METAL DAS TIRAS E A PAREDE EXATA nos desenhos de uma malha com a carcaça (core/cfd/carcaca/tiras_no_plano.py): cada ponto contra a hélice feita à parte
(tests/carcaca_util.py) e o contorno da tira no corte normal, o que o metal deixa para o fluido contra as células da malha, e o que se mostra quando faltam
medidas ou o plano está perto de uma ponta da carcaça."""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import desenho_campos, desenho_malha, desenho_malha_corte, janela_malha, papel_campo, plano_corte, retalho
from core.cfd.carcaca import tiras_no_plano
from core.geometria.camadas import tira
from core.geometria.camadas.tira import Escondido
from core.geometria.primitivas import Poligono, Rotulo, Tracado
from tests import malha_casos
from tests.carcaca_util import MM, Helice, R
from tests.malha_casos import DUTO, TIRA, carcaca, caso
from tests.unit.test_cfd_carcaca_desenhos import FORMAS, _area_exata


@pytest.fixture(scope="module", params=FORMAS)
def forma(request):
    res = carcaca(tira=FORMAS[request.param])
    return res, Helice(res.malha, replace(TIRA, **FORMAS[request.param]))


@pytest.fixture(scope="module")
def uma():
    return carcaca()


def _pecas(desenho, tipo) -> list:
    return [p for p in desenho.pecas if isinstance(p, tipo)]


def _da_linha(pontos: np.ndarray, linha: np.ndarray) -> np.ndarray:
    """A distância de cada um dos `pontos` (n, 2) à linha quebrada (m, 2)."""
    a, ate = linha[:-1], np.diff(linha, axis=0)
    menor = np.full(len(pontos), np.inf)
    for p, d in zip(a, ate):
        t = np.clip((pontos - p) @ d / max(float(d @ d), 1.0e-30), 0.0, 1.0)
        menor = np.minimum(menor, np.linalg.norm(pontos - p - t[:, None] * d, axis=1))
    return menor


def _contorno(malha, dela=TIRA) -> np.ndarray:
    """O da tira `dela`, fechado [mm]."""
    perf = malha.enrolado.molde.vao.molhada.perfil
    um, outro = tira.lados(perf, tira.escondido(dela, perf))
    return np.concatenate([um, outro[::-1], um[:1]])


def _fora_da_tira(exata: Helice, pontos: np.ndarray, linha: np.ndarray) -> float:
    """A maior distância dos `pontos` à `linha` do corte da tira que os tem, ou da que está até três adiante ou atrás [mm]."""
    menor = np.full(len(pontos), np.inf)
    for mais in range(-3, 4):
        menor = np.minimum(menor, _da_linha(exata.no_corte(pontos, mais)[0], linha))
    return float(menor.max())


def _dentro(poligono: np.ndarray, pontos: np.ndarray) -> np.ndarray:
    """Quais dos `pontos` estão no polígono: as vezes que uma semirreta lhe cruza a beira."""
    a, b = poligono, np.roll(poligono, -1, axis=0)
    cruza = np.zeros(len(pontos), dtype=int)
    for (xa, ya), (xb, yb) in zip(a.tolist(), b.tolist()):
        passa = (ya > pontos[:, 1]) != (yb > pontos[:, 1])
        cruza[passa] += pontos[passa, 0] < xa + (pontos[passa, 1] - ya) * (xb - xa) / (yb - ya)
    return cruza % 2 == 1


def _da_secao(res):
    """(o retalho, o tubo, a estação do meio, o centro e a tangente dela)."""
    r, = retalho.no_plano(res.malha, False)
    i, k = janela_malha.estacao_do_meio(res.malha)
    tubo = res.malha.tubos[i]
    return r, tubo, k, *tubo.varredura.triedros(tubo.estacoes[[k]])[0][:2]


# ---- a seção -----------------------------------------------------------------------------------------------------------------------------------------------
def test_a_secao_na_tira_exata(forma):
    """O metal e a parede estão no plano e na tira exata; a parede vai de um gancho ao seguinte, uma linha por tira, e a malha encosta nela por cordas."""
    res, exata = forma
    r, tubo, k, centro, tangente = _da_secao(res)
    metal, parede = r.solido.metal, r.solido.parede
    assert len(metal) == len(parede) == exata.tira.entradas and r.solido.inteiro
    for p in (*metal, *parede):
        assert np.abs((p - centro) @ tangente).max() < 1.0e-9 * R
    perf = exata.molhada.perfil
    contorno, molhado = _contorno(res.malha), tira.molhado_da_tira(perf)
    fundo = np.array([[perf.x_fundo, perf.profundidade], [perf.x_fundo + perf.fora, perf.profundidade]])
    for p in metal:
        assert _fora_da_tira(exata, p, contorno) < 1.0e-6
    for p in parede:
        assert _fora_da_tira(exata, p, np.concatenate([molhado, fundo])) < 1.0e-6
        ate = p - centro
        eixos = np.linalg.svd(tangente[None])[2][1:]
        angulo = np.unwrap(np.arctan2(ate @ eixos[1], ate @ eixos[0]))
        assert np.abs(np.diff(angulo)).max() < 1.02 * math.radians(2.0), "a linha dá a volta a passos de 2°"
        assert abs(angulo[-1] - angulo[0]) == pytest.approx(2.0 * math.pi / exata.tira.entradas, rel=1.0e-2)
        anda = np.diff(angulo)[np.abs(np.diff(angulo)) > 1.0e-9] * np.sign(angulo[-1] - angulo[0])
        assert np.all(np.diff(np.sign(anda)) >= 0.0), "ela só volta atrás uma vez, na volta do gancho"
    # o fundo acaba onde o gancho da tira seguinte encosta; as duas são rígidas, cada uma na tangente da curva no lugar dela, e a um passo uma da outra
    # afastam-se passo²/(2·Rc) da mesma reta
    for p, seguinte in zip(parede, [*parede[1:], parede[0]]):
        assert np.linalg.norm(p[-1] - seguinte[0]) < (perf.p * MM) ** 2 / (2.0 * DUTO.mbr)
    # a malha: cada canto do contorno dela está na parede ou entre ela e uma corda de um passo em volta, fora os do plano que lhe fecha o vão
    flecha = (R + perf.profundidade * MM) * (1.0 - math.cos(math.pi / res.malha.secao.n_volta))
    linhas, cantos = ([desenho_malha.no_papel(tubo, k, p) for p in x] for x in (parede, r.do_alvo))
    longe = np.min([_da_linha(np.concatenate(cantos), linha) for linha in linhas], axis=0)
    assert np.quantile(longe, 0.9) < 1.02 * flecha and longe.max() < perf.folga * MM


@pytest.mark.parametrize("raio_da_curva, ha", [(0.3, True), (0.2, False)])
def test_a_secao_numa_curva_fechada(raio_da_curva, ha, monkeypatch):
    """Quanto mais a curva fecha, mais o ângulo que um pedaço do perfil dá muda em volta. A 0.3 m, seis diâmetros, a linha ainda é a exata; a 0.2 m o plano
    passa mais de uma vez no mesmo ponto do perfil, e a parede que se desenha é a da malha."""
    monkeypatch.setattr(malha_casos, "DUTO", replace(DUTO, mbr=raio_da_curva))
    muda = {"folga_min": 0.7, "folga_max": 6.0}
    res = carcaca(tira=muda)
    r, _tubo, _k, centro, tangente = _da_secao(res)
    assert (r.solido is not None) == ha and len(_pecas(desenho_malha.desenhar_secao(res), Poligono)) == ha
    if ha:
        exata, contorno = Helice(res.malha, replace(TIRA, **muda), raio_da_curva), _contorno(res.malha, replace(TIRA, **muda))
        metal, = r.solido.metal
        assert np.abs((metal - centro) @ tangente).max() < 1.0e-9 * R and _fora_da_tira(exata, metal, contorno) < 1.0e-6


def test_a_area_do_metal_na_secao(forma):
    """O plano corta cada ponto do perfil num ângulo só: um elemento dx·dy dá r·dψ·dy, com 2π por volta da hélice, e o metal todo tem
    (2π/p)·∫(R + y)·dx·dy do corte normal da tira. A curva só muda isso de um lado para o outro."""
    res, exata = forma
    r, tubo, k, _centro, _tangente = _da_secao(res)
    c, p = _contorno(res.malha), exata.molhada.perfil.p
    cruzado = c[:-1, 0] * c[1:, 1] - c[1:, 0] * c[:-1, 1]
    area, momento = cruzado.sum() / 2.0, float((cruzado * (c[:-1, 1] + c[1:, 1])).sum()) / 6.0
    esperada = 2.0 * math.pi / p * abs(R / MM * area + momento)
    no_papel = [desenho_malha.no_papel(tubo, k, x) / MM for x in r.solido.metal]
    soma = sum(abs(float((x[:, 0] * np.roll(x[:, 1], -1) - np.roll(x[:, 0], -1) * x[:, 1]).sum())) / 2.0 for x in no_papel)
    assert soma == pytest.approx(esperada, rel=0.01)


def test_o_metal_nao_tapa_o_fluido(forma):
    """O meio de nenhuma célula cai no metal mais do que uma corda da malha se afasta do arco; no corte, em que ela segue o perfil sem cordas, nenhum cai.
    A parede é a beira do metal; e o que ela fecha tem a área do furo e dos vãos."""
    res, exata = forma
    flecha = (R + exata.molhada.perfil.profundidade * MM) * (1.0 - math.cos(math.pi / res.malha.secao.n_volta))
    for papel, cabe in ((papel_campo.da_secao(res), flecha), (papel_campo.do_corte(res), 0.0)):
        poligonos = [np.array(p.pontos) for p in papel.enfeites if isinstance(p, Poligono)]
        meios = papel.faces.quadrilateros.mean(axis=1)
        assert poligonos
        for p in poligonos:
            la = meios[_dentro(p, meios)]
            assert not len(la) or _da_linha(la, np.concatenate([p, p[:1]])).max() < cabe
    r, tubo, k, _centro, _tangente = _da_secao(res)
    metal, parede = ([desenho_malha.no_papel(tubo, k, p) for p in x] for x in (r.solido.metal, r.solido.parede))
    uma_corda = 1.01 * (R + (exata.molhada.perfil.profundidade + exata.molhada.perfil.t) * MM) * (1.0 - math.cos(math.radians(1.0)))
    for p, linha in zip(metal, parede):
        assert _da_linha(linha, np.concatenate([p, p[:1]])).max() < uma_corda
    de_fora = np.concatenate(parede)
    area = abs(float((de_fora[:, 0] * np.roll(de_fora[:, 1], -1) - np.roll(de_fora[:, 0], -1) * de_fora[:, 1]).sum())) / 2.0
    n = res.malha.secao.n_volta
    assert area == pytest.approx(_area_exata(exata, tubo.estacoes[k]) / (math.sin(2.0 * math.pi / n) / (2.0 * math.pi / n)), rel=2.0e-3)


# ---- o corte pelo eixo -------------------------------------------------------------------------------------------------------------------------------------
def test_o_corte_na_tira_exata(forma):
    """Cada polígono é uma tira posta no plano do corte, cortada só nas duas pontas dele; de cada lado há uma por passo."""
    res, exata = forma
    malha, corte = res.malha, plano_corte.do_corte(res)
    centro, normal = np.array(corte.centro), np.cross(*corte.eixos)
    (_i, a, b), = corte.janela.trechos()
    tubo = malha.tubo_da_carcaca
    pontas = tubo.varredura.triedros(tubo.estacoes[[a, b]])[:, :2]
    contorno, um_lado = _contorno(malha), []
    for r in corte.retalhos:
        assert r.solido.inteiro and r.solido.parede is None
        juntos = np.concatenate(r.solido.metal)
        assert np.abs((juntos - centro) @ normal).max() < 1.0e-9
        entre = np.stack([(juntos - pontas[0, 0]) @ pontas[0, 1], (pontas[1, 0] - juntos) @ pontas[1, 1]])
        assert entre.min() > -1.0e-12
        nas_pontas = entre.min(axis=0) < 1.0e-9
        assert 0 < nas_pontas.sum() < 40 and _fora_da_tira(exata, juntos[~nas_pontas], contorno) < 1.0e-6
        # todas as que chegam ao pedaço, que acaba em trechos retos: as cotas de uma põem-na de s_t + x_min a s_t + x_max
        psi = float(exata.no_corte(juntos[:1])[2][0])
        s_t = exata.origem + np.arange(-200, 200) * exata.passo + exata.por_radiano * psi
        das_cotas = np.sort(exata.contra * (np.array([contorno[:, 0].min(), contorno[:, 0].max()]) - exata.meio) / exata.seno * MM)
        entram = (s_t + das_cotas[1] > tubo.estacoes[a]) & (s_t + das_cotas[0] < tubo.estacoes[b])
        assert len(r.solido.metal) == entram.sum()
        inteiras = [p for p in r.solido.metal if len(p) == len(contorno) - 1]
        onde = np.sort([exata.lugar(p.mean(axis=0)[None])[0] for p in inteiras])
        assert len(inteiras) >= 4 and np.diff(onde) == pytest.approx(np.full(len(onde) - 1, exata.passo), rel=2.5e-2)
        um_lado.append(onde)
    # do outro lado do duto a hélice andou meia volta
    meia = abs(um_lado[0][0] - um_lado[1][0]) % exata.passo
    esperada = (exata.tira.entradas * exata.passo / 2.0) % exata.passo
    assert min(abs(meia - esperada), exata.passo - abs(meia - esperada)) < 0.05 * exata.passo


def test_perto_das_pontas_nao_ha_metal(forma):
    """A parede passa ali do furo liso à carcaça. O corte do tubo inteiro só mostra tiras onde ela já é a delas; a seção fica com a parede da malha."""
    res, exata = forma
    malha, tubo = res.malha, res.malha.tubo_da_carcaca
    t, m = malha.enrolado.encaixe, malha.enrolado.m
    margem = t.liso + t.passagem
    s = exata.lugar(np.concatenate(tiras_no_plano.no_corte(malha, 0, 0, tubo.n_ao_longo).metal))
    formadas = tubo.estacoes[[t.k0 + margem - 1, t.k0 + t.estacoes - margem + 1]]
    assert formadas[0] < s.min() < formadas[0] + 2.0 * exata.passo and formadas[1] - 2.0 * exata.passo < s.max() < formadas[1]
    assert tiras_no_plano.no_corte(malha, 0, 0, t.k0 + t.liso) is None
    assert tiras_no_plano.na_secao(malha, t.k0 + margem + m - 1) is None and tiras_no_plano.na_secao(malha, t.k0 + margem + m) is not None
    assert tiras_no_plano.na_secao(malha, t.k0 + t.estacoes - margem - m) is not None
    assert tiras_no_plano.na_secao(malha, t.k0 + t.estacoes - margem - m + 1) is None


def test_a_parede_do_desenho_e_a_exata(forma):
    """Nos dois desenhos da seção, o da malha e o de um campo."""
    res, _exata = forma
    r, tubo, k, _centro, _tangente = _da_secao(res)
    esperada = [desenho_malha.no_papel(tubo, k, p) for p in r.solido.parede]
    for pecas in (desenho_malha.desenhar_secao(res).pecas, papel_campo.da_secao(res).enfeites):
        parede, = (p for p in pecas if isinstance(p, Tracado) and p.estilo == "erosao")
        assert len(parede.linhas) == len(esperada) and all(np.array_equal(np.array(a), b) for a, b in zip(parede.linhas, esperada))


def test_a_secao_sem_o_metal(uma, monkeypatch):
    """Quando ele não se sabe ali, a parede que se desenha é a da malha, e a nota do metal não sai."""
    monkeypatch.setattr(tiras_no_plano, "na_secao", lambda _malha, _k: None)
    des = desenho_malha.desenhar_secao(uma)
    r, tubo, k, _centro, _tangente = _da_secao(uma)
    parede, = (p for p in _pecas(des, Tracado) if p.estilo == "erosao")
    assert np.array_equal(np.array(parede.linhas), desenho_malha.no_papel(tubo, k, np.array(r.do_alvo))) and not _pecas(des, Poligono)
    assert des.notas == ["des.nota.cfd_malha_secao", "des.nota.cfd_secao_carcaca", "des.nota.cfd_malha_prevista"]


# ---- o que o desenho diz -----------------------------------------------------------------------------------------------------------------------------------
def test_sem_a_largura_da_tira(uma):
    """Ela só decide os braços dos ganchos: sem ela a malha é a mesma, e o desenho mostra o resto e diz o que falta."""
    sem = carcaca(tira={"largura": None})
    assert sem.malha.impressao() == uma.malha.impressao() and sem.malha.escondido is None and uma.malha.escondido is not None
    perf = uma.malha.enrolado.molde.vao.molhada.perfil
    um, outro = tira.lados(perf, Escondido(0.0, 0.0))
    exata = Helice(sem.malha, TIRA)
    com, da_falta = (retalho.no_plano(x.malha, False)[0].solido for x in (uma, sem))
    assert not da_falta.inteiro and _fora_da_tira(exata, da_falta.metal[0], np.concatenate([um, outro[::-1], um[:1]])) < 1.0e-6
    assert all(np.array_equal(a, b) for a, b in zip(com.parede, da_falta.parede))
    for desenhar in (desenho_malha.desenhar_secao, desenho_malha_corte.desenhar_corte):
        assert [n for n in desenhar(uma).notas if "metal" in n] == ["des.nota.cfd_metal"]
        assert [n for n in desenhar(sem).notas if "metal" in n] == ["des.nota.cfd_metal", "des.nota.cfd_metal_sem_largura"]


def test_o_metal_fica_por_baixo_da_parede(uma):
    """A linha vermelha, meia sobre o metal e meia sobre o fluido, vê-se inteira; e o metal tapa o que as cordas da malha põem dentro dele."""
    papeis = (papel_campo.da_secao(uma).enfeites, papel_campo.do_corte(uma).enfeites)
    for pecas in (desenho_malha.desenhar_secao(uma).pecas, desenho_malha_corte.desenhar_corte(uma).pecas, *papeis):
        ordem = ["metal" if isinstance(p, Poligono) else p.estilo for p in pecas if isinstance(p, (Poligono, Tracado))]
        ultimo = len(ordem) - 1 - ordem[::-1].index("metal")
        assert ultimo < ordem.index("erosao") and all(estilo == "malha" for estilo in ordem[:ordem.index("metal")])
        assert {p.estilo for p in pecas if isinstance(p, Poligono)} == {"metal"}


def test_o_nome_do_lado_fica_fora_do_metal(uma):
    perf = uma.malha.enrolado.molde.vao.molhada.perfil
    fora = R + (perf.profundidade + perf.t) * MM
    for pecas in (desenho_malha.desenhar_secao(uma).pecas, papel_campo.da_secao(uma).enfeites):
        rotulo, = (p for p in pecas if isinstance(p, Rotulo))
        poligonos = [np.array(p.pontos) for p in pecas if isinstance(p, Poligono)]
        assert max(float(np.hypot(*p.T).max()) for p in poligonos) == pytest.approx(fora, rel=2.0e-3)
        assert math.hypot(*rotulo.ponto) == pytest.approx(1.12 * fora, rel=1.0e-12)


def test_as_outras_malhas_ficam_como_eram():
    """Sem uma carcaça na malha não há metal nem nota dele."""
    res = caso("curva")
    for des in (desenho_malha.desenhar_secao(res), desenho_malha_corte.desenhar_corte(res)):
        assert not _pecas(des, Poligono) and not [n for n in des.notas if "metal" in n]
    assert retalho.notas_do_solido([]) == [] and desenho_campos.VELOCIDADE
