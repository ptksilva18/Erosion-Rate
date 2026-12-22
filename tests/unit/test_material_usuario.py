"""O MATERIAL DO USUÁRIO na conta de erosão (core/dnv/material_alvo.py, D-2026-12-21-7): os números do material no Caso
dão, ao bit, a conta da biblioteca com os mesmos números, em todo componente; a conta refeita AQUI à mão com um material
que a biblioteca não tem; o que falta ou não é maior que zero é recusado com o nome; os avisos do ângulo e da velocidade
fora do ensaio; o caso que se grava como antes quando o material é da biblioteca; e a cadeia ensaio → erosão → as
análises que usam a erosão de base. Tolerância relativa 1e-12."""
from __future__ import annotations

import copy
import dataclasses
import math

import pytest

from core import analises as an
from core.dnv import ensaio_ajuste, executor, gestao_areia, material_alvo, materiais
from core.dnv.angulo import f_ductil, f_fragil
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import CAMPOS_MATERIAL, COMPONENTES, Caso
from core.dnv.materiais import Grupo

REL = 1e-12
ANO = 3600.0 * 24.0 * 365.0
SEM_MATERIAL = {"tubo_reto", "solda_jusante"}
PONTOS = [{"u_p": 20.0, "e": 5.1e-06}, {"u_p": 50.0, "e": 5.4e-05}, {"u_p": 200.0, "e": 0.0019}]
ENSAIO = {"pontos": PONTOS, "material": "duplex"}
USUARIO = dict(material="usuario", mat_rho_t=6100.0, mat_k=3.7e-9, mat_n=2.31, mat_ductilidade="fragil")
GESTAO = {"e_adm_mm": 1.5, "vida_anos": 20.0, "capacidade": "nao_informada", "volume_ano_m3": 1.0,
          "volume_acumulo_m3": 3.0, "intervalo_anos": 0.5, "rho_saturada": 2000.0, "rho_agua": 1000.0,
          "risco_sem": "alto", "risco_com": "medio", "salvaguardas": ["monitor_areia"]}


def _numeros(res) -> list:
    """As saídas e os intermediários, menos os dois que só o material do usuário anota."""
    return [res.e_lm_mm_ton, res.e_ly_mm_ano, res.e_mm] + [
        (nome, i.valor) for nome, i in res.intermediarios.items() if nome not in ("n", "rho_t")]


def _chaves(res) -> list[str]:
    return [a.chave for a in res.avisos]


# ---- a conta -----------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("componente", COMPONENTES)
def test_com_os_numeros_da_biblioteca_e_a_conta_da_biblioteca_ao_bit(componente):
    comparados = 0
    for alvo in materiais.TABELA_3_2:
        base = Caso(componente=componente, material=alvo.chave, t_fita_mm=1.0, massa_total_ton=3.0)
        usuario = dataclasses.replace(base, material="usuario", mat_rho_t=alvo.rho_t, mat_k=alvo.k, mat_n=alvo.n,
                                      mat_ductilidade=alvo.ductilidade.value)
        da_biblioteca, do_usuario = executor.calcular(base), executor.calcular(usuario)
        if componente in SEM_MATERIAL:   # o modelo não lê o material: o resultado não mostra número nenhum dele
            assert not {"K", "n", "rho_t"} & set(do_usuario.intermediarios)
            assert _numeros(do_usuario) == [x for x in _numeros(da_biblioteca) if not isinstance(x, tuple) or x[0] != "K"]
            comparados += len(_numeros(do_usuario))
            continue
        assert _numeros(do_usuario) == _numeros(da_biblioteca), (componente, alvo.chave)
        assert do_usuario.intermediarios["n"].valor == alvo.n
        assert do_usuario.intermediarios["rho_t"].valor == alvo.rho_t
        assert "n" not in da_biblioteca.intermediarios and "rho_t" not in da_biblioteca.intermediarios
        comparados += len(_numeros(do_usuario))
    print(f"{componente}: {comparados} números iguais ao bit em {len(materiais.TABELA_3_2)} materiais")
    assert comparados > 20 * 10


