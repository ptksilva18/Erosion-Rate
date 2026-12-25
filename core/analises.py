"""As ANÁLISES do projeto: cada cálculo que o usuário faz vira um objeto guardado no projeto, em cadeia.

Por quê (D-2026-12-18-5): o dono quer que cada análise realizada fique na árvore do projeto, editável, e que um tipo
novo de análise (a rota da fase 3, o flexível da fase 4, um CFD futuro) entre como mais um item, sem mexer nos
outros. Por isso há um REGISTRO de tipos: cada tipo diz como validar as entradas guardadas e como calcular.

O que vai ao arquivo: o tipo, o nome (vazio = o nome automático da tela), as ENTRADAS exatamente como o usuário as
deixou e as dependências (as análises de cima na cadeia). O resultado NÃO vai ao arquivo: abrir um projeto nunca
recalcula (core/projeto.py), e o estado de cada análise (calculada, desatualizada…) vale só na sessão.

Uma entrada que esta versão não lê (um caso inválido, um tipo de uma versão mais nova) fica INTACTA no projeto: o
estado diz o motivo e nada a apaga até o usuário a substituir ou apagar a análise.
"""
from __future__ import annotations

import copy
import math
import secrets
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from typing import Any

from core import parametros_campos, parametros_graficos
from core.cfd import caso_cfd
from core.cfd import dominio as cfd_dominio
from core.dnv import (
    choke_abertura,
    choke_diagnostico,
    ensaio_ajuste,
    executor,
    gestao_areia,
    material_alvo,
    sonda_inversa,
)
from core.dnv import riser as riser_dnv
from core.dnv import rota as rota_dnv
from core.dnv.avisos import Aviso, ErroEntrada
from core.dnv.caso import Caso
from core.dnv.resultado import Resultado
from core.geometria import arranjo
from core.geometria import riser as riser_geo
from core.geometria import rota as rota_geo

TIPO_EROSAO = "erosao"
TIPO_CHOKE = "choke_abertura"
TIPO_ROTA = "rota"
TIPO_RISER = "riser"
TIPO_ENSAIO = "ensaio_material"
TIPO_SONDA_INVERSA = "sonda_inversa"
TIPO_GESTAO = "gestao_areia"
TIPO_DIAGNOSTICO = "choke_diagnostico"
TIPO_CFD = "cfd"

# os estados de uma análise na sessão (os textos: «ui.analise.estado.<estado>» em idiomas/, por gui/main.py)
NAO_CALCULADA = "nao_calculada"
CALCULADA = "calculada"
DESATUALIZADA = "desatualizada"
ERRO_ENTRADA = "erro_entrada"
ERRO_CALCULO = "erro_calculo"
TIPO_DESCONHECIDO = "tipo_desconhecido"
ESTADOS = (NAO_CALCULADA, CALCULADA, DESATUALIZADA, ERRO_ENTRADA, ERRO_CALCULO, TIPO_DESCONHECIDO)

CHAVES_CHOKE = ("p1_bara", "p2_bara", "rho1_m", "rho2_m", "carga", "unidade")
TAMANHO_ID = 64  # o maior identificador aceito no arquivo (os do programa têm 16 caracteres)


@dataclass(frozen=True)
class TipoAnalise:
    """Um tipo de análise: `validar` leva as entradas guardadas (JSON) ao objeto do domínio, ou levanta
    ErroEntrada/TypeError; `calcular` faz a conta e devolve um resultado com `.avisos` (lista de Aviso).

    `base`: o tipo precisa de UMA análise de erosão de cima na cadeia (`depende_de`), CALCULADA, e `calcular`
    recebe também o Caso com que ela foi calculada — a rota (fase 3), o riser flexível (fase 4, com base num
    flexível), a vazão de areia pela sonda (com base numa sonda) e a gestão de areia (com base em qualquer componente
    que não a sonda).

    `bases`: no lugar de `base`, os tipos de análise que podem ser a de cima, e `calcular` recebe o objeto e o resultado
    dela, como ela foi calculada — a preparação do CFD (D-2026-12-22-3), com base numa rota, num riser ou num componente.

    A análise de EROSÃO depende de outra num caso só: o material do usuário com o K e o n de uma análise de ensaio de
    material do projeto (`Caso.usa_ensaio`, D-2026-12-21-7); `_erosao_com_ensaio` completa o caso com eles."""

    chave: str
    validar: Callable[[Any], Any]
    calcular: Callable[..., Any]
    base: bool = False
    bases: tuple[str, ...] = ()


