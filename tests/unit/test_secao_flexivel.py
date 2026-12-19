"""A SEÇÃO do duto flexível pela especificação (D-2026-12-19-6, core/geometria/secao_flexivel.py): as famílias, a
pilha típica de cada uma e a conferência da pilha, refeitas À MÃO — as tabelas abaixo são escritas aqui, das páginas
renderizadas da cópia do dono (Tabela 1, Tabela 2, 4.3.4, Figura 6 b), e não importadas do módulo. Também: a família
nas entradas do riser (opcional, a ida e volta no arquivo sem mudar o arquivo de antes), os tipos novos de camada, os
avisos no fim da conta do riser nos dois caminhos sem mudar número nenhum, e os textos nas três línguas."""
from __future__ import annotations

import pytest

from core import analises as an
from core.dnv import riser as rd
from core.dnv.avisos import Aviso, ErroEntrada
from core.dnv.caso import Caso
from core.geometria import riser as rg
from core.geometria import secao_flexivel as sf
from core.geometria.riser import Camada
from core.projeto import Projeto, carregar, salvar
from idiomas import LINGUAS, Tradutor

BASE = Caso(componente="flexivel", d=0.15, mbr=3.0, v_ls=3.0, v_gs=8.0, carga_areia=2.0, t_fita_mm=1.0)

# os tipos de camada, na ordem da Tabela 1 (mais a «outer layer» da Tabela 2, linha 9)
TIPOS = ("carcaca", "barreira_pressao", "armadura_pressao", "anticolapso", "capa_intermediaria", "fita_antidesgaste",
         "armadura_tracao", "antiflambagem", "isolamento", "capa_externa", "camada_externa")
# Tabela 2, linhas 1 a 6, na ordem da Figura 6 b), duas armaduras de tração (nota 3)
PILHA_II = ("carcaca", "barreira_pressao", "armadura_tracao", "armadura_tracao", "capa_externa")
PILHA_III = ("carcaca", "barreira_pressao", "armadura_pressao", "armadura_tracao", "armadura_tracao", "capa_externa")
# (A dentro, B fora, modo): o docstring do módulo, com a fonte de cada uma
REGRAS = (
    ("barreira_pressao", "armadura_pressao", "todas"),
    ("barreira_pressao", "anticolapso", "todas"),
    ("barreira_pressao", "capa_intermediaria", "todas"),
    ("barreira_pressao", "armadura_tracao", "todas"),
    ("armadura_pressao", "armadura_tracao", "todas"),
    ("armadura_tracao", "antiflambagem", "todas"),
    ("armadura_tracao", "isolamento", "todas"),
    ("armadura_tracao", "capa_externa", "todas"),
    ("anticolapso", "capa_externa", "ultima"),
    ("capa_intermediaria", "capa_externa", "ultima"),
    ("antiflambagem", "capa_externa", "ultima"),
    ("isolamento", "capa_externa", "ultima"),
    ("capa_externa", "camada_externa", "todas"),
)


def pilha(*tipos: str) -> tuple[Camada, ...]:
    return tuple(Camada(tipo, 5.0) for tipo in tipos)


def test_tipos_familias_e_pilhas_tipicas():
    assert rg.CAMADAS == TIPOS
    assert sf.FAMILIAS == ("II", "III")
    assert sf.pilha_tipica("II") == PILHA_II and sf.pilha_tipica("III") == PILHA_III
    with pytest.raises(KeyError):
        sf.pilha_tipica("I")   # furo liso, sem carcaça: fora desta conta
    assert [(r.dentro, r.fora, r.modo) for r in sf.REGRAS_ORDEM] == list(REGRAS)
    assert set(sf.AVISO_FALTA) == set(PILHA_III)
    usados = {r.dentro for r in sf.REGRAS_ORDEM} | {r.fora for r in sf.REGRAS_ORDEM} | set(sf.AVISO_FALTA)
    assert usados <= set(TIPOS)


def test_pilhas_tipicas_e_a_da_figura_passam():
    assert sf.conferir((), "III") == [] and sf.conferir((), None) == []   # sem camadas: a seção não foi descrita
    assert sf.conferir(pilha(*PILHA_II), "II") == []
    assert sf.conferir(pilha(*PILHA_III), "III") == []
    assert sf.conferir(pilha(*PILHA_III), None) == []
    # a Figura 6 b), com as duas armaduras de pressão (nota 2), as antidesgaste, a antiflambagem, mais o isolamento
    # e a camada externa de proteção (Tabela 2, linhas 7 e 9)
    figura = pilha("carcaca", "barreira_pressao", "armadura_pressao", "armadura_pressao", "fita_antidesgaste",
                   "armadura_tracao", "fita_antidesgaste", "armadura_tracao", "antiflambagem", "isolamento",
                   "capa_externa", "camada_externa")
    assert sf.conferir(figura, "III") == []
    # duas capas externas com o isolamento entre elas (Tabela 1: mais de uma capa externa)
    assert sf.conferir(pilha("carcaca", "barreira_pressao", "armadura_tracao", "armadura_tracao", "capa_externa",
                             "isolamento", "capa_externa"), "II") == []


