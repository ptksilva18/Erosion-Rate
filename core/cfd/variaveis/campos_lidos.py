"""OS CAMPOS que o solver gravou numa pasta de resultados, a de uma iteração ou a de um instante, para as contas das equações: em cada célula e em cada face da
borda. Cada arquivo lê-se quando uma equação o pede, uma vez.

NA PAREDE a velocidade é zero, a condição do solver nela. Um campo de que o solver não grava valor numa borda tem ali o gradiente zero, a única outra condição
sem valor de core/cfd/contorno.py: o valor é o da célula encostada.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

from core.cfd import campos as dos_campos
from core.cfd import contorno
from core.cfd.campos import Campo
from core.cfd.malha_bloco import PAREDE, PAREDE_ALVO
from core.cfd.variaveis.malha_lida import MalhaLida
from core.equacoes.catalogo import Lugar

# a variável de uma equação → o campo do solver, quando é ele sem conta nenhuma
DIRETOS = {"u": contorno.VELOCIDADE, "k": contorno.K, "omega": contorno.OMEGA, "nut": contorno.NU_T, "T": contorno.TEMPERATURA}


class CamposLidos:
    """OSError, ErroFormato ou ValueError quando um arquivo não se lê ou é de outra malha."""

    def __init__(self, malha: MalhaLida, pasta: Path) -> None:
        self.malha, self.pasta = malha, pasta
        self._lidos: dict[str, Campo] = {}
        self._bordas: dict[str, np.ndarray] = {}

    def nas_celulas(self, campo: str) -> np.ndarray:
        return self._ler(campo).dentro

    def nas_faces(self, campo: str, lugar: Lugar) -> np.ndarray:
        """`lugar`: a parede ou as bocas."""
        if campo not in self._bordas:
            lido, malha = self._ler(campo), self.malha.malha
            borda = np.empty((malha.n_faces - malha.n_dentro, *lido.dentro.shape[1:]))
            for r in malha.regioes:
                valor = lido.paredes.get(r.nome)
                if valor is None:
                    valor = 0.0 if campo == contorno.VELOCIDADE and r.parede else lido.dentro[malha.dona[r.faces]]
                borda[self._borda(r.nome)] = valor
            self._bordas[campo] = borda
        return self.malha.da_borda(self._bordas[campo], lugar)

    def em(self, campo: str, lugar: Lugar) -> np.ndarray:
        return self.nas_celulas(campo) if lugar is Lugar.FLUIDO else self.nas_faces(campo, lugar)

    def so_na_parede(self, campo: str) -> np.ndarray:
        """Os de um campo que o solver só dá nela."""
        if campo not in self._bordas:
            lido, malha = dos_campos.ler(self.pasta / campo), self.malha.malha
            borda = np.full((malha.n_faces - malha.n_dentro, *((3,) if lido.vetorial else ())), np.nan)
            for regiao in (PAREDE, PAREDE_ALVO):
                valor = lido.paredes.get(regiao)
                if valor is None:
                    raise ValueError(f"{self.pasta.name}/{campo}: sem os valores de {regiao}")
                borda[self._borda(regiao)] = valor
            self._bordas[campo] = borda
        return self.malha.da_borda(self._bordas[campo], Lugar.PAREDE)

    def pressao_da_saida(self) -> float:
        """A média das faces dela sem peso, como em core/cfd/resultado_escoamento.py: a pressão ali é uma só."""
        return float(np.mean(self.nas_faces(contorno.PRESSAO, Lugar.BOCAS)[self.malha.n_entrada:]))

    def _borda(self, regiao: str) -> slice:
        """As faces dela contadas da primeira da borda."""
        r, n = self.malha.malha.regiao(regiao), self.malha.malha.n_dentro
        return slice(r.primeira - n, r.primeira - n + r.n)

    def _ler(self, campo: str) -> Campo:
        if campo not in self._lidos:
            lido, n = dos_campos.ler(self.pasta / campo), self.malha.malha.n_celulas
            if lido.dentro.shape != ((n, 3) if lido.vetorial else (n,)):
                raise ValueError(f"{self.pasta.name}/{campo}: não é um campo desta malha")
            self._lidos[campo] = lido
        return self._lidos[campo]
