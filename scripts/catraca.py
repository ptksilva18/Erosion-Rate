"""A CATRACA da versão do modelo.

Os arquivos VIGIADOS (os padrões em `tests/baselines/gates/catraca.json`, por padrão `core/**/*.py` e o
próprio `scripts/catraca_referencia.py`) têm o sha256 registrado, e a REFERÊNCIA (o caso canônico, os
números em precisão total) tem a saída registrada. A referência roda em TODA verificação — é o número que
manda, não o arquivo. As saídas honestas:
  PROVA      — o código do modelo mudou e a referência saiu IDÊNTICA ⇒ registra-se a prova, a versão fica;
  VERSÃO     — a referência mudou com o código do modelo ⇒ sobe-se MODEL_VERSION (core/versao_modelo.py);
  REFERÊNCIA — só o script da referência mudou (um caso a mais, um caso reescrito) ⇒ registra-se, e a
               mudança vai à DECISOES (o diff impresso);
  DERIVA     — NENHUM vigiado mudou e o número mudou: uma biblioteca, a plataforma, um não-determinismo ⇒
               investigar ANTES de tudo; se é legítimo, é VERSÃO.
Por quê: número que muda sem a versão subir é o erro que ninguém vê — o projeto salvo ontem dá outro
resultado hoje e nada avisa. A régua `tests/unit/test_portoes.py` deixa a suíte vermelha até o registro.

Uso:
  python scripts/catraca.py iniciar                  uma vez, na fundação
  python scripts/catraca.py verificar                antes de CADA commit de código (exit 0 = coerente)
  python scripts/catraca.py registrar --prova        o código do modelo mudou, a referência não
  python scripts/catraca.py registrar --versao       a referência mudou e MODEL_VERSION subiu 1
  python scripts/catraca.py registrar --referencia   só o script da referência mudou
A referência precisa rodar em segundos e ser determinista (nada de data, hora, caminho absoluto).
"""
from __future__ import annotations

import argparse
import ast
import datetime as dt
import difflib
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
REGISTRO = RAIZ / "tests" / "baselines" / "gates" / "catraca.json"
SAIDA_REF = RAIZ / "tests" / "baselines" / "gates" / "catraca_referencia.txt"
VERSAO = RAIZ / "core" / "versao_modelo.py"
SCRIPT_REF = "scripts/catraca_referencia.py"
PADROES = ["core/**/*.py", SCRIPT_REF]


def versao_no_codigo() -> int:
    for no in ast.walk(ast.parse(VERSAO.read_text(encoding="utf-8"))):
        if isinstance(no, ast.Assign) and any(getattr(t, "id", "") == "MODEL_VERSION" for t in no.targets):
            return int(ast.literal_eval(no.value))
    raise SystemExit(f"CATRACA: MODEL_VERSION não achada em {VERSAO}")


def hashes(padroes: list[str]) -> dict[str, str]:
    arquivos = sorted({p for padrao in padroes for p in RAIZ.glob(padrao) if p.is_file()})
    return {p.relative_to(RAIZ).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in arquivos}


