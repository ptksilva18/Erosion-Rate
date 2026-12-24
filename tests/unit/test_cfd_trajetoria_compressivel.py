"""O CAMINHO DOS GRÃOS NUM FLUIDO QUE SE COMPRIME (core/cfd/trajetoria.py, core/cfd/meio_do_grao.py): a densidade que cada um sente é a do lugar dele, e a
turbulência deixa quem segue o fluido tão junto quanto o próprio fluido."""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from core.cfd.meio_do_grao import Medidas, Meio
from core.cfd.trajetoria import Caminhada
from tests.graos_util import C_MU, FISICA, NU, Escoamento, log, nu_w
from tests.unit.test_cfd_trajetoria import U, _com_turbulencia, _pelo_tubo, andar, corte, no_eixo, uniforme


def _com_densidade(meio: Meio, rho) -> Meio:
    """O mesmo meio com a densidade que `rho` dá para (r/R)²."""
    tubo = corte("tubo_reto").malha.tubos[0]
    centro, t = (np.array(x) for x in tubo.varredura.em(0.0)[:2])

    def campo(lugares):
        fora = lugares - centro
        fora = fora - (fora @ t)[..., None] * t
        return rho(np.minimum((fora ** 2).sum(axis=-1) / float(tubo.raios[0]) ** 2, 1.0))[..., None]

    return replace(meio, densidade=(campo(meio.tetra.pontos), campo(meio.tetra.centros)))


def test_a_densidade_que_o_grao_sente_e_a_do_lugar_e_nao_a_da_entrada():
    """O arrasto, o empuxo, a pressão e a massa virtual: com ela a mesma em toda parte e outra que a da entrada, é a conta de um fluido só dela."""
    base = uniforme("tubo_reto", 1.0, 1.0)
    base = replace(base, aceleracao=tuple(np.broadcast_to((30.0, -400.0, 200.0), x.shape) for x in base.aceleracao))
    f = replace(FISICA, rho=30.0, mu=1.5e-5, peso=(1.0, 0.0, -9.81), turbulencia=True, constantes=(0.8, 0.9))
    partem = no_eixo("tubo_reto", 40, (4.0, 1.0, 0.5), 2.8e-4, 0.5)
    certo = andar(base, f, partem).resultado()
    visto = andar(_com_densidade(base, lambda q: 30.0 + 0.0 * q), replace(f, rho=60.0), partem).resultado()
    outro = andar(base, replace(f, rho=60.0), partem).resultado()
    assert len(certo.particula) > 40 and (visto.particula == certo.particula).all()
    # o último algarismo da conta cresce de um choque para o outro
    falta = np.abs(visto.velocidade - certo.velocidade) / U
    assert np.median(falta) < 1.0e-12 and falta.max() < 1.0e-4
    assert len(outro.particula) != len(certo.particula) or np.abs(outro.velocidade - certo.velocidade).max() > 0.01 * U


def test_a_deriva_leva_o_grao_para_onde_o_fluido_e_mais_denso():
    """Um passo longo num lugar em que ρ = 100·e^(2·r/R): s tende para T·σ·∇(ln ρ)/(1 + m·τ/T), com o τ e o m daquele ρ."""
    n, k, t_l, fora, d_p = 20_000, 0.0024, 0.2, 0.6, 1.0e-3
    tubo = corte("tubo_reto").malha.tubos[0]
    raio, sigma = float(tubo.raios[0]), math.sqrt(2.0 * k / 3.0)
    _c, t, e1, _e2 = (np.array(x) for x in tubo.varredura.em(0.0))
    meio = _com_turbulencia(lambda q: (np.full(q.shape, k), np.full(q.shape, 2.0 * t_l / math.sqrt(1.5 * C_MU))))
    meio = _com_densidade(meio, lambda q: 100.0 * np.exp(2.0 * np.sqrt(q)))
    partem = no_eixo("tubo_reto", n, (U, 0.0, 0.0), d_p)
    partem = replace(partem, posicao=partem.posicao + fora * raio * e1)
    conta = Caminhada(meio, replace(FISICA, turbulencia=True))
    lote = conta._partir(partem, slice(None))
    lote.s[:] = 0.0
    conta._forcas(lote, np.arange(n), conta._canto(lote, slice(None)), np.full(n, 100.0 * t_l), np.zeros(n))
    rho = 100.0 * math.exp(2.0 * fora)
    m_tau = (1.0 + 0.5 * rho / FISICA.rho_p) * FISICA.rho_p * d_p ** 2 / (18.0 * FISICA.mu)
    assert 0.3 < m_tau / t_l < 3.0
    tende = t_l * sigma * 2.0 / raio / (1.0 + m_tau / t_l)
    assert tende > 0.1 and np.mean(lote.s @ e1) == pytest.approx(tende, abs=0.03 + 0.03 * tende)
    assert abs(np.mean(lote.s @ t)) < 0.03


