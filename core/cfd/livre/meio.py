"""O QUE O GRÃO ENCONTRA numa malha que não é só de tubos: a mesma conta de core/cfd/meio_do_grao.py, em que a física está escrita, para células de seis
faces de quatro pontos arrumadas de qualquer maneira.

Lá, quem está em cima de quem sai do número da célula no tubo. Aqui sai dela: a pilha em cima de uma face da parede sobe de célula em célula
(core/cfd/livre/pilhas.py), e o que as faces têm em comum em cada canto, a normal da parede lisa e a velocidade, é a média das do mesmo pedaço liso dela.
Numa malha de tubos as duas contas dão o mesmo número (tests/unit/test_cfd_livre.py).

O MIOLO de cada célula, o vértice que os tetraedros dela têm em comum, é quase sempre o centro; onde não é (core/cfd/livre/tetraedros.py), o valor de um
campo ali é o da célula mais o gradiente dela vezes o desvio. A velocidade junto da parede já vem dividida pela lei de parede, e nela só conta o desvio ao
longo da parede.

UMA PAREDE DE FORMA CONHECIDA, como a haste de uma sonda (core/cfd/sonda/paredes.py), troca a altura e a normal das pilhas pelas exatas (`Exatas`).

NUM PRISMA, que é um hexaedro com dois cantos no mesmo ponto (core/cfd/livre/costura.py), o ponto repetido entra uma vez só em cada média.

UMA CÉLULA ENTRE VÁRIAS PAREDES, num canto ou num vão estreito, tem uma linha por parede a que o grão chega nela, as das que encostam nela primeiro. A
velocidade é a da primeira, com o produto das leis de parede de todas as que encostam.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np

from core.cfd import aceleracao
from core.cfd.contorno import C_MU, K, KAPPA, OMEGA
from core.cfd.livre import pilhas
from core.cfd.livre.gauss import Gauss
from core.cfd.livre.pilhas import Camada, Encostadas
from core.cfd.livre.poliedros import Poliedros
from core.cfd.livre.tetraedros import TetraedrosLivres
from core.cfd.malha_bloco import FACES_DO_HEXAEDRO
from core.cfd.meio_do_grao import RENTE, Junto, Meio, lei
from core.cfd.superficie import Superficie
from core.dnv.avisos import ErroEntrada

CANTOS, CENTRO = 8, 8                # os cantos de uma célula, e a coluna do miolo dela nos arranjos de Junto


@dataclass(frozen=True)
class Exatas:
    """As linhas de uma parede de forma conhecida, uma por célula: a altura e a normal nos oito cantos dela e no miolo."""

    celula: np.ndarray
    face: np.ndarray                 # a da parede, na ordem da superfície
    altura: np.ndarray               # (linhas, 9) [m]
    normal: np.ndarray               # (linhas, 9, 3), para fora do fluido
    centro: np.ndarray               # (linhas,): a altura do centro da célula [m]


@dataclass(frozen=True)
class MalhaDeHexaedros:
    """A malha como a conta do grão a vê."""

    poliedros: Poliedros
    tetra: TetraedrosLivres
    celulas: np.ndarray              # (n, 8), na ordem de um hexaedro
    vizinhas: np.ndarray             # (n, 6), −1 na borda
    encostadas: Encostadas
    parede: Superficie
    na_borda: np.ndarray             # de cada face da borda de `poliedros`, a posição dela na superfície; −1 na entrada e na saída

    @property
    def pontos(self) -> np.ndarray:
        return self.poliedros.pontos


def _unitaria(v: np.ndarray) -> np.ndarray:
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def _repetidos(numeros: np.ndarray) -> np.ndarray:
    """(n, m): se cada um é o mesmo ponto de outro antes dele na linha."""
    saida = np.zeros(numeros.shape, dtype=bool)
    for canto in range(1, numeros.shape[1]):
        saida[:, canto] = (numeros[:, :canto] == numeros[:, canto:canto + 1]).any(axis=1)
    return saida


class _NosCantos:
    """O que as faces do mesmo pedaço da parede têm em comum em cada canto."""

    def __init__(self, m: MalhaDeHexaedros) -> None:
        e = m.encostadas
        self.pontos = m.celulas[e.celula[:, None], FACES_DO_HEXAEDRO[e.face]]                 # (faces, 4)
        chave = self.pontos * (int(e.pedaco.max(initial=0)) + 1) + e.pedaco[:, None]
        _quais, grupo = np.unique(chave, return_inverse=True)
        self.grupo = grupo.reshape(self.pontos.shape)
        self.conta = np.where(_repetidos(self.pontos), 0.0, 1.0).ravel()
        self.quantas = np.bincount(self.grupo.ravel(), self.conta)

    def media(self, das_faces: np.ndarray) -> np.ndarray:
        """(faces, m) → (faces, 4, m)."""
        soma = np.stack([np.bincount(self.grupo.ravel(), self.conta * np.repeat(das_faces[:, j], 4)) for j in range(das_faces.shape[1])], axis=1)
        return (soma / self.quantas[:, None])[self.grupo]


class _Pesos:
    """As médias dos centros das células em cada ponto da malha, e das faces da parede nos pontos dela (core/cfd/meio_do_grao.py)."""

    def __init__(self, m: MalhaDeHexaedros, dos_cantos: np.ndarray) -> None:
        self.m, self.dos_cantos, self.n = m, dos_cantos, len(m.pontos)
        self.conta, self.conta_na_parede = (np.where(_repetidos(x), 0.0, 1.0) for x in (m.celulas, dos_cantos))
        self.total = np.zeros(self.n)
        for canto in range(CANTOS):
            self.total += np.bincount(m.celulas[:, canto], self._um(canto), self.n)
        self.na_parede = np.zeros(self.n, dtype=bool)
        self.na_parede[dos_cantos] = True

    def _um(self, canto: int) -> np.ndarray:
        return self.conta[:, canto] / np.linalg.norm(self.m.pontos[self.m.celulas[:, canto]] - self.m.poliedros.centros, axis=1)

    def medios(self, nas_celulas: np.ndarray) -> np.ndarray:
        saida = np.zeros((self.n, nas_celulas.shape[1]))
        for canto in range(CANTOS):
            peso, onde = self._um(canto), self.m.celulas[:, canto]
            for j in range(saida.shape[1]):
                saida[:, j] += np.bincount(onde, peso * nas_celulas[:, j], self.n)
        return saida / self.total[:, None]

    def da_parede(self, nas_faces: np.ndarray) -> np.ndarray:
        centros = _meio_da_face(self.m.pontos[self.dos_cantos], self.conta_na_parede)
        saida, total = np.zeros((self.n, 3)), np.zeros(self.n)
        for canto in range(4):
            onde = self.dos_cantos[:, canto]
            peso = self.conta_na_parede[:, canto] / np.linalg.norm(self.m.pontos[onde] - centros, axis=1)
            total += np.bincount(onde, peso, self.n)
            for j in range(3):
                saida[:, j] += np.bincount(onde, peso * nas_faces[:, j], self.n)
        return np.divide(saida, total[:, None], out=saida, where=self.na_parede[:, None])


def _meio_da_face(cantos: np.ndarray, conta: np.ndarray) -> np.ndarray:
    """(faces, 3): a média dos cantos de cada uma, cada ponto uma vez."""
    saida, com_menos = cantos.mean(axis=1), np.flatnonzero(conta.min(axis=1) == 0.0)
    saida[com_menos] = (cantos[com_menos] * conta[com_menos][..., None]).sum(axis=1) / conta[com_menos].sum(axis=1)[:, None]
    return saida


class _Paredes:
    """A parte de `Junto` que não muda no tempo, e as médias que ele pede da velocidade. As linhas têm os cantos na ordem de um hexaedro; `_arrumar`
    põe-os na dos tetraedros."""

    def __init__(self, m: MalhaDeHexaedros, nos_cantos: _NosCantos, y_c: np.ndarray, raio_maximo: float, exatas: Sequence[Exatas]) -> None:
        self.m, self.nos_cantos, n = m, nos_cantos, len(m.encostadas)
        e, parede = m.encostadas, m.parede
        # a parede lisa em cada face: a normal de cada canto, quanto ela passa do meio da face plana e o maior vão entre as duas
        self.normais = _unitaria(nos_cantos.media(parede.normais))
        self.cantos = m.pontos[nos_cantos.pontos]
        passa = {(a, b): ((self.normais[:, b] - self.normais[:, a]) * (self.cantos[:, b] - self.cantos[:, a])).sum(axis=1) / 8.0
                 for a, b in ((0, 1), (1, 2), (2, 3), (3, 0), (0, 2), (1, 3))}
        self.barriga = (passa[0, 2] + passa[1, 3]) / 2.0
        self._barriga_dos_triangulos(passa)
        vao = np.maximum(np.max(list(passa.values()), axis=0), 0.0)
        de_forma = np.zeros(n, dtype=bool)                                  # as faces de uma parede de forma conhecida
        for x in exatas:
            de_forma[x.face] = True
        proprias, outras = self._das_pilhas(raio_maximo, vao, ~de_forma)
        for x in exatas:
            encostam = e.celula[x.face] == x.celula
            proprias.append(_com(x, encostam))
            if not encostam.all():
                outras.append(_com(x, ~encostam))
        self._juntar(proprias, outras)
        self.vao, self.y_c = vao[self.face], np.where(de_forma, self.referencia[:n], y_c + self.barriga)
        self.das_outras = self._com_outras()

    def _barriga_dos_triangulos(self, passa: Mapping[tuple[int, int], np.ndarray]) -> None:
        """No meio de um triângulo os três λ são 1/3, e no de uma aresta dois deles são 1/2: a parede passa ali 4/9 da soma do que passa nas três."""
        repete = _repetidos(self.nos_cantos.pontos)
        quais = np.flatnonzero(repete.any(axis=1))
        self.barriga[quais] = 4.0 / 9.0 * sum(np.where(repete[quais, a] | repete[quais, b], 0.0, x[quais]) for (a, b), x in passa.items())

    def _das_pilhas(self, raio_maximo: float, vao: np.ndarray, quais: np.ndarray) -> tuple[list[Exatas], list[Exatas]]:
        """(as linhas das células encostadas, as das outras em que o centro do maior grão ainda pode estar encostado à parede, ou a menos do vão de
        estar)."""
        m, parede, alcance = self.m, self.m.parede, (1.0 + RENTE) * raio_maximo + vao
        camada, n, proprias, outras = pilhas.primeira(m.encostadas), 1, [], []
        camada = Camada(*(x[quais] for x in (camada.faces, camada.celula, camada.embaixo, camada.em_cima)))
        while len(camada.faces):
            f = camada.faces
            altura, normal = np.empty((len(f), CENTRO + 1)), np.empty((len(f), CENTRO + 1, 3))
            linhas = np.arange(len(f))[:, None]
            for cantos in (camada.embaixo, camada.em_cima):
                onde = m.pontos[m.celulas[camada.celula[:, None], cantos]]
                altura[linhas, cantos] = ((self.cantos[f] - onde) * self.normais[f]).sum(axis=2)
                normal[linhas, cantos] = self.normais[f]
            if n == 1:
                altura[linhas, camada.embaixo] = 0.0
            ate = parede.centros[f], parede.normais[f]
            altura[:, CENTRO] = ((ate[0] - m.tetra.centros[camada.celula]) * ate[1]).sum(axis=1) + self.barriga[f]
            normal[:, CENTRO] = ate[1]
            do_centro = ((ate[0] - m.poliedros.centros[camada.celula]) * ate[1]).sum(axis=1) + self.barriga[f]
            (proprias if n == 1 else outras).append(Exatas(camada.celula, f, altura, normal, do_centro))
            no_alto = np.take_along_axis(altura, camada.em_cima, axis=1).min(axis=1)
            sobem = no_alto < alcance[f]
            acaba = m.encostadas.camadas[f] <= n
            if np.any(acaba & (no_alto < raio_maximo)):
                raise ErroEntrada("erro.cfd.grao_grande", raio=raio_maximo * 1.0e6, altura=float(no_alto[acaba].min()) * 1.0e6)
            camada, n = pilhas.seguinte(camada, np.flatnonzero(sobem & ~acaba), m.celulas, m.vizinhas), n + 1
        return proprias, outras

    def _juntar(self, proprias: list[Exatas], outras: list[Exatas]) -> None:
        m, n = self.m, len(self.m.encostadas)
        dela = {campo: np.concatenate([getattr(x, campo) for x in proprias]) for campo in Exatas.__dataclass_fields__}
        ordem = np.argsort(dela["face"], kind="stable")
        if not np.array_equal(dela["face"][ordem], np.arange(n)):
            raise ValueError("uma face da parede sem a linha dela, ou com duas")
        dela = {campo: x[ordem] for campo, x in dela.items()}
        # as linhas numeram-se nesta ordem, a das encostadas primeiro; numa célula ficam na mesma
        partes = [dela, *({campo: getattr(x, campo) for campo in Exatas.__dataclass_fields__} for x in outras)]
        self.celula, self.face, self.altura, self.normal, self.referencia = (
            np.concatenate([p[campo] for p in partes]) for campo in ("celula", "face", "altura", "normal", "centro"))
        ordem = np.argsort(self.celula, kind="stable")
        por_celula = np.bincount(self.celula, minlength=len(m.celulas))
        coluna = np.arange(len(ordem)) - np.repeat(np.cumsum(por_celula) - por_celula, por_celula)
        self.linhas = np.full((len(m.celulas), max(2, int(por_celula.max(initial=0)))), -1, dtype=np.int32)
        self.linhas[self.celula[ordem], coluna] = ordem

    def _com_outras(self) -> list[tuple[np.ndarray, np.ndarray]]:
        """As linhas das células encostadas em mais de uma parede: (a da primeira, a da segunda), (a da primeira, a da terceira)…"""
        n, saida = len(self.m.encostadas), []
        for coluna in range(1, self.linhas.shape[1]):
            tem = np.flatnonzero((self.linhas[:, coluna] >= 0) & (self.linhas[:, coluna] < n))
            saida.append((self.linhas[tem, 0].astype(np.int64), self.linhas[tem, coluna].astype(np.int64)))
        return [(uma, outra) for uma, outra in saida if len(uma)]

    def com(self, nos_pontos: np.ndarray, u: np.ndarray, no_miolo: np.ndarray, excesso: np.ndarray, lam: np.ndarray) -> Junto:
        """`nos_pontos` e `u`: a velocidade nos pontos da malha e nas células; `no_miolo`: a de cada célula encostada, levada ao longo da parede até o
        miolo; o resto, de cada face, é o de `Junto`."""
        m, e = self.m, self.m.encostadas
        dividida = np.empty((len(e), CENTRO + 1, 3))
        dividida[:, CENTRO] = no_miolo
        dividida[np.arange(len(e))[:, None], FACES_DO_HEXAEDRO[e.face]] = self.nos_cantos.media(u[e.celula])
        self._dividir(dividida, nos_pontos, excesso, lam)
        ordem = np.concatenate([_nos_tetraedros(m.celulas[self.celula]), np.full((len(self.celula), 1), CENTRO)], axis=1)
        return Junto(self.linhas, self.face, np.take_along_axis(self.altura, ordem, axis=1),
                     np.take_along_axis(self.normal, ordem[..., None], axis=1), self.vao,
                     np.take_along_axis(dividida, ordem[:len(e), :, None], axis=1), excesso, lam, self.y_c)

    def _dividir(self, dividida: np.ndarray, nos_pontos: np.ndarray, excesso: np.ndarray, lam: np.ndarray) -> None:
        """Põe em `dividida` a velocidade dos cantos que não estão na parede, dividida pela lei de parede na altura deles."""
        e, n = self.m.encostadas, len(self.m.encostadas)
        fora = np.ones((n, CANTOS), dtype=bool)
        fora[np.arange(n)[:, None], FACES_DO_HEXAEDRO[e.face]] = False
        face, canto = np.nonzero(fora)
        razao = self.altura[face, canto] / self.y_c[face]
        v, normal = nos_pontos[self.m.celulas[e.celula[face], canto]], self.normal[face, canto]
        contra = (v * normal).sum(axis=1, keepdims=True) * normal
        with np.errstate(invalid="ignore"):            # num canto que está noutra parede a velocidade é zero, e a lei pode sê-lo: ele troca-se no fim
            dividida[face, canto] = (v - contra) / lei(razao, excesso[face], lam[face])[:, None] + contra / razao[:, None]
        # a célula de um canto entre várias paredes: a velocidade dela é a da linha da primeira, dividida também pela lei de cada uma das outras
        for uma, outra in self.das_outras:
            for canto in range(CANTOS):
                fica = fora[outra, canto]
                dividida[uma[fica], canto] /= lei(self.altura[outra[fica], canto] / self.y_c[outra[fica]], excesso[outra[fica]], lam[outra[fica]])[:, None]
        for uma, outra in self.das_outras:
            for canto in range(CANTOS):
                so_na_outra = ~fora[outra, canto] & fora[uma, canto]
                i = uma[so_na_outra]
                dividida[i, canto] = dividida[i, pilhas.PONTA_OPOSTA[e.face[i], canto]]


def _nos_tetraedros(celulas: np.ndarray) -> np.ndarray:
    """(n, 8): o canto da célula que está em cada lugar dos cantos dela nos tetraedros, que é a ordem dos números dos pontos sem os repetidos; estes vão
    no fim."""
    ordem = np.argsort(celulas, axis=1, kind="stable")
    em_ordem = np.take_along_axis(celulas, ordem, axis=1)
    repete = np.concatenate([np.zeros((len(celulas), 1), dtype=bool), em_ordem[:, 1:] == em_ordem[:, :-1]], axis=1)
    return np.take_along_axis(ordem, np.argsort(repete, axis=1, kind="stable"), axis=1) if repete.any() else ordem


def _com(x: Exatas, quais: np.ndarray) -> Exatas:
    return Exatas(*(getattr(x, campo)[quais] for campo in Exatas.__dataclass_fields__))


class Medidas:
    """O que não muda de um instante do escoamento para o outro (core/cfd/meio_do_grao.Medidas)."""

    def __init__(self, m: MalhaDeHexaedros, raio_maximo: float, exatas: Sequence[Exatas] = ()) -> None:
        self.m, nos_cantos = m, _NosCantos(m)
        self.gauss, self.pesos = Gauss(m.poliedros), _Pesos(m, nos_cantos.pontos)
        e, p = m.encostadas, m.parede
        self.y_c = ((p.centros - m.poliedros.centros[e.celula]) * p.normais).sum(axis=1)
        self.paredes = _Paredes(m, nos_cantos, self.y_c, raio_maximo, exatas)
        desvio = m.tetra.centros - m.poliedros.centros
        self.desviadas = np.flatnonzero((desvio != 0.0).any(axis=1))
        self.desvio = desvio[self.desviadas]

    def meio(self, velocidade: np.ndarray, turbulencia: Mapping[str, np.ndarray], nu_w: np.ndarray, nu: float, raio: float,
             no_tempo: np.ndarray | None = None, densidade: tuple[np.ndarray, float] | None = None) -> Meio:
        """Os argumentos são os de core/cfd/meio_do_grao.Medidas.meio, na ordem das células da malha."""
        m, pesos, encostadas = self.m, self.pesos, self.m.encostadas.celula
        u, tetra = velocidade, m.tetra
        nos_pontos = pesos.medios(u)
        nos_pontos[pesos.na_parede] = 0.0
        rho = None
        if densidade is not None:
            rho = densidade[0][:, None]
            nu = nu * densidade[1] / rho[encostadas, 0]
        nu_w = np.maximum(nu_w, 0.0)
        excesso, lam = 1.0 + nu_w / nu, np.full(len(encostadas), np.inf)
        if K in turbulencia:
            com_lei = nu_w > 0.0
            lam[com_lei] = (KAPPA * C_MU ** 0.25 * np.sqrt(turbulencia[K][encostadas]) * self.y_c / nu / excesso)[com_lei]
        parada = self._gradiente(u, np.zeros((len(encostadas), 3)))
        junto = self.paredes.com(nos_pontos, u, self._ao_longo(u, parada), excesso, lam)
        acelera, na_parede = self._aceleracao(u, junto, raio)
        turbulentos = None
        if K in turbulencia:
            dentro = np.stack([turbulencia[K], 1.0 / (C_MU * turbulencia[OMEGA])], axis=1)
            turbulentos = pesos.medios(dentro), self._no_miolo(dentro)
            turbulentos[0][pesos.na_parede, 1] = 0.0
        if no_tempo is not None:
            acelera = acelera + no_tempo
        da_aceleracao = pesos.medios(acelera)
        da_aceleracao[pesos.na_parede] = pesos.da_parede(na_parede)[pesos.na_parede]
        return Meio(tetra, (nos_pontos, self._levar(u, parada)), (da_aceleracao, self._no_miolo(acelera, na_parede)), turbulentos, junto,
                    None if rho is None else (pesos.medios(rho), self._no_miolo(rho)))

    # ---- o miolo -----------------------------------------------------------------------------------------------------------------------------
    def _gradiente(self, nas_celulas: np.ndarray, nas_faces: np.ndarray | None) -> np.ndarray:
        """`nas_faces`: o valor em cada face da parede; None: o da célula dela, como na entrada e na saída."""
        malha, na_borda = self.m.poliedros, self.m.na_borda
        borda = nas_celulas[malha.dona[malha.n_dentro:]]
        if nas_faces is not None:
            borda = np.where((na_borda >= 0)[:, None], nas_faces[na_borda], borda)
        return self.gauss.gradiente(nas_celulas, borda)

    def _levar(self, nas_celulas: np.ndarray, gradiente: np.ndarray) -> np.ndarray:
        if not len(self.desviadas):
            return nas_celulas
        saida = nas_celulas.copy()
        saida[self.desviadas] += np.einsum("ni,nij->nj", self.desvio, gradiente[self.desviadas])
        return saida

    def _no_miolo(self, nas_celulas: np.ndarray, nas_faces: np.ndarray | None = None) -> np.ndarray:
        """Um campo de cada célula no miolo dela."""
        return self._levar(nas_celulas, self._gradiente(nas_celulas, nas_faces)) if len(self.desviadas) else nas_celulas

    def _ao_longo(self, u: np.ndarray, gradiente: np.ndarray) -> np.ndarray:
        """A velocidade de cada célula encostada, com o desvio do miolo ao longo da parede."""
        e, normal = self.m.encostadas, self.m.parede.normais
        desvio = (self.m.tetra.centros - self.m.poliedros.centros)[e.celula]
        desvio = desvio - (desvio * normal).sum(axis=1, keepdims=True) * normal
        return u[e.celula] + np.einsum("ni,nij->nj", desvio, gradiente[e.celula])

    # ---- a aceleração do fluido ------------------------------------------------------------------------------------------------------------------
    def _aceleracao(self, u: np.ndarray, junto: Junto, raio: float) -> tuple[np.ndarray, np.ndarray]:
        """(core/cfd/meio_do_grao.Medidas._aceleracao)."""
        e, p = self.m.encostadas, self.m.parede
        no_raio = self._a_um_raio(u, junto, raio)
        gradiente = self._gradiente(u, no_raio)
        das_celulas = np.einsum("ni,nij->nj", u, gradiente)
        das_faces = aceleracao.na_face(gradiente[e.celula], u[e.celula], no_raio, self.m.poliedros.centros[e.celula], p.centros, p.normais)
        das_celulas, das_faces = self.nas_quinas(das_celulas, das_faces, u, no_raio, raio)
        sobra = np.maximum(self.y_c - raio, raio)
        return das_celulas, das_faces + (das_faces - das_celulas[e.celula]) * (raio / sobra)[:, None]

    def nas_quinas(self, das_celulas: np.ndarray, das_faces: np.ndarray, _u: np.ndarray, _no_raio: np.ndarray, _raio: float) -> tuple[np.ndarray, np.ndarray]:
        """O tratamento das quinas da parede (core/cfd/aceleracao.py), para quem souber onde elas estão."""
        return das_celulas, das_faces

    def _a_um_raio(self, u: np.ndarray, junto: Junto, raio: float) -> np.ndarray:
        """(core/cfd/meio_do_grao._a_um_raio)."""
        m, p, e, y_c = self.m, self.m.parede, self.m.encostadas, self.y_c
        normal, razao = p.normais, raio / y_c
        contra = (u[e.celula] * normal).sum(axis=1, keepdims=True) * normal
        saida = (u[e.celula] - contra) * lei(razao, junto.excesso, junto.lam)[:, None] + contra * razao[:, None]
        camada = pilhas.primeira(e)
        faltam, y = np.flatnonzero(razao > 1.0), y_c
        embaixo = e.celula
        while len(faltam):
            camada = pilhas.seguinte(camada, faltam, m.celulas, m.vizinhas)
            f, em_cima = camada.faces, camada.celula
            y, embaixo = y[faltam], embaixo[faltam]
            y_1 = ((p.centros[f] - m.poliedros.centros[em_cima]) * normal[f]).sum(axis=1)
            aqui = raio <= y_1
            peso = ((raio - y) / (y_1 - y))[aqui, None]
            saida[f[aqui]] = (1.0 - peso) * u[embaixo[aqui]] + peso * u[em_cima[aqui]]
            faltam, y, embaixo = np.flatnonzero(~aqui), y_1, em_cima
        return saida
