"""Os idiomas (pt, en, es): o MESMO conjunto de chaves nas três línguas, os MESMOS campos de formatação em cada
chave, e NENHUMA chave usada pelo código sem texto — as literais (varridas pela AST em core/, gui/ e idiomas/) e as
dinâmicas (prefixo + as chaves das tabelas do domínio, e cada intermediário que os modelos anotam). Os avisos e
erros do domínio levam os parâmetros que o texto pede, nas três línguas."""
from __future__ import annotations

import ast
import json
import re
from pathlib import Path

import pytest

import idiomas
from core.cfd import alvo as cfd_alvo
from core.cfd import caso_choke, cena_campos, cena_recuo, desenho_campos, desenho_equacao, instantes_corte, linha_centro, numero_equacao
from core.cfd.choke import superficies
from core.cfd.tracado import SENTIDOS
from core.cfd.variaveis import catalogo_cfd, exemplos
from core.dnv import (
    agentes,
    areia,
    choke_diagnostico,
    fator_geometria,
    gestao_areia,
    materiais,
    salvaguardas,
)
from core.dnv.caso import COMPONENTES, DUCTILIDADES, MODOS_FLUIDO, Caso
from core.dnv.executor import calcular
from core.dnv.limites import TABELA_4_1
from core.equacoes.catalogo import FUNCOES, REGIOES
from core.geometria import camera3d
from core.geometria import riser as riser_geo
from core.geometria import secao_flexivel
from core.geometria.camadas import dados as dados_camada
from core.geometria.camadas import numeros as numeros_camada
from execucao import gerar_malha, recuar, simular
from gui.desenhos.vista_instantes import DO_TEMPO
from gui.desenhos.vista_modelo import DESENHOS_CFD, DESENHOS_COMPONENTE, DESENHOS_RISER, DESENHOS_ROTA, DO_CAMPO
from gui.desenhos.vista_recuo import CORTES, DO_RECUO
from gui.dialogs import cfd_choke, equacoes
from gui.dialogs.erosao import DIGITADOS, DO_ENSAIO
from gui.graficos import equacao_cfd
from gui.graficos.painel import TIPOS as TIPOS_GRAFICO
from gui.tipos import linhas_choke, linhas_malha
from gui.vista3d import navegador
from gui.vista3d.comandos import DO_MODELO
from gui.widgets import campos_erosao
from gui.widgets.formatacao import SAIDAS, UNIDADES_TRADUZIDAS
from tests import malha_casos

RAIZ = Path(__file__).resolve().parents[2]
PREFIXOS = ("ui", "aviso", "erro", "res", "inter", "param", "unidade", "material", "agente", "componente",
            "arranjo", "modo", "des", "des3d", "camada")
PADRAO_CHAVE = re.compile(r"^(%s)\.[a-z0-9_]+(\.[a-z0-9_]+)*$" % "|".join(PREFIXOS))
ACERVO = RAIZ / "tests" / "baselines" / "fixture" / "casos_dnv.json"
PASTAS = (RAIZ / "core", RAIZ / "execucao", RAIZ / "gui")


def _literais() -> dict[str, str]:
    """Cada string literal com a forma de chave, em core/, execucao/ e gui/."""
    achadas: dict[str, str] = {}
    for pasta in PASTAS:
        for arquivo in sorted(pasta.rglob("*.py")):
            for no in ast.walk(ast.parse(arquivo.read_text(encoding="utf-8"))):
                if isinstance(no, ast.Constant) and isinstance(no.value, str) and PADRAO_CHAVE.match(no.value):
                    achadas.setdefault(no.value, arquivo.relative_to(RAIZ).as_posix())
    return achadas


def _resultados_de_todos():
    casos = [Caso(componente=c, modo_fluido=m, m_l=10.0, m_g=2.0, t_fita_mm=1.0)
             for c in COMPONENTES for m in MODOS_FLUIDO]
    casos.append(Caso(material=materiais.USUARIO, mat_rho_t=7800.0, mat_k=2.0e-9, mat_n=2.6))
    dados = json.loads(ACERVO.read_text(encoding="utf-8"))
    casos += [Caso.de_dict(c["caso"]) for c in dados["validacao"] + dados["canonicos"]]
    return [calcular(c) for c in casos]


