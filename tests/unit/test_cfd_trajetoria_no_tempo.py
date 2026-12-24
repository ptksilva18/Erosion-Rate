"""OS GRÃOS NUM ESCOAMENTO QUE MUDA (core/cfd/trajetoria_no_tempo.py): num que não muda, a conta de core/cfd/trajetoria.py ao bit; num que acelera, a
equação do movimento refeita à parte; e o que os quadros não podem mudar."""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import ricochete, trajetoria, trajetoria_no_tempo
from core.cfd.impactos import Impactos
from core.cfd.injecao_areia import Graos
from core.cfd.meio_do_grao import Meio
from core.cfd.trajetoria import Caminhada, Fisica, arrasto
from core.cfd.trajetoria_no_tempo import CaminhadaNoTempo, partidas
from tests.graos_util import C_MU, FISICA
from tests.unit.test_cfd_trajetoria import U, no_eixo, uniforme

COLUNAS = ("particula", "face", "posicao", "velocidade", "angulo")
AREIA = replace(FISICA, rho=30.0, mu=1.5e-5, turbulencia=True, modelo=ricochete.GRANT_TABAKOFF, aspereza=math.radians(3.0))


def _contar(_partiram: int, _acabaram: int) -> None:
    pass


def _vezes(meio: Meio, quanto: float) -> Meio:
    """O mesmo escoamento com a velocidade vezes `quanto`."""
    return replace(meio, velocidade=tuple(quanto * x for x in meio.velocidade),
                   junto=replace(meio.junto, velocidade=quanto * meio.junto.velocidade))


def _iguais(a: Impactos, b: Impactos) -> bool:
    return all(np.array_equal(getattr(a, campo), getattr(b, campo)) for campo in COLUNAS)


def _turbulento() -> Meio:
    return uniforme("curva", 1.0, math.sqrt(1.5 * C_MU) / (C_MU * 2.0e-3))


def test_os_instantes_de_partida_cobrem_a_janela():
    qual, parte = partidas(np.arange(1, 10_001), 8)
    assert np.bincount(qual, minlength=8) == pytest.approx(np.full(8, 1250.0), abs=4.0)
    assert (parte >= 0.0).all() and (parte < 1.0).all()
    assert np.sort(parte) == pytest.approx((np.arange(10_000) + 0.5) / 10_000, abs=2.0e-3)


def test_num_escoamento_que_nao_muda_e_a_conta_do_parado():
    """Com a janela tão longa que ninguém chega ao fim do primeiro intervalo, cada passo é o mesmo ao bit."""
    meio, partem = _turbulento(), no_eixo("curva", 60, (U, 0.0, 0.0), 1.5e-4, 0.9, 40)
    partem = replace(partem, velocidade=meio.velocidade[1][partem.celula])        # com a do fluido, como parte quem anda num escoamento que muda
    parado = Caminhada(meio, AREIA)
    parado.andar(partem, _contar)
    muda = CaminhadaNoTempo(lambda _k: meio, 2, 1.0e3, AREIA)
    muda.andar(partem, _contar)
    assert len(parado.resultado()) > 60 and _iguais(parado.resultado(), muda.resultado())
    assert muda.voltaram == 0


@pytest.mark.parametrize("rho, mu, d_p", [(1000.0, 1.0e-3, 2.5e-4), (30.0, 1.5e-5, 2.8e-4)], ids=["na água", "no gás"])
def test_num_fluido_que_acelera(rho, mu, d_p, monkeypatch):
    """u = U·(1 + t/T), que os quadros dão ao certo: contra a equação do movimento resolvida à parte. Metade do passo dá um quarto do erro."""
    base, tempo = uniforme("tubo_reto"), 0.02
    a = np.array([U / tempo, 0.0, 0.0])
    parado = replace(base, aceleracao=tuple(np.broadcast_to(a, x.shape) for x in base.aceleracao))
    duracao = 1.7e-3
    erros = []
    for courant in (0.2, 0.1, 0.05):
        f = replace(FISICA, rho=rho, mu=mu, peso=(1.0, 0.0, -9.81), courant=courant)
        conta = CaminhadaNoTempo(lambda k: _vezes(parado, 1.0 + k * duracao / tempo), 9, duracao, f)
        partem = no_eixo("tubo_reto", 1, (4.0, 1.0, 0.5), d_p, camada=1)
        qual, parte = partidas(partem.numero, 8)
        visto = {}
        avancar = conta._avancar

        def olhar(lote):
            acabou = avancar(lote)
            assert not acabou.any() and not conta.choques
            if lote.idade[0] >= 5.0e-3 and not visto and not lote.segunda[0] and lote.andou[0] == 0.0:
                visto.update(idade=float(lote.idade[0]), v=lote.v[0].copy(), x=conta._lugar(lote, slice(None), conta._canto(lote, slice(None)))[0])
                raise StopIteration
            return acabou

        monkeypatch.setattr(conta, "_avancar", olhar)
        with pytest.raises(StopIteration):
            conta.andar(partem, _contar)
        comeco = (int(qual[0]) + float(parte[0])) * duracao
        partiu = np.array([U * (1.0 + comeco / tempo), 0.0, 0.0])
        x_certo, v_certo = _certo(partem.posicao[0], partiu, comeco, visto["idade"], tempo, f, d_p, a)
        erros.append((np.linalg.norm(visto["x"] - x_certo), np.linalg.norm(visto["v"] - v_certo)))
    print(erros)
    for antes, depois in zip(erros, erros[1:]):
        assert all(m < 0.35 * g for g, m in zip(antes, depois))
    assert erros[-1][1] < 1.0e-4 * U


