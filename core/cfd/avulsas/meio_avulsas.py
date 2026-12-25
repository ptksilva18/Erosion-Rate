"""O QUE O GRÃO ENCONTRA num domínio com células avulsas (core/cfd/meio_do_grao.py): a conta de core/cfd/livre/meio.py, com as paredes exatas que cada malha tem
(uma sonda, a da haste: core/cfd/sonda/paredes.py) e, nas quinas da parede dos tubos, o tratamento de core/cfd/aceleracao.py.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence

import numpy as np

from core.cfd import aceleracao
from core.cfd.aceleracao import Aceleracao
from core.cfd.avulsas.malha_avulsas import MalhaComAvulsas
from core.cfd.avulsas.parede_avulsas import SuperficieComAvulsas
from core.cfd.livre import dos_hexaedros
from core.cfd.livre.meio import Exatas, MalhaDeHexaedros, Medidas
from core.cfd.livre.tetraedros import MalhaTorcida
from core.cfd.meio_do_grao import Meio
from core.cfd.ordem_celulas import Lugares
from core.dnv.avisos import ErroEntrada


def ver_celulas(malha: MalhaComAvulsas, parede: SuperficieComAvulsas, pedaco: np.ndarray, camadas: np.ndarray) -> MalhaDeHexaedros:
    """`pedaco` e `camadas`: os das faces das avulsas (core/cfd/livre/pilhas.Encostadas), com os pedaços contados do último dos tubos.
    ErroEntrada quando uma célula é torcida demais para se cortar em tetraedros."""
    da_cheia, das_camadas = dos_hexaedros.pedacos_dos_tubos(malha.cheia)
    fica = malha.faces_que_ficam
    try:
        return dos_hexaedros.montar(malha.poliedros, malha.celulas, malha.borda, parede, np.concatenate([da_cheia[fica], pedaco]),
                                    np.concatenate([das_camadas[fica], camadas]), malha.vizinhas)
    except MalhaTorcida as erro:
        raise ErroEntrada("erro.cfd.malha_torcida", celula=int(erro.args[0])) from erro


class MedidasComAvulsas(Medidas):
    def __init__(self, malha: MalhaComAvulsas, parede: SuperficieComAvulsas, m: MalhaDeHexaedros, raio_maximo: float, exatas: Sequence[Exatas]) -> None:
        self.malha, self.superficie = malha, parede
        super().__init__(m, raio_maximo, tuple(exatas))
        tem_quina = malha.tes or any(tubo.parede.quinas for tubo in malha.tubos)
        self.dos_tubos = aceleracao.medir(malha.cheia) if tem_quina else None

    def meio(self, _lugares: Lugares, velocidade: np.ndarray, turbulencia: Mapping[str, np.ndarray], nu_w: np.ndarray, nu: float, raio: float,
             no_tempo: np.ndarray | None = None, densidade: tuple[np.ndarray, float] | None = None) -> Meio:
        """A ordem do solver é a do programa (core/cfd/avulsas/ordem_avulsas.py)."""
        return super().meio(velocidade, turbulencia, nu_w, nu, raio, no_tempo, densidade)

    def nas_quinas(self, das_celulas: np.ndarray, das_faces: np.ndarray, u: np.ndarray, no_raio: np.ndarray, raio: float) -> tuple[np.ndarray, np.ndarray]:
        if self.dos_tubos is None:
            return das_celulas, das_faces
        malha, parede, n = self.malha, self.superficie, self.malha.n_dos_tubos

        def por_tubo(valores: np.ndarray) -> list[np.ndarray]:
            inteiros = np.full((malha.cheia.n_celulas, 3), np.nan)
            inteiros[malha.ficam] = valores[:n]
            fim = np.cumsum([tubo.n_ao_longo * malha.secao.n_celulas for tubo in malha.tubos])[:-1]
            return [x.reshape(-1, malha.secao.n_celulas, 3) for x in np.split(inteiros, fim)]

        saida = Aceleracao(por_tubo(das_celulas), parede.nos_tubos(das_faces))
        aceleracao.nas_quinas(self.dos_tubos, parede.dos_tubos, por_tubo(u), parede.nos_tubos(no_raio), raio, saida)
        nas_celulas = np.concatenate([x.reshape(-1, 3) for x in saida.celulas])[malha.ficam]
        return (np.concatenate([nas_celulas, das_celulas[n:]]), np.concatenate([saida.parede[malha.faces_que_ficam], das_faces[parede.n_dos_tubos:]]))
