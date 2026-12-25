"""A PAREDE de uma malha com um choke, face a face (core/cfd/avulsas/parede_avulsas.py). ONDE ESTÁ cada face do corpo diz-se pela parte dele
(core/cfd/choke/superficies.py), pelo ângulo em volta do eixo da gaiola, a partir do lado da entrada, e pela altura a partir do meio da galeria, positiva para
longe da saída. O s dela, para ela entrar nas mesmas listas que as dos tubos, é o do pé da perpendicular na linha de centro: na de entrada, o que falta até o
eixo; no resto, o que se desceu dele, zero acima do meio da galeria.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property

import numpy as np

from core.cfd import superficie
from core.cfd.avulsas import parede_avulsas
from core.cfd.avulsas.parede_avulsas import SuperficieComAvulsas
from core.cfd.choke import superficies
from core.cfd.choke.malha_choke import MalhaComChoke
from core.cfd.superficie import Superficie


@dataclass(frozen=True)
class SuperficieComChoke(SuperficieComAvulsas):
    malha: MalhaComChoke

    @cached_property
    def no_choke(self) -> np.ndarray:
        """O centro de cada face no referencial dele [m]."""
        return self.malha.no_choke(self.centros)

    def lugares_das_avulsas(self) -> tuple[np.ndarray, np.ndarray]:
        x = self.no_choke[self.n_dos_tubos:]
        no_eixo = float(self.malha.tubos[0].estacoes[-1])
        da_entrada = self.partes[self.n_dos_tubos:] == superficies.PARTES.index(superficies.ENTRADA)
        # na linha de entrada, o ângulo é o do tubo dela, a partir do lado oposto à saída
        angulo = np.where(da_entrada, np.arctan2(-x[:, 1], x[:, 2]), np.arctan2(x[:, 1], -x[:, 0]))
        return no_eixo + np.where(da_entrada, x[:, 0], np.maximum(-x[:, 2], 0.0)), angulo

    @cached_property
    def lugares(self) -> tuple[np.ndarray, np.ndarray]:
        """O cone da saída tem o eixo da gaiola: o ângulo dele conta-se como o do furo."""
        s, angulo = super().lugares
        x, no_cone = self.no_choke, self.partes == superficies.PARTES.index(superficies.FURO)
        return s, np.where(no_cone, np.arctan2(x[:, 1], -x[:, 0]), angulo)

    @cached_property
    def partes(self) -> np.ndarray:
        """(faces,): a parte do choke em que cada uma está, na ordem de core/cfd/choke/superficies.PARTES; −1 nas dos tubos fora do alvo. O cone da saída, que é
        do segundo tubo, vai com o furo."""
        dos_pedacos = np.array([superficies.PARTES.index(p.parte) for p in superficies.pedacos(self.malha.medidas)])
        dos_tubos = np.where(self.no_alvo[:self.n_dos_tubos], superficies.PARTES.index(superficies.FURO), -1)
        return np.concatenate([dos_tubos, dos_pedacos[self.malha.pedacos_das_avulsas]])

    @cached_property
    def por_parte(self) -> dict[str, np.ndarray]:
        return {nome: self.partes == i for i, nome in enumerate(superficies.PARTES)}


@superficie.da_malha.register
def da_malha(malha: MalhaComChoke) -> Superficie:
    return parede_avulsas.montar(SuperficieComChoke, malha)
