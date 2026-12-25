"""O REGISTRO dos pontos quentes (core/cfd/alvo.py), o CORTE (core/cfd/recorte.py) e as entradas da análise de CFD
(core/cfd/caso_cfd.py), com os lugares e os comprimentos refeitos à mão."""
from __future__ import annotations

import copy
import itertools
import math

import pytest

from core.cfd import caso_cfd, dominio
from core.cfd.alvo import corda_reta
from core.cfd.caso_cfd import CasoCFD, Identidade
from core.cfd.caso_escoamento import CasoEscoamento
from core.cfd.caso_malha import CasoMalha
from core.dnv import executor
from core.dnv import riser as riser_dnv
from core.dnv import rota as rota_dnv
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.geometria import riser as rg
from core.geometria import rota as rotag

TOL = 1e-12
# água com areia: a partícula alcança o fluido em milímetros, e o mínimo a montante é o da reciclagem: os 5 D dela e os 2 D de folga
# até o alvo, 0.7 m
BASE = Caso(componente="curva", d=0.1, v_ls=5.0, v_gs=0.0, rho_l=1000.0, mu_l=1.0e-3, d_p_um=250.0)
D = 0.1


def _no(x, y, z, componente="", r=None):
    return {"x": float(x), "y": float(y), "z": float(z), "componente": componente, "r": r}


def _rota(*nos, base=BASE):
    rota = rotag.validar({"linha": "producao", "nos": list(nos)})
    return rota, rota_dnv.calcular(rota, base)


def _cfd(alvo=None, **mudancas):
    return CasoCFD(alvo=None if alvo is None else Identidade(*alvo), **mudancas)


def _chaves(res):
    """Os avisos do corte; os da malha dele são de test_cfd_malha.py."""
    chaves = [a.chave.removeprefix("aviso.cfd.") for a in res.avisos]
    return [c for c in chaves if not c.startswith("malha_") and c != "sem_malha"]


# a linha: uma solda, uma curva de 1.5 D, um tê e uma curva de 5 D
LINHA = (_no(0, 0, 0, "solda_face"), _no(20, 0, 0, "curva", 1.5), _no(20, 20, 0, "te_cego"), _no(20, 20, 20, "curva", 5.0),
         _no(40, 20, 20))
ARCO_1 = 0.15 * math.pi / 2.0
# meia largura do cordão da solda: o arco de círculo de h = 2 mm que sobe da parede a 60° tem a meia corda h/tan(60°/2)
MEIO_CORDAO = 0.002 * math.sqrt(3.0)
ARCO_2 = 0.50 * math.pi / 2.0


def test_o_registro_da_rota_tem_todos_os_componentes_em_ordem():
    rota, res = _rota(*LINHA)
    registro = dominio.pontos_quentes(_cfd(), rota, res)
    assert len(registro) == len(res.itens) == 8
    assert [p.posicao for p in registro] == list(range(1, 9))
    perdas = [p.e_ly_mm_ano for p in registro]
    assert perdas == sorted((i.resultado.e_ly_mm_ano for i in res.itens), reverse=True)
    for p in registro:
        assert p.e_ly_mm_ano == res.itens[p.item].resultado.e_ly_mm_ano
        assert p.identidade.componente == res.itens[p.item].item.componente
    assert registro[0].identidade.componente == res.pior.item.componente and registro[0].motivo == "maior_perda"


