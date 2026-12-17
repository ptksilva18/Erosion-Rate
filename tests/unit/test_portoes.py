"""Os portões do repositório como réguas: o acervo íntegro, a catraca coerente, o censo legível, o alcance
que acha as réguas de um módulo, a varredura de integridade do texto. Cada uma imprime o que mediu."""
from __future__ import annotations

from scripts import catraca, check_fixture_archive, censo_debitos, r3_alcance, varredura


def test_acervo_integro():
    ok, msgs = check_fixture_archive.verificar()
    print("\n".join(msgs))
    assert ok, "\n".join(msgs)


def test_catraca_coerente():
    e = catraca.estado()
    print(e["situacao"], "· versão", e["versao"], "· vigiados", len(e["atuais"]), "· mudados", e["mudados"],
          "· novos", e["novos"], "· retirados", e["retirados"])
    assert len(e["atuais"]) > 0, "nenhum arquivo vigiado — a catraca não vigia nada"
    assert e["situacao"] == "OK", ("a catraca não está registrada para o estado atual — rode "
                                   "`python scripts/catraca.py verificar` e registre PROVA, VERSÃO ou REFERÊNCIA")


def test_censo_le_os_mapas():
    abertos = censo_debitos.ler(censo_debitos.ABERTOS)
    fechados = censo_debitos.ler(censo_debitos.FECHADOS)
    print(f"abertos {len(abertos)} · fechados {len(fechados)}")
    assert all(i["classe"] in censo_debitos.CLASSES for i in abertos)
    assert not ({i["id"] for i in abertos} & {i["id"] for i in fechados})


def test_alcance_acha_as_reguas_de_um_modulo():
    testes, por_texto = r3_alcance.alcance(["core/projeto.py"])
    print("grafo:", testes, "· por nome:", por_texto)
    assert "tests/unit/test_projeto.py" in testes
    assert "tests/unit/test_janela_principal.py" in testes          # gui.main importa core.projeto
    assert "tests/unit/test_janelas_acessiveis.py" in testes + por_texto  # roda o arnês num processo filho


def test_repositorio_sem_defeito_de_texto():
    """BOM, CR, invisíveis, comentário HTML, frase de instrução, não-ASCII em .ps1, nome proibido — nenhum."""
    assert varredura.controle_positivo(), "a varredura não acusou o texto plantado — não provaria nada"
    achados, n = varredura.varrer_arquivos(varredura.arquivos_do_repositorio(), varredura.nomes_proibidos(), cr=False)
    print(f"varridos {n} arquivos · achados {len(achados)} · nomes proibidos {len(varredura.nomes_proibidos())}")
    assert n > 0, "nenhum arquivo varrido — a régua não provaria nada"
    assert achados == [], "\n".join(achados)
