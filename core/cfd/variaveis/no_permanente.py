"""OS VALORES das variáveis no escoamento permanente gravado: em cada célula, em cada face da parede e em cada face das bocas
(core/cfd/variaveis/campos_lidos.py).

A TENSÃO que o solver grava é a que a parede faz no fluido: com n a normal para fora dele, τ = ν_ef·n·(∇u + ∇uᵀ − …), contrária ao escoamento. A `tau_w` é a
que o fluido faz na parede, a mesma com o sinal trocado.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from pathlib import Path

import numpy as np

from core.cfd import contorno
from core.cfd.dominio import ResultadoCFD
from core.cfd.monitores import TENSAO_PAREDE, Y_MAIS, Historico
from core.cfd.resultado_areia import MapaErosao
from core.cfd.variaveis import catalogo_cfd
from core.cfd.variaveis.campos_lidos import DIRETOS, CamposLidos
from core.cfd.variaveis.malha_lida import MalhaLida
from core.cfd.variaveis.nas_curvas import MEDIDAS, medida
from core.equacoes.catalogo import ALVO, DOMINIO, ENTRADA, REGIOES, Lugar
from core.equacoes.catalogo import SAIDA as DA_SAIDA
from core.equacoes.erros import ErroEquacao

EIXOS = "xyz"
DO_MAPA = {"E_disc": "no_disco", "E_face": "na_face", "impacts": "choques"}


class NoPermanente:
    """Os `Dados` (core/equacoes/avaliar.py) de uma iteração gravada em `caso`. `mapa`: o da erosão, ou None quando ainda não há um; `historico`: o dos
    monitores do permanente até ela. OSError, ErroFormato ou ValueError quando um arquivo não se lê ou é de outra malha."""

    def __init__(self, res: ResultadoCFD, malha: MalhaLida, caso: Path, iteracao: int, mapa: Callable[[], MapaErosao] | None,
                 historico: Callable[[], Historico]) -> None:
        self.res, self.malha, self.campos, self.iteracao = res, malha, CamposLidos(malha, caso / str(iteracao)), iteracao
        self.mapa, self.historico = mapa, historico
        self.constantes = catalogo_cfd.constantes(res)

    # ---- os Dados ---------------------------------------------------------------------------------------------------------------------------
    def pontos(self, lugar: Lugar) -> int:
        return self.malha.pontos(lugar)

    def pesos(self, lugar: Lugar) -> np.ndarray:
        raise ValueError(lugar.value)                       # o permanente não é uma sequência

    def regiao(self, nome: str) -> tuple[np.ndarray | slice, np.ndarray]:
        if nome == DOMINIO:
            return slice(None), self.malha.malha.volumes
        areas = self.malha.areas(REGIOES[nome])
        n = self.malha.n_entrada
        if nome in (ENTRADA, DA_SAIDA):
            quais = slice(0, n) if nome == ENTRADA else slice(n, None)
        else:
            fechos = self.malha.fechos_do_vao
            na_regiao = self.malha.parede.no_alvo if nome == ALVO else np.ones(len(areas), dtype=bool)
            quais = np.flatnonzero(na_regiao if fechos is None else na_regiao & ~fechos)
        return quais, areas[quais]

    def gradiente(self, valores: Mapping[Lugar, np.ndarray], lugar: Lugar) -> np.ndarray:
        return self.malha.gradiente(valores[Lugar.FLUIDO], valores[Lugar.PAREDE], valores[Lugar.BOCAS], lugar)

    def valor(self, nome: str, lugar: Lugar) -> np.ndarray | float:
        if nome in self.constantes:
            return self.constantes[nome]
        if nome in DIRETOS:
            return self.campos.em(DIRETOS[nome], lugar)
        if nome in EIXOS:
            return self.malha.centros(lugar)[:, EIXOS.index(nome)]
        if nome in MEDIDAS:
            return float(medida(self.historico(), nome, self.res.fluido.por_pressao)[-1])
        if nome in DO_MAPA:
            return self._do_mapa(nome)
        return getattr(self, "_" + nome)(lugar)

    # ---- cada uma ----------------------------------------------------------------------------------------------------------------------------
    def _p_abs(self, lugar: Lugar) -> np.ndarray:
        return self.campos.em(contorno.PRESSAO, lugar)

    def _p(self, lugar: Lugar) -> np.ndarray:
        return self.res.fluido.por_pressao * (self.campos.em(contorno.PRESSAO, lugar) - self.campos.pressao_da_saida())

    def _rho(self, lugar: Lugar) -> np.ndarray:
        return self.res.fluido.mistura.rho(self.campos.em(contorno.PRESSAO, lugar), self.campos.em(contorno.TEMPERATURA, lugar))

    def _iter(self, _lugar: Lugar) -> float:
        return float(self.iteracao)

    def _tau_w(self, _lugar: Lugar) -> np.ndarray:
        return -self.res.fluido.por_pressao * self.campos.so_na_parede(TENSAO_PAREDE)

    def _y_plus(self, _lugar: Lugar) -> np.ndarray:
        y_mais, fechos = self.campos.so_na_parede(Y_MAIS), self.malha.fechos_do_vao
        return y_mais if fechos is None else np.where(fechos, np.nan, y_mais)

    def _n(self, lugar: Lugar) -> np.ndarray:
        return self.malha.normais(lugar)

    def _area(self, lugar: Lugar) -> np.ndarray:
        return self.malha.areas(lugar)

    def _vol(self, _lugar: Lugar) -> np.ndarray:
        return self.malha.malha.volumes

    def _E_rate(self, _lugar: Lugar) -> np.ndarray:
        return self.constantes["m_p"] * self._do_mapa("E_disc", "E_rate")

    def _do_mapa(self, nome: str, pedida: str | None = None) -> np.ndarray:
        if self.mapa is None:
            raise ErroEquacao("sem_erosao", (0, 0), nome=pedida or nome)
        return getattr(self.mapa(), DO_MAPA[nome]).astype(float)
