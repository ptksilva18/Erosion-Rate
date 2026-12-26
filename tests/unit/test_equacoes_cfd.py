"""AS VARIÁVEIS DAS EQUAÇÕES numa análise de CFD (core/cfd/variaveis/), lidas do disco: campos de que se sabe a fórmula, gravados numa malha de verdade na
ordem do solver, contra a fórmula em cada ponto; as regiões contra as somas feitas face a face; as curvas e os instantes contra as contas à parte."""
from __future__ import annotations

import functools
import math
from pathlib import Path
from threading import Event

import numpy as np
import pytest

from core.cfd import contorno
from core.cfd.caso_escoamento import COMPRESSIVEL, LAMINAR, CasoEscoamento
from core.cfd.caso_tempo import CasoTempo
from core.cfd.gravidade import G_NORMAL
from core.cfd.malha_bloco import ENTRADA, PAREDE, PAREDE_ALVO, SAIDA
from core.cfd.monitores import TENSAO_PAREDE, Y_MAIS, Historico
from core.cfd.resultado_areia import MapaErosao
from core.cfd.variaveis import catalogo_cfd, nos_instantes
from core.cfd.variaveis.malha_lida import MalhaLida
from core.cfd.variaveis.nas_curvas import NasCurvas
from core.cfd.variaveis.no_permanente import NoPermanente
from core.cfd.variaveis.nos_instantes import Pontos
from core.equacoes import equacao
from core.equacoes.avaliar import avaliar
from core.equacoes.catalogo import Lugar
from core.equacoes.equacao import Equacao
from core.equacoes.erros import ErroEquacao
from execucao import gerar_malha
from tests import malha_casos
from tests.solver_imitado import IMITADA, gravar_campo, imitar

FLUIDO, PAREDE_DO_TUBO, BOCAS, INSTANTES, ITERACOES, TEMPO = Lugar
ITERACAO = 40
# ∇p [m²/s² por m] e ∂u_j/∂x_i [1/s] dos campos gravados, que variam a direito
GP, GU = np.array([-7.0, 3.0, 11.0]), np.array([[2.0, 0.5, -1.0], [4.0, 1.0, 0.3], [-3.0, 0.7, 5.0]])


def p_de(x: np.ndarray) -> np.ndarray:
    return 40.0 + x @ GP


def u_de(x: np.ndarray) -> np.ndarray:
    return np.array([20.0, -1.0, 3.0]) + x @ GU


def tau_de(x: np.ndarray) -> np.ndarray:
    return np.stack([-1.0 - x[:, 0], x[:, 1], 2.0 * x[:, 2]], axis=1)


def _campo(arquivo: Path, dentro: np.ndarray, na_borda: dict[str, np.ndarray | None]) -> None:
    gravar_campo(arquivo, "volVectorField" if dentro.ndim == 2 else "volScalarField", dentro, na_borda)


class _Gravado:
    """Uma malha gerada (a de um corte dos testes) e os campos do permanente na ordem do solver."""

    def __init__(self, res, pasta: Path) -> None:
        self.res, self.pasta = res, pasta
        self.malha = MalhaLida(res, pasta)
        m = self.malha.malha
        self.da_borda = {r.nome: m.centros_das_faces[r.faces] for r in m.regioes}

        def gravar(nome: str, formula, sem_valor: tuple[str, ...] = ()) -> None:
            _campo(pasta / str(ITERACAO) / nome, formula(m.centros), {r: None if r in sem_valor else formula(x) for r, x in self.da_borda.items()})

        gravar(contorno.PRESSAO, p_de)
        gravar(contorno.VELOCIDADE, u_de, (PAREDE, PAREDE_ALVO))
        gravar(contorno.K, lambda x: 1.0 + x[:, 0] ** 2, (SAIDA,))
        gravar(TENSAO_PAREDE, tau_de)
        gravar(Y_MAIS, lambda x: 150.0 + 10.0 * x[:, 0])

    def permanente(self, mapa=None, historico=None) -> NoPermanente:
        return NoPermanente(self.res, self.malha, self.pasta, ITERACAO, mapa, historico or (lambda: pytest.fail("ninguém pediu os monitores")))

    def valor(self, texto: str, lugar: Lugar = FLUIDO, unidade: str = "", **dados) -> np.ndarray:
        catalogo = catalogo_cfd.do_caso(self.res)
        c = equacao.conferir(Equacao("a", texto, unidade), catalogo)
        return avaliar(c.arvore, self.permanente(**dados), lugar, catalogo) / c.unidade.fator

    def centros(self, lugar: Lugar) -> np.ndarray:
        return self.malha.centros(lugar)


