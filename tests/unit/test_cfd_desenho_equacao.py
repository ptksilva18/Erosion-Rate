"""UMA EQUAÇÃO DO USUÁRIO DESENHADA (core/cfd/desenho_equacao.py): a do que o programa já mostra dá o mesmo desenho que o dele, no corte, na seção, na parede em
3D e em cada instante; os nós da parede contra a média feita face a face; e onde a equação não tem valor, o desenho em branco, em cinzento ou recusado."""
from __future__ import annotations

import math

import numpy as np
import pytest

from core.cfd import cena_campos, desenho_campos, desenho_equacao, instantes_corte, resultado_escoamento
from core.cfd.caso_tempo import CasoTempo
from core.cfd.desenho_equacao import CORTE, INSTANTES, PAREDE, SECAO
from core.cfd.variaveis import catalogo_cfd
from core.equacoes import equacao
from core.equacoes.catalogo import Lugar
from core.equacoes.equacao import Conferida, Equacao
from core.equacoes.erros import ErroEquacao
from core.geometria.exibicao import Exibicao
from core.geometria.primitivas import EscalaCores, Mapa
from tests import malha_casos
from tests.unit.test_equacoes_cfd import ITERACAO, TEMPOS, gravado, quadros  # noqa: F401 (os dois últimos são fixtures)

SUAVE, POR_CELULA = Exibicao(), Exibicao(suave=False)


def _conferida(res, texto: str, unidade: str = "") -> Conferida:
    return equacao.conferir(Equacao("a minha", texto, unidade), catalogo_cfd.do_caso(res))


def _do_permanente(g, texto: str, desenho: str, unidade: str = ""):
    return desenho_equacao.do_permanente(g.res, g.malha, _conferida(g.res, texto, unidade), catalogo_cfd.do_caso(g.res), g.permanente(), desenho)


def _passos(quadros, texto: str):  # noqa: F811
    res, malha, pastas, _us, _ps = quadros
    return list(desenho_equacao.dos_instantes(res, malha, _conferida(res, texto), catalogo_cfd.do_caso(res), pastas, TEMPOS))


def _do_programa(g):
    return resultado_escoamento.ler(g.pasta, g.res.malha, ITERACAO, g.res.fluido.por_pressao)


def _uma(desenho, tipo):
    peca, = [p for p in desenho.pecas if isinstance(p, tipo)]
    return peca


def _iguais(a: Mapa, b: Mapa) -> None:
    assert np.array_equal(a.quadrilateros, b.quadrilateros) and a.valores.tolist() == pytest.approx(b.valores.tolist(), rel=1.0e-13)
    assert (a.suave is None) == (b.suave is None)
    if a.suave is not None:
        assert np.array_equal(a.suave.lados, b.suave.lados) and a.suave.valores.tolist() == pytest.approx(b.suave.valores.tolist(), rel=1.0e-13)


# ---- onde ela se desenha --------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("texto, no_permanente, no_tempo", [
    ("u.mag", (CORTE, SECAO, PAREDE), (CORTE, SECAO, PAREDE, INSTANTES)), ("p", (CORTE, SECAO, PAREDE), (CORTE, SECAO, PAREDE, INSTANTES)),
    ("x*vol", (CORTE, SECAO), (CORTE, SECAO)), ("x", (CORTE, SECAO, PAREDE), (CORTE, SECAO, PAREDE)), ("tau_w.mag", (PAREDE,), (PAREDE,)),
    ("time_std(u.mag)", None, (INSTANTES,)), ("x*time_average(p)", None, (INSTANTES,)),
    ("p - average(p, inlet)", (CORTE, SECAO, PAREDE), (CORTE, SECAO, PAREDE)), ("dp", (), ()), ("t", None, ()), ("average(p, inlet)", (), ())])
def test_em_que_desenhos(texto, no_permanente, no_tempo):
    for res, esperado in ((malha_casos.isolado("curva"), no_permanente), (malha_casos.isolado("curva", tempo=CasoTempo(ligado=True)), no_tempo)):
        if esperado is None:
            with pytest.raises(ErroEquacao):
                _conferida(res, texto)
        else:
            assert desenho_equacao.desenhos_de(_conferida(res, texto)) == esperado


