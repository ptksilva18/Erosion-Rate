"""A CARCAÇA EXATA NA MALHA de um duto flexível: a linha que o fluido molha numa tira (linha.py), a boca e o canto do vão entre duas (vao.py), as células do
corte de um passo (molde.py), ele enrolado em hélice no lugar dos anéis de fora do tubo (enrolado.py), o lugar de cada ponto (lugar.py), os tamanhos e a caixa
em que ela entra (projeto.py), o passo dela ao longo do duto (passo.py), o que as entradas pedem (no_duto.py), a malha do domínio com ela dentro
(malha_carcaca.py), o que o grão encontra ali (paredes.py), o que os cortes dos desenhos mostram (retalhos.py) e o fator de geometria que a erosão calculada
dá (fator.py).

Os módulos importados aqui ensinam às funções que servem a qualquer malha o que fazer com esta: quem importa um módulo deste pacote já os tem todos.
"""
from core.cfd.carcaca import meio_carcaca, ordem_carcaca, parede_carcaca, retalhos

__all__ = ["meio_carcaca", "ordem_carcaca", "parede_carcaca", "retalhos"]
