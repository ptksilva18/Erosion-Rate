"""AS LINHAS DAS EQUAÇÕES DO USUÁRIO na aba Results e no relatório: cada uma com o número que ela dá, com a aba em que se vê quando ela não é um número só,
ou com o que ela tem de errado."""
from __future__ import annotations

from collections.abc import Mapping

import numpy as np

from core.cfd import numero_equacao
from core.cfd.variaveis import catalogo_cfd
from core.dnv.avisos import ErroEntrada
from core.equacoes.catalogo import Catalogo, Lugar
from core.equacoes.equacao import Conferida, Equacao
from core.equacoes.erros import ErroEquacao
from gui.widgets.formatacao import texto_motivo
from idiomas import Tradutor

Linhas = list[tuple[str, float | str]]


def linhas(equacoes: list[tuple[Equacao, Conferida | ErroEquacao]], numeros: Mapping[tuple[str, Lugar], float | ErroEntrada] | ErroEntrada | None,
           catalogo: Catalogo, t: Tradutor, com_expressao: bool = False) -> Linhas:
    """`catalogo`: o da análise; `numeros`: os que se conseguiram, o erro que não deixou calcular nenhum, ou None enquanto se calculam; `com_expressao`: o
    nome leva o texto dela, para quem lê só o papel."""
    saida: Linhas = []
    for e, c in equacoes:
        nome = t("ui.cfd.eq.com_expressao", nome=e.nome, expressao=e.expressao) if com_expressao else e.nome
        if not isinstance(c, Conferida):
            saida.append((nome, texto_motivo(c, t)))
            continue
        com_unidade = f"{nome} [{c.nome_da_unidade}]" if c.nome_da_unidade else nome
        lugares = numero_equacao.lugares_de(c)
        if not lugares:
            saida.append((com_unidade, t("ui.cfd.eq.no_modelo" if c.tipo.pontos else "ui.cfd.eq.nos_graficos")))
        for lugar in lugares:
            chave = _de_onde(c, lugar, catalogo)
            saida.append((com_unidade if chave is None else t(chave, nome=com_unidade), _valor(numeros, (e.nome, lugar), t)))
    return saida


def _de_onde(c: Conferida, lugar: Lugar, catalogo: Catalogo) -> str | None:
    """O que diz de que sequência o número é, ou, numa análise com o escoamento no tempo, se é o do permanente ou a média no tempo; None quando só há um."""
    if lugar is Lugar.ITERACOES:
        return "ui.cfd.eq.nas_iteracoes"
    if lugar is Lugar.TEMPO:
        return "ui.cfd.eq.media_no_tempo" if Lugar.TEMPO in c.tipo.muda else "ui.cfd.eq.no_tempo"
    return "ui.cfd.eq.no_permanente" if catalogo_cfd.do_permanente(c.arvore, catalogo) else None


def _valor(numeros: Mapping[tuple[str, Lugar], float | ErroEntrada] | ErroEntrada | None, chave: tuple[str, Lugar], t: Tradutor) -> float | str:
    if numeros is None:
        return t("ui.cfd.eq.calculando")
    if isinstance(numeros, ErroEntrada):
        return texto_motivo(numeros, t)
    if chave not in numeros:
        return t("ui.cfd.eq.sem_escoamento_no_tempo" if chave[1] is Lugar.TEMPO else "ui.cfd.eq.sem_escoamento")
    numero = numeros[chave]
    if isinstance(numero, ErroEntrada):
        return texto_motivo(numero, t)
    return t("ui.cfd.eq.sem_valor") if np.isnan(numero) else numero
