"""O QUE O GRÃO ENCONTRA NO ESCOAMENTO GRAVADO (core/cfd/meio_do_grao.py): os campos do solver lidos do disco, do permanente ou de um instante.

A malha, em tetraedros, mede-se uma vez só: num escoamento que muda no tempo, cada quadro só traz os campos dele. A parte da aceleração que muda no
tempo sai dos quadros vizinhos (core/cfd/trajetoria_no_tempo.py):
    ∂u/∂t = (u_{k+1} − u_{k−1})/(2·Δ),   e a diferença para o vizinho que há nas pontas da janela
"""
from __future__ import annotations

from collections import deque
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from core.cfd import campos as dos_campos
from core.cfd import dicionario, faces_parede, lancamento, meio_do_grao, ordem_celulas
from core.cfd.caso_escoamento import LAMINAR
from core.cfd.contorno import K, NU_T, OMEGA, PRESSAO, TEMPERATURA, VELOCIDADE
from core.cfd.dominio import ResultadoCFD
from core.cfd.malha_bloco import PAREDE, PAREDE_ALVO
from core.cfd.meio_do_grao import Meio
from core.cfd.superficie import Superficie
from core.dnv.avisos import ErroEntrada
from execucao.erros import ErroExecucao


@dataclass(frozen=True)
class Campos:
    """Os de um instante, na ordem do solver."""

    velocidade: np.ndarray                # a do fluido em cada célula [m/s]
    turbulencia: dict[str, np.ndarray]    # k e ω; nenhum no regime laminar
    nu_w: np.ndarray                      # a viscosidade turbulenta em cada face da parede, na ordem da superfície [m²/s]
    densidade: np.ndarray | None = None   # num fluido que se comprime [kg/m³]


class Leitor:
    """`caso`: a pasta com a malha do solver. ErroEntrada quando o maior grão não cabe na malha; ErroExecucao quando um arquivo não se lê."""

    def __init__(self, res: ResultadoCFD, caso: Path, parede: Superficie, lugares: ordem_celulas.Lugares) -> None:
        self.res, self.caso, self.parede, self.lugares = res, caso, parede, lugares
        self.nomes = (VELOCIDADE, *((K, OMEGA, NU_T) if res.fluido.modelo != LAMINAR else ()),
                      *(() if res.fluido.mistura is None else (PRESSAO, TEMPERATURA)))
        self.medidas = meio_do_grao.Medidas(res.malha, parede, lancamento.maior_raio(res))
        self._regioes: dict[str, np.ndarray] = {}         # as faces da superfície de cada região da parede, na ordem do solver
        if NU_T in self.nomes:
            with _explicando("polyMesh"):
                da_malha = caso / "constant/polyMesh"
                dono, contorno = dicionario.ler_rotulos(da_malha / "owner"), dicionario.ler_contorno(da_malha / "boundary")
                do_solver = parede.do_solver(faces_parede.localizar(res.malha, lugares, dono, contorno), contorno, len(dono))
                for regiao in (PAREDE, PAREDE_ALVO):
                    self._regioes[regiao] = do_solver[contorno[regiao]["startFace"]:][:contorno[regiao]["nFaces"]]

    def campos(self, pasta: Path) -> Campos:
        """Os da pasta de uma iteração ou de um instante."""
        with _explicando(pasta.name):
            lidos = {nome: dos_campos.ler(pasta / nome) for nome in self.nomes}
            nu_w = np.zeros(len(self.parede))
            for regiao, faces in self._regioes.items():
                na_parede = lidos[NU_T].paredes[regiao]
                if na_parede is None:
                    raise ValueError(f"{NU_T}: {regiao}")
                nu_w[faces] = na_parede
            mistura = self.res.fluido.mistura
            return Campos(lidos[VELOCIDADE].dentro, {nome: lidos[nome].dentro for nome in (K, OMEGA) if nome in lidos}, nu_w,
                          None if mistura is None else mistura.rho(lidos[PRESSAO].dentro, lidos[TEMPERATURA].dentro))

    def meio(self, campos: Campos, no_tempo: np.ndarray | None = None) -> Meio:
        """`no_tempo`: ∂u/∂t em cada célula [m/s²]."""
        res = self.res
        with _explicando(VELOCIDADE):
            return self.medidas.meio(self.lugares, campos.velocidade, campos.turbulencia, campos.nu_w, res.fluido.nu, res.caso.d_p_um * 0.5e-6, no_tempo,
                                     None if campos.densidade is None else (campos.densidade, res.fluido.rho))

    def meios(self, pastas: list[Path], duracao: float, juntos: int = 1) -> Iterator[tuple[Meio, np.ndarray]]:
        """(o meio, a velocidade em cada célula) de cada um dos quadros seguidos de `pastas`, na ordem deles, a `duracao` um do outro [s]. `juntos`: quantos
        se fazem ao mesmo tempo, e ficam na memória."""
        def no_instante(antes: Campos | None, agora: Campos, depois: Campos | None) -> Meio:
            pontas = [c.velocidade for c in (antes or agora, depois or agora)]
            return self.meio(agora, (pontas[1] - pontas[0]) / (duracao * ((antes is not None) + (depois is not None))))

        linhas, espera = ThreadPoolExecutor(juntos), deque()
        try:
            antes, agora = None, self.campos(pastas[0])
            for k in range(len(pastas)):
                depois = self.campos(pastas[k + 1]) if k + 1 < len(pastas) else None
                espera.append((linhas.submit(no_instante, antes, agora, depois), agora.velocidade))
                antes, agora = agora, depois
                if len(espera) == juntos:
                    meio, velocidade = espera.popleft()
                    yield meio.result(), velocidade
            for meio, velocidade in espera:
                yield meio.result(), velocidade
        finally:
            linhas.shutdown(cancel_futures=True)


@contextmanager
def _explicando(arquivo: str) -> Iterator[None]:
    try:
        yield
    except ErroEntrada:
        raise
    except (ValueError, IndexError, KeyError) as erro:          # ErroFormato é um ValueError
        raise ErroExecucao("erro.cfd.arquivo_do_solver", arquivo=arquivo, motivo=str(erro)) from erro
