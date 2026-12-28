"""O ENSAIO DO INSTALADOR num Windows, antes de publicar: instala sem perguntas numa pasta nova, prova o programa instalado (prova.py), abre-o,
desinstala e confere que nada ficou.

    py -3.14 -m instalador.ensaio dist\\ErosionRate-<versão>-windows-x64-setup.exe <pasta nova>

Recusa-se a correr onde o Erosion Rate já está instalado: a desinstalação tiraria o do usuário. As configurações dele se comparam antes e depois.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

from gui.vista3d.escolha_gl import CHAVE_QUEM
from instalador import sem_cfg
from instalador.prova import ARQUIVO, OPCAO

APP = "{C41C2177-307C-4D4D-8DEA-036F8E79EF59}_is1"
DESINSTALAR = r"Software\Microsoft\Windows\CurrentVersion\Uninstall"
CONFIGURACOES = r"HKCU\Software\Erosion Rate"
GRUPO_DO_VIDEO = CHAVE_QUEM.partition("/")[0].encode("ascii")
ABERTO_S = 15.0
PROVA_S = 1200.0


def _instalado() -> list[str]:
    import winreg

    achados = []
    for nome, colmeia in (("HKCU", winreg.HKEY_CURRENT_USER), ("HKLM", winreg.HKEY_LOCAL_MACHINE)):
        for vista in (winreg.KEY_WOW64_32KEY, winreg.KEY_WOW64_64KEY):
            try:
                winreg.CloseKey(winreg.OpenKey(colmeia, rf"{DESINSTALAR}\{APP}", 0, winreg.KEY_READ | vista))
                achados.append(nome)
            except FileNotFoundError:
                continue
    return achados


def do_usuario(listagem: bytes) -> set[bytes]:
    """As chaves com valores que o `reg query /s` escreveu, menos a da placa de vídeo: essa é o programa que a escreve ao abrir, e não o usuário."""
    blocos = {bloco.strip() for bloco in listagem.replace(b"\r\n", b"\n").split(b"\n\n")}
    return {bloco for bloco in blocos if b"\n" in bloco and not bloco.splitlines()[0].endswith(b"\\" + GRUPO_DO_VIDEO)}


def _configuracoes() -> set[bytes]:
    return do_usuario(subprocess.run(["reg", "query", CONFIGURACOES, "/s"], capture_output=True).stdout)


def _atalhos() -> list[Path]:
    from os import environ

    return [p for p in (Path(environ["APPDATA"]) / "Microsoft/Windows/Start Menu/Programs/Erosion Rate.lnk",
                        Path(environ["USERPROFILE"]) / "Desktop/Erosion Rate.lnk") if p.exists()]


def _exigir(certo: bool, texto: str) -> None:
    print(f"  {'ok ' if certo else 'NÃO'} {texto}", flush=True)
    if not certo:
        raise SystemExit("ENSAIO: FALHOU")


def _abre(programa: Path) -> bool:
    """O programa abre a janela dele e fica aberto; quem o fecha é este ensaio, sem gravar nada."""
    aberto = subprocess.Popen([programa])
    try:
        time.sleep(ABERTO_S)
        if aberto.poll() is not None:
            return False
        lista = subprocess.run(["tasklist", "/v", "/fo", "csv", "/fi", f"PID eq {aberto.pid}"], capture_output=True, text=True, errors="replace").stdout
        print("   ", lista.strip().splitlines()[-1])
        return "Erosion Rate" in lista
    finally:
        aberto.kill()
        aberto.wait()


def main() -> int:
    instalador, base = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    if ja := _instalado():
        raise SystemExit(f"ENSAIO: o Erosion Rate já está instalado neste computador ({', '.join(ja)}); desinstale-o antes")
    if base.exists():
        raise SystemExit(f"ENSAIO: a pasta {base} já existe")
    base.mkdir(parents=True)
    app, saida, antes, atalhos = base / "com espaço e ção" / "Erosion Rate", base / "prova", _configuracoes(), _atalhos()
    codigo = subprocess.run([instalador, "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/CURRENTUSER", "/TYPE=completo", f"/DIR={app}",
                             f"/LOG={base / 'instalar.log'}"]).returncode
    _exigir(codigo == 0, f"instalar (código {codigo})")
    arquivos = [a for a in app.rglob("*") if a.is_file()]
    print(f"    {len(arquivos)} arquivos, {sum(a.stat().st_size for a in arquivos) / 1.0e6:.0f} MB")
    _exigir(_instalado() == ["HKCU", "HKCU"] or _instalado() == ["HKCU"], "está na lista de programas instalados, só para este usuário")
    programa = app / "ErosionRate.exe"
    com_cfg = [a.name for a in app.glob("Erosion*.exe") if sem_cfg.ligado(a.read_bytes())]
    _exigir(not com_cfg, f"nenhum executável do programa pede o Control Flow Guard {com_cfg}")
    codigo = subprocess.run([programa, OPCAO, saida], timeout=PROVA_S).returncode
    lida = json.loads((saida / ARQUIVO).read_text("utf-8")) if (saida / ARQUIVO).is_file() else {"partes": {}, "falhas": ["sem o arquivo da prova"]}
    for nome, parte in lida["partes"].items():
        print(f"    {nome}: {'ok' if parte['ok'] else 'FALHOU'} em {parte['segundos']} s")
    _exigir(codigo == 0 and not lida["falhas"] and lida["empacotado"], f"a prova do programa instalado (código {codigo}; falhas: {lida['falhas']})")
    _exigir(_abre(programa), "o programa abre e fica aberto")
    depois = [a for a in app.rglob("*") if a.is_file() and a not in arquivos]
    _exigir(not depois, f"o programa não escreveu na pasta da instalação {depois[:5]}")
    codigo = subprocess.run([app / "unins000.exe", "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", f"/LOG={base / 'desinstalar.log'}"]).returncode
    limite = time.monotonic() + 120.0
    while app.exists() and time.monotonic() < limite:            # o desinstalador acaba numa cópia dele, depois de devolver o código
        time.sleep(1.0)
    sobrou = [str(a.relative_to(app)) for a in app.rglob("*")] if app.exists() else []
    _exigir(codigo == 0 and not app.exists(), f"desinstalar (código {codigo}; sobrou: {sobrou[:10]})")
    _exigir(not _instalado() and _atalhos() == atalhos, "saiu da lista de programas e do menu Iniciar")
    _exigir(_configuracoes() == antes, "as configurações do usuário ficaram como estavam")
    shutil.rmtree(app.parent, ignore_errors=True)
    print(f"ENSAIO: PASSOU; a prova está em {saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