def referencia() -> str:
    proc = subprocess.run([sys.executable, str(RAIZ / SCRIPT_REF)], cwd=RAIZ, capture_output=True,
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"}, encoding="utf-8", timeout=3600)
    if proc.returncode != 0:
        raise SystemExit(f"CATRACA: a referência falhou (exit {proc.returncode}):\n{proc.stdout}\n{proc.stderr}")
    return proc.stdout.replace("\r\n", "\n")


def _head() -> str:
    proc = subprocess.run(["git", "--no-pager", "rev-parse", "--verify", "--quiet", "--short", "HEAD"], cwd=RAIZ,
                          capture_output=True, encoding="utf-8")
    return proc.stdout.strip() if proc.returncode == 0 else "(sem commit)"  # antes do 1.º commit não há HEAD


def _gravar(reg: dict, saida_ref: str) -> None:
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    REGISTRO.write_text(json.dumps(reg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    SAIDA_REF.write_text(saida_ref, encoding="utf-8", newline="\n")


def _numericas(texto: str) -> int:
    return sum(1 for l in texto.splitlines() if l.strip() and not l.lstrip().startswith("#"))


def estado() -> dict:
    """O diagnóstico completo (as réguas usam): mudados, novos, retirados, a referência, a versão."""
    if not REGISTRO.exists() or not SAIDA_REF.exists():
        raise SystemExit(f"CATRACA: não iniciada — falta {REGISTRO.relative_to(RAIZ).as_posix()} ou "
                         f"{SAIDA_REF.relative_to(RAIZ).as_posix()}; rode uma vez: python scripts/catraca.py iniciar")
    reg = json.loads(REGISTRO.read_text(encoding="utf-8"))
    atuais = hashes(reg["padroes"])
    antigos = reg["vigiados"]
    mudados = sorted(k for k in atuais.keys() & antigos.keys() if atuais[k] != antigos[k])
    novos, retirados = sorted(atuais.keys() - antigos.keys()), sorted(antigos.keys() - atuais.keys())
    tocados = set(mudados) | set(novos) | set(retirados)
    modelo_tocado = bool(tocados - {SCRIPT_REF})
    versao = versao_no_codigo()
    ref = referencia()
    ref_igual = ref == SAIDA_REF.read_text(encoding="utf-8")
    if versao == reg["model_version"] + 1:
        situacao = "VERSAO_SUBIDA"
    elif versao != reg["model_version"]:
        situacao = "VERSAO_INVALIDA"
    elif ref_igual:
        situacao = "PROVA" if tocados else "OK"
    elif modelo_tocado:
        situacao = "VERSAO_EXIGIDA"
    elif tocados:
        situacao = "REFERENCIA"
    else:
        situacao = "DERIVA"
    return {"situacao": situacao, "registro": reg, "atuais": atuais, "mudados": mudados, "novos": novos,
            "retirados": retirados, "versao": versao, "ref": ref, "ref_igual": ref_igual}


def verificar() -> int:
    e = estado()
    reg = e["registro"]
    registrada = SAIDA_REF.read_text(encoding="utf-8")
    resumo = (f"versão código {e['versao']} · registrada {reg['model_version']} · {len(e['atuais'])} vigiados · "
              f"{len(e['mudados'])} mudados · {len(e['novos'])} novos · {len(e['retirados'])} retirados · "
              f"referência {_numericas(registrada)} linhas de número ({SAIDA_REF.relative_to(RAIZ).as_posix()})")
    for rotulo in ("mudados", "novos", "retirados"):
        for arq in e[rotulo]:
            print(f"  {rotulo[:-1]}: {arq}")
    if _numericas(e["ref"]) == 0:
        print("  ⚠️ a referência não tem nenhuma linha de número — a catraca só vigia o código "
              f"(preencha {SCRIPT_REF} assim que existir a 1.ª conta do domínio)")
    if not e["ref_igual"]:
        diff = list(difflib.unified_diff(registrada.splitlines(), e["ref"].splitlines(), "registrada", "agora",
                                         lineterm="", n=0))
        saiu = sum(1 for l in diff if l.startswith("-") and not l.startswith("---"))
        entrou = sum(1 for l in diff if l.startswith("+") and not l.startswith("+++"))
        print(f"  a referência difere: {saiu} linhas saíram, {entrou} entraram:")
        for linha in diff[:60]:
            print(f"    {linha}")
    if e["situacao"] == "VERSAO_SUBIDA" and e["ref_igual"]:
        print("  ⚠️ a versão subiu e a referência saiu IDÊNTICA: ou a mudança não é de modelo (então é PROVA — volte "
              "MODEL_VERSION), ou a referência não cobre o que mudou (acrescente o caso que mostra a mudança)")
    mensagens = {
        "OK": "CATRACA: OK — ",
        "PROVA": "CATRACA: PROVA PENDENTE — a referência saiu IDÊNTICA; registre: python scripts/catraca.py registrar --prova — ",
        "VERSAO_EXIGIDA": ("CATRACA: VERSÃO EXIGIDA — a referência MUDOU com o código do modelo; suba MODEL_VERSION em "
                           "core/versao_modelo.py e registre: python scripts/catraca.py registrar --versao — "),
        "VERSAO_SUBIDA": "CATRACA: VERSÃO SUBIDA, falta registrar: python scripts/catraca.py registrar --versao — ",
        "VERSAO_INVALIDA": "CATRACA: VERSÃO INVÁLIDA — MODEL_VERSION só sobe de 1 em 1 a partir da registrada — ",
        "REFERENCIA": ("CATRACA: REFERÊNCIA MUDOU — só o script da referência mudou; leve o diff à DECISOES e registre: "
                       "python scripts/catraca.py registrar --referencia — "),
        "DERIVA": ("CATRACA: DERIVA — nenhum vigiado mudou e o número mudou (uma biblioteca, a plataforma, um "
                   "não-determinismo): INVESTIGAR antes de tudo; se é legítimo, suba MODEL_VERSION e registre --versao — "),
    }
    print(mensagens[e["situacao"]] + resumo)
    return 0 if e["situacao"] == "OK" else 1


def registrar(tipo: str) -> int:
    e = estado()
    reg = e["registro"]
    exigida = {"prova": "PROVA", "versao": "VERSAO_SUBIDA", "referencia": "REFERENCIA"}[tipo]
    if e["situacao"] != exigida:
        print(f"CATRACA: RECUSADO — registrar {tipo.upper()} exige a situação {exigida} (situação: {e['situacao']}); "
              "rode: python scripts/catraca.py verificar")
        return 1
    reg["historico"].append({"data": dt.date.today().isoformat(), "tipo": tipo.upper(), "head_antes": _head(),
                             "versao": e["versao"], "mudados": e["mudados"], "novos": e["novos"],
                             "retirados": e["retirados"], "referencia_igual": e["ref_igual"]})
    reg["vigiados"] = e["atuais"]
    reg["model_version"] = e["versao"]
    _gravar(reg, e["ref"])
    print(f"CATRACA: registrada {tipo.upper()} — versão {e['versao']} · {len(e['atuais'])} vigiados · "
          f"referência {_numericas(e['ref'])} linhas de número")
    return 0


def iniciar() -> int:
    if REGISTRO.exists():
        print(f"CATRACA: RECUSADO — {REGISTRO.relative_to(RAIZ).as_posix()} já existe")
        return 1
    reg = {"model_version": versao_no_codigo(), "padroes": PADROES, "vigiados": hashes(PADROES),
           "historico": [{"data": dt.date.today().isoformat(), "tipo": "INICIO", "head_antes": _head()}]}
    _gravar(reg, referencia())
    print(f"CATRACA: iniciada — versão {reg['model_version']} · {len(reg['vigiados'])} vigiados")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("iniciar")
    sub.add_parser("verificar")
    r = sub.add_parser("registrar")
    g = r.add_mutually_exclusive_group(required=True)
    g.add_argument("--prova", action="store_true")
    g.add_argument("--versao", action="store_true")
    g.add_argument("--referencia", action="store_true")
    a = p.parse_args()
    if a.cmd == "iniciar":
        return iniciar()
    if a.cmd == "verificar":
        return verificar()
    return registrar("prova" if a.prova else "versao" if a.versao else "referencia")


if __name__ == "__main__":
    sys.exit(main())
