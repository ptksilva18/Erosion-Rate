"""O que se escreve dos dados das camadas de um duto flexível (core/geometria/camadas/), na janela de uma delas, na tabela do riser, na legenda e nas
propriedades: os campos informados, as contas e o que falta."""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import asdict, fields
from typing import Any

from core.geometria.camadas import conferencia
from core.geometria.camadas import dados as dc
from core.geometria.camadas.dados import Dados
from core.geometria.camadas.medidas import Medida
from core.geometria.camadas.numeros import Numero, numeros
from core.geometria.riser import Camada
from gui.widgets.celulas import TextoDuplo, TradutorDuplo, juntar
from idiomas import Tradutor


def valor_da_conta(n: Numero, t: Tradutor) -> TextoDuplo:
    """O número com a unidade, e com todos os dígitos no exato."""
    return TextoDuplo(f"{t.numero(n.valor)} {n.unidade}", f"{n.valor!r} {n.unidade}")


def nome_da_conta(n: Numero, t: Tradutor) -> str:
    nome = t("ui.camada.conta." + n.chave)
    return nome if n.ply is None else t("ui.camada.de_ply", conta=nome, n=n.ply)


def conta(n: Numero, t: Tradutor) -> TextoDuplo:
    return TradutorDuplo(t)("ui.camada.linha", nome=nome_da_conta(n, t), valor=valor_da_conta(n, t))


def linhas_das_contas(d: float, camadas: Sequence[Camada], t: Tradutor) -> list[tuple[str, float, str, None]]:
    """As contas de todas, para a legenda de um desenho (a grandeza, o valor, a unidade, a cor). `d`: o da base [m]."""
    saida: list[tuple[str, float, str, None]] = []
    for i, (camada, medida) in enumerate(zip(camadas, conferencia.medir(d, camadas).camadas), start=1):
        saida += [(t("ui.camada.de_camada", n=i, camada=t("camada." + camada.tipo), conta=nome_da_conta(n, t)), n.valor, n.unidade, None)
                  for n in numeros(medida)]
    return saida


def contas_por_camada(d: float, camadas: Sequence[Camada], t: Tradutor) -> list[tuple[int, TextoDuplo]]:
    """As contas de cada camada que as tem, numa frase só, com o número dela, de 1."""
    por_camada = enumerate(conferencia.medir(d, camadas).camadas, start=1)
    return [(i, juntar([conta(n, t) for n in contas], "; ")) for i, contas in ((i, numeros(m)) for i, m in por_camada) if contas]


def _param(classe: type, chave: str) -> str:
    """O de um campo da forma ou, quando ela não o tem, o das partes dela."""
    da_forma = chave in {f.name for f in fields(classe)}
    return dc.param(classe if da_forma else dc.PARTES[classe][1], chave)


def faltam(medida: Medida, t: Tradutor) -> str:
    """Os campos que faltam, pelo nome."""
    nomes = [t("param." + _param(type(medida.dados), chave)) for chave in medida.faltam]
    return t("ui.camada.faltam", campos=", ".join(nomes))


def estado(medida: Medida | None, t: Tradutor) -> str:
    """O da coluna dos dados. None: há dados, e nenhum diâmetro onde os medir."""
    if medida is None:
        return t("ui.camada.estado.informados")
    if medida.dados is None:
        return t("ui.camada.estado.sem")
    return t("ui.camada.estado.faltam", n=len(medida.faltam)) if medida.faltam else t("ui.camada.estado.completos")


def _valor(campo: dc.Campo, valor: Any, t: Tradutor) -> TextoDuplo:
    if campo.especie == dc.OPCAO:
        texto = t("ui.camada.opcao." + valor)
        return TextoDuplo(texto, texto)
    if campo.especie in (dc.MM, dc.GRAUS):
        return TextoDuplo(f"{t.numero(valor)} {campo.especie}", f"{valor!r} {campo.especie}")
    return TextoDuplo(str(valor), str(valor))


def _campos(classe: type, valores: dict[str, Any], t: Tradutor) -> list[TextoDuplo]:
    return [TradutorDuplo(t)("ui.camada.linha", nome=t("param." + dc.param(classe, campo.chave)), valor=_valor(campo, valores[campo.chave], t))
            for campo in dc.CAMPOS[classe] if valores[campo.chave] not in (None, "")]


def informados(dados: Dados, t: Tradutor) -> TextoDuplo:
    """A forma e cada campo que o usuário deu, numa frase só; as partes, numeradas de dentro para fora."""
    classe, valores = type(dados), asdict(dados)
    saida = [TextoDuplo(t("ui.camada.forma." + dc.forma_de(dados)), t("ui.camada.forma." + dc.forma_de(dados))), *_campos(classe, valores, t)]
    if classe in dc.PARTES:
        nome, parte = dc.PARTES[classe]
        for i, uma in enumerate(valores[nome], start=1):
            dela = juntar(_campos(parte, uma, t), ", ")
            saida.append(TradutorDuplo(t)("ui.camada.parte", n=i, dados=dela))
    return juntar(saida, "; ")
