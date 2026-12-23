"""O FLUIDO QUE O CENTRO DO GRÃO ENCONTRA junto da parede (core/cfd/fluido_do_grao.py): a altura do grão do solver, mais o raio dele. A
referência é um escoamento de que se sabe a velocidade em toda altura, posto nas células da malha."""
from __future__ import annotations

import math

import numpy as np
import pytest

from core.cfd import campos, dicionario, escrita_areia, fluido_do_grao, ordem_celulas, quinas, secao_malha, superficie
from core.cfd.contorno import K, OMEGA
from core.cfd.dominio import ResultadoCFD
from core.cfd.malha_bloco import PAREDE, PAREDE_ALVO
from core.dnv.avisos import ErroEntrada
from tests import malha_util
from tests.malha_casos import caso

C_MU, KAPPA, E = 0.09, 0.41, 9.8
NU, U_TAU = 5.0e-7, 1.1
TOL = 1.0e-10
COMPONENTES = ("curva", "te", "reducao", "tubo_reto")


def _centro(hexaedros: np.ndarray) -> np.ndarray:
    """O do solver: as pirâmides das faces de cada célula (…, 8, 3)."""
    cf, sf = malha_util.centro_e_area(hexaedros[..., malha_util.FACES, :])
    meio = cf.mean(axis=-2, keepdims=True)
    v = (sf * (cf - meio)).sum(axis=-1, keepdims=True)
    return (v * (0.75 * cf + 0.25 * meio)).sum(axis=-2) / v.sum(axis=-2)


class Escoamento:
    """Uma velocidade paralela à parede que só depende da altura em cima dela, nas células dos anéis de cada tubo; no núcleo, a do eixo."""

    def __init__(self, res: ResultadoCFD, lei, k: float | None = U_TAU ** 2 / math.sqrt(C_MU), nu_w=None) -> None:
        self.res, malha = res, res.malha
        self.lugares, self.parede = ordem_celulas.lugares(malha), superficie.da_malha(malha)
        self.volta, self.aneis = malha.secao.n_volta, malha.secao.n_aneis - 1
        q = secao_malha.quadrilateros(malha.secao)
        self.altura, self.ao_longo, velocidade = [], [], []
        i = 0
        for tubo in malha.tubos:
            pontos = tubo.secoes()
            meio = np.stack([(pontos[:-1, c] + pontos[1:, c]) / 2.0 for c in q.T]).mean(axis=0)
            n = tubo.n_ao_longo * self.volta
            centro, normal = (v[i:i + n].reshape(-1, 1, self.volta, 3) for v in (self.parede.centros, self.parede.normais))
            i += n
            dos_aneis = meio[:, :self.aneis * self.volta].reshape(-1, self.aneis, self.volta, 3)
            dos_aneis[:, 0] = _centro(np.concatenate([pontos[:-1][:, q[:self.volta]], pontos[1:][:, q[:self.volta]]], axis=2))
            altura = -((dos_aneis - centro) * normal).sum(axis=3)
            # uma direção na parede, a mesma em toda a coluna
            tangente = np.cross(normal, np.array([0.36, 0.48, 0.8]))
            tangente /= np.linalg.norm(tangente, axis=3, keepdims=True)
            cheio = np.zeros((*meio.shape[:2], 3))
            cheio[:, :self.aneis * self.volta] = (lei(altura)[..., None] * tangente).reshape(-1, self.aneis * self.volta, 3)
            cheio[:, self.aneis * self.volta:] = 7.0
            self.altura.append(altura)
            self.ao_longo.append(tangente)
            velocidade.append(cheio)
        self.velocidade = self.lugares.no_solver(velocidade)
        self.turbulencia = {}
        if k is not None:
            omega = [np.ones(v.shape[:2]) for v in velocidade]
            for cheio, altura in zip(omega, self.altura):
                cheio[:, :self.aneis * self.volta] = (U_TAU / (math.sqrt(C_MU) * KAPPA * altura)).reshape(len(altura), -1)
            self.turbulencia = {K: np.full(len(self.velocidade), k), OMEGA: self.lugares.no_solver(omega)}
        self.nu_w = np.zeros(len(self.parede))
        if nu_w is not None:                                         # nos fundos fica zero: ali não há lei
            self.nu_w[:i] = np.concatenate([nu_w(altura[:, 0]).ravel() for altura in self.altura])

    def ver(self, raio: float) -> fluido_do_grao.Visto:
        return fluido_do_grao.ver(self.res.malha, self.lugares, self.parede, self.velocidade, self.turbulencia, self.nu_w, NU, raio)

    def por_tubo(self, visto: fluido_do_grao.Visto):
        """(a altura, a velocidade dos anéis na direção da coluna, a do lado da parede, o tubo) de cada tubo sem fundo. A do lado da parede vem
        sem as faces encostadas numa quina: a delas é a de core/cfd/quinas.py (tests/unit/test_cfd_quinas.py)."""
        arrumada, i = self.lugares.em_ordem(self.res.malha, visto.velocidade), 0
        lisas = [np.ones(altura[:, 0].shape, dtype=bool) for altura in self.altura]
        for encontro in quinas.encontros(self.res.malha):
            for x in (encontro.a, encontro.b):
                lisas[x.tubo][x.camada, x.na_secao[x.na_secao < self.volta]] = False
        for tubo, altura, t, u, lisa in zip(self.res.malha.tubos, self.altura, self.ao_longo, arrumada, lisas):
            n = tubo.n_ao_longo * self.volta
            na_face = visto.na_parede[i:i + n].reshape(-1, self.volta, 3)
            i += n
            if not tubo.cego:
                dos_aneis = u[:, :self.aneis * self.volta].reshape(-1, self.aneis, self.volta, 3)
                yield altura, (dos_aneis * t).sum(axis=3), dos_aneis, (na_face * t[:, 0]).sum(axis=2)[lisa], na_face, u


