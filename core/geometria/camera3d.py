"""A CÂMERA da vista 3D, sem Qt: onde ela está, para onde olha e o que cada gesto lhe faz.

A câmera olha para o ponto `centro`, que aparece no meio da vista, a `distancia` metros dele. A `rotacao` é o quatérnio
unitário (w, x, y, z) que leva as direções do mundo às da câmera: x para a direita da tela, y para cima e z para quem olha. Um
quatérnio não tem polo: em torno de qualquer eixo a vista dá a volta inteira, e nenhuma posição a trava. (Com um azimute
e uma elevação, a elevação para em ±90°, e a vista de baixo nunca vira.)

    a câmera:       q = R·(p − centro);  a profundidade de p = distancia − q_z
    em perspectiva: x_px = largura/2 + foco·q_x/profundidade,  y_px = altura/2 − foco·q_y/profundidade,
                    foco = (largura/2)/tan(campo/2), com `campo` o ângulo horizontal da vista
    ortográfica:    a mesma conta com a profundidade igual à `distancia` em todo lugar: o plano do centro tem o mesmo
                    tamanho nas duas, e trocar de uma para a outra não muda a escala dele

Girar em volta de um pivô P (o ponto do modelo em que o gesto começou) mantém P no mesmo lugar da tela: com a rotação nova
R', o centro novo sai de R'·(P − centro') = R·(P − centro).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

import numpy as np

from core.geometria.malha3d import Ponto3, unitario, vetorial

Quaternio = tuple[float, float, float, float]

ISOMETRICA, FRENTE, TRAS, ESQUERDA, DIREITA, CIMA, BAIXO = "isometrica", "frente", "tras", "esquerda", "direita", "cima", "baixo"
VISTAS = (ISOMETRICA, FRENTE, TRAS, ESQUERDA, DIREITA, CIMA, BAIXO)
ELEVACAO_ISOMETRICA = math.degrees(math.atan(1.0 / math.sqrt(2.0)))      # 35.26°: a direção (−1, −1, 1)
AZIMUTE_ISOMETRICO = 225.0
# (a elevação, o azimute) [°] de onde se olha, com z para cima: de frente vê-se o leste (x) para a direita e olha-se para o norte (y). De
# cima e de baixo o leste continua para a direita, como nas vistas de um desenho técnico em volta da de frente
_ANGULOS = {ISOMETRICA: (ELEVACAO_ISOMETRICA, AZIMUTE_ISOMETRICO), FRENTE: (0.0, 270.0), TRAS: (0.0, 90.0), DIREITA: (0.0, 0.0),
            ESQUERDA: (0.0, 180.0), CIMA: (90.0, 270.0), BAIXO: (-90.0, 270.0)}
VOLTA_DE_UM_LADO_AO_OUTRO = math.pi     # [rad]: arrastar o lado menor da vista inteiro dá meia volta


@dataclass(frozen=True)
class Camera:
    centro: Ponto3
    distancia: float
    rotacao: Quaternio


@dataclass(frozen=True)
class Janela:
    """O tamanho da vista em pixels, o ângulo horizontal dela [°] e se a projeção é ortográfica."""

    largura: float
    altura: float
    campo: float
    ortografica: bool = False

    @property
    def foco(self) -> float:
        return self.largura / 2.0 / math.tan(math.radians(self.campo) / 2.0)


# ---- os quatérnios ------------------------------------------------------------------------------------------------
def produto(a: Quaternio, b: Quaternio) -> Quaternio:
    """A rotação b seguida da a."""
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return _unitario((aw * bw - ax * bx - ay * by - az * bz, aw * bx + ax * bw + ay * bz - az * by,
                      aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw))


def _unitario(q: Quaternio) -> Quaternio:
    n = math.hypot(*q)
    return tuple(c / n for c in q)


def em_volta(eixo: Ponto3, angulo: float) -> Quaternio:
    """A rotação de `angulo` [rad] em volta de `eixo`, no sentido da mão direita."""
    x, y, z = unitario(eixo)
    s = math.sin(angulo / 2.0)
    return (math.cos(angulo / 2.0), s * x, s * y, s * z)


def matriz(q: Quaternio) -> np.ndarray:
    """(3, 3): as linhas são a direita, o alto e a direção de quem olha, no mundo."""
    w, x, y, z = q
    return np.array([[1.0 - 2.0 * (y * y + z * z), 2.0 * (x * y - w * z), 2.0 * (x * z + w * y)],
                     [2.0 * (x * y + w * z), 1.0 - 2.0 * (x * x + z * z), 2.0 * (y * z - w * x)],
                     [2.0 * (x * z - w * y), 2.0 * (y * z + w * x), 1.0 - 2.0 * (x * x + y * y)]])


def de_matriz(m: np.ndarray) -> Quaternio:
    """O quatérnio de uma matriz de rotação, pela maior das quatro componentes (a que não perde algarismos)."""
    quadrados = (1.0 + m[0, 0] + m[1, 1] + m[2, 2], 1.0 + m[0, 0] - m[1, 1] - m[2, 2],
                 1.0 - m[0, 0] + m[1, 1] - m[2, 2], 1.0 - m[0, 0] - m[1, 1] + m[2, 2])
    maior = max(range(4), key=lambda k: quadrados[k])
    r = 2.0 * math.sqrt(quadrados[maior])                  # quatro vezes a componente maior
    a, b, c = (m[2, 1] - m[1, 2]) / r, (m[0, 2] - m[2, 0]) / r, (m[1, 0] - m[0, 1]) / r
    d, e, f = (m[0, 1] + m[1, 0]) / r, (m[0, 2] + m[2, 0]) / r, (m[1, 2] + m[2, 1]) / r
    q = ((r / 4.0, a, b, c), (a, r / 4.0, d, e), (b, d, r / 4.0, f), (c, e, f, r / 4.0))[maior]
    return _unitario(tuple(float(v) for v in q))


# ---- as direções de vista -------------------------------------------------------------------------------------------
def rotacao_de(para_quem_olha: Ponto3, cima: Ponto3) -> Quaternio:
    """A que põe `para_quem_olha` saindo da tela e `cima` para o alto dela; as duas unitárias e perpendiculares."""
    return de_matriz(np.array([vetorial(cima, para_quem_olha), cima, para_quem_olha]))


def rotacao_dos_angulos(elevacao: float, azimute: float) -> Quaternio:
    """A de quem olha de (elevação, azimute) [°], com o z do mundo para o alto da tela; a ±90° de elevação, o alto é o limite
    dele."""
    e, a = math.radians(elevacao), math.radians(azimute)
    olho = (math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))
    direita = (-math.sin(a), math.cos(a), 0.0)
    return rotacao_de(olho, vetorial(olho, direita))


def rotacao_da_vista(vista: str) -> Quaternio:
    return rotacao_dos_angulos(*_ANGULOS[vista])


def vista_do_eixo(eixo: int, sentido: int) -> str:
    """A vista em que o eixo do mundo (0, 1, 2), no sentido ±1, sai da tela para quem olha."""
    return {(0, 1): DIREITA, (0, -1): ESQUERDA, (1, 1): TRAS, (1, -1): FRENTE, (2, 1): CIMA, (2, -1): BAIXO}[eixo, sentido]


# ---- os gestos ------------------------------------------------------------------------------------------------------
def girada(camera: Camera, giro: Quaternio, pivo: Ponto3) -> Camera:
    """A vista girada de `giro` (nos eixos da câmera) em volta de `pivo`, que não sai do lugar na tela."""
    nova = produto(giro, camera.rotacao)
    do_pivo = np.subtract(pivo, camera.centro)
    centro = np.asarray(pivo, dtype=float) - matriz(nova).T @ (matriz(camera.rotacao) @ do_pivo)
    return replace(camera, centro=tuple(centro.tolist()), rotacao=nova)


def giro_livre(dx: float, dy: float, janela: Janela) -> Quaternio | None:
    """O de um arraste de (dx, dy) pixels (y para baixo): o modelo acompanha o cursor, em volta de um eixo da tela perpendicular
    ao arraste. None sem arraste."""
    comprimento = math.hypot(dx, dy)
    if comprimento == 0.0:
        return None
    return em_volta((dy, dx, 0.0), VOLTA_DE_UM_LADO_AO_OUTRO * comprimento / min(janela.largura, janela.altura))


def giro_na_tela(antes: tuple[float, float], depois: tuple[float, float], janela: Janela) -> Quaternio | None:
    """O de um arraste em roda do meio da vista: o modelo gira em volta do eixo que sai da tela, do ângulo que o cursor andou."""
    a = math.atan2(janela.altura / 2.0 - antes[1], antes[0] - janela.largura / 2.0)
    b = math.atan2(janela.altura / 2.0 - depois[1], depois[0] - janela.largura / 2.0)
    angulo = math.remainder(b - a, 2.0 * math.pi)
    return em_volta((0.0, 0.0, 1.0), angulo) if angulo else None


def profundidade(camera: Camera, janela: Janela, ponto: Ponto3) -> float:
    """A distância do plano de quem olha ao ponto [m]; na projeção ortográfica, a do centro para todos."""
    if janela.ortografica:
        return camera.distancia
    olho = matriz(camera.rotacao)[2]
    return camera.distancia - float(olho @ np.subtract(ponto, camera.centro))


def movida(camera: Camera, dx: float, dy: float, janela: Janela, ponto: Ponto3) -> Camera:
    """A vista arrastada de (dx, dy) pixels: o ponto do modelo que estava debaixo do cursor continua debaixo dele."""
    direita, cima, _olho = matriz(camera.rotacao)
    por_pixel = profundidade(camera, janela, ponto) / janela.foco
    centro = np.asarray(camera.centro) + por_pixel * (dy * cima - dx * direita)
    return replace(camera, centro=tuple(centro.tolist()))


def aproximada(camera: Camera, fator: float, ponto: Ponto3) -> Camera:
    """A distância multiplicada por `fator` (menor que 1 aproxima), com `ponto` no mesmo lugar da tela."""
    centro = np.asarray(ponto) + fator * np.subtract(camera.centro, ponto)
    return replace(camera, centro=tuple(centro.tolist()), distancia=fator * camera.distancia)


def na_caixa(camera: Camera, janela: Janela, caixa: tuple[float, float, float, float], alvo: Ponto3) -> Camera:
    """A vista que mostra, do tamanho dela, o retângulo (x0, y0, x1, y1) da tela de antes. `alvo`: o ponto do modelo no meio
    dele, que passa a ser o centro."""
    largura, altura = abs(caixa[2] - caixa[0]), abs(caixa[3] - caixa[1])
    fator = max(largura / janela.largura, altura / janela.altura)
    return Camera(alvo, fator * profundidade(camera, janela, alvo), camera.rotacao)


# ---- da tela ao mundo ------------------------------------------------------------------------------------------------
def projetados(camera: Camera, janela: Janela, pontos: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(N, 2) em pixels da vista (y para baixo) e a profundidade de cada um; atrás de quem olha, ela é negativa e o lugar não
    vale."""
    na_camera = (np.asarray(pontos, dtype=float).reshape(-1, 3) - np.asarray(camera.centro)) @ matriz(camera.rotacao).T
    fundo = np.full(len(na_camera), camera.distancia) if janela.ortografica else camera.distancia - na_camera[:, 2]
    with np.errstate(divide="ignore", invalid="ignore"):
        escala = janela.foco / fundo
        x = janela.largura / 2.0 + escala * na_camera[:, 0]
        y = janela.altura / 2.0 - escala * na_camera[:, 1]
    return np.stack([x, y], axis=1), fundo


