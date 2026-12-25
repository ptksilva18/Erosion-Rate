"""As entradas da PAREDE QUE RECUA (dentro das da análise de CFD, a chave «recuo») e os valores iniciais delas.

  ligado      se a análise tem a conta da parede que recua (core/cfd/recuo.py); desligada, a erosão vale para a geometria de projeto, sem tempo
  horizonte   até quando a conta vai, com a vazão de areia da análise de erosão de baixo [anos]
  por         o que fixa o tamanho das etapas: o NÚMERO delas ou o PASSO, o recuo que nenhum lugar da parede passa numa etapa
  etapas      quantas etapas iguais, com o NÚMERO
  passo       o maior recuo de cada etapa, com o PASSO, em alturas da primeira célula da malha
  maximo      o máximo de etapas, com o PASSO: cada uma depois da primeira é uma simulação inteira
  espessura   a da parede do tubo [mm]; None = não dada, e a conta só diz quanto a parede perde. Com ela, a conta acaba quando a parede fura

A espessura não tem valor inicial: ela é do projeto do tubo, e o programa não sugere uma.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from core.dnv import entradas as en
from core.dnv.avisos import ErroEntrada

NUMERO, PASSO = POR = ("numero", "passo")
FAIXAS = {"horizonte": (1.0e-4, 1000.0), "passo": (0.01, 1000.0)}      # a chave: (o mínimo, o máximo)
ETAPAS = (1, 200)
CHAVES = ("ligado", "horizonte", "por", "etapas", "passo", "maximo", "espessura")


@dataclass(frozen=True)
class CasoRecuo:
    ligado: bool = False
    horizonte: float = 10.0
    por: str = NUMERO
    etapas: int = 5
    passo: float = 1.0
    maximo: int = 20
    espessura: float | None = None

    @property
    def da_conta(self) -> tuple[Any, ...]:
        """O que muda a conta; o que a outra maneira de fixar as etapas usaria fica de fora."""
        das_etapas = (self.etapas,) if self.por == NUMERO else (self.passo, self.maximo)
        return self.horizonte, self.por, *das_etapas, self.espessura

    def para_dict(self) -> dict[str, Any]:
        return asdict(self)


def validar(bruto: Any) -> CasoRecuo:
    """As entradas guardadas (JSON) → CasoRecuo, ou ErroEntrada com o campo e o motivo."""
    if not isinstance(bruto, dict):
        raise ErroEntrada("erro.analise.opcao", campo="recuo", valor=type(bruto).__name__)
    en.exatas(bruto, CHAVES)
    lidos: dict[str, Any] = {chave: _na_faixa(chave, en.numero(bruto, chave), *faixa) for chave, faixa in FAIXAS.items()}
    for chave in ("etapas", "maximo"):
        if isinstance(bruto[chave], bool) or not isinstance(bruto[chave], int):
            raise ErroEntrada("erro.analise.opcao", campo=chave, valor=str(bruto[chave]))
        lidos[chave] = _na_faixa(chave, bruto[chave], *ETAPAS)
    if not isinstance(bruto["ligado"], bool):
        raise ErroEntrada("erro.analise.opcao", campo="ligado", valor=str(bruto["ligado"]))
    espessura = None if bruto["espessura"] is None else en.numero(bruto, "espessura")
    if espessura is not None and not espessura > 0.0:
        raise ErroEntrada("erro.nao_positivo", nome="espessura", valor=espessura)
    return CasoRecuo(ligado=bruto["ligado"], por=en.opcao(bruto, "por", POR), espessura=espessura, **lidos)


def _na_faixa(chave: str, valor: Any, minimo: float, maximo: float) -> Any:
    if not minimo <= valor <= maximo:
        raise ErroEntrada("erro.fora_do_dominio", nome=chave, valor=valor, minimo=minimo, maximo=maximo)
    return valor