def _log(e_linha: float = E):
    return lambda y: U_TAU / KAPPA * np.log(e_linha * y * U_TAU / NU)


def _nu_w(e_linha: float = E):
    def da_face(y_c: np.ndarray) -> np.ndarray:
        y_mais = y_c * U_TAU / NU
        return NU * (y_mais * KAPPA / np.log(e_linha * y_mais) - 1.0)
    return da_face


@pytest.mark.parametrize("nome", COMPONENTES)
@pytest.mark.parametrize("e_linha", [E, E / 20.0], ids=["lisa", "rugosa"])
def test_o_centro_do_grao_ve_a_lei_logaritmica_na_altura_dele(nome, e_linha):
    """À altura y do solver, a velocidade é a de y + r·(1 − y/Y); na parede, a de r, com o raio menor que o centro da primeira célula e
    maior. A viscosidade da face é a da lei de parede com o mesmo E, e o ω cai com 1/y."""
    escoa = Escoamento(caso(nome), _log(e_linha), nu_w=_nu_w(e_linha))
    y_c = min(float(a[:, 0].min()) for a in escoa.altura)
    for raio in (0.3 * y_c, 4.0 * y_c):
        visto = escoa.ver(raio)
        for altura, u, _todas, na_parede, _face, _tubo in escoa.por_tubo(visto):
            eta = altura + raio * (1.0 - altura / altura[:, -1:])
            esperado = _log(e_linha)(eta)
            assert np.abs(u - esperado).max() < TOL * esperado.max()
            assert np.abs(na_parede - _log(e_linha)(raio)).max() < TOL * esperado.max()
        assert np.allclose(visto.turbulencia[K], U_TAU ** 2 / math.sqrt(C_MU), rtol=TOL)
        assert (visto.aceleracao is None) == (nome in ("curva", "tubo_reto"))


def test_o_omega_e_o_da_altura_do_centro():
    escoa = Escoamento(caso("curva"), _log(), nu_w=_nu_w())
    raio = 2.0e-4
    visto = escoa.ver(raio)
    for tubo, altura in enumerate(escoa.altura):
        omega = escoa.lugares.em_ordem(escoa.res.malha, visto.turbulencia[OMEGA])[tubo]
        eta = altura + raio * (1.0 - altura / altura[:, -1:])
        esperado = (U_TAU / (math.sqrt(C_MU) * KAPPA * eta)).reshape(len(altura), -1)
        assert np.abs(omega[:, :esperado.shape[1]] / esperado - 1.0).max() < TOL
        assert np.all(omega[:, esperado.shape[1]:] == 1.0)


@pytest.mark.parametrize("nome", ["curva", "te"])
def test_onde_nao_ha_lei_de_parede_a_velocidade_cresce_com_a_altura(nome):
    """Um escoamento laminar junto da parede: u = a·y, sem k nem ω."""
    escoa = Escoamento(caso(nome), lambda y: 3000.0 * y, k=None)
    raio = 5.0e-5
    visto = escoa.ver(raio)
    assert visto.turbulencia == {}
    for altura, u, _todas, na_parede, _face, _tubo in escoa.por_tubo(visto):
        eta = altura + raio * (1.0 - altura / altura[:, -1:])
        assert np.abs(u / (3000.0 * eta) - 1.0).max() < TOL and np.abs(na_parede / (3000.0 * raio) - 1.0).max() < TOL