def test_falta_um_tipo_da_familia():
    assert sf.conferir(pilha("carcaca", "barreira_pressao", "armadura_tracao", "armadura_tracao", "capa_externa"),
                       "III") == [Aviso("aviso.secao.falta.armadura_pressao", {"familia": "III"})]
    assert sf.conferir(pilha("carcaca"), "II") == [
        Aviso("aviso.secao.falta.barreira_pressao", {"familia": "II"}),
        Aviso("aviso.secao.falta.armadura_tracao", {"familia": "II"}),
        Aviso("aviso.secao.falta.capa_externa", {"familia": "II"})]
    # sem família, nada falta
    assert sf.conferir(pilha("carcaca"), None) == []


def test_armadura_de_pressao_na_familia_ii():
    camadas = pilha(*PILHA_III)
    assert sf.conferir(camadas, "II") == [Aviso("aviso.secao.pressao_na_ii", {"camada": 3})]
    assert sf.conferir(camadas, "III") == []


def test_armaduras_de_tracao_em_numero_impar():
    for n in (1, 3, 5):
        camadas = pilha("carcaca", "barreira_pressao", *(["armadura_tracao"] * n), "capa_externa")
        assert sf.conferir(camadas, None) == [Aviso("aviso.secao.tracao_impar", {"n": n})]
        assert sf.conferir(camadas, "II") == [Aviso("aviso.secao.tracao_impar", {"n": n})]
    for n in (0, 2, 4, 6):
        camadas = pilha("carcaca", "barreira_pressao", *(["armadura_tracao"] * n), "capa_externa")
        assert sf.conferir(camadas, None) == []


@pytest.mark.parametrize("dentro,fora,modo", REGRAS)
def test_cada_regra_de_ordem_invertida(dentro, fora, modo):
    """B dentro de A (a ordem trocada): um aviso da regra, com A = camada 2 e B = camada 1; na ordem certa, nenhum.
    A armadura de tração sozinha é ímpar: aquele aviso é de outra regra e sai fora daqui."""
    chave = next(r.chave for r in sf.REGRAS_ORDEM if (r.dentro, r.fora) == (dentro, fora))
    ordem = [a for a in sf.conferir(pilha(fora, dentro), None) if a.chave.startswith("aviso.secao.ordem.")]
    assert ordem == [Aviso(chave, {"dentro": 2, "fora": 1})]
    assert [a for a in sf.conferir(pilha(dentro, fora), None) if a.chave.startswith("aviso.secao.ordem.")] == []


def test_todas_e_ultima_dizem_o_par_que_quebra():
    # «todas»: a armadura de tração mais de fora (5) contra a capa externa mais de dentro (4)
    camadas = pilha("carcaca", "barreira_pressao", "armadura_tracao", "capa_externa", "armadura_tracao", "capa_externa")
    assert sf.conferir(camadas, "II") == [Aviso("aviso.secao.ordem.tracao_capa_externa", {"dentro": 5, "fora": 4})]
    # «última»: o isolamento mais de fora (7) contra a capa externa mais de fora (6)
    camadas = pilha("carcaca", "barreira_pressao", "armadura_tracao", "armadura_tracao", "capa_externa",
                    "capa_externa", "isolamento")
    assert sf.conferir(camadas, "II") == [Aviso("aviso.secao.ordem.isolamento_capa_externa", {"dentro": 7, "fora": 6})]


def test_ordem_dos_avisos_falta_ii_impar_ordem():
    camadas = pilha("carcaca", "armadura_tracao", "barreira_pressao", "armadura_pressao", "capa_externa")
    assert sf.conferir(camadas, "II") == [
        Aviso("aviso.secao.pressao_na_ii", {"camada": 4}),
        Aviso("aviso.secao.tracao_impar", {"n": 1}),
        Aviso("aviso.secao.ordem.barreira_tracao", {"dentro": 3, "fora": 2}),
        Aviso("aviso.secao.ordem.pressao_tracao", {"dentro": 4, "fora": 2})]


