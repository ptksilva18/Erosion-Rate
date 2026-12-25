"""A PAREDE GASTA DESENHADA (core/cfd/parede_no_tempo.py, cena_recuo.py, desenho_recuo.py) e os gráficos dela (gui/graficos/recuo_cfd.py): cada ponto,
cada cor e cada número contra a conta de onde saem."""
from __future__ import annotations

import functools
import math
from dataclasses import replace

import numpy as np
import pytest
from matplotlib.figure import Figure

from core.cfd import cena_recuo, desenho_recuo, faces_parede, parede_no_tempo, recuo, superficie
from core.cfd.caso_recuo import CasoRecuo
from core.cfd.desenho_recuo import AO_LONGO, ATRAVES
from core.cfd.parede_no_tempo import ParedeNoTempo
from core.cfd.recuo import HORIZONTE, PERFUROU, Etapa, ParedeDeProjeto
from core.cfd.recuo_disco import CamposDaEtapa, RecuoGravado
from core.geometria.primitivas import Rotulo, Seta, Tracado
from gui.graficos import recuo_cfd as graficos
from gui.graficos.recuo_cfd import DadosDoRecuo
from gui.widgets.celulas import TradutorDuplo, exato_de
from idiomas import Tradutor
from tests import malha_casos
from tests.malha_casos import caso

MM = 1.0e-3
T = TradutorDuplo(Tradutor("pt"))