def _validar_erosao(entradas: Any) -> Caso:
    if not isinstance(entradas, dict):
        raise TypeError(type(entradas).__name__)
    return Caso.de_dict(entradas)


def _validar_choke(entradas: Any) -> dict[str, Any]:
    """As entradas da abertura de choke: exatamente as seis chaves de `choke_abertura.calcular`, os números finitos
    e a unidade conhecida. Os limites físicos (P1 ≥ P2 > 0, ρ > 0) são do cálculo, que os recusa com ErroEntrada."""
    if not isinstance(entradas, dict):
        raise TypeError(type(entradas).__name__)
    faltam = [c for c in CHAVES_CHOKE if c not in entradas]
    sobram = sorted(c for c in entradas if c not in CHAVES_CHOKE)
    if faltam:
        raise ErroEntrada("erro.analise.campo_faltando", campo=faltam[0])
    if sobram:
        raise ErroEntrada("erro.caso_chave_desconhecida", chaves=", ".join(sobram))
    for chave in CHAVES_CHOKE[:-1]:
        valor = entradas[chave]
        if isinstance(valor, bool) or not isinstance(valor, (int, float)) or not math.isfinite(valor):
            raise ErroEntrada("erro.nao_finito", nome=chave, valor=valor)
    if entradas["unidade"] not in choke_abertura.UNIDADES_CARGA:
        raise ErroEntrada("erro.choke_unidade_desconhecida", chave=entradas["unidade"])
    return {c: (float(entradas[c]) if c != "unidade" else entradas[c]) for c in CHAVES_CHOKE}


TIPOS: dict[str, TipoAnalise] = {
    TIPO_EROSAO: TipoAnalise(TIPO_EROSAO, _validar_erosao, executor.calcular),
    TIPO_CHOKE: TipoAnalise(TIPO_CHOKE, _validar_choke, lambda e: choke_abertura.calcular(**e)),
    TIPO_ROTA: TipoAnalise(TIPO_ROTA, rota_geo.validar, rota_dnv.calcular, base=True),
    TIPO_RISER: TipoAnalise(TIPO_RISER, riser_geo.validar, riser_dnv.calcular, base=True),
    TIPO_ENSAIO: TipoAnalise(TIPO_ENSAIO, ensaio_ajuste.validar, ensaio_ajuste.calcular),
    TIPO_SONDA_INVERSA: TipoAnalise(TIPO_SONDA_INVERSA, sonda_inversa.validar, sonda_inversa.calcular, base=True),
    TIPO_GESTAO: TipoAnalise(TIPO_GESTAO, gestao_areia.validar, gestao_areia.calcular, base=True),
    TIPO_DIAGNOSTICO: TipoAnalise(TIPO_DIAGNOSTICO, choke_diagnostico.validar, choke_diagnostico.calcular),
    TIPO_CFD: TipoAnalise(TIPO_CFD, caso_cfd.validar, cfd_dominio.calcular, bases=(TIPO_ROTA, TIPO_RISER, TIPO_EROSAO)),
}


def novo_id() -> str:
    """Um identificador novo, estável no arquivo: 16 caracteres hexadecimais (64 bits aleatórios)."""
    return secrets.token_hex(8)