def test_a_conta_refeita_a_mao_com_um_material_que_a_biblioteca_nao_tem():
    """A face da solda (Eq. 4.23 a 4.26) com ρ_t, K, n e a curva frágil (Eq. 3.4) do usuário."""
    caso = Caso(componente="solda_face", d=0.2, v_ls=3.0, v_gs=9.0, rho_l=800.0, rho_g=100.0, d_p_um=200.0,
                alfa_solda=50.0, unidade_areia="ton_ano", carga_areia=4.0, **USUARIO)
    res = executor.calcular(caso)
    alfa = 50.0 * math.pi / 180.0
    f = 2.0 * alfa / math.pi                                                              # 3.4
    rho_m = (800.0 * 3.0 + 100.0 * 9.0) / 12.0                                            # 4.9
    c2 = min(1.0, 1.0e6 * 200.0e-6 / (30.0 * math.sqrt(rho_m)))                           # 4.25
    a_pipe = math.pi * 0.2 ** 2 / 4.0
    e_lm = 3.7e-9 * f * 12.0 ** 2.31 * math.sin(alfa) / (6100.0 * a_pipe) * c2 * 1.0e6    # 4.26, por tonelada
    print(f"E_L,m {res.e_lm_mm_ton!r} · à mão {e_lm!r} mm/ton")
    assert math.isclose(res.e_lm_mm_ton, e_lm, rel_tol=REL)
    assert math.isclose(res.e_ly_mm_ano, e_lm * 4.0, rel_tol=REL)                         # 4 ton/ano
    assert res.intermediarios["K"].valor == 3.7e-9


def test_a_biblioteca_nao_mudou():
    assert materiais.USUARIO not in materiais.CHAVES and len(materiais.TABELA_3_2) == 20
    with pytest.raises(ErroEntrada) as erro:
        materiais.material(materiais.USUARIO)
    assert erro.value.chave == "erro.material_desconhecido"


# ---- o que se recusa ---------------------------------------------------------------------------------------------
@pytest.mark.parametrize("campo,nome", [("mat_rho_t", "ρ_t [kg/m³]"), ("mat_k", "K [(m/s)^−n]"), ("mat_n", "n [-]")])
@pytest.mark.parametrize("valor,chave", [(None, "erro.material.falta"), (0.0, "erro.nao_positivo"),
                                         (-1.0, "erro.nao_positivo"), (math.nan, "erro.nao_finito"),
                                         ("2.6", "erro.nao_finito")])
def test_o_numero_que_falta_ou_nao_serve_e_recusado_com_o_nome(campo, nome, valor, chave):
    with pytest.raises(ErroEntrada) as erro:
        executor.calcular(Caso(**{**USUARIO, campo: valor}))
    assert (erro.value.chave, erro.value.params["nome"]) == (chave, nome)


@pytest.mark.parametrize("componente", sorted(SEM_MATERIAL))
def test_o_que_falta_no_material_nao_para_a_conta_que_nao_o_usa(componente):
    """O tubo reto e a solda a jusante não leem o material, e a janela esconde os números dele: sem eles, sem ensaio e com
    um ensaio que falhou, a conta é a mesma. A rota em cima dela, que tem uma curva, é que os pede."""
    vazio = Caso(componente=componente, material="usuario")
    assert executor.calcular(vazio).e_ly_mm_ano == executor.calcular(Caso(componente=componente)).e_ly_mm_ano
    p, ensaio, erosao = _cadeia(dataclasses.replace(CASO_ENSAIO, componente=componente))
    certo = p.calcular(erosao)
    assert certo.erro is None and certo.objeto.mat_k == p.calculos[ensaio.id].resultado.k   # completo para a rota
    ensaio.entradas = {"pontos": PONTOS[:1], "material": "duplex"}
    assert p.calcular(erosao).resultado.e_ly_mm_ano == certo.resultado.e_ly_mm_ano
    erosao.depende_de, ensaio.entradas = [], ENSAIO
    sem = p.calcular(erosao)
    assert sem.resultado.e_ly_mm_ano == certo.resultado.e_ly_mm_ano and sem.objeto.mat_k is None
    nos = [{"x": x, "y": y, "z": 0.0, "componente": c, "r": r}
           for x, y, c, r in ((0.0, 0.0, "", None), (5.0, 0.0, "curva", 3.0), (5.0, 5.0, "", None))]
    rota = an.nova(an.TIPO_ROTA, {"linha": "producao", "nos": nos})
    gestao = an.nova(an.TIPO_GESTAO, {**GESTAO, "e_adm_mm": 0.4})
    rota.depende_de, gestao.depende_de = [erosao.id], [erosao.id]
    p.analises += [rota, gestao]
    erro = p.calcular(rota).erro
    assert (erro.chave, erro.params["erro"].chave) == ("erro.rota.item_no", "erro.material.ensaio_nao_calculado")
    assert "aviso.gestao.e_adm_pequena" in _chaves(p.calcular(gestao))   # sem os números, a gestão de um tubo reto sai