def test_o_lugar_do_impacto_na_curva_e_no_te():
    """Curva: α = arctan(1/√3) = 30° do começo; o extradorso está a R + D/2 = 0.2 m do centro (19.85, 0.15).
    Tê: o fundo da perna cega, a D/2 da boca mais 1 D de perna do nó, na direção do tronco."""
    rota, res = _rota(*LINHA)
    por = {p.identidade: p for p in dominio.pontos_quentes(_cfd(), rota, res)}
    curva = por[Identidade("no", 2, "curva")]
    assert math.dist(curva.lugar, (19.85 + 0.2 * 0.5, 0.15 - 0.2 * math.sqrt(3.0) / 2.0, 0.0)) <= 1e-12
    assert math.isclose(curva.s, 19.85 + 0.15 * math.pi / 6.0, rel_tol=TOL) and curva.parede == "extradorso"
    assert math.isclose(curva.s1 - curva.s0, ARCO_1, rel_tol=1e-10)
    te = por[Identidade("no", 3, "te_cego")]
    assert math.dist(te.lugar, (20.0, 20.15, 0.0)) <= 1e-12 and te.parede == "fundo_cego"
    trecho = por[Identidade("trecho", 1, "tubo_reto")]
    assert math.dist(trecho.lugar, ((MEIO_CORDAO + 19.85) / 2.0, 0.0, 0.0)) <= 1e-12   # do pé do cordão ao começo da curva
    assert math.isclose(trecho.s1 - trecho.s0, 10.0 * D, rel_tol=1e-12)


def test_o_corte_da_curva_com_tubo_reto_dos_dois_lados():
    """O alvo é a 1.ª curva: 7 D antes, o arco, 10 D depois; nada mais cabe dentro, e nada foi posto."""
    rota, res = _rota(*LINHA)
    r = dominio.calcular(_cfd(("no", 2, "curva")), rota, res)
    dom = r.dominio
    assert [s.tipo for s in dom.linha.segmentos] == ["tubo", "curva", "tubo"]
    assert math.isclose(dom.l_montante, 0.7, rel_tol=TOL) and math.isclose(dom.l_jusante, 1.0, rel_tol=TOL)
    assert math.isclose(dom.l_alvo, ARCO_1, rel_tol=1e-10)
    assert math.dist(dom.linha.ponto(0.0), (19.15, 0.0, 0.0)) <= 1e-12
    assert math.dist(dom.linha.ponto(dom.linha.comprimento), (20.0, 1.15, 0.0)) <= 1e-12
    assert dom.extensao_montante == dom.extensao_jusante == dom.reto_entrada == 0.0
    assert (dom.fora.chave, dom.fora.numero) == ("solda_face", 1)
    assert math.isclose(dom.distancia_fora, 19.15 - MEIO_CORDAO, rel_tol=TOL)
    assert r.menor_raio == dom.linha.segmentos[1].peca.raio_curva and _chaves(r) == []


def test_o_corte_nunca_passa_no_meio_de_um_componente():
    """Duas curvas a 0.8 m, com 0.5 m de tubo reto entre as duas: a 2.ª é o alvo, e a entrada, 0.7 m antes dela, cairia dentro da
    1.ª. Ela entra inteira, com os 5 D da reciclagem e os 2 D de folga antes dela."""
    nos = (_no(0, 0, 0), _no(10, 0, 0, "curva", 1.5), _no(10, 0.8, 0, "curva", 1.5), _no(20, 0.8, 0))
    rota, res = _rota(*nos)
    r = dominio.calcular(_cfd(("no", 3, "curva")), rota, res)
    dom = r.dominio
    assert [c.numero for c in dom.componentes] == [2, 3]
    assert math.isclose(dom.componentes[0].s0, 0.7, rel_tol=1e-10)          # a reciclagem e a folga
    assert math.isclose(dom.l_montante, 0.7 + ARCO_1 + 0.5, rel_tol=1e-10)  # mais a curva e o trecho reto de 0.5 m
    assert "montante_alongado" in _chaves(r)
    aviso = next(a for a in r.avisos if a.chave.endswith("montante_alongado"))
    assert math.isclose(aviso.params["mais"], dom.l_montante - 0.7, rel_tol=1e-10) and aviso.params["reto"] == 0.7


