"""O OK COM ENTRADAS QUE A ANÁLISE NÃO LÊ (a regra I de docs/ARQUITETURA.md; BUGS.md §29), nas janelas com tabela
digitada: a rota, o riser, o ensaio de material e o diagnóstico. A janela fica aberta, com o que o usuário digitou, a
célula recusada marcada e o motivo escrito acima dos botões; nada entra no projeto. Corrigida a célula, o OK fecha e
guarda. Antes, o OK da rota e do riser fechava a janela com uma célula que não era número: o digitado se perdia (a
análise nova nem nascia; a existente ficava com as entradas de antes) e o motivo ia só ao Messages. As caixas numéricas
têm a régua delas (test_caixa_numerica.py)."""
from __future__ import annotations

import pytest

from core import analises as an
from core.dnv.caso import Caso
from gui.dialogs.riser import SIMBOLOS
from gui.widgets.tabela_nos import COL_X
from idiomas import LINGUAS

FLEXIVEL = Caso(componente="flexivel", d=0.15, mbr=3.0, t_fita_mm=1.0)


def _base(j, qapp, caso: Caso) -> an.Analise:
    j.acao_erosao.trigger()
    qapp.processEvents()
    dialogo = j.dialogo_aberto
    dialogo.preencher(caso)
    dialogo.accept()
    qapp.processEvents()
    return j.analise(dialogo.id_analise)


def _recusado(j, qapp, dialogo, erro: str, **campos) -> None:
    """O gesto do OK: a janela aberta, o motivo à vista, dentro da janela, e o projeto como estava."""
    antes = [a.para_dict() for a in j.projeto.analises]
    dialogo.accept()
    qapp.processEvents()
    t = j.t
    assert dialogo.isVisible() and dialogo.motivo_recusa.isVisible()
    assert dialogo.motivo_recusa.text() == t("ui.log.nao_guardado", erro=t(erro, **campos))
    assert dialogo.rect().contains(dialogo.motivo_recusa.geometry())
    assert not dialogo.pagina_atual().horizontalScrollBar().maximum()
    assert [a.para_dict() for a in j.projeto.analises] == antes
    print(dialogo.motivo_recusa.text())


@pytest.mark.parametrize("lingua", LINGUAS)
def test_rota(janela_principal, qapp, lingua):
    j = janela_principal
    j.definir_idioma(lingua)
    _base(j, qapp, Caso())
    j.acao_rota.trigger()
    qapp.processEvents()
    dialogo = j.dialogo_aberto
    celula = dialogo.nos.tabela.item(1, COL_X)
    bom = celula.text()
    celula.setText("10,5")
    _recusado(j, qapp, dialogo, "erro.rota.celula", no=2, campo="x", texto="10,5")
    tabela = dialogo.nos.tabela
    assert (tabela.currentRow(), tabela.currentColumn(), celula.text()) == (1, COL_X, "10,5")
    celula.setText(bom)
    dialogo.accept()
    qapp.processEvents()
    assert not dialogo.isVisible() and not dialogo.motivo_recusa.text()
    analise = j.analise(dialogo.id_analise)
    assert analise.tipo == an.TIPO_ROTA and an.erro_das_entradas(analise) is None


def test_rota_que_nao_e_uma_linha(janela_principal, qapp):
    """Os números todos bons, mas a rota não é uma linha (dois nós no mesmo ponto): também não fecha."""
    j = janela_principal
    _base(j, qapp, Caso())
    j.acao_rota.trigger()
    qapp.processEvents()
    dialogo = j.dialogo_aberto
    nos = dialogo.ler()["nos"]
    dialogo.nos.definir([nos[0], {**nos[1], **{k: nos[0][k] for k in ("x", "y", "z")}}, *nos[2:]])
    dialogo.accept()
    qapp.processEvents()
    print(dialogo.motivo_recusa.text())
    assert dialogo.isVisible() and dialogo.motivo_recusa.isVisible()
    assert [a.tipo for a in j.projeto.analises] == [an.TIPO_EROSAO]


