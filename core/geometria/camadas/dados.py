"""O QUE SE GUARDA DE CADA CAMADA, por forma. Cada tipo de camada (core/geometria/riser.CAMADAS) tem as formas de `FORMAS_DO_TIPO`, a primeira a
usual. Os comprimentos estão em milímetros, como a espessura, e os ângulos em graus, contados do eixo do duto: 90° é um anel.

    Tira        a da carcaça intertravada (o perfil está em core/geometria/camadas/tira.py)
    Extrudada   uma capa de um material só, ou em subcamadas
    Fios        os da armadura de tração: retangulares, da espessura da camada
    Perfis      os da armadura de pressão: os que se intertravam (z, c, t) e o retangular, o de reforço
    Fitas       em plies, cada um com o ângulo e o sentido dele; a fibra do tecido, com o ângulo dela em relação ao eixo da fita

UM DADO QUE FALTA fica None: a camada guarda-se assim mesmo, e quem precisa dele diz qual falta (`faltam`). Nenhum valor é sugerido.

NO ARQUIVO a chave «dados» só existe na camada que os tem: um projeto sem eles sai igual ao de antes, byte a byte.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass, fields
from typing import Any

from core.dnv.avisos import ErroEntrada

DIREITA, ESQUERDA = "direita", "esquerda"
SENTIDOS = (DIREITA, ESQUERDA)                     # o de um parafuso comum e o contrário
GANCHO, ALMA = "gancho", "alma"
FRENTES = (GANCHO, ALMA)                           # a face da tira que recebe o escoamento
Z, C, T, RETANGULAR = "z", "c", "t", "retangular"
PERFIS = (Z, C, T, RETANGULAR)
UNIDIRECIONAL, PLANO = "unidirecional", "plano"
TECIDOS = (UNIDIRECIONAL, PLANO)
MM, GRAUS, INTEIRO, OPCAO, TEXTO = "mm", "°", "inteiro", "opcao", "texto"
MAIOR_MM = 1.0e4                                   # um comprimento digitado noutra unidade não pode prender o programa
TEXTO_MAXIMO = 120


@dataclass(frozen=True)
class Campo:
    chave: str
    especie: str
    minimo: float = 0.0
    maximo: float = MAIOR_MM
    aberto: bool = True                            # o mínimo fica de fora
    fechado: bool = True                           # o máximo fica dentro
    opcoes: tuple[str, ...] = ()


def _mm(chave: str, zero: bool = False) -> Campo:
    return Campo(chave, MM, aberto=not zero)


def _enrolado(chave: str = "angulo") -> Campo:
    return Campo(chave, GRAUS, 0.0, 90.0, True, False)


SENTIDO, MATERIAL = Campo("sentido", OPCAO, opcoes=SENTIDOS), Campo("material", TEXTO)


@dataclass(frozen=True)
class Tira:
    """`passo`: o avanço, ao longo do eixo do duto, de uma tira à vizinha; com mais de uma entrada, a volta de cada tira avança `entradas` vezes ele."""

    espessura: float | None = None                 # a da tira; a da camada é a altura do perfil
    largura: float | None = None                   # a da tira antes de dobrada
    passo: float | None = None
    entradas: int | None = None
    folga: float | None = None
    folga_min: float | None = None
    folga_max: float | None = None
    r_gancho: float | None = None                  # os raios são os de dentro das dobras
    r_alma: float | None = None
    r_fundo: float | None = None
    angulo_alma: float | None = None
    sentido: str | None = None
    frente: str | None = None
    material: str = ""


@dataclass(frozen=True)
class Subcamada:
    espessura: float | None = None
    material: str = ""


@dataclass(frozen=True)
class Extrudada:
    material: str = ""
    subcamadas: tuple[Subcamada, ...] = ()


@dataclass(frozen=True)
class Fios:
    n: int | None = None
    largura: float | None = None
    angulo: float | None = None
    avanco: float | None = None                    # o de uma volta de um mesmo fio
    sentido: str | None = None
    material: str = ""


@dataclass(frozen=True)
class Perfis:
    perfil: str | None = None
    n: int | None = None
    largura: float | None = None                   # a do perfil inteiro, com as abas
    aba: float | None = None                       # a espessura das abas dos que se intertravam
    angulo: float | None = None
    avanco: float | None = None
    folga: float | None = None                     # entre um e o vizinho
    sentido: str | None = None
    material: str = ""


@dataclass(frozen=True)
class Ply:
    angulo: float | None = None
    sentido: str | None = None


@dataclass(frozen=True)
class Fitas:
    n: int | None = None                           # as que se enrolam lado a lado em cada ply
    largura: float | None = None
    espessura: float | None = None                 # a de uma fita
    sobreposicao: float | None = None              # de uma volta com a vizinha; negativa quando elas não se encostam
    plies: tuple[Ply, ...] = ()
    tecido: str | None = None
    fibras: float | None = None                    # o ângulo das fibras (no tecido plano, as do urdume) com o eixo da fita
    material: str = ""


Dados = Tira | Extrudada | Fios | Perfis | Fitas

FORMAS: dict[str, type] = {"tira": Tira, "extrudada": Extrudada, "fios": Fios, "perfis": Perfis, "fitas": Fitas}
NOME_DA_FORMA = {classe: nome for nome, classe in FORMAS.items()}
CAMPOS: dict[type, tuple[Campo, ...]] = {
    Tira: (_mm("espessura"), _mm("largura"), _mm("passo"), Campo("entradas", INTEIRO, 1, 100, False), _mm("folga"), _mm("folga_min", True),
           _mm("folga_max"), _mm("r_gancho", True), _mm("r_alma", True), _mm("r_fundo", True), Campo("angulo_alma", GRAUS, 0.0, 90.0), SENTIDO,
           Campo("frente", OPCAO, opcoes=FRENTES), MATERIAL),
    Extrudada: (MATERIAL,),
    Subcamada: (_mm("espessura"), MATERIAL),
    Fios: (Campo("n", INTEIRO, 1, 10000, False), _mm("largura"), _enrolado(), _mm("avanco"), SENTIDO, MATERIAL),
    Perfis: (Campo("perfil", OPCAO, opcoes=PERFIS), Campo("n", INTEIRO, 1, 10000, False), _mm("largura"), _mm("aba"), _enrolado(), _mm("avanco"),
             _mm("folga", True), SENTIDO, MATERIAL),
    Ply: (_enrolado(), SENTIDO),
    Fitas: (Campo("n", INTEIRO, 1, 10000, False), _mm("largura"), _mm("espessura"), Campo("sobreposicao", MM, -MAIOR_MM, MAIOR_MM, False),
            Campo("tecido", OPCAO, opcoes=TECIDOS), Campo("fibras", GRAUS, -90.0, 90.0, True), MATERIAL),
}
PARTES: dict[type, tuple[str, type]] = {Extrudada: ("subcamadas", Subcamada), Fitas: ("plies", Ply)}      # a lista que a forma tem, e do quê
PARTES_MAXIMO = 100

FORMAS_DO_TIPO: dict[str, tuple[str, ...]] = {
    "carcaca": ("tira",), "barreira_pressao": ("extrudada",), "armadura_pressao": ("perfis",), "anticolapso": ("extrudada",),
    "capa_intermediaria": ("extrudada",), "fita_antidesgaste": ("fitas", "extrudada"), "armadura_tracao": ("fios",), "antiflambagem": ("fitas",),
    "isolamento": ("extrudada", "fitas"), "capa_externa": ("extrudada",), "camada_externa": ("extrudada", "fitas")}


def forma_de(dados: Dados) -> str:
    return NOME_DA_FORMA[type(dados)]


def para_dict(dados: Dados) -> dict[str, Any]:
    """Como o projeto os guarda."""
    bruto = {"forma": forma_de(dados), **asdict(dados)}
    if type(dados) in PARTES:
        nome = PARTES[type(dados)][0]
        bruto[nome] = list(bruto[nome])
    return bruto


def param(classe: type, chave: str) -> str:
    """O nome de um campo nos textos (idiomas/, «param.»)."""
    return f"camada_{NOME_DA_FORMA.get(classe, classe.__name__.lower())}_{chave}"


def _valor(classe: type, bruto: dict[str, Any], campo: Campo, camada: int) -> Any:
    valor, nome = bruto[campo.chave], param(classe, campo.chave)
    if campo.especie == TEXTO:
        if not isinstance(valor, str) or len(valor) > TEXTO_MAXIMO:
            raise ErroEntrada("erro.camada.valor", camada=camada, param=nome, valor=valor)
        return valor
    if valor is None:
        return None
    if campo.especie == OPCAO:
        if not isinstance(valor, str) or valor not in campo.opcoes:
            raise ErroEntrada("erro.camada.valor", camada=camada, param=nome, valor=valor)
        return valor
    inteiro = campo.especie == INTEIRO
    if isinstance(valor, bool) or not isinstance(valor, int if inteiro else (int, float)) or not math.isfinite(valor):
        raise ErroEntrada("erro.camada.valor", camada=camada, param=nome, valor=valor)
    baixo = valor <= campo.minimo if campo.aberto else valor < campo.minimo
    alto = valor > campo.maximo if campo.fechado else valor >= campo.maximo
    if baixo or alto:
        raise ErroEntrada("erro.camada.fora", camada=camada, param=nome, valor=valor, minimo=campo.minimo, maximo=campo.maximo)
    return valor if inteiro else float(valor)


def _ler(classe: type, bruto: Any, camada: int) -> Any:
    if not isinstance(bruto, dict):
        raise ErroEntrada("erro.riser.camada_campos", camada=camada, chaves=type(bruto).__name__)
    diferentes = sorted({str(chave) for chave in bruto} ^ {f.name for f in fields(classe)})
    if diferentes:
        raise ErroEntrada("erro.riser.camada_campos", camada=camada, chaves=", ".join(diferentes))
    lidos = {campo.chave: _valor(classe, bruto, campo, camada) for campo in CAMPOS[classe]}
    if classe in PARTES:
        nome, parte = PARTES[classe]
        if not isinstance(bruto[nome], list) or len(bruto[nome]) > PARTES_MAXIMO:
            raise ErroEntrada("erro.camada.valor", camada=camada, param=param(classe, nome), valor=type(bruto[nome]).__name__)
        lidos[nome] = tuple(_ler(parte, p, camada) for p in bruto[nome])
    return classe(**lidos)


def validar(tipo: str, bruto: Any, camada: int) -> Dados:
    """Os dados guardados da camada de número `camada` (de 1, de dentro para fora), do tipo `tipo`; ErroEntrada com o campo e o motivo. O que falta é None."""
    if not isinstance(bruto, dict):
        raise ErroEntrada("erro.riser.camada_campos", camada=camada, chaves=type(bruto).__name__)
    forma = bruto.get("forma")
    if not isinstance(forma, str) or forma not in FORMAS_DO_TIPO[tipo]:
        raise ErroEntrada("erro.camada.valor", camada=camada, param="camada_forma", valor=forma)
    return _ler(FORMAS[forma], {chave: valor for chave, valor in bruto.items() if chave != "forma"}, camada)