# ---- o permanente ---------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nome", ["curva", "te", "sonda", "carcaca"])
@pytest.mark.parametrize("exibicao", [SUAVE, POR_CELULA], ids=["suave", "por_celula"])
def test_a_velocidade_e_a_do_programa(gravado, nome, exibicao):  # noqa: F811
    """No corte e na seção: o mesmo mapa, os mesmos extremos, a mesma faixa de cores, com o nome que o usuário deu."""
    g = gravado(nome)
    do_programa = _do_programa(g)
    for desenho, dele in ((CORTE, desenho_campos.desenhar_corte(g.res, do_programa, desenho_campos.VELOCIDADE, exibicao)),
                          (SECAO, desenho_campos.desenhar_secao(g.res, do_programa, exibicao))):
        e = _do_permanente(g, "u.mag", desenho)
        des = e.desenhar(exibicao)
        mapa, escala, do_dele = _uma(des, Mapa), _uma(des, EscalaCores), _uma(dele, Mapa)
        _iguais(mapa, do_dele)
        assert (escala.nome, escala.chave, escala.unidade, escala.faixa) == ("a minha", desenho_equacao.CHAVE, "m/s", mapa.faixa)
        assert (mapa.faixa.minimo, mapa.faixa.maximo) == pytest.approx((do_dele.faixa.minimo, do_dele.faixa.maximo), rel=1.0e-13)
        assert e.extremos(exibicao) == pytest.approx(do_dele.extremos(), rel=1.0e-13)
        assert [x.valor for x in des.legenda if x.chave.startswith(desenho_equacao.CHAVE)] == list(e.extremos(exibicao))
        # o plano da seção de uma carcaça corta as células; os outros passam entre elas
        esperadas = ["des.nota.cfd_suave_valor_parede", *(["des.nota.cfd_suave_cortadas"] if (nome, desenho) == ("carcaca", SECAO) else [])]
        assert [n for n in des.notas if "suave" in n or "por_celula" in n] == (esperadas if exibicao.suave else ["des.nota.cfd_por_celula"])


@pytest.mark.parametrize("nome", ["curva", "te", "sonda"])
def test_a_pressao_leva_aos_nos_da_parede_a_dela(gravado, nome):  # noqa: F811
    """No meio de cada quadrilátero, a do programa; nos nós da parede, a média das faces dela, contada aqui uma a uma."""
    g = gravado(nome)
    e = _do_permanente(g, "p", CORTE)
    mapa, dele = e.mapa(SUAVE), _uma(desenho_campos.desenhar_corte(g.res, _do_programa(g), desenho_campos.PRESSAO), Mapa)
    assert np.array_equal(mapa.quadrilateros, dele.quadrilateros) and mapa.valores.tolist() == pytest.approx(dele.valores.tolist(), rel=1.0e-13)
    # as faces da parede de cada célula, e o que a equação tem nelas
    das_celulas: dict[int, list[float]] = {}
    na_parede = equacao.valores(e.conferida, g.permanente(), Lugar.PAREDE, catalogo_cfd.do_caso(g.res))
    for face, valor in zip(g.malha.faces[Lugar.PAREDE].tolist(), na_parede.tolist()):
        das_celulas.setdefault(int(g.malha.malha.dona[face]), []).append(valor)
    faces, donas = e.onde.papel.faces, e.onde.pontos.celulas[e.onde.das_celulas]
    da_parede = {tuple(p) for p in np.round(faces.parede * 1.0e8).astype(int).tolist()}
    areas = np.zeros(int(faces.celulas.max()) + 1)
    xy = faces.quadrilateros
    for celula, q in zip(faces.celulas.tolist(), xy.tolist()):
        areas[celula] += abs(math.fsum(q[i][0] * q[(i + 1) % 4][1] - q[(i + 1) % 4][0] * q[i][1] for i in range(4))) / 2.0
    somas: dict[int, dict[int, float]] = {}
    for quais, par, celula in zip(faces.nos.numeros.tolist(), donas.tolist(), faces.celulas.tolist()):
        valores = [v for c in par for v in das_celulas.get(c, [])]
        for no in set(quais) if valores else ():
            if tuple(np.round(faces.nos.pontos[no] * 1.0e8).astype(int).tolist()) in da_parede:
                somas.setdefault(no, {})[celula] = math.fsum(valores) / len(valores)
    esperados = {no: math.fsum(v / areas[c] for c, v in de.items()) / math.fsum(1.0 / areas[c] for c in de) for no, de in somas.items()}
    assert len(esperados) > 20
    for no, esperado in esperados.items():
        assert mapa.suave.valores[no] == pytest.approx(esperado, rel=1.0e-11)
    # os outros nós são os do programa
    outros = [i for i in range(len(faces.nos.pontos)) if i not in esperados]
    assert mapa.suave.valores[outros].tolist() == pytest.approx(dele.suave.valores[outros].tolist(), rel=1.0e-13)


