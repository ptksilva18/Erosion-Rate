"""O CHOKE NA MALHA, com as medidas de core/cfd/guarnicao.py: as linhas das paredes e os blocos de células do corpo (linhas.py, grades.py, discos.py, construtor.py,
corpo.py, obturador.py), as paredes exatas (superficies.py), o lugar dele no domínio (projeto.py), a malha do domínio com ele dentro (malha_choke.py) e o que o grão
encontra ali (meio_choke.py) e o que um corte mostra (fatias.py).

Os módulos importados aqui ensinam às funções que servem a qualquer malha o que fazer com esta: quem importa um módulo deste pacote já os tem todos.
"""
from core.cfd.choke import fatias, meio_choke, ordem_choke, parede_choke

__all__ = ["fatias", "meio_choke", "ordem_choke", "parede_choke"]
