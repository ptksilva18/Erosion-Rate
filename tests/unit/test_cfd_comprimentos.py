"""Os COMPRIMENTOS do domínio (core/cfd/comprimentos.py): a forma fechada do tempo de relaxação contra a integração numérica
da equação da partícula, refeita aqui com as constantes escritas, a de Bhatti e Shah à mão, o maior dos termos e os avisos."""
from __future__ import annotations

import math

import pytest

from core.cfd import comprimentos as cp
from core.cfd.caso_cfd import CasoCFD
from core.dnv.avisos import ErroEntrada


def _integrar(n, u, rho, mu, d_p, rho_p, passos=20000):
    """O tempo em que w cai de u a u·e^(−n), por Simpson em ln(w): dt = −d(ln w)/f, f = (18·μ/(ρ_p·d²))·C_D·Re/24."""
    def inverso(x):
        w = u * math.exp(-x)
        re = rho * w * d_p / mu
        f = 1.0 + 0.15 * re ** 0.687 if re <= 1000.0 else 0.44 * re / 24.0
        return rho_p * d_p ** 2 / (18.0 * mu) / f

    def simpson(a, b):
        h = (b - a) / passos
        soma = inverso(a * (1.0 + 1e-15)) + inverso(b)
        soma += 4.0 * math.fsum(inverso(a + (2 * i + 1) * h) for i in range(passos // 2))
        soma += 2.0 * math.fsum(inverso(a + 2 * i * h) for i in range(1, passos // 2))
        return soma * h / 3.0

    re0 = rho * u * d_p / mu
    corte = math.log(re0 / 1000.0) if re0 > 1000.0 else 0.0   # Re = 1000: o arrasto salta de 0.44 para 0.438 ali
    if corte <= 0.0:
        return simpson(0.0, n)
    if corte >= n:
        return simpson(0.0, n)
    h = (corte) / passos
    newton = h / 3.0 * (_newton(0.0, u, rho, mu, d_p, rho_p) + _newton(corte, u, rho, mu, d_p, rho_p)
                        + 4.0 * math.fsum(_newton((2 * i + 1) * h, u, rho, mu, d_p, rho_p) for i in range(passos // 2))
                        + 2.0 * math.fsum(_newton(2 * i * h, u, rho, mu, d_p, rho_p) for i in range(1, passos // 2)))
    u2 = 1000.0 * mu / (rho * d_p)
    return newton + _integrar(n - corte, u2, rho, mu, d_p, rho_p, passos)


def _newton(x, u, rho, mu, d_p, rho_p):
    re = rho * u * math.exp(-x) * d_p / mu
    return rho_p * d_p ** 2 / (18.0 * mu) * 24.0 / (0.44 * re)


@pytest.mark.parametrize("nome, u, rho, mu, d_p, rho_p", [
    ("líquido, Re pequeno", 2.0, 1000.0, 1.0e-2, 1.0e-4, 2650.0),
    ("líquido", 5.0, 1000.0, 1.0e-3, 1.5e-4, 2650.0),
    ("gás, começa em Newton", 20.0, 50.0, 2.0e-5, 2.5e-4, 2650.0),
])
@pytest.mark.parametrize("n", [0.5, 5.0])
def test_o_tempo_de_relaxacao_contra_a_integracao(nome, u, rho, mu, d_p, rho_p, n):
    fechado = cp.tempo_relaxacao(n, u, rho, mu, d_p, rho_p)
    numerico = _integrar(n, u, rho, mu, d_p, rho_p)
    print(f"{nome} · N = {n}: {fechado!r} s · Simpson {numerico!r} s")
    assert math.isclose(fechado, numerico, rel_tol=1e-9)


def test_sem_inercia_do_fluido_e_a_constante_de_stokes():
    """Re → 0: t = N·τ, com τ = ρ_p·d²/(18·μ) = 2650·(1e-5)²/(18·1) = 1.4722…e-8 s."""
    t = cp.tempo_relaxacao(5.0, 1.0e-9, 1.0, 1.0, 1.0e-5, 2650.0)
    assert math.isclose(t, 5.0 * 2650.0 * 1.0e-10 / 18.0, rel_tol=1e-9)


def test_o_gas_a_mao():
    """U = 20 m/s, ρ = 50, μ = 2e-5, d = 250 µm, ρ_p = 2650: Re = 12500; Newton até Re = 1000, com
    k = 0.75·(50/2650)·0.44/2.5e-4 e t1 = (12.5 − 1)/(20·k); depois N = 5 − ln 12.5 e B = 0.15·1000^0.687."""
    k = 0.75 * 50.0 / 2650.0 * 0.44 / 2.5e-4
    t1 = 11.5 / (20.0 * k)
    tau = 2650.0 * 6.25e-8 / 3.6e-4
    resto = 5.0 - math.log(12.5)
    b = 0.15 * 1000.0 ** 0.687
    t2 = tau * (resto + math.log((1.0 + b * math.exp(-0.687 * resto)) / (1.0 + b)) / 0.687)
    c = cp.calcular(CasoCFD(), d=0.1, u=20.0, rho=50.0, mu=2.0e-5, d_p=2.5e-4, rho_p=2650.0)
    print(f"t1 {t1!r} · t2 {t2!r} · L_p {c.l_particula!r} m")
    assert math.isclose(c.re_p, 12500.0, rel_tol=1e-12) and math.isclose(c.tau, tau, rel_tol=1e-12)
    assert math.isclose(c.l_particula, 20.0 * (t1 + t2), rel_tol=1e-12)
    assert c.l_minimo == c.l_montante == c.l_particula > c.l_reto > c.l_reciclo == 0.5
    assert math.isclose(c.re_d, 5.0e6, rel_tol=1e-12)
    assert math.isclose(c.l_desenvolvimento, 1.359 * 0.1 * 5.0e6 ** 0.25, rel_tol=1e-12)
    assert c.l_jusante == c.l_piso == 1.0 and c.avisos == ()


def test_o_pedido_do_usuario_vale_e_o_curto_avisa():
    agua = dict(d=0.1, u=2.0, rho=1000.0, mu=1.0e-3, d_p=2.5e-4, rho_p=2650.0)
    c = cp.calcular(CasoCFD(), **agua)
    # em água a areia alcança o fluido em milímetros, e valem os 5 D da reciclagem com os 2 D de folga até o alvo
    assert (c.l_reciclo, c.l_folga) == (0.5, 0.2) and c.l_minimo == c.l_montante == c.l_reto == 0.7 > c.l_particula
    assert cp.calcular(CasoCFD(l_reciclo_d=8.0), **agua).l_minimo == pytest.approx(1.0, rel=1e-15)
    longo = cp.calcular(CasoCFD(l_montante_d=30.0, l_jusante_d=15.0), **agua)
    assert longo.l_montante == 3.0 and longo.l_jusante == 1.5 and longo.avisos == ()
    # os 5 D da reciclagem, sem a folga, já são um comprimento curto
    curto = cp.calcular(CasoCFD(l_montante_d=5.0, l_jusante_d=4.0), **agua)
    assert curto.l_montante == 0.5 and curto.l_jusante == 0.4
    assert [a.chave for a in curto.avisos] == ["aviso.cfd.montante_curto", "aviso.cfd.jusante_curto"]
    mais_constantes = cp.calcular(CasoCFD(n_tempos=50.0), **agua)
    assert mais_constantes.l_particula > c.l_particula


def test_fora_do_regime_turbulento_e_sem_velocidade():
    """Re = 1000·0.03·0.1/1e-3 = 3000 < 4000: a correlação turbulenta não sai, com aviso; parado, a conta para."""
    c = cp.calcular(CasoCFD(), d=0.1, u=0.03, rho=1000.0, mu=1.0e-3, d_p=2.5e-4, rho_p=2650.0)
    assert c.l_desenvolvimento is None and [a.chave for a in c.avisos] == ["aviso.cfd.re_baixo"]
    with pytest.raises(ErroEntrada):
        cp.calcular(CasoCFD(), d=0.1, u=0.0, rho=1000.0, mu=1.0e-3, d_p=2.5e-4, rho_p=2650.0)