@pytest.mark.parametrize("campo,valor", [("mat_ductilidade", "elastico"), ("mat_ductilidade", None),
                                         ("mat_do_ensaio", 1), ("mat_do_ensaio", "sim")])
def test_a_leitura_recusa_a_opcao_desconhecida(campo, valor):
    with pytest.raises(ErroEntrada) as erro:
        Caso.de_dict({**USUARIO, campo: valor})
    assert (erro.value.chave, erro.value.params["campo"]) == ("erro.analise.opcao", campo)


def test_o_agente_que_nao_e_quartzo():
    """Os cavacos metálicos usam o K do material, com um aviso (a secção 5 só os trata como quartzo sobre aço); os outros só
    têm K para aço, e o programa não sabe se o material do usuário é um aço."""
    cavaco = executor.calcular(Caso(agente="cavaco_metalico", rho_p=7800.0, **USUARIO))
    assert cavaco.intermediarios["K"].valor == 3.7e-9 and "aviso.agente_so_aco_usuario" in _chaves(cavaco)
    for agente in ("calcita", "barita", "propante_inteiro", "propante_triturado"):
        with pytest.raises(ErroEntrada) as erro:
            executor.calcular(Caso(agente=agente, **USUARIO))
        assert erro.value.chave == "erro.agente_sem_dado_para_material"
        assert erro.value.params == {"agente": agente, "material": "usuario"}


# ---- os avisos ---------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("componente", COMPONENTES)
def test_o_aviso_do_angulo_onde_o_material_conta(componente):
    """Cada curva com o aviso dela, e um só; nenhum com a biblioteca nem onde o material não é lido (D-2026-12-22-1: o
    frágil saía sem aviso)."""
    def do_angulo(**alvo) -> list[str]:
        return [c for c in _chaves(executor.calcular(Caso(componente=componente, **alvo)))
                if c.startswith("aviso.material.angulo")]
    le = componente not in SEM_MATERIAL
    assert do_angulo(**{**USUARIO, "mat_ductilidade": "ductil"}) == (["aviso.material.angulo"] if le else [])
    assert do_angulo(**USUARIO) == (["aviso.material.angulo_fragil"] if le else [])
    assert do_angulo() == do_angulo(material="wc_cs10") == []


def test_o_numero_do_aviso_do_angulo():
    """«40 % mais baixo», «perto de 35°»: os dois números que os textos dizem, pela Eq. 3.3; e «um terço», «90°», pela
    Eq. 3.4."""
    assert math.isclose(f_fragil(math.radians(30.0)), 1.0 / 3.0, rel_tol=REL) and f_fragil(math.pi / 2.0) == 1.0
    graus = [i / 100.0 for i in range(9001)]
    pico = max(graus, key=lambda g: f_ductil(math.radians(g)))
    razao = f_ductil(math.pi / 2.0) / f_ductil(math.radians(pico))
    print(f"F máximo {f_ductil(math.radians(pico))!r} a {pico}° · F(90°)/F máximo {razao!r}")
    assert abs(pico - 35.0) < 1.0 and round(100.0 * (1.0 - razao)) == 40


def test_a_solda_pergunta_se_o_material_e_um_aco():
    """O modelo da face é de aço: com o material do usuário o programa não afirma que ele está fora da base."""
    usuario = _chaves(executor.calcular(Caso(componente="solda_face", **USUARIO)))
    pead = _chaves(executor.calcular(Caso(componente="solda_face", material="pead")))
    aco = _chaves(executor.calcular(Caso(componente="solda_face")))
    assert "aviso.modelo_so_aco_usuario" in usuario and "aviso.modelo_so_aco" not in usuario
    assert "aviso.modelo_so_aco" in pead and "aviso.modelo_so_aco_usuario" not in pead
    assert not {"aviso.modelo_so_aco", "aviso.modelo_so_aco_usuario"} & set(aco)