def test_quem_segue_o_fluido_fica_espalhado_como_a_massa_dele():
    """O fluido quatro vezes mais denso junto da parede do que no eixo, e a turbulência também mais forte ali: grãos que partem espalhados como a massa do
    fluido saem assim. Sem a deriva da densidade iriam para o espalhado por igual."""
    n, aneis = 2400, 6
    partem = no_eixo("tubo_reto", n, (U, 0.0, 0.0), 2.0e-6)
    tubo, r = corte("tubo_reto").malha.tubos[0], np.random.default_rng(3)
    c, t, e1, e2 = (np.array(x) for x in tubo.varredura.em(0.0))
    raio = float(tubo.raios[0])
    quanto = r.uniform(0.0, 1.0, (n, 1))                              # a massa até q = (r/R)²: (q + 1.5·q²)/2.5
    fora, giro = 0.9999 * raio * np.sqrt((np.sqrt(1.0 + 15.0 * quanto) - 1.0) / 3.0), r.uniform(0.0, 2.0 * math.pi, (n, 1))
    partem = replace(partem, posicao=partem.posicao + fora * (np.cos(giro) * e1 + np.sin(giro) * e2))
    meio = _com_densidade(_com_turbulencia(lambda q: (0.4 + 0.6 * q, 0.04 * (1.25 - q))), lambda q: 1.0 + 3.0 * q)
    conta, fim, _m = _pelo_tubo(meio, replace(FISICA, rho=1.0, mu=1.0e-3, rho_p=1000.0, turbulencia=True, u=U), partem)
    lado = fim - c
    lado = lado - (lado @ t)[:, None] * t
    quantos = np.histogram((lado ** 2).sum(axis=1) / raio ** 2, aneis, (0.0, 1.0))[0]
    borda = np.linspace(0.0, 1.0, aneis + 1)
    certos = n * np.diff((borda + 1.5 * borda ** 2) / 2.5)
    print(quantos, certos)
    assert quantos.sum() == n and len(conta.choques) > n / 4
    assert ((quantos - certos) ** 2 / certos).sum() < 20.5                         # 5 graus de liberdade: 1 vez em 1000


def test_a_lei_de_parede_leva_a_viscosidade_do_lugar():
    """ν = µ/ρ com o ρ da célula encostada em cada face, e o ρ dos pontos entre os das células em volta."""
    e = Escoamento(corte("tubo_reto").malha, log(), da_face=nu_w())
    medidas = Medidas(e.malha, e.parede, 1.0e-4)
    turbulencia = {nome: e.no_solver(x) for nome, x in e.turbulencia.items()}

    def meio(nu, densidade):
        return medidas.meio(e.lugares, e.no_solver(e.velocidade), turbulencia, e.nu_w, nu, 1.0e-5, None, densidade)

    x = e.tetra.centros[:, 0]
    rho = np.where(x < np.median(x), 40.0, 80.0)
    visto, leve, pesado = meio(NU, (e.no_solver(rho), 50.0)), meio(NU * 50.0 / 40.0, None), meio(NU * 50.0 / 80.0, None)
    assert leve.densidade is None and pesado.densidade is None
    nos_pontos, nos_centros = visto.densidade
    assert (nos_centros[:, 0] == rho).all() and nos_pontos.min() == pytest.approx(40.0) and nos_pontos.max() == pytest.approx(80.0)
    n = len(visto.junto.velocidade)
    celula = np.flatnonzero(np.isin(visto.junto.linhas[:, 0], np.arange(n)))
    da_linha = np.empty(n)
    da_linha[visto.junto.linhas[celula, 0]] = rho[celula]
    assert set(da_linha.tolist()) == {40.0, 80.0}
    for nome in ("excesso", "lam", "velocidade"):
        a, b, c = (getattr(m.junto, nome) for m in (visto, leve, pesado))
        assert np.allclose(a[da_linha == 40.0], b[da_linha == 40.0], rtol=1.0e-12) and np.allclose(a[da_linha == 80.0], c[da_linha == 80.0], rtol=1.0e-12)
    assert not np.allclose(leve.junto.excesso, pesado.junto.excesso, rtol=0.01)
