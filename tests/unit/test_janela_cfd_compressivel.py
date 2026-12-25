"""O FLUIDO QUE SE COMPRIME PELA TELA (regra 3): as entradas da página do escoamento que só ele usa, o que falta dito por extenso, e os números dele na aba
Results. O solver é o imitado (tests/solver_imitado.py)."""
from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from core.cfd import escrita_tempo, resultado_escoamento
from core.cfd.caso_disco import CONVERGIU
from core.cfd.caso_escoamento import COMPRESSIVEL, INCOMPRESSIVEL, CasoEscoamento
from core.cfd.caso_tempo import CasoTempo
from core.dnv.caso import KELVIN_0C
from gui.graficos.escoamento_cfd import EQUACOES
from gui.graficos.tempo_cfd import NO_TEMPO
from gui.tipos import linhas_escoamento as linhas
from gui.widgets.celulas import exato
from tests.solver_imitado import NA_SAIDA, imitar
from tests.solver_no_tempo import AndarNoTempo
from tests.unit.test_janela_analises import _exatos, _secao
from tests.unit.test_janela_cfd_choke import TEMPO
from tests.unit.test_janela_cfd_escoamento import ESCOAMENTO, SIMULAR, _exibidos, _gravado, _graficar, _simulada, principal  # noqa: F401
from tests.unit.test_janela_cfd_malha import ENTRADAS, _cfd, _editar, _esperado, _esperar

SO_DELE = ("cp_gas", "c_liquido", "relaxacao_pc", "relaxacao_rho")
MUDA = CasoEscoamento(fluido=COMPRESSIVEL, p_bara=50.0, t_c=60.0)


def test_as_entradas_do_fluido_que_se_comprime(principal, qapp):  # noqa: F811
    """O que só ele usa fica apagado no outro; sem a pressão ou a temperatura a janela diz qual falta; o que se guardou volta."""
    j, t = principal, principal.t
    analise = _cfd(j, qapp)
    dialogo = _editar(j, qapp, analise, ESCOAMENTO)
    caixas = dialogo.numeros_escoamento
    assert dialogo.fluido.currentData() == INCOMPRESSIVEL and caixas["relaxacao_p"].isEnabled() and not dialogo.marca_temperatura.isEnabled()
    assert not any(caixas[nome].isEnabled() for nome in SO_DELE)
    dialogo.escolher(dialogo.fluido, COMPRESSIVEL)
    assert all(caixas[nome].isEnabled() for nome in SO_DELE) and dialogo.marca_temperatura.isEnabled()
    assert not (caixas["relaxacao_p"].isEnabled() or dialogo.temperatura.isEnabled())
    dialogo.botao_fluido.click()
    assert t("erro.cfd.compressivel_sem_pressao") in dialogo.situacao_fluido.text() and dialogo.tabela_fluido.rowCount() == 0
    dialogo.marca_pressao.click()
    dialogo.pressao.setValue(50.0)
    dialogo.botao_fluido.click()
    assert t("erro.cfd.compressivel_sem_temperatura") in dialogo.situacao_fluido.text()
    dialogo.marca_temperatura.click()
    dialogo.temperatura.setValue(60.0)
    for nome, valor in (("cp_gas", 2500.0), ("c_liquido", 4000.0), ("relaxacao_pc", 0.25), ("relaxacao_rho", 0.1)):
        caixas[nome].setValue(valor)
    dialogo.botao_fluido.click()
    e = replace(MUDA, cp_gas=2500.0, c_liquido=4000.0, relaxacao_pc=0.25, relaxacao_rho=0.1)
    r = _esperado(replace(ENTRADAS, escoamento=e))
    m, tabela = r.fluido.mistura, dict(_exatos(dialogo.tabela_fluido))
    assert _exatos(dialogo.tabela_fluido) == _exibidos(linhas.fluido(r, t))
    assert tabela[t("ui.cfd.esc.res.t")] == repr(m.t0 - KELVIN_0C) and tabela[t("ui.cfd.esc.res.som")] == repr(m.som(m.p0, m.t0))
    assert tabela[t("ui.cfd.esc.res.m_sobre_z")] == repr(r.fluido.m_sobre_z)
    dialogo.accept()
    qapp.processEvents()
    assert analise.entradas["escoamento"] == e.para_dict()
    j.selecionar(analise.id)
    qapp.processEvents()
    das_entradas = dict(linhas.entradas(e, t))
    assert t("ui.cfd.esc.relaxacao_p") not in das_entradas and das_entradas[t("ui.cfd.esc.fluido")] == t("ui.cfd.esc.fluido.compressivel")
    for nome, valor in das_entradas.items():
        assert j.propriedades.valor(t("ui.prop.grupo.entradas"), nome) == valor
    dialogo = _editar(j, qapp, analise, ESCOAMENTO)
    assert dialogo.ler() == analise.entradas and all(caixa.isEnabled() for caixa in (dialogo.temperatura, *(dialogo.numeros_escoamento[n] for n in SO_DELE)))
    # de volta ao de densidade constante, os números do outro ficam guardados e não aparecem no Properties
    dialogo.escolher(dialogo.fluido, INCOMPRESSIVEL)
    assert not dialogo.temperatura.isEnabled() and dialogo.ler()["escoamento"] == replace(e, fluido=INCOMPRESSIVEL).para_dict()
    assert not {t("ui.cfd.esc.cp_gas"), t("ui.cfd.esc.temperatura")} & set(dict(linhas.entradas(replace(e, fluido=INCOMPRESSIVEL), t)))
    dialogo.reject()