def test_a_saida_fica_longe_do_ultimo_componente():
    """O alvo é a 1.ª de duas curvas a 0.8 m: 10 D depois dela cairiam dentro ou logo depois da 2.ª; a saída vai para 10 D
    depois do fim da 2.ª."""
    nos = (_no(0, 0, 0), _no(10, 0, 0, "curva", 1.5), _no(10, 0.8, 0, "curva", 1.5), _no(20, 0.8, 0))
    rota, res = _rota(*nos)
    dom = dominio.calcular(_cfd(("no", 2, "curva")), rota, res).dominio
    assert [c.numero for c in dom.componentes] == [2, 3]
    assert math.isclose(dom.linha.comprimento - dom.componentes[1].s1, 1.0, rel_tol=1e-10)
    assert math.isclose(dom.l_jusante, 0.5 + ARCO_1 + 1.0, rel_tol=1e-10)


def test_a_linha_que_acaba_antes_segue_com_tubo_reto():
    """A redução no fim (D2 = 0.05 m): o cone inteiro e 10·D de tubo de D2 depois dele; a solda no nó 1: 7 D antes do
    pé do cordão, que começa meia largura antes do nó, e o alvo vai do cordão a 1 D depois dele."""
    nos = (_no(0, 0, 0, "solda_face"), _no(0, 20, 0, "reducao"))
    rota, res = _rota(*nos)
    r = dominio.calcular(_cfd(("no", 2, "reducao")), rota, res)
    ultimo = r.dominio.linha.segmentos[-1]
    assert ultimo.tipo == "extensao" and ultimo.d0 == ultimo.d1 == 0.05 and math.isclose(ultimo.comprimento, 1.0)
    assert math.isclose(r.dominio.l_alvo, 0.025 / math.tan(math.radians(30.0)), rel_tol=1e-9)
    assert _chaves(r) == ["extensao_jusante"]
    r = dominio.calcular(_cfd(("no", 1, "solda_face")), rota, res)
    primeiro = r.dominio.linha.segmentos[0]
    assert primeiro.tipo == "extensao" and math.isclose(primeiro.comprimento, 0.7 + MEIO_CORDAO, rel_tol=TOL)
    assert math.isclose(r.dominio.l_montante, 0.7, rel_tol=TOL)
    assert math.isclose(r.dominio.l_alvo, 2.0 * MEIO_CORDAO + D, rel_tol=TOL)
    assert math.dist(r.dominio.linha.ponto(0.0), (0.0, -0.7 - MEIO_CORDAO, 0.0)) <= 1e-12
    assert math.dist(r.alvo.lugar, (0.0, -MEIO_CORDAO, 0.0)) <= 1e-12       # o pé do cordão, antes do começo da rota
    assert _chaves(r) == ["extensao_montante"]


def test_o_alvo_da_solda_nao_entra_no_componente_seguinte():
    """Duas soldas a 0.05 m: o tubo depois da 1.ª não chega a 1 D, e o alvo dela acaba no pé da 2.ª. A 2.ª tem 1 D livre."""
    rota, res = _rota(_no(0, 0, 0, "solda_face"), _no(0, 0.05, 0, "solda_face"), _no(0, 20, 0))
    primeira = dominio.calcular(_cfd(("no", 1, "solda_face")), rota, res).dominio
    assert math.isclose(primeira.l_alvo, 0.05, rel_tol=1e-10)               # do pé de uma ao pé da outra
    assert math.isclose(primeira.s1_alvo, primeira.componentes[1].s0, rel_tol=TOL)
    segunda = dominio.calcular(_cfd(("no", 2, "solda_face")), rota, res).dominio
    assert math.isclose(segunda.l_alvo, 2.0 * MEIO_CORDAO + D, rel_tol=1e-10)