def _erros_das_equacoes() -> set[str]:
    """As chaves dos erros das equações do usuário (core/equacoes/erros.py): o que cada ErroEquacao do código diz, e os que ele compõe."""
    fins = {f"{chave}_{qual}" for chave in ("nome", "funcao") for qual in ("parecido", "desconhecido")} | {f"ausente_{f}" for f in catalogo_cfd.FALTAS}
    compostos = {"_parecido", "_desconhecido", "ausente_"}
    for arquivo in sorted((RAIZ / "core").rglob("*.py")):
        for no in ast.walk(ast.parse(arquivo.read_text(encoding="utf-8"))):
            if isinstance(no, ast.Call) and isinstance(no.func, ast.Name) and no.func.id == "ErroEquacao":
                fins |= {c.value for c in ast.walk(no.args[0]) if isinstance(c, ast.Constant) and len(c.value) > 1} - compostos
    return {f"erro.equacao.{fim}" for fim in fins}


def _dinamicas() -> set[str]:
    chaves = {f"componente.{c}" for c in COMPONENTES} | {f"modo.{m}" for m in MODOS_FLUIDO}
    chaves |= {f"material.{m}" for m in (*materiais.CHAVES, materiais.USUARIO)}
    chaves |= {f"agente.{a}" for a in agentes.CHAVES} | {f"ui.ero.ductilidade.{d}" for d in DUCTILIDADES}
    chaves |= {f"ui.ero.mat_fonte.{f}" for f in (DIGITADOS, DO_ENSAIO)}
    chaves |= {f"arranjo.{a}" for a in fator_geometria.CHAVES} | {f"unidade.{u}" for u in areia.CHAVES}
    chaves |= {f"param.{p}" for p in TABELA_4_1} | {f"res.{s}" for s, _ in SAIDAS}
    chaves |= set(UNIDADES_TRADUZIDAS.values()) | {c.rotulo for c in campos_erosao.CAMPOS.values()}
    chaves |= set(campos_erosao.ROTULO_D.values())
    # o riser: as camadas da seção, as origens do perfil e os desenhos; os desenhos da rota (chaves pelo prefixo)
    chaves |= {f"camada.{c}" for c in riser_geo.CAMADAS} | {f"ui.riser.fonte.{f}" for f in riser_geo.FONTES}
    chaves |= {f"ui.riser.familia.{f.lower()}" for f in secao_flexivel.FAMILIAS}
    chaves |= {f"ui.des.riser.{d}" for d in DESENHOS_RISER} | {f"ui.des.rota.{d}" for d in DESENHOS_ROTA}
    # os dados das camadas: as formas, os campos, as opções, os botões das partes e as contas
    chaves |= {"param.camada_forma"} | {f"ui.camada.{meio}.{f}" for f in dados_camada.FORMAS for meio in ("forma", "nota")}
    chaves |= {f"ui.camada.conta.{c}" for c in numeros_camada.CHAVES}
    for classe, campos in dados_camada.CAMPOS.items():
        chaves |= {f"param.{dados_camada.param(classe, c.chave)}" for c in campos} | {f"ui.camada.opcao.{o}" for c in campos for o in c.opcoes}
    for classe, (nome, _parte) in dados_camada.PARTES.items():
        chaves |= {f"param.{dados_camada.param(classe, nome)}"} | {f"ui.camada.{botao}.{nome}" for botao in ("adicionar", "inserir", "remover")}
    chaves |= {f"ui.graf.tipo.{g}" for g in TIPOS_GRAFICO}
    # a gestão de areia e o diagnóstico de choke: as opções, as salvaguardas, as causas e as origens
    chaves |= {f"ui.ges.capacidade.{c}" for c in gestao_areia.CAPACIDADES}
    chaves |= {f"ui.ges.limite.{x}" for x in (gestao_areia.EROSAO, gestao_areia.CAPACIDADE, "nenhum")}
    chaves |= {f"ui.ges.risco.{r}" for r in salvaguardas.OPCOES_RISCO}
    chaves |= {f"ui.ges.salvaguarda.{s}" for s in salvaguardas.SALVAGUARDAS}
    chaves |= {f"ui.dgc.sintoma.{s}" for s in choke_diagnostico.SINTOMAS}
    chaves |= {f"ui.dgc.causa.{c.chave}" for c in choke_diagnostico.CAUSAS}
    chaves |= {f"ui.dgc.origem.{o}" for c in choke_diagnostico.CAUSAS for o in c.origens}
    # a preparação do CFD: os motivos, as paredes, as peças, os sentidos e os desenhos
    chaves |= {f"ui.cfd.motivo.{m}" for m in (cfd_alvo.MAIOR_PERDA, cfd_alvo.PERDA, cfd_alvo.MENOR_RAIO, cfd_alvo.RAIO,
                                             cfd_alvo.ISOLADO)}
    chaves |= {f"ui.cfd.parede.{p}" for p in cfd_alvo.PAREDES.values()} | {f"ui.cfd.sentido.{s}" for s in SENTIDOS}
    chaves |= {f"ui.cfd.peca.{p}" for p in linha_centro.TIPOS} | {f"ui.des.cfd.{d}" for d in DESENHOS_CFD}
    # a malha do CFD: os passos da geração e o nome de cada medida dela
    chaves |= {f"ui.cfd.passo.{p}" for p in (*gerar_malha.PASSOS, *simular.PASSOS, *recuar.PASSOS)} | set(linhas_malha.nomes_da_prevista(lambda chave: chave))
    # o escoamento do CFD: o título de cada desenho e os extremos de cada campo
    chaves |= {f"ui.des.titulo_cfd.{d}" for d in (*DO_CAMPO, *DO_TEMPO, *DO_RECUO)}
    chaves |= {chave + fim for chave in (*(chave for chave, _unidade in (*desenho_campos.NOMES.values(), *cena_campos.NOMES.values())),
                                         *instantes_corte.NOMES.values(), desenho_equacao.CHAVE, cena_recuo.PROFUNDIDADE)
               for fim in ("_minima", "_maxima")}
    chaves |= {f"des.nota.cfd_{corte}" for corte in CORTES.values()}                   # as dos cortes da parede gasta
    # o choke do CFD: as medidas dele, as que podem faltar e as partes da parede
    chaves |= {f"ui.cfd.choke.{campo}" for campo in linhas_choke.CAMPOS} | {f"ui.cfd.choke.parte.{p}" for p in superficies.PARTES}
    chaves |= {f"ui.cfd.choke.{caixa}.{grupo}" for grupo, _campos in cfd_choke.GRUPOS for caixa in ("grupo", "nota")}
    chaves |= {f"param.choke_{campo}" for campo in (*caso_choke.CasoChoke(n_fileiras=2).faltam, "alfa_saida")}
    chaves |= {f"ui.des.componente.{d}" for d in DESENHOS_COMPONENTE}
    # a vista 3D: as vistas padrão, os comandos e os costumes do mouse
    comandos = (*camera3d.VISTAS, navegador.INICIAL, navegador.VISTA_ANTERIOR, navegador.VISTA_SEGUINTE, navegador.AJUSTAR, DO_MODELO)
    chaves |= {f"ui.v3d.{meio}{c}" for c in comandos for meio in ("", "dica.")} | {f"ui.v3d.esquema.{e}" for e in navegador.ESQUEMAS}
    # as equações do usuário: os erros, e o que a janela diz de cada variável, função e região
    chaves |= _erros_das_equacoes() | {f"des.eq.var.{v}" for v in catalogo_cfd.do_caso(malha_casos.isolado("curva"))}
    chaves |= {f"des.eq.fn.{f}" for f in FUNCOES} | {f"des.eq.regiao.{r}" for r in REGIOES}
    # e os desenhos e os gráficos delas, os assuntos da lista da janela e os exemplos
    chaves |= {f"{comeco}.{d}" for d in desenho_equacao.DESENHOS for comeco in ("ui.des.cfd.equacao", "ui.des.titulo_cfd.equacao", "ui.eq.onde")}
    chaves |= {f"ui.eq.onde.{curva.value}" for curva in numero_equacao.CURVAS} | {f"ui.graf.tipo.{g}" for g in equacao_cfd.GRAFICOS}
    chaves |= {f"ui.eq.grupo.{g}" for g in (*catalogo_cfd.GRUPOS, equacoes.FUNCOES_, equacoes.REGIOES_)} | {f"ui.eq.exemplo.{e}" for e in exemplos.EXEMPLOS}
    for res in _resultados_de_todos():
        chaves |= {f"inter.{nome}" for nome in res.intermediarios}
    return chaves