@pytest.mark.parametrize("alvo,sai", [({"material": "aco_carbono"}, True), ({"material": "pead"}, False), (USUARIO, False),
                                      ({**USUARIO, "mat_ductilidade": "ductil"}, True)])
def test_a_menor_sobre_espessura_do_aco_na_gestao(alvo, sai):
    """O aviso da menor sobre-espessura (tubulação de aço) sai também com um material dúctil do usuário."""
    res = gestao_areia.calcular(gestao_areia.validar({**GESTAO, "e_adm_mm": 0.2}), Caso(**alvo))
    assert ("aviso.gestao.e_adm_pequena" in _chaves(res)) is sai


# ---- o arquivo ---------------------------------------------------------------------------------------------------
def test_o_caso_da_biblioteca_grava_se_como_antes():
    """Sem material do usuário, nenhum campo novo no arquivo: uma versão anterior do programa ainda lê o projeto."""
    assert not set(CAMPOS_MATERIAL) & set(Caso().para_dict())
    assert set(Caso().para_dict()) | set(CAMPOS_MATERIAL) == {f.name for f in dataclasses.fields(Caso)}


@pytest.mark.parametrize("campos", [USUARIO, {**USUARIO, "mat_ductilidade": "ductil"},
                                    {"material": "usuario", "mat_rho_t": 6100.0, "mat_do_ensaio": True},
                                    {"material": "usuario"}])
def test_o_material_do_usuario_vai_e_volta(campos):
    caso = Caso(**campos)
    assert Caso.de_dict(caso.para_dict()) == caso


# ---- a cadeia: o ensaio, a erosão e as que a usam ----------------------------------------------------------------
class _Projeto:
    """As análises e os cálculos de uma sessão, como a janela principal os guarda."""

    def __init__(self, *analises: an.Analise) -> None:
        self.analises = list(analises)
        self.calculos: dict[str, an.Calculo] = {}
        self.versao = 0

    @property
    def por_id(self) -> dict[str, an.Analise]:
        return {a.id: a for a in self.analises}

    def calcular(self, analise: an.Analise) -> an.Calculo:
        for ident in an.acima_para_calcular(analise, self.calculos, self.por_id) + [analise.id]:
            self.versao += 1
            self.calculos[ident] = an.calcular(self.por_id[ident], self.versao, self.calculos, self.por_id)
        return self.calculos[analise.id]

    def estado(self, analise: an.Analise) -> str:
        return an.estado(analise, self.calculos, self.por_id)


def _cadeia(caso: Caso, ensaio: dict = ENSAIO) -> tuple[_Projeto, an.Analise, an.Analise]:
    do_ensaio = an.nova(an.TIPO_ENSAIO, ensaio)
    erosao = an.nova(an.TIPO_EROSAO, caso.para_dict())
    erosao.depende_de = [do_ensaio.id]
    return _Projeto(do_ensaio, erosao), do_ensaio, erosao


CASO_ENSAIO = Caso(material="usuario", mat_rho_t=7750.0, mat_do_ensaio=True, v_ls=5.0, v_gs=25.0, carga_areia=2.0)


def test_a_erosao_usa_o_k_e_o_n_do_ensaio():
    p, ensaio, erosao = _cadeia(CASO_ENSAIO)
    calculo = p.calcular(erosao)
    k, n = p.calculos[ensaio.id].resultado.k, p.calculos[ensaio.id].resultado.n
    direto = executor.calcular(dataclasses.replace(CASO_ENSAIO, mat_do_ensaio=False, mat_k=k, mat_n=n))
    print(f"K {k!r} · n {n!r} · E_L,y {calculo.resultado.e_ly_mm_ano!r} mm/ano")
    assert calculo.erro is None and calculo.resultado.e_ly_mm_ano == direto.e_ly_mm_ano > 0.0
    assert (calculo.resultado.intermediarios["K"].valor, calculo.resultado.intermediarios["n"].valor) == (k, n)
    # o que está guardado não ganha os números do ensaio; o objeto do cálculo, sim
    assert calculo.entradas == erosao.entradas and "mat_k" not in erosao.entradas
    assert (calculo.objeto.mat_k, calculo.objeto.mat_n) == (k, n)
    assert (calculo.objeto.mat_u_min, calculo.objeto.mat_u_max) == (20.0, 200.0)