def raio_do_pixel(camera: Camera, janela: Janela, x: float, y: float) -> tuple[Ponto3, Ponto3]:
    """(a origem, a direção unitária) da reta que se vê como o ponto (x, y) da vista. Na projeção ortográfica a origem está no
    plano do centro, e o que fica atrás dela também se vê."""
    direita, cima, olho = matriz(camera.rotacao)
    u, v = (x - janela.largura / 2.0) / janela.foco, (janela.altura / 2.0 - y) / janela.foco
    if janela.ortografica:
        origem = np.asarray(camera.centro) + camera.distancia * (u * direita + v * cima)
        return tuple(origem.tolist()), tuple((-olho).tolist())
    origem = np.asarray(camera.centro) + camera.distancia * olho
    direcao = u * direita + v * cima - olho
    return tuple(origem.tolist()), tuple((direcao / np.linalg.norm(direcao)).tolist())


def na_profundidade(camera: Camera, janela: Janela, x: float, y: float, fundo: float) -> Ponto3:
    """O ponto que se vê em (x, y) e está à profundidade `fundo` de quem olha."""
    direita, cima, olho = matriz(camera.rotacao)
    por_pixel = (camera.distancia if janela.ortografica else fundo) / janela.foco
    ponto = (np.asarray(camera.centro) + (camera.distancia - fundo) * olho
             + por_pixel * ((x - janela.largura / 2.0) * direita + (janela.altura / 2.0 - y) * cima))
    return tuple(ponto.tolist())


