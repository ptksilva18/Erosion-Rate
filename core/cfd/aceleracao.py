"""A ACELERAÇÃO DO FLUIDO, Du/Dt = u·∇u, de que saem duas forças no grão: a do gradiente de pressão e a da massa virtual
(core/cfd/escrita_areia.py). O solver das partículas a calcula sozinho, e numa parede lisa a conta dele serve. Numa QUINA da parede
(core/cfd/quinas.py), não, e o programa lhe entrega esta.

O DEFEITO QUE ISTO TIRA. O fluido vira na quina, e a virada é uma aceleração. À altura η em cima da parede ela acontece numa distância da
ordem de η, dos dois lados da quina. A conta por células a espalha pelo comprimento Δ delas, que é muito maior junto da parede: o grão que
passa rente é empurrado contra a parede desde o começo da célula, bate nela antes da quina, e aparece uma faixa de desgaste da largura de
uma célula, que muda com a malha.

O CONSERTO. O escoamento de um fluido sem viscosidade que segue uma parede que vira o ângulo pequeno θ em x = 0 tem, à altura η, a direção
θ·(1/2 + arctan(x/η)/π), que muda numa distância da ordem de η. O grão rente à parede ganha dela uma velocidade contra a parede proporcional,
antes da quina, a
    v(x) = V·(2/π)·arctan(η/|x|),     V = v(0), a da quina.
Os grãos que a parede apanha num trecho dx são os que estavam à altura v·dx/U dela, e o desgaste de cada um, num choque raso, é proporcional a
v. O desgaste que a virada faz vai então com
    ∫ v² dx = (4·ln 2/π)·η·V²
A conta por células põe a virada nas duas camadas de cada lado da quina (a velocidade na célula encostada nela entra nas contas das duas), e a
velocidade ganha cresce em linha reta em cada uma: ∫ v² dx = L·V², com L a soma de Δ·(v_0² + v_0·v_1 + v_1²)/(3·V²) nas duas, v_0 e v_1 nas pontas
de cada uma. Nessas quatro camadas, a parte da aceleração perpendicular à parede é multiplicada por
    w = √((4·ln 2/π)·η/L),     1 no máximo,
que dá à parede o mesmo desgaste. O peso cai junto da parede, e é 1 onde a célula é mais curta que duas vezes a altura: ali a malha já resolve a
virada.

O QUE NÃO É DA QUINA fica inteiro: a aceleração que vem da curvatura da própria parede, a de um cordão de solda, u²·κ, com κ a mudança da normal
por metro do lado dela; e a virada que passa de θ/2, a que a quina dá de cada lado. Num tê, θ vai do canto da boca, onde é o ângulo das duas
paredes, a zero na dobra, e do lado oposto ao ramal não há quina nenhuma.

η é a altura do CENTRO do grão (core/cfd/fluido_do_grao.py): na parede ela é o raio dele. A fórmula é a dos ângulos pequenos; numa quina de
90°, a da boca de um tê, fica a ordem de grandeza da distância em que o fluido vira. O desgaste junto da quina sai certo e espalhado pelo
comprimento da célula, quando o de verdade fica a uns poucos raios do grão dela.

A CONTA POR CÉLULAS é a do solver (Gauss, com a velocidade na face interpolada em linha reta entre os dois centros), e na parede o gradiente
troca a parte perpendicular pela da face.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from core.cfd import quinas, secao_malha
from core.cfd.malha_bloco import Malha, centro_e_area
from core.cfd.quinas import Lado
from core.cfd.superficie import Superficie

CAMADAS = 2                      # as de cada lado de uma quina em que a conta por células põe a virada
FACES_POR_VEZ = 400_000          # as que se medem de uma vez: a memória da conta não cresce com a malha


@dataclass(frozen=True)
class _Arestas:
    """As da seção."""

    da_secao: np.ndarray             # (m, 4): os pontos de cada célula (core/cfd/secao_malha.quadrilateros)
    pontos: np.ndarray               # (arestas, 2): na ordem da primeira célula de cada uma
    celulas: np.ndarray              # (arestas, 2): a primeira e a segunda; −1 onde a aresta é a parede
    da_celula: np.ndarray            # (m, 4): as de cada célula

    @property
    def dos_lados(self) -> list[tuple[np.ndarray, np.ndarray]]:
        """Os quatro lados das células: (a aresta de cada uma, +1 quando ela é a primeira célula da aresta e −1 quando é a segunda)."""
        return [(quais, np.where(self.celulas[quais, 0] == np.arange(len(quais)), 1.0, -1.0)) for quais in self.da_celula.T]


@dataclass(frozen=True)
class _Tubo:
    """As medidas das células e das faces de um tubo: n camadas de m células, e as faces entre elas."""

    planos: tuple[np.ndarray, np.ndarray]        # (n + 1, m, 3): o centro e a área, para jusante, das faces ao longo do tubo
    lados: tuple[np.ndarray, np.ndarray]         # (n, arestas, 3): as da seção, a área para fora da primeira célula da aresta
    arestas: _Arestas
    centro: np.ndarray                           # (n, m, 3)
    volume: np.ndarray                           # (n, m)


def _medir(cantos: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """O centro e a área das faces (…, 4, 3), umas tantas de cada vez."""
    faces = cantos.reshape(-1, 4, 3)
    partes = [centro_e_area(faces[i:i + FACES_POR_VEZ]) for i in range(0, len(faces), FACES_POR_VEZ)]
    return tuple(np.concatenate([p[j] for p in partes]).reshape(*cantos.shape[:-2], 3) for j in (0, 1))


def _arestas(q: np.ndarray) -> _Arestas:
    pontos = np.stack([q, np.roll(q, -1, axis=1)], axis=2).reshape(-1, 2)
    _u, primeira, indice = np.unique(np.sort(pontos, axis=1), axis=0, return_index=True, return_inverse=True)
    indice = indice.reshape(-1)
    celulas = np.full((len(primeira), 2), -1, dtype=np.int64)
    celulas[:, 0] = primeira // 4
    outras = np.setdiff1d(np.arange(len(pontos)), primeira)
    celulas[indice[outras], 1] = outras // 4
    return _Arestas(q, pontos[primeira], celulas, indice.reshape(-1, 4))


def _do_tubo(pontos: np.ndarray, arestas: _Arestas) -> _Tubo:
    """`pontos`: os das estações do tubo (n + 1, da seção, 3). O centro e o volume das células são os do solver: as pirâmides das seis faces
    até a média dos centros delas (core/cfd/malha_bloco.centro_das_celulas)."""
    planos, (p, r) = _medir(pontos[:, arestas.da_secao]), arestas.pontos.T
    lados = _medir(np.stack([pontos[:-1, p], pontos[:-1, r], pontos[1:, r], pontos[1:, p]], axis=2))
    meio = (planos[0][:-1] + planos[0][1:] + sum(lados[0][:, quais] for quais, _sinal in arestas.dos_lados)) / 6.0
    volume, centro = np.zeros(meio.shape[:2]), np.zeros(meio.shape)
    for c, a, sinal in ((planos[0][:-1], planos[1][:-1], -1.0), (planos[0][1:], planos[1][1:], 1.0),
                        *((lados[0][:, quais], lados[1][:, quais], sinal) for quais, sinal in arestas.dos_lados)):
        piramide = (a * (c - meio)).sum(axis=2) * sinal
        volume += piramide
        centro += piramide[..., None] * c
    return _Tubo(planos, lados, arestas, 0.75 * centro / volume[..., None] + 0.25 * meio, volume / 3.0)


def _peso(area: np.ndarray, face: np.ndarray, daqui: np.ndarray, de_la: np.ndarray) -> np.ndarray:
    """O da célula `daqui` na interpolação até a face, com as distâncias medidas na normal dela."""
    a, b = (np.abs((area * (face - centro)).sum(axis=-1, keepdims=True)) for centro in (daqui, de_la))
    return b / (a + b)


def peso_da_virada(altura: np.ndarray, espalhada: np.ndarray) -> np.ndarray:
    """w do docstring do módulo. `altura`: η; `espalhada`: L."""
    certa = 4.0 * math.log(2.0) / math.pi * altura
    return np.sqrt(np.divide(certa, espalhada, out=np.ones_like(certa), where=espalhada > certa))


@dataclass(frozen=True)
class Aceleracao:
    """[m/s²]"""

    celulas: np.ndarray | list[np.ndarray]       # (células, 3) na ordem do solver, ou um arranjo (n, m, 3) por tubo
    parede: np.ndarray                           # (faces, 3), na ordem de core/cfd/superficie.py


def calcular(malha: Malha, parede: Superficie, velocidade: list[np.ndarray], na_parede: np.ndarray, raio: float,
             encontros: list[quinas.Encontro]) -> Aceleracao:
    """`velocidade`: a das células, um arranjo (n, m, 3) por tubo; `na_parede`: a de cada face da parede, na ordem de `parede` [m/s]."""
    arestas = _arestas(secao_malha.quadrilateros(malha.secao))
    tubos = [_do_tubo(tubo.secoes(), arestas) for tubo in malha.tubos]
    saida = _por_celulas(malha, tubos, parede, velocidade, na_parede, encontros)
    # as partes de cada tubo, nos mesmos arranjos: o que `_tratar` muda nelas muda na saída
    centros, normais, u_parede, nas_faces = (parede.na_parede(x).lados for x in (parede.centros, parede.normais, na_parede, saida.parede))
    das_quinas = sorted((x.tubo, x.camada + x.ponta) for encontro in encontros for x in (encontro.a, encontro.b))
    for encontro in encontros:
        lados = encontro.a, encontro.b
        das_faces = [normais[x.tubo][x.camada, x.na_secao[encontro.a.na_secao < malha.secao.n_volta]] for x in lados]
        das_celulas = [normais[x.tubo][x.camada][_mais_perto(tubos[x.tubo].centro[x.camada], centros[x.tubo][x.camada],
                                                             normais[x.tubo][x.camada])[1]][x.na_secao] for x in lados]
        meio_angulo = [quinas.angulo(*normais_dos_dois) / 2.0 for normais_dos_dois in (das_celulas, das_faces)]
        for lado in lados:
            i = lado.tubo
            _tratar(malha, tubos[i], velocidade[i], saida.celulas[i], u_parede[i], nas_faces[i], centros[i], normais[i], raio, lado,
                    _camadas(malha, lado, [plano for tubo, plano in das_quinas if tubo == i]), *meio_angulo)
    return saida


def _por_celulas(malha: Malha, tubos: list[_Tubo], parede: Superficie, velocidade: list[np.ndarray], na_parede: np.ndarray,
                 encontros: list[quinas.Encontro]) -> Aceleracao:
    """A da conta do solver, sem o tratamento das quinas."""
    volta, u_parede = malha.secao.n_volta, parede.na_parede(na_parede)
    nos_planos = _nos_planos(tubos, velocidade, u_parede.fundos, encontros)
    centros, normais = (parede.na_parede(valores) for valores in (parede.centros, parede.normais))
    nas_celulas, nos_lados, fundos = [], [], []
    for i, (t, u) in enumerate(zip(tubos, velocidade)):
        gradiente = _gradiente(t, u, nos_planos[i], u_parede.lados[i])
        nas_celulas.append(np.einsum("nmi,nmij->nmj", u, gradiente))
        nos_lados.append(_na_face(gradiente[:, :volta], u[:, :volta], u_parede.lados[i], t.centro[:, :volta], centros.lados[i],
                                  normais.lados[i]).reshape(-1, 3))
        if i in u_parede.fundos:
            fundos.append(_na_face(gradiente[-1], u[-1], u_parede.fundos[i], t.centro[-1], centros.fundos[i], normais.fundos[i]))
    return Aceleracao(nas_celulas, np.concatenate([*nos_lados, *fundos]))


def _na_face(gradiente: np.ndarray, dentro: np.ndarray, u: np.ndarray, celula: np.ndarray, face: np.ndarray, normal: np.ndarray) -> np.ndarray:
    """A de cada face da parede, com a parte perpendicular do gradiente trocada pela da face."""
    distancia = ((face - celula) * normal).sum(axis=-1, keepdims=True)
    perpendicular = (u - dentro) / distancia - (normal[..., None, :] @ gradiente)[..., 0, :]
    return (u[..., None, :] @ gradiente)[..., 0, :] + (u * normal).sum(axis=-1, keepdims=True) * perpendicular


def _nos_planos(tubos: list[_Tubo], velocidade: list[np.ndarray], fundos: dict[int, np.ndarray],
                encontros: list[quinas.Encontro]) -> list[np.ndarray]:
    """A velocidade nas faces ao longo de cada tubo (n + 1, m, 3). Nas pontas do domínio ela é a da célula."""
    saida = []
    for i, (t, u) in enumerate(zip(tubos, velocidade)):
        no_plano = np.empty((len(u) + 1, *u.shape[1:]))
        no_plano[0], no_plano[-1] = u[0], fundos.get(i, u[-1])
        peso = _peso(t.planos[1][1:-1], t.planos[0][1:-1], t.centro[:-1], t.centro[1:])
        no_plano[1:-1] = peso * u[:-1] + (1.0 - peso) * u[1:]
        saida.append(no_plano)
    for encontro in encontros:
        a, b = encontro.a, encontro.b
        if a.tubo == b.tubo:
            continue
        centro, area = (m[a.camada + a.ponta][a.na_secao] for m in tubos[a.tubo].planos)
        peso = _peso(area, centro, *(tubos[x.tubo].centro[x.camada][x.na_secao] for x in (a, b)))
        valor = peso * velocidade[a.tubo][a.camada][a.na_secao] + (1.0 - peso) * velocidade[b.tubo][b.camada][b.na_secao]
        for x in (a, b):
            saida[x.tubo][x.camada + x.ponta][x.na_secao] = valor
    return saida


def _gradiente(t: _Tubo, u: np.ndarray, nos_planos: np.ndarray, na_parede: np.ndarray) -> np.ndarray:
    """∇u de cada célula, (n, m, 3, 3): a primeira das duas últimas é a direção da derivada."""
    c0, c1 = t.arestas.celulas.T
    dentro = c1 >= 0
    centro, area = t.lados
    valor = np.empty_like(centro)
    peso = _peso(area[:, dentro], centro[:, dentro], t.centro[:, c0[dentro]], t.centro[:, c1[dentro]])
    valor[:, dentro] = peso * u[:, c0[dentro]] + (1.0 - peso) * u[:, c1[dentro]]
    valor[:, ~dentro] = na_parede[:, c0[~dentro]]                     # a aresta da parede da célula j é a face j em volta do tubo
    fluxo = t.planos[1][..., None] * nos_planos[..., None, :]
    soma = fluxo[1:] - fluxo[:-1]
    fluxo = area[..., None] * valor[..., None, :]
    for quais, sinal in t.arestas.dos_lados:
        soma += fluxo[:, quais] * sinal[:, None, None]
    return soma / t.volume[..., None, None]


def _camadas(malha: Malha, lado: Lado, das_quinas: list[int]) -> list[int]:
    """As camadas do tubo que levam a virada deste lado da quina, a encostada nela primeiro: CAMADAS, ou a metade das que há até a quina seguinte.
    `das_quinas`: as estações do tubo em que há uma."""
    plano, passo = lado.camada + lado.ponta, 1 if lado.ponta == 0 else -1
    livres = malha.tubos[lado.tubo].n_ao_longo - plano if passo > 0 else plano
    ate_a_outra = min((abs(outra - plano) // 2 for outra in das_quinas if (outra - plano) * passo > 0), default=livres)
    return [lado.camada + passo * i for i in range(max(1, min(CAMADAS, livres, ate_a_outra)))]


def _tratar(malha: Malha, t: _Tubo, velocidade: np.ndarray, na_celula: np.ndarray, u_parede: np.ndarray, na_face: np.ndarray,
            centros: np.ndarray, normais: np.ndarray, raio: float, lado: Lado, camadas: list[int], nas_celulas: np.ndarray,
            nas_faces: np.ndarray) -> None:
    """Multiplica por w a parte da quina, nas células e nas faces da parede deste lado dela. Os arranjos são os do tubo. `nas_celulas` e
    `nas_faces`: θ/2 em cada célula do lado e em cada face da parede dele [rad]."""
    quais, volta = lado.na_secao, malha.secao.n_volta
    da_parede = quais[quais < volta]
    planos = [t.planos[0][k + (lado.ponta if i == 0 else 1 - lado.ponta)][quais] for i, k in enumerate([camadas[0], *camadas])]
    comprimentos = np.stack([np.linalg.norm(b - a, axis=1) for a, b in zip(planos, planos[1:])])             # (camadas, células)
    altura, perto = zip(*(_altura_do_grao(malha, t.centro[k], centros[k], normais[k], raio) for k in camadas))
    normal = np.stack([normais[k][j][quais] for k, j in zip(camadas, perto)])                                # (camadas, células, 3)
    u = velocidade[camadas][:, quais]
    na_quina = _so_da_quina(u, na_celula[camadas][:, quais], normal, t.centro[camadas][:, quais])
    corte = _corte(na_quina, np.linalg.norm(u, axis=2), comprimentos, np.stack([h[quais] for h in altura]), nas_celulas)
    na_celula[np.ix_(camadas, quais)] -= corte[..., None] * normal
    n = len(da_parede)                                                                                     # os da parede vêm primeiro
    normal = normais[camadas][:, da_parede]
    u = u_parede[camadas][:, da_parede]
    na_quina = _so_da_quina(u, na_face[camadas][:, da_parede], normal, centros[camadas][:, da_parede])
    corte = _corte(na_quina, np.linalg.norm(u, axis=2), comprimentos[:, :n], np.full((len(camadas), n), raio), nas_faces)
    na_face[np.ix_(camadas, da_parede)] -= corte[..., None] * normal


def _so_da_quina(u: np.ndarray, aceleracao: np.ndarray, normal: np.ndarray, onde: np.ndarray) -> np.ndarray:
    """A parte da aceleração perpendicular à parede que não vem da curvatura dela (camadas, células) [m/s²]. A normal n de uma parede curva
    muda ao longo dela, e o fluido que a segue tem a aceleração −u·(u·∇)n na direção de n."""
    curvatura = np.zeros(u.shape[:2])
    if len(u) > 1:
        ds = onde[1] - onde[0]                                         # as duas camadas são do mesmo lado: a quina não entra
        por_metro = (normal[1] - normal[0]) / (ds * ds).sum(axis=1, keepdims=True)
        curvatura = -(u * ds).sum(axis=2) * (u * por_metro).sum(axis=2)
    return (aceleracao * normal).sum(axis=2) - curvatura


def _corte(da_quina: np.ndarray, u: np.ndarray, comprimentos: np.ndarray, altura: np.ndarray, meio_angulo: np.ndarray) -> np.ndarray:
    """O que sai da aceleração perpendicular à parede em cada camada: (1 − w) da parte da quina. Uma segunda camada que vira para o outro lado
    não está levando a virada da quina, e fica como está. (camadas, células), a encostada na quina primeiro; `meio_angulo`: θ/2 (células,)."""
    aceleracao = np.where(da_quina * da_quina[0] > 0.0, np.abs(da_quina), 0.0)
    andando = u > 0.0
    ganha, vira = (np.divide(aceleracao * comprimentos, u ** n, out=np.zeros_like(u), where=andando) for n in (1, 2))
    na_ponta = np.concatenate([np.cumsum(ganha[::-1], axis=0)[::-1], np.zeros((1, u.shape[1]))])            # a velocidade ganha, até a quina
    v_0, v_1, total = na_ponta[:-1], na_ponta[1:], na_ponta[0]
    soma = (comprimentos * (v_0 * v_0 + v_0 * v_1 + v_1 * v_1)).sum(axis=0)
    espalhada = np.divide(soma, 3.0 * total * total, out=np.zeros_like(total), where=total > 0.0)
    virada = vira.sum(axis=0)
    parte = np.where(virada > meio_angulo, np.divide(meio_angulo, virada, out=np.zeros_like(virada), where=virada > 0.0), 1.0)
    return np.where(ganha > 0.0, (1.0 - peso_da_virada(altura, espalhada)) * parte * da_quina, 0.0)


def _mais_perto(celulas: np.ndarray, faces: np.ndarray, normais: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(a altura de cada célula de uma camada do tubo em cima da parede, a face da parede mais perto dela)."""
    altura = ((faces[None] - celulas[:, None]) * normais[None]).sum(axis=2)
    perto = np.argmin(altura, axis=1)
    return np.take_along_axis(altura, perto[:, None], axis=1)[:, 0], perto


def _altura_do_grao(malha: Malha, celulas: np.ndarray, faces: np.ndarray, normais: np.ndarray, raio: float) -> tuple[np.ndarray, np.ndarray]:
    """(a altura do centro do grão em cada célula de uma camada, a face mais perto dela): a da célula, mais o que core/cfd/fluido_do_grao.py soma
    nos anéis."""
    altura, perto = _mais_perto(celulas, faces, normais)
    volta, nos_aneis = malha.secao.n_volta, malha.secao.n_volta * (malha.secao.n_aneis - 1)
    dos_aneis = altura[:nos_aneis].reshape(-1, volta)
    altura[:nos_aneis] = (dos_aneis + raio * (1.0 - dos_aneis / dos_aneis[-1])).ravel()
    return altura, perto
