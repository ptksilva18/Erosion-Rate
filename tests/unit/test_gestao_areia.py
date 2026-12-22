"""A análise «gestão de areia» (core/dnv/gestao_areia.py, core/dnv/salvaguardas.py) refeita AQUI à mão pela secção 2 da
norma, com constantes literais: a areia que a erosão aceita (2.6.1), a da capacidade em volume (2.6.2), a menor das
duas (2.4), a classe da Tabela 2-1 com as fronteiras e as respostas da Tabela 2-2. Tolerância relativa 1e-12."""
from __future__ import annotations

import math

import pytest

from core.dnv import executor, salvaguardas
from core.dnv import gestao_areia as ga
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso

REL = 1e-12
BASE = Caso(componente="curva", d=0.15, v_ls=2.0, v_gs=12.0, rho_g=100.0, unidade_areia="ton_ano", carga_areia=5.0)
ENTRADAS = {"e_adm_mm": 1.5, "vida_anos": 20.0, "capacidade": "nao_informada", "volume_ano_m3": 0.0,
            "volume_acumulo_m3": 0.0, "intervalo_anos": 0.0, "rho_saturada": 2000.0, "rho_agua": 1000.0,
            "risco_sem": "nao_avaliado", "risco_com": "nao_avaliado", "salvaguardas": ["monitor_areia"]}


def _calcula(base=BASE, **mudancas):
    return ga.calcular(ga.validar({**ENTRADAS, **mudancas}), base)


def _chaves(res):
    return [a.chave for a in res.avisos if a.chave.startswith("aviso.gestao.")]


def test_a_areia_que_a_erosao_aceita():
    res = _calcula()
    e_lm = executor.calcular(BASE).e_lm_mm_ton
    print(f"E_L,m {e_lm!r} · aceitável {res.aceitavel_ton_ano!r} ton/ano · utilização {res.utilizacao!r}")
    assert res.taxa_admissivel_mm_ano == 1.5 / 20.0
    assert math.isclose(res.erosao_ton_ano, 1.5 / 20.0 / e_lm, rel_tol=REL)
    assert res.capacidade_ton_ano is None and res.volume_ano_m3 is None and res.rho_seca is None
    assert res.aceitavel_ton_ano == res.erosao_ton_ano and res.limite == ga.EROSAO
    assert math.isclose(res.atual_ton_ano, 5.0, rel_tol=REL)
    assert math.isclose(res.utilizacao, 5.0 / res.erosao_ton_ano, rel_tol=REL)
    assert math.isclose(res.vida_atual_anos, 1.5 / (5.0 * e_lm), rel_tol=REL)


def test_a_areia_aceitavel_gasta_a_sobre_espessura_no_fim_da_vida():
    """O fechamento: com a areia aceitável na base, a perda em 20 anos é a sobre-espessura, 1.5 mm."""
    aceita = _calcula().erosao_ton_ano
    caso = Caso(**{**BASE.para_dict(), "carga_areia": aceita})
    assert math.isclose(executor.calcular(caso).e_ly_mm_ano * 20.0, 1.5, rel_tol=1e-11)
    assert math.isclose(_calcula(caso).utilizacao, 1.0, rel_tol=1e-11)


def test_a_densidade_seca_pelo_balanco_de_volumes():
    """1 m³ de leito com a fração sólida φ: φ·2650 de areia e (1 − φ)·1000 de água somam 2000 kg → φ = 1000/1650."""
    phi = 1000.0 / 1650.0
    assert math.isclose(phi * 2650.0 + (1.0 - phi) * 1000.0, 2000.0, rel_tol=REL)
    assert math.isclose(ga.densidade_seca(2650.0, 2000.0, 1000.0), phi * 2650.0, rel_tol=REL)
    for args in ((2650.0, 1000.0, 1000.0), (2650.0, 2650.0, 1000.0), (1900.0, 2000.0, 1000.0), (2650.0, 900.0, 1000.0)):
        with pytest.raises(ErroEntrada) as erro:
            ga.densidade_seca(*args)
        assert erro.value.chave == "erro.gestao.densidades"


@pytest.mark.parametrize("mudancas,volume", [
    ({"capacidade": "por_ano", "volume_ano_m3": 1.2}, 1.2),
    ({"capacidade": "por_acumulo", "volume_acumulo_m3": 3.0, "intervalo_anos": 0.5}, 6.0),
])
def test_a_capacidade_em_volume(mudancas, volume):
    res = _calcula(**mudancas)
    assert math.isclose(res.volume_ano_m3, volume, rel_tol=REL)
    assert math.isclose(res.capacidade_ton_ano, volume * 2650.0 * 1000.0 / 1650.0 / 1000.0, rel_tol=REL)
    assert res.aceitavel_ton_ano == min(res.erosao_ton_ano, res.capacidade_ton_ano)
    assert "aviso.gestao.sem_capacidade" not in _chaves(res)