def test_um_grao_na_subcamada_viscosa_ve_a_tensao_da_face():
    """y⁺ do raio abaixo de 11: a lei logarítmica daria menos que a reta u = τ_w·y/µ da parede lisa, e vale a menor das duas."""
    escoa = Escoamento(caso("curva"), _log(), nu_w=_nu_w())
    for y_mais in (0.5, 5.0, 11.0, 12.0, 30.0):
        for _altura, _u, _todas, na_parede, _face, _tubo in escoa.por_tubo(escoa.ver(y_mais * NU / U_TAU)):
            esperado = U_TAU * min(y_mais, max(math.log(E * y_mais) / KAPPA, 0.0))
            assert np.abs(na_parede / esperado - 1.0).max() < TOL


def test_o_nucleo_e_o_ultimo_anel_ficam_como_estavam():
    escoa = Escoamento(caso("curva"), _log(), nu_w=_nu_w())
    visto = escoa.ver(3.0e-4)
    antes, depois = (escoa.lugares.em_ordem(escoa.res.malha, u) for u in (escoa.velocidade, visto.velocidade))
    corte = escoa.volta * (escoa.aneis - 1)
    for a, b in zip(antes, depois):
        assert np.array_equal(a[:, corte:], b[:, corte:]) and np.all(np.abs(a[:, :corte] - b[:, :corte]).max(axis=(0, 2)) > 0.0)


@pytest.mark.parametrize("nome", ["curva", "te"])
def test_o_solver_chega_a_velocidade_da_parede_pelo_gradiente(nome):
    """A conta dele: a da célula encostada na face, mais o gradiente vezes a distância entre os centros. Numa perna cega, também no fundo."""
    res = caso(nome)
    escoa = Escoamento(res, _log(), nu_w=_nu_w())
    escoa.velocidade += np.array([0.3, -0.2, 0.1])
    visto = escoa.ver(3.0e-5)
    q, i, fundo = secao_malha.quadrilateros(res.malha.secao), 0, len(escoa.parede) - res.malha.secao.n_celulas
    arrumada = escoa.lugares.em_ordem(res.malha, visto.velocidade)
    maior = 0.0
    for tubo, u in zip(res.malha.tubos, arrumada):
        pontos, n = tubo.secoes(), tubo.n_ao_longo * escoa.volta
        lados = slice(i, i + n)
        i += n
        encostadas = [(lados, np.concatenate([pontos[:-1][:, q[:escoa.volta]], pontos[1:][:, q[:escoa.volta]]], axis=2).reshape(-1, 8, 3),
                       u[:, :escoa.volta].reshape(-1, 3))]
        if tubo.cego:
            encostadas.append((slice(fundo, None), np.concatenate([pontos[-2, q], pontos[-1, q]], axis=1), u[-1]))
        for faces, hexaedros, da_celula in encostadas:
            distancia = ((escoa.parede.centros[faces] - _centro(hexaedros)) * escoa.parede.normais[faces]).sum(axis=1)
            chega = da_celula + visto.gradiente[faces] * distancia[:, None]
            assert np.abs(chega - visto.na_parede[faces]).max() < 1.0e-10
            maior = max(maior, float(np.abs(visto.na_parede[faces] - da_celula).max()))
    assert maior > 1.0


def test_a_parte_perpendicular_a_parede_cai_com_a_altura():
    """O fluido que vai contra a parede: na altura do raio, dentro da primeira célula, sobra a parte raio/altura dele, e não a da lei."""
    escoa = Escoamento(caso("curva"), _log(), nu_w=_nu_w())
    arrumada = escoa.lugares.em_ordem(escoa.res.malha, escoa.velocidade)
    n = escoa.res.malha.tubos[0].n_ao_longo * escoa.volta
    normal = escoa.parede.normais[:n].reshape(-1, escoa.volta, 3)
    arrumada[0][:, :escoa.volta] += 2.0 * normal
    escoa.velocidade = escoa.lugares.no_solver(arrumada)
    raio = 0.25 * float(escoa.altura[0][:, 0].min())
    na_face = escoa.ver(raio).na_parede[:n].reshape(-1, escoa.volta, 3)
    assert np.abs((na_face * normal).sum(axis=2) / (2.0 * raio / escoa.altura[0][:, 0]) - 1.0).max() < TOL