def test_riser(janela_principal, qapp):
    j = janela_principal
    _base(j, qapp, FLEXIVEL)
    j.acao_riser.trigger()
    qapp.processEvents()
    dialogo = j.dialogo_aberto
    dialogo.fonte.setCurrentIndex(dialogo.fonte.findData("catenaria"))
    for chave, texto in (("h", "1000.0"), ("theta", "10.0"), ("passo", "50 m")):
        dialogo.campos[chave].setText(texto)
    _recusado(j, qapp, dialogo, "erro.riser.campo_texto", campo=SIMBOLOS["passo"], texto="50 m")
    dialogo.campos["passo"].setText("50.0")
    dialogo.accept()
    qapp.processEvents()
    assert not dialogo.isVisible()
    riser = j.analise(dialogo.id_analise)
    assert (riser.entradas["h"], riser.entradas["passo"]) == (1000.0, 50.0)
    # o Edit de uma que já existe: o OK recusado não mexe nas entradas dela
    j.selecionar(riser.id)
    j.editar_analise()
    qapp.processEvents()
    dialogo = j.dialogo_aberto
    dialogo.campos["h"].setText("mil")
    _recusado(j, qapp, dialogo, "erro.riser.campo_texto", campo=SIMBOLOS["h"], texto="mil")
    dialogo.reject()
    assert riser.entradas["h"] == 1000.0


def test_ensaio(janela_principal, qapp):
    """Uma análise nova nasce com as velocidades e a perda em branco: sem as perdas, o OK diz qual falta."""
    j = janela_principal
    j.acoes_tipos[an.TIPO_ENSAIO].trigger()
    qapp.processEvents()
    dialogo = j.dialogo_aberto
    _recusado(j, qapp, dialogo, "erro.ensaio.celula", linha=1, campo="E", texto="")
    tabela = dialogo.pontos.tabela
    assert (tabela.currentRow(), tabela.currentColumn()) == (0, 1)
    for linha, perda in enumerate(("5.1e-06", "5.4e-05", "0.0019")):
        tabela.item(linha, 1).setText(perda)
    dialogo.accept()
    qapp.processEvents()
    assert not dialogo.isVisible()
    assert [p["e"] for p in j.analise(dialogo.id_analise).entradas["pontos"]] == [5.1e-06, 5.4e-05, 0.0019]


def test_o_calcular_recusado_vai_ao_messages(janela_principal, qapp):
    """O Calcular com a célula recusada diz o motivo na janela e no Messages, sem criar a análise."""
    j = janela_principal
    j.acoes_tipos[an.TIPO_ENSAIO].trigger()
    qapp.processEvents()
    dialogo = j.dialogo_aberto
    dialogo.botao_calcular.click()
    qapp.processEvents()
    motivo = j.t("erro.ensaio.celula", linha=1, campo="E", texto="")
    assert dialogo.situacao.text() == j.t("ui.ero.erro", erro=motivo)
    ultima = j.mensagens.mensagens[-1]
    assert ultima.gravidade == "erro" and motivo in ultima.texto and j.projeto.analises == []


def test_as_janelas_novas_abrem_com_entradas_que_valem(janela_principal, qapp):
    """A da sonda, a da gestão e a do diagnóstico, abertas e com OK sem mexer em nada, guardam entradas que a análise
    lê; o diagnóstico sem sintoma marcado fica guardado, e é a conta que pede o sintoma."""
    j = janela_principal
    _base(j, qapp, Caso(componente="sonda"))
    _base(j, qapp, Caso(componente="curva"))
    for tipo in (an.TIPO_SONDA_INVERSA, an.TIPO_GESTAO, an.TIPO_DIAGNOSTICO):
        j.acoes_tipos[tipo].trigger()
        qapp.processEvents()
        dialogo = j.dialogo_aberto
        dialogo.accept()
        qapp.processEvents()
        analise = j.analise(dialogo.id_analise)
        assert not dialogo.isVisible() and an.erro_das_entradas(analise) is None
        assert j.estado(analise) == an.NAO_CALCULADA
    j.recalcular_analise()
    qapp.processEvents()
    assert j.estado(analise) == an.ERRO_CALCULO
    assert j.t("erro.diagnostico.sem_sintoma") in j.mensagens.mensagens[-1].texto