def test_o_componente_de_fora_perto_demais_avisa_e_o_pedido_o_traz():
    """O tê a 2 m da curva: L_h = 1.359·0.1·(5e5)^¼ = 3.61 m. Com o comprimento que o aviso dá, a curva entra."""
    nos = (_no(0, 0, 0), _no(20, 0, 0, "curva", 1.5), _no(20, 2, 0, "te_cego"), _no(40, 2, 0))
    rota, res = _rota(*nos)
    r = dominio.calcular(_cfd(("no", 3, "te_cego")), rota, res)
    aviso = next(a for a in r.avisos if a.chave == "aviso.cfd.fora_perto")
    assert (aviso.params["componente"], aviso.params["n"]) == ("curva", 2)
    assert math.isclose(aviso.params["distancia"], 2.0 - 0.15 - 0.05 - 0.7, rel_tol=1e-10)
    assert math.isclose(aviso.params["l_h"], 1.359 * 0.1 * 5.0e5 ** 0.25, rel_tol=TOL)
    # da boca do tê ao começo da curva, e mais a reciclagem com a folga antes dela
    assert math.isclose(aviso.params["traz"], (2.0 - 0.15 - 0.05 + 0.15 * math.pi / 2.0 + 0.7) / 0.1, rel_tol=1e-10)
    dentro = dominio.calcular(_cfd(("no", 3, "te_cego"), l_montante_d=aviso.params["traz"]), rota, res)
    assert [c.numero for c in dentro.dominio.componentes] == [2, 3] and "fora_perto" not in _chaves(dentro)


def test_um_pedido_menor_que_a_reciclagem_nao_poe_o_alvo_na_copia():
    """Nem na folga depois dela: com 5 D pedidos, o plano copiado ficaria na boca do alvo."""
    rota, res = _rota(*LINHA)
    for alvo, pedido in itertools.product((("no", 2, "curva"), ("trecho", 1, "tubo_reto")), (1.0, 5.0)):
        r = dominio.calcular(_cfd(alvo, l_montante_d=pedido), rota, res)
        assert math.isclose(r.dominio.l_montante, 0.7, rel_tol=1e-10), alvo
        assert _chaves(r)[:2] == ["montante_curto", "montante_alongado"]


def test_a_curva_de_raio_menor_que_o_furo_e_recusada():
    rota, res = _rota(_no(0, 0, 0), _no(5, 0, 0, "curva", 0.5), _no(5, 5, 0))
    with pytest.raises(ErroEntrada) as erro:
        dominio.calcular(_cfd(), rota, res)
    assert erro.value.chave == "erro.cfd.raio_furo"


def test_a_deflexao_menor_que_o_angulo_do_modelo_avisa():
    """R = 1.5 D → α = 30°; uma curva de 20°: a partícula reta passa dela."""
    fim = (5.0 + 5.0 * math.cos(math.radians(20.0)), 5.0 * math.sin(math.radians(20.0)), 0.0)
    rota, res = _rota(_no(0, 0, 0), _no(5, 0, 0, "curva", 1.5), _no(*fim))
    r = dominio.calcular(_cfd(("no", 2, "curva")), rota, res)
    assert math.isclose(r.alvo.alem_da_curva, 30.0, rel_tol=TOL) and "alem_da_curva" in _chaves(r)
    assert math.isclose(r.alvo.s, r.alvo.s1, rel_tol=TOL)


# ---- o riser -------------------------------------------------------------------------------------------------------------
FLEXIVEL = Caso(componente="flexivel", d=0.1524, mbr=2.5, v_ls=5.0, v_gs=0.0, rho_l=1000.0, mu_l=1.0e-3)
CATENARIA = {"fonte": "catenaria", "pontos": [], "h": 100.0, "theta": 8.0, "passo": 5.0, "r_do_perfil": True, "camadas": []}


def _riser(**mudancas):
    e = rg.validar({**CATENARIA, **mudancas})
    return e, riser_dnv.calcular(e, FLEXIVEL)


def test_a_maior_corda_reta_no_furo():
    """R = 1, D = 0.2: cos θ = 0.9/1.1, e o arco é 2·θ. A corda toca a parede de dentro e bate na de fora."""
    assert math.isclose(corda_reta(1.0, 0.2), 2.0 * math.acos(0.9 / 1.1), rel_tol=1e-14 * 10)
    with pytest.raises(ErroEntrada):
        corda_reta(0.1, 0.2)


