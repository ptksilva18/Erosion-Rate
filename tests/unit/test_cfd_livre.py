"""O QUE O GRÃO ENCONTRA numa malha dada só pelas células e pelas faces (core/cfd/livre/), contra o caminho dos tubos em estações e seções
(core/cfd/meio_do_grao.py, tetraedros.py), que já tem as réguas dele: nas mesmas quatro malhas, com um escoamento qualquer, os dois dão o mesmo campo em
cada célula e em cada face da parede. E a mesma malha vista pelas faces: os volumes, os centros, a não ortogonalidade e a distorção contra as contas
refeitas em tests/malha_util.py, os tetraedros que enchem as células e a ida e volta pelos arquivos do solver."""
from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from core.cfd import aceleracao, hexaedros, superficie, tetraedros
from core.cfd.contorno import K
from core.cfd.livre import dos_hexaedros, medidas, meio, poliedros
from core.cfd.livre import tetraedros as livres
from core.cfd.malha_bloco import FACES_DO_HEXAEDRO
from tests import malha_util
from tests.graos_util import NU, Escoamento, log, nu_w
from tests.malha_casos import GROSSA, isolado

ALTA = replace(GROSSA, y_mais=1000.0)
NOMES = ("curva", "te_cego", "reducao", "solda_face")
TOL = 1.0e-11


class _ComAsQuinas(meio.Medidas):
    """As quinas são dos tubos: a aceleração delas vem de core/cfd/aceleracao.py, como numa malha com sonda (core/cfd/sonda/meio_sonda.py)."""

    def __init__(self, malha, *args) -> None:
        self.malha, self.dos_tubos = malha, aceleracao.medir(malha)
        super().__init__(*args)

    def nas_quinas(self, das_celulas, das_faces, u, no_raio, raio):
        n = self.malha.secao.n_celulas
        fim = np.cumsum([tubo.n_ao_longo * n for tubo in self.malha.tubos])[:-1]

        def por_tubo(x):
            return [parte.reshape(-1, n, 3).copy() for parte in np.split(x, fim)]

        saida = aceleracao.Aceleracao(por_tubo(das_celulas), das_faces.copy())
        aceleracao.nas_quinas(self.dos_tubos, self.m.parede, por_tubo(u), no_raio, raio, saida)
        return np.concatenate([x.reshape(-1, 3) for x in saida.celulas]), saida.parede


def _vista(malha):
    celulas, borda, parede = tetraedros.celulas_dos_tubos(malha), tetraedros.borda_dos_tubos(malha), superficie.da_malha(malha)
    vista = dos_hexaedros.vistas(malha.pontos(), celulas, borda, parede.no_alvo)
    return vista, celulas, borda, parede


@pytest.mark.parametrize("nome", NOMES)
def test_o_meio_do_grao_e_o_mesmo(nome):
    malha = isolado(nome, ALTA, l_montante_d=1.0).malha
    e, r = Escoamento(malha, log(), da_face=nu_w()), np.random.default_rng(2)
    e.velocidade += r.normal(0.0, 1.0, e.velocidade.shape)
    e.turbulencia[K] *= r.uniform(0.5, 2.0, len(e.velocidade))
    e.nu_w *= r.uniform(0.5, 1.5, len(e.nu_w))
    altura = float(np.nanmin(e.altura))
    raio, maior = 1.3 * altura, 2.0 * altura                   # o grão passa da primeira célula: há duas paredes nos cantos
    esperado = e.meio(raio, maior)
    vista, celulas, borda, parede = _vista(malha)
    montada = dos_hexaedros.montar(vista, celulas, borda, parede, *dos_hexaedros.pedacos_dos_tubos(malha), hexaedros.vizinhas(celulas, len(vista.pontos)))
    medido = _ComAsQuinas(malha, montada, maior).meio(e.velocidade, e.turbulencia, e.nu_w, NU, raio)
    for campo in ("velocidade", "aceleracao", "turbulencia"):
        for a, b in zip(getattr(medido, campo), getattr(esperado, campo)):
            assert np.abs(a - b).max() <= TOL * np.abs(b).max(), campo
    # cada face da parede: a altura, a normal e a camada-limite dos nove pontos da célula dela, na ordem dos cantos de cada caminho
    n = len(parede)
    ordem = np.concatenate([np.argsort(celulas[_das_faces(borda, n)], axis=1), np.full((n, 1), 8)], axis=1)
    for campo in ("altura", "normal", "velocidade", "excesso", "lam", "y_c", "vao"):
        a, b = getattr(medido.junto, campo)[:n], getattr(esperado.junto, campo)[:n]
        if campo in ("altura", "normal", "velocidade"):
            b = np.take_along_axis(b, ordem.reshape(n, 9, *(1,) * (b.ndim - 2)), axis=1)
        finito = np.isfinite(b)                                # no fundo de uma perna cega não há logaritmo
        assert np.array_equal(a[~finito], b[~finito]) and np.abs(a[finito] - b[finito]).max() <= TOL * np.abs(b[finito]).max(), campo


def _das_faces(borda: np.ndarray, n: int) -> np.ndarray:
    """A célula de cada face da parede."""
    celula, face = np.nonzero(borda <= tetraedros.PAREDE)
    saida = np.empty(n, dtype=np.int64)
    saida[tetraedros.PAREDE - borda[celula, face]] = celula
    return saida


