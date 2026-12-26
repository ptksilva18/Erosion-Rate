"""AS CORES DE UM CAMPO DO CFD PELA TELA (regra 3): o botão em cima do desenho e o menu da janela, na janela principal real, com o solver imitado. O que se
confere é o que está desenhado: as cores da cena 2D, a cena 3D que a vista recebeu, os números da faixa, as notas, o projeto gravado."""
from __future__ import annotations

import json

import numpy as np
import pytest
from PyQt6.QtWidgets import QDialog

from core import parametros_campos
from core.cfd import desenho_campos, resultado_escoamento
from core.geometria.exibicao import AZUL_VERMELHO, CINZA, VIRIDIS, Exibicao
from core.geometria.faixa import Faixa, FaixaPedida
from core.geometria.primitivas import EscalaCores, Mapa
from gui.desenhos import cena as cena_qt
from gui.desenhos import cores_campo
from gui.desenhos.comandos_cores import CHAVE_N, CHAVE_PALETA, CHAVE_SUAVE, POR_CELULA, SUAVE, ComandosDeCores
from gui.desenhos.mapa_cores import CorDoMapa, LinhasDoMapa
from gui.vista3d import vista3d as v3
from idiomas import LINGUAS, Tradutor
from tests.solver_imitado import imitar
from tests.unit.test_janela_cfd_escoamento import CONVERGE, _desenhar, _pasta, _simulada
from tests.unit.test_janela_cfd_escoamento import principal as _principal
from tests.unit.test_janela_cfd_malha import _esperado

principal = _principal


@pytest.fixture
def simulada(principal, qapp, monkeypatch, tmp_path):
    imitar(monkeypatch)
    analise = _simulada(principal, qapp, tmp_path)
    return principal, analise


def _cores(vista) -> set[str]:
    return {i.brush().color().name() for i in vista.cena.items() if isinstance(i, CorDoMapa)}


def _mapa(vista) -> Mapa:
    return next(p for p in vista.desenho.pecas if isinstance(p, Mapa))


def _numeros(vista) -> list[str]:
    return [i.text() for i in sorted((i for i in vista.cena.items() if isinstance(i, cena_qt.NumeroDaFaixa)), key=lambda i: i.x())]


def test_o_botao_so_com_um_campo(simulada, qapp):
    j, analise = simulada
    cores = j.vista_modelo.cores_campo
    for desenho, tem in (("corte", False), ("campo_velocidade", True), ("malha_corte", False), ("campo_tensao", True), ("vista3d", False),
                         ("campo_pressao", True)):
        _desenhar(j, qapp, desenho)
        assert cores.botao.isHidden() is not tem and cores.faixa.isEnabled() is cores.logaritmica.isEnabled() is tem, desenho
        assert not cores.automatica.isEnabled()
    j.selecionar(analise.depende_de[0])
    qapp.processEvents()
    assert cores.botao.isHidden() and not cores.faixa.isEnabled()


@pytest.mark.parametrize("lingua", LINGUAS)
def test_o_botao_do_tamanho_dos_outros(simulada, qapp, lingua):
    """Os botões por cima do desenho, no desenho 2D e no 3D: a mesma peça do Qt, a mesma altura, a mesma largura e a mesma linha, sem cortar o texto."""
    j, _analise = simulada
    j.definir_idioma(lingua)
    vista = j.vista_modelo
    for desenho in ("campo_pressao", "campo_tensao"):
        _desenhar(j, qapp, desenho)
        qapp.processEvents()
        a_vista = [b for b in vista.botoes if b.isVisibleTo(vista)]
        assert a_vista == [b for b in vista.botoes if desenho == "campo_pressao" or b is not vista.botao_restaurar]
        assert len({(type(b), b.width(), b.height(), b.y()) for b in a_vista}) == 1, [(b.text(), b.geometry()) for b in a_vista]
        assert all(b.width() >= b.sizeHint().width() for b in a_vista)


def test_suave_e_por_celula(simulada, qapp):
    """No começo as cores são suaves; uma por célula é o valor dela. Trocar não muda o zoom, o arranjo nem o resto do desenho."""
    j, analise = simulada
    vista, r = j.vista_modelo, _esperado()
    campos = resultado_escoamento.ler(_pasta(j, analise), r.malha, CONVERGE, r.fluido.rho)
    _desenhar(j, qapp, "campo_pressao")
    esperado = next(p for p in desenho_campos.desenhar_corte(r, campos, desenho_campos.PRESSAO).pecas if isinstance(p, Mapa))
    assert _mapa(vista).suave is not None and np.array_equal(_mapa(vista).valores, esperado.valores)
    vista.vista.scale(2.0, 2.0)
    zoom, centro = vista.vista.transform(), vista.vista.mapToScene(vista.vista.viewport().rect().center())
    vista.cores_campo.modos[POR_CELULA].trigger()
    mapa, tabela = _mapa(vista), cores_campo.de(Exibicao())
    assert mapa.suave is None and _cores(vista) == {tabela.cor(n).name() for n in set(tabela.niveis(esperado.valores, mapa.faixa).tolist())}
    assert vista.vista.transform() == zoom and vista.vista.mapToScene(vista.vista.viewport().rect().center()) == centro
    assert vista.t("des.nota.cfd_por_celula") in vista.notas.text() and vista.t("des.nota.cfd_suave") not in vista.notas.text()
    # em 3D, a mesma escolha: a vista recebe a superfície suave ou uma cor por face
    _desenhar(j, qapp, "campo_tensao")
    assert vista.cena3d.superficie is None and not any(len(g.arestas) for g in vista.cena3d.grades)
    vista.cores_campo.linhas.trigger()
    assert any(len(g.arestas) for g in vista.cena3d.grades)
    vista.cores_campo.modos[SUAVE].trigger()
    assert vista.cena3d.superficie is not None
    _desenhar(j, qapp, "campo_pressao")
    assert any(isinstance(i, LinhasDoMapa) for i in vista.cena.items())
    vista.cores_campo.linhas.trigger()
    assert not any(isinstance(i, LinhasDoMapa) for i in vista.cena.items())