def test_o_registro_do_riser_nos_dois_raios():
    e, res = _riser()
    registro = dominio.pontos_quentes(_cfd(), e, res)
    assert registro[0].identidade.inicio == res.governante.ponto.numero == len(res.perfil.pontos)   # o TDP
    assert registro[0].raio == res.perfil.menor_raio.r and registro[0].motivo == "maior_perda"
    e, res = _riser(r_do_perfil=False)
    registro = dominio.pontos_quentes(_cfd(), e, res)
    assert [p.raio for p in registro] == sorted(p.r for p in res.perfil.pontos)
    assert registro[0].motivo == "menor_raio" and registro[0].e_ly_mm_ano == res.base.e_ly_mm_ano
    r = dominio.calcular(_cfd(), e, res)
    aviso = next(a for a in r.avisos if a.chave == "aviso.cfd.raio_do_perfil")
    assert aviso.params == {"r": res.perfil.menor_raio.r, "mbr": 2.5}


def test_o_corte_no_tdp_segue_pelo_fundo():
    """Subindo, a entrada do corte está no fundo: tubo reto e horizontal até o TDP; o lugar é o extradorso, D/2 abaixo."""
    e, res = _riser()
    r = dominio.calcular(_cfd(), e, res)
    a = res.perfil.catenaria.a
    meia = corda_reta(a, 0.1524) / 2.0
    dom = r.dominio
    assert math.isclose(dom.extensao_montante, meia + 7.0 * 0.1524, rel_tol=1e-12) and dom.reto_entrada == 0.0
    assert math.isclose(dom.l_alvo, 2.0 * meia, rel_tol=1e-12)
    entrada = dom.linha.ponto(0.0)
    assert abs(entrada[2]) <= 1e-12 and entrada[0] > res.perfil.catenaria.alcance
    assert math.dist(r.alvo.lugar, (res.perfil.catenaria.alcance, 0.0, -0.0762)) <= 1e-9
    assert _chaves(r) == ["extensao_montante"]


def test_o_corte_no_meio_do_riser_ganha_o_tubo_reto_da_reciclagem():
    e, res = _riser()
    r = dominio.calcular(_cfd(("ponto", 12, "flexivel"), l_montante_d=20.0), e, res)
    dom = r.dominio
    assert math.isclose(dom.reto_entrada, 7.0 * 0.1524, rel_tol=1e-12) and dom.extensao_montante == dom.reto_entrada
    assert math.isclose(dom.l_montante, 27.0 * 0.1524, rel_tol=1e-10)   # os 20 D pedidos continuam na curva real
    assert _chaves(r) == ["reto_entrada"] and [p.tipo for p in dom.pecas()] == ["extensao", "riser"]
    # a emenda é tangente
    a, b = dom.linha.segmentos[0].peca, dom.linha.segmentos[1].peca
    assert math.dist(a.tangente(0.0), b.tangente(0.0)) <= 1e-12


# ---- o componente isolado -----------------------------------------------------------------------------------------------
@pytest.mark.parametrize("componente, l_alvo", [
    ("curva", ARCO_1), ("te_cego", D), ("reducao", 0.025 / math.tan(math.radians(30.0))), ("tubo_reto", 1.0),
    ("solda_face", 2.0 * MEIO_CORDAO + D), ("solda_jusante", 2.0 * MEIO_CORDAO + D), ("sonda", 0.0), ("flexivel", 2.5 * math.pi / 2.0)])