def test_a_malha_vista_pelas_faces(tmp_path):
    malha = isolado("te_cego", GROSSA, l_montante_d=1.0).malha
    vista, celulas, borda, parede = _vista(malha)
    m = malha_util.medir(malha.pontos(), celulas)
    assert vista.volumes == pytest.approx(m["volumes"], rel=1.0e-11)
    assert np.sort(medidas.nao_ortogonalidade(vista)) == pytest.approx(np.sort(m["nao_ortogonal"]), abs=1.0e-5)
    dentro = medidas.distorcao(vista)[:vista.n_dentro]
    assert np.sort(dentro) == pytest.approx(np.sort(m["distorcao"]), rel=1.0e-8, abs=1.0e-9)
    assert vista.n_faces - vista.n_dentro == m["faces_externas"]
    # cada célula é fechada, e a superfície de fora também
    assert np.abs(vista.somar(vista.areas)).max() < 1.0e-12 * parede.areas.max() + 1.0e-18
    assert np.abs(vista.areas[vista.n_dentro:].sum(axis=0)).max() < 1.0e-12
    poliedros.escrever(tmp_path, vista)
    volta = poliedros.ler(tmp_path)
    for campo in ("pontos", "das_faces", "inicio", "dona", "vizinha"):
        assert np.array_equal(getattr(vista, campo), getattr(volta, campo)), campo
    assert vista.regioes == volta.regioes


def _telhado(levanta: float, grossa: float, embaixo_so: bool = False):
    """Duas células de lado 1, uma em cima da outra, cada uma com a altura `grossa` e um canto levantado em todos os níveis, ou só no de baixo. A diagonal que
    sai do ponto de menor número faz de cada face um telhado, e entre dois deles só os pontos perto dela veem os dois lados de dentro."""
    base = np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [1.0, 1.0, levanta], [0.0, 1.0, 0.0]])
    niveis = [base * (1.0, 1.0, 1.0 if k == 0 or not embaixo_so else 0.0) + (0.0, 0.0, k * grossa) for k in range(3)]
    celulas = np.array([np.arange(8), np.arange(4, 12)])
    da_borda = ~np.isin(np.sort(celulas[:, FACES_DO_HEXAEDRO], axis=2), np.arange(4, 8)).all(axis=2)
    borda = np.zeros((2, 6), dtype=np.int64)
    borda[da_borda] = tetraedros.PAREDE - np.arange(10)
    vista = dos_hexaedros.vistas(np.concatenate(niveis), celulas, borda, np.zeros(10, dtype=bool))
    return vista, borda.ravel()[borda.ravel() < 0]


def _os_volumes(t) -> np.ndarray:
    x, c = t.pontos[t.de_fora], t.centros[t.das_celulas]
    return np.einsum("ti,ti->t", x[:, 0] - c, np.cross(x[:, 1] - c, x[:, 2] - c)) / 6.0


def test_o_centro_do_outro_lado_da_face():
    """Numa célula fina e torcida o centro não vê as faces dela pelo lado de dentro, e um tetraedro com ele sairia do avesso: o miolo procura-se."""
    vista, borda = _telhado(0.2, 0.05)
    t = livres.cortar(vista, borda)
    volumes = _os_volumes(t)
    assert len(volumes) == 24 and volumes.min() > 0.0 and volumes.sum() == pytest.approx(0.1, rel=1.0e-12)
    # o centro de cada uma está debaixo do telhado de baixo dela, que a meio da célula tem as alturas 0.1 e 0.15
    assert np.all(vista.centros[:, 2] < (0.1, 0.15)) and np.all(t.centros[:, 2] > (0.1, 0.15)) and np.all(t.centros[:, 2] < (0.15, 0.2))
    # numa célula que não precisa, o miolo é o centro
    plana, borda = _telhado(0.0, 0.05)
    assert np.array_equal(livres.cortar(plana, borda).centros, plana.centros)


def test_uma_celula_que_nao_se_corta():
    """O canto de baixo passa do teto: nenhum ponto serve."""
    vista, borda = _telhado(0.2, 0.05, embaixo_so=True)
    with pytest.raises(livres.MalhaTorcida) as erro:
        livres.cortar(vista, borda)
    assert erro.value.args == (0,)


def test_os_tetraedros_enchem_as_celulas():
    malha = isolado("reducao", GROSSA, l_montante_d=1.0).malha
    vista, celulas, borda, parede = _vista(malha)
    t = dos_hexaedros.montar(vista, celulas, borda, parede, *dos_hexaedros.pedacos_dos_tubos(malha), hexaedros.vizinhas(celulas, len(vista.pontos))).tetra
    x, c = t.pontos[t.de_fora], t.centros[t.das_celulas]
    volumes = np.einsum("ti,ti->t", x[:, 0] - c, np.cross(x[:, 1] - c, x[:, 2] - c)) / 6.0
    assert np.abs(volumes).min() > 0.0 and len(np.unique(np.sign(volumes))) == 1
    # uma face que não é plana tem mais de um corte em triângulos, e o volume de cada célula muda com ele
    assert np.abs(np.bincount(t.das_celulas, np.abs(volumes)) / vista.volumes - 1.0).max() < 2.0e-3
    # juntos eles enchem o que os triângulos da borda fecham (o teorema da divergência), sem buraco nem sobreposição
    na_borda = x[t.vizinhos[:, 0] < 0]
    fechado = np.einsum("ti,ti->", na_borda[:, 0], np.cross(na_borda[:, 1], na_borda[:, 2])) / 6.0
    assert np.abs(volumes).sum() == pytest.approx(abs(fechado), rel=1.0e-12)