@dataclass
class Analise:
    id: str
    tipo: str
    nome: str = ""  # vazio = o nome automático (o tipo e, na erosão, o componente), na língua da tela
    entradas: Any = field(default_factory=dict)
    depende_de: list[str] = field(default_factory=list)
    extras: dict[str, Any] = field(default_factory=dict)  # as chaves que esta versão não conhece
    # o arranjo do desenho (core/geometria/arranjo.py): onde o usuário deixou os textos e as cotas. FORA das entradas:
    # mover um texto não desatualiza o cálculo. Vazio = a posição automática, e a chave não vai ao arquivo.
    desenho: dict[str, dict] = field(default_factory=dict)
    # os parâmetros da aba Charts (core/parametros_graficos.py): a faixa, os pontos, a espessura admissível… Também
    # FORA das entradas, e vazio = os valores iniciais da tela, sem a chave no arquivo.
    graficos: dict[str, Any] = field(default_factory=dict)
    # as faixas de cores dos campos do CFD na aba Model (core/parametros_campos.py). Também FORA das entradas, e vazio = as do começo.
    campos: dict[str, Any] = field(default_factory=dict)
    # a pasta em que a malha desta análise foi gerada (execucao/pastas.py: relativa ao projeto, quando está debaixo da pasta
    # dele). Vazia = nenhuma gerada, ou a pasta padrão. Também FORA das entradas, e a chave só vai ao arquivo com valor.
    pasta: str = ""

    def para_dict(self) -> dict[str, Any]:
        base = copy.deepcopy(self.extras)
        base.update({"id": self.id, "tipo": self.tipo, "nome": self.nome, "entradas": copy.deepcopy(self.entradas),
                     "depende_de": list(self.depende_de)})
        if self.desenho:
            base["desenho"] = copy.deepcopy(self.desenho)
        if self.graficos:
            base["graficos"] = copy.deepcopy(self.graficos)
        if self.campos:
            base["campos"] = copy.deepcopy(self.campos)
        if self.pasta:
            base["pasta"] = self.pasta
        return base

    @classmethod
    def de_dict(cls, bruto: Any) -> "Analise":
        """Recusa (ValueError com a CHAVE do erro e o campo) a estrutura errada; NÃO valida as entradas — uma
        entrada ilegível fica intacta e o estado diz o motivo."""
        if not isinstance(bruto, dict):
            raise ValueError("erro.projeto.analise", "analise")
        ident, tipo = bruto.get("id"), bruto.get("tipo")
        nome, depende = bruto.get("nome", ""), bruto.get("depende_de", [])
        if not isinstance(ident, str) or not ident or len(ident) > TAMANHO_ID:
            raise ValueError("erro.projeto.analise", "id")
        if not isinstance(tipo, str) or not tipo:
            raise ValueError("erro.projeto.analise", "tipo")
        if not isinstance(nome, str):
            raise ValueError("erro.projeto.analise", "nome")
        if "entradas" not in bruto:
            raise ValueError("erro.projeto.analise", "entradas")
        if not isinstance(depende, list) or not all(isinstance(d, str) for d in depende):
            raise ValueError("erro.projeto.analise", "depende_de")
        try:
            desenho = arranjo.validar(bruto.get("desenho", {}))
        except ValueError:
            raise ValueError("erro.projeto.analise", "desenho") from None
        try:
            graficos = parametros_graficos.validar(bruto.get("graficos", {}))
        except ValueError:
            raise ValueError("erro.projeto.analise", "graficos") from None
        try:
            campos = parametros_campos.validar(bruto.get("campos", {}))
        except ValueError:
            raise ValueError("erro.projeto.analise", "campos") from None
        pasta = bruto.get("pasta", "")
        if not isinstance(pasta, str) or "\0" in pasta:
            raise ValueError("erro.projeto.analise", "pasta")
        conhecidas = {"id", "tipo", "nome", "entradas", "depende_de", "desenho", "graficos", "campos", "pasta"}
        return cls(id=ident, tipo=tipo, nome=nome, entradas=copy.deepcopy(bruto["entradas"]),
                   depende_de=list(depende), extras={k: copy.deepcopy(v) for k, v in bruto.items()
                                                     if k not in conhecidas}, desenho=desenho, graficos=graficos,
                   campos=campos, pasta=pasta)


