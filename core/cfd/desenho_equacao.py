"""UMA EQUAÇÃO DO USUÁRIO DESENHADA na aba Model: em cores no corte pelo eixo ou na seção do meio do alvo (core/cfd/papel_campo.py), do escoamento permanente ou
de cada instante do que muda no tempo, e na parede em 3D (core/cfd/cena_campos.py). O papel, as cores e as notas são os dos campos do programa.

SEM VALOR. Onde a equação não tem um (core/equacoes/avaliar.py) o desenho fica em branco no papel e em cinzento na parede, e uma nota diz isso. Quando ela não
tem valor em ponto nenhum do desenho, não há o que mostrar, e o erro diz porquê.

A ESCALA DE CORES de uma que muda com o instante é uma só para a janela inteira, como em core/cfd/instantes_corte.py.
"""
from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import numpy as np

from core.cfd import cena_campos, cena_malha, papel_campo
from core.cfd.dominio import ResultadoCFD
from core.cfd.faces_no_papel import FacesNoPapel, pontas
from core.cfd.papel_campo import Papel
from core.cfd.superficie import Superficie
from core.cfd.variaveis import catalogo_cfd, no_papel, nos_instantes
from core.cfd.variaveis.malha_lida import MalhaLida
from core.cfd.variaveis.no_papel import NoPapel
from core.equacoes import equacao
from core.equacoes.avaliar import Dados
from core.equacoes.catalogo import Catalogo, Lugar
from core.equacoes.equacao import Conferida
from core.equacoes.erros import ErroEquacao
from core.geometria.cena3d import Cena3D
from core.geometria.exibicao import Exibicao
from core.geometria.faixa import Faixa
from core.geometria.primitivas import Desenho, Mapa

CHAVE = "des.leg.cfd.equacao"
CORTE, SECAO, PAREDE, INSTANTES = DESENHOS = ("corte", "secao", "parede", "instantes")
# o desenho → o lugar em que a equação se calcula
LUGARES = {CORTE: Lugar.FLUIDO, SECAO: Lugar.FLUIDO, PAREDE: Lugar.PAREDE, INSTANTES: Lugar.INSTANTES}


def desenhos_de(c: Conferida) -> tuple[str, ...]:
    """Os que mostram a equação: onde ela muda de um ponto a outro do espaço. Uma que não muda com o instante nem sai deles é a do corte, e não se repete."""
    dos_instantes_so = Lugar.INSTANTES in c.tipo.muda or Lugar.FLUIDO not in c.tipo.pontos
    return tuple(desenho for desenho in DESENHOS if LUGARES[desenho] in c.tipo.pontos and (desenho != INSTANTES or dos_instantes_so))


@dataclass(frozen=True)
class EquacaoNoPapel:
    conferida: Conferida
    onde: NoPapel
    valores: np.ndarray                  # (instantes, Q + V), como em core/cfd/faces_no_papel.py; uma linha só quando ela não muda de um para outro
    na_parede: np.ndarray                # (instantes, W): nas linhas de `onde.na_parede`
    tempos: tuple[float, ...] = ()       # o de cada um [s]; vazio num desenho só
    nota: str | None = None              # a que diz de que escoamento sai, numa análise que tem os dois

    @cached_property
    def _extremos(self) -> tuple[np.ndarray, np.ndarray]:
        """As de todos os instantes (core/cfd/faces_no_papel.pontas), com uma cor por célula e com as cores suaves."""
        com = [k for k in range(len(self.valores)) if self._tem(k)[:self._q].any()]
        desenhados = [self._faces(k).desenhados(self.valores[k][self._tem(k)], self._paredes(k)) for k in com]
        return pontas(self.valores[:, :self._q]), pontas(np.concatenate([pontas(v) for v in desenhados]))

    @property
    def _q(self) -> int:
        return len(self.onde.papel.faces.quadrilateros)

    def _tem(self, k: int) -> np.ndarray:
        return np.isfinite(self.valores[k])

    def _faces(self, k: int) -> FacesNoPapel:
        return self.onde.papel.faces.so(self._tem(k))

    def _paredes(self, k: int) -> np.ndarray | None:
        """O da parede de cada um dos `valores` que há no instante; None quando ela não se calcula lá."""
        if not len(self.onde.na_parede):
            return None
        todas = np.full(self.valores.shape[1], np.nan)
        todas[self.onde.na_parede] = self.na_parede[k]
        return todas[self._tem(k)]

    def extremos(self, exibicao: Exibicao) -> tuple[float, float]:
        """O menor e o maior desenhados, em todos os instantes."""
        menor, maior, _positivo = self._extremos[exibicao.suave].tolist()
        return menor, maior

    def mapa(self, exibicao: Exibicao, k: int = 0) -> Mapa:
        tem = self._tem(k)
        faixa = self._faixa(exibicao) if len(self.valores) > 1 else None
        if not tem[:self._q].any():                              # num instante só: sem valor em nenhum, `_desenhada` já o disse
            return Mapa(self.onde.papel.faces.quadrilateros[:0], self.valores[k][:0], faixa)
        return self._faces(k).mapa(self.valores[k][tem], exibicao, self._paredes(k), faixa)

    def _faixa(self, exibicao: Exibicao) -> Faixa:
        return exibicao.faixa.em(self._extremos[exibicao.suave])

    def desenhar(self, exibicao: Exibicao = Exibicao(), k: int = 0) -> Desenho:
        mapa = self.mapa(exibicao, k)
        des = self.onde.papel.desenhar(mapa, CHAVE, self.conferida.nome_da_unidade, self.extremos(exibicao), self.conferida.equacao.nome)
        if self.nota is not None:
            des.notas.append(self.nota)
        if not np.isfinite(self.valores[:, :self._q]).all():
            des.notas.append("des.nota.cfd_sem_valor")
        des.notas += exibicao.notas(mapa.faixa, valor_na_parede=len(self.onde.na_parede) > 0, cortadas=self.onde.papel.faces.corte is not None)
        return des