def _gravar(res, pasta: Path) -> _Gravado:
    with pytest.MonkeyPatch.context() as m:
        imitar(m)
        gerar_malha.gerar(res.malha, IMITADA, pasta, lambda _passo: None, Event())
    return _Gravado(res, pasta)


@pytest.fixture(scope="module")
def gravado(tmp_path_factory):
    return functools.cache(lambda nome: _gravar(getattr(malha_casos, nome)() if nome in ("sonda", "carcaca") else malha_casos.caso(nome),
                                               tmp_path_factory.mktemp(nome) / "caso"))


# ---- a malha ------------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nome", ["curva", "te", "sonda"])
def test_as_medidas_e_a_ordem_da_malha(gravado, nome):
    g = gravado(nome)
    malha, sup, m = g.malha, g.malha.parede, g.malha.malha
    d = g.res.caso.d
    # cada face da parede é a da mesma posição na superfície das cenas, com a normal para fora
    assert np.abs(malha.centros(PAREDE_DO_TUBO) - sup.centros).max() < 1.0e-12 * d
    assert malha.areas(PAREDE_DO_TUBO).tolist() == pytest.approx(sup.areas.tolist(), rel=1.0e-9)
    assert np.abs(malha.normais(PAREDE_DO_TUBO) - sup.normais).max() < 1.0e-9
    para_fora = ((malha.centros(PAREDE_DO_TUBO) - m.centros[m.dona[malha.faces[PAREDE_DO_TUBO]]]) * malha.normais(PAREDE_DO_TUBO)).sum(axis=1)
    assert (para_fora > 0.0).all()
    # as bocas, a entrada primeiro
    entrada, saida = m.regiao(ENTRADA), m.regiao(SAIDA)
    assert (malha.pontos(BOCAS), malha.n_entrada) == (entrada.n + saida.n, entrada.n)
    assert malha.centros(BOCAS).tolist() == np.concatenate([g.da_borda[ENTRADA], g.da_borda[SAIDA]]).tolist()
    # o vetor área de uma superfície fechada soma zero
    juntas = sum((malha.areas(q)[:, None] * malha.normais(q)).sum(axis=0) for q in (PAREDE_DO_TUBO, BOCAS))
    assert np.abs(juntas).max() < 1.0e-12 * malha.areas(PAREDE_DO_TUBO).sum()


@pytest.mark.parametrize("nome", ["curva", "te", "sonda"])
def test_o_gradiente_de_um_campo_que_varia_a_direito_sai_exato(gravado, nome):
    """Nas células tortas e nas faces da borda também."""
    malha = gravado(nome).malha
    for lugar in (FLUIDO, PAREDE_DO_TUBO, BOCAS):
        g = malha.gradiente(*(u_de(malha.centros(q)) for q in (FLUIDO, PAREDE_DO_TUBO, BOCAS)), lugar)
        assert g.shape == (malha.pontos(lugar), 3, 3) and np.abs(g - GU).max() < 1.0e-8 * np.abs(GU).max()


def test_o_gradiente_na_parede_leva_a_parte_que_a_atravessa(gravado):
    """Com a velocidade zero na parede, a derivada que se tem na direção da célula à face é a dos dois valores."""
    g = gravado("curva")
    malha = g.malha
    dona = malha.malha.dona[malha.faces[PAREDE_DO_TUBO]]
    ate = malha.centros(PAREDE_DO_TUBO) - malha.malha.centros[dona]
    for i, eixo in enumerate("xyz"):
        por_eixo = np.stack([g.valor(f"grad(u.{eixo}).{outro}", PAREDE_DO_TUBO) for outro in "xyz"], axis=1)
        assert (por_eixo * ate).sum(axis=1).tolist() == pytest.approx((-u_de(malha.malha.centros[dona])[:, i]).tolist(), rel=1.0e-9)


def test_a_malha_de_outra_analise_nao_serve(gravado):
    with pytest.raises(ValueError, match="células"):
        MalhaLida(gravado("te").res, gravado("curva").pasta)


