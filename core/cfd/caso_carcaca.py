"""A CARCAÇA EXATA NA MALHA de um duto flexível, desligada no começo: a parede da malha é então a do furo liso do menor diâmetro interno, com um aviso.
Ligada, as tiras intertravadas entram na malha com a forma delas, em hélice (core/cfd/carcaca/).

    exata      se elas entram
    camada     a carcaça, como uma camada de um riser (core/geometria/riser.py), quando a análise de base não a tem: a de um componente isolado, ou a de um
               riser sem as camadas. Num riser que as tem vale sempre a de lá. None = ainda não dada
    passos     o passo da carcaça ao longo do corte, (a distância do começo do alvo, positiva no sentido do escoamento [m]; o passo ali [mm]), do
               fabricante ou de uma análise estrutural feita fora; vazia = o passo da tira em todo ele (core/cfd/carcaca/passo.py)
    tamanho    o lado das faces na parede das tiras, em graus do arco de fora do gancho
    disco_mm   o diâmetro do disco em que a erosão se mede na parede delas, no lugar do que se conta em diâmetros do duto (core/cfd/caso_areia.py), que é
               largo como uma tira inteira; None = o que cobre a volta que olha para o escoamento, e só ela (MalhaComCarcaca.disco_da_tira)

A medida que falta sai dita na conta (core/cfd/carcaca/no_duto.py); nenhuma tem valor sugerido.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from core.dnv import entradas as en
from core.dnv.avisos import ErroEntrada
from core.geometria import riser
from core.geometria.camadas.dados import MAIOR_MM
from core.geometria.riser import CARCACA, Camada

FLEXIVEL = "flexivel"              # o componente da análise de erosão que tem carcaça
CHAVES = ("exata", "camada", "passos", "tamanho", "disco_mm")
CHAVES_PASSO = ("distancia", "passo")
TAMANHO = 15.0                     # seis faces no quarto de volta do gancho que recebe o escoamento
TAMANHO_MINIMO, TAMANHO_MAXIMO = 2.0, 45.0
PASSOS_MAXIMO, LONGE = 10_000, 1.0e5       # uma lista ou uma distância [m] digitada errada não pode prender o programa


@dataclass(frozen=True)
class CasoCarcaca:
    exata: bool = False
    camada: Camada | None = None
    passos: tuple[tuple[float, float], ...] = ()
    tamanho: float = TAMANHO
    disco_mm: float | None = None

    def para_dict(self) -> dict[str, Any]:
        return {"exata": self.exata, "camada": None if self.camada is None else self.camada.para_dict(),
                "passos": [dict(zip(CHAVES_PASSO, ponto)) for ponto in self.passos], "tamanho": self.tamanho,
                "disco_mm": self.disco_mm}


def _passos(brutos: Any) -> tuple[tuple[float, float], ...]:
    if not isinstance(brutos, list) or len(brutos) > PASSOS_MAXIMO:
        raise ErroEntrada("erro.analise.opcao", campo="passos", valor=type(brutos).__name__)
    lidos: list[tuple[float, float]] = []
    for numero, bruto in enumerate(brutos, start=1):
        if not isinstance(bruto, dict):
            raise ErroEntrada("erro.analise.opcao", campo="passos", valor=type(bruto).__name__)
        en.exatas(bruto, CHAVES_PASSO)
        distancia, passo = (en.numero(bruto, chave) for chave in CHAVES_PASSO)
        if abs(distancia) > LONGE:
            raise ErroEntrada("erro.cfd.carcaca_distancia", n=numero, valor=distancia, maximo=LONGE)
        if lidos and distancia <= lidos[-1][0]:
            raise ErroEntrada("erro.cfd.carcaca_ordem", n=numero, valor=distancia, anterior=lidos[-1][0])
        if not 0.0 < passo <= MAIOR_MM:
            raise ErroEntrada("erro.cfd.carcaca_passo", n=numero, valor=passo, maximo=MAIOR_MM)
        lidos.append((distancia, passo))
    return tuple(lidos)


def validar(bruto: Any) -> CasoCarcaca:
    """As entradas guardadas (JSON) → CasoCarcaca, ou ErroEntrada com o campo e o motivo."""
    if not isinstance(bruto, dict):
        raise ErroEntrada("erro.analise.opcao", campo="carcaca", valor=type(bruto).__name__)
    en.exatas(bruto, CHAVES)
    if not isinstance(bruto["exata"], bool):
        raise ErroEntrada("erro.analise.opcao", campo="exata", valor=str(bruto["exata"]))
    camada = None if bruto["camada"] is None else riser.camada(bruto["camada"], 1)
    if camada is not None and camada.tipo != CARCACA:
        raise ErroEntrada("erro.analise.opcao", campo="camada", valor=camada.tipo)
    tamanho = en.numero(bruto, "tamanho")
    if not TAMANHO_MINIMO <= tamanho <= TAMANHO_MAXIMO:
        raise ErroEntrada("erro.fora_do_dominio", nome="tamanho", valor=tamanho, minimo=TAMANHO_MINIMO, maximo=TAMANHO_MAXIMO)
    disco = None if bruto["disco_mm"] is None else en.numero(bruto, "disco_mm")
    if disco is not None and not disco > 0.0:
        raise ErroEntrada("erro.nao_positivo", nome="disco_mm", valor=disco)
    if disco is not None and disco > MAIOR_MM:
        raise ErroEntrada("erro.fora_do_dominio", nome="disco_mm", valor=disco, minimo=0.0, maximo=MAIOR_MM)
    return CasoCarcaca(bruto["exata"], camada, _passos(bruto["passos"]), tamanho, disco)
