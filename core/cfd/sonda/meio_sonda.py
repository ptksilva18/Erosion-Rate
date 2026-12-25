"""O QUE O GRÃO ENCONTRA num domínio com uma sonda: a conta de core/cfd/avulsas/meio_avulsas.py, com a haste exata (core/cfd/sonda/paredes.py)."""
from __future__ import annotations

import numpy as np

from core.cfd import meio_do_grao
from core.cfd.avulsas import meio_avulsas
from core.cfd.avulsas.meio_avulsas import MedidasComAvulsas
from core.cfd.livre import dos_hexaedros
from core.cfd.livre.meio import MalhaDeHexaedros
from core.cfd.sonda.malha_sonda import MalhaComSonda
from core.cfd.sonda.parede_sonda import SuperficieComSonda
from core.cfd.sonda.paredes import exatas


def ver_celulas(malha: MalhaComSonda, parede: SuperficieComSonda) -> MalhaDeHexaedros:
    """A parede do tubo embaixo da casca é do pedaço liso da que está em volta, e o lado e a ponta da haste são um cada um."""
    f, c = malha.faces_da_sonda, malha.coluna
    da_cheia, camadas = dos_hexaedros.pedacos_dos_tubos(malha.cheia)
    ali = da_cheia[malha.secao.n_volta * (sum(t.n_ao_longo for t in malha.tubos[:malha.na_haste]) + c.k0)]
    novos, pilhas = np.empty(f.ponta.stop, dtype=np.int64), np.empty(f.ponta.stop, dtype=np.int64)
    for quais, pedaco, n in ((slice(0, f.de_baixo.stop), ali, camadas[0]), (f.lado, da_cheia.max() + 1, c.n_fora),
                             (f.ponta, da_cheia.max() + 2, c.n_niveis - c.ponta)):
        novos[quais], pilhas[quais] = pedaco, n
    return meio_avulsas.ver_celulas(malha, parede, novos, pilhas)


@meio_do_grao.medir.register
def medir(malha: MalhaComSonda, parede: SuperficieComSonda, raio_maximo: float) -> MedidasComAvulsas:
    m = ver_celulas(malha, parede)
    # uma haste que a areia já gastou não tem mais a forma de projeto: a altura e a normal são as das faces dela, como nas outras paredes
    return MedidasComAvulsas(malha, parede, m, raio_maximo, (exatas(m, malha, parede, raio_maximo),) if malha.de_projeto is None else ())