def test_os_numeros_dele_na_aba_results(principal, qapp, monkeypatch, tmp_path):  # noqa: F811
    """O permanente e o escoamento no tempo: as pressões são as que o solver mediu, em Pa, e não se multiplicam pela densidade."""
    j, t = principal, principal.t
    solver = imitar(monkeypatch)
    # a pressão da entrada menos a da saída, em Pa: a imitada anda em m²/s²
    solver.andar = replace(solver.andar, p_entrada=lambda i: 1.0e5 * (1.0 + 0.5 ** (i / 10.0)))
    tempo = CasoTempo(ligado=True, descarte=0.0, janela=3.0, quadro=0.1, erro_pct=2.0, duracao=12.0)
    analise = _simulada(j, qapp, tmp_path, replace(ENTRADAS, escoamento=MUDA, tempo=tempo))
    g = _gravado(j, analise)
    assert g.fim == CONVERGIU
    n = g.numeros
    dialogo = _editar(j, qapp, analise, SIMULAR)                      # a energia entra nos critérios e no gráfico dos resíduos
    nomes = [exato(dialogo.tabela_criterios.item(i, 0)) for i in range(dialogo.tabela_criterios.rowCount())]
    assert f"✓ {t('ui.cfd.sim.residuo', nome=t('ui.graf.cfd.eq.h'))}" in nomes and len(nomes) == linhas.N_CRITERIOS
    assert len(dialogo.tela_residuos.figura.axes[0].get_lines()) == len(EQUACOES) + 1
    dialogo.reject()
    j.selecionar(analise.id)
    qapp.processEvents()
    secao = dict(_secao(j, qapp, t("ui.cfd.sec.escoamento")))
    esperados = {"queda": n.queda, "mudanca": 100.0 * n.densidade, "mach": n.mach, "t_menor": n.temperatura[0] - KELVIN_0C,
                 "t_maior": n.temperatura[1] - KELVIN_0C, "p_saida": n.p_saida / 1.0e5, "desvio_p": 100.0 * n.desvio_p}
    assert {nome: secao[t("ui.cfd.num." + nome)] for nome in esperados} == {nome: repr(valor) for nome, valor in esperados.items()}
    assert n.queda == pytest.approx(1.0e5, rel=1.0e-3) and n.p_saida == NA_SAIDA and t("ui.cfd.num.densidade") not in secao
    assert resultado_escoamento.avisos(n) == [] or "aviso.cfd.densidade" not in {a.chave for a in resultado_escoamento.avisos(n)}
    # no tempo, com a entrada 2 % acima da pedida
    solver.no_tempo = AndarNoTempo(na_entrada=lambda _q: 1.02 * 50.0e5)
    assert j.simular_no_tempo(analise.id)
    _esperar(j, qapp)
    secao = dict(_secao(j, qapp, t("ui.cfd.sec.tempo")))
    assert float(secao[t("ui.cfd.tempo.num.desvio_p")]) == pytest.approx(2.0, rel=1.0e-9)
    # os gráficos: a pressão como o solver a mede, e o do arranque também
    _graficar(j, qapp, "cfd_monitores")
    pressao = np.concatenate([linha.get_ydata() for linha in j.graficos.tela.figura.axes[0].get_lines()])
    assert pressao.max() == pytest.approx(1.0e5 * (1.0 + 0.5 ** 0.1), rel=1.0e-12)
    texto = _graficar(j, qapp, NO_TEMPO)
    media = secao[t("ui.cfd.tempo.num.queda")]
    assert media in texto and float(media) < 1.0e5 * 2.0
    a_media, = {y for linha in j.graficos.tela.figura.axes[0].get_lines()[1:2] for y in linha.get_ydata()}
    assert repr(float(a_media)) == media
    conta = _esperado(replace(ENTRADAS, escoamento=MUDA, tempo=tempo))
    dialogo = _editar(j, qapp, analise, TEMPO)
    com, sem = (escrita_tempo.espaco(_esperado(replace(ENTRADAS, escoamento=e, tempo=tempo))) for e in (MUDA, CasoEscoamento()))
    assert com > 1.2 * sem and conta.fluido.mistura is not None
    assert t.numero(com / 1.0e9) in dialogo.texto_tamanho.text()
    dialogo.reject()
