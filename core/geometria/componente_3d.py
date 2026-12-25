"""A VISTA 3D DE UM COMPONENTE da análise de erosão, com as mesmas medidas do desenho cotado dele (core/geometria/componentes/): em metros, no sistema
do desenho, com o x do escoamento que chega, o y do papel e o z para quem olha o papel; na galeria de choke, uma vista de cima, o z é o eixo da gaiola.

AS PAREDES SÃO AS EXATAS. Todo vértice está na superfície da peça: o cilindro do tubo, o toro da curva, o cone da redução, os dois cilindros de um tê
cortados na linha em que se encontram, o cordão da solda girado em volta do eixo, a parede do corpo do choke com a boca da linha aberta nela. A volta sai
em LADOS lados, e uma curva, em passos de PASSO_ARCO_GRAUS. A face de cada pedaço olha para fora do fluido; a tela tira as que ficam entre quem olha e o
escoamento, e o tubo aparece aberto (`Cena3D.por_dentro`).

Cada pedaço leva um item, o da cor dele: PAREDE, EXPOSTA (a superfície de que a conta dá a perda), PECA (a gaiola de um choke), ESCOAMENTO e TRAJETORIA.

O QUE É DO DESENHO, e não da análise: os trechos retos antes e depois, a perna cega de um tê, a altura de um cordão que a análise não tem, o tamanho do
elemento de uma sonda, a deflexão de 90° de uma curva. São os do desenho cotado.
"""
from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import replace

import numpy as np

from core.dnv.caso import Caso
from core.dnv.componentes.curva import angulo_impacto
from core.dnv.componentes.solda import ALFA_PADRAO_GRAUS
from core.geometria import cena3d, desenho_componente, grade3d
from core.geometria.cena3d import Cena3D, Linha3D, Marca3D, Rotulo3D
from core.geometria.componentes import curva, reducao, solda, sonda, te_cego
from core.geometria.grade3d import Grade3D
from core.geometria.malha3d import Ponto3
from core.geometria.trechos import COMPRIMENTO_ESQUEMATICO_D

PAREDE, EXPOSTA, PECA, ESCOAMENTO, TRAJETORIA = range(5)
LADOS = 72                       # em volta do tubo: um múltiplo de quatro, para os cantos de um tê caírem em vértices
PASSO_ARCO_GRAUS = 2.5
FATIAS = 12                      # as da face de uma sonda, na largura dela
SETA_D = 0.18                    # as duas asas da ponta de uma seta, em diâmetros
ASA = 0.4                        # a abertura delas: o lado para o comprimento
SO_DO_PAPEL = ("des.nota.esquematico", "des.nota.vista_cima")
SEM_AREA = 1.0e-12               # da maior da mesma tira
XYZ = np.eye(3)


def cena_componente(caso: Caso) -> Cena3D:
    """ErroEntrada nas entradas impossíveis, as mesmas que o desenho cotado recusa."""
    desenho = desenho_componente.desenhar(caso)
    cena = Cena3D("componente", caso.d, por_dentro=True)
    cena.notas.append(("des3d.nota.componente", ()))
    _PECAS[caso.componente](cena, caso)
    cena.notas += [(chave, ()) for chave in desenho.notas if chave not in SO_DO_PAPEL]
    cena3d.por_eixos(cena, caso.d)
    return cena


# ---- as superfícies -----------------------------------------------------------------------------------------------------------------------------
def _volta() -> np.ndarray:
    return 2.0 * math.pi * np.arange(LADOS) / LADOS


def _aneis(centros: np.ndarray, lado: np.ndarray, raios: np.ndarray) -> np.ndarray:
    """(n, LADOS, 3): um anel por centro, no plano de `lado` (n, 3), a direção de onde o ângulo da volta se conta, e de z."""
    phi = _volta()
    return (centros[:, None] + raios[:, None, None] * (np.cos(phi)[None, :, None] * lado[:, None] + np.sin(phi)[None, :, None] * XYZ[2]))


def _reto(x: np.ndarray, raios: np.ndarray, y: float = 0.0) -> np.ndarray:
    """Os anéis de um tubo no eixo x."""
    return _aneis(np.stack([x, np.full(len(x), y), np.zeros(len(x))], axis=1), np.tile(XYZ[1], (len(x), 1)), raios)


