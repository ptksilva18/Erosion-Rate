"""A ALTURA DA PRIMEIRA CÉLULA (core/cfd/camada_limite.py) e as ENTRADAS da malha (core/cfd/caso_malha.py), refeitas com as
constantes literais das fontes, sem importar as do projeto."""
from __future__ import annotations

import math

import pytest

from core.cfd import caso_malha
from core.cfd.camada_limite import fator_atrito, primeira_celula
from core.cfd.caso_malha import CasoMalha
from core.dnv.avisos import ErroEntrada

TOL = 1e-12
AGUA = {"d": 0.1, "d_minimo": 0.1, "u": 5.0, "rho": 1000.0, "mu": 1.0e-3, "d_p": 250.0e-6}     # Re = 500 000


def _mckeon(re):
    """1/√λ = 1.920·log10(Re·√λ) − 0.475 − 7.04/(Re·√λ)^0.55, por bissecção em √λ."""
    a, b = 0.01, 1.0
    for _ in range(200):
        x = (a + b) / 2.0
        a, b = (x, b) if 1.0 / x > 1.920 * math.log10(re * x) - 0.475 - 7.04 / (re * x) ** 0.55 else (a, x)
    return x * x


@pytest.mark.parametrize("re", [1.0e4, 3.1e4, 5.0e5, 7.7e6, 3.0e7])
def test_o_fator_de_atrito_do_tubo_liso(re):
    assert math.isclose(fator_atrito(re), _mckeon(re), rel_tol=TOL)


@pytest.mark.parametrize("re", [1.0e4, 1.0e5, 1.0e6, 1.0e7, 3.0e7])
def test_o_fator_de_atrito_perto_do_de_prandtl(re):
    """A lei clássica do tubo liso, a de Prandtl e von Kármán, 1/√λ = 2·log10(Re·√λ) − 0.8, foi ajustada a outros ensaios: as
    duas têm de se encontrar a poucos por cento em toda a faixa."""
    a, b = 0.01, 1.0
    for _ in range(200):
        x = (a + b) / 2.0
        a, b = (x, b) if 1.0 / x > 2.0 * math.log10(re * x) - 0.8 else (a, x)
    print(re, fator_atrito(re), x * x)
    assert abs(fator_atrito(re) / (x * x) - 1.0) < 0.04


def test_abaixo_de_dez_mil_vale_a_de_blasius():
    assert math.isclose(fator_atrito(4000.0), 0.3164 / 4000.0 ** 0.25, rel_tol=TOL)
    assert math.isclose(fator_atrito(9999.0), 0.3164 / 9999.0 ** 0.25, rel_tol=TOL)
    assert abs(fator_atrito(9999.0) / fator_atrito(10000.0) - 1.0) < 0.03       # as duas quase se encontram
    with pytest.raises(ValueError):
        fator_atrito(3999.0)


def test_a_altura_que_da_o_y_mais_pedido():
    """y⁺ = (h1/2)·u_τ·ρ/μ, com u_τ = U·√(λ/8): o do CENTRO da célula."""
    c = primeira_celula(y_mais=50.0, h1=None, **AGUA)
    u_tau = 5.0 * math.sqrt(_mckeon(5.0e5) / 8.0)
    assert c.re == 5.0e5 and math.isclose(c.u_tau, u_tau, rel_tol=TOL)
    assert math.isclose(c.h1, 2.0 * 50.0 * 1.0e-3 / (u_tau * 1000.0), rel_tol=TOL) and c.y_mais == 50.0
    assert math.isclose(c.y_mais_teto, 0.12 * 0.05 * u_tau * 1000.0 / 1.0e-3, rel_tol=TOL)     # 0.12·R⁺
    assert math.isclose(c.razao_grao, c.h1 / 250.0e-6, rel_tol=TOL)
    assert math.isclose(c.y_mais_de(3.0 * c.h1), 150.0, rel_tol=TOL)
    # a informada dá o y⁺ dela: a ida e a volta
    d = primeira_celula(y_mais=1.0, h1=c.h1, **AGUA)
    assert d.h1 == c.h1 and math.isclose(d.y_mais, 50.0, rel_tol=TOL)
    assert not c.varia and c.y_mais_no_estreito == 50.0


def test_o_y_mais_se_pede_no_tubo_mais_largo():
    """De 100 para 50 mm, a mesma altura dá no estreito o y⁺ do atrito dele, com quatro vezes a velocidade e o dobro do Reynolds. O teto
    é o do raio estreito: passa dele a altura cujo centro fica a mais de 0.12 raio da parede ali."""
    dados = {**AGUA, "d_minimo": 0.05, "d_p": 1.0e-2}
    c = primeira_celula(y_mais=50.0, h1=None, **dados)
    assert c.varia and c.h1 == primeira_celula(y_mais=50.0, h1=None, **AGUA).h1
    no_estreito = primeira_celula(y_mais=1.0, h1=c.h1, **{**dados, "d": 0.05, "u": 20.0})
    assert no_estreito.re == 1.0e6 and math.isclose(c.y_mais_no_estreito, no_estreito.y_mais, rel_tol=TOL)
    assert 180.0 < c.y_mais_no_estreito < 200.0
    u_tau = 5.0 * math.sqrt(_mckeon(5.0e5) / 8.0)
    assert math.isclose(c.y_mais_teto, 0.12 * 0.025 * u_tau * 1000.0 / 1.0e-3, rel_tol=TOL)
    limite = 2.0 * 0.12 * 0.025                          # a altura cujo centro fica a 0.12 raio
    for h1, avisa in ((limite * 0.999, False), (limite * 1.001, True)):
        chaves = [a.chave for a in primeira_celula(y_mais=1.0, h1=h1, **dados).avisos]
        assert ("aviso.cfd.malha_y_alto" in chaves) is avisa


