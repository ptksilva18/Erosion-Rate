"""O FLUIDO QUE SE COMPRIME NUM CHOKE, no papel: até o jato das janelas e depois dele (core/cfd/em_uma_dimensao.py), contra as fórmulas fechadas do gás ideal
e contra as três leis de conservação refeitas aqui; e o que a escolha do fluido vê das janelas (core/cfd/fluido.py), a partida e os avisos."""
from __future__ import annotations

import math

import numpy as np
import pytest

from core.cfd import partida_compressivel
from core.cfd.caso_escoamento import COMPRESSIVEL, CasoEscoamento
from core.cfd.em_uma_dimensao import CONTRACAO, Gargalo, seguir
from core.cfd.malha_bloco import NO_JATO
from tests.malha_casos import GUARNICAO, choke
from tests.unit.test_cfd_mistura_compressivel import AR, MOLHADA, _area

S, D = np.array([0.0, 1.0, 2.0, 3.0]), np.array([0.1, 0.1, 0.08, 0.08])


def _sem_atrito(_g: float, _d: float) -> float:
    return 0.0


def _linha(m, u0: float, d_janelas: float):
    return seguir(m, u0, S, D, _sem_atrito, Gargalo(1, d_janelas))


def _estado(m, linha, i: int, u0: float) -> tuple[float, float, float]:
    """(ρ, u, a energia) na estação i, com a velocidade da massa que passa."""
    rho = m.rho(linha.p[i], linha.t[i])
    u = m.rho(m.p0, m.t0) * u0 * (D[0] / D[i]) ** 2 / rho
    return rho, u, m.entalpia(linha.p[i], linha.t[i]) + u * u / 2.0


def test_ate_o_jato_e_o_bocal_do_gas_ideal():
    """Sem atrito até lá: o Mach é o da razão das áreas com o jato apertado, e a pressão, a da energia total que não muda."""
    u0, total = 0.05 * AR.som(AR.p0, AR.t0), 1.0 + 0.2 * 0.05 ** 2
    linha = _linha(AR, u0, 0.05)
    razao = (0.1 / 0.05) ** 2 / CONTRACAO
    assert _area(linha.jato.mach) == pytest.approx(_area(0.05) / razao, rel=1.0e-9) and linha.jato.mach < 1.0
    assert linha.jato.p == pytest.approx(AR.p0 * (total / (1.0 + 0.2 * linha.jato.mach ** 2)) ** 3.5, rel=1.0e-9)
    assert linha.jato.t == pytest.approx(AR.t0 * total / (1.0 + 0.2 * linha.jato.mach ** 2), rel=1.0e-9)
    # a vazão que ainda cabe é contada com as janelas cheias
    assert linha.jato.folga == pytest.approx(_area(0.05) / (0.1 / 0.05) ** 2 - 1.0, rel=1.0e-9)
    assert linha.p[:2] == pytest.approx(AR.p0) and linha.som is None and not linha.som_no_gargalo


@pytest.mark.parametrize("m, u0", [(AR, 17.0), (AR, 28.0), (MOLHADA, 12.0)], ids=["ar", "ar_depressa", "molhada"])
def test_depois_do_jato_as_tres_leis(m, u0):
    """A massa, a energia da entrada e a quantidade de movimento: a pressão dos jatos na face fechada empurra o que sai pelo tubo cheio."""
    linha = _linha(m, u0, 0.05)
    rho, u, energia = _estado(m, linha, 2, u0)
    assert energia == pytest.approx(m.entalpia(m.p0, m.t0) + u0 * u0 / 2.0, rel=1.0e-12)
    assert linha.jato.p == pytest.approx(linha.p[2] + rho * u * u, rel=1.0e-12)
    assert linha.p[2] < linha.jato.p < m.p0 and linha.mach[2] == pytest.approx(u / m.som(linha.p[2], linha.t[2]), rel=1.0e-9)
    # a mistura brusca só gasta: a entropia sobe, e a pressão que se recuperaria sem perda é menor que a da entrada
    assert linha.t[2] > m.t_isentropica(linha.p[2])


def test_devagar_e_a_conta_sem_compressao():
    """Mach 0.003 na entrada: a queda até o jato é ½·ρ·(u_j² − u²), e a que falta até o tubo cheio, ρ·u²."""
    u0 = 1.0
    linha, rho = _linha(AR, u0, 0.05), AR.rho(AR.p0, AR.t0)
    u_jato, u2 = u0 * (0.1 / 0.05) ** 2 / CONTRACAO, u0 * (0.1 / 0.08) ** 2
    assert AR.p0 - linha.jato.p == pytest.approx(rho * (u_jato ** 2 - u0 ** 2) / 2.0, rel=2.0e-3)
    assert linha.jato.p - linha.p[2] == pytest.approx(rho * u2 ** 2, rel=2.0e-3)