# ---- o permanente ---------------------------------------------------------------------------------------------------------------------------------
def test_cada_variavel_em_cada_lugar(gravado):
    g = gravado("curva")
    f, por_pressao = g.res.fluido, g.res.fluido.por_pressao
    assert por_pressao == f.rho                                                                 # sem compressão o solver leva p/ρ
    na_saida = float(np.mean(p_de(g.da_borda[SAIDA])))
    for lugar in (FLUIDO, PAREDE_DO_TUBO, BOCAS):
        x = g.centros(lugar)
        u = np.zeros((len(x), 3)) if lugar is PAREDE_DO_TUBO else u_de(x)
        assert g.valor("p", lugar).tolist() == pytest.approx((f.rho * (p_de(x) - na_saida)).tolist(), rel=1.0e-12)
        assert g.valor("u.mag", lugar).tolist() == pytest.approx([math.hypot(*linha) for linha in u.tolist()], rel=1.0e-14)
        assert g.valor("p + rho_m*u.mag^2/2", lugar, "bar").tolist() == pytest.approx(
            [f.rho * (a - na_saida + 0.5 * math.fsum(c * c for c in linha)) / 1.0e5 for a, linha in zip(p_de(x).tolist(), u.tolist())], rel=1.0e-9)
        assert np.stack([g.valor(e, lugar) for e in "xyz"], axis=1).tolist() == x.tolist()
    assert float(g.valor("iter/U_m*D*rho")) == pytest.approx(ITERACAO / f.u * f.d * f.rho, rel=1.0e-15)
    parede = g.centros(PAREDE_DO_TUBO)
    # o solver grava a força da parede no fluido; a tau_w é a do fluido na parede
    assert g.valor("tau_w.x", PAREDE_DO_TUBO).tolist() == pytest.approx((f.rho * (1.0 + parede[:, 0])).tolist(), rel=1.0e-14)
    assert g.valor("y_plus", PAREDE_DO_TUBO).tolist() == (150.0 + 10.0 * parede[:, 0]).tolist()
    assert g.valor("vol", FLUIDO).tolist() == g.malha.malha.volumes.tolist()
    assert g.valor("n.y*area", BOCAS).tolist() == pytest.approx((g.malha.malha.areas[g.malha.faces[BOCAS], 1]).tolist(), rel=1.0e-14, abs=1.0e-18)


def test_uma_borda_sem_valor_gravado_tem_o_da_celula_encostada(gravado):
    g = gravado("curva")
    m = g.malha.malha
    da_saida = g.valor("k", BOCAS)[g.malha.n_entrada:]
    assert da_saida.tolist() == (1.0 + m.centros[m.dona[m.regiao(SAIDA).faces], 0] ** 2).tolist()
    assert g.valor("k", BOCAS)[:g.malha.n_entrada].tolist() == (1.0 + g.da_borda[ENTRADA][:, 0] ** 2).tolist()


def test_as_derivadas_escritas_numa_equacao(gravado):
    g = gravado("te")
    rho = g.res.fluido.rho
    for lugar in (FLUIDO, BOCAS):
        for i, eixo in enumerate("xyz"):
            assert g.valor(f"grad(p).{eixo}", lugar).tolist() == pytest.approx([rho * GP[i]] * g.malha.pontos(lugar), rel=1.0e-8)
    longe = np.setdiff1d(np.arange(g.malha.malha.n_celulas), g.malha.malha.dona[g.malha.faces[PAREDE_DO_TUBO]])     # na parede a velocidade é zero
    assert g.valor("div(u)")[longe].tolist() == pytest.approx([np.trace(GU)] * len(longe), rel=1.0e-9)
    for eixo, (i, j) in zip("xyz", ((1, 2), (2, 0), (0, 1))):
        assert g.valor(f"curl(u).{eixo}")[longe].tolist() == pytest.approx([GU[i, j] - GU[j, i]] * len(longe), rel=1.0e-8)