def no_plano_do_centro(camera: Camera, janela: Janela, x: float, y: float) -> Ponto3:
    """O que vale quando não há modelo debaixo do cursor."""
    return na_profundidade(camera, janela, x, y, camera.distancia)


def primeiro_toque(origem: Ponto3, direcao: Ponto3, triangulos: np.ndarray, so_de_costas: bool = False,
                   atras: bool = False) -> Ponto3 | None:
    """O ponto em que a reta toca primeiro um dos triângulos (T, 3, 3), ou None (Möller e Trumbore, 1997). `so_de_costas`: só as faces
    com a normal para longe de quem olha, que são as que se veem num tubo aberto. `atras`: também o que fica atrás da
    origem (a projeção ortográfica)."""
    if not len(triangulos):
        return None
    o, d = np.asarray(origem, dtype=float), np.asarray(direcao, dtype=float)
    e1, e2 = triangulos[:, 1] - triangulos[:, 0], triangulos[:, 2] - triangulos[:, 0]
    p = np.cross(np.broadcast_to(d, e2.shape), e2)
    det = np.einsum("ij,ij->i", e1, p)                          # positivo: a face olha para a origem
    serve = det < 0.0 if so_de_costas else det != 0.0
    t0 = o - triangulos[:, 0]
    with np.errstate(divide="ignore", invalid="ignore"):
        u = np.einsum("ij,ij->i", t0, p) / det
        q = np.cross(t0, e1)
        v = (q @ d) / det
        t = np.einsum("ij,ij->i", e2, q) / det
    serve &= (u >= 0.0) & (v >= 0.0) & (u + v <= 1.0) & (atras | (t > 0.0))
    if not serve.any():
        return None
    return tuple((o + float(t[serve].min()) * d).tolist())