@dataclass(frozen=True)
class EquacaoNaParede:
    res: ResultadoCFD
    conferida: Conferida
    parede: Superficie
    valores: np.ndarray                  # um por face dela
    do_permanente: bool = False          # como `nota`

    def cena(self, exibicao: Exibicao = Exibicao(), maximo: int = cena_malha.FACES_DESENHO) -> Cena3D:
        cena = cena_campos.cena_pintada(self.res, self.parede.na_parede(self.valores), CHAVE, self.conferida.nome_da_unidade, exibicao, maximo,
                                        self.conferida.equacao.nome)
        if cena.escala is None:
            raise ErroEquacao("sem_valor_nenhum", (0, 0))
        if self.do_permanente:
            cena.notas.insert(1, ("des3d.nota.cfd_equacao_permanente", ()))
        return cena


# ---- de onde saem ------------------------------------------------------------------------------------------------------------------------------------
def do_permanente(res: ResultadoCFD, malha: MalhaLida, c: Conferida, catalogo: Catalogo, dados: Dados, desenho: str) -> EquacaoNoPapel | EquacaoNaParede:
    """`dados`: os de core/cfd/variaveis/no_permanente.py. ErroEquacao quando ela não tem valor em ponto nenhum."""
    com_nota = catalogo_cfd.do_permanente(c.arvore, catalogo)
    if desenho == PAREDE:
        return EquacaoNaParede(res, c, malha.parede, _com_algum(equacao.valores(c, dados, Lugar.PAREDE, catalogo)), com_nota)
    onde = no_papel.montar(_papel(res, desenho), malha, Lugar.PAREDE in c.tipo.lugares)
    nos_pontos = [equacao.valores(c, dados, Lugar.FLUIDO, catalogo)[onde.pontos.celulas]]
    if len(onde.pontos.faces):
        nos_pontos.append(equacao.valores(c, dados, Lugar.PAREDE, catalogo)[onde.pontos.faces])
    juntos = np.concatenate(nos_pontos)
    return _desenhada(EquacaoNoPapel(c, onde, onde.nos_quadrilateros(juntos)[None], onde.nas_paredes(juntos)[None],
                                     nota="des.nota.cfd_equacao_permanente" if com_nota else None))


def dos_instantes(res: ResultadoCFD, malha: MalhaLida, c: Conferida, catalogo: Catalogo, pastas: list[Path], tempos: list[float]
                  ) -> Iterator[EquacaoNoPapel | None]:
    """Os passos de core/cfd/variaveis/nos_instantes.calcular, e no último, a equação inteira. ErroEquacao quando ela não tem valor em ponto nenhum."""
    onde = no_papel.montar(_papel(res, INSTANTES), malha, True)
    quantos = len(pastas) if Lugar.INSTANTES in c.tipo.muda else 1
    da_sequencia = {"tempos": tuple(tempos), "nota": "des.nota.cfd_equacao_instantes"} if quantos > 1 else {"nota": "des.nota.cfd_equacao_janela"}
    valores, na_parede, k = np.empty((quantos, len(onde.das_celulas))), np.empty((quantos, len(onde.na_parede))), 0
    for nos_pontos in nos_instantes.calcular(res, malha, c, catalogo, onde.pontos, pastas, tempos):
        if nos_pontos is not None:
            valores[k], na_parede[k] = onde.nos_quadrilateros(nos_pontos), onde.nas_paredes(nos_pontos)
            k += 1
        yield _desenhada(EquacaoNoPapel(c, onde, valores, na_parede, **da_sequencia)) if k == quantos else None


def _papel(res: ResultadoCFD, desenho: str) -> Papel:
    return papel_campo.da_secao(res) if desenho == SECAO else papel_campo.do_corte(res)


def _com_algum(valores: np.ndarray) -> np.ndarray:
    if not np.isfinite(valores).any():
        raise ErroEquacao("sem_valor_nenhum", (0, 0))
    return valores


def _desenhada(e: EquacaoNoPapel) -> EquacaoNoPapel:
    """Com os extremos contados: quem a mostra não espera por eles."""
    _com_algum(e.valores[:, :len(e.onde.papel.faces.quadrilateros)])
    e.extremos(Exibicao())
    return e