@pytest.mark.parametrize("nome", ["curva", "te", "sonda"])
@pytest.mark.parametrize("texto, campo", [("tau_w.mag", cena_campos.TENSAO), ("y_plus", cena_campos.Y_MAIS)])
def test_na_parede_em_3d(gravado, nome, texto, campo):  # noqa: F811
    g = gravado(nome)
    cena, dele = _do_permanente(g, texto, PAREDE).cena(), cena_campos.cena_campo(g.res, _do_programa(g), campo)
    assert len(cena.grades) == len(dele.grades) and cena.escala.nome == "a minha" and dele.escala.nome == ""
    for a, b in zip(cena.grades, dele.grades):
        assert np.array_equal(a.vertices, b.vertices) and a.valores.tolist() == pytest.approx(b.valores.tolist(), rel=1.0e-13)
    assert cena.escala.extremos == pytest.approx(dele.escala.extremos, rel=1.0e-13)
    assert cena.superficie.valores.tolist() == pytest.approx(dele.superficie.valores.tolist(), rel=1.0e-13)


# ---- sem valor ------------------------------------------------------------------------------------------------------------------------------------
def test_em_branco_no_papel(gravado):  # noqa: F811
    """A raiz de um número negativo: o quadrilátero não sai, e nenhum nó leva a conta dele."""
    g = gravado("curva")
    inteiro = _do_permanente(g, "x", CORTE)
    meio = float(np.median(inteiro.valores[0]))
    e = _do_permanente(g, f"sqrt(x - {meio!r} [m])", CORTE)
    das_duas = g.malha.malha.centros[e.onde.pontos.celulas, 0][e.onde.das_celulas]
    ficam = (das_duas >= meio).all(axis=1)
    assert 0 < ficam.sum() < len(ficam) and np.array_equal(np.isfinite(e.valores[0]), ficam)
    for exibicao in (SUAVE, POR_CELULA):
        des = e.desenhar(exibicao)
        mapa = _uma(des, Mapa)
        assert np.array_equal(mapa.quadrilateros, e.onde.papel.faces.quadrilateros[ficam])
        assert mapa.valores.tolist() == pytest.approx(np.sqrt(das_duas[ficam] - meio).mean(axis=1).tolist(), rel=1.0e-12)
        assert "des.nota.cfd_sem_valor" in des.notas and "des.nota.cfd_sem_valor" not in inteiro.desenhar(exibicao).notas
        menor, maior = e.extremos(exibicao)
        assert math.isfinite(menor) and math.isfinite(maior) and mapa.extremos() == pytest.approx((menor, maior), rel=1.0e-14)
        assert exibicao.suave is False or np.isfinite(mapa.suave.valores).all()


def test_em_cinzento_na_parede(gravado):  # noqa: F811
    g = gravado("te")
    x = g.malha.centros(Lugar.PAREDE)[:, 0]
    meio = float(np.median(x))
    e = _do_permanente(g, f"ln((x - {meio!r} [m])/(1 [m]))", PAREDE)
    assert np.array_equal(np.isfinite(e.valores), x > meio)
    cena, inteira = e.cena(), _do_permanente(g, "x", PAREDE).cena()
    com, sem = [c for c in cena.grades if c.valores is not None], [c for c in cena.grades if c.valores is None]
    assert com and sem and sum(len(c.quadrilateros) for c in cena.grades) == sum(len(c.quadrilateros) for c in inteira.grades)
    juntos = np.concatenate([c.valores for c in com])
    assert np.isfinite(juntos).all() and cena.escala.extremos == (juntos.min(), juntos.max())
    # cada triângulo tem no fim o meio do quadrilátero dele
    assert np.isfinite(cena.superficie.valores).all() and len(np.unique(cena.superficie.faces[:, 2])) == sum(len(c.quadrilateros) for c in com)
    assert ("des3d.nota.cfd_sem_valor", ()) in cena.notas and ("des3d.nota.cfd_sem_valor", ()) not in inteira.notas