def test_o_fundo_de_uma_perna_cega_tambem_e_uma_parede():
    """O fluido que cresce com a distância ao fundo (a do centro de cada célula da coluna dela): a mesma conta, ao longo do tubo."""
    res = caso("te")
    escoa = Escoamento(res, lambda y: 0.0 * y, k=None)
    cega, = [i for i, tubo in enumerate(res.malha.tubos) if tubo.cego]
    tubo, q = res.malha.tubos[cega], secao_malha.quadrilateros(res.malha.secao)
    fundo = slice(len(escoa.parede) - res.malha.secao.n_celulas, None)
    pontos = tubo.secoes()
    meio = np.stack([(pontos[:-1, c] + pontos[1:, c]) / 2.0 for c in q.T]).mean(axis=0)
    meio[-1] = _centro(np.concatenate([pontos[-2, q], pontos[-1, q]], axis=1))
    altura = -((meio - escoa.parede.centros[fundo]) * escoa.parede.normais[fundo]).sum(axis=2)
    ao_longo = np.array([0.0, 0.0, 1.0])                             # do plano da parede do fundo, que é a do plano do tê
    assert np.abs(escoa.parede.normais[fundo] @ ao_longo).max() < 1.0e-12
    arrumada = [np.zeros_like(u) for u in escoa.lugares.em_ordem(res.malha, escoa.velocidade)]
    arrumada[cega] = 50.0 * altura[..., None] * ao_longo
    escoa.velocidade = escoa.lugares.no_solver(arrumada)
    raio = 2.0e-4
    visto = escoa.ver(raio)
    nucleo = slice(escoa.volta * escoa.aneis, None)                  # no núcleo, só o fundo desloca
    eta = altura + raio * (1.0 - altura / altura[0])
    u = escoa.lugares.em_ordem(res.malha, visto.velocidade)[cega] @ ao_longo
    assert np.abs(u[:, nucleo] / (50.0 * eta[:, nucleo]) - 1.0).max() < TOL
    assert np.abs((visto.na_parede[fundo] @ ao_longo)[nucleo] / (50.0 * raio) - 1.0).max() < TOL
    do_lado = escoa.parede.na_parede(visto.na_parede).lados[cega] @ ao_longo          # nas faces do lado, as duas paredes deslocam
    perto = slice(len(do_lado) // 2, None)                                            # longe da emenda, em que a seção já não muda
    assert raio > escoa.altura[cega][perto, 0].max()                                  # e o grão passa do centro da primeira célula
    esperado = 50.0 * eta[perto, :escoa.volta]
    assert np.abs(do_lado[perto] / esperado - 1.0).max() < TOL


def test_um_grao_maior_que_os_aneis_nao_se_calcula():
    escoa = Escoamento(caso("curva"), _log(), nu_w=_nu_w())
    menor = min(float(a[:, -1].min()) for a in escoa.altura)
    escoa.ver(0.99 * menor)
    with pytest.raises(ErroEntrada) as erro:
        escoa.ver(1.01 * menor)
    assert erro.value.chave == "erro.cfd.grao_grande"
    assert erro.value.params == {"raio": pytest.approx(1.01e6 * menor), "altura": pytest.approx(1.0e6 * menor)}


def test_os_arquivos_do_instante_zero(tmp_path):
    """Cada célula e cada face com o valor dela, relidos: as listas das paredes na ordem do solver, e nas pontas o campo da célula."""
    escoa = Escoamento(caso("curva"), _log(), nu_w=_nu_w())
    visto = escoa.ver(2.0e-4)
    r = np.random.default_rng(5)
    mistura = r.permutation(len(escoa.parede))
    na_parede = np.flatnonzero(~escoa.parede.no_alvo[mistura])
    da_regiao = {PAREDE: mistura[na_parede], PAREDE_ALVO: np.setdiff1d(mistura, mistura[na_parede])[::-1]}
    escrita_areia.escrever_fluido(tmp_path, visto, da_regiao)
    u = campos.ler(tmp_path / "0/U")
    assert np.array_equal(u.dentro, visto.velocidade)
    # numa parede que traz a velocidade, o solver das partículas faria o grão ricochetear como numa que anda
    assert set(u.paredes) == {"entrada", "saida", PAREDE, PAREDE_ALVO} and all(v is None for v in u.paredes.values())
    bruto = (tmp_path / "0/U").read_bytes()
    for regiao, quais in da_regiao.items():
        comeco = f"{regiao}\n{{\ntype fixedGradient;\ngradient nonuniform List<vector>\n{len(quais)}\n(".encode()
        assert bruto.count(comeco) == 1
        assert np.array_equal(np.frombuffer(bruto.split(comeco)[1], "<f8", 3 * len(quais)).reshape(-1, 3), visto.gradiente[quais])
    for nome in (K, OMEGA):
        lido = campos.ler(tmp_path / "0" / nome)
        assert np.array_equal(lido.dentro, visto.turbulencia[nome]) and all(v is None for v in lido.paredes.values())
    texto = (tmp_path / "0/k").read_bytes().split(b"boundaryField")[1].decode("ascii")
    assert dicionario.ler_texto("boundaryField" + texto)["boundaryField"][PAREDE] == {"type": "zeroGradient"}