def test_as_regioes_contra_as_somas_face_a_face(gravado):
    g = gravado("te")
    m = g.malha.malha

    def soma(faces, f) -> tuple[float, float]:
        area = [math.hypot(*linha) for linha in m.areas[faces].tolist()]
        return math.fsum(a * v for a, v in zip(area, f(m.centros_das_faces[faces]).tolist())), math.fsum(area)

    def x2(x):
        return x[:, 0] ** 2

    for nome, regioes in (("inlet", (ENTRADA,)), ("outlet", (SAIDA,)), ("wall", (PAREDE, PAREDE_ALVO)), ("target", (PAREDE_ALVO,))):
        partes = [soma(m.regiao(r).faces, x2) for r in regioes]
        total, area = math.fsum(t for t, _a in partes), math.fsum(a for _t, a in partes)
        assert float(g.valor(f"integral(x^2, {nome})")) == pytest.approx(total, rel=1.0e-12)
        assert float(g.valor(f"average(x^2, {nome})")) == pytest.approx(total / area, rel=1.0e-12)
        todos = np.concatenate([x2(m.centros_das_faces[m.regiao(r).faces]) for r in regioes])
        assert (float(g.valor(f"minimum(x^2, {nome})")), float(g.valor(f"maximum(x^2, {nome})"))) == (todos.min(), todos.max())
    volume = math.fsum(m.volumes.tolist())
    assert float(g.valor("average(x^2)")) == pytest.approx(math.fsum((m.volumes * x2(m.centros)).tolist()) / volume, rel=1.0e-12)
    assert float(g.valor("integral(1, domain)", unidade="L")) == pytest.approx(1000.0 * volume, rel=1.0e-12)
    # a vazão pela saída, com a normal para fora
    da_saida = m.regiao(SAIDA).faces
    vazao = math.fsum((u_de(m.centros_das_faces[da_saida]) * m.areas[da_saida]).ravel().tolist())
    assert float(g.valor("integral(dot(u, n), outlet)")) == pytest.approx(vazao, rel=1.0e-9)


def _historico(n: int = 6, passos=None) -> Historico:
    r = np.random.default_rng(11)
    linhas = np.arange(1, n + 1) if passos is None else np.asarray(passos)
    return Historico(linhas, {nome: r.uniform(1.0e-6, 1.0, n) for nome in ("Ux", "Uy", "Uz", "p", "k", "omega", "h", "e")}, r.uniform(5.0, 30.0, (n, 3)),
                     *(r.uniform(1.0, 9.0, n) for _ in range(5)))


def test_as_medidas_do_processo_no_permanente_sao_as_da_ultima_iteracao(gravado):
    g, h = gravado("curva"), _historico()
    rho = g.res.fluido.rho
    esperadas = {"dp": rho * h.p_entrada[-1], "tau_target": rho * h.tensao[-1], "ux_max": h.velocidade[-1, 0], "uy_max": h.velocidade[-1, 1],
                 "uz_max": h.velocidade[-1, 2], "flow_in": h.vazao_entrada[-1], "flow_out": h.vazao[-1], "backflow": h.refluxo[-1]}
    for nome, valor in esperadas.items():
        assert g.valor(f"(x/x)*{nome}", historico=lambda: h).tolist() == [valor] * g.malha.malha.n_celulas, nome


def test_a_erosao_e_a_do_mapa(gravado):
    g = gravado("curva")
    r, n = np.random.default_rng(2), g.malha.pontos(PAREDE_DO_TUBO)
    mapa = MapaErosao(r.uniform(0.0, 1.0e-9, n), r.uniform(0.0, 1.0e-9, n), r.integers(0, 50, n))
    for nome, valores in (("E_disc", mapa.no_disco), ("E_face", mapa.na_face), ("impacts", mapa.choques)):
        assert g.valor(nome, PAREDE_DO_TUBO, mapa=lambda: mapa).tolist() == valores.tolist()
    por_segundo, ano = catalogo_cfd.constantes(g.res)["m_p"], 365.0 * 86400.0
    assert por_segundo > 0.0
    assert g.valor("E_rate", PAREDE_DO_TUBO, "mm/year", mapa=lambda: mapa).tolist() == pytest.approx(
        (mapa.no_disco * por_segundo * ano * 1000.0).tolist(), rel=1.0e-12)
    with pytest.raises(ErroEquacao) as erro:
        g.valor("2*E_rate", PAREDE_DO_TUBO)
    assert (erro.value.chave, erro.value.params) == ("erro.equacao.sem_erosao", {"nome": "E_rate"})