@pytest.mark.parametrize("desenho", [CORTE, SECAO, PAREDE])
def test_sem_valor_em_ponto_nenhum(gravado, desenho):  # noqa: F811
    with pytest.raises(ErroEquacao) as erro:
        _do_permanente(gravado("curva"), "p/(0*p)", desenho)
    assert erro.value.chave == "erro.equacao.sem_valor_nenhum"


def test_a_janela_desenhada_sem_valor(gravado):  # noqa: F811
    """Há valor na parede, mas não na parte dela que a vista mostra: não há escala para desenhar."""
    g = gravado("curva")
    e = _do_permanente(g, "p", PAREDE)
    sem = desenho_equacao.EquacaoNaParede(e.res, e.conferida, e.parede, np.full_like(e.valores, np.nan))
    with pytest.raises(ErroEquacao) as erro:
        sem.cena()
    assert erro.value.chave == "erro.equacao.sem_valor_nenhum"


# ---- os instantes ----------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("exibicao", [SUAVE, POR_CELULA], ids=["suave", "por_celula"])
def test_a_velocidade_em_cada_instante_e_a_do_programa(quadros, exibicao):  # noqa: F811
    res, _malha, pastas, _us, _ps = quadros
    *antes, e = _passos(quadros, "u.mag")
    dele = list(instantes_corte.ler(res, pastas, TEMPOS))[-1]
    assert antes == [None] * 3 and e.tempos == tuple(TEMPOS)
    for k in range(4):
        des, o_dele = e.desenhar(exibicao, k), instantes_corte.desenhar(dele, instantes_corte.INSTANTE, k, exibicao)
        _iguais(_uma(des, Mapa), _uma(o_dele, Mapa))
        # a escala é a da janela inteira
        assert _uma(des, Mapa).faixa == _uma(e.desenhar(exibicao), Mapa).faixa and e.extremos(exibicao) == pytest.approx(dele.extremos(exibicao), rel=1.0e-13)
        assert "des.nota.cfd_equacao_instantes" in des.notas and "des.nota.cfd_equacao_janela" not in des.notas


def test_o_que_sai_da_janela_inteira(quadros):  # noqa: F811
    *_antes, e = _passos(quadros, "time_average(u.mag)")
    dele = list(instantes_corte.ler(quadros[0], quadros[2], TEMPOS))[-1]
    assert e.tempos == () and e.valores.shape == (1, len(dele.velocidade[0]))
    assert e.valores[0].tolist() == pytest.approx(dele.valores(instantes_corte.MEDIA).tolist(), rel=1.0e-13)
    des = e.desenhar()
    assert "des.nota.cfd_equacao_janela" in des.notas and _uma(des, Mapa).faixa.minimo == 0.0


def test_um_instante_sem_valor(quadros):  # noqa: F811
    """Num deles a equação não tem valor em ponto nenhum: o desenho dele sai em branco, com a escala da janela."""
    *_antes, e = _passos(quadros, "x*sqrt(t/(1 [s]) - 0.4)")
    assert not np.isfinite(e.valores[0]).any() and np.isfinite(e.valores[1:]).all()
    for exibicao in (SUAVE, POR_CELULA):
        vazio, cheio = _uma(e.desenhar(exibicao, 0), Mapa), _uma(e.desenhar(exibicao, 1), Mapa)
        assert len(vazio.quadrilateros) == 0 == len(vazio.valores) and vazio.faixa == cheio.faixa and len(cheio.valores) == e.valores.shape[1]
        assert "des.nota.cfd_sem_valor" in e.desenhar(exibicao, 1).notas
    with pytest.raises(ErroEquacao) as erro:
        _passos(quadros, "x*sqrt(-t/(1 [s]))")
    assert erro.value.chave == "erro.equacao.sem_valor_nenhum"