@functools.cache
def _conta(nome: str, etapas: int = 2, espessura: float | None = 6.0) -> ParedeNoTempo:
    """A parede de `nome` gasta em etapas de 5 anos, com um sino em volta de uma face do alvo, 0.2 mm/ano no meio dele."""
    res = {"sonda": malha_casos.sonda, "choke": malha_casos.choke}[nome]() if nome in ("sonda", "choke") else caso(nome)
    res = replace(res, entradas=replace(res.entradas, recuo=CasoRecuo(True, 5.0 * etapas, etapas=etapas, espessura=espessura)))
    parede = superficie.da_malha(res.malha)
    p = ParedeDeProjeto(res, parede)
    quais = np.flatnonzero(p.cercadas if nome in ("sonda", "choke") else parede.na_perna_cega if nome == "te" else parede.no_alvo)
    meio = parede.centros[quais[len(quais) // 2]]
    taxa = 0.2 * MM * np.exp(-(np.linalg.norm(parede.centros - meio, axis=1) / (0.3 * res.caso.d)) ** 2) * p.quanto
    andou, falta, das_etapas, campos = np.zeros((len(p.beira.parede), 3)), np.zeros(len(parede)), [], []
    for i in range(etapas):
        fim = recuo.avancar(p, andou, falta, taxa, 5.0)
        andou, falta = fim.andou, fim.falta
        das_etapas.append(Etapa(5.0 * i, 5.0, recuo.lugar(parede, taxa), 0.02, recuo.lugar(parede, fim.fundo), fim.mostrado, True, True, 40.0, 0.8))
        campos.append(CamposDaEtapa(taxa, fim.fundo, falta, andou, np.zeros((0, 3))))
    historia = recuo.historia(das_etapas, [taxa] * etapas, [c.fundo for c in campos])
    gravado = RecuoGravado("a" * 64, ("2026-12-25T10:00:00+00:00", 2), "o solver", "2026-12-25T11:00:00+00:00", HORIZONTE, tuple(das_etapas), historia,
                           p.vida_sem_recuo(taxa))
    return ParedeNoTempo(p, gravado, lambda k: campos[k - 1])


# ---- a parede de cada instante -------------------------------------------------------------------------------------------------------------------------------
def test_o_instante_zero_e_o_projeto():
    p = _conta("curva")
    assert p.tempos == (0.0, 5.0, 10.0) and p.ultimo == 2
    assert p.superficie(0) is p.projeto.parede and not p.fundo(0).any() and p.conta(0) is p.projeto.res
    assert np.array_equal(p.fundo(2), p.campos(2).fundo) and p.fundo(2).max() == pytest.approx(2.0 * MM, rel=2.0e-3)


@pytest.mark.parametrize("nome", ["curva", "te", "sonda"])
def test_a_conta_de_um_instante_tem_a_parede_dele(nome):
    """A malha dela leva cada canto da parede ao lugar gasto, na mesma ordem das faces."""
    p = _conta(nome)
    assert np.allclose(superficie.da_malha(p.conta(2).malha).cantos, p.superficie(2).cantos, rtol=0.0, atol=1.0e-12)


def test_a_face_de_fora_fica_a_espessura():
    p, de_fora = _conta("curva"), _conta("curva").parede_de_fora
    longe = recuo.profundidade.medir(p.projeto.parede, de_fora.centros, np.linalg.norm(de_fora.centros - p.projeto.parede.centros, axis=1))
    assert np.allclose(longe, 6.0 * MM, rtol=0.005) and _conta("curva", espessura=None).parede_de_fora is None
    sonda = _conta("sonda")
    projeto = sonda.projeto.parede                                                     # a haste atravessa a parede, e as faces ao pé dela também saem 6 mm
    andou = np.sum((sonda.parede_de_fora.centros - projeto.centros) * projeto.normais, axis=1)
    assert np.allclose(andou[~sonda.projeto.cercadas], 6.0 * MM, rtol=0.005)


def test_so_as_ultimas_etapas_ficam_na_memoria():
    p, lidas = _conta("curva"), []
    muitas = ParedeNoTempo(p.projeto, p.gravado, lambda k: lidas.append(k) or p.campos(1))
    for k in (1, 2, 1, 3, 4, 5, 2, 1):
        muitas.campos(k)
    assert lidas == [1, 2, 3, 4, 5, 1] and len(muitas._lidas) == parede_no_tempo.NA_MEMORIA


def test_ao_longo_do_tubo_vale_a_maior_em_volta():
    p = _conta("curva")
    s, maior = parede_no_tempo.ao_longo(p, 2)
    da_face = p.projeto.parede.lugares[0]
    assert len(s) == len(maior) and np.all(np.diff(s) > 0.0)
    for i in range(0, len(s), 7):
        em_volta = np.abs(da_face - s[i]) < 1.0e-9
        assert em_volta.sum() == p.projeto.parede.malha.secao.n_volta and maior[i] == p.fundo(2)[em_volta].max()
    # numa perna cega a cova está fora da linha de centro
    te = _conta("te")
    assert np.nanmax(parede_no_tempo.ao_longo(te, 2)[1]) < 0.5 * te.fundo(2).max()
    assert len(faces_parede.s_das_celulas(te.projeto.parede.malha)) == len(parede_no_tempo.ao_longo(te, 2)[1])


# ---- a parede em 3D ------------------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nome", ["curva", "te", "sonda", "choke"])
def test_a_parede_em_3d_tem_a_cor_da_profundidade(nome):
    """A escala é a mesma em todos os instantes, de zero à maior do último, e o ponto fica no lugar que acaba mais fundo, na parede de agora."""
    p = _conta(nome)
    face, maior = p.gravado.etapas[-1].mais_fundo.face, p.fundo(2).max() / MM
    for k in (0, 1, 2):
        cena = cena_recuo.cena_profundidade(p, k)
        assert cena.escala.extremos == (0.0, pytest.approx(maior, rel=1.0e-12)) and cena.escala.unidade == "mm"
        assert np.allclose(cena.marcas[-1].ponto, p.superficie(k).centros[face], rtol=0.0, atol=1.0e-12)
        assert cena.rotulos[-1].chave == "des.cfd.mais_fundo" and cena.notas[0] == ("des3d.nota.cfd_recuo", ())
        pintados = np.concatenate([np.asarray(g.valores, dtype=float) for g in cena.grades if getattr(g, "valores", None) is not None])
        assert pintados.max() == pytest.approx(p.fundo(k).max() / MM, rel=1.0e-9, abs=1.0e-15)


# ---- os cortes -----------------------------------------------------------------------------------------------------------------------------------------------
def test_o_plano_corta_cada_face():
    """Um cubo de lado 2 cortado por x = 0.5: o quadrado do corte, em dois pedaços por face."""
    lados = []
    for eixo in range(3):
        for sinal in (-1.0, 1.0):
            quadrado = np.zeros((4, 3))
            quadrado[:, eixo], quadrado[:, (eixo + 1) % 3], quadrado[:, (eixo + 2) % 3] = sinal, (-1, 1, 1, -1), (-1, -1, 1, 1)
            lados.append(quadrado)
    cantos = np.array(lados) - (0.5, 0.0, 0.0)
    pedacos = desenho_recuo.cortar(cantos, np.array([1.0, 0.0, 0.0]))
    assert len(pedacos) == 8 and not pedacos[..., 0].any()
    assert np.linalg.norm(pedacos[:, 1] - pedacos[:, 0], axis=1).sum() == pytest.approx(8.0, rel=1.0e-12)
    assert np.allclose(np.abs(pedacos[..., 1:]).max(axis=2), 1.0)


def test_o_que_sai_da_janela_corta_se_na_beira():
    menor, maior = np.array([0.0, 0.0]), np.array([4.0, 2.0])
    pedacos = np.array([[[1.0, 1.0], [2.0, 1.5]], [[-2.0, 1.0], [6.0, 1.0]], [[1.0, 3.0], [1.0, 5.0]], [[3.0, -1.0], [5.0, 1.0]], [[2.0, 1.0], [2.0, 9.0]]])
    dentro = desenho_recuo.na_janela(pedacos, menor, maior)
    assert np.allclose(dentro, [[[1.0, 1.0], [2.0, 1.5]], [[0.0, 1.0], [4.0, 1.0]], [[2.0, 1.0], [2.0, 2.0]]])     # o do canto só toca nele


def _linhas(desenho, estilo: str) -> np.ndarray:
    return np.array([linha for peca in desenho.pecas if isinstance(peca, Tracado) and peca.estilo == estilo for linha in peca.linhas])


@pytest.mark.parametrize("corte", [AO_LONGO, ATRAVES])
def test_a_cova_corta_se_no_lugar_mais_fundo(corte):
    """A parede gasta passa em (0, a profundidade que a malha mostra), e a de projeto, na origem; a de fora, a uma espessura dela."""
    p = _conta("curva")
    fundo, mostrado = p.gravado.etapas[-1].mais_fundo, p.gravado.etapas[-1].mostrado
    desenho = desenho_recuo.desenhar(p, 2, corte)

    def altura(estilo: str) -> float:
        a, b = np.moveaxis(_linhas(desenho, estilo), 1, 0)
        cruza = np.flatnonzero((np.minimum(a[:, 0], b[:, 0]) <= 0.0) & (np.maximum(a[:, 0], b[:, 0]) > 0.0) & (a[:, 1] > -0.05))
        i = cruza[0]
        return float(a[i, 1] - a[i, 0] * (b[i, 1] - a[i, 1]) / (b[i, 0] - a[i, 0]))

    assert altura("parede") == pytest.approx(0.0, abs=1.0e-9) and altura("erosao") == pytest.approx(fundo.valor * mostrado, rel=0.01)
    assert altura("componente") == pytest.approx(6.0 * MM, rel=0.01)
    (rotulo,) = [peca for peca in desenho.pecas if isinstance(peca, Rotulo)]
    assert dict(rotulo.campos) == {"valor": fundo.valor / MM} and rotulo.ident == f"{corte}:fundo"
    assert any(isinstance(peca, Seta) for peca in desenho.pecas) == (corte == AO_LONGO)
    assert {i.chave: i.valor for i in desenho.legenda} == {
        "des.leg.cfd.recuo_tempo": 10.0, "des.leg.cfd.recuo_ali": fundo.valor / MM, "des.leg.cfd.recuo_maior": fundo.valor / MM,
        "des.leg.cfd.recuo_espessura": 6.0, "des.leg.d": p.projeto.res.caso.d}
    assert desenho.notas == [f"des.nota.cfd_{corte}", "des.nota.cfd_recuo_onde", "des.nota.cfd_recuo_de_fora"]
    sem_espessura = desenho_recuo.desenhar(_conta("curva", espessura=None), 0, corte)
    assert sem_espessura.notas == [f"des.nota.cfd_{corte}"] and not len(_linhas(sem_espessura, "erosao")) and not len(_linhas(sem_espessura, "componente"))


@pytest.mark.parametrize("nome", ["te", "sonda", "choke"])
def test_os_cortes_de_uma_peca_de_dentro(nome):
    """No fundo de uma perna cega o escoamento vem de frente, e o corte passa pela direção em que a linha sai; numa haste e num choke, há os dois cortes."""
    p = _conta(nome)
    for corte in (AO_LONGO, ATRAVES):
        desenho = desenho_recuo.desenhar(p, 2, corte)
        assert len(_linhas(desenho, "parede")) > 10 and len(_linhas(desenho, "erosao")) > 2
        assert desenho.notas[0] == ("des.nota.cfd_recuo_de_frente" if nome == "te" else "des.nota.cfd_" + corte)


# ---- os gráficos ---------------------------------------------------------------------------------------------------------------------------------------------
def _dados(nome: str = "curva", etapas: int = 2, espessura: float | None = 6.0, **outros) -> DadosDoRecuo:
    p = _conta(nome, etapas, espessura)
    gravado = replace(p.gravado, **outros)
    return DadosDoRecuo(p.projeto.res, gravado, lambda: ParedeNoTempo(p.projeto, gravado, p.campos))


def _eixos():
    return Figure(figsize=(8, 5)).add_subplot()


def _curvas(eixos) -> dict[str, tuple[list[float], list[float]]]:
    return {linha.get_label(): (list(map(float, linha.get_xdata())), list(map(float, linha.get_ydata()))) for linha in eixos.get_lines()}


def test_a_profundidade_no_tempo():
    d, eixos = _dados(), _eixos()
    texto = exato_de(graficos.no_tempo(eixos, d, T))
    curvas, h, taxa = _curvas(eixos), d.gravado.historia, d.gravado.etapas[0].mais_rapido.valor / MM
    assert curvas[T("ui.graf.cfd.recuo_maior")] == ([0.0, 5.0, 10.0], [v / MM for v in h.maior])
    assert curvas[T("ui.graf.cfd.recuo_sem")] == ([0.0, 10.0], [0.0, pytest.approx(10.0 * taxa, rel=1.0e-12)])
    empirico = d.conta.alvo.e_ly_mm_ano
    longe = empirico * 10.0 > graficos.LONGE * max(h.maior[-1] / MM, 10.0 * taxa)
    assert (T("ui.graf.cfd.recuo_empirico") in curvas) != longe
    assert (T("ui.graf.cfd.recuo_ali") in curvas) == (h.ali != h.maior)
    assert repr(h.maior[-1] / MM) in texto and repr(6.0 / taxa) in texto and T("ui.graf.cfd.recuo_vidas", com=10.0, sem=6.0 / taxa) not in texto


def test_a_vida_com_e_sem_o_recuo():
    p = _conta("curva")
    d = _dados(fim=PERFUROU, furo=p.gravado.etapas[-1].mais_fundo)
    exato = Tradutor("pt")
    assert exato("ui.graf.cfd.recuo_vidas", com=10.0, sem=d.gravado.vida_sem_recuo) in exato_de(graficos.no_tempo(_eixos(), d, T))
    sem = _dados(espessura=None)
    eixos = _eixos()
    texto = exato_de(graficos.no_tempo(eixos, sem, T))
    assert texto.count("\n") == 1 and T("ui.graf.cfd.recuo_espessura") not in _curvas(eixos)


def test_o_que_fica_longe_vai_so_para_a_legenda():
    """Uma parede de 60 mm num gráfico de 2 mm achataria a cova."""
    d, eixos = _dados(espessura=60.0), _eixos()
    graficos.no_tempo(eixos, d, T)
    (_x, y) = next(v for nome, v in _curvas(eixos).items() if exato_de(nome) == Tradutor("pt")("ui.graf.cfd.recuo_espessura_longe", valor=60.0)
                   or nome == T("ui.graf.cfd.recuo_espessura_longe", valor=60.0))
    assert y == [] and eixos.get_ylim()[1] < 20.0


def test_a_cova_ao_longo_do_tubo():
    d, eixos = _dados(), _eixos()
    texto = graficos.ao_longo(eixos, d, T)
    linhas = eixos.get_lines()
    assert len(linhas) == 2 and texto.count("\n") == 0
    for k, linha in enumerate(linhas, start=1):
        s, fundo = parede_no_tempo.ao_longo(d.parede(), k)
        assert np.array_equal(linha.get_xdata(), s) and np.allclose(linha.get_ydata(), fundo / MM, rtol=1.0e-12)
    fora = exato_de(graficos.ao_longo(_eixos(), _dados("te"), T))
    assert "perna cega" in fora and repr(_conta("te").gravado.etapas[-1].mais_fundo.valor / MM) in fora


def test_com_muitas_etapas_saem_algumas():
    assert graficos.instantes(3) == [1, 2, 3] and graficos.instantes(8) == list(range(1, 9))
    muitas = graficos.instantes(100)
    assert len(muitas) == graficos.CURVAS and muitas[-1] == 100 and muitas[0] > 1 and max(np.diff(muitas)) - min(np.diff(muitas)) <= 1
    assert math.isclose(graficos.LONGE, graficos.EMPIRICO_LONGE)