def test_mesmas_chaves_e_mesmos_campos():
    base = idiomas.TEXTOS[idiomas.PADRAO]
    print(f"{len(base)} chaves em {idiomas.PADRAO}; línguas {idiomas.LINGUAS}")
    assert len(base) > 200
    for lingua in idiomas.LINGUAS:
        tabela = idiomas.TEXTOS[lingua]
        assert set(tabela) == set(base), (lingua, sorted(set(tabela) ^ set(base)))
        diferentes = [k for k in base if idiomas.campos(tabela[k]) != idiomas.campos(base[k])]
        assert diferentes == [], (lingua, diferentes)
        vazios = [k for k, v in tabela.items() if not v.strip()]
        assert vazios == [], (lingua, vazios)


def test_chave_repetida_entre_modulos_e_recusada():
    """Os textos de cada língua moram em mais de um módulo (idiomas/pt.py, idiomas/pt_analises.py): a mesma chave em
    dois deles não passa em silêncio, com um texto por cima do outro."""
    assert idiomas.juntar_tabelas({"a": "1"}, {"b": "2"}) == {"a": "1", "b": "2"}
    with pytest.raises(ValueError, match="ui.x"):
        idiomas.juntar_tabelas({"ui.x": "1", "ui.y": "2"}, {"ui.x": "3"})


