"""Um duto flexível com os dados de todas as camadas, para as réguas. As medidas são de exemplo: nenhuma é de um fabricante."""
from __future__ import annotations

import copy
from typing import Any

D = 0.1524                             # o menor diâmetro interno da carcaça [m]

TIRA = {"forma": "tira", "espessura": 1.0, "largura": 44.0, "passo": 16.0, "entradas": 1, "folga": 3.0, "folga_min": 2.0, "folga_max": 4.5, "r_gancho": 0.8,
        "r_alma": 1.0, "r_fundo": 0.8, "angulo_alma": 75.0, "sentido": "direita", "frente": "gancho", "material": "AISI 316L"}


def fitas(sentidos: tuple[str, ...], material: str, **outros: Any) -> dict[str, Any]:
    return {"forma": "fitas", "n": 1, "largura": 60.0, "espessura": 0.5, "sobreposicao": 8.0, "plies": [{"angulo": None, "sentido": s} for s in sentidos],
            "tecido": "unidirecional", "fibras": 0.0, "material": material, **outros}


def fios(n: int, sentido: str, **outros: Any) -> dict[str, Any]:
    return {"forma": "fios", "n": n, "largura": 12.0, "angulo": 30.0, "avanco": None, "sentido": sentido, "material": "aço", **outros}


def perfis(perfil: str, **outros: Any) -> dict[str, Any]:
    return {"forma": "perfis", "perfil": perfil, "n": 2, "largura": 14.0, "aba": None, "angulo": None, "avanco": 30.0, "folga": None, "sentido": "esquerda",
            "material": "aço", **outros}


Z = perfis("z", aba=2.6, avanco=20.0, folga=1.0, sentido="direita")
CAPA = {"forma": "extrudada", "material": "PVDF", "subcamadas": [{"espessura": e, "material": "PVDF"} for e in (1.5, 5.0, 1.5)]}

# de dentro para fora, como o projeto as guarda; a última, sem dados
_CAMADAS = (("carcaca", 5.5, TIRA), ("barreira_pressao", 8.0, CAPA), ("armadura_pressao", 6.2, Z), ("armadura_pressao", 5.0, perfis("retangular")),
            ("fita_antidesgaste", 2.0, fitas(("direita", "esquerda"), "PA")), ("armadura_tracao", 4.0, fios(46, "direita")),
            ("fita_antidesgaste", 2.0, fitas(("direita", "esquerda"), "PA")), ("armadura_tracao", 4.0, fios(50, "esquerda")),
            ("antiflambagem", 1.0, fitas(("direita",), "aramida", n=2)), ("capa_externa", 9.0, None))


def camadas() -> list[dict[str, Any]]:
    """Uma cópia, que se pode mudar."""
    return [{"tipo": tipo, "espessura_mm": e, **({} if dados is None else {"dados": copy.deepcopy(dados)})} for tipo, e, dados in _CAMADAS]


def entradas(**outras: Any) -> dict[str, Any]:
    """As de um riser com estas camadas."""
    return {"fonte": "catenaria", "pontos": [], "h": 1000.0, "theta": 10.0, "passo": 50.0, "r_do_perfil": False, "camadas": camadas(), **outras}
