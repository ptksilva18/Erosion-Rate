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

UMA REFERÊNCIA POR SISTEMA (D-2026-12-17-5). As funções da biblioteca matemática do C (sin, exp, …) não são
iguais em todo sistema: no Windows, sin(radians(45)) sai 1 ulp acima do valor corretamente arredondado que o
Linux dá (medição `arquivos/261217_ulp_sin_windows.py`, BUGS.md §3). Cada sistema (`sys.platform`) tem então a
sua referência, comparada AO BYTE como antes. O sistema que registra PROVA, VERSÃO ou REFERÊNCIA é o CANÔNICO
daquele estado; os outros ficam PENDENTES e se registram com `registrar --plataforma`, que só aceita se a
saída deles tiver o MESMO texto da canônica e números que difiram no máximo LIMITE_RELATIVO_PLATAFORMA
(relativo) — a diferença de último bit; uma mudança de modelo é ordens de grandeza maior e é recusada.
  PLATAFORMA — a referência deste sistema não existe ou é de outro estado do código ⇒ `registrar --plataforma`.

Uso:
  python scripts/catraca.py iniciar                  uma vez, na fundação
  python scripts/catraca.py verificar                antes de CADA commit de código (exit 0 = coerente)
  python scripts/catraca.py registrar --prova        o código do modelo mudou, a referência não
  python scripts/catraca.py registrar --versao       a referência mudou e MODEL_VERSION subiu 1
  python scripts/catraca.py registrar --referencia   só o script da referência mudou
  python scripts/catraca.py registrar --plataforma   a referência DESTE sistema, contra a canônica
