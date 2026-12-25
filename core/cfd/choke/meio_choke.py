"""O QUE O GRÃO ENCONTRA num domínio com um choke: a conta de core/cfd/avulsas/meio_avulsas.py, com as pilhas de células em cima de cada parede do corpo. Elas
sobem com a normal da parede, e a altura que dão numa parede cilíndrica é a dela a menos do vão entre a face plana e a curva, que a conta mede."""
from __future__ import annotations

import numpy as np

from core.cfd import meio_do_grao
from core.cfd.avulsas import meio_avulsas
from core.cfd.avulsas.meio_avulsas import MedidasComAvulsas
from core.cfd.choke import superficies
from core.cfd.choke.malha_choke import MalhaComChoke
from core.cfd.choke.parede_choke import SuperficieComChoke
from core.cfd.livre import dos_hexaedros
from core.cfd.livre.meio import MalhaDeHexaedros


def ver_celulas(malha: MalhaComChoke, parede: SuperficieComChoke) -> MalhaDeHexaedros:
    """A linha de entrada e o furo são do mesmo pedaço liso dos tubos que os continuam; os outros do corpo são deles mesmos."""
    da_cheia, _camadas = dos_hexaedros.pedacos_dos_tubos(malha.cheia)
    volta, b, todos = malha.secao.n_volta, malha.blocos, superficies.pedacos(malha.medidas)
    numeros = da_cheia.max() + 1 + np.arange(len(todos))
    ate = {superficies.ENTRADA: b.secao.n_aneis - 1, superficies.CORPO: b.linhas.n_fundo - 1, superficies.GAIOLA: b.linhas.n_fundo - 1,
           superficies.JANELAS: b.da_janela.n_aneis - 1, superficies.OBTURADOR: b.secao.n_aneis - 1, superficies.FURO: b.secao.n_aneis - 1}
    camadas = np.array([ate[p.parte] for p in todos])
    for i, p in enumerate(todos):
        if p.parte == superficies.ENTRADA:
            numeros[i] = da_cheia[volta * malha.k_entrada]
        elif p.parte == superficies.FURO:
            numeros[i] = da_cheia[volta * (malha.tubos[0].n_ao_longo + malha.k_furo - 1)]
    quais = malha.pedacos_das_avulsas
    return meio_avulsas.ver_celulas(malha, parede, numeros[quais], camadas[quais])


@meio_do_grao.medir.register
def medir(malha: MalhaComChoke, parede: SuperficieComChoke, raio_maximo: float) -> MedidasComAvulsas:
    return MedidasComAvulsas(malha, parede, ver_celulas(malha, parede), raio_maximo, ())
