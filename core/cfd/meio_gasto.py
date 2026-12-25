"""O QUE O GRÃO ENCONTRA NUM TUBO COM A PAREDE GASTA (core/cfd/deformacao.py).

Uma face da parede gasta pode ficar torcida: os quatro cantos dela já não estão num plano, e a célula fina encostada nela é um telhado mais alto que
ela é grossa. O corte em tetraedros de uma malha de tubos (core/cfd/tetraedros.py), com o vértice no centro da célula, sairia do avesso ali. O de
core/cfd/livre/tetraedros.py procura um vértice e uma diagonal que sirvam, e nas células que não estão torcidas é o mesmo: numa malha de projeto as
duas contas dão o mesmo número (tests/unit/test_cfd_livre.py). As quinas da parede continuam onde o projeto as pôs, com a aceleração de
core/cfd/aceleracao.py.
"""
from __future__ import annotations

from collections.abc import Mapping

import numpy as np

from core.cfd import aceleracao, hexaedros, meio_do_grao, tetraedros
from core.cfd.aceleracao import Aceleracao
from core.cfd.avulsas.malha_avulsas import MalhaComAvulsas
from core.cfd.livre import dos_hexaedros, meio
from core.cfd.livre.tetraedros import MalhaTorcida
from core.cfd.malha_bloco import Malha
from core.cfd.meio_do_grao import Meio
from core.cfd.ordem_celulas import Lugares
from core.cfd.superficie import Superficie
from core.dnv.avisos import ErroEntrada


class MedidasGastas(meio.Medidas):
    def __init__(self, malha: Malha, parede: Superficie, raio_maximo: float) -> None:
        self.malha = malha
        celulas, borda = tetraedros.celulas_dos_tubos(malha), tetraedros.borda_dos_tubos(malha)
        vista = dos_hexaedros.vistas(malha.pontos(), celulas, borda, parede.no_alvo)
        try:
            montada = dos_hexaedros.montar(vista, celulas, borda, parede, *dos_hexaedros.pedacos_dos_tubos(malha),
                                           hexaedros.vizinhas(celulas, len(vista.pontos)))
        except MalhaTorcida as erro:
            raise ErroEntrada("erro.cfd.malha_torcida", celula=int(erro.args[0])) from erro
        super().__init__(montada, raio_maximo)
        tem_quina = malha.tes or any(tubo.parede.quinas for tubo in malha.tubos)
        self.dos_tubos = aceleracao.medir(malha) if tem_quina else None

    def meio(self, lugares: Lugares, velocidade: np.ndarray, turbulencia: Mapping[str, np.ndarray], nu_w: np.ndarray, nu: float, raio: float,
             no_tempo: np.ndarray | None = None, densidade: tuple[np.ndarray, float] | None = None) -> Meio:
        """Os argumentos são os de core/cfd/meio_do_grao.Medidas.meio, com os campos na ordem do solver."""
        def na_do_programa(valores: np.ndarray) -> np.ndarray:
            return np.concatenate([x.reshape(-1, *x.shape[2:]) for x in lugares.em_ordem(self.malha, valores)])

        return super().meio(na_do_programa(velocidade), {nome: na_do_programa(v) for nome, v in turbulencia.items()}, nu_w, nu, raio,
                            None if no_tempo is None else na_do_programa(no_tempo),
                            None if densidade is None else (na_do_programa(densidade[0]), densidade[1]))

    def nas_quinas(self, das_celulas: np.ndarray, das_faces: np.ndarray, u: np.ndarray, no_raio: np.ndarray, raio: float) -> tuple[np.ndarray, np.ndarray]:
        if self.dos_tubos is None:
            return das_celulas, das_faces
        m = self.malha.secao.n_celulas
        fim = np.cumsum([tubo.n_ao_longo * m for tubo in self.malha.tubos])[:-1]

        def por_tubo(valores: np.ndarray) -> list[np.ndarray]:
            return [x.reshape(-1, m, 3).copy() for x in np.split(valores, fim)]

        saida = Aceleracao(por_tubo(das_celulas), das_faces.copy())
        aceleracao.nas_quinas(self.dos_tubos, self.m.parede, por_tubo(u), no_raio, raio, saida)
        return np.concatenate([x.reshape(-1, 3) for x in saida.celulas]), saida.parede


def medir(malha: Malha, parede: Superficie, raio_maximo: float) -> meio_do_grao.Medidas | meio.Medidas:
    """As medidas de qualquer malha, gasta ou de projeto. ErroEntrada quando o maior grão não cabe nela ou quando uma célula está torcida demais."""
    if malha.de_projeto is None or isinstance(malha, MalhaComAvulsas):
        return meio_do_grao.medir(malha, parede, raio_maximo)
    return MedidasGastas(malha, parede, raio_maximo)
