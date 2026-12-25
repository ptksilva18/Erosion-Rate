"""O GRÃO NAS TIRAS DE UMA CARCAÇA (core/cfd/carcaca/paredes.py, meio_carcaca.py) contra a hélice feita à parte (tests/carcaca_util.py): a altura e a normal
da parede contra o ponto da superfície mais perto, procurado nela; sem fluido, onde uma esfera encosta e para onde ricocheteia; o campo do fluido que muda
por igual no espaço; e as células em que um grão chega ao alvo."""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import areia_no_fundo, meio_do_grao, ordem_celulas, superficie
from core.cfd.carcaca import meio_carcaca, paredes
from core.cfd.carcaca.linha import PARTES
from core.cfd.carcaca.paredes import exatas
from core.cfd.livre.meio import CENTRO
from core.cfd.trajetoria import Caminhada
from tests.carcaca_util import MM, Helice, R
from tests.graos_util import FISICA, NU, graos, ver
from tests.malha_casos import TIRA, carcaca

RAIO, TAMANHO = 6.0e-5, 30.0                      # o do grão [m]; o lado das faces nas tiras [°]
FORMAS = {"como_e": {}, "alma_e_esquerda": {"frente": "alma", "sentido": "esquerda"}, "duas_entradas": {"entradas": 2}}
NO_VACUO = replace(FISICA, rho=1.0e-9, mu=1.0e-14, constantes=(0.6, 0.8), idade_maxima=0.012)     # o tempo de passar pelo alvo uma vez


@pytest.fixture(scope="module", params=FORMAS)
def caso(request):
    muda = FORMAS[request.param]
    malha = carcaca(tira=muda, tamanho=TAMANHO).malha
    return malha, Helice(malha, replace(TIRA, **muda))


