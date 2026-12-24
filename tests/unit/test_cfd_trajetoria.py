"""O CAMINHO DOS GRÃOS (core/cfd/trajetoria.py): sem fluido, a reta e os ricochetes na parede de verdade; com ele, a equação do movimento refeita à
parte; e o que nenhum grão pode fazer, que é não acabar."""
from __future__ import annotations

import functools
import math
from collections.abc import Callable
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import ricochete, superficie, trajetoria
from core.cfd.contorno import K, OMEGA
from core.cfd.dominio import ResultadoCFD
from core.cfd.injecao_areia import Graos
from core.cfd.meio_do_grao import Meio
from core.cfd.trajetoria import Caminhada, Fisica
from tests.graos_util import C_MU, FISICA, NU, Escoamento, graos, perto_da_parede
from tests.malha_casos import GROSSA, isolado

ALTA = replace(GROSSA, y_mais=1000.0)
# quase sem fluido: o grão anda em linha reta de um choque ao outro
NO_VACUO = replace(FISICA, rho=1.0e-9, mu=1.0e-14)
U = 10.0
D_P = 8.0e-4            # nesta malha grossa, um menor que isto encosta na face plana dela antes de chegar à parede de verdade


@functools.lru_cache(maxsize=None)
def corte(componente: str) -> ResultadoCFD:
    return isolado(componente, ALTA, l_montante_d=1.0)


@functools.lru_cache(maxsize=None)
def uniforme(componente: str, k: float | None = None, omega: float = 0.0) -> Meio:
    """O fluido a U ao longo do tubo em todas as células."""
    e = Escoamento(corte(componente).malha, lambda y: 0.0 * y + U, no_eixo=U, k=k)
    if k is not None:
        e.turbulencia[OMEGA][:] = omega
        assert (e.turbulencia[K] == k).all()
    return e.meio(1.0e-4, 5.0e-4)


def no_eixo(componente: str, n: int, velocidade, diametro, espalhados: float = 0.0, camada: int = 0) -> Graos:
    """Grãos numa camada do primeiro tubo, a até `espalhados` raios do eixo dela."""
    malha = corte(componente).malha
    tubo, r = malha.tubos[0], np.random.default_rng(7)
    centro, _t, e1, e2 = tubo.varredura.triedros(tubo.estacoes[camada:camada + 2].mean(keepdims=True))[0]
    lado = r.uniform(-1.0, 1.0, (n, 2)) * espalhados / math.sqrt(2.0) * tubo.raios[0]
    celula = np.full(n, camada * malha.secao.n_celulas + malha.secao.n_celulas - 1)
    return graos(celula, centro + lado[:, :1] * e1 + lado[:, 1:] * e2, np.asarray(velocidade), diametro)


def _contar(_partiram: int, _acabaram: int) -> None:
    pass


def andar(meio: Meio, fisica: Fisica, partem: Graos, voltas: int = 20_000, olhar: Callable[[Caminhada, trajetoria._Lote], None] | None = None
          ) -> Caminhada:
    """Leva todos, e recusa uma conta que não acaba. `olhar`: chamada depois de cada volta."""
    conta = Caminhada(meio, fisica)
    avancar, ja = conta._avancar, [0]

    def contada(lote):
        ja[0] += 1
        assert ja[0] < voltas, f"{len(lote)} grãos não saem"
        acabou = avancar(lote)
        if olhar is not None:
            olhar(conta, lote)
        return acabou

    conta._avancar = contada
    conta.andar(partem, _contar)
    return conta