def test_a_paleta_e_o_numero_de_cores(simulada, qapp):
    j, _analise = simulada
    vista, cores = j.vista_modelo, j.vista_modelo.cores_campo
    _desenhar(j, qapp, "campo_pressao")
    # do azul ao vermelho, e só dez cores quando se pedem dez
    cores.numeros[10].trigger()
    dez = _cores(vista)
    assert dez == {c for c in (cores_campo.Cores(AZUL_VERMELHO, 10).cor(n).name() for n in range(10))}
    assert {"#0000ff", "#ff0000"} <= dez
    cores.paletas[CINZA].trigger()
    assert all(c[1:3] == c[3:5] == c[5:7] for c in _cores(vista)) and len(_cores(vista)) == 10
    # a preferência é de todos os desenhos, e volta com o programa
    _desenhar(j, qapp, "campo_velocidade")
    assert all(c[1:3] == c[3:5] == c[5:7] for c in _cores(vista))
    assert (j.configuracoes.value(CHAVE_PALETA), str(j.configuracoes.value(CHAVE_N))) == (CINZA, "10")
    outros = ComandosDeCores(j.t, j)
    outros.ler(j.configuracoes)
    assert outros.exibicao() == cores.exibicao() == Exibicao(paleta=CINZA, n_cores=10)


def test_um_valor_gravado_que_nao_e_nenhum(janela_principal):
    c = ComandosDeCores(Tradutor("pt"), janela_principal)
    configuracoes = janela_principal.configuracoes
    configuracoes.setValue(CHAVE_PALETA, "arco_iris")
    configuracoes.setValue(CHAVE_N, "7")
    configuracoes.setValue(CHAVE_SUAVE, "talvez")
    c.ler(configuracoes)
    assert c.exibicao() == Exibicao()
    c.paletas[VIRIDIS].setChecked(True)
    c.gravar(configuracoes)
    d = ComandosDeCores(Tradutor("pt"), janela_principal)
    d.ler(configuracoes)
    assert d.exibicao().paleta == VIRIDIS


def test_a_faixa_e_do_desenho_e_vai_no_projeto(simulada, qapp):
    """A faixa pedida para um desenho vale só para ele, guarda-se com a análise e volta ao abrir o projeto; nenhuma conta muda."""
    j, analise = simulada
    vista, cores = j.vista_modelo, j.vista_modelo.cores_campo
    _desenhar(j, qapp, "campo_pressao")
    do_desenho, calculo = _mapa(vista).faixa, j.calculo_valido(analise)
    menor, maior = _mapa(vista).extremos()
    cores.faixa.trigger()
    janela = vista.janela_faixa
    assert janela.isVisible() and not janela.marcas["minimo"].isChecked() and not janela.caixas["minimo"].isEnabled()
    meio = (menor + maior) / 2.0
    janela.marcas["maximo"].setChecked(True)
    janela.caixas["maximo"].setValue(meio)
    janela.accept()
    assert janela.result() == QDialog.DialogCode.Accepted
    pedido = analise.campos[parametros_campos.FAIXAS]["campo_pressao"]["maximo"]
    assert pedido == pytest.approx(meio, rel=1e-9) and _mapa(vista).faixa == Faixa(do_desenho.minimo, pedido)
    assert _numeros(vista)[-1] == j.t.numero(pedido) and vista.t("des.nota.cfd_faixa_pedida") in vista.notas.text()
    # a legenda diz o maior do desenho, e não o da faixa
    assert _mapa(vista).extremos() == (menor, maior) and cores.automatica.isEnabled() and j.alterado()
    _desenhar(j, qapp, "campo_velocidade")
    assert vista.t("des.nota.cfd_faixa_pedida") not in vista.notas.text() and not cores.automatica.isEnabled()
    assert j.calculo_valido(analise) is calculo
    # o arquivo
    assert j.salvar_projeto()
    gravado = json.loads(j.caminho.read_text(encoding="utf-8"))
    do_arquivo = next(a for a in gravado["analises"] if a["id"] == analise.id)
    assert do_arquivo["campos"] == {"faixas": {"campo_pressao": {"maximo": pedido}}}
    assert not any("campos" in a for a in gravado["analises"] if a["id"] != analise.id)
    j.abrir_arquivo(j.caminho)
    qapp.processEvents()
    outra = j.analise(analise.id)
    j.selecionar(outra.id)
    j.recalcular_analise()
    _desenhar(j, qapp, "campo_pressao")
    assert _mapa(vista).faixa.maximo == pedido
    cores.automatica.trigger()
    assert outra.campos == {} and _mapa(vista).faixa == do_desenho