def test_o_ensaio_que_muda_desatualiza_a_erosao_e_recalcula_antes_dela():
    p, ensaio, erosao = _cadeia(CASO_ENSAIO)
    antes = p.calcular(erosao).resultado.e_ly_mm_ano
    assert p.estado(erosao) == an.CALCULADA
    ensaio.entradas = copy.deepcopy(ENSAIO)
    for ponto in ensaio.entradas["pontos"]:
        ponto["e"] *= 2.0
    assert p.estado(erosao) == an.DESATUALIZADA
    assert an.acima_para_calcular(erosao, p.calculos, p.por_id) == [ensaio.id]
    depois = p.calcular(erosao).resultado.e_ly_mm_ano
    assert p.estado(erosao) == an.CALCULADA and math.isclose(depois, 2.0 * antes, rel_tol=REL)


def test_a_cadeia_que_nao_serve_e_recusada_com_o_motivo():
    p, ensaio, erosao = _cadeia(CASO_ENSAIO)
    outro = an.nova(an.TIPO_EROSAO, Caso().para_dict())
    p.analises.append(outro)
    motivos = {}
    for nome, depende in (("nenhuma", []), ("duas", [ensaio.id, outro.id]), ("tipo", [outro.id])):
        erosao.depende_de = depende
        motivos[nome] = p.calcular(erosao).erro.chave
    erosao.depende_de = [ensaio.id]
    ensaio.entradas = {"pontos": PONTOS[:1], "material": "duplex"}   # um ponto só: o ensaio não se ajusta
    motivos["falhou"] = p.calcular(erosao).erro.chave
    print(motivos)
    assert motivos == {"nenhuma": "erro.material.sem_ensaio", "duas": "erro.material.um_ensaio",
                       "tipo": "erro.material.ensaio_tipo", "falhou": "erro.material.ensaio_nao_calculado"}
    # sem a cadeia, o executor também recusa o caso incompleto: o K e o n nunca saem de lugar nenhum
    with pytest.raises(ErroEntrada) as erro:
        executor.calcular(CASO_ENSAIO)
    assert erro.value.chave == "erro.material.ensaio_nao_calculado"


def test_o_ensaio_com_n_negativo_nao_entra_na_conta():
    caindo = {"pontos": [{"u_p": 20.0, "e": 5.0e-05}, {"u_p": 50.0, "e": 4.0e-05}, {"u_p": 200.0, "e": 3.0e-05}],
              "material": "duplex"}
    p, ensaio, erosao = _cadeia(CASO_ENSAIO, caindo)
    calculo = p.calcular(erosao)
    assert p.estado(ensaio) == an.CALCULADA and p.calculos[ensaio.id].resultado.n < 0.0
    assert (calculo.erro.chave, calculo.erro.params["nome"]) == ("erro.nao_positivo", "n [-]")


@pytest.mark.parametrize("v_gs,fora", [(7.0, True), (15.0, False), (25.0, False), (195.0, False), (196.0, True)])
def test_a_velocidade_fora_do_ensaio(v_gs, fora):
    """U_p = V_ls + V_gs na curva, com V_ls = 5 m/s; o ensaio vai de 20 a 200 m/s, com as pontas dentro."""
    p, _, erosao = _cadeia(dataclasses.replace(CASO_ENSAIO, v_gs=v_gs))
    avisos = [a for a in p.calcular(erosao).avisos if a.chave == "aviso.material.fora_do_ensaio"]
    assert [a.params for a in avisos] == ([{"u_p": 5.0 + v_gs, "inicio": 20.0, "fim": 200.0}] if fora else [])


def test_os_avisos_do_ensaio_vao_a_erosao():
    dois = {"pontos": PONTOS[1:], "material": "duplex"}
    p, _, erosao = _cadeia(CASO_ENSAIO, dois)
    assert "aviso.ensaio.poucas_velocidades" in _chaves(p.calcular(erosao))
    p, _, erosao = _cadeia(dataclasses.replace(CASO_ENSAIO, componente="tubo_reto"), dois)
    assert not {c for c in _chaves(p.calcular(erosao)) if c.startswith(("aviso.ensaio", "aviso.material"))}


