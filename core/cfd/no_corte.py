"""O VALOR DE UM CAMPO ONDE UM PLANO CORTA AS CÉLULAS, em vez de passar entre elas: a seção de uma carcaça e as duas do corpo de um choke (core/cfd/fatia.py).

Com uma cor por célula, cada pedaço tem a da célula dele. Com as cores suaves isso não chega: o centro de uma célula cortada está fora do plano, às vezes
quase na célula do lado, e dar o valor dele ao meio do pedaço punha no desenho riscos que o campo não tem. O campo suave é então o do espaço, com a mesma
regra dos desenhos em que o plano é uma linha da malha (core/geometria/suave.py), e o desenho mostra o corte dele:

    num nó da malha         v = Σ (v_i/V_i)/Σ (1/V_i), com as células i que se encontram nele, também as que o plano não corta, e V_i o volume de cada uma;
                            na parede, o que o campo tem nela, quando se sabe
    no centro da célula     o valor que o solver calculou
    no resto dela           cada célula são 24 tetraedros, do centro dela ao meio e a um lado de cada face; o meio de uma face tem a média dos quatro nós
                            dela, e em cada tetraedro o valor é linear

O volume e o centro de uma célula são os desses tetraedros. Num prisma, uma célula de cinco faces em que dois dos oito nós se repetem
(core/cfd/livre/costura.py), a face que some não tem volume nenhum, e a conta é a mesma.

De um pedaço ficam os cantos, em que o plano corta uma aresta da malha, e o meio. Um campo que varia a direito sai exato onde os nós saem, e o desenho fica
sempre entre o menor e o maior valor das células em volta. Quando o plano passa pelo centro de uma célula, o valor dela está no desenho, e o pico não baixa.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from core.cfd import tetraedros
from core.cfd.malha_bloco import FACES_DO_HEXAEDRO, Malha
from core.cfd.retalho import Retalho

NENHUM = 1.0e-12                 # um tetraedro com menos do que esta parte da célula é de uma face que some


@dataclass(frozen=True)
class NoCorte:
    """Os pedaços de células cortadas de um papel, e o que dá a cor deles."""

    quais: np.ndarray            # (n,): que quadriláteros do papel são
    celulas: np.ndarray          # (V,): as que têm algum dos nós, pelo número delas na malha
    arestas: np.ndarray          # (n, 4, 2): os nós da que cada canto corta, contados de 0 a M − 1
    parte: np.ndarray            # (n, 4): em que parte dela, da primeira ponta para a segunda
    oito: np.ndarray             # (n, 8): os nós da célula de cada um
    dele: np.ndarray             # (n,): a célula de cada um, em `celulas`
    do_meio: np.ndarray          # (n, 9): o peso de cada um dos oito nós e o da célula no valor do meio dele
    na_parede: np.ndarray        # (M,): se cada nó está nela
    no: np.ndarray               # (I,): um nó
    dona: np.ndarray             # (I,): uma célula que o tem, em `celulas`
    peso: np.ndarray             # (I,): 1/V_i

    def so(self, faces: np.ndarray, celulas: np.ndarray) -> NoCorte:
        """Com alguns dos quadriláteros do papel, `faces` (Q,), e sem as células em que o campo não tem valor, `celulas` (V,)."""
        ficam, quais, numero = celulas[self.dona], faces[self.quais], np.cumsum(celulas) - 1
        return NoCorte((np.cumsum(faces) - 1)[self.quais[quais]], self.celulas[celulas], self.arestas[quais], self.parte[quais], self.oito[quais],
                       numero[self.dele[quais]], self.do_meio[quais], self.na_parede, self.no[ficam], numero[self.dona[ficam]], self.peso[ficam])

    def valores(self, das_celulas: np.ndarray, na_parede: float | np.ndarray | None) -> tuple[np.ndarray, np.ndarray]:
        """((n, 4) os dos cantos, (n,) os dos meios). `das_celulas`: (V,). `na_parede`: o do campo nela, um número ou o de cada célula, com nan onde não se
        sabe."""
        nos = self._media(das_celulas, np.ones(len(das_celulas), dtype=bool))
        if isinstance(na_parede, np.ndarray):
            sabidos = self._media(na_parede, np.isfinite(na_parede))
            nos = np.where(self.na_parede & np.isfinite(sabidos), sabidos, nos)
        elif na_parede is not None:
            nos = np.where(self.na_parede, na_parede, nos)
        a, b = nos[self.arestas].transpose(2, 0, 1)
        meios = np.einsum("ij,ij->i", self.do_meio, np.column_stack([nos[self.oito], das_celulas[self.dele]]))
        return (1.0 - self.parte) * a + self.parte * b, meios

    def _media(self, valores: np.ndarray, sabe: np.ndarray) -> np.ndarray:
        """(M,); nan num nó sem nenhuma célula em que se sabe."""
        quais = sabe[self.dona]
        no, dona, peso = self.no[quais], self.dona[quais], self.peso[quais]
        soma = np.bincount(no, weights=peso * valores[dona], minlength=len(self.na_parede))
        total = np.bincount(no, weights=peso, minlength=len(self.na_parede))
        return np.divide(soma, total, out=np.full(len(total), np.nan), where=total > 0.0)


def montar(malha: Malha, retalhos: list[Retalho], antes: int) -> NoCorte | None:
    """`antes`: os quadriláteros do papel antes dos `retalhos`. None quando o plano não corta célula nenhuma pelo meio."""
    comecos = antes + np.cumsum([0, *(len(r.quadrilateros) for r in retalhos)])
    cortados = [(r, comeco) for r, comeco in zip(retalhos, comecos.tolist()) if r.cortes is not None]
    if not cortados:
        return None
    pontos, donas = malha.pontos(), malha.n_dos_tubos + np.concatenate([r.celulas[:, 0] for r, _comeco in cortados])
    oito = malha.celulas[donas]
    dos_nos = np.unique(oito)
    numero = np.full(malha.n_pontos, -1, dtype=np.int64)
    numero[dos_nos] = np.arange(len(dos_nos))
    celulas = np.flatnonzero((numero >= 0)[malha.celulas].any(axis=1))
    # cada célula conta uma vez em cada nó, também quando o repete
    das_celulas = numero[malha.celulas[celulas]]
    dona, canto = np.nonzero(das_celulas >= 0)
    no, dona = np.unique(np.stack([das_celulas[dona, canto], dona]), axis=1)
    parede = np.zeros(malha.n_pontos, dtype=bool)
    celula, face = np.nonzero(malha.borda_das_avulsas <= tetraedros.PAREDE)
    parede[malha.celulas[malha.n_dos_tubos + celula][np.arange(len(celula))[:, None], FACES_DO_HEXAEDRO[face]]] = True
    meios = np.concatenate([r.quadrilateros for r, _comeco in cortados]).mean(axis=1)
    return NoCorte(np.concatenate([comeco + np.arange(len(r.quadrilateros)) for r, comeco in cortados]), celulas,
                   numero[np.concatenate([r.cortes.nos for r, _comeco in cortados])], np.concatenate([r.cortes.parte for r, _comeco in cortados]),
                   numero[oito], np.searchsorted(celulas, donas), _pesos(pontos[oito], meios), parede[dos_nos], no, dona,
                   1.0 / volume_e_centro(pontos[malha.celulas[celulas]])[0][dona])


def _faces(cantos: np.ndarray, desde: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Os três cantos do triângulo de cada tetraedro, vistos de um ponto de cada célula, `desde` (n, 3): o começo de um lado, o fim dele e o meio da face,
    cada um (n, 6, 4, 3); e o produto vetorial dos dois primeiros."""
    faces = cantos[:, FACES_DO_HEXAEDRO] - desde[:, None, None]
    seguinte = np.roll(faces, -1, axis=2)
    return faces, seguinte, np.broadcast_to(faces.mean(axis=2, keepdims=True), faces.shape), np.cross(faces, seguinte)