def _por(cena: Cena3D, grade: Grade3D) -> None:
    """Sem os triângulos que não têm área: os de uma tira que começa num ponto."""
    a, b, c = grade.vertices[grade.faces].transpose(1, 0, 2)
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    faces = grade.faces[area > SEM_AREA * area.max(initial=0.0)]
    if len(faces):
        cena.grades.append(replace(grade3d.sem_linhas(grade), faces=faces))


def _tubo(cena: Cena3D, aneis: np.ndarray, item: int = PAREDE, existem: np.ndarray | None = None) -> None:
    _por(cena, grade3d.tubo(aneis, item, existem))


def _tira(cena: Cena3D, a: np.ndarray, b: np.ndarray, item: int) -> None:
    """A superfície entre duas linhas de pontos, (n, 3) cada uma; a normal é a de (b − a) × (o sentido das linhas)."""
    n = len(a)
    i = np.arange(n - 1)
    _por(cena, grade3d.de_quadrilateros(np.concatenate([a, b]), np.stack([i, n + i, n + i + 1, i + 1], axis=1), item))


def _disco(cena: Cena3D, anel: np.ndarray, item: int) -> None:
    """O fundo de um tubo, com a normal no sentido em que o anel dá a volta."""
    j = np.arange(LADOS)
    vertices = np.concatenate([anel, anel.mean(axis=0, keepdims=True)])
    faces = np.stack([np.full(LADOS, LADOS), j, (j + 1) % LADOS], axis=1)
    _por(cena, Grade3D(vertices, faces, np.empty((0, 2), dtype=np.int64), item))


# ---- as linhas --------------------------------------------------------------------------------------------------------------------------------------
def _seta(cena: Cena3D, pontos: list[Ponto3], d: float, item: int = ESCOAMENTO) -> None:
    """Uma linha com a ponta de seta no fim, no plano dela e de quem está ao lado, em xy."""
    cena.linhas.append(Linha3D(tuple(pontos), item))
    p, q = np.array(pontos[-1]), np.array(pontos[-2])
    t = (p - q) / np.linalg.norm(p - q)
    n = np.array((-t[1], t[0], 0.0))
    asas = [tuple((p - SETA_D * d * (t + sinal * ASA * n)).tolist()) for sinal in (1.0, -1.0)]
    cena.linhas.append(Linha3D((asas[0], pontos[-1], asas[1]), item))


def _pontas(cena: Cena3D, entrada: Ponto3, saida: Ponto3 | None) -> None:
    cena.rotulos.append(Rotulo3D(entrada, "des.cfd.entrada"))
    if saida is not None:
        cena.rotulos.append(Rotulo3D(saida, "des.cfd.saida"))


# ---- os componentes ----------------------------------------------------------------------------------------------------------------------------------
def _tubo_reto(cena: Cena3D, caso: Caso) -> None:
    """A conta dá a perda média da parede inteira: ela toda é a exposta."""
    comp = COMPRIMENTO_ESQUEMATICO_D * caso.d
    _tubo(cena, _reto(np.array([-comp, comp]), np.full(2, caso.d / 2.0)), EXPOSTA)
    _seta(cena, [(-comp, 0.0, 0.0), (comp, 0.0, 0.0)], caso.d)
    _pontas(cena, (-comp, 0.0, 0.0), (comp, 0.0, 0.0))


def _curva(cena: Cena3D, d: float, r: float) -> None:
    """O centro de curvatura na origem, como no desenho cotado (core/geometria/componentes/curva.py)."""
    raio, r_c, comp = d / 2.0, r * d, COMPRIMENTO_ESQUEMATICO_D * d
    n = math.ceil(90.0 / PASSO_ARCO_GRAUS) + 1
    theta = np.linspace(0.0, math.pi / 2.0, n)
    theta = np.concatenate([[0.0], theta, [math.pi / 2.0]])
    centros = r_c * np.stack([np.sin(theta), -np.cos(theta), np.zeros(n + 2)], axis=1)
    centros[0, 0], centros[-1, 1] = -comp, comp
    # com R ≤ D/2 a parede de dentro passaria do centro de curvatura: essa parte não existe
    longe = r_c - raio * np.cos(_volta()) > 0.0
    existem = np.tile(longe & np.roll(longe, -1), (n + 1, 1))
    _tubo(cena, _aneis(centros, np.stack([-np.sin(theta), np.cos(theta), np.zeros(n + 2)], axis=1), np.full(n + 2, raio)), PAREDE, existem)
    caminho = [tuple(p) for p in centros.tolist()]
    _seta(cena, caminho, d)
    _pontas(cena, caminho[0], caminho[-1])
    alfa = angulo_impacto(r)
    p = (*curva.ponto_impacto(r_c + raio, alfa), 0.0)
    _seta(cena, [(-comp, p[1], 0.0), p], d, TRAJETORIA)
    cena.marcas.append(Marca3D(p, EXPOSTA))
    cena.rotulos.append(Rotulo3D(p, "des3d.componente.impacto", (("alfa", math.degrees(alfa)),)))
    cena.frente = (-p[0], -p[1], 0.0)


