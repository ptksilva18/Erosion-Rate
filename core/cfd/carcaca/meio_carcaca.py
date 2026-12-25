"""O QUE O GRÃO ENCONTRA num domínio com a carcaça: a conta de core/cfd/avulsas/meio_avulsas.py, com as tiras exatas (core/cfd/carcaca/paredes.py)."""
from __future__ import annotations

import numpy as np

from core.cfd import meio_do_grao
from core.cfd.avulsas import meio_avulsas
from core.cfd.avulsas.meio_avulsas import MedidasComAvulsas
from core.cfd.carcaca.malha_carcaca import MalhaComCarcaca
from core.cfd.carcaca.parede_carcaca import SuperficieComCarcaca
from core.cfd.carcaca.paredes import exatas
from core.cfd.livre import dos_hexaedros
from core.cfd.livre.meio import MalhaDeHexaedros


def ver_celulas(malha: MalhaComCarcaca, parede: SuperficieComCarcaca) -> MalhaDeHexaedros:
    """As tiras e o furo liso das pontas são um pedaço liso só; os outros são os de core/cfd/carcaca/enrolado.py."""
    da_cheia, _camadas = dos_hexaedros.pedacos_dos_tubos(malha.cheia)
    ali = da_cheia[malha.secao.n_volta * (sum(t.n_ao_longo for t in malha.tubos[:malha.na_carcaca]) + malha.enrolado.encaixe.k0)]
    pedaco, camadas = malha.enrolado.parede.T[3:]
    return meio_avulsas.ver_celulas(malha, parede, np.where(pedaco == 0, ali, da_cheia.max() + pedaco), camadas)


@meio_do_grao.medir.register
def medir(malha: MalhaComCarcaca, parede: SuperficieComCarcaca, raio_maximo: float) -> MedidasComAvulsas:
    m = ver_celulas(malha, parede)
    return MedidasComAvulsas(malha, parede, m, raio_maximo, (exatas(m, malha, raio_maximo),))