def nova(tipo: str, entradas: Any, nome: str = "") -> Analise:
    if tipo not in TIPOS:
        raise ValueError(f"tipo de análise desconhecido: {tipo!r}")
    return Analise(id=novo_id(), tipo=tipo, nome=nome, entradas=copy.deepcopy(entradas))


def duplicar(analise: Analise, existentes: Iterable[str] = ()) -> Analise:
    """A cópia com outro identificador e as MESMAS entradas, dependências, arranjo do desenho e parâmetros dos
    gráficos e dos campos; o nome volta ao automático, e a pasta da malha fica só com a original: duas análises na mesma pasta
    trocariam a malha uma da outra."""
    usados = set(existentes)
    ident = novo_id()
    while ident in usados:  # 64 bits: a repetição é improvável, mas não impossível
        ident = novo_id()
    return Analise(id=ident, tipo=analise.tipo, nome="", entradas=copy.deepcopy(analise.entradas),
                   depende_de=list(analise.depende_de), extras=copy.deepcopy(analise.extras),
                   desenho=copy.deepcopy(analise.desenho), graficos=copy.deepcopy(analise.graficos),
                   campos=copy.deepcopy(analise.campos))


def conferir_cadeia(analises: list[Analise]) -> None:
    """A cadeia é válida: identificadores únicos, cada dependência é OUTRA análise do projeto, sem ciclo.
    Levanta ValueError(chave, id) — o projeto (core/projeto.py) a transforma em ErroProjeto."""
    por_id: dict[str, Analise] = {}
    for analise in analises:
        if analise.id in por_id:
            raise ValueError("erro.projeto.id_repetido", analise.id)
        por_id[analise.id] = analise
    for analise in analises:
        for dep in analise.depende_de:
            if dep == analise.id or dep not in por_id:
                raise ValueError("erro.projeto.dependencia", analise.id)
    visitando, prontos = set(), set()

    def visitar(ident: str) -> None:
        if ident in prontos:
            return
        if ident in visitando:
            raise ValueError("erro.projeto.ciclo", ident)
        visitando.add(ident)
        for dep in por_id[ident].depende_de:
            visitar(dep)
        visitando.discard(ident)
        prontos.add(ident)

    for analise in analises:
        visitar(analise.id)


def dependentes(analises: list[Analise], ident: str) -> list[str]:
    """As análises que dependem de `ident`, direta ou indiretamente, na ordem da lista."""
    alcancados = {ident}
    mudou = True
    while mudou:
        mudou = False
        for analise in analises:
            if analise.id not in alcancados and any(d in alcancados for d in analise.depende_de):
                alcancados.add(analise.id)
                mudou = True
    return [a.id for a in analises if a.id in alcancados and a.id != ident]


# ---- a sessão: os cálculos feitos (não vão ao arquivo) -------------------------------------------------------
@dataclass
class Calculo:
    """Um cálculo feito na sessão: as entradas usadas (cópia), o resultado (ou None no erro), o texto-chave do erro,
    a VERSÃO (cresce a cada cálculo da sessão) e a versão de cada dependência quando ele foi feito.

    `objeto`: o que entrou na conta, já completo — na erosão com o material de um ensaio, o Caso com o K e o n dele, que
    as entradas guardadas não têm. Quem usa o caso calculado (as análises de baixo, os gráficos) o lê daqui."""

    entradas: Any
    resultado: Any
    erro: ErroEntrada | None
    versao: int
    versoes_dependencias: dict[str, int]
    objeto: Any = None

    @property
    def avisos(self) -> list[Aviso]:
        return list(getattr(self.resultado, "avisos", []) or [])


def caso_da_base(analise: Analise, calculos: dict[str, Calculo], por_id: dict[str, Analise]) -> Caso:
    """O Caso da análise de erosão de que um tipo com `base` depende, como ela foi CALCULADA. Recusa (ErroEntrada)
    a falta de base, mais de uma dependência, a base que não é de erosão e a base que não está calculada — a conta
    de cima tem de valer antes da de baixo (a janela principal a refaz primeiro, no Recalcular)."""
    return copy.deepcopy(_calculo_da_base(analise, (TIPO_EROSAO,), "erro.base.tipo", calculos, por_id).objeto)