def _certo(x: np.ndarray, v: np.ndarray, t: float, ate: float, tempo: float, f: Fisica, d_p: float, a: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Runge e Kutta de quarta ordem com passos curtos."""
    n = 4000
    h, volume = ate / n, math.pi * d_p ** 3 / 6.0

    def taxa(v: np.ndarray, t: float) -> np.ndarray:
        relativa = np.array([U * (1.0 + t / tempo), 0.0, 0.0]) - v
        forca = arrasto(np.linalg.norm(relativa) * f.rho * d_p / f.mu) * math.pi * d_p * f.mu / 8.0 * relativa
        return (forca + volume * ((f.rho_p - f.rho) * np.array(f.peso) + 1.5 * f.rho * a)) / (volume * (f.rho_p + 0.5 * f.rho))

    for _ in range(n):
        k1 = taxa(v, t)
        k2 = taxa(v + h / 2.0 * k1, t + h / 2.0)
        k3 = taxa(v + h / 2.0 * k2, t + h / 2.0)
        k4 = taxa(v + h * k3, t + h)
        x = x + h * (v + h / 6.0 * (k1 + k2 + k3))
        v = v + h / 6.0 * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        t += h
    return x, v


def _que_pulsa(k: int) -> Meio:
    return _vezes(_turbulento(), 1.0 + 0.4 * math.sin(2.0 * math.pi * k / 5.0))


def _pulsando(partem: Graos) -> CaminhadaNoTempo:
    conta = CaminhadaNoTempo(_que_pulsa, 6, 2.0e-3, AREIA)
    conta.andar(partem, _contar)
    return conta


def test_o_caminho_de_um_grao_e_so_dele(monkeypatch):
    """Com quantos se calculam juntos, e com que outros, os choques de cada um são os mesmos ao bit; e a janela, mais curta que a viagem deles,
    repete-se."""
    partem = no_eixo("curva", 60, (U, 0.0, 0.0), 1.5e-4, 0.9, 40)
    todos = _pulsando(partem)
    assert todos.voltaram > 0 and todos.ficaram == 0 and set(todos.resultado().particula) == set(range(1, 61))
    monkeypatch.setattr(trajetoria_no_tempo, "LOTE", 16)
    assert _iguais(todos.resultado(), _pulsando(partem).resultado())
    metade, dela = _pulsando(partem.parte(slice(35, 60))).resultado(), todos.resultado().particula > 35
    for campo in COLUNAS:
        assert np.array_equal(getattr(todos.resultado(), campo)[dela], getattr(metade, campo))


def test_so_dois_quadros_de_cada_vez_e_na_ordem():
    pedidos = []

    def quadro(k: int) -> Meio:
        pedidos.append(k)
        return _que_pulsa(k)

    CaminhadaNoTempo(quadro, 4, 2.0e-3, AREIA).andar(no_eixo("curva", 5, (U, 0.0, 0.0), 1.5e-4, 0.5, 40), _contar)
    assert pedidos[:2] == [0, 1]
    seguidos = pedidos[2:]
    assert set(seguidos) == {0, 1, 2, 3} and seguidos.count(0) <= math.ceil(len(seguidos) / 4)


def test_cada_grao_parte_com_a_velocidade_do_instante_dele():
    vistos = {}
    conta = CaminhadaNoTempo(_que_pulsa, 6, 2.0e-3, replace(AREIA, turbulencia=False))
    partir = conta._partir

    def ouvir(graos: Graos, quais: slice, relogio: np.ndarray):
        vistos.update(zip(graos.numero.tolist(), graos.velocidade))
        return partir(graos, quais, relogio)

    conta._partir = ouvir
    partem = no_eixo("curva", 40, (0.0, 0.0, 0.0), 1.5e-4, 0.5, 40)
    conta.andar(partem, _contar)
    qual, parte = partidas(partem.numero, 5)
    vezes = np.array([1.0 + 0.4 * math.sin(2.0 * math.pi * k / 5.0) for k in range(6)])
    esperada = U * (vezes[qual] + parte * (vezes[qual + 1] - vezes[qual]))
    assert np.linalg.norm([vistos[n] for n in partem.numero.tolist()], axis=1) == pytest.approx(esperada, rel=1.0e-12)
    assert trajetoria.LOTE >= 40
