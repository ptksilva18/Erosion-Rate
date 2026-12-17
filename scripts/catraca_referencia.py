"""A REFERÊNCIA da catraca: o caso canônico do modelo, com os números em precisão total (repr).

Enquanto o projeto não tem conta nenhuma, só o comentário sai (a catraca avisa que vigia só o código).
Assim que a 1.ª conta do domínio existir, ela entra aqui — o caso canônico, lido do acervo
(tests/baselines/fixture/), e cada número impresso com repr(): a catraca compara o texto ao byte.
Determinismo é obrigatório: nada de data, hora, caminho absoluto ou ordem de dicionário não fixada.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def main() -> None:
    print("# referência do modelo — nenhuma conta registrada ainda")
    # Exemplo (quando houver física):
    # from core.algum_modelo import calcular
    # resultado = calcular(caso_canonico())
    # for nome, valor in sorted(resultado.items()):
    #     print(f"{nome} = {valor!r}")


if __name__ == "__main__":
    main()
