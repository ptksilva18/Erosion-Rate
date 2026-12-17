"""A REFERÊNCIA da catraca: os casos do acervo (tests/baselines/fixture/casos_dnv.json) — os de validação da
DNV-RP-O501, os 12 da Tabela E-4 e os canônicos de cada componente — pelo executor do domínio, com TODOS os
números em precisão total (repr): as três saídas, cada intermediário e os avisos com os seus parâmetros.
A catraca compara este texto ao byte. Determinismo: nada de data, hora, caminho absoluto; a ordem é a do acervo
e a dos intermediários (a ordem em que o modelo os anota).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from core.dnv.caso import Caso  # noqa: E402
from core.dnv.executor import calcular  # noqa: E402

ACERVO = RAIZ / "tests" / "baselines" / "fixture" / "casos_dnv.json"


def casos_do_acervo() -> list[tuple[str, Caso]]:
    dados = json.loads(ACERVO.read_text(encoding="utf-8"))
    casos = [(c["nome"], Caso.de_dict(c["caso"])) for c in dados["validacao"]]
    e4 = dados["tabela_e4"]
    for linha in e4["linhas"]:
        valores = dict(zip(e4["colunas"], linha))
        bruto = dict(e4["comum"], v_ls=valores["v_ls"], v_gs=valores["v_gs"], rho_l=valores["rho_m"],
                     rho_g=valores["rho_m"], mu_l=valores["mu_m"], mu_g=valores["mu_m"])
        casos.append((f"E-4_caso_{valores['caso']}", Caso.de_dict(bruto)))
    casos += [(c["nome"], Caso.de_dict(c["caso"])) for c in dados["canonicos"]]
    return casos


def main() -> None:
    print("# referência do modelo — os casos do acervo tests/baselines/fixture/casos_dnv.json, números em repr")
    for nome, caso in casos_do_acervo():
        r = calcular(caso)
        print(f"[{nome}] componente = {r.componente}")
        print(f"[{nome}] e_lm_mm_ton = {r.e_lm_mm_ton!r}")
        print(f"[{nome}] e_ly_mm_ano = {r.e_ly_mm_ano!r}")
        print(f"[{nome}] e_mm = {r.e_mm!r}")
        for chave, inter in r.intermediarios.items():
            print(f"[{nome}] {chave} = {inter.valor!r} {inter.unidade} ({inter.equacao})")
        for aviso in r.avisos:
            params = ", ".join(f"{k}={v!r}" for k, v in sorted(aviso.params.items()))
            print(f"[{nome}] aviso {aviso.chave} ({params})")


if __name__ == "__main__":
    main()