def test_um_fluido_que_se_comprime(tmp_path):
    """A pressão gravada é a absoluta, e a massa específica a da mistura à pressão e à temperatura de cada ponto."""
    res = malha_casos.isolado("curva", escoamento=CasoEscoamento(fluido=COMPRESSIVEL, p_bara=50.0, t_c=60.0))
    g = _gravar(res, tmp_path / "caso")
    m, pasta = g.malha.malha, g.pasta / str(ITERACAO)
    p, t = (lambda x: 50.0e5 + 1.0e5 * x[:, 0]), (lambda x: 300.0 + 20.0 * x[:, 1])
    for nome, formula in ((contorno.PRESSAO, p), (contorno.TEMPERATURA, t)):
        _campo(pasta / nome, formula(m.centros), {r: formula(x) for r, x in g.da_borda.items()})
    x, mistura = g.centros(FLUIDO), res.fluido.mistura
    assert g.valor("p_abs").tolist() == p(x).tolist() and g.valor("T").tolist() == t(x).tolist()
    assert g.valor("p").tolist() == pytest.approx((p(x) - float(np.mean(p(g.da_borda[SAIDA])))).tolist(), rel=1.0e-9)
    assert g.valor("rho").tolist() == pytest.approx([float(mistura.rho(a, b)) for a, b in zip(p(x), t(x))], rel=1.0e-14)
    x = g.da_borda[SAIDA]
    vazao = math.fsum((mistura.rho(p(x), t(x))[:, None] * u_de(x) * m.areas[m.regiao(SAIDA).faces]).ravel().tolist())
    assert float(g.valor("integral(rho*dot(u, n), outlet)")) == pytest.approx(vazao, rel=1.0e-9)


# ---- o que cada análise tem ----------------------------------------------------------------------------------------------------------------------
def test_o_que_uma_analise_nao_tem_diz_porque():
    res = malha_casos.caso("curva")
    catalogo = catalogo_cfd.do_caso(res)
    faltam = {nome: v.falta for nome, v in catalogo.items() if v.falta}
    assert res.fluido.p is None and faltam == {"p_abs": "incompressivel", "T": "incompressivel", "p_in": "incompressivel", "res_h": "incompressivel",
                                               "t": "permanente", "dt": "permanente", "P": "sem_pressao", "T_m": "sem_temperatura"}
    assert set(faltam.values()) <= set(catalogo_cfd.FALTAS) and {v.grupo for v in catalogo.values()} == set(catalogo_cfd.GRUPOS)
    assert not any(v.lugares & {INSTANTES, TEMPO} for v in catalogo.values())
    laminar = malha_casos.isolado("curva", escoamento=CasoEscoamento(modelo=LAMINAR))
    assert {nome for nome, v in catalogo_cfd.do_caso(laminar).items() if v.falta == "laminar"} == {"k", "omega", "nut", "y_plus", "res_k", "res_omega"}
    no_tempo = malha_casos.isolado("curva", tempo=CasoTempo(ligado=True))
    com_tempo = catalogo_cfd.do_caso(no_tempo)
    assert not com_tempo["t"].falta and INSTANTES in com_tempo["u"].muda and com_tempo["dp"].lugares >= {ITERACOES, TEMPO}


def test_as_constantes_sao_as_da_analise():
    res = malha_casos.caso("curva")
    c, caso = catalogo_cfd.constantes(res), res.caso
    assert (c["D"], c["d_p"], c["g"], c["pi"], c["e"]) == (caso.d, caso.d_p_um * 1.0e-6, G_NORMAL, math.pi, math.e)
    assert c["U_m"] == pytest.approx(caso.v_ls + caso.v_gs, rel=1.0e-15) and c["Re"] == pytest.approx(c["rho_m"] * c["U_m"] * c["D"] / c["mu_m"], rel=1.0e-14)
    catalogo = catalogo_cfd.do_caso(res)
    assert set(c) == {v.nome for v in catalogo.values() if v.grupo == "caso" and not v.falta} | {"rho"}
    # K_mat*U^n_mat não tem dimensão, qualquer que seja o n
    conferida = equacao.conferir(Equacao("a", "K_mat*U_m^n_mat"), catalogo)
    assert conferida.tipo.numero and float(avaliar(conferida.arvore, NasCurvas(_historico(), c, 1.0), ITERACOES, catalogo)) == pytest.approx(
        c["K_mat"] * c["U_m"] ** c["n_mat"], rel=1.0e-15)