A referência precisa rodar em segundos e ser determinista (nada de data, hora, caminho absoluto).
"""
from __future__ import annotations

import argparse
import ast
import datetime as dt
import difflib
import hashlib
import json
import math
import os
import re
import struct
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PASTA_GATES = RAIZ / "tests" / "baselines" / "gates"
REGISTRO = PASTA_GATES / "catraca.json"
VERSAO = RAIZ / "core" / "versao_modelo.py"
SCRIPT_REF = "scripts/catraca_referencia.py"
PADROES = ["core/**/*.py", SCRIPT_REF]
# o sistema; CATRACA_PLATAFORMA existe SÓ para a régua simular outro sistema numa cópia temporária do repositório
PLATAFORMA = os.environ.get("CATRACA_PLATAFORMA", sys.platform)
PLATAFORMA_LEGADA = "linux"  # a referência da fundação e da 1.ª frente foi registrada no Linux
LIMITE_RELATIVO_PLATAFORMA = 1.0e-12
NUMERO = re.compile(r"[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?")


def saida_ref(plataforma: str = PLATAFORMA) -> Path:
    """O arquivo da referência de um sistema. O Linux guarda o nome da fundação."""
    nome = "catraca_referencia.txt" if plataforma == PLATAFORMA_LEGADA else f"catraca_referencia_{plataforma}.txt"
    return PASTA_GATES / nome


SAIDA_REF = saida_ref()  # o deste sistema (quem lia o nome antigo continua achando a referência local)


def versao_no_codigo() -> int:
    for no in ast.walk(ast.parse(VERSAO.read_text(encoding="utf-8"))):
        if isinstance(no, ast.Assign) and any(getattr(t, "id", "") == "MODEL_VERSION" for t in no.targets):
            return int(ast.literal_eval(no.value))
    raise SystemExit(f"CATRACA: MODEL_VERSION não achada em {VERSAO}")


def hashes(padroes: list[str]) -> dict[str, str]:
    arquivos = sorted({p for padrao in padroes for p in RAIZ.glob(padrao) if p.is_file()})
    return {p.relative_to(RAIZ).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in arquivos}


def selo(vigiados: dict[str, str]) -> str:
    """O sha256 do conjunto de vigiados registrado — diz a QUE estado do código uma referência pertence."""
    return hashlib.sha256(json.dumps(vigiados, sort_keys=True).encode("utf-8")).hexdigest()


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


def _plataformas(reg: dict) -> dict[str, dict]:
    """As referências registradas por sistema. Um registro anterior a D-2026-12-17-5 não tem a chave: a
    referência dele é a do Linux, do estado registrado."""
    if "plataformas" in reg:
        return reg["plataformas"]
    return {PLATAFORMA_LEGADA: {"selo": selo(reg["vigiados"]), "model_version": reg["model_version"]}}


def _canonica(reg: dict) -> str:
    return reg.get("plataforma_canonica", PLATAFORMA_LEGADA)


def _gravar_registro(reg: dict) -> None:
    PASTA_GATES.mkdir(parents=True, exist_ok=True)
    REGISTRO.write_text(json.dumps(reg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def _gravar(reg: dict, saida: str, plataforma: str = PLATAFORMA) -> None:
    _gravar_registro(reg)
    saida_ref(plataforma).write_text(saida, encoding="utf-8", newline="\n")


def _numericas(texto: str) -> int:
    return sum(1 for l in texto.splitlines() if l.strip() and not l.lstrip().startswith("#"))


def _ulps(a: float, b: float) -> int:
    def ordenado(x: float) -> int:
        i = struct.unpack("<q", struct.pack("<d", x))[0]
        return i if i >= 0 else -(i & 0x7FFFFFFFFFFFFFFF)
    return abs(ordenado(a) - ordenado(b))


def comparar_plataformas(canonica: str, local: str, limite: float = LIMITE_RELATIVO_PLATAFORMA) -> dict:
    """Compara a referência de outro sistema com a canônica: o texto (tudo o que não é número) tem de ser
    IGUAL, e cada número diferente só pode diferir até `limite` (relativo). Devolve a contagem e o pior caso."""
    linhas_c, linhas_l = canonica.splitlines(), local.splitlines()
    problemas: list[str] = []
    diferentes, pior_rel, pior_ulps, comparados = 0, 0.0, 0, 0
    if len(linhas_c) != len(linhas_l):
        problemas.append(f"número de linhas: canônica {len(linhas_c)} · este sistema {len(linhas_l)}")
    for n, (lc, ll) in enumerate(zip(linhas_c, linhas_l), start=1):
        if NUMERO.sub("#", lc) != NUMERO.sub("#", ll):
            problemas.append(f"linha {n}: o texto difere — {lc!r} × {ll!r}")
            continue
        for tc, tl in zip(NUMERO.findall(lc), NUMERO.findall(ll)):
            comparados += 1
            if tc == tl:
                continue
            a, b = float(tc), float(tl)
            if not (math.isfinite(a) and math.isfinite(b)):
                problemas.append(f"linha {n}: número não finito — {tc} × {tl}")
                continue
            diferentes += 1
            escala = max(abs(a), abs(b))
            rel = abs(a - b) / escala if escala > 0.0 else 0.0
            pior_rel, pior_ulps = max(pior_rel, rel), max(pior_ulps, _ulps(a, b))
            if rel > limite:
                problemas.append(f"linha {n}: {tc} × {tl} — diferença relativa {rel:.3e} > {limite:.0e}")
    return {"ok": not problemas, "comparados": comparados, "diferentes": diferentes, "pior_relativa": pior_rel,
            "pior_ulps": pior_ulps, "problemas": problemas}


def estado() -> dict:
    """O diagnóstico completo (as réguas usam): mudados, novos, retirados, a referência, a versão, o sistema."""
    if not REGISTRO.exists():
        raise SystemExit(f"CATRACA: não iniciada — falta {REGISTRO.relative_to(RAIZ).as_posix()}; rode uma vez: "
                         "python scripts/catraca.py iniciar")
    reg = json.loads(REGISTRO.read_text(encoding="utf-8"))
    atuais = hashes(reg["padroes"])
    antigos = reg["vigiados"]
    mudados = sorted(k for k in atuais.keys() & antigos.keys() if atuais[k] != antigos[k])
    novos, retirados = sorted(atuais.keys() - antigos.keys()), sorted(antigos.keys() - atuais.keys())
    tocados = set(mudados) | set(novos) | set(retirados)
    modelo_tocado = bool(tocados - {SCRIPT_REF})
    versao = versao_no_codigo()
    ref = referencia()
    plataformas = _plataformas(reg)
    canonica = _canonica(reg)
    deste = plataformas.get(PLATAFORMA)
    arquivo = saida_ref(PLATAFORMA)
    base = {"registro": reg, "atuais": atuais, "mudados": mudados, "novos": novos, "retirados": retirados,
            "versao": versao, "ref": ref, "plataforma": PLATAFORMA, "canonica": canonica, "arquivo_ref": arquivo}
    pendente = deste is None or deste["selo"] != selo(antigos) or not arquivo.exists()
    if pendente:
        arquivo_canonico = saida_ref(canonica)
        if PLATAFORMA == canonica or not arquivo_canonico.exists():
            raise SystemExit(f"CATRACA: a referência canônica ({canonica}) falta em "
                             f"{arquivo_canonico.relative_to(RAIZ).as_posix()} — o registro está incompleto")
        registrada = arquivo_canonico.read_text(encoding="utf-8")
        comparacao = comparar_plataformas(registrada, ref)
        situacao = "PLATAFORMA" if not tocados and versao == reg["model_version"] else "PLATAFORMA_COM_MUDANCA"
        return {**base, "situacao": situacao, "ref_igual": ref == registrada, "registrada": registrada,
                "comparacao": comparacao}
    registrada = arquivo.read_text(encoding="utf-8")
    ref_igual = ref == registrada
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
    return {**base, "situacao": situacao, "ref_igual": ref_igual, "registrada": registrada}


def verificar() -> int:
    e = estado()
    reg = e["registro"]
    registrada = e["registrada"]
    resumo = (f"versão código {e['versao']} · registrada {reg['model_version']} · {len(e['atuais'])} vigiados · "
              f"{len(e['mudados'])} mudados · {len(e['novos'])} novos · {len(e['retirados'])} retirados · "
              f"sistema {e['plataforma']} (canônico {e['canonica']}) · "
              f"referência {_numericas(registrada)} linhas de número ({e['arquivo_ref'].relative_to(RAIZ).as_posix()})")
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
    if "comparacao" in e:
        c = e["comparacao"]
        print(f"  contra a canônica ({e['canonica']}): {c['comparados']} números comparados · {c['diferentes']} "
              f"diferentes · pior diferença relativa {c['pior_relativa']:.3e} ({c['pior_ulps']} ulps) · limite "
              f"{LIMITE_RELATIVO_PLATAFORMA:.0e}")
        for p in c["problemas"][:30]:
            print(f"    ✗ {p}")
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
        "PLATAFORMA_COM_MUDANCA": ("CATRACA: PLATAFORMA PENDENTE COM CÓDIGO MUDADO — a referência deste sistema não é "
                                   "do estado registrado e há vigiados mudados ou a versão mudou: registre a "
                                   "plataforma ANTES de mudar o código (volte a mudança, registre, refaça) — "),
    }
    if e["situacao"] == "PLATAFORMA":
        if e["comparacao"]["ok"]:
            mensagens["PLATAFORMA"] = (f"CATRACA: PLATAFORMA PENDENTE — a referência deste sistema ({e['plataforma']}) "
                                       "não está registrada para o estado atual; difere da canônica só no último bit; "
                                       "registre: python scripts/catraca.py registrar --plataforma — ")
        else:
            mensagens["PLATAFORMA"] = (f"CATRACA: PLATAFORMA DIVERGENTE — a saída deste sistema ({e['plataforma']}) NÃO "
                                       "é a canônica a menos do último bit: INVESTIGAR antes de tudo (não registre) — ")
    print(mensagens[e["situacao"]] + resumo)
    return 0 if e["situacao"] == "OK" else 1


def registrar(tipo: str) -> int:
    e = estado()
    reg = e["registro"]
    exigida = {"prova": "PROVA", "versao": "VERSAO_SUBIDA", "referencia": "REFERENCIA",
               "plataforma": "PLATAFORMA"}[tipo]
    if e["situacao"] != exigida:
        print(f"CATRACA: RECUSADO — registrar {tipo.upper()} exige a situação {exigida} (situação: {e['situacao']}); "
              "rode: python scripts/catraca.py verificar")
        return 1
    if tipo == "plataforma" and not e["comparacao"]["ok"]:
        print("CATRACA: RECUSADO — a saída deste sistema difere da canônica além do último bit; rode: "
              "python scripts/catraca.py verificar")
        return 1
    entrada = {"data": dt.date.today().isoformat(), "tipo": tipo.upper(), "head_antes": _head(),
               "versao": e["versao"], "plataforma": PLATAFORMA, "mudados": e["mudados"], "novos": e["novos"],
               "retirados": e["retirados"], "referencia_igual": e["ref_igual"]}
    if tipo == "plataforma":
        c = e["comparacao"]
        entrada |= {"canonica": e["canonica"], "numeros_diferentes": c["diferentes"],
                    "pior_relativa": c["pior_relativa"], "pior_ulps": c["pior_ulps"]}
        plataformas = dict(_plataformas(reg))
        plataformas[PLATAFORMA] = {"selo": selo(reg["vigiados"]), "model_version": reg["model_version"]}
        reg["plataformas"] = plataformas
        reg.setdefault("plataforma_canonica", e["canonica"])
    else:
        reg["vigiados"] = e["atuais"]
        reg["model_version"] = e["versao"]
        # o sistema que registra é o canônico do estado novo; os outros ficam pendentes (--plataforma)
        reg["plataformas"] = {PLATAFORMA: {"selo": selo(e["atuais"]), "model_version": e["versao"]}}
        reg["plataforma_canonica"] = PLATAFORMA
    reg["historico"].append(entrada)
    _gravar(reg, e["ref"])
    print(f"CATRACA: registrada {tipo.upper()} — versão {e['versao']} · sistema {PLATAFORMA} · "
          f"{len(e['atuais'])} vigiados · referência {_numericas(e['ref'])} linhas de número "
          f"({saida_ref().relative_to(RAIZ).as_posix()})")
    return 0


def iniciar() -> int:
    if REGISTRO.exists():
        print(f"CATRACA: RECUSADO — {REGISTRO.relative_to(RAIZ).as_posix()} já existe")
        return 1
    vigiados = hashes(PADROES)
    reg = {"model_version": versao_no_codigo(), "padroes": PADROES, "vigiados": vigiados,
           "plataformas": {PLATAFORMA: {"selo": selo(vigiados), "model_version": versao_no_codigo()}},
           "plataforma_canonica": PLATAFORMA,
           "historico": [{"data": dt.date.today().isoformat(), "tipo": "INICIO", "head_antes": _head(),
                          "plataforma": PLATAFORMA}]}
    _gravar(reg, referencia())
    print(f"CATRACA: iniciada — versão {reg['model_version']} · sistema {PLATAFORMA} · {len(reg['vigiados'])} vigiados")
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
    g.add_argument("--plataforma", action="store_true")
    a = p.parse_args()
    if a.cmd == "iniciar":
        return iniciar()
    if a.cmd == "verificar":
        return verificar()
    tipo = "prova" if a.prova else "versao" if a.versao else "referencia" if a.referencia else "plataforma"
    return registrar(tipo)


if __name__ == "__main__":
    sys.exit(main())
