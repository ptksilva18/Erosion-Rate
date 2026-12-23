"""A MALHA ESTRUTURADA do domínio (core/cfd/recorte.py): os tubos dela (core/cfd/malha_tubo.py), um só num domínio sem tê e três
por tê, e como eles se juntam (core/cfd/topologia.py).

QUEM FAZ O QUÊ. O gerador de blocos do solver monta as células a partir de um DESENHO DE REFERÊNCIA (core/cfd/referencia.py), de
arestas retas e células iguais. Ele dá as faces, os vizinhos e as paredes. Depois o programa põe cada ponto no lugar dele
(`pontos`): a parede fica na superfície exata ao arredondamento do número, o que as arestas em arco do gerador não dão no meio de
uma face curva nos dois sentidos.

A PAREDE-ALVO (a região do alvo do corte) é uma parede à parte, com o nome dela, para o relatório de erosão. Num tê, ela é a dos
três tubos nas zonas em que as estações deixam de ser planas, com o fundo da perna cega.
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from functools import cached_property

import numpy as np

from core.cfd import secao_malha
from core.cfd.camada_limite import PrimeiraCelula
from core.cfd.malha_tubo import Tubo
from core.cfd.recorte import Dominio
from core.cfd.secao_malha import Secao
from core.cfd.topologia import Te, Topologia

ENTRADA, SAIDA, PAREDE, PAREDE_ALVO = "entrada", "saida", "parede", "parede_alvo"
REGIOES = (ENTRADA, SAIDA, PAREDE, PAREDE_ALVO)
VERSAO = 1                 # sobe quando a mesma entrada passa a dar outros pontos (a impressão digital conta com ela)


@dataclass(frozen=True)
class Malha:
    dominio: Dominio
    celula: PrimeiraCelula
    secao: Secao
    tubos: tuple[Tubo, ...]        # os da linha de centro, da entrada à saída, e depois as pernas cegas
    tes: tuple[Te, ...] = ()

    @property
    def n_na_linha(self) -> int:
        """Os tubos da linha de centro; os outros são as pernas cegas."""
        return len(self.tubos) - len(self.tes)

    @property
    def n_ao_longo(self) -> int:
        """As células ao longo da linha de centro, da entrada à saída."""
        return sum(tubo.n_ao_longo for tubo in self.tubos[:self.n_na_linha])

    @cached_property
    def topologia(self) -> Topologia:
        return Topologia(self.secao, [tubo.n_estacoes for tubo in self.tubos], self.tes)

    @property
    def n_pontos(self) -> int:
        return self.topologia.n_pontos

    @property
    def n_celulas(self) -> int:
        return self.topologia.n_celulas

    @property
    def n_faces_parede(self) -> dict[str, int]:
        em_volta = self.secao.n_volta * sum(tubo.n_ao_longo for tubo in self.tubos)
        no_alvo = sum(tubo.n_faces_alvo for tubo in self.tubos)
        fundos = self.secao.n_celulas * sum(tubo.cego for tubo in self.tubos)
        fundos_do_alvo = self.secao.n_celulas * sum(tubo.fundo_alvo for tubo in self.tubos)
        return {PAREDE_ALVO: no_alvo + fundos_do_alvo, PAREDE: em_volta - no_alvo + fundos - fundos_do_alvo,
                ENTRADA: self.secao.n_celulas, SAIDA: self.secao.n_celulas}

    def volume(self) -> float:
        """O volume do domínio como o solver o soma [m³]: as pirâmides de todas as faces até um ponto. Numa malha fechada as
        faces de dentro se cancelam, e ficam a parede e as pontas, que são planas. O verificador diz o dele no relatório, e os
        dois têm de ser o mesmo número: é a prova de que os pontos gravados são estes."""
        partes: list[float] = []
        origem = self.tubos[0].secoes(slice(0, 1), aneis=1)[0].mean(axis=0)
        for tubo in self.tubos:
            p = tubo.pontos_da_parede() - origem
            a, b = p[:-1], p[1:]
            faces = np.stack([a, np.roll(a, -1, axis=1), np.roll(b, -1, axis=1), b], axis=2).reshape(-1, 4, 3)
            centro, area = centro_e_area(faces)
            partes.append(float((centro * area).sum()))
            pontas = ([(p[0], 0, -1.0)] if tubo.comeco is None else []) + ([(p[-1], -1, 1.0)] if tubo.fim is None else [])
            for anel, k, lado in pontas:
                t = np.array(tubo.varredura.em(float(tubo.estacoes[k]))[1])
                area_ponta = 0.5 * np.cross(anel, np.roll(anel, -1, axis=0)).sum(axis=0) @ t
                partes.append(lado * float(area_ponta) * float(anel[0] @ t))
        return math.fsum(partes) / 3.0

    def impressao(self) -> str:
        """A impressão digital da malha (SHA-256): tudo o que decide o lugar dos pontos e as faces. Duas malhas com a mesma
        são a mesma, e uma malha gravada em disco com outra é a de outras entradas."""
        s = self.secao
        soma = hashlib.sha256(repr((VERSAO, s.n_volta, s.n_camadas, s.n_transicao, float(s.h1), float(s.crescimento),
                                    self.tes)).encode("ascii"))
        for tubo in self.tubos:
            soma.update(repr((tubo.alvo0, tubo.alvo1, tubo.comeco, tubo.fim, tubo.cego, tubo.fundo_alvo)).encode("ascii"))
            for parte in (tubo.estacoes, tubo.raios, *tubo.borda_das_camadas, tubo.varredura.triedros(tubo.estacoes)):
                soma.update(np.ascontiguousarray(parte, dtype="<f8").tobytes())
        return soma.hexdigest()

    def lados_do_alvo(self) -> tuple[float, float]:
        """(o maior lado ao longo do tubo, o maior em volta) das faces da parede-alvo, sem as do fundo de uma perna cega [m]."""
        ao_longo, em_volta = 0.0, 0.0
        for tubo in self.tubos:
            if tubo.alvo1 > tubo.alvo0:
                p = tubo.secoes(slice(tubo.alvo0, tubo.alvo1 + 1), aneis=1)
                ao_longo = max(ao_longo, float(np.linalg.norm(np.diff(p, axis=0), axis=2).max()))
                em_volta = max(em_volta, float(np.linalg.norm(np.roll(p, -1, axis=1) - p, axis=2).max()))
        return ao_longo, em_volta

    def aspecto_dos_fundos(self) -> float:
        """A maior razão de aspecto das células encostadas no fundo das pernas cegas, na conta do verificador; 0 sem nenhuma. As
        da parede do tubo ele quase não vê (core/cfd/projeto_malha.py), mas as do fundo podem estar alinhadas com um eixo."""
        maior = 0.0
        q = secao_malha.quadrilateros(self.secao)
        for tubo in self.tubos:
            if tubo.cego:
                antes, depois = tubo.secoes(slice(-2, None))
                maior = max(maior, float(razao_de_aspecto(np.concatenate([antes[q], depois[q]], axis=1)).max()))
        return maior

    def pontos(self) -> np.ndarray:
        """Todos os pontos no lugar deles, na numeração da topologia: (n_pontos, 3) [m]."""
        saida = np.empty((self.n_pontos, 3))
        for i, tubo in enumerate(self.tubos):
            p = tubo.secoes()
            proprios = self.topologia.proprios(i)
            saida[self.topologia.numeros(i, 0)[proprios]] = p[0][proprios]
            base = self.topologia.base(i)
            saida[base:base + p[1:].size // 3] = p[1:].reshape(-1, 3)
        return saida


FACES_DO_HEXAEDRO = np.array(((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)))


def razao_de_aspecto(hexaedros: np.ndarray) -> np.ndarray:
    """A razão de aspecto de cada célula (n, 8, 3) como o verificador do solver a mede: com A a soma das áreas das faces dela
    projetadas em cada direção (x, y e z), o maior entre max(A)/min(A) e (A_x + A_y + A_z)/(6·V^(2/3))."""
    faces = hexaedros[:, FACES_DO_HEXAEDRO]
    centro, area = centro_e_area(faces.reshape(-1, 4, 3))
    centro, area = centro.reshape(-1, 6, 3), area.reshape(-1, 6, 3)
    volume = (area * (centro - centro.mean(axis=1, keepdims=True))).sum(axis=(1, 2)) / 3.0
    projetada = np.abs(area).sum(axis=1)
    return np.maximum(projetada.max(axis=1) / projetada.min(axis=1), projetada.sum(axis=1) / 6.0 / volume ** (2.0 / 3.0))


def centro_das_celulas(hexaedros: np.ndarray) -> np.ndarray:
    """O centro de cada célula (n, 8, 3), pela regra do solver: as pirâmides das seis faces até a média dos centros delas, cada uma com o centro a
    três quartos da altura, pesadas pelo volume."""
    faces = hexaedros[:, FACES_DO_HEXAEDRO]
    centro, area = (x.reshape(-1, 6, 3) for x in centro_e_area(faces.reshape(-1, 4, 3)))
    meio = centro.mean(axis=1, keepdims=True)
    piramide = (area * (centro - meio)).sum(axis=2)
    return (piramide[..., None] * (0.75 * centro + 0.25 * meio)).sum(axis=1) / piramide.sum(axis=1)[:, None]


def centro_e_area(faces: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """O centro e o vetor área de cada face de quatro pontos (n, 4, 3), pela regra do solver: os quatro triângulos em volta da
    média dos vértices, o centro pesado pela área deles projetada na normal da face."""
    meio = faces.mean(axis=1, keepdims=True)
    seguinte = np.roll(faces, -1, axis=1)
    triangulos = 0.5 * np.cross(seguinte - faces, meio - faces)
    area = triangulos.sum(axis=1)
    peso = (triangulos * (area / np.linalg.norm(area, axis=1, keepdims=True))[:, None]).sum(axis=2)
    centro = (peso[..., None] * (faces + seguinte + meio) / 3.0).sum(axis=1) / peso.sum(axis=1)[:, None]
    return centro, area