def test_as_analises_de_baixo_usam_o_material_do_ensaio():
    """A rota, a gestão e a areia pela sonda recebem o caso como ele foi CALCULADO, com o K e o n do ensaio; na redução
    da rota, a velocidade de impacto é a de jusante, e o aviso da faixa sai com ela."""
    p, ensaio, erosao = _cadeia(dataclasses.replace(CASO_ENSAIO, d=0.1, d2=0.03))
    nos = [{"x": x, "y": 0.0, "z": 0.0, "componente": c, "r": None}
           for x, c in ((0.0, ""), (5.0, "sonda"), (10.0, "reducao"))]
    rota = an.nova(an.TIPO_ROTA, {"linha": "producao", "nos": nos})
    gestao = an.nova(an.TIPO_GESTAO, GESTAO)
    rota.depende_de, gestao.depende_de = [erosao.id], [erosao.id]
    p.analises += [rota, gestao]
    da_rota, da_gestao = p.calcular(rota), p.calcular(gestao)
    k = p.calculos[ensaio.id].resultado.k
    reducao = next(i for i in da_rota.resultado.itens if i.item.componente == "reducao").resultado
    assert reducao.intermediarios["K"].valor == da_gestao.resultado.base.intermediarios["K"].valor == k
    assert da_gestao.resultado.base.e_lm_mm_ton == p.calculos[erosao.id].resultado.e_lm_mm_ton
    fora = [a.params["u_p"] for a in da_rota.avisos if a.chave == "aviso.material.fora_do_ensaio"]
    assert len(fora) == 1 and math.isclose(fora[0], 30.0 * (0.1 / 0.03) ** 2, rel_tol=REL)   # 333 m/s > 200 m/s
    # a sonda: com F(α) = 1, a perda refeita com o K e o n do ensaio
    p, ensaio, erosao = _cadeia(dataclasses.replace(CASO_ENSAIO, componente="sonda", f_conservador=True))
    sonda = an.nova(an.TIPO_SONDA_INVERSA, {"e_medida_mm_ano": 0.8})
    sonda.depende_de = [erosao.id]
    p.analises.append(sonda)
    calculo = p.calcular(sonda)
    assert calculo.resultado.caso_base.mat_k == p.calculos[ensaio.id].resultado.k
    assert math.isclose(calculo.resultado.fechado.e_ly_mm_ano, 0.8, rel_tol=1e-9)
    assert {"aviso.sonda_inversa.f_conservador", "aviso.material.angulo"} <= set(_chaves(calculo.resultado))


def test_o_caso_para_ver():
    """O desenho e os gráficos de uma análise ainda não calculada: com o ensaio calculado, o K e o n dele; sem, o caso
    incompleto, que a conta recusa com o motivo."""
    p, ensaio, erosao = _cadeia(CASO_ENSAIO)
    assert an.caso_para_ver(erosao, p.calculos, p.por_id) == CASO_ENSAIO
    p.calcular(ensaio)
    completo = an.caso_para_ver(erosao, p.calculos, p.por_id)
    assert completo == material_alvo.com_ensaio(CASO_ENSAIO, p.calculos[ensaio.id].resultado)
    assert material_alvo.do_caso(completo).grupo is Grupo.USUARIO
    p.calcular(erosao)
    assert an.caso_para_ver(erosao, p.calculos, p.por_id) == completo


def test_o_ensaio_ajusta_na_mesma_unidade_da_conta():
    """Um ensaio sintético da Eq. 3.1 com o K e o n do aço devolve os dois, e a erosão com eles é a do aço."""
    sintetico = {"pontos": [{"u_p": u, "e": 2.0e-9 * u ** 2.6} for u in (20.0, 50.0, 200.0)], "material": "aco_carbono"}
    r = ensaio_ajuste.calcular(ensaio_ajuste.validar(sintetico))
    assert math.isclose(r.k, 2.0e-9, rel_tol=1e-9) and math.isclose(r.n, 2.6, rel_tol=REL)
    p, _, erosao = _cadeia(dataclasses.replace(CASO_ENSAIO, mat_rho_t=7800.0), sintetico)
    aco = executor.calcular(dataclasses.replace(CASO_ENSAIO, material="aco_carbono"))
    assert math.isclose(p.calcular(erosao).resultado.e_ly_mm_ano, aco.e_ly_mm_ano, rel_tol=1e-9)
    assert math.isclose(aco.intermediarios["m_p"].valor, 2.0 * 1000.0 / ANO, rel_tol=REL)
