"""A catraca com uma referência por sistema (D-2026-12-17-5): a diferença de último bit da biblioteca matemática
entre Windows e Linux é aceita SÓ pelo registro explícito do sistema e SÓ se o texto for o mesmo e os números
diferirem até o limite; uma mudança de modelo continua recusada. Os números do Windows abaixo são os do roteiro
do dono (Python 3.14.3, win32) — BUGS.md §3."""
from __future__ import annotations

import math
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


def _empurrar_ulps(texto: str, ulps: int) -> str:
    """As 8 linhas que diferem no Windows, com o número da PRÓPRIA máquina deslocado `ulps` ulps para cima —
    a diferença de último bit simulada a partir do número local, seja qual for o sistema que roda a régua."""
    linhas = texto.splitlines()
    for prefixo, _de, _para in WINDOWS:
        achadas = [i for i, l in enumerate(linhas) if l.startswith(prefixo)]
        assert len(achadas) == 1, (prefixo, achadas)
        linha = linhas[achadas[0]]
        token = linha[len(prefixo):].split()[0]
        valor = float(token)
        for _ in range(ulps):
            valor = math.nextafter(valor, math.inf)
        linhas[achadas[0]] = prefixo + repr(valor) + linha[len(prefixo) + len(token):]
    return "\n".join(linhas) + "\n"


def test_registro_por_sistema_numa_copia(tmp_path):
    """Numa cópia do repositório: o sistema novo fica PENDENTE até `registrar --plataforma`; uma saída além do
    último bit é recusada; quem registra uma REFERÊNCIA vira o canônico e o outro sistema fica pendente de novo.

    CATRACA_PLATAFORMA só troca o RÓTULO do sistema: os números são sempre os da biblioteca matemática da máquina
    que roda a régua. Por isso a cópia começa do zero (`iniciar`), com rótulos que não são sistemas reais, e não
    herda as referências registradas do repositório — no Windows, a do Linux difere no último bit (BUGS.md §3)."""
    for pasta in ("core", "scripts", "tests/baselines"):
        shutil.copytree(RAIZ / pasta, tmp_path / pasta, ignore=shutil.ignore_patterns("__pycache__"))
    gates = tmp_path / "tests" / "baselines" / "gates"
    for herdado in [gates / "catraca.json", *gates.glob("catraca_referencia*.txt")]:
        herdado.unlink()
    a, b = "sistema_a", "sistema_b"
    ini = _rodar(tmp_path, a, "iniciar")
    assert ini.returncode == 0, ini.stdout + ini.stderr
    ref_a = gates / f"catraca_referencia_{a}.txt"
    local = ref_a.read_text(encoding="utf-8")
    assert _rodar(tmp_path, a, "verificar").returncode == 0
    ver = _rodar(tmp_path, b, "verificar")
    print(ver.stdout.splitlines()[-1])
    assert ver.returncode == 1 and "PLATAFORMA PENDENTE" in ver.stdout and "· 0 diferentes ·" in ver.stdout, ver.stdout
    assert _rodar(tmp_path, b, "registrar", "--prova").returncode == 1                # só --plataforma serve
    # a canônica com um número mudado além do limite: DIVERGENTE, e o registro é recusado
    alvo = "[E-5_F_1] e_lm_mm_ton = "
    token = next(l for l in local.splitlines() if l.startswith(alvo))[len(alvo):].split()[0]
    ref_a.write_text(local.replace(alvo + token, alvo + repr(float(token) * (1.0 + 1.0e-6)), 1),
                     encoding="utf-8", newline="\n")
    div = _rodar(tmp_path, b, "verificar")
    assert div.returncode == 1 and "PLATAFORMA DIVERGENTE" in div.stdout, div.stdout
    recusa = _rodar(tmp_path, b, "registrar", "--plataforma")
    assert recusa.returncode == 1 and "RECUSADO" in recusa.stdout, recusa.stdout
    assert not (gates / f"catraca_referencia_{b}.txt").exists()
    # a canônica com as 8 linhas do Windows a 2 ulps do número local: aceito pelo registro explícito
    ref_a.write_text(_empurrar_ulps(local, 2), encoding="utf-8", newline="\n")
    pend = _rodar(tmp_path, b, "verificar")
    assert pend.returncode == 1 and "PLATAFORMA PENDENTE" in pend.stdout, pend.stdout
    assert "· 8 diferentes ·" in pend.stdout and "(2 ulps)" in pend.stdout, pend.stdout
    reg = _rodar(tmp_path, b, "registrar", "--plataforma")
    assert reg.returncode == 0, reg.stdout + reg.stderr
    assert (gates / f"catraca_referencia_{b}.txt").read_text(encoding="utf-8") == local
    ref_a.write_text(local, encoding="utf-8", newline="\n")
    for sistema in (a, b):
        ok = _rodar(tmp_path, sistema, "verificar")
        assert ok.returncode == 0 and "CATRACA: OK" in ok.stdout, (sistema, ok.stdout)
    # uma REFERÊNCIA registrada no sistema b: ele é o canônico; o a fica pendente e se registra contra ele
    script = tmp_path / "scripts" / "catraca_referencia.py"
    script.write_text(script.read_text(encoding="utf-8").replace(
        'print("# referência do modelo', 'print("# (cópia de teste)")\n    print("# referência do modelo', 1),
        encoding="utf-8", newline="\n")
    assert "REFERÊNCIA MUDOU" in _rodar(tmp_path, b, "verificar").stdout
    assert _rodar(tmp_path, b, "registrar", "--referencia").returncode == 0
    pendente = _rodar(tmp_path, a, "verificar")
    assert pendente.returncode == 1 and "PLATAFORMA PENDENTE" in pendente.stdout, pendente.stdout
    assert f"canônico {b}" in pendente.stdout, pendente.stdout
    assert _rodar(tmp_path, a, "registrar", "--plataforma").returncode == 0
    assert _rodar(tmp_path, a, "verificar").returncode == 0