# ---- as curvas ------------------------------------------------------------------------------------------------------------------------------------
def test_uma_curva_e_as_medias_dela():
    res = malha_casos.isolado("curva", tempo=CasoTempo(ligado=True))
    catalogo, constantes = catalogo_cfd.do_caso(res), catalogo_cfd.constantes(res)
    t = [0.1, 0.25, 0.3, 0.7, 0.9, 1.0, 1.6]
    h = _historico(len(t), t)
    curvas = NasCurvas(h, constantes, 7.0, (0.25, 1.0))

    def valor(texto: str, dados=curvas, lugar=TEMPO):
        return avaliar(equacao.conferir(Equacao("a", texto), catalogo).arvore, dados, lugar, catalogo)

    assert valor("dp*t").tolist() == [7.0 * a * b for a, b in zip(h.p_entrada.tolist(), t)] and valor("res_ux").tolist() == h.residuos["Ux"].tolist()
    assert valor("dt").tolist() == pytest.approx([0.1, 0.15, 0.05, 0.4, 0.2, 0.1, 0.6], rel=1.0e-14)
    # a média no tempo é a da linha quebrada que liga os valores, entre os instantes que contam
    y = (7.0 * h.p_entrada).tolist()
    integral = math.fsum((t[i + 1] - t[i]) * (y[i] + y[i + 1]) / 2.0 for i in range(1, 5))
    assert float(valor("time_average(dp)")) == pytest.approx(integral / 0.75, rel=1.0e-14)
    assert (float(valor("time_minimum(dp)")), float(valor("time_maximum(dp)"))) == (min(y[1:6]), max(y[1:6]))
    # os passos de antes do começo não pesam nada, por muitos que sejam, e os outros somam o tempo todo que conta
    pesos = NasCurvas(h, constantes, 7.0, (0.3, 1.0)).pesos(TEMPO)
    assert pesos.tolist() == pytest.approx([0.0, 0.0, 0.2, 0.3, 0.15, 0.05, 0.0], rel=1.0e-14)
    iteracoes = NasCurvas(_historico(), constantes, 7.0)
    assert float(valor("time_average(dp)", iteracoes, ITERACOES)) == pytest.approx(7.0 * math.fsum(_historico().p_entrada.tolist()) / 6.0, rel=1.0e-14)
    assert valor("mod(iter, 2)", iteracoes, ITERACOES).tolist() == [1.0, 0.0, 1.0, 0.0, 1.0, 0.0]


# ---- os instantes ----------------------------------------------------------------------------------------------------------------------------------
TEMPOS = [0.25, 0.5, 0.75, 1.0]


@pytest.fixture(scope="module")
def quadros(gravado, tmp_path_factory):
    g = gravado("curva")
    n, r, pastas = g.malha.malha.n_celulas, np.random.default_rng(4), [tmp_path_factory.mktemp("quadros") / repr(t) for t in TEMPOS]
    us, ps = r.uniform(-20.0, 30.0, (4, n, 3)), r.uniform(0.0, 50.0, (4, n))
    da_saida = g.malha.malha.regiao(SAIDA).n
    for k, pasta in enumerate(pastas):
        _campo(pasta / contorno.VELOCIDADE, us[k], {})
        _campo(pasta / contorno.PRESSAO, ps[k], {SAIDA: np.full(da_saida, 2.0 + k)})
    return malha_casos.isolado("curva", tempo=CasoTempo(ligado=True)), g.malha, pastas, us, ps


def _nos_instantes(quadros, texto: str, pontos: Pontos, unidade: str = "") -> tuple[np.ndarray, int]:
    res, malha, pastas, _us, _ps = quadros
    catalogo = catalogo_cfd.do_caso(res)
    c = equacao.conferir(Equacao("a", texto, unidade), catalogo)
    passos = list(nos_instantes.calcular(res, malha, c, catalogo, pontos, pastas, TEMPOS))
    lidos = [v for v in passos if v is not None]
    assert all(v is None for v in passos[:len(passos) - len(lidos)]) and len(passos) == nos_instantes.leituras(c, catalogo, len(TEMPOS))
    assert len(lidos) == (len(TEMPOS) if Lugar.INSTANTES in c.tipo.muda else 1)
    return np.stack(lidos), len(passos)