def test_quando_o_jato_apertado_nao_cabe():
    """A vazão que passa com as janelas cheias e não com o jato apertado conta-se com elas cheias; a que nem assim passa chega ali ao som."""
    limite = next(u for u in np.arange(20.0, 90.0, 0.25) if AR.vazao_maxima(u) < 4.0)            # as janelas cheias: 4 = (0.1/0.05)²
    apertado = next(u for u in np.arange(10.0, 90.0, 0.25) if AR.vazao_maxima(u) < 4.0 / CONTRACAO)
    antes, entre, depois = (_linha(AR, u, 0.05) for u in (apertado - 0.5, (apertado + limite) / 2.0, limite + 0.5))
    assert antes.jato.mach > 0.8 and _area(antes.jato.mach) == pytest.approx(_area((apertado - 0.5) / AR.som(AR.p0, AR.t0)) * CONTRACAO / 4.0, rel=1.0e-9)
    assert _area(entre.jato.mach) == pytest.approx(_area((apertado + limite) / 2.0 / AR.som(AR.p0, AR.t0)) / 4.0, rel=1.0e-9)
    assert depois.jato is None and depois.som_no_gargalo and depois.som == S[1]
    # janelas com mais área que o tubo não aceleram o escoamento até elas
    larga = _linha(AR, 20.0, 0.3)
    assert larga.jato.p == pytest.approx(AR.p0, rel=1.0e-12) and larga.jato.mach == pytest.approx(20.0 / AR.som(AR.p0, AR.t0), rel=1.0e-9)


# ---- no domínio --------------------------------------------------------------------------------------------------------------------------------------
def _com_gas(v: float, **k):
    return choke(caso={"v_gs": v, "v_ls": 0.0, "rho_g": 45.0}, escoamento=CasoEscoamento(fluido=COMPRESSIVEL, p_bara=50.0, t_c=46.85), **k)


def test_o_fluido_ve_as_janelas():
    r = _com_gas(15.0)
    aberta = 4 * math.pi * GUARNICAO.d_janela ** 2 / 4.0
    na_janela = 15.0 * math.pi * 0.1 ** 2 / 4.0 / aberta
    assert r.fluido.estreita == pytest.approx(na_janela / 15.0, rel=1.0e-12) and r.fluido.u_maxima == pytest.approx(na_janela, rel=1.0e-12)
    assert r.fluido.mach == pytest.approx(r.fluido.mistura.na_area(15.0, r.fluido.estreita)[1], rel=1.0e-12)
    # com metade da área, a vazão que cabia já não cabe, e a recusa diz as duas razões
    r = _com_gas(170.0, guarnicao={"abertura": 0.02})
    assert r.malha is None and r.sem_malha.chave == "erro.cfd.garganta_sonica"
    assert r.sem_malha.params["pedida"] == pytest.approx(2.0 * na_janela / 15.0, rel=1.0e-9) and r.sem_malha.params["cabe"] < r.sem_malha.params["pedida"]


def test_os_avisos_do_som():
    def som(v: float) -> dict:
        return {a.chave: a.params for a in _com_gas(v).avisos if "som" in a.chave}
    assert not som(50.0)
    perto = som(110.0)
    assert set(perto) == {"aviso.cfd.perto_do_som_choke"} and 0.0 < perto["aviso.cfd.perto_do_som_choke"]["folga"] < 100.0 * (1.0 / CONTRACAO - 1.0)
    assert perto["aviso.cfd.perto_do_som_choke"]["cheio"] == pytest.approx(61.1, abs=0.05)
    assert set(som(140.0)) == {"aviso.cfd.som_no_choke"}


def test_a_partida_em_cada_lugar_do_corpo():
    """A galeria com a pressão do fim da linha de entrada, as janelas com a do jato, o furo com a da camada do tubo à mesma altura."""
    r = _com_gas(50.0)
    malha, linha = r.malha, partida_compressivel.em_linha(r.fluido, r.malha, 0.0)
    campos, n = partida_compressivel.campos(linha, malha), malha.gargalo.depois
    p = campos["p"][malha.n_dos_tubos:]
    tubo, camada = malha.fora_dos_tubos
    assert np.unique(p[tubo == NO_JATO]) == pytest.approx([linha.jato.p]) and len(p) == malha.n_avulsas
    na_galeria, no_furo = np.unique(p[tubo == 0]), p[tubo == 1]
    assert len(na_galeria) == 1 and linha.p[malha.k_entrada + 1] <= na_galeria[0] <= linha.p[malha.k_entrada]
    assert linha.p[-1] < no_furo.min() and no_furo.max() <= linha.p[n + 1] < linha.jato.p < na_galeria[0]
    do_furo = (linha.p[n + 1:][:-1] + linha.p[n + 1:][1:]) / 2.0
    assert no_furo == pytest.approx(do_furo[camada[tubo == 1]], rel=1.0e-12)
