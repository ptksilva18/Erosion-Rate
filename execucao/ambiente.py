"""A INSTALAÇÃO DO SOLVER (OpenFOAM, a distribuição da OpenCFD, versões vAAMM): achar as que existem na máquina, ler a que o
usuário aponta e montar o ambiente dos utilitários dela, sem terminal.

Este é o único módulo que escreve o nome do solver (a decisão D2 do plano: o usuário precisa saber o que instalar e apontar).
O Erosion Rate não é aprovado nem endossado pelo dono da marca.

ONDE SE PROCURA
  Empacotado, primeiro na pasta PASTA_DO_PACOTE ao lado do programa, onde o instalador do Windows põe a parte do solver que ele usa.
  Windows   as pastas que os instaladores gravaram na lista de programas instalados; depois, as pastas usuais dos instaladores
            em AppData, em Program Files e na raiz de cada disco fixo. Os executáveis são os nativos (win64Mingw…).
  Linux     /usr/lib/openfoam (os pacotes), /opt/OpenFOAM e ~/OpenFOAM (os compilados).
  Nos dois, a variável WM_PROJECT_DIR, se o ambiente a tem.
A pasta apontada pelo usuário pode ser a da instalação, uma de cima (a que o instalador criou) ou uma de dentro.

O AMBIENTE
  Nenhuma variável de OUTRA instalação passa (FOAM_…, WM_… e MPI_BUFFER_SIZE): misturar duas versões é o erro mais comum.
  Windows   montado aqui. Os .bat do instalador da v2606 não servem: um deles chama um arquivo que não vem com ele. No PATH
            ficam a pasta dos executáveis e a do MS-MPI: toda DLL deles depende dela, até sem rodar em paralelo.
  Linux     o do etc/bashrc da instalação, lido uma vez.
  ESPAÇO NO CAMINHO. No Windows ele vem permitido na compilação. No Linux, um espaço no caminho do caso ou no da instalação
  para todo utilitário, a não ser com a chave allowSpaceInFileName ligada: ela vai pela variável FOAM_CONTROLDICT, com o
  controlDict inteiro da instalação e só essa chave trocada. No Windows essa variável derruba a DLL principal ao carregar
  (0xC0000142, medido), e não se usa.

EM PARALELO o solver roda pelo mpiexec do MS-MPI no Windows e pelo mpirun da instalação no Linux. O do Open MPI recusa mais processos que
núcleos, e recusa o usuário root (o de um contêiner): as variáveis dele que aceitam os dois vão no ambiente; outro MPI não as lê.
"""
from __future__ import annotations

import functools
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from execucao import processadores
from execucao.erros import ErroExecucao

WINDOWS = sys.platform == "win32"
VERSAO_PROVADA = 2606                 # a versão em que as malhas e a cadeia foram provadas; outra roda com aviso
PASTA_DO_PACOTE = "solver"
UTILITARIO = "blockMesh"              # o que tem de existir para a pasta ser uma instalação
DENTRO = ("", "openfoam[0-9]*", "OpenFOAM-v*", "OpenFOAM/OpenFOAM-v*", "ofuser/OpenFOAM/OpenFOAM-v*",
          "home/ofuser/OpenFOAM/OpenFOAM-v*", "msys64/home/ofuser/OpenFOAM/OpenFOAM-v*",
          "*/msys64/home/ofuser/OpenFOAM/OpenFOAM-v*")
FABRICANTES = ("Keysight/OpenFOAM", "Keysight-OpenCFD/OpenFOAM", "ESI-OpenCFD/OpenFOAM", "OpenCFD/OpenFOAM", "OpenFOAM")


@dataclass(frozen=True)
class Instalacao:
    raiz: Path                    # …/OpenFOAM-v2606 (o WM_PROJECT_DIR)
    binarios: Path                # platforms/…/bin
    versao: int                   # 2606
    bits_indice: int              # 32 ou 64: o tamanho dos números de célula e de face
    nativa_windows: bool

    @property
    def nome(self) -> str:
        return f"v{self.versao}"

    def executavel(self, nome: str) -> Path:
        return self.binarios / (nome + (".exe" if self.nativa_windows else ""))

    def paralelo(self, n: int) -> list[str]:
        """O que vem antes do executável para ele rodar em `n` processos. ErroExecucao quando falta o programa que os abre."""
        if n == 1:
            return []
        if self.nativa_windows:
            pastas = pastas_do_mpi()
            if not pastas:
                raise ErroExecucao("erro.cfd.sem_mpi_windows")
            return [str(pastas[0] / "mpiexec.exe"), "-n", str(n)]
        mpirun = shutil.which("mpirun", path=dict(_do_bashrc(self.raiz)).get("PATH"))
        if mpirun is None:
            raise ErroExecucao("erro.cfd.sem_mpi")
        return [mpirun, "-n", str(n)]

    def ambiente(self, caso: Path, n: int = 1) -> dict[str, str]:
        """O ambiente de um utilitário que roda na pasta `caso`, em `n` processos."""
        if self.nativa_windows:
            env = _limpo()
            env.update(WM_PROJECT="OpenFOAM", WM_PROJECT_DIR=str(self.raiz), WM_PROJECT_VERSION=self.nome, FOAM_SIGFPE="1")
            env["PATH"] = os.pathsep.join([str(self.binarios), *map(str, pastas_do_mpi()), env.get("PATH", "")])
            return env
        env = dict(_do_bashrc(self.raiz))
        env["FOAM_SIGFPE"] = "1"
        if any(c.isspace() for c in f"{caso}{self.raiz}"):
            env["FOAM_CONTROLDICT"] = _controle_com_espaco(self.raiz)
        if n > 1:
            env.update(OMPI_ALLOW_RUN_AS_ROOT="1", OMPI_ALLOW_RUN_AS_ROOT_CONFIRM="1")
            if n > processadores.nucleos():
                env.update(OMPI_MCA_rmaps_base_oversubscribe="1", PRTE_MCA_rmaps_default_mapping_policy=":oversubscribe")
        return env


