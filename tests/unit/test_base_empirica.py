"""A BASE DAS EQUAÇÕES SEM K (core/dnv/base_empirica.py, D-2026-12-22-1): a Eq. 4.21/4.22 (o tubo reto) e a Eq. 4.27 (o lado a
jusante da solda) são de um tubo de aço com areia de quartzo. Fora dessa base o número continua o mesmo, ao bit, e um aviso
diz de quê ele é e, com outro agente, para que lado erra. Também: o cavaco metálico, que a Tabela 5-2 só trata como quartzo
sobre aço; a densidade da partícula fora da Tabela 4-1, conferida em todo componente; os avisos numa rota; e os textos nas
três línguas. A tabela do que se espera está escrita AQUI, à mão, sem importar as listas do projeto."""
from __future__ import annotations

import dataclasses

import pytest

import idiomas
from core.dnv import executor, materiais, rota as rota_dnv
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import COMPONENTES, Caso
from core.geometria import rota as rota_geo

SEM_K = ("tubo_reto", "solda_jusante")
ACOS = ("aco_carbono", "duplex", "ss316", "liga_niquel")
DA_BASE = ("aviso.equacao_de_aco", "aviso.equacao_de_aco_usuario", "aviso.equacao_de_quartzo_baixa",
           "aviso.equacao_de_quartzo_alta")
# Tabela 5-2 sobre aço, contra o K = 2.0E-09 do quartzo (Tabela 3-2): o K, e o aviso que ele pede
AGENTES = {"quartzo": (None, None), "propante_inteiro": (2.0e-9, None), "cavaco_metalico": (None, None),
           "propante_triturado": (6.0e-9, "aviso.equacao_de_quartzo_baixa"),
           "calcita": (4.0e-11, "aviso.equacao_de_quartzo_alta"), "barita": (4.0e-11, "aviso.equacao_de_quartzo_alta")}
USUARIO = dict(material="usuario", mat_rho_t=1800.0, mat_k=3.0e-10, mat_n=3.6)


def _da_base(res) -> list[tuple]:
    return [(a.chave, a.params) for a in res.avisos if a.chave in DA_BASE]


@pytest.mark.parametrize("componente", SEM_K)
def test_um_material_que_nao_e_aco_nao_muda_o_numero_e_o_aviso_o_diz(componente):
    base = Caso(componente=componente, h_solda=0.003, massa_total_ton=3.0)
    do_aco = executor.calcular(base)
    assert _da_base(do_aco) == []
    vistos = 0
    for alvo in materiais.CHAVES:
        res = executor.calcular(dataclasses.replace(base, material=alvo))
        assert (res.e_lm_mm_ton, res.e_ly_mm_ano, res.e_mm) == (do_aco.e_lm_mm_ton, do_aco.e_ly_mm_ano, do_aco.e_mm)
        assert _da_base(res) == ([] if alvo in ACOS else [("aviso.equacao_de_aco", {"material": alvo})]), alvo
        vistos += 1
    usuario = executor.calcular(dataclasses.replace(base, **USUARIO))
    assert usuario.e_lm_mm_ton == do_aco.e_lm_mm_ton and _da_base(usuario) == [("aviso.equacao_de_aco_usuario", {})]
    print(f"{componente}: {vistos} materiais da biblioteca, {len(ACOS)} aços sem aviso")
    assert vistos == 20


@pytest.mark.parametrize("componente", SEM_K)
def test_um_agente_que_nao_erode_como_o_quartzo(componente):
    """O número é o do quartzo com qualquer agente; o aviso diz o K do agente e o do quartzo, e de que lado o número erra."""
    base = Caso(componente=componente, h_solda=0.003, rho_p=2650.0)
    do_quartzo = executor.calcular(base)
    for agente, (k, chave) in AGENTES.items():
        res = executor.calcular(dataclasses.replace(base, agente=agente))
        esperado = [] if chave is None else [(chave, {"agente": agente, "k": k, "k_quartzo": 2.0e-9})]
        print(f"{componente} {agente}: E_L,m {res.e_lm_mm_ton!r} · {_da_base(res)}")
        assert res.e_lm_mm_ton == do_quartzo.e_lm_mm_ton and _da_base(res) == esperado
    # com o material do usuário, os dois avisos
    dois = executor.calcular(dataclasses.replace(base, agente="propante_triturado", **USUARIO))
    assert [chave for chave, _ in _da_base(dois)] == ["aviso.equacao_de_aco_usuario", "aviso.equacao_de_quartzo_baixa"]


def test_onde_a_equacao_tem_k_o_agente_entra_na_conta():
    """Nos outros sete componentes o K do agente já está no número (3 vezes o do quartzo, no propante triturado): nenhum
    aviso da base."""
    vistos = []
    for componente in COMPONENTES:
        if componente in SEM_K:
            continue
        base = Caso(componente=componente, rho_p=2650.0, t_fita_mm=1.0)
        quartzo = executor.calcular(base)
        triturado = executor.calcular(dataclasses.replace(base, agente="propante_triturado"))
        assert abs(triturado.e_lm_mm_ton / quartzo.e_lm_mm_ton - 3.0) < 1e-12 and _da_base(triturado) == []
        assert _da_base(executor.calcular(dataclasses.replace(base, material="pead"))) == []
        vistos.append(componente)
    assert len(vistos) == 7


