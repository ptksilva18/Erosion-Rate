"""A ENERGIA DO FLUIDO contra a com que ele entra (core/cfd/energia.py): a conta à mão nos dois fluidos, o lugar certo da entrada na ordem do solver, o pior dos
instantes, e o aviso, no permanente e no tempo."""
from __future__ import annotations

import math
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from core.cfd import campos, conferencia_erosao, energia, ordem_celulas, resultado_escoamento, tempo_disco
from core.cfd.caso_disco import CONVERGIU, EscoamentoGravado
from core.cfd.contorno import PRESSAO, VELOCIDADE
from core.cfd.energia import Energia
from core.cfd.malha_bloco import SAIDA
from core.cfd.mistura_compressivel import Mistura
from core.dnv.avisos import Aviso
from idiomas import Tradutor
from tests.malha_casos import choke, isolado
from tests.unit.test_cfd_campos import CONTA, NUMEROS, _campos, _fluido, _historico
from tests.unit.test_cfd_escoamento_no_tempo import GRAVADO
from tests.unit.test_cfd_escoamento_no_tempo import NUMEROS as NO_TEMPO

MOLHADA = Mistura(p0=50.0e5, t0=320.0, r=210.0, b=4.0e-4, cp=2900.0)


# ---- a conta ------------------------------------------------------------------------------------------------------------------------------------------
def test_com_a_densidade_constante():
    e = energia.por_quilo(np.array([600.0, -90.0]), np.array([3.0, 40.0]), 0.0, _fluido())
    assert e.tolist() == pytest.approx([600.0 / 30.0 + 9.0 / 2.0, -3.0 + 800.0], rel=1.0e-14)


def test_num_fluido_que_se_comprime():
    """A integral de v·dp pelo caminho sem atrito, somada em fatias finas, da pressão da saída à da célula."""
    m, p_saida = MOLHADA, 46.0e5
    fluido = _fluido(rho=m.rho(m.p0, m.t0), mistura=m)
    for p in (30.0e5, 46.0e5, 49.0e5):
        caminho = np.linspace(p_saida, p, 20_001)
        meio = (caminho[1:] + caminho[:-1]) / 2.0
        volume = m.r * m.t0 * (meio / m.p0) ** (m.r / m.cp) / meio + m.b
        integral = float((volume * np.diff(caminho)).sum())
        assert energia.por_quilo(np.array([p - p_saida]), np.array([25.0]), p_saida, fluido)[0] == pytest.approx(integral + 312.5, rel=1.0e-8)
    # com uma densidade só, a da entrada, a diferença não seria pequena: a conta a segue
    assert abs(integral - (p - p_saida) / fluido.rho) > 0.01 * abs(integral)


def test_o_atrito_so_a_gasta():
    """Sem troca de calor, h + u²/2 não muda e a entropia cresce: a cada pressão a energia fica abaixo da de sem atrito, e nunca passa da da entrada."""
    m, u0, p_saida = MOLHADA, 30.0, 40.0e5
    fluido = _fluido(rho=m.rho(m.p0, m.t0), mistura=m)

    def de(p, u):
        return float(energia.por_quilo(np.array([p - p_saida]), np.array([u]), p_saida, fluido)[0])

    parada = m.entalpia(m.p0, m.t0) + u0 ** 2 / 2.0
    antes = de(m.p0, u0)
    for p, perdido in ((49.0e5, 0.0), (47.0e5, 0.0), (47.0e5, 0.4), (44.0e5, 0.9)):
        sem_atrito = m.velocidade(p, u0)
        u = math.sqrt(1.0 - perdido) * sem_atrito
        t = (parada - u ** 2 / 2.0 - m.b * p) / m.cp                         # a temperatura que fecha a energia total
        ganhou = m.cp * math.log(t / m.t0) - m.r * math.log(p / m.p0)
        assert (abs(ganhou) < 1.0e-9 and de(p, u) == pytest.approx(antes, rel=1.0e-9)) if not perdido else (ganhou > 0.0 and de(p, u) < antes * (1.0 - 1.0e-3))