def test_o_que_limita():
    erosao = _calcula().erosao_ton_ano
    folga = _calcula(capacidade="por_ano", volume_ano_m3=erosao)          # 1 m³ tem mais de 1 ton: sobra capacidade
    aperto = _calcula(capacidade="por_ano", volume_ano_m3=erosao / 10.0)
    assert (folga.limite, aperto.limite) == (ga.EROSAO, ga.CAPACIDADE)
    assert aperto.aceitavel_ton_ano == aperto.capacidade_ton_ano < erosao


@pytest.mark.parametrize("v,classe", [
    (0.0, 1), (4.999, 1), (5.0, 2), (9.999, 2), (10.0, 3), (19.999, 3), (20.0, 4), (29.999, 4), (30.0, 5),
    (49.999, 5), (50.0, 6), (70.0, 6), (70.001, None),
])
def test_as_fronteiras_das_classes(v, classe):
    """A fronteira é da classe mais severa; acima de 70 m/s a tabela acaba."""
    achada = ga.classe_de(v)
    assert (achada.numero if achada is not None else None) == classe


def test_a_tabela_das_classes():
    """Os potenciais relativos lidos na página da Tabela 2-1, e os intervalos sem buraco."""
    assert [(c.numero, c.potencial) for c in ga.TABELA_2_1] == \
        [(1, 1.0), (2, 25.0), (3, 100.0), (4, 500.0), (5, 1500.0), (6, 5000.0)]
    assert all(a.fim == b.inicio for a, b in zip(ga.TABELA_2_1, ga.TABELA_2_1[1:]))


def test_a_classe_da_reducao_e_a_de_jusante():
    reducao = Caso(componente="reducao", d=0.15, d2=0.10, v_ls=2.0, v_gs=12.0, carga_areia=1.0)
    res = _calcula(reducao)
    assert math.isclose(res.v_m, 14.0 * (0.15 / 0.10) ** 2, rel_tol=REL)   # 31.5 m/s
    assert res.classe.numero == 5 and ga.classe_de(14.0).numero == 3


@pytest.mark.parametrize("componente,velocidades,mudancas,esperado", [
    ("curva", (2.0, 12.0), {}, ["aviso.gestao.sem_capacidade"]),
    ("curva", (2.0, 12.0), {"capacidade": "por_ano", "volume_ano_m3": 1.0e4}, []),
    # em 0.1 ano a sobre-espessura de 0.4 mm sobra (a utilização fica abaixo de 1); 0.5 mm é a menor, e basta
    ("curva", (2.0, 12.0), {"e_adm_mm": 0.4, "vida_anos": 0.1},
     ["aviso.gestao.sem_capacidade", "aviso.gestao.e_adm_pequena"]),
    ("curva", (2.0, 12.0), {"e_adm_mm": 0.5, "vida_anos": 0.1}, ["aviso.gestao.sem_capacidade"]),
    ("flexivel", (2.0, 12.0), {"e_adm_mm": 0.4, "vida_anos": 0.1},
     ["aviso.gestao.sem_capacidade", "aviso.gestao.carcaca_sem_fita"]),
    ("choke_galeria", (0.02, 0.12), {"e_adm_mm": 0.4, "vida_anos": 0.1},
     ["aviso.gestao.sem_capacidade", "aviso.gestao.fabricante"]),
    ("solda_face", (2.0, 12.0), {"e_adm_mm": 0.5, "vida_anos": 0.1},
     ["aviso.gestao.sem_capacidade", "aviso.gestao.solda_face"]),
    ("curva", (10.0, 65.0), {}, ["aviso.gestao.acima", "aviso.gestao.sem_capacidade",
                                 "aviso.gestao.acima_das_classes", "aviso.gestao.classe_sem_monitoramento"]),
    ("curva", (2.0, 12.0), {"salvaguardas": []}, ["aviso.gestao.sem_capacidade", "aviso.gestao.areia_sem_monitoramento"]),
])
def test_avisos(componente, velocidades, mudancas, esperado):
    base = Caso(**{**BASE.para_dict(), "componente": componente, "v_ls": velocidades[0], "v_gs": velocidades[1]})
    assert _chaves(_calcula(base, **mudancas)) == esperado


@pytest.mark.parametrize("fita,fracao,e_adm,toleravel", [
    (1.0, 0.1, 0.5, 0.1),     # o valor inicial da janela numa fita de 1 mm: 5 vezes a tolerável (4.11 d)
    (1.0, 0.1, 0.1, None),    # a tolerável, exata
    (0.7, 0.1, 0.07, None),   # 0.7 · 0.1 = 0.06999999999999999 em ponto flutuante: é a mesma, sem aviso
    (0.7, 0.1, 0.0701, 0.07),
    (1.0, 0.3, 0.3, None),    # a fração da base, de até 30 % quando o fabricante a dá
])
def test_a_carcaca_contra_a_erosao_toleravel(fita, fracao, e_adm, toleravel):
    base = Caso(**{**BASE.para_dict(), "componente": "flexivel", "mbr": 2.0, "t_fita_mm": fita,
                   "fracao_toleravel": fracao, "carga_areia": 0.0})
    avisos = [a for a in _calcula(base, e_adm_mm=e_adm).avisos if a.chave.startswith("aviso.gestao.carcaca")]
    if toleravel is None:
        assert avisos == []
    else:
        assert [a.chave for a in avisos] == ["aviso.gestao.carcaca_acima"] and avisos[0].params["valor"] == e_adm
        assert math.isclose(avisos[0].params["toleravel"], toleravel, rel_tol=REL)


