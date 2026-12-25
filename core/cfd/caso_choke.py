"""AS MEDIDAS DO CHOKE que a análise de erosão da galeria dele não tem, entradas da análise de CFD: as da guarnição (a gaiola e as janelas), as do furo e as da
saída. São do fabricante ou do usuário; nenhuma tem valor sugerido, e a que falta sai dita (`do_caso`). As que a análise de erosão tem valem dela: o diâmetro
da linha de entrada, o raio da gaiola por fora, a folga até o corpo e a altura da galeria (core/dnv/componentes/choke_galeria.py).

    altura        a da galeria, do piso ao teto [m]; None = a da análise de erosão, que é a altura efetiva, menor que a do corpo em alguns chokes
    d_furo        o diâmetro da gaiola por dentro, que é o do furo por onde o fluido sai [m]
    n_janelas     em cada fileira
    n_fileiras    uma em cima da outra
    d_janela      [m]
    passo         de uma fileira à seguinte, entre os meios delas [m]; só com mais de uma
    base          do piso da galeria ao meio da primeira fileira [m]; None = as fileiras no meio da altura
    giro          do lado por onde a linha chega ao meio de uma janela, em volta do eixo [°]
    abertura      a do obturador [m]: zero com a borda dele na borda de baixo da primeira fileira
    l_furo        do piso da galeria ao fim do furo [m]
    d_saida       o diâmetro da linha de saída [m]; None = o do furo
    alfa_saida    o meio ângulo do cone entre os dois [°]
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any

from core.cfd.guarnicao import Medidas
from core.dnv import entradas as en
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso

GALERIA = "choke_galeria"          # o componente da análise de erosão
CHAVES = ("altura", "d_furo", "n_janelas", "n_fileiras", "d_janela", "passo", "base", "giro", "abertura", "l_furo", "d_saida", "alfa_saida")
COMPRIMENTOS = ("altura", "d_furo", "d_janela", "passo", "base", "abertura", "l_furo", "d_saida")
MAIOR = 100.0                      # um comprimento digitado noutra unidade não pode prender o programa [m]
JANELAS_MINIMO, JANELAS_MAXIMO, FILEIRAS_MAXIMO = 2, 200, 50
ALFA_MINIMO, ALFA_MAXIMO = 1.0, 60.0
SEM_DEGRAU = 1.0e-9                # uma saída tão perto do diâmetro do furo [partes dele] é o mesmo tubo


@dataclass(frozen=True)
class CasoChoke:
    altura: float | None = None
    d_furo: float | None = None
    n_janelas: int | None = None
    n_fileiras: int = 1
    d_janela: float | None = None
    passo: float | None = None
    base: float | None = None
    giro: float = 0.0
    abertura: float | None = None
    l_furo: float | None = None
    d_saida: float | None = None
    alfa_saida: float | None = None

    def para_dict(self) -> dict[str, Any]:
        return asdict(self)

    @property
    def tem_cone(self) -> bool:
        return self.d_saida is not None and self.d_furo is not None and abs(self.d_saida / self.d_furo - 1.0) > SEM_DEGRAU

    @property
    def faltam(self) -> tuple[str, ...]:
        """As medidas que ainda não foram dadas, sem as quais não há domínio."""
        pedidas = ["d_furo", "n_janelas", "d_janela", "abertura", "l_furo"]
        pedidas += ["passo"] if self.n_fileiras > 1 else []
        pedidas += ["alfa_saida"] if self.tem_cone else []
        return tuple(chave for chave in CHAVES if chave in pedidas and getattr(self, chave) is None)


@dataclass(frozen=True)
class Choke:
    """Um choke com todas as medidas, como o domínio o vê."""

    medidas: Medidas
    d_saida: float                 # [m]
    cone: float                    # o comprimento do cone entre o furo e a linha de saída [m]; 0 sem ele


def do_caso(caso: Caso, c: CasoChoke) -> Choke:
    """O da análise de erosão da galeria, `caso`; ErroEntrada quando falta uma medida."""
    if c.faltam:
        raise ErroEntrada("erro.cfd.choke_falta", param="choke_" + c.faltam[0], n=len(c.faltam))
    altura = caso.h_galeria if c.altura is None else c.altura
    passo = c.passo if c.n_fileiras > 1 else 0.0
    base = (altura - (c.n_fileiras - 1) * passo) / 2.0 if c.base is None else c.base
    medidas = Medidas(d=caso.d, raio_gaiola=caso.r_galeria, folga=caso.folga, altura=altura, raio_furo=c.d_furo / 2.0, n_janelas=c.n_janelas,
                      n_fileiras=c.n_fileiras, d_janela=c.d_janela, passo=passo, base=base, abertura=c.abertura, comprimento_furo=c.l_furo,
                      giro=math.radians(math.remainder(c.giro, 360.0)))          # de −180° a 180°: a mesma janela, com as linhas da malha em volta da entrada
    if not c.tem_cone:
        return Choke(medidas, c.d_furo, 0.0)
    return Choke(medidas, c.d_saida, abs(c.d_saida - c.d_furo) / 2.0 / math.tan(math.radians(c.alfa_saida)))


def _inteiro(bruto: dict[str, Any], chave: str, minimo: int, maximo: int) -> int:
    valor = bruto[chave]
    if isinstance(valor, bool) or not isinstance(valor, int) or not minimo <= valor <= maximo:
        raise ErroEntrada("erro.fora_do_dominio", nome=chave, valor=valor, minimo=minimo, maximo=maximo)
    return valor


def _faixa(bruto: dict[str, Any], chave: str, minimo: float, maximo: float) -> float:
    valor = en.numero(bruto, chave)
    if not minimo <= valor <= maximo:
        raise ErroEntrada("erro.fora_do_dominio", nome=chave, valor=valor, minimo=minimo, maximo=maximo)
    return valor


def validar(bruto: Any) -> CasoChoke:
    """As entradas guardadas (JSON) → CasoChoke, ou ErroEntrada com o campo e o motivo."""
    if not isinstance(bruto, dict):
        raise ErroEntrada("erro.analise.opcao", campo="choke", valor=type(bruto).__name__)
    en.exatas(bruto, CHAVES)
    lidos: dict[str, Any] = {}
    for chave in COMPRIMENTOS:
        lidos[chave] = None if bruto[chave] is None else _faixa(bruto, chave, 0.0, MAIOR)
        if lidos[chave] == 0.0:
            raise ErroEntrada("erro.nao_positivo", nome=chave, valor=0.0)
    janelas = None if bruto["n_janelas"] is None else _inteiro(bruto, "n_janelas", JANELAS_MINIMO, JANELAS_MAXIMO)
    alfa = None if bruto["alfa_saida"] is None else _faixa(bruto, "alfa_saida", ALFA_MINIMO, ALFA_MAXIMO)
    return CasoChoke(n_janelas=janelas, n_fileiras=_inteiro(bruto, "n_fileiras", 1, FILEIRAS_MAXIMO), giro=_faixa(bruto, "giro", 0.0, 360.0),
                     alfa_saida=alfa, **lidos)