def test_cada_componente_isolado(componente, l_alvo):
    caso = Caso(**{**BASE.para_dict(), "componente": componente, "mbr": 2.5})
    res = executor.calcular(caso)
    r = dominio.calcular(_cfd(), caso, res)
    assert len(r.registro) == 1 and r.alvo.e_ly_mm_ano == res.e_ly_mm_ano and r.alvo.motivo == "isolado"
    assert math.isclose(r.dominio.l_montante, 0.7, rel_tol=1e-12) and math.isclose(r.dominio.l_jusante, 1.0, rel_tol=1e-10)
    assert math.isclose(r.dominio.l_alvo, l_alvo, rel_tol=1e-12, abs_tol=1e-15)
    assert "isolado" in _chaves(r) and "extensao_montante" not in _chaves(r)
    tipos = [p.tipo for p in r.dominio.pecas()]
    assert tipos[0] == tipos[-1] == "extensao"


def test_a_deflexao_dada_vale_para_a_curva_isolada():
    res = executor.calcular(BASE)
    r = dominio.calcular(_cfd(deflexao=45.0), BASE, res)
    assert math.isclose(r.dominio.l_alvo, 0.15 * math.pi / 4.0, rel_tol=1e-12)


def test_a_galeria_de_choke_pede_as_medidas_dele():
    """A análise de erosão da galeria não tem as da guarnição (core/cfd/caso_choke.py)."""
    caso = Caso(**{**BASE.para_dict(), "componente": "choke_galeria"})
    with pytest.raises(ErroEntrada) as erro:
        dominio.calcular(_cfd(), caso, executor.calcular(caso))
    assert erro.value.chave == "erro.cfd.choke_falta"


# ---- as entradas -----------------------------------------------------------------------------------------------------------
def test_o_alvo_que_a_base_nao_tem_mais_e_recusado():
    rota, res = _rota(*LINHA)
    with pytest.raises(ErroEntrada) as erro:
        dominio.calcular(_cfd(("no", 4, "sonda")), rota, res)
    assert erro.value.chave == "erro.cfd.alvo_sumiu" and erro.value.params == {"n": 4, "componente": "sonda"}


def test_as_entradas_vao_e_voltam():
    cheio = CasoCFD(alvo=Identidade("no", 2, "curva"), l_montante_d=30.0, l_jusante_d=12.0, l_alvo_d=3.0, deflexao=45.0,
                    sentido="descendo", n_tempos=7.0, l_reciclo_d=8.0, malha=CasoMalha(y_mais=80.0),
                    escoamento=CasoEscoamento(p_bara=85.0, iteracoes=500))
    for caso in (CasoCFD(), cheio):
        assert caso_cfd.validar(copy.deepcopy(caso.para_dict())) == caso


@pytest.mark.parametrize("campo, valor", [
    ("n_tempos", 0.0), ("n_tempos", True), ("l_reciclo_d", -1.0), ("l_montante_d", 0.0), ("l_jusante_d", float("nan")),
    ("l_alvo_d", "10"), ("deflexao", 180.1), ("deflexao", 0.0), ("sentido", "lado"), ("alvo", "no"),
    ("alvo", {"tipo": "no", "inicio": 2}), ("alvo", {"tipo": "no", "inicio": 0, "componente": "curva"}),
    ("alvo", {"tipo": "no", "inicio": True, "componente": "curva"}), ("alvo", {"tipo": "xx", "inicio": 1, "componente": "curva"}),
    ("alvo", {"tipo": "no", "inicio": 1, "componente": "xx"})])
def test_as_entradas_erradas_sao_recusadas(campo, valor):
    with pytest.raises(ErroEntrada):
        caso_cfd.validar({**CasoCFD().para_dict(), campo: valor})


def test_a_chave_a_mais_e_a_que_falta():
    bom = CasoCFD().para_dict()
    for parte in ("malha", "escoamento"):
        with pytest.raises(ErroEntrada):
            caso_cfd.validar({**bom, parte: 1})
        assert caso_cfd.validar({chave: v for chave, v in bom.items() if chave != parte}) == CasoCFD()      # um projeto de antes dela
    bom.pop("sentido")
    with pytest.raises(ErroEntrada):
        caso_cfd.validar(bom)
    with pytest.raises(TypeError):
        caso_cfd.validar([])