# ---- o ambiente -----------------------------------------------------------------------------------------------------
def _limpo() -> dict[str, str]:
    """O ambiente do programa sem o que outra instalação deixou e esta leria."""
    return {k: v for k, v in os.environ.items()
            if not k.upper().startswith(("FOAM_", "WM_")) and k.upper() != "MPI_BUFFER_SIZE"}


@functools.lru_cache(maxsize=None)
def _do_bashrc(raiz: Path) -> tuple[tuple[str, str], ...]:
    bash = shutil.which("bash")
    if bash is None:
        raise ErroExecucao("erro.cfd.sem_bash")
    # o arquivo lê os argumentos de quem o chama como opções: sem nenhum, ele monta o padrão
    r = subprocess.run([bash, "-c", 'arquivo=$0; . "$arquivo"; env -0', str(raiz / "etc" / "bashrc")], env=_limpo(),
                       stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
    pares = [p.partition("=") for p in r.stdout.decode("utf-8", "surrogateescape").split("\0") if "=" in p]
    env = {nome: valor for nome, _igual, valor in pares}
    if "WM_PROJECT_DIR" not in env:
        raise ErroExecucao("erro.cfd.bashrc", pasta=str(raiz), motivo=r.stderr.decode("utf-8", "replace").strip()[-500:])
    return tuple(env.items())


@functools.lru_cache(maxsize=None)
def _controle_com_espaco(raiz: Path) -> str:
    texto = (raiz / "etc" / "controlDict").read_text("utf-8")
    trocado, quantas = re.subn(r"(allowSpaceInFileName\s+)\w+;", r"\g<1>1;", texto)
    if quantas != 1:
        raise ErroExecucao("erro.cfd.espaco", pasta=str(raiz))
    sem = re.sub(r"/\*.*?\*/", "", trocado, flags=re.S)       # sem os comentários, a variável fica menor
    linhas = (re.sub(r"(^|\s)//.*$", "", linha).strip() for linha in sem.splitlines())
    return "\n".join(linha for linha in linhas if linha)


def pastas_do_mpi() -> list[Path]:
    """As pastas do MS-MPI instalado (o Windows)."""
    candidatas = [os.environ.get("MSMPI_BIN", "")]
    candidatas += [os.path.join(os.environ[v], "Microsoft MPI", "Bin") for v in ("ProgramW6432", "ProgramFiles")
                   if v in os.environ]
    return [Path(p) for p in dict.fromkeys(candidatas) if p and (Path(p) / "mpiexec.exe").is_file()]


# ---- ler uma instalação ------------------------------------------------------------------------------------------------
def _versao(raiz: Path) -> int | None:
    """O número da versão, pelo arquivo da própria instalação ou, sem ele, pelo nome da pasta (…-v2606, openfoam2606)."""
    try:
        achado = re.search(r"(?m)^api=(\d{4})$", (raiz / "META-INFO" / "api-info").read_text("utf-8", "replace"))
    except OSError:
        achado = None
    achado = achado or re.fullmatch(r"(?:OpenFOAM-v|openfoam)(\d{4})(?:\D.*)?", raiz.name)
    return int(achado.group(1)) if achado else None


def _ler(raiz: Path) -> Instalacao | None:
    """A instalação que mora exatamente em `raiz`. Só servem os executáveis de precisão dupla (o «DP» do nome da
    plataforma): os pontos da malha são números de 64 bits. Com mais de uma compilação, a otimizada."""
    achadas = []
    for exe in raiz.glob(f"platforms/*/bin/{UTILITARIO}{'.exe' if WINDOWS else ''}"):
        plataforma = exe.parents[1].name
        indice = re.search(r"DPInt(32|64)", plataforma)
        if indice is not None and plataforma.startswith("win64") == WINDOWS:
            achadas.append((not plataforma.endswith("Opt"), plataforma, exe.parent, int(indice.group(1))))
    versao = _versao(raiz)
    if not achadas or versao is None:
        return None
    _depois, _plataforma, binarios, bits = min(achadas)
    return Instalacao(raiz, binarios, versao, bits, WINDOWS)


def _debaixo_de(pasta: Path) -> list[Instalacao]:
    achadas: dict[Path, Instalacao] = {}
    for padrao in DENTRO:
        for raiz in [pasta] if not padrao else pasta.glob(padrao):
            instalacao = _ler(raiz)
            if instalacao is not None:
                achadas[raiz] = instalacao
    return sorted(achadas.values(), key=lambda i: -i.versao)


def em(pasta: Path) -> Instalacao:
    """A instalação da pasta que o usuário apontou (o docstring do módulo), a mais nova quando há mais de uma."""
    try:
        for candidata in (pasta, *pasta.parents):
            achadas = _debaixo_de(candidata) if candidata == pasta else [i for i in [_ler(candidata)] if i is not None]
            if achadas:
                return achadas[0]
    except OSError:
        pass
    raise ErroExecucao("erro.cfd.sem_instalacao_em", pasta=str(pasta))


# ---- procurar na máquina -----------------------------------------------------------------------------------------------
def _do_registro_do_windows() -> list[Path]:
    """As pastas (InstallLocation) dos programas instalados com o nome do solver."""
    import winreg

    chave = r"Software\Microsoft\Windows\CurrentVersion\Uninstall"
    pastas = []
    for colmeia in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        for vista in (winreg.KEY_WOW64_32KEY, winreg.KEY_WOW64_64KEY):
            try:
                with winreg.OpenKey(colmeia, chave, 0, winreg.KEY_READ | vista) as lista:
                    nomes = [winreg.EnumKey(lista, i) for i in range(winreg.QueryInfoKey(lista)[0])]
                    for nome in nomes:
                        if "openfoam" not in nome.lower():
                            continue
                        try:
                            with winreg.OpenKey(lista, nome) as programa:
                                valor = str(winreg.QueryValueEx(programa, "InstallLocation")[0])
                                pastas.append(Path(valor.strip().strip('"')))
                        except OSError:
                            continue
            except OSError:
                continue
    return [p for p in pastas if p.is_absolute()]


def _discos_fixos() -> list[Path]:
    """As raízes dos discos fixos do Windows (um disco de rede ou removível pode demorar a responder)."""
    import ctypes

    nucleo = ctypes.windll.kernel32
    letras = nucleo.GetLogicalDrives()
    raizes = [f"{chr(65 + i)}:\\" for i in range(26) if letras >> i & 1]
    return [Path(r) for r in raizes if nucleo.GetDriveTypeW(ctypes.c_wchar_p(r)) == 3]


def _pasta_do_pacote() -> Path | None:
    """Onde o instalador do Windows pôs o solver; None quando o programa roda do código-fonte."""
    return Path(sys.executable).parent / PASTA_DO_PACOTE if getattr(sys, "frozen", False) else None


def _candidatas() -> list[Path]:
    pacote = _pasta_do_pacote()
    primeiras = [pacote] if pacote is not None else []
    if os.environ.get("WM_PROJECT_DIR"):
        primeiras.append(Path(os.environ["WM_PROJECT_DIR"]))
    if not WINDOWS:
        casa = Path.home() / "OpenFOAM"
        return [*primeiras, Path("/usr/lib/openfoam"), Path("/opt/OpenFOAM"), casa]
    bases = [Path(os.environ[v]) for v in ("APPDATA", "LOCALAPPDATA", "ProgramW6432", "ProgramFiles") if os.environ.get(v)]
    pastas = []
    for base in dict.fromkeys([*bases, *_discos_fixos()]):
        for fabricante in FABRICANTES:
            pastas += [base / fabricante, *sorted((base / fabricante).glob("v*"))]
    return [*primeiras, *_do_registro_do_windows(), *pastas]


def procurar() -> list[Instalacao]:
    """As instalações achadas na máquina, sem repetição: a do pacote, que é a versão em que o programa foi provado, e depois as outras, da mais
    nova para a mais velha."""
    pacote = _pasta_do_pacote()
    achadas: dict[Path, Instalacao] = {}
    for pasta in dict.fromkeys(_candidatas()):
        try:
            for instalacao in _debaixo_de(pasta):
                achadas.setdefault(instalacao.raiz.resolve(), instalacao)
        except OSError:
            continue
    do_pacote = pacote.resolve() if pacote is not None else None
    return sorted(achadas.values(), key=lambda i: (do_pacote not in (i.raiz.resolve(), *i.raiz.resolve().parents), -i.versao))
