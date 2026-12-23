"""O DESENHO DE REFERÊNCIA que o gerador de blocos do solver monta (core/cfd/malha_bloco.py): a malha com arestas retas e células
iguais em cada tubo, de onde se reconhece cada ponto.

UM TUBO: três quadrados um dentro do outro, de meios-lados 1, 2 e 3 (o núcleo, a borda das camadas e a parede), levados em linha
reta. A seção vira oito setores e quatro quartos de núcleo: é a seção em «O» com oito faces em volta e uma célula por bloco, e
quem a numera é a mesma topologia da malha (core/cfd/topologia.py). Há uma camada de vértices em cada ponta do tubo e da
parede-alvo.

UM TÊ, sempre a 90° aqui: o ramal sai para o lado de dentro da dobra, e a perna cega segue o tubo que chega. Com x a distância à
dobra na seção, o tubo que chega acaba em −|x| do lado do ramal e em 0 do outro; o ramal começa em |x| dos dois lados; a cega
começa em |x| do lado do ramal e em 0 do outro. São as inclinações de um tê de 90° (core/cfd/esquadria.py). A ponta de um tubo é
reta em x em cada bloco, então as células dele ficam a passos iguais em cada linha: um ponto com a parte τ do caminho entre as
duas pontas está na estação τ·n.

OS TUBOS NÃO SE CRUZAM no desenho, mesmo com muitos tês: cada um tem quatro vezes o comprimento do anterior, e com isso passa por
fora de tudo o que veio antes.

`ordem_dos_pontos` desfaz o desenho: para cada ponto, em que tubo, em que estação e em que lugar da seção ele está. Um ponto de dois
ou três tubos tem de sair com o mesmo número em todos, e os números têm de ser todos os da malha, um de cada.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from core.cfd import esquadria, secao_malha
from core.cfd.malha_bloco import ENTRADA, PAREDE, PAREDE_ALVO, REGIOES, SAIDA, Malha
from core.cfd.malha_tubo import Tubo
from core.cfd.secao_malha import Secao
from core.cfd.topologia import Topologia

FOLGA = 1.0e-6             # o maior desvio de um ponto ao lugar dele no desenho, em células
COMPRIMENTO = 20.0         # o do primeiro tubo (a seção tem 6 de lado)
CRESCE = 4.0               # quantas vezes cada tubo seguinte é mais comprido
CEGA = 10.0                # o comprimento de uma perna cega
RETO_REF = esquadria.do_te(np.pi / 2.0)
# os oito lados de cada quadrado, a partir de e1 no sentido de e2, no de meio-lado 1
QUADRADO = np.array([(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)], dtype=float)
SECAO_REF = Secao(n_volta=8, n_camadas=1, n_transicao=1, h1=1.0, crescimento=1.0)
VERTICES_REF = np.concatenate([3.0 * QUADRADO, 2.0 * QUADRADO, QUADRADO, np.zeros((1, 2))])


@dataclass(frozen=True)
class _Lugar:
    """Um tubo no desenho: de onde ele sai, a direção dele e as da seção, o comprimento e as inclinações das duas pontas, cada
    uma com o quarto de volta da dobra (core/cfd/topologia.py)."""

    origem: np.ndarray
    direcao: np.ndarray
    e1: np.ndarray
    comprimento: float
    comeco: tuple[int, float, float]
    fim: tuple[int, float, float]

    @property
    def e2(self) -> np.ndarray:
        return np.cross(self.direcao, self.e1)

    def pontas(self, uv: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Onde começa e onde acaba, ao longo do tubo, a linha de cada ponto (n, 2) da seção."""
        return _ponta(uv, *self.comeco), self.comprimento + _ponta(uv, *self.fim)


def _ponta(uv: np.ndarray, quarto: int, fora: float, dentro: float) -> np.ndarray:
    x = uv[:, quarto % 2] * (1.0 if quarto % 4 < 2 else -1.0)
    return np.where(x > 0.0, fora, dentro) * np.abs(x)


PLANA = (0, 0.0, 0.0)


