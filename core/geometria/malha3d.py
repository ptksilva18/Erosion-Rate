"""As MALHAS de triângulos da vista 3D (a aba Model, fase 5): o tubo varrido ao longo de uma linha de centro, o tronco
de cone, a esfera e o disco — em METROS, no sistema da rota (x leste, y norte, z para cima), sem Qt e sem numpy.

O tubo de raio r ao longo dos pontos P_0 … P_m (`tubo_varrido`) é a superfície EXATA dos cilindros de raio r em
volta de cada trecho P_i P_{i+1}, emendados em meia-esquadria (a mitra):
  - nas pontas, o anel fica no plano perpendicular ao trecho: P + r·e_k, com e_k = cos φ_k·u + sin φ_k·v
    ((u, v, w) a base ortonormal destra de `base_ortonormal`, w a direção do trecho, φ_k = 2πk/n, k = 0 … n − 1);
  - num ponto interno, o anel fica no plano BISSETOR, de normal b = (w_a + w_b)/|w_a + w_b| (w_a e w_b as
    direções unitárias do trecho que chega e do que sai): X_k = P + r·e_k + t_k·w_a com t_k = −r·(e_k·b)/(w_a·b),
    o ponto do cilindro que chega que cai no plano bissetor. A reflexão no plano bissetor leva um cilindro no
    outro, então X_k está a r do eixo dos DOIS trechos (a elipse da mitra, de semi-eixos r e r/cos(δ/2)) — sem
    fresta e sem sobreposição. Para o trecho seguinte, e′_k é a parte de X_k − P perpendicular a w_b, normalizada;
    a aresta de X_k ao anel seguinte é paralela a w_b: uma geratriz do cilindro.
  A mitra só vale até `LIMITE_MITRA_GRAUS` de deflexão (a elipse cresce com 1/cos(δ/2) e degenera em 180°); acima
  disso quem chama corta o tubo e põe uma esfera de raio r no ponto (a junta redonda: o tubo como a soma de
  Minkowski da linha com a bola de raio r, também exata).

Cada trecho do tubo sai como uma peça com os SEUS vértices (os dois anéis copiados), para a tela pintar cada trecho
com a cor dele sem misturar a do vizinho. Os triângulos têm a face de fora no sentido anti-horário (a normal
(B − A) × (C − A) aponta para fora): a régua confere.

A malha é a imagem da geometria, não um dado da conta: o número de lados (`LADOS`) e de paralelos (`PARALELOS`) é a
resolução do desenho. Todo vértice está na superfície verdadeira (ao arredondamento do float); só as faces planas
entre eles são cordas.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

Ponto3 = tuple[float, float, float]
Face = tuple[int, int, int]

LADOS = 24                 # os lados de um anel (a volta do tubo)
PARALELOS = 12             # as faixas da esfera do polo norte ao sul
LIMITE_MITRA_GRAUS = 90.0  # acima desta deflexão a emenda é a junta redonda (a esfera), não a mitra


@dataclass(frozen=True)
class Malha:
    vertices: tuple[Ponto3, ...]
    faces: tuple[Face, ...]


# ---- os vetores -------------------------------------------------------------------------------------------------
def soma(a: Ponto3, b: Ponto3) -> Ponto3:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def diferenca(a: Ponto3, b: Ponto3) -> Ponto3:
    """a − b."""
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def vezes(k: float, a: Ponto3) -> Ponto3:
    return (k * a[0], k * a[1], k * a[2])


def escalar(a: Ponto3, b: Ponto3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def vetorial(a: Ponto3, b: Ponto3) -> Ponto3:
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norma(a: Ponto3) -> float:
    return math.hypot(*a)


def unitario(a: Ponto3) -> Ponto3:
    n = norma(a)
    if n == 0.0:
        raise ValueError("vetor nulo")
    return (a[0] / n, a[1] / n, a[2] / n)


def deflexao_graus(w_a: Ponto3, w_b: Ponto3) -> float:
    """O ângulo entre duas direções: atan2(|w_a × w_b|, w_a · w_b) [°] (a forma exata perto de 0° e de 180°, como
    core.geometria.rota.deflexao_graus)."""
    return math.degrees(math.atan2(norma(vetorial(w_a, w_b)), escalar(w_a, w_b)))


def base_ortonormal(w: Ponto3) -> tuple[Ponto3, Ponto3]:
    """(u, v) unitários com (u, v, w) destra (u × v = w), para w unitário: u = w × e/|w × e|, com e o eixo
    coordenado em que w tem a MENOR componente (o mais longe de paralelo a w), e v = w × u."""
    menor = min(range(3), key=lambda i: abs(w[i]))
    e = tuple(1.0 if i == menor else 0.0 for i in range(3))
    u = unitario(vetorial(w, e))
    return u, vetorial(w, u)


# ---- as peças ---------------------------------------------------------------------------------------------------
def _faixa(n: int, inicio_a: int, inicio_b: int) -> list[Face]:
    """Os 2n triângulos entre o anel A (vértices inicio_a … +n−1) e o anel B, de face para fora quando os anéis giram
    no sentido anti-horário em volta do eixo de A para B."""
    faces: list[Face] = []
    for k in range(n):
        k1 = (k + 1) % n
        faces.append((inicio_a + k, inicio_a + k1, inicio_b + k))
        faces.append((inicio_a + k1, inicio_b + k1, inicio_b + k))
    return faces


def _anel(centro: Ponto3, direcoes: list[Ponto3], raio: float) -> list[Ponto3]:
    return [soma(centro, vezes(raio, e)) for e in direcoes]


def _direcoes(w: Ponto3, lados: int) -> list[Ponto3]:
    """e_k = cos φ_k·u + sin φ_k·v, φ_k = 2πk/n (anti-horário em volta de w)."""
    u, v = base_ortonormal(w)
    saida = []
    for k in range(lados):
        phi = 2.0 * math.pi * k / lados
        c, s = math.cos(phi), math.sin(phi)
        saida.append(unitario((c * u[0] + s * v[0], c * u[1] + s * v[1], c * u[2] + s * v[2])))
    return saida


def tubo_varrido(pontos: list[Ponto3], raio: float, lados: int = LADOS) -> list[Malha]:
    """O tubo de raio `raio` ao longo de `pontos` (o docstring do módulo): uma malha por trecho, na ordem. Recusa
    (ValueError) menos de dois pontos, dois pontos seguidos iguais, raio que não é positivo e uma deflexão acima
    de LIMITE_MITRA_GRAUS (quem chama corta o tubo ali)."""
    if len(pontos) < 2:
        raise ValueError("poucos pontos")
    if not raio > 0.0:
        raise ValueError("raio")
    direcoes_trecho = [unitario(diferenca(b, a)) for a, b in zip(pontos, pontos[1:])]
    e = _direcoes(direcoes_trecho[0], lados)
    aneis = [_anel(pontos[0], e, raio)]
    for i in range(1, len(pontos) - 1):
        w_a, w_b = direcoes_trecho[i - 1], direcoes_trecho[i]
        if deflexao_graus(w_a, w_b) > LIMITE_MITRA_GRAUS:
            raise ValueError("deflexão acima da mitra")
        b = unitario(soma(w_a, w_b))
        cos_ab = escalar(w_a, b)
        anel = []
        for e_k in e:
            t = -raio * escalar(e_k, b) / cos_ab
            anel.append(soma(soma(pontos[i], vezes(raio, e_k)), vezes(t, w_a)))
        aneis.append(anel)
        novas = []
        for x in anel:
            rel = diferenca(x, pontos[i])
            novas.append(unitario(diferenca(rel, vezes(escalar(rel, w_b), w_b))))
        e = novas
    aneis.append(_anel(pontos[-1], e, raio))
    faces = tuple(_faixa(lados, 0, lados))
    return [Malha(tuple(a) + tuple(b), faces) for a, b in zip(aneis, aneis[1:])]


def tronco(a: Ponto3, b: Ponto3, raio_a: float, raio_b: float, lados: int = LADOS) -> Malha:
    """O tronco de cone (o cilindro, com raio_a = raio_b) de eixo a → b, com os anéis perpendiculares ao eixo, sem
    tampas."""
    if not (raio_a > 0.0 and raio_b > 0.0):
        raise ValueError("raio")
    e = _direcoes(unitario(diferenca(b, a)), lados)
    return Malha(tuple(_anel(a, e, raio_a)) + tuple(_anel(b, e, raio_b)), tuple(_faixa(lados, 0, lados)))


def disco(centro: Ponto3, normal: Ponto3, raio: float, lados: int = LADOS) -> Malha:
    """O disco de raio `raio` no plano perpendicular a `normal` (unitário), de face para o lado da normal: o centro
    e um anel, n triângulos."""
    if not raio > 0.0:
        raise ValueError("raio")
    e = _direcoes(normal, lados)
    vertices = (centro,) + tuple(_anel(centro, e, raio))
    return Malha(vertices, tuple((0, 1 + k, 1 + (k + 1) % lados) for k in range(lados)))


def setor_anular(eixo_xy: tuple[float, float], z0: float, z1: float, r_interno: float, r_externo: float,
                 phi0_graus: float, phi1_graus: float, lados: int = LADOS) -> Malha:
    """O SÓLIDO de revolução em volta do eixo vertical que passa por `eixo_xy`, de z0 a z1, entre os raios r_interno
    (0 = cheio até o eixo) e r_externo, só entre os ângulos φ0 e φ1 [°] (de +x, anti-horário visto de cima; φ1 − φ0
    = 360 é a volta inteira, sem as faces do corte). É a peça CORTADA da vista 3D do choke (core/geometria/
    choke_3d.py): o corpo e a gaiola com a metade da frente tirada, para o que está dentro se ver.

    A volta sai em N = ⌈(φ1 − φ0)/(360/lados)⌉ passos iguais; cada vértice está na superfície verdadeira (os cilindros
    r = r_interno e r = r_externo, os planos z = z0 e z = z1 e os dois planos do corte). As superfícies curvas
    repartem os vértices (o sombreamento liso); cada face plana tem os seus (a aresta viva). Cada triângulo sai de
    face para FORA do sólido: a sua normal (B − A) × (C − A) tem o sentido da normal de fora daquela superfície (a
    radial, ±z, ou a perpendicular ao plano do corte), e o par trocado quando não tem (a régua confere)."""
    if not (r_externo > r_interno >= 0.0) or not z1 > z0:
        raise ValueError("medidas")
    volta = phi1_graus - phi0_graus
    if not 0.0 < volta <= 360.0:
        raise ValueError("ângulos")
    inteiro = volta == 360.0
    passos = max(1, math.ceil(volta / (360.0 / lados)))
    angulos = [math.radians(phi0_graus + volta * j / passos) for j in range(passos + 1)]
    cx, cy = eixo_xy
    vertices: list[Ponto3] = []
    faces: list[Face] = []

    def ponto(r: float, phi: float, z: float) -> Ponto3:
        return (cx + r * math.cos(phi), cy + r * math.sin(phi), z)

    def triangulo(a: int, b: int, c: int, normal: Ponto3) -> None:
        va, vb, vc = vertices[a], vertices[b], vertices[c]
        if escalar(vetorial(diferenca(vb, va), diferenca(vc, va)), normal) < 0.0:
            b, c = c, b
        faces.append((a, b, c))

    def quadrilatero(a: int, b: int, c: int, d: int, normal: Ponto3) -> None:
        triangulo(a, b, c, normal)
        triangulo(a, c, d, normal)

    def cilindro(r: float, para_fora: bool) -> None:
        inicio = len(vertices)
        for phi in angulos:
            vertices.extend((ponto(r, phi, z0), ponto(r, phi, z1)))
        for j in range(passos):
            meio = (angulos[j] + angulos[j + 1]) / 2.0
            radial = (math.cos(meio), math.sin(meio), 0.0)
            quadrilatero(inicio + 2 * j, inicio + 2 * j + 2, inicio + 2 * j + 3, inicio + 2 * j + 1,
                         radial if para_fora else vezes(-1.0, radial))

    def tampa(z: float, normal: Ponto3) -> None:
        for j in range(passos):
            inicio = len(vertices)
            a, b = angulos[j], angulos[j + 1]
            if r_interno > 0.0:
                vertices.extend((ponto(r_interno, a, z), ponto(r_externo, a, z), ponto(r_externo, b, z),
                                 ponto(r_interno, b, z)))
                quadrilatero(inicio, inicio + 1, inicio + 2, inicio + 3, normal)
            else:
                vertices.extend(((cx, cy, z), ponto(r_externo, a, z), ponto(r_externo, b, z)))
                triangulo(inicio, inicio + 1, inicio + 2, normal)

    def corte(phi: float, normal: Ponto3) -> None:
        inicio = len(vertices)
        vertices.extend((ponto(r_interno, phi, z0), ponto(r_externo, phi, z0), ponto(r_externo, phi, z1),
                         ponto(r_interno, phi, z1)))
        quadrilatero(inicio, inicio + 1, inicio + 2, inicio + 3, normal)

    cilindro(r_externo, True)
    if r_interno > 0.0:
        cilindro(r_interno, False)
    tampa(z1, (0.0, 0.0, 1.0))
    tampa(z0, (0.0, 0.0, -1.0))
    if not inteiro:
        a, b = angulos[0], angulos[-1]
        corte(a, (math.sin(a), -math.cos(a), 0.0))     # o plano de φ0: para fora é o sentido horário
        corte(b, (-math.sin(b), math.cos(b), 0.0))     # o de φ1: o anti-horário
    return Malha(tuple(vertices), tuple(faces))


def esfera(centro: Ponto3, raio: float, lados: int = LADOS, paralelos: int = PARALELOS) -> Malha:
    """A esfera UV: os dois polos (±z) e paralelos − 1 anéis no ângulo polar πj/paralelos, cada um com `lados`
    vértices em c + r·(sin θ cos φ, sin θ sin φ, cos θ); faces para fora."""
    if not raio > 0.0:
        raise ValueError("raio")
    vertices: list[Ponto3] = [soma(centro, (0.0, 0.0, raio))]
    for j in range(1, paralelos):
        theta = math.pi * j / paralelos
        st, ct = math.sin(theta), math.cos(theta)
        for k in range(lados):
            phi = 2.0 * math.pi * k / lados
            vertices.append(soma(centro, vezes(raio, unitario((st * math.cos(phi), st * math.sin(phi), ct)))))
    vertices.append(soma(centro, (0.0, 0.0, -raio)))
    sul = len(vertices) - 1
    faces: list[Face] = [(0, 1 + k, 1 + (k + 1) % lados) for k in range(lados)]
    for j in range(paralelos - 2):
        a, b = 1 + j * lados, 1 + (j + 1) * lados
        for k in range(lados):
            k1 = (k + 1) % lados
            faces.append((a + k, b + k, a + k1))
            faces.append((a + k1, b + k, b + k1))
    ultimo = 1 + (paralelos - 2) * lados
    faces += [(sul, ultimo + (k + 1) % lados, ultimo + k) for k in range(lados)]
    return Malha(tuple(vertices), tuple(faces))