def _te_cego(cena: Cena3D, caso: Caso) -> None:
    """Os dois cilindros têm o mesmo raio r e os eixos se cruzam a 90°: num ponto do tronco a z do eixo, o ramal abre a parede até |x| = √(r² − z²), que
    ali é o próprio y dela. A parede do ramal começa nessa mesma altura."""
    d, raio = caso.d, caso.d / 2.0
    comp, fundo = COMPRIMENTO_ESQUEMATICO_D * d, raio + te_cego.PERNA_CEGA_D * d
    phi = _volta()
    abre = raio * np.maximum(np.cos(phi), 0.0)
    aneis = _reto(np.array([-comp, 0.0, 0.0, fundo]), np.full(4, raio))
    aneis[1, :, 0], aneis[2, :, 0] = -abre, abre
    embaixo = np.cos(phi + math.pi / LADOS) < 0.0
    inteira = np.ones(LADOS, dtype=bool)
    _tubo(cena, aneis, PAREDE, np.stack([inteira, embaixo, inteira]))
    _disco(cena, aneis[3], EXPOSTA)
    x, z = -raio * np.cos(phi), raio * np.sin(phi)
    _tubo(cena, np.stack([np.stack([x, y, z], axis=1) for y in (np.abs(x), np.full(LADOS, raio + comp))]))
    _seta(cena, [(-comp, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, raio + comp, 0.0)], d)
    _seta(cena, [(0.0, 0.0, 0.0), (fundo, 0.0, 0.0)], d, TRAJETORIA)
    cena.marcas.append(Marca3D((fundo, 0.0, 0.0), EXPOSTA))
    cena.notas.append(("des3d.nota.componente_te", ()))
    _pontas(cena, (-comp, 0.0, 0.0), (0.0, raio + comp, 0.0))


def _reducao(cena: Cena3D, caso: Caso) -> None:
    d1, d2 = caso.d, caso.d2
    cone, antes, depois = reducao.comprimento_cone(d1, d2, caso.alfa_reducao), COMPRIMENTO_ESQUEMATICO_D * d1, COMPRIMENTO_ESQUEMATICO_D * d2
    aneis = _reto(np.array([-antes, 0.0, cone, cone + depois]), np.array([d1, d1, d2, d2]) / 2.0)
    for i, item in enumerate((PAREDE, EXPOSTA, PAREDE)):
        _tubo(cena, aneis[i:i + 2], item)
    _seta(cena, [(-antes, 0.0, 0.0), (cone + depois, 0.0, 0.0)], d2)
    _pontas(cena, (-antes, 0.0, 0.0), (cone + depois, 0.0, 0.0))


def _solda_face(cena: Cena3D, caso: Caso) -> None:
    """O cordão dá a volta no tubo; a exposta é o flanco que o escoamento encontra."""
    alfa = math.radians(ALFA_PADRAO_GRAUS if caso.alfa_solda is None else caso.alfa_solda)
    h = caso.h_solda
    if not h > 0.0:
        h = solda.ALTURA_ESQUEMATICA_D * caso.d
        cena.notas.append(("des3d.nota.componente_cordao", ()))
    _cordao(cena, caso.d, solda.perfil_do_cordao(0.0, 0.0, h, alfa, alfa), 0, 0.0)


def _solda_jusante(cena: Cena3D, caso: Caso) -> None:
    """A exposta é a parede logo depois do cordão."""
    flanco = math.radians(solda.FLANCO_JUSANTE_GRAUS)
    perfil = solda.perfil_do_cordao(0.0, 0.0, caso.h_solda, flanco, flanco) if caso.h_solda > 0.0 else ()
    altura = caso.h_solda if caso.h_solda > 0.0 else solda.ALTURA_ESQUEMATICA_D * caso.d
    _cordao(cena, caso.d, perfil, None, solda.ZONA_JUSANTE_H * altura)