def test_cada_instante_e_as_medias_no_tempo(quadros):
    res, malha, _pastas, us, ps = quadros
    celulas = np.random.default_rng(9).permutation(malha.malha.n_celulas)[:200]
    rho, u, p = res.fluido.rho, np.linalg.norm(us[:, celulas], axis=2), ps[:, celulas]
    em_pa = rho * (p - (2.0 + np.arange(4.0))[:, None])                          # a da saída em cada quadro
    for texto, unidade, esperado, leituras in (
            ("u.mag", "", u, 4), ("p", "bar", em_pa / 1.0e5, 4), ("t*u.x", "", np.array(TEMPOS)[:, None] * us[:, celulas, 0], 4),
            ("time_average(p)", "", em_pa.mean(axis=0)[None], 4),
            ("time_std(u.mag)/time_average(u.mag)", "", (u.std(axis=0) / u.mean(axis=0))[None], 4), ("u.mag - time_average(u.mag)", "", u - u.mean(axis=0), 8),
            ("time_average(u.x*u.y) - time_average(u.x)*time_average(u.y)", "",
             ((us[:, celulas, 0] * us[:, celulas, 1]).mean(axis=0) - us[:, celulas, 0].mean(axis=0) * us[:, celulas, 1].mean(axis=0))[None], 4),
            ("time_maximum(abs(u.mag - time_average(u.mag)))", "", np.abs(u - u.mean(axis=0)).max(axis=0)[None], 8)):
        lido, feitas = _nos_instantes(quadros, texto, Pontos(celulas, np.empty(0, dtype=np.int64)), unidade)
        assert feitas == leituras and lido.shape == esperado.shape, texto
        assert np.abs(lido - esperado).max() <= 1.0e-12 * np.abs(esperado).max(), texto


def test_nas_faces_da_parede(quadros):
    """A velocidade é zero, também nas médias, e o que o solver não grava lá é o da célula encostada."""
    _res, malha, _pastas, us, ps = quadros
    faces = np.array([7, 3, 200])
    encostadas, pontos = malha.malha.dona[malha.faces[PAREDE_DO_TUBO][faces]], Pontos(np.array([5, 9]), faces)
    todos = np.concatenate([pontos.celulas, encostadas])
    assert (_nos_instantes(quadros, "u.mag", pontos)[0][:, 2:] == 0.0).all() and (_nos_instantes(quadros, "time_std(u.x)", pontos)[0][:, 2:] == 0.0).all()
    por_pressao = quadros[0].fluido.por_pressao
    assert _nos_instantes(quadros, "p", pontos)[0].tolist() == (por_pressao * (ps[:, todos] - (2.0 + np.arange(4.0))[:, None])).tolist()
    assert _nos_instantes(quadros, "t*vol", pontos)[0].tolist() == (np.array(TEMPOS)[:, None] * malha.malha.volumes[todos]).tolist()
    x = np.concatenate([malha.malha.centros[pontos.celulas, 0], malha.centros(PAREDE_DO_TUBO)[faces, 0]])
    assert _nos_instantes(quadros, "x*u.mag/time_maximum(u.mag)", pontos)[0][:, :2] == pytest.approx(
        x[:2] * np.linalg.norm(us[:, pontos.celulas], axis=2) / np.linalg.norm(us[:, pontos.celulas], axis=2).max(axis=0), rel=1.0e-12)


def test_um_quadro_que_nao_se_le(quadros, tmp_path):
    res, malha, pastas, us, _ps = quadros
    outra = tmp_path / "0.5"
    _campo(outra / contorno.VELOCIDADE, us[1][:-1], {})
    for ruim, erro in ((outra, ValueError), (tmp_path / "nenhum", OSError)):
        catalogo = catalogo_cfd.do_caso(res)
        c = equacao.conferir(Equacao("a", "u.mag"), catalogo)
        passos = nos_instantes.calcular(res, malha, c, catalogo, Pontos(np.arange(3), np.arange(2)), [pastas[0], ruim, pastas[2]], TEMPOS[:3])
        assert next(passos).shape == (5,)
        with pytest.raises(erro):
            next(passos)