def test_textos_dos_avisos_nas_tres_linguas():
    exemplos = [Aviso(chave, {"familia": "III"}) for chave in sf.AVISO_FALTA.values()]
    exemplos += [Aviso(sf.AVISO_PRESSAO_NA_II, {"camada": 3}), Aviso(sf.AVISO_TRACAO_IMPAR, {"n": 3})]
    exemplos += [Aviso(r.chave, {"dentro": 2, "fora": 1}) for r in sf.REGRAS_ORDEM]
    for lingua in LINGUAS:
        t = Tradutor(lingua)
        for aviso in exemplos:
            texto = t(aviso.chave, **aviso.params)
            assert "⟦" not in texto and "{" not in texto, (lingua, aviso, texto)
        for tipo in TIPOS:
            assert "⟦" not in t("camada." + tipo)
        for familia in sf.FAMILIAS:
            assert t("ui.riser.familia." + familia.lower()).startswith(familia + " — ")
    en = Tradutor("en")
    assert [en("camada." + tipo) for tipo in TIPOS] == [
        "Carcass", "Internal pressure sheath", "Pressure armour", "Anticollapse sheath", "Intermediate sheath",
        "Antiwear layer", "Tensile armour", "Antibuckling layer", "Insulation", "Outer sheath", "Outer protective layer"]


# ---- a família nas entradas do riser --------------------------------------------------------------------------
PONTOS = [{"x": 0.0, "y": 0.0, "z": 0.0}, {"x": 1.0, "y": 0.0, "z": -10.0}, {"x": 5.0, "y": 0.0, "z": -20.0},
          {"x": 20.0, "y": 0.0, "z": -25.0}]


def entradas(**troca) -> dict:
    e = {"fonte": "pontos", "pontos": PONTOS, "h": None, "theta": None, "passo": None, "r_do_perfil": False,
         "camadas": [{"tipo": tipo, "espessura_mm": 5.0} for tipo in PILHA_III]}
    e.update(troca)
    return e


def test_familia_opcional_nas_entradas():
    sem = rg.validar(entradas())
    assert sem.familia is None and "familia" not in sem.para_dict() and sem.para_dict() == entradas()
    assert rg.validar(entradas(familia=None)).familia is None
    com = rg.validar(entradas(familia="III"))
    assert com.familia == "III" and com.para_dict() == entradas(familia="III")
    for errada in ("I", "iii", "IV", 2, True, ""):
        with pytest.raises(ErroEntrada) as e:
            rg.validar(entradas(familia=errada))
        assert e.value.chave == "erro.riser.familia" and e.value.params == {"chave": errada}
    with pytest.raises(ErroEntrada) as e:   # outra chave que falta continua recusada
        rg.validar({k: v for k, v in entradas().items() if k != "camadas"})
    assert e.value.chave == "erro.analise.campo_faltando" and e.value.params == {"campo": "camadas"}
    todos = entradas(camadas=[{"tipo": tipo, "espessura_mm": 1.5} for tipo in TIPOS])
    assert [c.tipo for c in rg.validar(todos).camadas] == list(TIPOS)


def test_familia_ida_e_volta_no_arquivo(tmp_path):
    base = an.nova(an.TIPO_EROSAO, BASE.para_dict())
    com = an.nova(an.TIPO_RISER, entradas(familia="II"))
    sem = an.nova(an.TIPO_RISER, entradas())
    com.depende_de = [base.id]
    sem.depende_de = [base.id]
    caminho = tmp_path / "familia.json"
    salvar(Projeto(nome="secao", analises=[base, com, sem]), caminho)
    lido = carregar(caminho)
    assert [a.entradas for a in lido.analises[1:]] == [entradas(familia="II"), entradas()]
    assert '"familia": "II"' in caminho.read_text(encoding="utf-8")
    assert caminho.read_text(encoding="utf-8").count('"familia"') == 1   # o riser sem família: a chave nem vai


@pytest.mark.parametrize("r_do_perfil", [False, True])
def test_avisos_no_fim_da_conta_sem_mudar_numero(r_do_perfil):
    trocada = [{"tipo": tipo, "espessura_mm": 5.0} for tipo in ("carcaca", "armadura_tracao", "barreira_pressao",
                                                                 "armadura_tracao", "capa_externa")]
    com = rd.calcular(rg.validar(entradas(r_do_perfil=r_do_perfil, familia="III", camadas=trocada)), BASE)
    sem = rd.calcular(rg.validar(entradas(r_do_perfil=r_do_perfil, camadas=[])), BASE)
    secao = [Aviso("aviso.secao.falta.armadura_pressao", {"familia": "III"}),
             Aviso("aviso.secao.ordem.barreira_tracao", {"dentro": 3, "fora": 2})]
    assert com.avisos == sem.avisos + secao
    assert com.base.como_dict() == sem.base.como_dict()
    assert [p.resultado.como_dict() for p in com.pontos] == [p.resultado.como_dict() for p in sem.pontos]
    assert (com.resultado.como_dict(), com.caso_governante) == (sem.resultado.como_dict(), sem.caso_governante)