# ---- a geometria do choque ------------------------------------------------------------------------------------------------------------------------
def _na_linha(componente: str, pontos: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(a distância de cada ponto à linha de centro, a direção de lá até ele): o pé da perpendicular, pelo método de Newton."""
    tubo = corte(componente).malha.tubos[0]
    amostra = np.linspace(0.0, float(tubo.estacoes[-1]), 4001)
    linha = tubo.varredura.triedros(amostra)[:, 0]
    s = amostra[np.argmin(((pontos[:, None] - linha[None]) ** 2).sum(axis=2), axis=1)]
    for _ in range(30):
        centro, t = tubo.varredura.triedros(s)[:, :2].transpose(1, 0, 2)
        h = 1.0e-7
        curva = (tubo.varredura.triedros(np.clip(s + h, 0.0, tubo.estacoes[-1]))[:, 1] - tubo.varredura.triedros(np.clip(s - h, 0.0, None))[:, 1]) / 2 / h
        falta = pontos - centro
        s = np.clip(s + (falta * t).sum(axis=1) / (1.0 - (falta * curva).sum(axis=1)), 0.0, tubo.estacoes[-1])
    falta = pontos - tubo.varredura.triedros(s)[:, 0]
    distancia = np.linalg.norm(falta, axis=1)
    return distancia, falta / distancia[:, None]


@pytest.mark.parametrize("e_n, e_t", [(1.0, 1.0), (0.8, 0.9)])
def test_sem_fluido_o_grao_vai_em_linha_reta_de_um_choque_ao_outro(e_n, e_t):
    """Uma curva inteira: cada choque é onde a superfície do grão encosta no toro de verdade, a normal, a velocidade e o ângulo são os dali, e a
    direção em que ele segue é a do ricochete."""
    d_p, n = D_P, 200
    partem = no_eixo("curva", n, (20.0, 1.5, 1.0), d_p, 0.8)
    conta = andar(uniforme("curva"), replace(NO_VACUO, constantes=(e_n, e_t), idade_maxima=0.5), partem)
    i = conta.resultado()
    raio = float(corte("curva").malha.tubos[0].raios[0])
    distancia, normal = _na_linha("curva", i.posicao)
    d = 2.0 * raio
    assert np.abs(distancia - raio).max() < 1.0e-12 + 3.0e-4 * d and np.percentile(np.abs(distancia - raio), 90) < 3.0e-5 * d
    centro = i.posicao - d_p / 2.0 * normal
    desvios = []
    for k in range(n):
        dele = np.flatnonzero(i.particula == k + 1)
        assert len(dele) >= 1
        lugar, v = partem.posicao[k], partem.velocidade[k]
        for j in dele:
            modulo, reta = float(np.linalg.norm(v)), centro[j] - lugar
            contra = float(v @ normal[j])
            if np.linalg.norm(reta) > 0.2 * d:                      # num voo curto, o erro da malha no lugar muda a direção dele
                desvios.append((math.degrees(np.linalg.norm(np.cross(reta, v)) / np.linalg.norm(reta) / modulo), abs(i.velocidade[j] / modulo - 1.0),
                                math.degrees(abs(i.angulo[j] - math.asin(contra / modulo)))))
            # do lugar do choque, e com a velocidade que o programa diz: o erro da malha não se soma de um em um
            lugar, v = centro[j], e_t * (v - contra * normal[j]) - e_n * contra * normal[j]
    direcao, modulos, angulos = np.array(desvios).T
    assert len(direcao) > 1.5 * n
    assert np.percentile(direcao, 90) < 0.3 and direcao.max() < 0.6
    assert modulos.max() < 5.0e-3 and np.percentile(angulos, 90) < 0.3 and angulos.max() < 0.6


def test_o_instante_do_choque_e_a_raiz_em_que_a_altura_desce():
    """Y = r + f + v·t + c·t²/2 com os sinais todos, e zeros entre eles, contra uma busca fina no tempo."""
    r, n = np.random.default_rng(1), 3000
    f, v, c = (np.where(r.random(n) < 0.1, 0.0, r.normal(size=n)) for _ in range(3))
    y, curva = np.zeros((n, 4)), np.zeros((n, 6))
    y[:, 0], y[:, 1], curva[:, 3] = 2.0 + f, v, c / 2.0
    lam, d_lam = np.tile([1.0, 0.0, 0.0, 0.0], (n, 1)), np.tile([0.0, 1.0, 1.0, 0.0], (n, 1))
    quando = trajetoria._quando_bate(y, curva, lam, d_lam, np.full(n, 2.0))
    t = np.linspace(0.0, 3.0, 30_001)
    for k in range(n):
        dentro_e_desce = (f[k] + v[k] * t + c[k] * t * t / 2.0 <= 1.0e-12) & (v[k] + c[k] * t < 0.0)
        certo = t[np.argmax(dentro_e_desce)] if dentro_e_desce.any() else math.inf
        assert quando[k] == pytest.approx(certo, abs=3.0e-4) or min(quando[k], certo) > 2.99, (f[k], v[k], c[k])


def test_o_primeiro_choque_num_tubo_reto_e_o_da_conta_a_mao():
    """De um ponto fora do eixo contra a parede de um cilindro: a raiz da equação do segundo grau."""
    d_p, n = D_P, 300
    v = np.array([12.0, 3.0, -4.0])
    partem = no_eixo("tubo_reto", n, v, d_p, 0.8, camada=2)
    i = andar(uniforme("tubo_reto"), NO_VACUO, partem).resultado()
    primeiro = i.posicao[np.searchsorted(i.particula, partem.numero)]
    raio = float(corte("tubo_reto").malha.tubos[0].raios[0])
    c, t = (np.array(x) for x in corte("tubo_reto").malha.tubos[0].varredura.em(0.0)[:2])
    x = partem.posicao - c
    x, w = x - (x @ t)[:, None] * t, v - (v @ t) * t
    b, a = x @ w, w @ w
    quando = (-b + np.sqrt(b * b - a * ((x ** 2).sum(axis=1) - (raio - d_p / 2.0) ** 2))) / a
    no_centro = partem.posicao + quando[:, None] * v
    para_fora = x + quando[:, None] * w
    certo = no_centro + d_p / 2.0 * para_fora / np.linalg.norm(para_fora, axis=1, keepdims=True)
    assert np.linalg.norm(primeiro - certo, axis=1).max() < 1.0e-4 * 2.0 * raio


def test_o_grao_que_partiria_dentro_da_parede_parte_encostado_nela():
    """E não bate por isso: vai ao longo do tubo e sai."""
    malha, d_p = corte("tubo_reto").malha, D_P
    p = perto_da_parede(malha, 0, np.full(200, 0.3 * d_p), camadas=slice(3, 6))
    dentro = _dentro_da_malha(malha, p.posicao)
    partem = graos(p.celula[dentro], p.posicao[dentro], np.array([U, 0.0, 0.0]), d_p)
    conta = Caminhada(uniforme("tubo_reto"), replace(NO_VACUO, constantes=(0.8, 1.0)))
    lote = conta._partir(partem, slice(None))
    canto = conta._canto(lote, slice(None))
    linha = conta.meio.junto.linhas[lote.celula, 0]
    assert dentro.sum() > 20 and np.abs(conta._altura(linha, canto, lote.lam) / (d_p / 2.0) - 1.0).max() < 0.02
    assert len(andar(uniforme("tubo_reto"), NO_VACUO, partem).resultado()) == 0


def _dentro_da_malha(malha, pontos: np.ndarray) -> np.ndarray:
    """Para dentro da face plana, e não entre ela e a parede de verdade."""
    volta = malha.secao.n_volta
    c, t, e1, e2 = (np.array(x) for x in malha.tubos[0].varredura.em(0.0))
    lado = pontos - c
    giro = np.arctan2(lado @ e2, lado @ e1) % (2.0 * math.pi / volta) - math.pi / volta
    raio = np.linalg.norm(lado - (lado @ t)[:, None] * t, axis=1)
    return raio * np.cos(giro) < malha.tubos[0].raios[0] * math.cos(math.pi / volta) * (1.0 - 1.0e-9)


# ---- a equação do movimento -----------------------------------------------------------------------------------------------------------------------
def test_o_arrasto_de_uma_esfera():
    """C_D·Re_p: Stokes em Re → 0; 24·(1 + 100^(2/3)/6) em 100; e 0.424·Re_p acima de 1000."""
    assert trajetoria.arrasto(np.array([1.0e-12, 100.0, 5000.0])) == pytest.approx([24.0, 24.0 * (1.0 + 100.0 ** (2.0 / 3.0) / 6.0), 2120.0], rel=1.0e-7)


def _taxa(v: np.ndarray, f: Fisica, d_p: float, a: np.ndarray) -> np.ndarray:
    """dv/dt de um grão num fluido a U, escrita força por força e não como no programa: m_p·dv/dt = arrasto + peso − empuxo + pressão + massa
    virtual."""
    volume = math.pi * d_p ** 3 / 6.0
    relativa = np.array([U, 0.0, 0.0]) - v
    modulo = float(np.linalg.norm(relativa))
    re = f.rho * modulo * d_p / f.mu
    c_d = 24.0 / re * (1.0 + re ** (2.0 / 3.0) / 6.0) if re <= 1000.0 else 0.424
    forca = 0.5 * f.rho * c_d * math.pi * d_p ** 2 / 4.0 * modulo * relativa
    forca = forca + volume * (f.rho_p - f.rho) * np.array(f.peso) + volume * f.rho * a + 0.5 * f.rho * volume * a
    return forca / (volume * (f.rho_p + 0.5 * f.rho))


def _certo(x: np.ndarray, v: np.ndarray, ate: float, f: Fisica, d_p: float, a: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Runge e Kutta de quarta ordem com passos curtos."""
    n = 4000
    h = ate / n
    for _ in range(n):
        k1 = _taxa(v, f, d_p, a)
        k2 = _taxa(v + h / 2.0 * k1, f, d_p, a)
        k3 = _taxa(v + h / 2.0 * k2, f, d_p, a)
        k4 = _taxa(v + h * k3, f, d_p, a)
        x = x + h * (v + h / 6.0 * (k1 + k2 + k3))
        v = v + h / 6.0 * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    return x, v


@pytest.mark.parametrize("rho, mu, d_p", [(1000.0, 1.0e-3, 2.5e-4), (30.0, 1.5e-5, 2.8e-4)], ids=["na água", "no gás"])
def test_a_equacao_do_movimento_com_o_passo_a_segunda_ordem(rho, mu, d_p):
    """O arrasto, o peso, o empuxo, a pressão e a massa virtual, num fluido uniforme com uma aceleração imposta: contra a mesma equação
    resolvida à parte. Metade do passo dá um quarto do erro."""
    a = np.array([30.0, -400.0, 200.0])
    base = uniforme("tubo_reto")
    meio = replace(base, aceleracao=tuple(np.broadcast_to(a, x.shape) for x in base.aceleracao))
    erros = []
    for courant in (0.2, 0.1, 0.05):
        f = replace(FISICA, rho=rho, mu=mu, peso=(1.0, 0.0, -9.81), courant=courant)
        partem = no_eixo("tubo_reto", 1, (4.0, 1.0, 0.5), d_p, camada=1)
        conta = Caminhada(meio, f)
        lote = conta._partir(partem, slice(None))
        while lote.idade[0] < 5.0e-3 or lote.segunda[0] or lote.andou[0] > 0.0:
            assert not conta._avancar(lote).any() and not conta.choques
        x = conta._lugar(lote, slice(None), conta._canto(lote, slice(None)))[0]
        x_certo, v_certo = _certo(partem.posicao[0], partem.velocidade[0], float(lote.idade[0]), f, d_p, a)
        erros.append((np.linalg.norm(x - x_certo) / np.linalg.norm(x_certo - partem.posicao[0]),
                      np.linalg.norm(lote.v[0] - v_certo) / np.linalg.norm(v_certo - partem.velocidade[0])))
    for antes, depois in zip(erros, erros[1:]):
        assert all(m < 0.35 * g for g, m in zip(antes, depois))
    assert max(erros[-1]) < 3.0e-3


def test_o_passo_conta_com_a_velocidade_que_o_grao_vai_ganhar():
    """Um grão que a parede para de todo, num fluido rápido: o passo que só olhasse para a velocidade dele, zero, o faria pular centenas de células."""
    f = replace(FISICA, rho=1.2, mu=1.8e-5, constantes=(0.0, 0.0))
    caminho = []
    conta = Caminhada(uniforme("tubo_reto"), f, lambda numero, lugar, _modulo: caminho.append((numero.copy(), lugar)))
    conta.andar(no_eixo("tubo_reto", 30, (0.5, 0.0, -200.0), 2.0e-5, 0.5), _contar)
    assert len(np.unique(conta.resultado().particula)) == 30
    numero, lugar = (np.concatenate(x) for x in zip(*caminho))
    camada = float(np.diff(corte("tubo_reto").malha.tubos[0].estacoes).max())
    for k in range(1, 31):
        assert np.abs(np.diff(lugar[numero == k, 0])).max() < 1.001 * f.courant * camada


# ---- a turbulência --------------------------------------------------------------------------------------------------------------------------------
def _com_turbulencia(k_e_tempo: Callable[[np.ndarray], tuple[np.ndarray, np.ndarray]]) -> Meio:
    """O tubo reto com o fluido a U e, em cada lugar, o k e o k/ε que `k_e_tempo` dá para (r/R)²."""
    base, tubo = uniforme("tubo_reto", 1.0, 1.0), corte("tubo_reto").malha.tubos[0]
    centro, t = (np.array(x) for x in tubo.varredura.em(0.0)[:2])

    def campo(lugares):
        fora = lugares - centro
        fora = fora - (fora @ t)[..., None] * t
        return np.stack(k_e_tempo(np.minimum((fora ** 2).sum(axis=-1) / float(tubo.raios[0]) ** 2, 1.0)), axis=-1)

    return replace(base, turbulencia=(campo(base.tetra.pontos), campo(base.tetra.centros)))


def _pelo_tubo(meio: Meio, f: Fisica, partem: Graos) -> tuple[Caminhada, np.ndarray, np.ndarray]:
    """A conta, onde cada grão saiu do tubo reto, e os módulos das velocidades deles depois da partida."""
    saiu, modulos = {}, []

    def acompanhar(numero, lugar, modulo):
        modulos.append(modulo.copy())
        saiu.update(zip(numero.tolist(), lugar))

    conta = Caminhada(meio, f, acompanhar)
    conta.andar(partem, _contar)
    assert conta.ficaram == 0
    return conta, np.array([saiu[j] for j in partem.numero.tolist()]), np.concatenate(modulos[200:])


def test_um_grao_que_segue_o_fluido_espalha_se_com_a_difusividade_da_turbulencia():
    """Num fluido uniforme, um grão muito leve: a velocidade dele flutua com a variância σ² = 2k/3 em cada direção, e a variância do lugar é a de
    Taylor (1921), 2·σ²·T·[t − T·(1 − e^(−t/T))], com T = ½·√(1.5·C_µ)·k/ε. Dela sai o número de Schmidt do docstring de core/cfd/flutuacao.py."""
    k, t_l, n = 0.1, 2.0e-3, 3000
    sigma2, tempo = 2.0 * k / 3.0, 2.0 * t_l / math.sqrt(1.5 * C_MU)
    f = replace(FISICA, rho_p=1000.0, turbulencia=True, u=U)
    partem = no_eixo("tubo_reto", n, (U, 0.0, 0.0), 1.0e-6)
    conta, fim, modulos = _pelo_tubo(uniforme("tubo_reto", k, 1.0 / (C_MU * tempo)), f, partem)
    assert not conta.choques
    tubo = corte("tubo_reto").malha.tubos[0]
    c, t, e1, e2 = (np.array(x) for x in tubo.varredura.em(0.0))
    ate = float(tubo.estacoes[-1])
    assert np.abs((fim - c) @ t - ate).max() < 1.0e-9
    levou = (ate - float((partem.posicao[0] - c) @ t)) / U
    variancia = 2.0 * sigma2 * t_l * (levou - t_l * (1.0 - math.exp(-levou / t_l)))
    for e in (e1, e2):
        lado = (fim - partem.posicao) @ e
        assert abs(lado.mean()) < 4.0 * math.sqrt(variancia / n)
        assert lado.var() == pytest.approx(variancia, rel=0.09)
    # |v|² = (U + u'_x)² + u'_y² + u'_z², em média U² + 2k; a média de u' num passo de um décimo de T perde 3 % disso
    assert np.mean(modulos ** 2) - U ** 2 == pytest.approx(2.0 * k, rel=0.1)
    schmidt = (C_MU * k * tempo) / (sigma2 * t_l)
    assert schmidt == pytest.approx(0.73, abs=0.01)


def test_quem_segue_o_fluido_fica_espalhado_por_igual():
    """A turbulência cinco vezes mais forte junto da parede, e o tempo dela cinco vezes mais curto: grãos que partem espalhados por igual saem
    espalhados por igual. Sem a deriva de core/cfd/flutuacao.py, ou sem devolver u' no choque, juntam-se de um lado."""
    n, aneis = 2400, 6
    partem = no_eixo("tubo_reto", n, (U, 0.0, 0.0), 2.0e-6)
    tubo, r = corte("tubo_reto").malha.tubos[0], np.random.default_rng(3)
    c, t, e1, e2 = (np.array(x) for x in tubo.varredura.em(0.0))
    raio = float(tubo.raios[0])
    fora, giro = 0.9999 * raio * np.sqrt(r.uniform(0.0, 1.0, (n, 1))), r.uniform(0.0, 2.0 * math.pi, (n, 1))
    partem = replace(partem, posicao=partem.posicao + fora * (np.cos(giro) * e1 + np.sin(giro) * e2))
    meio = _com_turbulencia(lambda q: (0.2 + 0.8 * q, 0.04 * (1.25 - q)))
    conta, fim, _m = _pelo_tubo(meio, replace(FISICA, rho_p=1000.0, turbulencia=True, u=U), partem)
    lado = fim - c
    lado = lado - (lado @ t)[:, None] * t
    quantos = np.histogram((lado ** 2).sum(axis=1) / raio ** 2, aneis, (0.0, 1.0))[0]
    print(quantos)
    assert quantos.sum() == n and len(conta.choques) > n / 4
    assert ((quantos - n / aneis) ** 2).sum() / (n / aneis) < 20.5                 # o qui-quadrado de 5 graus de liberdade passa disto 1 vez em 1000


def test_o_fluido_em_volta_de_quem_nao_o_segue_muda_mais_depressa():
    """As duas memórias de quem atravessa os redemoinhos, medidas em 20000 sorteios de um passo só: T_L/√(1 + ζ²) na direção em que ele anda no
    fluido e T_L/√(1 + 4·ζ²) de lado, com ζ = |U − v|/σ; e a velocidade que o grão sente, que é a média de u' no passo."""
    k, t_l, d_p, n = 24.0, 0.5, 5.0e-4, 20_000
    sigma, contra = 4.0, 8.0
    f = replace(FISICA, rho=1.2, mu=1.8e-5, turbulencia=True)
    conta = Caminhada(uniforme("tubo_reto", k, math.sqrt(1.5 * C_MU) / (C_MU * 2.0 * t_l)), f)
    lote = conta._partir(no_eixo("tubo_reto", n, (U - contra, 0.0, 0.0), d_p), slice(None))
    antes, passo = lote.s.copy(), 0.1
    conta._forcas(lote, np.arange(n), conta._canto(lote, slice(None)), np.full(n, passo), np.zeros(n))
    ao_longo, de_lado = t_l / math.sqrt(1.0 + (contra / sigma) ** 2), t_l / math.sqrt(1.0 + 4.0 * (contra / sigma) ** 2)
    assert lote.memoria == pytest.approx(np.full(n, de_lado), rel=1.0e-9)
    for j, memoria in enumerate((ao_longo, de_lado, de_lado)):
        r = passo / memoria
        assert np.mean(antes[:, j] * lote.s[:, j]) == pytest.approx(math.exp(-r), abs=0.03)
        assert lote.s[:, j].var() == pytest.approx(1.0, rel=0.04)
        assert lote.turbulenta[:, j].var() == pytest.approx(sigma ** 2 * 2.0 * (r - 1.0 + math.exp(-r)) / r ** 2, rel=0.04)
        assert abs(lote.s[:, j].mean()) < 0.03


def test_a_deriva_leva_o_grao_para_onde_a_turbulencia_e_mais_forte():
    """Um passo longo num lugar em que σ muda: s tende para T·∇σ/(1 + m·τ/T), e o grão com inércia sente só essa parte dela."""
    n, t_l, fora = 20_000, 0.2, 0.6
    tubo = corte("tubo_reto").malha.tubos[0]
    raio = float(tubo.raios[0])
    c, t, e1, _e2 = (np.array(x) for x in tubo.varredura.em(0.0))
    meio = _com_turbulencia(lambda q: (0.02 * (1.0 + 4.0 * np.sqrt(q)) ** 2, np.full(q.shape, 2.0 * t_l / math.sqrt(1.5 * C_MU))))
    d_p = 1.0e-3
    partem = no_eixo("tubo_reto", n, (U, 0.0, 0.0), d_p)
    partem = replace(partem, posicao=partem.posicao + fora * raio * e1)
    conta = Caminhada(meio, replace(FISICA, turbulencia=True))
    lote = conta._partir(partem, slice(None))
    lote.s[:] = 0.0
    conta._forcas(lote, np.arange(n), conta._canto(lote, slice(None)), np.full(n, 100.0 * t_l), np.zeros(n))
    # σ = √(2·0.02/3)·(1 + 4·r/R); o grão vai com a média do fluido, e a velocidade relativa que conta para τ é zero: o arrasto é o de Stokes
    inclina = 4.0 * math.sqrt(2.0 * 0.02 / 3.0) / raio
    m_tau = (1.0 + 0.5 * FISICA.rho / FISICA.rho_p) * FISICA.rho_p * d_p ** 2 / (18.0 * FISICA.mu)
    assert 0.3 < m_tau / t_l < 3.0
    tende = t_l * inclina / (1.0 + m_tau / t_l)
    assert np.mean(lote.s @ e1) == pytest.approx(tende, abs=0.03 + 0.03 * tende)
    assert abs(np.mean(lote.s @ t)) < 0.03


def test_no_choque_a_turbulencia_volta_com_o_grao():
    """A parte de s contra a parede, e a do que ela deu à velocidade do grão, mudam de sinal; ao longo da parede ficam."""
    f = replace(FISICA, rho=30.0, mu=1.5e-5, turbulencia=True)
    k, t_l = 4.0, 2.5e-3
    conta = Caminhada(uniforme("curva", k, math.sqrt(1.5 * C_MU) / (C_MU * 2.0 * t_l)), f)
    bater, vistos = conta._bater, []

    def espiar(lote, i, linha, na_malha, canto):
        segunda = lote.segunda[i]
        tempo = lote.passo[i] / 2.0 * (lote.andou[i] + segunda)
        n = conta._normal(linha, canto, lote.lam[i])
        s, dela = lote.s[i], lote.turbulenta[i] + (lote.dela[i] - lote.turbulenta[i]) * np.exp(-tempo / lote.tempo[i])[:, None]
        bater(lote, i, linha, na_malha, canto)
        for antes, depois in ((s, lote.s[i]), (dela, lote.dela[i])):              # quem bate antes do meio do passo ainda sorteia o dele
            certo = antes - 2.0 * (antes * n).sum(axis=1, keepdims=True) * n
            vistos.append((np.abs(depois - certo)[segunda].max(initial=0.0), int(segunda.sum()), np.abs(antes).max()))

    conta._bater = espiar
    conta.andar(no_eixo("curva", 60, (U, 0.0, 0.0), 1.5e-4, 0.9), _contar)
    erro, quantos, tamanho = (np.array(x) for x in zip(*vistos))
    assert quantos.sum() > 100 and tamanho.max() > 1.0 and erro.max() < 1.0e-12 * tamanho.max()


def test_na_turbulencia_o_passo_nao_passa_da_memoria_do_fluido():
    """Quem segue o fluido anda em passos de no máximo um décimo de T + m·τ; sem turbulência, só a célula os limita."""
    f, vistos = replace(FISICA, rho_p=1000.0, u=U), []
    t_l = 1.0e-3
    partem = no_eixo("tubo_reto", 5, (U, 0.0, 0.0), 1.0e-6)

    def olhar(_conta, lote):
        vistos.append((lote.passo / (lote.memoria + lote.tempo)).max(initial=0.0))

    meio = uniforme("tubo_reto", 0.01, math.sqrt(1.5 * C_MU) / (C_MU * 2.0 * t_l))
    andar(meio, replace(f, turbulencia=True), partem, olhar=olhar)
    com = len(vistos)
    assert max(vistos[5:]) == pytest.approx(trajetoria.DA_MEMORIA, rel=0.01)
    andar(meio, f, partem, olhar=olhar)
    assert len(vistos) - com < com / 2


def _do_mais_fundo(conta: Caminhada, lote: trajetoria._Lote) -> float:
    """A menor distância do centro à parede, em raios do grão."""
    canto, linha = conta._canto(lote, slice(None)), conta.meio.junto.linhas[lote.celula, 0]
    return float(np.where(linha >= 0, conta._altura(linha, canto, lote.lam) / lote.raio, np.inf).min())


# ---- quem não acabaria ----------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("e_n", [0.0, 0.3, 0.9])
@pytest.mark.parametrize("componente", ["tubo_reto", "curva"])
def test_um_grao_apertado_contra_a_parede_ainda_sai(componente, e_n):
    """O peso o empurra contra a parede e cada salto é menor que o de antes, e com a restituição zero ele escorrega por ela. Parte a dez camadas
    da saída, ou numa curva sem peso, em que a parede de fora o aperta: ali ele tem de andar por ela um tempo certo."""
    na_curva = componente == "curva"
    f = replace(FISICA, rho=30.0, mu=1.5e-5, peso=(0.0, 0.0, 0.0 if na_curva else -3000.0), constantes=(e_n, 1.0),
                idade_maxima=0.02 if na_curva else 100.0)
    camada = 36 if na_curva else corte(componente).malha.tubos[0].n_ao_longo - 10
    fundo = []
    conta = andar(uniforme(componente), f, no_eixo(componente, 60, (U, 0.0, 0.0), D_P, 0.8, camada), 5000,
                  lambda conta, lote: fundo.append(_do_mais_fundo(conta, lote)))
    i = conta.resultado()
    assert len(np.unique(i.particula)) == 60 and (na_curva or conta.ficaram == 0)
    assert min(fundo) > 0.98, "afundou na parede"
    # dois choques seguidos do mesmo grão ficam a pelo menos um centésimo de célula um do outro
    passo = np.linalg.norm(np.diff(i.posicao, axis=0), axis=1)[np.diff(i.particula) == 0]
    assert (passo > 1.0e-4 * corte(componente).caso.d).all()


def _desgaste(conta: Caminhada, n: int) -> float:
    """Por grão, a soma de v^2.6·α^1.6, que é como o de um aço vai num choque raso."""
    i = conta.resultado()
    return float((i.velocidade ** 2.6 * i.angulo ** 1.6).sum() / n)


def test_o_desgaste_de_quem_escorrega_numa_curva_nao_depende_do_passo():
    """Na parede de fora os saltos encolhem à metade, um depois do outro, até o grão andar encostado nela. Se cada contato dali em diante contasse como
    um choque, o desgaste mudaria com o número deles, e com um passo três vezes menor seriam três vezes mais. Com o corte três vezes mais curto
    cabem no máximo log 3/log 2 saltos a mais."""
    n, partem = 40, no_eixo("curva", 40, (U, 0.0, 0.0), D_P, 0.9)
    contas = [andar(uniforme("curva"), replace(NO_VACUO, constantes=(0.5, 1.0), courant=courant), partem, 60_000) for courant in (0.3, 0.1)]
    grande, pequeno = (_desgaste(conta, n) for conta in contas)
    print(grande, pequeno, [len(conta.resultado()) / n for conta in contas])
    assert grande == pytest.approx(pequeno, rel=1.0e-3)
    assert 0 <= len(contas[1].resultado()) - len(contas[0].resultado()) <= n * math.log(3.0) / math.log(2.0)
    # sem atrito, a parede só tira a velocidade contra ela: quem escorrega sai com quase tudo o que tinha ao longo dela
    i = contas[0].resultado()
    fim = np.flatnonzero(np.diff(i.particula, append=n + 1))
    assert i.velocidade[fim].min() > 0.6 * U


def _no_fundo(componente: str, n: int) -> Graos:
    """Encostados na parede de baixo, espalhados por um terço da largura do tubo."""
    base, raio = no_eixo(componente, n, (U, 0.0, 0.0), D_P), (corte(componente).caso.d - D_P) / 2.0
    lado, lugar = np.random.default_rng(3).uniform(-0.3, 0.3, n), base.posicao.copy()
    lugar[:, 1], lugar[:, 2] = raio * lado, -0.999 * raio * np.sqrt(1.0 - lado ** 2)
    return replace(base, posicao=lugar)


def test_quem_escorrega_nao_perde_velocidade():
    """Apertado contra o fundo do tubo por um peso trinta vezes o da gravidade, com a restituição zero ele bate uma vez, perde ali metade da
    velocidade, e sai do tubo com o que sobrou."""
    f = replace(NO_VACUO, peso=(0.0, 0.0, -300.0), constantes=(0.0, 0.5))
    n, saem = 20, {}
    conta = Caminhada(uniforme("tubo_reto"), f, lambda numero, _lugar, modulo: saem.update(zip(numero.tolist(), modulo)))
    conta.andar(_no_fundo("tubo_reto", n), _contar)
    i, fim = conta.resultado(), np.array([saem[k] for k in range(1, n + 1)])
    # os que caíram do lado ainda desceram um pouco para o fundo
    altura = (corte("tubo_reto").caso.d / 2.0) * (1.0 - math.sqrt(1.0 - 0.3 ** 2))
    assert np.array_equal(i.particula, np.arange(1, n + 1)) and conta.ficaram == 0
    assert fim.min() > 0.4999 * U and fim.max() < math.sqrt((U / 2.0) ** 2 + 2.0 * 300.0 * altura)


def test_quem_assenta_no_fundo_de_uma_perna_cega_para_de_bater():
    """O fundo é plano, e não há vão entre ele e a malha. Largados contra ele a 1 m/s, com metade da velocidade de volta em cada choque e 300 m/s²
    de peso, os saltos sobem 0.42, 0.10, 0.026, 0.0065 e 0.0016 mm: só o último não chega a um centésimo do raio, e os choques são cinco."""
    malha, meio = corte("te_cego").malha, uniforme("te_cego")
    parede = superficie.da_malha(malha)
    no_meio = malha.secao.n_volta * sum(tubo.n_ao_longo for tubo in malha.tubos) + malha.secao.n_celulas - 1 - np.arange(3)
    normal = parede.normais[no_meio[0]]
    celula = np.array([np.flatnonzero((meio.junto.linhas == linha).any(axis=1))[0] for linha in no_meio])
    partem = graos(celula, parede.centros[no_meio] - 1.01 * D_P / 2.0 * normal, normal, D_P)
    conta = andar(meio, replace(NO_VACUO, peso=tuple(300.0 * normal), constantes=(0.5, 1.0), idade_maxima=0.05), partem)
    i = conta.resultado()
    assert np.bincount(i.particula)[1:].tolist() == [5, 5, 5] and conta.ficaram == 3
    assert i.velocidade[:5] == pytest.approx(0.5 ** np.arange(5), rel=0.01) and np.degrees(i.angulo) == pytest.approx(90.0, abs=1.0e-6)


def test_quem_escorrega_bate_na_boca_do_cone():
    """Onde a parede vira os 30° do cone, é um choque de 30°. Junto da boca as células são muito curtas, e as ondas que a malha grossa deixa na
    altura fazem contatos de três décimos de grau: esses não contam."""
    f = replace(NO_VACUO, peso=(0.0, 0.0, -300.0), constantes=(0.0, 1.0), idade_maxima=0.09)
    n = 20
    i = andar(uniforme("reducao"), f, _no_fundo("reducao", n), 60_000).resultado()
    serve = (i.angulo > math.radians(1.0)) & (i.posicao[:, 0] > -0.3)          # depois da queda; o cone começa em x = 0
    numero, primeira = np.unique(i.particula[serve], return_index=True)
    assert np.array_equal(numero, np.arange(1, n + 1))
    graus, x = np.degrees(i.angulo[serve][primeira]), i.posicao[serve][primeira, 0]
    print(graus, x)
    assert np.abs(graus - 30.0).max() < 0.5 and np.abs(x).max() < 2.0e-3 * corte("reducao").caso.d


def test_a_turbulencia_que_aperta_o_grao_contra_a_parede_nao_o_prende():
    """O passo não pode encurtar em cada choque: era o defeito, com milhares de choques no mesmo lugar."""
    f = replace(FISICA, rho=30.0, mu=1.5e-5, turbulencia=True, constantes=(0.4, 1.0))
    k, t_e = 4.0, 5.0e-3
    omega = math.sqrt(1.5 * C_MU) / (C_MU * t_e)
    conta = andar(uniforme("curva", k, omega), f, no_eixo("curva", 400, (U, 0.0, 0.0), 6.0e-5, 0.9), 6000)
    assert conta.ficaram == 0 and np.bincount(conta.resultado().particula).max() < 2000


def test_o_que_nao_sai_conta_se_quando_passa_da_idade():
    """Num fluido parado, sem peso, um grão que para no meio do tubo."""
    base = uniforme("tubo_reto")
    parado = replace(base, velocidade=tuple(0.0 * x for x in base.velocidade), junto=replace(base.junto, velocidade=0.0 * base.junto.velocidade))
    conta = andar(parado, replace(FISICA, idade_maxima=0.5), no_eixo("tubo_reto", 5, (0.5, 0.0, 0.0), 2.5e-4, camada=3))
    assert conta.ficaram == 5 and len(conta.resultado()) == 0


# ---- a conta de muitos ----------------------------------------------------------------------------------------------------------------------------
def test_o_caminho_de_um_grao_e_so_dele(monkeypatch):
    """Com quantos se calculam juntos, e em que ordem, os choques de cada um são os mesmos ao bit."""
    f = replace(FISICA, rho=30.0, mu=1.5e-5, turbulencia=True, modelo=ricochete.GRANT_TABAKOFF, aspereza=math.radians(3.0))
    meio = uniforme("curva", 1.0, math.sqrt(1.5 * C_MU) / (C_MU * 2.0e-3))
    partem = no_eixo("curva", 60, (U, 0.0, 0.0), 1.5e-4, 0.9, 40)
    todos = andar(meio, f, partem).resultado()
    assert (np.diff(todos.particula) >= 0).all() and len(todos) > 60
    monkeypatch.setattr(trajetoria, "LOTE", 16)
    aos_poucos = andar(meio, f, partem).resultado()
    metade = andar(meio, f, partem.parte(slice(35, 60))).resultado()
    dela = todos.particula > 35
    for campo in ("particula", "face", "posicao", "velocidade", "angulo"):
        assert np.array_equal(getattr(todos, campo), getattr(aos_poucos, campo))
        assert np.array_equal(getattr(todos, campo)[dela], getattr(metade, campo))


def test_diz_por_onde_vai_e_mostra_o_caminho():
    """`contar` cresce até o fim, e o desenho recebe o caminho na ordem, com a saída no último ponto."""
    ditos, lugares = [], []
    conta = Caminhada(uniforme("tubo_reto"), FISICA, lambda numero, lugar, modulo: lugares.append((numero.copy(), lugar, modulo)))
    conta.andar(no_eixo("tubo_reto", 20, (U, 0.0, 0.0), 2.5e-4, 0.5), lambda *x: ditos.append(x))
    assert all(a <= 20 and b <= a for a, b in ditos) and ditos == sorted(ditos) and ditos
    numero, lugar, modulo = (np.concatenate(x) for x in zip(*lugares))
    ate = float(corte("tubo_reto").malha.tubos[0].estacoes[-1])
    for k in range(1, 21):
        x = lugar[numero == k, 0]
        assert (np.diff(x) > 0.0).all() and x[-1] - lugar[:, 0].min() == pytest.approx(ate, rel=0.05)
    assert modulo == pytest.approx(np.full(len(modulo), U), rel=1.0e-9)
    assert NU * 1000.0 == FISICA.mu
