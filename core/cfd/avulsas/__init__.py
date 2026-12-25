"""AS CÉLULAS AVULSAS: as que não são de tubo nenhum, postas pelo programa no lugar de algumas das da malha de tubos (core/cfd/malha_bloco.py). Uma sonda tem as
que acompanham a haste (core/cfd/sonda), e um choke, as do corpo dele (core/cfd/choke). Aqui está o que as duas malhas têm em comum: a numeração, a parede, a ordem
no disco e o que o grão encontra.

Os módulos importados aqui ensinam às funções que servem a qualquer malha o que fazer com estas: quem importa um módulo deste pacote já os tem todos.
"""
from core.cfd.avulsas import meio_avulsas, ordem_avulsas, parede_avulsas

__all__ = ["meio_avulsas", "ordem_avulsas", "parede_avulsas"]