def _avisos(**mudancas):
    dados = {"y_mais": 50.0, "h1": None, **AGUA, "d_p": 1.0e-2, **mudancas}       # um grão enorme: sem o aviso dele
    return {a.chave.removeprefix("aviso.cfd.malha_"): a.params for a in primeira_celula(**dados).avisos}


def test_os_avisos_do_y_mais():
    assert _avisos() == {}
    assert _avisos(y_mais=29.9) == {"y_baixo": {"valor": 29.9, "minimo": 30.0}} and _avisos(y_mais=30.0) == {}
    teto = primeira_celula(y_mais=50.0, h1=None, **AGUA).y_mais_teto
    assert 1200.0 < teto < 1250.0                        # R⁺ ≈ 10 200 com Re = 5·10⁵
    alto = _avisos(y_mais=1.01 * teto, d_p=1.0)
    assert list(alto) == ["y_alto"] and alto["y_alto"]["teto"] == teto
    assert _avisos(y_mais=0.99 * teto, d_p=1.0) == {}
    # Re = 5000: R⁺ = 171 e 0.12·R⁺ = 20.5 < 30, nenhuma altura serve à lei de parede
    assert list(_avisos(u=0.05, d_p=1.0)) == ["sem_log"]
    alto = _avisos(u=400.0, h1=2.0e-6)
    assert alto["re_alto"] == {"re": pytest.approx(4.0e7), "maximo": 30.0e6}


def test_sem_turbulencia_a_altura_tem_de_ser_informada():
    with pytest.raises(ErroEntrada) as erro:
        primeira_celula(y_mais=50.0, h1=None, **{**AGUA, "u": 0.0399})
    assert erro.value.chave == "erro.cfd.malha_re_baixo" and erro.value.params["minimo"] == 4000.0
    c = primeira_celula(y_mais=50.0, h1=1.0e-4, **{**AGUA, "u": 0.0399})
    assert (c.h1, c.y_mais, c.atrito, c.u_tau, c.y_mais_teto) == (1.0e-4, None, None, None, None)
    assert c.y_mais_de(1.0) is None and c.y_mais_no_estreito is None and [a.chave for a in c.avisos] == ["aviso.cfd.malha_grao_sem_y"]


def test_o_aviso_do_grao():
    """A célula e o grão da mesma ordem: a razão entre 1/10 e 10, sem as pontas. O aviso dá os dois y⁺ que a tiram da faixa."""
    por_altura = 50.0 / primeira_celula(y_mais=50.0, h1=None, **AGUA).h1
    d_p = 50.0e-6
    c = primeira_celula(y_mais=50.0, h1=None, **{**AGUA, "d_p": d_p})
    (aviso,) = c.avisos
    assert aviso.chave == "aviso.cfd.malha_grao"
    assert math.isclose(aviso.params["acima"], por_altura * 10.0 * d_p, rel_tol=TOL)
    assert math.isclose(aviso.params["abaixo"], por_altura * 0.1 * d_p, rel_tol=TOL)
    assert math.isclose(aviso.params["razao"], c.h1 / d_p, rel_tol=TOL) and math.isclose(aviso.params["d"], 50.0, rel_tol=TOL)
    # com o y⁺ que o aviso dá (mais um nada), o aviso some
    assert primeira_celula(y_mais=aviso.params["acima"] * (1.0 + 1e-9), h1=None, **{**AGUA, "d_p": d_p}).avisos == ()
    # um grão maior: dez vezes ele já passa da região logarítmica, e o aviso diz o teto
    (aviso,) = primeira_celula(y_mais=50.0, h1=None, **{**AGUA, "d_p": 2.0e-3}).avisos
    assert aviso.chave == "aviso.cfd.malha_grao_sem_teto" and aviso.params["acima"] > aviso.params["teto"]


# ---- as entradas ------------------------------------------------------------------------------------------------------
def test_as_entradas_da_malha():
    padrao = CasoMalha()
    assert padrao.para_dict() == {"y_mais": 50.0, "h1_um": None, "crescimento": 1.2, "camadas": None, "tamanho_alvo_d": 0.033,
                                  "tamanho_componentes_d": 0.066, "tamanho_tubo_d": 0.2, "margem_d": 1.0}
    assert caso_malha.validar(padrao.para_dict()) == padrao
    outro = CasoMalha(y_mais=1.0, h1_um=12.5, crescimento=1.3, camadas=7, margem_d=0.0)
    assert caso_malha.validar(outro.para_dict()) == outro
    for chave, valor in (("y_mais", 0.0), ("crescimento", 1.0), ("crescimento", 2.1), ("camadas", 0), ("camadas", 201),
                         ("camadas", 3.0), ("camadas", True), ("tamanho_alvo_d", 0.36), ("h1_um", 0.0), ("margem_d", -0.1)):
        with pytest.raises(ErroEntrada) as erro:
            caso_malha.validar({**padrao.para_dict(), chave: valor})
        assert erro.value.chave == "erro.fora_do_dominio" and erro.value.params["nome"] == chave
    for bruto in (None, [], {**padrao.para_dict(), "outra": 1.0},
                  {c: v for c, v in padrao.para_dict().items() if c != "margem_d"}):
        with pytest.raises(ErroEntrada):
            caso_malha.validar(bruto)


def test_o_lado_das_faces_do_alvo_poe_tres_no_disco_da_media():
    """O disco de 0.1·D da média do ponto quente tem 0.1 D de diâmetro: três faces de 0.033 D."""
    assert 3.0 * CasoMalha().tamanho_alvo_d <= 0.1 < 4.0 * CasoMalha().tamanho_alvo_d