def _lugares(malha: Malha) -> list[_Lugar]:
    lugares: dict[int, _Lugar] = {}
    acabam = {te.chega: te for te in malha.tes}
    origem, direcao, e1 = np.zeros(3), np.array([0.0, 0.0, 1.0]), np.array([1.0, 0.0, 0.0])
    comeco, comprimento = PLANA, COMPRIMENTO
    for i in range(malha.n_na_linha):
        te = acabam.get(i)
        fim = PLANA if te is None else (te.quarto, *RETO_REF.chega)
        lugar = lugares[i] = _Lugar(origem, direcao, e1, comprimento, comeco, fim)
        if te is None:
            break
        no = origem + comprimento * direcao
        lugares[te.cega] = _Lugar(no, direcao, e1, CEGA, (te.quarto, *RETO_REF.cega), PLANA)
        fora = (e1, lugar.e2, -e1, -lugar.e2)[te.quarto]           # o oposto do ramal
        dobra = np.cross(direcao, -fora)
        origem, direcao, e1 = no, -fora, (e1 @ fora) * direcao + (e1 @ dobra) * dobra
        comeco, comprimento = (te.quarto, *RETO_REF.sai), comprimento * CRESCE
    return [lugares[i] for i in range(len(malha.tubos))]


def niveis(tubo: Tubo) -> list[int]:
    """As estações do tubo em que o desenho tem uma camada de vértices: as pontas dele e as da parede-alvo."""
    return sorted({0, tubo.alvo0, tubo.alvo1, tubo.n_ao_longo})


def celulas_dos_blocos(s: Secao) -> list[tuple[int, int]]:
    """As células de cada bloco da seção nas duas direções dela, na ordem dos quadriláteros de SECAO_REF."""
    meio = s.n_lado // 2
    return [(s.n_camadas, meio)] * 8 + [(s.n_transicao, meio)] * 8 + [(meio, meio)] * 4


def dicionario_blocos(malha: Malha) -> dict:
    """O dicionário do gerador de blocos para o desenho."""
    dos_tubos = [niveis(tubo) for tubo in malha.tubos]
    topo = Topologia(SECAO_REF, [len(n) for n in dos_tubos], malha.tes)
    vertices = np.empty((topo.n_pontos, 3))
    celulas = celulas_dos_blocos(malha.secao)
    q = secao_malha.quadrilateros(SECAO_REF)
    blocos: list[str] = []
    faces: dict[str, list[str]] = {nome: [] for nome in REGIOES}
    for i, (tubo, lugar) in enumerate(zip(malha.tubos, _lugares(malha))):
        a, b = lugar.pontas(VERTICES_REF)
        plano = lugar.origem + VERTICES_REF[:, :1] * lugar.e1 + VERTICES_REF[:, 1:] * lugar.e2
        for k, nivel in enumerate(dos_tubos[i]):
            parte = nivel / tubo.n_ao_longo
            vertices[topo.numeros(i, k)] = plano + (a + parte * (b - a))[:, None] * lugar.direcao
        for k, (za, zb) in enumerate(zip(dos_tubos[i], dos_tubos[i][1:])):
            antes, depois = topo.numeros(i, k), topo.numeros(i, k + 1)
            blocos += [f"hex ({_rotulos(antes[c])} {_rotulos(depois[c])}) ({nx} {ny} {zb - za}) simpleGrading (1 1 1)"
                       for c, (nx, ny) in zip(q, celulas)]
            parede = PAREDE_ALVO if tubo.alvo0 <= za and zb <= tubo.alvo1 else PAREDE
            faces[parede] += [f"({antes[j]} {antes[(j + 1) % 8]} {depois[(j + 1) % 8]} {depois[j]})" for j in range(8)]
        if tubo.comeco is None:
            faces[ENTRADA] += [f"({_rotulos(topo.numeros(i, 0)[c[::-1]])})" for c in q]
        if tubo.fim is None:
            regiao = SAIDA if not tubo.cego else PAREDE_ALVO if tubo.fundo_alvo else PAREDE
            faces[regiao] += [f"({_rotulos(topo.ultima(i)[c])})" for c in q]
    contorno: list = []
    for nome in REGIOES:
        contorno += [nome, {"type": "wall" if nome in (PAREDE, PAREDE_ALVO) else "patch", "faces": faces[nome]}]
    return {"scale": 1, "vertices": [f"({x!r} {y!r} {z!r})" for x, y, z in vertices.tolist()], "blocks": blocos, "edges": [],
            "boundary": contorno}