def volume_e_centro(cantos: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """((n,) [m³], (n, 3) [m]) de cada célula (n, 8, 3), na ordem de um hexaedro. O ponto de onde se veem as faces não muda nenhum dos dois."""
    desde = cantos.mean(axis=1)
    faces, seguinte, meio, do_lado = _faces(cantos, desde)
    seis = np.einsum("nfji,nfji->nfj", meio, do_lado)                                           # seis volumes de cada tetraedro
    soma = seis.sum(axis=(1, 2))
    return soma / 6.0, desde + np.einsum("nfj,nfji->ni", seis, faces + seguinte + meio) / 4.0 / soma[:, None]


def _pesos(cantos: np.ndarray, onde: np.ndarray) -> np.ndarray:
    """(n, 9): o de cada nó e o da célula num ponto de cada célula, `onde` (n, 3); `cantos` (n, 8, 3). Os números são as coordenadas do ponto no tetraedro que
    o tem: somam 1, e nenhum é negativo. Numa célula torta de que ele saia um pouco, o do lugar mais perto na face."""
    centro = volume_e_centro(cantos)[1]
    linhas, saida = np.arange(len(cantos)), np.zeros((len(cantos), 9))
    faces, seguinte, meio, do_lado = _faces(cantos, centro)
    x = np.broadcast_to((onde - centro)[:, None, None], faces.shape)
    volume = np.einsum("nfji,nfji->nfj", meio, do_lado)
    partes = np.stack([np.einsum("nfji,nfji->nfj", x, do_lado), np.einsum("nfji,nfji->nfj", x, np.cross(seguinte, meio)),
                       np.einsum("nfji,nfji->nfj", x, np.cross(meio, faces))], axis=-1)               # a do meio da face, a de um nó e a do seguinte
    tem = np.abs(volume) > NENHUM * np.abs(volume).sum(axis=(1, 2), keepdims=True)
    partes = np.divide(partes, volume[..., None], out=np.full(partes.shape, -np.inf), where=tem[..., None])
    # a semirreta do centro ao ponto sai da célula por um triângulo só: o das três partes positivas
    face, lado = np.divmod(partes.min(axis=-1).reshape(len(cantos), -1).argmax(axis=1), 4)
    da_face, a, b = np.maximum(partes[linhas, face, lado], 0.0).T
    fora = np.maximum(da_face + a + b, 1.0)
    np.add.at(saida, (linhas[:, None], FACES_DO_HEXAEDRO[face]), (da_face / 4.0 / fora)[:, None])
    np.add.at(saida, (linhas, FACES_DO_HEXAEDRO[face, lado]), a / fora)
    np.add.at(saida, (linhas, FACES_DO_HEXAEDRO[face, (lado + 1) % 4]), b / fora)
    saida[:, 8] = 1.0 - (da_face + a + b) / fora
    return saida