def _calculo_da_base(analise: Analise, tipos: tuple[str, ...], erro_tipo: str, calculos: dict[str, Calculo],
                     por_id: dict[str, Analise]) -> Calculo:
    """O cálculo da única análise de cima, que tem de ser de um dos `tipos` (senão, `erro_tipo`) e estar calculada."""
    if not analise.depende_de:
        raise ErroEntrada("erro.base.sem_base")
    if len(analise.depende_de) != 1:
        raise ErroEntrada("erro.base.uma_so", n=len(analise.depende_de))
    base = por_id.get(analise.depende_de[0])
    if base is None or base.tipo not in tipos:
        raise ErroEntrada(erro_tipo)
    if estado(base, calculos, por_id) != CALCULADA:
        raise ErroEntrada("erro.base.nao_calculada")
    return calculos[base.id]


def ensaio_do_material(analise: Analise, calculos: dict[str, Calculo],
                       por_id: dict[str, Analise]) -> ensaio_ajuste.ResultadoEnsaio:
    """O resultado da análise de ensaio de que a de erosão tira o K e o n. Recusa (ErroEntrada) a falta dela, mais de uma
    dependência, a que não é de ensaio e a que não está calculada."""
    if not analise.depende_de:
        raise ErroEntrada("erro.material.sem_ensaio")
    if len(analise.depende_de) != 1:
        raise ErroEntrada("erro.material.um_ensaio", n=len(analise.depende_de))
    ensaio = por_id.get(analise.depende_de[0])
    if ensaio is None or ensaio.tipo != TIPO_ENSAIO:
        raise ErroEntrada("erro.material.ensaio_tipo")
    if estado(ensaio, calculos, por_id) != CALCULADA:
        raise ErroEntrada("erro.material.ensaio_nao_calculado")
    return calculos[ensaio.id].resultado


def caso_para_ver(analise: Analise, calculos: dict[str, Calculo], por_id: dict[str, Analise]) -> Caso:
    """O caso de uma análise de erosão que se lê, para o desenho e os gráficos: o que entrou na conta, se ela está
    calculada; senão, o guardado, com o K e o n do ensaio quando ele já está calculado. Sem o ensaio, o caso volta
    incompleto, e a conta que precisar do material diz por quê."""
    if estado(analise, calculos, por_id) == CALCULADA:
        return copy.deepcopy(calculos[analise.id].objeto)
    caso = _validar_erosao(copy.deepcopy(analise.entradas))
    if not caso.usa_ensaio:
        return caso
    try:
        return material_alvo.com_ensaio(caso, ensaio_do_material(analise, calculos, por_id))
    except ErroEntrada:
        return caso


def _erosao_com_ensaio(caso: Caso, analise: Analise, calculos: dict[str, Calculo],
                       por_id: dict[str, Analise]) -> tuple[Caso, Resultado]:
    """A conta de erosão com o K e o n do ensaio: o caso completo e o resultado, com os avisos do ensaio juntos (poucas
    velocidades, uma perda implausível: o que põe em dúvida o K põe em dúvida a erosão). O modelo que não usa o material
    calcula também sem o ensaio; com ele, o caso segue completo para as análises de baixo (a rota põe outros componentes
    no mesmo material)."""
    try:
        ensaio = ensaio_do_material(analise, calculos, por_id)
    except ErroEntrada:
        if material_alvo.conta(caso):
            raise
        return caso, executor.calcular(caso)
    completo = material_alvo.com_ensaio(caso, ensaio)
    resultado = executor.calcular(completo)
    if material_alvo.conta(completo):
        resultado.avisos = executor.sem_repeticao(resultado.avisos + ensaio.avisos)
    return completo, resultado