def _mais_perto(exata: Helice, pontos: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """(a distância de cada um dos `pontos` à superfície [m]; o ponto dela mais perto; a normal ali, sem sinal; o lugar dele na linha [mm])."""
    das_tiras = [_na_tira(exata, pontos, mais) for mais in (-1, 0, 1)]
    qual, linhas = np.argmin([t[0] for t in das_tiras], axis=0), np.arange(len(pontos))
    return tuple(np.stack(partes)[qual, linhas] for partes in zip(*das_tiras))


def _na_tira(exata: Helice, pontos: np.ndarray, mais: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """O de `_mais_perto` numa tira só, procurado nela em três dimensões: uma grade de ângulos e de lugares na linha em volta do pé do corte, apertada em
    cada volta em torno do melhor."""
    xy, q, psi = exata.no_corte(pontos, mais)
    sigma, anda_s, anda_psi = exata.molhada.linha.pe(xy)[1], 0.4, 0.02
    grade = np.linspace(-1.0, 1.0, 9)
    a, b = (v.ravel() for v in np.meshgrid(grade, grade))
    linhas, fim = np.arange(len(pontos)), exata.molhada.linha.comprimento
    for _ in range(22):
        no_psi, no_sigma = psi[:, None] + anda_psi * a, np.clip(sigma[:, None] + anda_s * b, 0.0, fim)
        ate = exata.superficie(np.repeat(q, len(a)), no_psi.ravel(), no_sigma.ravel()).reshape(*no_psi.shape, 3)
        longe = np.linalg.norm(ate - pontos[:, None], axis=2)
        melhor = longe.argmin(axis=1)
        psi, sigma = no_psi[linhas, melhor], no_sigma[linhas, melhor]
        anda_s, anda_psi = 0.45 * anda_s, 0.45 * anda_psi
    return longe[linhas, melhor], ate[linhas, melhor], _normal(exata, q, psi, sigma), sigma


def _normal(exata: Helice, q: np.ndarray, psi: np.ndarray, sigma: np.ndarray) -> np.ndarray:
    """A da superfície em cada ponto dela, sem sinal: a perpendicular ao que ela anda com ψ e com σ."""
    por_psi, por_sigma = (exata.superficie(q, psi + d_psi, sigma + d_s) - exata.superficie(q, psi - d_psi, sigma - d_s)
                          for d_psi, d_s in ((1.0e-5, 0.0), (0.0, 1.0e-4)))
    normal = np.cross(por_psi, por_sigma)
    return normal / np.linalg.norm(normal, axis=1)[:, None]


def test_a_altura_e_a_normal_sao_as_da_superficie_exata(caso):
    malha, exata = caso
    m = meio_carcaca.ver_celulas(malha, superficie.da_malha(malha))
    e = exatas(m, malha, RAIO)
    r = np.random.default_rng(4)
    s = exata.lugar(m.tetra.centros[e.celula])
    na_curva = np.flatnonzero((s > exata.s0 + 1.5 * exata.passo) & (s < exata.s1 - 1.5 * exata.passo))
    quais = r.choice(na_curva, 500, replace=False)
    canto = r.integers(0, 8, 500)
    pontos, altura = m.pontos[m.celulas[e.celula[quais], canto]], e.altura[quais, canto]
    longe, pe, _n, sigma = _mais_perto(exata, pontos)
    # menos os que olham para uma ponta da linha: ali o bico se fecha, e o fundo da tira segue para lá dela onde o vão abre
    na_linha = (sigma > 1.0e-6) & (sigma < exata.molhada.linha.comprimento - 1.0e-6)
    # a altura é a até a tira da face embaixo: longe da parede, outra pode estar mais perto, e nunca o contrário
    da_mesma = na_linha & (altura - longe < 1.0e-3 * RAIO)
    assert (altura - longe)[na_linha].min() > -1.0e-3 * RAIO and da_mesma.mean() > 0.6 and np.all(da_mesma[na_linha & (altura < 1.5 * RAIO)])
    na_face = altura[da_mesma] > 0.2 * RAIO
    para_ca = (pontos - pe)[da_mesma][na_face]
    normal = -para_ca / np.linalg.norm(para_ca, axis=1)[:, None]
    torto = np.degrees(np.arccos(np.clip((normal * e.normal[quais, canto][da_mesma][na_face]).sum(axis=1), -1.0, 1.0)))
    assert np.percentile(torto, 99) < 0.2                                            # no meio do bico, os dois lados estão à mesma distância
    # no centro das células vale a maior de duas: a até a tira, e a até a corda dela, que passa para dentro D/2·(1 − cos π/n) ou, no alto do gancho, deixa
    # o centro do outro lado da tira. Os de perto da tira da face deles: no vão, a corda leva o meio de uma célula para junto de outra
    linha, centros = exata.molhada.linha, m.tetra.centros[e.celula[na_curva]]
    longe, _pe, _n, sigma = _mais_perto(exata, centros)
    da_face = linha.pe(exata.no_corte(superficie.da_malha(malha).cantos[e.face[na_curva]].reshape(-1, 3))[0])[1].reshape(-1, 4)
    perto = (sigma >= da_face.min(axis=1)) & (sigma <= da_face.max(axis=1))
    sobra = (e.altura[na_curva, CENTRO] - np.copysign(longe, linha.distancia(exata.no_corte(centros)[0])[0]))[perto]
    corda = (R + malha.enrolado.molde.vao.molhada.perfil.profundidade * MM) * (1.0 - math.cos(math.pi / malha.secao.n_volta))
    assert perto.sum() > 50 and sobra.min() > -1.0e-3 * RAIO and sobra.max() < 1.05 * corda


def test_a_tira_entre_dois_planos_da_malha(caso):
    """Os cantos de uma célula estão nos planos em que a malha põe a tira. Fora deles a tira é a do plano levada pela hélice: um ponto a h da superfície
    exata, a até meio passo da malha em volta do duto, está à altura h e tem a normal dali."""
    malha, exata = caso
    _quais, tiras = paredes._faces(malha)
    da_face, linha, r, n = tiras.dos_lados[0], exata.molhada.linha, np.random.default_rng(6), 600
    s = exata.lugar(da_face.centro)
    face = r.choice(np.flatnonzero((s > exata.s0 + 1.5 * exata.passo) & (s < exata.s1 - 1.5 * exata.passo)), n)
    sigma, h = r.uniform(0.02, 0.98, n) * linha.comprimento, r.uniform(0.2, 1.0, n) * RAIO
    no_corte, para_o_fluido = linha.em(sigma)
    livre = np.abs(linha.distancia(no_corte + (h / MM)[:, None] * para_o_fluido)[0] * MM - h) < 1.0e-9       # no bico, o outro lado dele está mais perto
    face, sigma, h = face[livre], sigma[livre], h[livre]
    _xy, q, psi = exata.no_corte(da_face.centro[face] + R * da_face.para_fora[face])                         # o meio da tira, na face de dentro dela
    psi = psi + r.uniform(-1.0, 1.0, len(face)) * math.pi / malha.secao.n_volta
    normal, ponto = _normal(exata, q, psi, sigma), exata.superficie(q, psi, sigma)
    fora = np.cos(psi)[:, None] * exata.triedro(exata.lugar(ponto))[2] + np.sin(psi)[:, None] * exata.b
    x, y = linha.em(sigma)[1].T
    para_o_fluido = exata.contra * x[:, None] * exata.triedro(exata.lugar(ponto))[1] + y[:, None] * fora
    normal *= np.sign((normal * para_o_fluido).sum(axis=1))[:, None]
    altura, vista = tiras.medir(da_face, face, ponto + h[:, None] * normal)
    assert len(face) > 400 and np.abs(altura - h).max() < 2.0e-2 * RAIO
    assert np.degrees(np.arccos(np.clip(-(vista * normal).sum(axis=1), -1.0, 1.0))).max() < 0.1


def test_sem_fluido_a_esfera_encosta_na_tira_exata(caso):
    """Os grãos partem em linha reta do meio do duto contra a curva. O choque é onde a esfera encosta na tira exata, ou antes, no que a corda da face plana
    passa para dentro dela: nunca mais que D/2·(1 − cos π/n). O ponto dele fica na superfície, e o ângulo é o do voo com a normal dela ali."""
    malha, exata = caso
    parede = superficie.da_malha(malha)
    meio = meio_do_grao.montar(malha, ordem_celulas.lugares(malha), parede, np.zeros((malha.n_celulas, 3)), {}, np.zeros(len(parede)), NU, RAIO, RAIO)
    n, r = 600, np.random.default_rng(3)
    tubo, m = malha.tubos[0], malha.secao.n_celulas
    centro, t, e1, e2 = tubo.varredura.triedros(tubo.estacoes[:2].mean(keepdims=True))[0]
    lado, para = r.uniform(-0.6, 0.6, (n, 2)) / math.sqrt(2.0) * R, r.uniform(-0.35, 0.35, (n, 2))
    partem = centro + lado[:, :1] * e1 + lado[:, 1:] * e2
    direcao = (t + para[:, :1] * e1 + para[:, 1:] * e2) / np.sqrt(1.0 + (para ** 2).sum(axis=1))[:, None]
    conta = Caminhada(meio, NO_VACUO)
    conta.andar(graos(np.full(n, m - 1), partem, 30.0 * direcao, 2.0 * RAIO), lambda _a, _b: None)
    i = conta.resultado()
    quem, primeiro = np.unique(i.particula, return_index=True)
    na_tira = (parede.partes[i.face[primeiro]] >= 0) & parede.no_alvo[i.face[primeiro]]           # as faces do alvo que já têm a forma da tira
    primeiro, partem, direcao = primeiro[na_tira], partem[quem[na_tira] - 1], direcao[quem[na_tira] - 1]
    de_frente = {"gancho", "face"} if exata.contra > 0.0 else {"face", "dobra"}
    assert len(primeiro) > 80 and {PARTES[k] for k in np.unique(parede.partes[i.face[primeiro]])} >= de_frente
    corda = R * (1.0 - math.cos(math.pi / malha.secao.n_volta))
    longe, pe, normal, _s = _mais_perto(exata, i.posicao[primeiro])
    assert np.median(longe) < 0.02 * corda and longe.max() < 0.25 * corda             # o ponto do choque na superfície exata
    seno = np.abs((direcao * normal).sum(axis=1))
    torto = np.degrees(np.abs(i.angulo[primeiro] - np.arcsin(np.minimum(seno, 1.0))))
    assert i.velocidade[primeiro] == pytest.approx(30.0, rel=1.0e-9)
    # com 16 faces em volta: nas partes planas da tira, uma fração de grau; numa dobra de raio pequeno, o que a corda anda nela
    numa_dobra = np.isin(parede.partes[i.face[primeiro]], [PARTES.index(p) for p in ("gancho", "dobra")])
    assert numa_dobra.sum() > 20 and torto[~numa_dobra].max() < 2.0 and np.percentile(torto[numa_dobra], 95) < 12.0


@pytest.mark.parametrize("vezes", (0.0, 1.0))
def test_um_campo_igual_e_um_que_muda_por_igual(caso, vezes):
    """u = b + G·x: longe das paredes, um igual em toda parte sai ele mesmo, e um que muda, com um erro que é uma parte do que muda numa célula."""
    malha, _exata = caso
    g, b = vezes * np.array([[3.0, -40.0, 7.0], [11.0, 5.0, -20.0], [-6.0, 13.0, -8.0]]), np.array([30.0, 1.0, -2.0])
    parede = superficie.da_malha(malha)
    meio = meio_do_grao.montar(malha, ordem_celulas.lugares(malha), parede, b + malha.poliedros.centros @ g.T, {}, np.zeros(len(parede)), NU, RAIO, RAIO)
    na_parede = np.zeros(malha.n_pontos, dtype=bool)
    na_parede[malha.celulas[np.flatnonzero((malha.borda < 0).any(axis=1))]] = True
    na_parede[malha.celulas[na_parede[malha.celulas].any(axis=1)]] = True
    novas = np.flatnonzero(~na_parede[malha.celulas].any(axis=1))
    novas = novas[novas >= malha.n_dos_tubos]
    assert len(novas) > 100
    r = np.random.default_rng(5)
    quais = r.choice(novas, 400)
    cantos = malha.pontos()[malha.celulas[quais]]
    ponto = np.einsum("ni,nij->nj", r.dirichlet(np.ones(8), 400), cantos)
    visto, u = ver(meio, quais, ponto), b + ponto @ g.T
    assert (np.abs(visto.velocidade - u).max(axis=1) <= 0.25 * np.ptp(cantos @ g.T, axis=1).max(axis=1) + 1.0e-12).all()
    assert np.median(np.abs(visto.aceleracao - u @ g.T).max(axis=1)) <= 0.1 * np.abs(u @ g.T).max() + 1.0e-8


def test_a_camada_de_chegada_tem_a_secao_toda(caso):
    """As do miolo e as das tiras na primeira camada do alvo: nenhuma antes dela, e juntas têm o volume da seção vezes o comprimento da camada."""
    malha, exata = caso
    limites = areia_no_fundo.camada_de_chegada(malha)
    assert limites == tuple(sorted(limites)) and len(limites) % 2 == 0 and len(limites) > 2
    nela = np.concatenate([np.arange(a, b) for a, b in zip(limites[::2], limites[1::2])])
    assert len(np.unique(nela)) == len(nela) and nela[-1] < malha.n_celulas and (nela < malha.n_dos_tubos).sum() == malha.secao.n_celulas - 6 * 0 - (
        malha.enrolado.encaixe.n_fora * malha.secao.n_volta)
    s = malha.tubo_da_carcaca.estacoes
    k = malha.antes_do_alvo[1]
    onde = exata.lugar(malha.poliedros.centros[nela])
    camada = s[k + 1] - s[k]
    assert np.abs(onde - (s[k] + s[k + 1]) / 2.0).max() < 0.5 * exata.passo
    na_faixa = np.isin(nela - malha.n_dos_tubos, np.arange(len(malha.enrolado.da_moldura)))
    assert float(malha.poliedros.volumes[nela[na_faixa | (nela < malha.n_dos_tubos)]].sum()) == pytest.approx(math.pi * R * R * camada, rel=0.03)
