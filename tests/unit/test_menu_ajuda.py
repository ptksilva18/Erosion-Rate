"""O menu Help pela janela principal real: User manual e Technical manual abrem o PDF do manual na língua da tela
(o espanhol abre o inglês), no leitor do sistema; sem o arquivo, ou sem leitor, o erro vai ao Messages
(D-2026-12-19-10, leitura 4, na forma da D-2026-12-19-11; MANUAIS-EN)."""
from __future__ import annotations

from pathlib import Path

import pytest

from gui import ajuda


def _menu_ajuda(j) -> list[str]:
    return [a.text().replace("&", "") if not a.isSeparator() else "—" for a in j.menu_ajuda.actions()]


def test_menu_ajuda_nas_tres_linguas(janela_principal):
    j = janela_principal
    assert _menu_ajuda(j) == ["User manual", "Technical manual", "—", "About"]
    j.definir_idioma("pt")
    assert _menu_ajuda(j) == ["Manual do usuário", "Manual técnico", "—", "Sobre"]
    j.definir_idioma("es")
    assert _menu_ajuda(j) == ["Manual de usuario", "Manual técnico", "—", "Acerca de"]


@pytest.mark.parametrize(("lingua", "pasta"), [("pt", "pt"), ("en", "en"), ("es", "en")])
@pytest.mark.parametrize(("acao", "arquivo"), [("acao_manual_usuario", "MANUAL_USUARIO.pdf"),
                                                ("acao_manual_tecnico", "MANUAL_TECNICO.pdf")])
def test_abre_o_pdf_da_lingua_da_tela(janela_principal, tmp_path: Path, lingua, pasta, acao, arquivo):
    j = janela_principal
    for l in ("pt", "en"):
        (tmp_path / "manuais" / l).mkdir(parents=True)
        for nome in ajuda.ARQUIVOS.values():
            (tmp_path / "manuais" / l / nome).write_bytes(b"%PDF-1.5\n")
    abertos: list[str] = []
    j.pasta_manuais = tmp_path / "manuais"
    j.abrir_url = lambda url: abertos.append(url.toLocalFile()) or True
    j.definir_idioma(lingua)
    j.mensagens.limpar()
    getattr(j, acao).trigger()
    esperado = tmp_path / "manuais" / pasta / arquivo
    assert [Path(a) for a in abertos] == [esperado]
    assert [(m.gravidade, m.texto) for m in j.mensagens.mensagens] == [
        ("info",j.t("ui.log.manual_aberto", caminho=esperado))]


def test_manual_ausente_e_sem_leitor(janela_principal, tmp_path: Path):
    j = janela_principal
    abertos: list[str] = []
    j.pasta_manuais = tmp_path
    j.abrir_url = lambda url: abertos.append(url.toLocalFile()) or False
    j.mensagens.limpar()
    assert j.abrir_manual(ajuda.TECNICO) is False   # o arquivo não existe: nada abre
    ausente = tmp_path / "en" / "MANUAL_TECNICO.pdf"
    assert abertos == []
    (tmp_path / "en").mkdir()
    ausente.write_bytes(b"%PDF-1.5\n")
    assert j.abrir_manual(ajuda.TECNICO) is False   # existe, mas o sistema não abriu
    assert [Path(a) for a in abertos] == [ausente]
    assert [(m.gravidade, m.texto) for m in j.mensagens.mensagens] == [
        ("erro",j.t("ui.log.manual_ausente", caminho=ausente)),
        ("erro", j.t("ui.log.manual_nao_abriu", caminho=ausente))]


def test_os_manuais_do_programa_existem():
    """Os PDF que o menu abre vêm com o programa, nas duas línguas dos manuais."""
    for lingua in ajuda.LINGUA_DO_MANUAL:
        for qual in ajuda.ARQUIVOS:
            assert ajuda.caminho_manual(qual, lingua).is_file(), (qual, lingua)