def calcular(analise: Analise, versao: int, calculos: dict[str, Calculo],
             por_id: dict[str, Analise] | None = None) -> Calculo:
    """Faz a conta da análise com as entradas atuais. ErroEntrada (entrada recusada) vira um Calculo sem resultado;
    qualquer outro erro sobe (é defeito do programa, não do usuário). O tipo desconhecido levanta KeyError. Um tipo
    com `base`, e a erosão com o material de um ensaio, precisam de `por_id` (as análises do projeto) para achar a
    análise de cima."""
    tipo = TIPOS[analise.tipo]
    entradas = copy.deepcopy(analise.entradas)
    deps = {d: calculos[d].versao for d in analise.depende_de if d in calculos}
    try:
        objeto = tipo.validar(entradas)
    except TypeError as erro:
        return Calculo(entradas, None, ErroEntrada("erro.analise.entradas", tipo=str(erro)), versao, deps)
    except ErroEntrada as erro:
        return Calculo(entradas, None, erro, versao, deps)
    try:
        if tipo.base:
            resultado = tipo.calcular(objeto, caso_da_base(analise, calculos, por_id or {}))
        elif tipo.bases:
            de_cima = _calculo_da_base(analise, tipo.bases, "erro.cfd.base_tipo", calculos, por_id or {})
            resultado = tipo.calcular(objeto, de_cima.objeto, de_cima.resultado)
        elif isinstance(objeto, Caso) and objeto.usa_ensaio:
            objeto, resultado = _erosao_com_ensaio(objeto, analise, calculos, por_id or {})
        else:
            resultado = tipo.calcular(objeto)
    except ErroEntrada as erro:
        return Calculo(entradas, None, erro, versao, deps)
    return Calculo(entradas, resultado, None, versao, deps, objeto)


def acima_para_calcular(analise: Analise, calculos: dict[str, Calculo], por_id: dict[str, Analise]) -> list[str]:
    """As análises de CIMA na cadeia que não estão calculadas e podem ser calculadas (tipo conhecido, entradas
    lidas), da mais alta para a mais baixa: o Recalcular de uma análise as refaz antes dela."""
    ordem: list[str] = []

    def subir(ident: str) -> None:
        for dep in por_id[ident].depende_de:
            if dep in por_id and dep not in ordem:
                subir(dep)
                alvo = por_id[dep]
                if (alvo.tipo in TIPOS and estado(alvo, calculos, por_id) not in (CALCULADA, ERRO_ENTRADA)
                        and dep not in ordem):
                    ordem.append(dep)

    subir(analise.id)
    return ordem


def estado(analise: Analise, calculos: dict[str, Calculo], por_id: dict[str, Analise]) -> str:
    """O estado da análise na sessão. Ordem: tipo desconhecido; entradas ilegíveis; nunca calculada; o cálculo
    falhou com as entradas atuais; desatualizada (as entradas mudaram depois do cálculo, ou uma dependência foi
    recalculada, mudou, falhou ou não está calculada); calculada."""
    if analise.tipo not in TIPOS:
        return TIPO_DESCONHECIDO
    try:
        TIPOS[analise.tipo].validar(copy.deepcopy(analise.entradas))
    except (TypeError, ErroEntrada):
        return ERRO_ENTRADA
    calculo = calculos.get(analise.id)
    if calculo is None:
        return NAO_CALCULADA
    if calculo.entradas != analise.entradas:
        return DESATUALIZADA
    if calculo.erro is not None:
        return ERRO_CALCULO
    for dep in analise.depende_de:
        feito = calculos.get(dep)
        if (feito is None or feito.versao != calculo.versoes_dependencias.get(dep)
                or estado(por_id[dep], calculos, por_id) != CALCULADA):
            return DESATUALIZADA
    return CALCULADA


def erro_das_entradas(analise: Analise) -> ErroEntrada | None:
    """O motivo de as entradas guardadas não serem lidas (None se são lidas ou se o tipo é desconhecido)."""
    tipo = TIPOS.get(analise.tipo)
    if tipo is None:
        return None
    try:
        tipo.validar(copy.deepcopy(analise.entradas))
    except TypeError as erro:
        return ErroEntrada("erro.analise.entradas", tipo=str(erro))
    except ErroEntrada as erro:
        return erro
    return None