@pytest.mark.parametrize("modulo", [idiomas.pt_analises, idiomas.pt_cfd, idiomas.pt_malha, idiomas.pt_escoamento, idiomas.pt_sonda,
                                    idiomas.pt_choke, idiomas.pt_componente_3d, idiomas.pt_vista3d, idiomas.pt_equacoes, idiomas.pt_recuo,
                                    idiomas.pt_camadas],
                         ids=["analises", "cfd", "malha", "escoamento", "sonda", "choke", "componente_3d", "vista3d", "equacoes", "recuo", "camadas"])
def test_toda_chave_das_analises_e_usada(modulo):
    """Nenhum texto sobrando nestes módulos de idiomas/: toda chave deles está no código ou nas tabelas do domínio (uma chave sem uso é um texto
    que ninguém confere)."""
    usadas = set(_literais()) | _dinamicas()
    sobrando = sorted(set(modulo.TEXTOS) - usadas)
    print(f"{len(modulo.TEXTOS)} chaves de {modulo.__name__}")
    assert sobrando == []


def test_toda_chave_usada_tem_texto():
    literais = _literais()
    usadas = set(literais) | _dinamicas()
    print(f"{len(literais)} chaves literais no código · {len(usadas)} usadas ao todo")
    assert len(literais) > 80, "a varredura achou poucas chaves — não prova nada"
    faltando = sorted(k for k in usadas if k not in idiomas.TEXTOS[idiomas.PADRAO])
    assert faltando == [], [(k, literais.get(k, "dinâmica")) for k in faltando]


def _chamadas_do_dominio() -> list[tuple[str, set[str], str]]:
    """(chave, parâmetros passados, onde) de cada ErroEntrada(...), ErroExecucao(...) e Aviso(...) do código — pela AST."""
    saida = []
    for arquivo in (a for pasta in PASTAS for a in sorted(pasta.rglob("*.py"))):
        for no in ast.walk(ast.parse(arquivo.read_text(encoding="utf-8"))):
            if not (isinstance(no, ast.Call) and isinstance(no.func, ast.Name)
                    and no.func.id in ("ErroEntrada", "ErroExecucao", "Aviso") and no.args
                    and isinstance(no.args[0], ast.Constant) and isinstance(no.args[0].value, str)):
                continue
            if no.func.id != "Aviso":
                params = {k.arg for k in no.keywords if k.arg}
            elif len(no.args) > 1 and isinstance(no.args[1], ast.Dict):
                params = {k.value for k in no.args[1].keys if isinstance(k, ast.Constant)}
            else:
                params = set()
            saida.append((no.args[0].value, params, f"{arquivo.relative_to(RAIZ).as_posix()}:{no.lineno}"))
    return saida