def test_a_maior_do_dominio_em_partes_da_maior_da_entrada():
    pressao, velocidade = np.array([300.0, 330.0, 0.0, -3000.0]), np.array([20.0, 10.0, 25.0, 60.0])
    # na entrada, 300/30 + 200 = 210 e 330/30 + 50 = 61; fora dela, 312.5 e −100 + 1800 = 1700
    achada = energia.medir(pressao, velocidade, np.array([0, 1]), 0.0, _fluido())
    assert achada == Energia(pytest.approx(1700.0 / 210.0, rel=1.0e-14), 60.0) and achada.demais
    assert energia.medir(pressao[:3], velocidade[:3], np.array([1, 0]), 0.0, _fluido()) == Energia(pytest.approx(312.5 / 210.0, rel=1.0e-14), 25.0)


@pytest.mark.parametrize("vezes, demais", [(1.0, False), (3.0, False), (3.0 + 1.0e-9, True)])
def test_quanto_e_demais(vezes, demais):
    """Os exemplos sãos chegam a 2.42, e um jato que nenhum fluido faz passa de 10 (BUGS.md §52 e §55)."""
    assert energia.VEZES_MAXIMO == 3.0 and Energia(vezes, 1.0).demais is demais


# ---- os campos do solver ----------------------------------------------------------------------------------------------------------------------------
def _gravar(pasta: Path, p: np.ndarray, u: np.ndarray, na_saida: float) -> Path:
    """Os dois campos na ordem do solver; `u`: o módulo, numa direção qualquer."""
    direcao = np.array([2.0, -1.0, 2.0]) / 3.0
    for nome, classe, valores, saida in ((PRESSAO, "volScalarField", p, repr(na_saida)), (VELOCIDADE, "volVectorField", u[:, None] * direcao, "(1 0 0)")):
        campos.escrever(pasta / nome, classe, {"dimensions": "[0 0 0 0 0 0 0]", "internalField": "uniform 0",
                                               "boundaryField": {SAIDA: {"type": "fixedValue", "value": f"uniform {saida}"}}}, valores)
    return pasta


@pytest.mark.parametrize("nome", ["te_cego", "choke"])
def test_o_pior_dos_instantes_com_a_entrada_no_lugar_dela(tmp_path, nome):
    """Cada célula leva a energia do lugar em que está: 2 na camada da entrada, 9 na seguinte, e no meio do domínio um jato só num dos instantes."""
    malha = (choke() if nome == "choke" else isolado(nome)).malha
    lugares, fluido = ordem_celulas.lugares(malha), _fluido()
    camada = np.where(lugares.tubo == 0, lugares.estacao, -1)
    u = np.sqrt(2.0 * np.select([camada == 0, camada == 1], [2.0, 9.0], 1.0))
    p = np.zeros(malha.n_celulas)
    jato = malha.n_celulas // 2
    assert camada[jato] not in (0, 1) and (camada == 0).sum() == malha.secao.n_celulas
    com_jato, dele = u.copy(), p.copy()
    com_jato[jato], dele[jato] = 10.0, -20.0                                  # −20 + 50 = 30, com a pressão do solver já dividida pela densidade
    pastas = [_gravar(tmp_path / t, *c, 0.0) for t, c in (("0.1", (p, u)), ("0.2", (dele, com_jato)), ("0.3", (p, u)))]
    assert energia.nos_quadros(pastas[:1], malha, lugares, fluido) == Energia(pytest.approx(9.0 / 2.0), pytest.approx(math.sqrt(18.0)))
    assert energia.nos_quadros(pastas, malha, lugares, fluido) == Energia(pytest.approx(30.0 / 2.0), pytest.approx(10.0))
    with pytest.raises(ValueError, match="nenhum"):
        energia.nos_quadros([], malha, lugares, fluido)
    with pytest.raises(ValueError, match="0.4"):
        energia.nos_quadros([_gravar(tmp_path / "0.4", p[1:], u[1:], 0.0)], malha, lugares, fluido)
    with pytest.raises(OSError):
        energia.nos_quadros([tmp_path / "0.5"], malha, lugares, fluido)


