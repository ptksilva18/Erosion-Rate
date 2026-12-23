"""A SEÇÃO da malha na aba Model: as células da estação do meio do alvo, em escala, vistas de quem acompanha o escoamento, com a
vertical para cima (num trecho vertical, a direção da curva para cima). Ela sai dos pontos da malha calculada
(core/cfd/malha_bloco.py), os mesmos que vão ao solver: não é preciso tê-la gerado.

Numa redução, num cordão e junto de um tê a estação não é plana (core/cfd/malha_tubo.py): o papel é o plano perpendicular ao eixo.
"""
from __future__ import annotations

import math
from collections.abc import Iterable

import numpy as np

from core.cfd import janela_malha, secao_malha
from core.cfd.dominio import ResultadoCFD
from core.cfd.linha_centro import VERTICAL
from core.cfd.malha_bloco import Malha
from core.cfd.malha_tubo import Tubo
from core.cfd.varredura import VERTICAL_TUBO, lado_de_fora
from core.geometria.malha3d import Ponto3, vezes
from core.geometria.primitivas import Circulo, Desenho, Ponto, Rotulo, Tracado

FOLGA_TEXTO = 0.06            # o afastamento do texto da seção à parede, em diâmetros


def _papel(tubo: Tubo, k: int) -> tuple[np.ndarray, np.ndarray]:
    """As duas direções do papel (para a direita e para cima) da estação k, vista de montante para jusante."""
    _centro, t, e1, _e2 = (np.array(v) for v in tubo.varredura.em(float(tubo.estacoes[k])))
    vertical = np.array(VERTICAL)
    cima = vertical - (vertical @ t) * t
    altura = float(np.linalg.norm(cima))
    cima = e1 if altura < math.sin(VERTICAL_TUBO) else cima / altura
    return np.cross(t, cima), cima


def _lado_nomeado(malha: Malha, tubo: Tubo, k: int) -> tuple[Ponto3, str] | None:
    """A direção que a seção k do tubo, a do meio do alvo, aponta com um nome, e a chave dele: num tê, a do ramal; numa curva, a do
    lado de fora dela."""
    te = janela_malha.te_do_alvo(malha)
    if te is not None:
        chega, sai = (malha.tubos[i].varredura.linha for i in (te.chega, te.sai))
        return vezes(-1.0, lado_de_fora(chega.tangente(chega.comprimento), sai.tangente(0.0))), "des.cfd.ramal"
    n = tubo.varredura.linha.normal(float(tubo.estacoes[k]))
    return None if n is None else (vezes(-1.0, n), "des.cfd.extradorso")


def no_papel_da_secao(tubo: Tubo, k: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Os pontos da estação k no papel, (pontos, 2) [m] a partir do eixo, e as duas direções dele."""
    direita, cima = _papel(tubo, k)
    p = tubo.secoes(slice(k, k + 1))[0] - np.array(tubo.varredura.em(float(tubo.estacoes[k]))[0])
    return np.column_stack([p @ direita, p @ cima]), direita, cima


def rotulo_do_lado(malha: Malha, i: int, k: int, direita: np.ndarray, cima: np.ndarray, raio: float) -> list[Rotulo]:
    """O nome do lado de fora da curva ou do ramal do tê, junto da parede; nenhum num alvo reto."""
    lado = _lado_nomeado(malha, malha.tubos[i], k)
    if lado is None:
        return []
    longe = raio + 2.0 * FOLGA_TEXTO * raio
    x, y = float(np.array(lado[0]) @ direita), float(np.array(lado[0]) @ cima)
    return [Rotulo((longe * x, longe * y), lado[1], encaixe=((1.0 - x) / 2.0, (1.0 + y) / 2.0), ident="malha:lado")]


def desenhar_secao(res: ResultadoCFD) -> Desenho:
    malha = res.malha
    s = malha.secao
    i, k = janela_malha.estacao_do_meio(malha)
    tubo = malha.tubos[i]
    no_papel, direita, cima = no_papel_da_secao(tubo, k)
    pontos: list[Ponto] = [(float(x), float(y)) for x, y in no_papel]
    volta, n_aneis = s.n_volta, s.n_aneis

    def linha(numeros: Iterable[int]) -> tuple[Ponto, ...]:
        return tuple(pontos[i] for i in numeros)

    linhas = [linha([*range(m * volta, (m + 1) * volta), m * volta]) for m in range(1, n_aneis)]
    linhas += [linha(range(j, n_aneis * volta, volta)) for j in range(volta)]
    nucleo = secao_malha.quadrilateros(s)[volta * (n_aneis - 1):].reshape(s.n_lado, s.n_lado, 4)
    # as linhas de dentro do núcleo; as da borda já saíram com o último anel
    linhas += [linha([*nucleo[i, :, 0], nucleo[i, -1, 3]]) for i in range(1, s.n_lado)]
    linhas += [linha([*nucleo[:, i, 0], nucleo[-1, i, 1]]) for i in range(1, s.n_lado)]
    raio = float(tubo.raios[k])
    des = Desenho("cfd_malha")
    des.add(Tracado(tuple(linhas)), Circulo((0.0, 0.0), raio, "parede"))
    des.add(*rotulo_do_lado(malha, i, k, direita, cima, raio))
    legenda(des, malha)
    des.notas += ["des.nota.cfd_malha_secao", "des.nota.cfd_malha_prevista"]
    return des


def legenda(des: Desenho, malha: Malha) -> None:
    c, s = malha.celula, malha.secao
    des.anotar("des.leg.cfd.h1", c.h1 * 1.0e3, "mm", "malha")
    if c.y_mais is not None:
        des.anotar("des.leg.cfd.y_mais", c.y_mais, "", "malha")
        if c.varia:
            des.anotar("des.leg.cfd.y_mais_estreito", c.y_mais_no_estreito, "", "malha")
    des.anotar("des.leg.cfd.camadas", s.n_camadas, "", "malha")
    des.anotar("des.leg.cfd.espessura", s.espessura * 1.0e3, "mm", "malha")
    des.anotar("des.leg.cfd.volta", s.n_volta, "", "malha")
    des.anotar("des.leg.cfd.ao_longo", malha.n_ao_longo, "", "malha")
    des.anotar("des.leg.cfd.celulas", malha.n_celulas, "", "malha")