def mais_perto_das_linhas(camera: Camera, janela: Janela, pares: np.ndarray, x: float, y: float, alcance: float) -> Ponto3 | None:
    """O ponto das linhas (K, 2, 3) que aparece mais perto de (x, y), a até `alcance` pixels, ou None: num tubo mais fino que um pixel, é a linha
    de centro que se vê."""
    if not len(pares):
        return None
    na_tela, fundo = projetados(camera, janela, pares)
    a, b = na_tela[0::2], na_tela[1::2]
    a_frente = (fundo[0::2] > 0.0) & (fundo[1::2] > 0.0)
    ab, ponto = b - a, np.array([x, y])
    quadrado = np.einsum("ij,ij->i", ab, ab)
    with np.errstate(divide="ignore", invalid="ignore"):
        s = np.where(quadrado > 0.0, np.clip(np.einsum("ij,ij->i", ponto - a, ab) / quadrado, 0.0, 1.0), 0.0)
        distancia = np.linalg.norm(a + s[:, None] * ab - ponto, axis=1)
    distancia = np.where(a_frente & np.isfinite(distancia), distancia, np.inf)
    k = int(np.argmin(distancia))
    if not distancia[k] <= alcance:
        return None
    # a fração na tela não é a do espaço em perspectiva: o inverso da profundidade é que varia em linha reta nela
    za, zb = fundo[2 * k], fundo[2 * k + 1]
    fracao = float(s[k] * za / (s[k] * za + (1.0 - s[k]) * zb))
    return tuple((pares[k, 0] + fracao * (pares[k, 1] - pares[k, 0])).tolist())


# ---- de uma vista a outra ----------------------------------------------------------------------------------------------
def entre(a: Camera, b: Camera, fracao: float) -> Camera:
    """A câmera a `fracao` do caminho de `a` até `b`, pelo giro mais curto; a distância muda na mesma razão em cada passo."""
    if fracao >= 1.0:
        return b
    qa, qb = np.array(a.rotacao), np.array(b.rotacao)
    cosseno = float(qa @ qb)
    if cosseno < 0.0:
        qb, cosseno = -qb, -cosseno
    angulo = math.acos(min(1.0, cosseno))
    if angulo > 1e-9:
        q = (math.sin((1.0 - fracao) * angulo) * qa + math.sin(fracao * angulo) * qb) / math.sin(angulo)
    else:
        q = qb
    centro = (1.0 - fracao) * np.asarray(a.centro) + fracao * np.asarray(b.centro)
    distancia = a.distancia * (b.distancia / a.distancia) ** fracao
    return Camera(tuple(centro.tolist()), distancia, _unitario(tuple(q.tolist())))


def distancia_ajustada(raio: float, janela: Janela, folga: float) -> float:
    """A que põe a esfera de raio `raio` inteira na vista, com `folga` (1.10: 10 % a mais): em perspectiva, raio·folga/sen(meio ângulo), com o
    MENOR dos dois meios ângulos; na ortográfica, em que a esfera tem o tamanho dela, raio·folga/tan."""
    meio_h = math.radians(janela.campo) / 2.0
    meio_v = math.atan(math.tan(meio_h) * janela.altura / janela.largura) if janela.largura > 0 and janela.altura > 0 else meio_h
    if janela.ortografica:
        # a meia largura da vista no plano do centro é distancia·tan(meio_h), e a meia altura, distancia·tan(meio_v)
        return folga * raio / math.tan(min(meio_h, meio_v))
    return folga * raio / math.sin(min(meio_h, meio_v))