@pytest.mark.parametrize("fracao", [0.1, 0.3])
def test_sem_a_fita_o_aviso_diz_a_fracao_da_base(fracao):
    base = Caso(**{**BASE.para_dict(), "componente": "flexivel", "mbr": 2.0, "fracao_toleravel": fracao})
    aviso = next(a for a in _calcula(base).avisos if a.chave == "aviso.gestao.carcaca_sem_fita")
    assert aviso.params == {"fracao": fracao}


@pytest.mark.parametrize("sem,com,marcadas,esperado", [
    ("nao_avaliado", "nao_avaliado", (), []),
    ("baixo", "baixo", (), []),
    ("baixo", "alto", ("pig",), ["aviso.gestao.risco_incoerente", "aviso.gestao.risco_alto"]),
    ("alto", "medio", (), ["aviso.gestao.reducao_sem_salvaguarda", "aviso.gestao.risco_medio"]),
    ("alto", "medio", ("pig",), ["aviso.gestao.risco_medio"]),
    ("alto", "nao_avaliado", ("pig",), ["aviso.gestao.risco_alto"]),
])
def test_as_respostas_do_risco(sem, com, marcadas, esperado):
    assert [a.chave for a in salvaguardas.conferir(sem, com, marcadas, 1, False)] == esperado


def test_sem_areia_e_a_perda_que_nao_avanca():
    res = _calcula(Caso(**{**BASE.para_dict(), "carga_areia": 0.0}), salvaguardas=[])
    assert res.atual_ton_ano == 0.0 and res.utilizacao == 0.0 and res.vida_atual_anos is None
    assert "aviso.gestao.areia_sem_monitoramento" not in _chaves(res)


def test_curva_contra_a_velocidade():
    res = _calcula()
    curva = ga.curva_velocidade(res, 7.0, 28.0, 4)
    assert [v for v, _, _ in curva] == [7.0, 14.0, 21.0, 28.0] and not any(p.fora_de_faixa for p in curva)
    assert math.isclose(curva[1][1], res.erosao_ton_ano, rel_tol=REL)      # o ponto de operação está na curva
    dobro = executor.calcular(Caso(**{**BASE.para_dict(), "v_ls": 4.0, "v_gs": 24.0})).e_lm_mm_ton
    assert math.isclose(curva[3][1], 1.5 / 20.0 / dobro, rel_tol=REL)
    with pytest.raises(ErroEntrada):
        ga.curva_velocidade(res, 14.0, 14.0)


def test_os_pontos_da_curva_fora_de_uma_faixa():
    """O gás passa dos 200 m/s da Tabela 4-1 no fim da curva; e a areia da BASE, mesmo acima de 500 ppmV, não conta: a curva
    mostra a areia aceitável, e é a concentração dela que se confere (D-2026-12-22-2)."""
    gas = Caso(**{**BASE.para_dict(), "v_ls": 0.0, "v_gs": 120.0})
    curva = ga.curva_velocidade(_calcula(gas), 30.0, 240.0, 22)
    assert [p.v for p in curva if p.fora_de_faixa] == [210.0, 220.0, 230.0, 240.0]
    cheia = Caso(**{**BASE.para_dict(), "unidade_areia": "ppmv", "carga_areia": 900.0})
    res = _calcula(cheia)
    assert [a.params["param"] for a in res.avisos if a.chave == "aviso.fora_tabela_4_1"] == ["ppmv"]
    assert not any(p.fora_de_faixa for p in ga.curva_velocidade(res, 7.0, 28.0, 4))


@pytest.mark.parametrize("mudancas,chave", [
    ({"e_adm_mm": 0.0}, "erro.nao_positivo"), ({"vida_anos": -1.0}, "erro.nao_positivo"),
    ({"capacidade": "por_ano", "volume_ano_m3": 0.0}, "erro.nao_positivo"),
    ({"capacidade": "por_acumulo", "volume_acumulo_m3": 1.0, "intervalo_anos": 0.0}, "erro.nao_positivo"),
    ({"capacidade": "toda"}, "erro.analise.opcao"), ({"risco_sem": "enorme"}, "erro.analise.opcao"),
    ({"salvaguardas": ["reza"]}, "erro.analise.opcao"), ({"salvaguardas": "pig"}, "erro.analise.opcao"),
    ({"salvaguardas": ["pig", "pig"]}, "erro.analise.opcao_repetida"),
    ({"rho_agua": "1000"}, "erro.nao_finito"), ({"novo": 1}, "erro.caso_chave_desconhecida"),
])
def test_entradas_recusadas(mudancas, chave):
    with pytest.raises(ErroEntrada) as erro:
        ga.validar({**ENTRADAS, **mudancas})
    assert erro.value.chave == chave


def test_a_sonda_nao_serve_de_base():
    with pytest.raises(ErroEntrada) as erro:
        _calcula(Caso(componente="sonda"))
    assert erro.value.chave == "erro.gestao.base_componente"