def test_a_pressao_absoluta_conta_se_da_saida(tmp_path):
    malha, m = isolado("tubo_reto").malha, MOLHADA
    fluido, n = _fluido(rho=m.rho(m.p0, m.t0), mistura=m), malha.n_celulas
    p, u = np.linspace(50.0e5, 46.0e5, n), np.full(n, 20.0)
    u[n // 2] = 250.0
    achada = energia.nos_quadros([_gravar(tmp_path / "0.1", p, u, 46.0e5)], malha, ordem_celulas.lugares(malha), fluido)
    e = energia.por_quilo(p - 46.0e5, u, 46.0e5, fluido)
    na_entrada = ordem_celulas.lugares(malha).estacao == 0
    assert achada.vezes == pytest.approx(float(e.max() / e[na_entrada].max()), rel=1.0e-12) and achada.velocidade == pytest.approx(250.0) and achada.demais


# ---- o permanente e o registro dele ---------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nome", ["te_cego", "tubo_reto"])
def test_no_permanente(nome):
    """A mesma conta com os campos no lugar deles; a entrada é a primeira camada do primeiro tubo."""
    conta = isolado(nome)
    c = _campos(conta.malha, lambda x: 0.0 * x[..., 0] + 2.0, lambda x: 900.0 - 800.0 * x[..., 0], lambda x: 5.0 + 3.0 * np.abs(x[..., 1]))
    n = resultado_escoamento.medir(c, _fluido(), conta.comprimentos.l_reciclo, 0.0, _historico(), CONTA)
    e = [p / 30.0 + u ** 2 / 2.0 for p, u in zip(c.pressao, c.velocidade)]
    i = int(np.argmax([x.max() for x in e]))
    onde = np.unravel_index(int(np.argmax(e[i])), e[i].shape)
    assert n.energia == Energia(pytest.approx(float(e[i].max() / e[0][0].max()), rel=1.0e-13), float(c.velocidade[i][onde]))


def test_o_registro_do_permanente():
    com = replace(NUMEROS, energia=Energia(4.5, 90.0))
    assert resultado_escoamento.de_dict(com.para_dict()) == com and resultado_escoamento.de_dict(NUMEROS.para_dict()).energia is None
    de_antes = {c: v for c, v in com.para_dict().items() if c != "energia"}
    assert resultado_escoamento.de_dict(de_antes) == NUMEROS
    for errada in ({"vezes": 4.5}, {"vezes": "4.5", "velocidade": 90.0}, {"vezes": 4.5, "velocidade": 90.0, "outra": 1.0}, 4.5):
        with pytest.raises(ValueError):
            resultado_escoamento.de_dict({**com.para_dict(), "energia": errada})
    assert resultado_escoamento.avisos(com) == [Aviso("aviso.cfd.energia", {"vezes": 4.5, "velocidade": 90.0})]
    assert resultado_escoamento.avisos(replace(NUMEROS, energia=Energia(1.53, 32.0))) == []


# ---- no tempo ----------------------------------------------------------------------------------------------------------------------------------------------
def test_o_registro_do_escoamento_no_tempo(tmp_path):
    (tmp_path / tempo_disco.PASTA).mkdir()
    com = replace(GRAVADO, numeros=replace(NO_TEMPO, refluxo=0.0, energia=Energia(37.1, 322.0)))
    tempo_disco.escrever(tmp_path / tempo_disco.PASTA, com)
    assert tempo_disco.ler(tmp_path) == com
    assert com.avisos() == [Aviso("aviso.cfd.tempo_energia", {"vezes": 37.1, "velocidade": 322.0})]
    assert replace(com, numeros=replace(com.numeros, energia=Energia(1.8, 35.0))).avisos() == []
    # um registro de antes da conferência
    registro = tmp_path / tempo_disco.PASTA / tempo_disco.REGISTRO
    registro.write_text(registro.read_text("utf-8").replace('"energia"', '"outra"'), "utf-8")
    assert tempo_disco.ler(tmp_path) == replace(com, numeros=replace(com.numeros, energia=None)) and tempo_disco.ler(tmp_path).avisos() == []


def test_a_do_permanente_nao_vale_para_a_areia_que_andou_no_tempo():
    """Ela é da última iteração de um escoamento que foi só a partida; o que a areia viu tem a dele."""
    permanente = EscoamentoGravado("a" * 64, "v2606", "2026-12-24T05:00:00+00:00", CONVERGIU, 400, (1.0e-4, 1.0e-3, 200), (),
                                   replace(NUMEROS, energia=Energia(4.5, 90.0)))
    assert [a.chave for a in conferencia_erosao.do_permanente(permanente, None)] == ["aviso.cfd.energia"]
    assert conferencia_erosao.do_permanente(permanente, GRAVADO) == []


@pytest.mark.parametrize("lingua", ["pt", "en", "es"])
def test_os_dois_textos_dizem_quanto_e_a_que_velocidade(lingua):
    for chave in ("aviso.cfd.energia", "aviso.cfd.tempo_energia"):
        texto = Tradutor(lingua)(chave, vezes=37.0, velocidade=322.0)
        assert "37" in texto and "322" in texto and "m/s" in texto and "{" not in texto
