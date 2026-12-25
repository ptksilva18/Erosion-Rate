"""A SONDA NA MALHA: a haste que entra pela parede do tubo (core/cfd/haste.py), onde ela cabe (projeto.py), as células em volta dela (coluna.py), o lugar dos
pontos (desenho.py, forma.py), a malha do domínio com ela dentro (malha_sonda.py) e o que o grão encontra ali (paredes.py).

Os módulos importados aqui ensinam às funções que servem a qualquer malha o que fazer com esta: quem importa um módulo deste pacote já os tem todos.
"""
from core.cfd.sonda import meio_sonda, ordem_sonda, parede_sonda, retalhos

__all__ = ["meio_sonda", "ordem_sonda", "parede_sonda", "retalhos"]