def test_a_escala_logaritmica(simulada, qapp):
    """A pressão deste desenho passa pelo zero: a escala começa no menor valor acima dele. A velocidade de zero na parede leva a primeira cor."""
    j, analise = simulada
    vista, cores = j.vista_modelo, j.vista_modelo.cores_campo
    _desenhar(j, qapp, "campo_tensao")
    cores.logaritmica.trigger()
    escala = vista.cena3d.escala
    assert escala.faixa.logaritmica and escala.faixa.minimo == escala.extremos[0] > 0.0 and vista.t("des.nota.cfd_log") in vista.notas.text()
    assert analise.campos == {"faixas": {"campo_tensao": {"logaritmica": True}}}
    _desenhar(j, qapp, "campo_velocidade")
    assert not cores.logaritmica.isChecked()
    cores.logaritmica.trigger()
    mapa = _mapa(vista)
    assert mapa.faixa.logaritmica and mapa.extremos()[0] == 0.0 < mapa.faixa.minimo == mapa.suave.valores[mapa.suave.valores > 0.0].min()
    # uma faixa com o mínimo negativo não serve: a janela diz por quê, e desistir deixa tudo como estava
    cores.logaritmica.trigger()
    vista._por_faixa(FaixaPedida(minimo=-1.0))
    assert _mapa(vista).faixa.minimo == -1.0
    cores.logaritmica.trigger()
    janela = vista.janela_faixa
    assert janela.isVisible() and janela.recusa() == j.t("ui.cores.janela.logaritmica_positiva")
    janela.reject()
    assert not cores.logaritmica.isChecked() and not _mapa(vista).faixa.logaritmica
    janela = None
    cores.faixa.trigger()
    janela = vista.janela_faixa
    janela.marcas["maximo"].setChecked(True)
    janela.caixas["maximo"].setValue(-2.0)
    assert janela.recusa() == j.t("ui.cores.janela.ordem")
    janela.reject()


@pytest.mark.parametrize("lingua", LINGUAS)
def test_os_textos(simulada, qapp, lingua):
    j, _analise = simulada
    j.definir_idioma(lingua)
    qapp.processEvents()
    _desenhar(j, qapp, "campo_pressao")
    vista, t = j.vista_modelo, Tradutor(lingua, j.t.casas)
    cores = vista.cores_campo
    assert cores.botao.text() == t("ui.cores.botao") and cores.botao.toolTip() == t("ui.cores.dica")
    do_botao = [a.text() for a in cores.botao.menu().actions() if not a.isSeparator()]
    da_janela = next(a.menu() for a in j.menu_exibir.actions() if a.menu() is not None and a.text() == t("ui.cores.menu"))
    assert do_botao == [a.text() for a in da_janela.actions() if not a.isSeparator()] and "⟦" not in "".join(do_botao)
    assert t("ui.cores.suave") in do_botao and t("ui.cores.faixa") in do_botao
    cores.faixa.trigger()
    janela = vista.janela_faixa
    menor, maior = _mapa(vista).extremos()
    textos = [r.text() for r in janela.findChildren(type(vista.notas))]
    assert t("ui.cores.janela.minimo_do_desenho", valor=menor) in textos and t("ui.cores.janela.maximo_do_desenho", valor=maior) in textos
    janela.reject()


def test_as_ferramentas_da_vista_3d(simulada, qapp):
    """A escala da placa em cima da vista 3D é a da cena, com as cores escolhidas."""
    j, _analise = simulada
    vista = j.vista_modelo
    _desenhar(j, qapp, "campo_tensao")
    vista.cores_campo.paletas[VIRIDIS].trigger()
    d = v3.dados(vista.cena3d, {}, j.t, vista.cores_campo.exibicao())
    nome, marcas = d.faixa
    assert nome == f"{j.t('des.leg.cfd.tensao')} [Pa]" and [f for f, _n in marcas] == [0.0, 0.25, 0.5, 0.75, 1.0]
    assert marcas[0][1] == j.t.numero(vista.cena3d.escala.extremos[0]) and marcas[-1][1] == j.t.numero(vista.cena3d.escala.extremos[1])


def test_a_faixa_no_papel(simulada, qapp):
    j, _analise = simulada
    _desenhar(j, qapp, "campo_pressao")
    escala = next(p for p in j.vista_modelo.desenho.pecas if isinstance(p, EscalaCores))
    assert escala.faixa == _mapa(j.vista_modelo).faixa
