"""A catraca com uma referência por sistema (D-2026-12-17-5): a diferença de último bit da biblioteca matemática
entre Windows e Linux é aceita SÓ pelo registro explícito do sistema e SÓ se o texto for o mesmo e os números
diferirem até o limite; uma mudança de modelo continua recusada. Os números do Windows abaixo são os do roteiro
do dono (Python 3.14.3, win32) — BUGS.md §3."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

from scripts import catraca

RAIZ = Path(__file__).resolve().parents[2]
# (linha da referência do Linux, o número do Linux, o número que o Windows imprimiu)
WINDOWS = [
    ("[E-5_F_alfa] A_t = ", "0.010623866110553668", "0.010623866110553666"),
    ("[E-5_F_alfa] F_alpha = ", "0.9624994040376611", "0.9624994040376609"),
    ("[E-5_F_1] e_lm_mm_ton = ", "0.15328979125795394", "0.15328979125795397"),
    ("[E-5_F_1] e_ly_mm_ano = ", "72.51220285666253", "72.51220285666254"),
    ("[E-5_F_1] e_mm = ", "0.3678954990190894", "0.3678954990190895"),
    ("[E-5_F_1] A_t = ", "0.010623866110553668", "0.010623866110553666"),
    ("[sonda] A_t = ", "0.011107207345395918", "0.011107207345395916"),
    ("[sonda] F_alpha = ", "0.9624994040376611", "0.9624994040376609"),
]


def _linux() -> str:
    return catraca.saida_ref("linux").read_text(encoding="utf-8")


def _como_windows(texto: str) -> str:
    linhas = texto.splitlines()
    for prefixo, de, para in WINDOWS:
        achadas = [i for i, l in enumerate(linhas) if l.startswith(prefixo + de)]
        assert len(achadas) == 1, (prefixo, de, achadas)
        linhas[achadas[0]] = linhas[achadas[0]].replace(de, para, 1)
    return "\n".join(linhas) + "\n"


def test_o_ultimo_bit_do_windows_e_aceito():
    c = catraca.comparar_plataformas(_linux(), _como_windows(_linux()))
    print(f"comparados {c['comparados']} · diferentes {c['diferentes']} · pior relativa {c['pior_relativa']:.3e} · "
          f"pior {c['pior_ulps']} ulps")
    assert c["ok"], c["problemas"]
    assert c["diferentes"] == 8 and c["comparados"] > 600
    assert c["pior_relativa"] < 1e-15 and 1 <= c["pior_ulps"] <= 4


def test_mudanca_de_modelo_texto_ou_linha_sao_recusados():
    base = _linux()
    mudanca = base.replace("[E-5_F_1] e_lm_mm_ton = 0.15328979125795394", "[E-5_F_1] e_lm_mm_ton = 0.1533", 1)
    assert mudanca != base
    c = catraca.comparar_plataformas(base, mudanca)
    print(c["problemas"])
    assert not c["ok"] and "diferença relativa" in c["problemas"][0]
    texto = base.replace("[sonda] componente = sonda", "[sonda] componente = curva", 1)
    assert texto != base and not catraca.comparar_plataformas(base, texto)["ok"]
    assert not catraca.comparar_plataformas(base, base + "[extra] x = 1.0\n")["ok"]


def _rodar(raiz: Path, plataforma: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(raiz / "scripts" / "catraca.py"), *args], cwd=raiz, capture_output=True,
                          encoding="utf-8", env={**os.environ, "CATRACA_PLATAFORMA": plataforma,
                                                 "PYTHONIOENCODING": "utf-8"}, timeout=300)


def test_registro_por_sistema_numa_copia(tmp_path):
    """Numa cópia do repositório: o sistema novo fica PENDENTE até `registrar --plataforma`; quem registra uma
    REFERÊNCIA vira o canônico e o outro sistema fica pendente de novo."""
    for pasta in ("core", "scripts", "tests/baselines"):
        shutil.copytree(RAIZ / pasta, tmp_path / pasta, ignore=shutil.ignore_patterns("__pycache__"))
    ver = _rodar(tmp_path, "linux", "verificar")
    assert ver.returncode == 0, ver.stdout + ver.stderr
    ver = _rodar(tmp_path, "win32", "verificar")
    print(ver.stdout.splitlines()[-1])
    assert ver.returncode == 1 and "PLATAFORMA PENDENTE" in ver.stdout
    assert _rodar(tmp_path, "win32", "registrar", "--prova").returncode == 1        # só --plataforma serve
    reg = _rodar(tmp_path, "win32", "registrar", "--plataforma")
    assert reg.returncode == 0, reg.stdout + reg.stderr
    assert (tmp_path / "tests/baselines/gates/catraca_referencia_win32.txt").exists()
    for sistema in ("win32", "linux"):
        ok = _rodar(tmp_path, sistema, "verificar")
        assert ok.returncode == 0 and "CATRACA: OK" in ok.stdout, (sistema, ok.stdout)
    # uma REFERÊNCIA registrada no win32: ele é o canônico; o linux fica pendente e se registra contra ele
    script = tmp_path / "scripts" / "catraca_referencia.py"
    script.write_text(script.read_text(encoding="utf-8").replace(
        'print("# referência do modelo', 'print("# (cópia de teste)")\n    print("# referência do modelo', 1),
        encoding="utf-8", newline="\n")
    assert "REFERÊNCIA MUDOU" in _rodar(tmp_path, "win32", "verificar").stdout
    assert _rodar(tmp_path, "win32", "registrar", "--referencia").returncode == 0
    pendente = _rodar(tmp_path, "linux", "verificar")
    assert pendente.returncode == 1 and "PLATAFORMA PENDENTE" in pendente.stdout and "canônico win32" in pendente.stdout
    assert _rodar(tmp_path, "linux", "registrar", "--plataforma").returncode == 0
    assert _rodar(tmp_path, "linux", "verificar").returncode == 0