def _cordao(cena: Cena3D, d: float, perfil: tuple[tuple[float, float], ...], flanco: int | None, zona: float) -> None:
    """`perfil`: (x, a altura) dos cantos dele; `flanco`: o pedaço dele que é a exposta; `zona`: quanto da parede depois dele também é [m]."""
    comp, raio = COMPRIMENTO_ESQUEMATICO_D * d, d / 2.0
    fim = perfil[-1][0] if perfil else 0.0
    cantos = [(-comp, 0.0), *(perfil or [(0.0, 0.0)]), *([(fim + zona, 0.0)] if zona > 0.0 else []), (max(comp, 2.0 * (fim + zona)), 0.0)]
    # um cordão mais alto que o raio fecha o tubo
    aneis = _reto(np.array([x for x, _h in cantos]), np.maximum(raio - np.array([h for _x, h in cantos]), 0.0))
    exposta = len(cantos) - 3 if flanco is None else 1 + flanco
    for i in range(len(cantos) - 1):
        _tubo(cena, aneis[i:i + 2], EXPOSTA if i == exposta else PAREDE)
    _seta(cena, [(-comp, 0.0, 0.0), (cantos[-1][0], 0.0, 0.0)], d)
    _pontas(cena, (-comp, 0.0, 0.0), (cantos[-1][0], 0.0, 0.0))


def _sonda(cena: Cena3D, caso: Caso) -> None:
    """O elemento do desenho cotado, com uma largura também esquemática: a da face, ou a que ainda deixa a parede do tubo embaixo do meio dela."""
    d, raio, alfa = caso.d, caso.d / 2.0, math.radians(caso.alfa_sonda)
    comp, face, espessura = COMPRIMENTO_ESQUEMATICO_D * d, sonda.FACE_D * d, sonda.ESPESSURA_D * d
    alto = face * math.sin(alfa)
    meia = min(face / 2.0, math.sqrt(raio ** 2 - (raio - alto / 2.0) ** 2))
    _tubo(cena, _reto(np.array([-comp, comp]), np.full(2, raio)))
    z = np.linspace(-meia, meia, FATIAS + 1)
    parede = -np.sqrt(raio ** 2 - z ** 2)

    def linha(x: np.ndarray | float, y: np.ndarray | float) -> np.ndarray:
        return np.stack([np.broadcast_to(x, z.shape), np.broadcast_to(y, z.shape), z], axis=1)

    x_topo = face * math.cos(alfa)
    pe = linha((parede + raio) * math.cos(alfa) / math.sin(alfa), parede)          # a face inclinada na parede do tubo
    topo, atras, tras = linha(x_topo, alto - raio), linha(x_topo + espessura, alto - raio), linha(x_topo + espessura, parede)
    for a, b, item in ((pe, topo, EXPOSTA), (topo, atras, PECA), (atras, tras, PECA)):
        _tira(cena, a, b, item)
    for i, ordem in ((0, (3, 2, 1, 0)), (-1, (0, 1, 2, 3))):
        _por(cena, grade3d.de_quadrilateros(np.stack([pe[i], topo[i], atras[i], tras[i]]), np.array([ordem]), PECA))
    meio = (x_topo / 2.0, alto / 2.0 - raio, 0.0)
    _seta(cena, [(-comp, 0.0, 0.0), (comp, 0.0, 0.0)], d)
    _seta(cena, [(-comp, meio[1], 0.0), meio], d, TRAJETORIA)
    cena.marcas.append(Marca3D(meio, EXPOSTA))
    cena.rotulos.append(Rotulo3D(meio, "des3d.componente.impacto", (("alfa", caso.alfa_sonda),)))
    _pontas(cena, (-comp, 0.0, 0.0), (comp, 0.0, 0.0))
    cena.frente = (-math.sin(alfa), math.cos(alfa), 0.0)
    cena.notas.append(("des3d.nota.componente_sonda", ()))