@pytest.mark.parametrize("componente", COMPONENTES)
def test_o_cavaco_metalico_so_sobre_aco(componente):
    """A Tabela 5-2 trata o cavaco como quartzo sobre AÇO: num aço a conta é a do quartzo (com a densidade dele), sobre
    outro material da biblioteca ela é recusada, e com o material do usuário um aviso pede a conferência."""
    base = Caso(componente=componente, rho_p=2650.0, t_fita_mm=1.0)
    recusados = 0
    for alvo in materiais.CHAVES:
        caso = dataclasses.replace(base, material=alvo)
        cavaco = dataclasses.replace(caso, agente="cavaco_metalico")
        if alvo in ACOS:
            assert executor.calcular(cavaco).e_lm_mm_ton == executor.calcular(caso).e_lm_mm_ton
            continue
        with pytest.raises(ErroEntrada) as erro:
            executor.calcular(cavaco)
        assert (erro.value.chave, erro.value.params) == ("erro.agente_sem_dado_para_material",
                                                         {"agente": "cavaco_metalico", "material": alvo})
        recusados += 1
    assert recusados == 16
    usuario = executor.calcular(dataclasses.replace(base, agente="cavaco_metalico", **USUARIO))
    pede = [a.params for a in usuario.avisos if a.chave == "aviso.agente_so_aco_usuario"]
    assert pede == ([] if componente in SEM_K else [{"agente": "cavaco_metalico"}])
    com_quartzo = executor.calcular(dataclasses.replace(base, **USUARIO))
    assert usuario.e_lm_mm_ton == com_quartzo.e_lm_mm_ton
    assert "aviso.agente_so_aco_usuario" not in [a.chave for a in com_quartzo.avisos]


@pytest.mark.parametrize("componente", COMPONENTES)
def test_a_densidade_da_particula_fora_da_faixa_em_todo_componente(componente):
    """Tabela 4-1: de 2000 a 3000 kg/m³. A barita (4400) e o cavaco (7800) saem dela: UM aviso, também na sonda e na face da
    solda, cujas equações não leem a densidade."""
    for agente, rho_p, valor in (("barita", None, 4400.0), ("cavaco_metalico", 7800.0, 7800.0)):
        res = executor.calcular(Caso(componente=componente, agente=agente, rho_p=rho_p, t_fita_mm=1.0))
        fora = [a.params["valor"] for a in res.avisos if a.params.get("param") == "rho_p"]
        assert fora == [valor], (componente, agente)
    assert not [a for a in executor.calcular(Caso(componente=componente, t_fita_mm=1.0)).avisos
                if a.params.get("param") == "rho_p"]


def test_numa_rota_o_aviso_dos_trechos_retos():
    """Uma linha de GRP: a curva usa o K dele, os trechos retos não. O aviso sai uma vez para a rota toda."""
    nos = [{"x": x, "y": y, "z": 0.0, "componente": c, "r": r}
           for x, y, c, r in ((0.0, 0.0, "", None), (5.0, 0.0, "curva", 3.0), (5.0, 5.0, "", None))]
    linha = rota_geo.validar({"linha": "producao", "nos": nos})
    res = rota_dnv.calcular(linha, Caso(material="grp_epoxi"))
    assert [i.item.componente for i in res.itens] == ["tubo_reto", "curva", "tubo_reto"]
    assert [a.params for a in res.avisos if a.chave == "aviso.equacao_de_aco"] == [{"material": "grp_epoxi"}]
    assert not [a for a in rota_dnv.calcular(linha, Caso()).avisos if a.chave in DA_BASE]


def test_os_textos_dizem_o_material_o_agente_e_os_dois_k():
    for lingua in idiomas.LINGUAS:
        material = idiomas.traduzir("aviso.equacao_de_aco", lingua, material="pead")
        assert idiomas.traduzir("material.pead", lingua) in material and "pead" not in material
        for chave, agente, k in (("aviso.equacao_de_quartzo_baixa", "propante_triturado", 6.0e-9),
                                 ("aviso.equacao_de_quartzo_alta", "calcita", 4.0e-11)):
            texto = idiomas.traduzir(chave, lingua, agente=agente, k=k, k_quartzo=2.0e-9)
            assert idiomas.traduzir("agente." + agente, lingua) in texto and repr(k) in texto and "2e-09" in texto
        cavaco = idiomas.traduzir("aviso.agente_so_aco_usuario", lingua, agente="cavaco_metalico")
        assert idiomas.traduzir("agente.cavaco_metalico", lingua) in cavaco