def test_avisos_e_erros_levam_os_parametros_do_texto():
    chamadas = _chamadas_do_dominio()
    print(f"{len(chamadas)} chamadas de ErroEntrada/ErroExecucao/Aviso no código")
    assert len(chamadas) > 30
    problemas = []
    for chave, params, onde in chamadas:
        for lingua in idiomas.LINGUAS:
            texto = idiomas.TEXTOS[lingua].get(chave)
            if texto is None:
                problemas.append(f"{onde}: {chave} sem texto em {lingua}")
            elif not idiomas.campos(texto) <= params:
                problemas.append(f"{onde}: {chave} ({lingua}) pede {sorted(idiomas.campos(texto) - params)}")
    assert problemas == [], "\n".join(problemas)


def test_avisos_reais_traduzidos_nas_tres_linguas():
    avisos = [a for res in _resultados_de_todos() for a in res.avisos]
    assert avisos, "nenhum aviso nos casos — a régua não provaria nada"
    for lingua in idiomas.LINGUAS:
        t = idiomas.Tradutor(lingua)
        for a in avisos:
            texto = t(a.chave, **a.params)
            assert "⟦" not in texto and "{" not in texto, (lingua, a, texto)


def test_nenhum_numero_arredondado_nos_textos():
    """AVISOS-ARREDONDAM (fechada pela D-2026-12-18-5): nenhum texto formata número com casas ou dígitos
    significativos (:g, :.4g, :.6g…) — o número de um aviso ou erro aparece em repr, como nas tabelas. Prova nos
    avisos reais: cada parâmetro float do texto aparece em repr, nas três línguas."""
    import string

    com_formato = [(lingua, chave) for lingua, tabela in idiomas.TEXTOS.items() for chave, texto in tabela.items()
                   for _, nome, formato, _ in string.Formatter().parse(texto) if nome and formato]
    assert com_formato == []
    conferidos = 0
    for res in _resultados_de_todos():
        for aviso in res.avisos:
            for lingua in idiomas.LINGUAS:
                texto = idiomas.traduzir(aviso.chave, lingua, **aviso.params)
                usados = idiomas.campos(idiomas.TEXTOS[lingua][aviso.chave])
                for nome, valor in aviso.params.items():
                    if nome in usados and isinstance(valor, float):
                        assert repr(valor) in texto, (lingua, aviso.chave, nome, valor, texto)
                        conferidos += 1
    print(f"{conferidos} números de avisos reais conferidos em repr")
    assert conferidos > 0, "nenhum número conferido — a régua não provaria nada"


@pytest.mark.parametrize("lingua", idiomas.LINGUAS)
def test_o_que_um_texto_cita_da_tela_existe(lingua):
    """Uma página, uma marca ou um botão entre aspas num texto está na tela, na mesma língua, com as mesmas palavras."""
    textos = idiomas.TEXTOS[lingua]
    na_tela = {texto.rstrip(":… ") for texto in textos.values()}
    citados = [(chave, nome) for chave, texto in textos.items() for nome in re.findall(r'"([^"]+)"', texto) if "{" not in nome]
    assert len(citados) >= 10
    assert [c for c in citados if c[1].rstrip(":… ") not in na_tela] == []


def test_chave_ausente_aparece_e_lingua_invalida_cai_no_padrao():
    assert idiomas.traduzir("ui.nao_existe", "pt") == "⟦ui.nao_existe⟧"
    assert idiomas.Tradutor("xx").lingua == idiomas.PADRAO == "en"
    assert idiomas.traduzir("material.aco_carbono", "pt") != idiomas.traduzir("material.aco_carbono", "en")
    # o parâmetro que é chave traduz-se sozinho
    texto = idiomas.traduzir("aviso.modelo_so_aco", "es", material="pead")
    assert idiomas.TEXTOS["es"]["material.pead"] in texto