def _choke_galeria(cena: Cena3D, caso: Caso) -> None:
    """A gaiola, o corpo em volta dela, o piso e o teto da galeria, a uma altura H um do outro, e a linha que chega por −x, no meio da altura. A linha é
    reta, e a boca dela na parede do corpo é onde os dois cilindros se encontram: num ponto a y do plano do meio, x = −√(R² − y²)."""
    d, raio, r_gaiola, meia = caso.d, caso.d / 2.0, caso.r_galeria, caso.h_galeria / 2.0
    r_corpo = r_gaiola + caso.folga
    tem_linha = raio < r_corpo
    aberta = math.asin(raio / r_corpo) if tem_linha else 0.0
    # a volta: primeiro a boca da linha, nos vértices dela, e depois a parede do corpo de um lado ao outro dela
    da_boca = math.pi - np.arcsin(raio / r_corpo * np.cos(_volta()[:LADOS // 2 + 1])) if tem_linha else np.empty(0)
    do_corpo = np.linspace(math.pi + aberta, 3.0 * math.pi - aberta, LADOS + 1)

    def em_volta(r: float, z: float, beta: np.ndarray) -> np.ndarray:
        return np.stack([r * np.cos(beta), r * np.sin(beta), np.full(len(beta), z)], axis=1)

    toda = np.concatenate([da_boca[:-1], do_corpo])
    _tira(cena, em_volta(r_gaiola, -meia, toda), em_volta(r_gaiola, meia, toda), PECA)
    _tira(cena, em_volta(r_gaiola, meia, toda), em_volta(r_corpo, meia, toda), PAREDE)
    _tira(cena, em_volta(r_corpo, -meia, toda), em_volta(r_gaiola, -meia, toda), PAREDE)
    _tira(cena, em_volta(r_corpo, meia, do_corpo), em_volta(r_corpo, -meia, do_corpo), EXPOSTA)
    if tem_linha:
        comeco = -r_corpo - COMPRIMENTO_ESQUEMATICO_D * d
        aneis = _reto(np.array([comeco, 0.0]), np.full(2, raio))
        aneis[1, :, 0] = -np.sqrt(r_corpo ** 2 - aneis[1, :, 1] ** 2)
        _tubo(cena, aneis)
        _em_volta_da_boca(cena, aneis[1, :LADOS // 2 + 1], meia)
        _seta(cena, [(comeco, 0.0, 0.0), (-r_gaiola, 0.0, 0.0)], d)
        _pontas(cena, (comeco, 0.0, 0.0), None)
    meio = r_gaiola + caso.folga / 2.0
    for sinal in (1.0, -1.0):
        _seta(cena, [(meio * math.cos(a), sinal * meio * math.sin(a), 0.0) for a in np.radians(np.linspace(165.0, 15.0, LADOS // 2)).tolist()],
              min(d, 4.0 * caso.folga))
    cena.rotulos += [Rotulo3D((0.0, 0.0, meia), "des3d.componente.gaiola"), Rotulo3D((r_corpo, 0.0, meia), "des3d.componente.corpo")]
    cena.notas.append(("des3d.nota.componente_choke", ()))


def _em_volta_da_boca(cena: Cena3D, boca: np.ndarray, meia: float) -> None:
    """Acima e abaixo da boca da linha. `boca`: a metade de cima dela, de y = +d/2 a −d/2. Da boca à beira da galeria é a parede do corpo; onde a linha
    é mais alta que a galeria, da beira à boca ela acaba contra o corpo."""
    alto = np.maximum(boca[:, 2], 0.0)
    for sinal in (1.0, -1.0):
        def a_altura(z: np.ndarray, _sinal: float = sinal) -> np.ndarray:
            return np.column_stack([boca[:, :2], _sinal * z])

        beira = a_altura(np.full(len(boca), meia))
        corpo, fim = (beira, a_altura(np.minimum(alto, meia))), (beira, a_altura(np.maximum(alto, meia)))
        _tira(cena, *corpo[::int(sinal)], EXPOSTA)
        _tira(cena, *fim[::int(sinal)], PAREDE)


_PECAS: dict[str, Callable[[Cena3D, Caso], None]] = {
    "tubo_reto": _tubo_reto,
    "curva": lambda cena, caso: _curva(cena, caso.d, caso.r),
    "flexivel": lambda cena, caso: _curva(cena, caso.d, caso.mbr / caso.d),
    "te_cego": _te_cego,
    "reducao": _reducao,
    "solda_face": _solda_face,
    "solda_jusante": _solda_jusante,
    "sonda": _sonda,
    "choke_galeria": _choke_galeria,
}