def _rotulos(numeros: np.ndarray) -> str:
    return " ".join(str(n) for n in numeros)


def ordem_dos_pontos(malha: Malha, referencia: np.ndarray) -> np.ndarray:
    """Para cada ponto do desenho, como o gerador o devolveu, o número dele na malha. ValueError quando os pontos não são os do
    desenho, um a um."""
    if referencia.shape != (malha.n_pontos, 3):
        raise ValueError(f"pontos do gerador: {referencia.shape}, esperados {(malha.n_pontos, 3)}")
    numero = np.full(len(referencia), -1, dtype=np.int64)
    for i, (tubo, lugar) in enumerate(zip(malha.tubos, _lugares(malha))):
        r = referencia - lugar.origem
        uv, ao_longo = np.column_stack([r @ lugar.e1, r @ lugar.e2]), r @ lugar.direcao
        quais = np.flatnonzero(np.abs(uv).max(axis=1) <= 3.0 + FOLGA)
        a, b = lugar.pontas(uv[quais])
        parte = (ao_longo[quais] - a) / (b - a)
        no_tubo = np.abs(parte - 0.5) <= 0.5 + FOLGA / tubo.n_ao_longo
        quais, parte = quais[no_tubo], parte[no_tubo]
        achados = malha.topologia.numerar(i, _inteiro(parte * tubo.n_ao_longo), na_secao(malha.secao, uv[quais]))
        if np.any((numero[quais] >= 0) & (numero[quais] != achados)):
            raise ValueError("um ponto do gerador com dois números")
        numero[quais] = achados
    if not np.array_equal(np.sort(numero), np.arange(malha.n_pontos)):
        raise ValueError("os pontos do gerador não são os do desenho de referência")
    return numero


def na_secao(s: Secao, uv: np.ndarray) -> np.ndarray:
    """O número na seção (core/cfd/secao_malha.py) de cada ponto (n, 2) dos três quadrados."""
    n, volta = s.n_lado, s.n_volta
    x, y = uv.T
    longe = np.maximum(np.abs(x), np.abs(y))              # o quadrado em que o ponto está: 1 a 3 nos anéis
    # os anéis: 3 é a parede (m = 0), 2 a borda das camadas, 1 a do núcleo
    anel = np.where(longe >= 2.0, (3.0 - longe) * s.n_camadas, s.n_camadas + (2.0 - longe) * s.n_transicao)
    # a posição em volta, de −1 a 1 em cada lado, na ordem dos raios
    com = np.where(longe > 0.0, longe, 1.0)
    u, v = x / com, y / com
    folga = 1.0 - FOLGA
    quarto = np.select([(u >= folga) & (v < folga), (v >= folga) & (u > -folga), u <= -folga], [0, 1, 2], 3)
    lado = np.select([quarto == 0, quarto == 1, quarto == 2], [v, -u, -v], u)
    raio = (quarto * n + (lado + 1.0) / 2.0 * n - volta // 8) % volta
    dentro = longe < 1.0 - 0.5 / n
    numero = np.empty(len(uv), dtype=np.int64)
    fora = ~dentro
    numero[fora] = _inteiro(anel[fora]) * volta + _inteiro(raio[fora]) % volta
    i, k = _inteiro((x[dentro] + 1.0) / 2.0 * n), _inteiro((y[dentro] + 1.0) / 2.0 * n)
    numero[dentro] = volta * s.n_aneis + (i - 1) * (n - 1) + (k - 1)
    return numero


def _inteiro(valores: np.ndarray) -> np.ndarray:
    inteiro = np.rint(valores)
    if len(valores) and float(np.abs(valores - inteiro).max()) > FOLGA * max(1.0, float(np.abs(valores).max())):
        raise ValueError("um ponto do gerador fora do desenho de referência")
    return inteiro.astype(np.int64)
