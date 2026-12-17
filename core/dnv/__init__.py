"""Os modelos de erosão por partículas da DNV-RP-O501 (edição de agosto de 2015, emendada em setembro de 2021).

Cada módulo implementa UMA peça da norma e cita, na docstring de cada função, a equação ou a tabela que
implementa. Nenhuma equação foi simplificada: onde a norma tem um erro tipográfico evidente, o módulo diz qual,
por que a leitura escolhida é a única dimensionalmente coerente, e a escolha está registrada em
docs/DECISOES.md. A norma em si não vai ao repositório (é licenciada); ela mora em arquivos/fontes/.

O pacote não importa nada de interface (régua tests/unit/test_camadas.py).
"""
