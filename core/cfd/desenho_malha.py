"""A SEÇÃO da malha na aba Model: as células da estação do meio do alvo, em escala, vistas de quem acompanha o escoamento, com a
vertical para cima (num trecho vertical, a direção da curva para cima). Ela sai dos pontos da malha calculada
(core/cfd/malha_bloco.py), os mesmos que vão ao solver: não é preciso tê-la gerado. Quando o alvo é uma sonda, a estação passa pelo eixo da haste; num choke, o
desenho é o de um plano perpendicular ao eixo da gaiola, visto do lado oposto ao da saída (core/cfd/choke/fatias.py). Num duto com a carcaça na malha, as
tiras aparecem cortadas por ela, com o metal delas (core/cfd/carcaca/retalhos.py).

Numa redução, num cordão e junto de um tê a estação não é plana (core/cfd/malha_tubo.py): o papel é o plano perpendicular ao eixo.
"""
from __future__ import annotations

import math
from collections.abc import Callable, Sequence

import numpy as np

from core.cfd import janela_malha, retalho, secao_malha
from core.cfd.dominio import ResultadoCFD
from core.cfd.linha_centro import VERTICAL
from core.cfd.malha_bloco import Malha
from core.cfd.malha_tubo import Tubo
from core.cfd.retalho import PlanoDaSecao, Retalho
from core.cfd.varredura import VERTICAL_TUBO, lado_de_fora
from core.geometria.malha3d import Ponto3, vezes
from core.geometria.primitivas import Circulo, Desenho, Poligono, Ponto, Rotulo, Tracado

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


def no_papel(tubo: Tubo, k: int, pontos: np.ndarray) -> np.ndarray:
    """(…, 2) [m] a partir do eixo: os `pontos` (…, 3) no papel da estação k."""
    direita, cima = _papel(tubo, k)
    p = pontos - np.array(tubo.varredura.em(float(tubo.estacoes[k]))[0])
    return np.stack([p @ direita, p @ cima], axis=-1)


def no_papel_da_secao(tubo: Tubo, k: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Os pontos da estação k no papel, (pontos, 2) [m] a partir do eixo, e as duas direções dele."""
    return no_papel(tubo, k, tubo.secoes(slice(k, k + 1))[0]), *_papel(tubo, k)


def nas_avulsas(malha: Malha, i: int, k: int) -> bool:
    """Se a estação k do tubo i passa por células que não são de tubo nenhum. Numa sonda ela é então a do eixo da haste: só uma que é o alvo tem ali o meio
    dele."""
    return any(i == tubo and a < k < b for tubo, a, b in malha.caixas_na_linha)


def redonda(malha: Malha, i: int, k: int) -> bool:
    """Se a parede do tubo i na estação k é o círculo dele: com a carcaça na malha é a das tiras."""
    return malha.aneis_das_avulsas is None or not nas_avulsas(malha, i, k)


def das_avulsas(tubo: Tubo, k: int, retalhos: list[Retalho]) -> list[Tracado]:
    """As paredes que não são a do tubo na seção k dele, pelas linhas da malha."""
    return _paredes(lambda p: no_papel(tubo, k, p), [p for r in retalhos for p in r.parede], [p for r in retalhos for p in r.do_alvo])


def contorno_das_avulsas(tubo: Tubo, k: int, retalhos: list[Retalho]) -> list[Poligono | Tracado]:
    """O que se desenha em volta delas: o metal, e a parede exata onde a da malha é toda do alvo e se sabe."""
    exatas = [r.solido.parede if r.solido is not None and not r.parede else None for r in retalhos]
    do_alvo = [p for r, exata in zip(retalhos, exatas) for p in (r.do_alvo if exata is None else exata)]
    return [*do_metal(retalhos, lambda p: no_papel(tubo, k, p)), *_paredes(lambda p: no_papel(tubo, k, p), [p for r in retalhos for p in r.parede], do_alvo)]


def raio_desenhado(tubo: Tubo, k: int, retalhos: list[Retalho]) -> float:
    """Até onde a parede e o metal em volta dela vão na seção k [m]."""
    return max([float(tubo.raios[k]), *(r.solido.raio for r in retalhos if r.solido is not None)])


def contorno(plano: PlanoDaSecao, retalhos: list[Retalho]) -> list[Tracado]:
    """As paredes numa seção que não é uma estação de um tubo."""
    return _paredes(plano.papel, [p for r in retalhos for p in r.parede], [p for r in retalhos for p in r.do_alvo])


def do_metal(retalhos: list[Retalho], papel: Callable[[np.ndarray], np.ndarray]) -> list[Poligono]:
    return [Poligono(em_pontos(papel(p)), "metal") for r in retalhos if r.solido is not None for p in r.solido.metal]


def _paredes(papel: Callable[[np.ndarray], np.ndarray], de_fora: list[np.ndarray], do_alvo: list[np.ndarray]) -> list[Tracado]:
    return [Tracado(tuple(em_pontos(papel(p)) for p in linhas), estilo) for estilo, linhas in (("parede", de_fora), ("erosao", do_alvo)) if linhas]


def em_pontos(xy: Sequence[Sequence[float]] | np.ndarray) -> tuple[Ponto, ...]:
    return tuple((float(x), float(y)) for x, y in xy)


def _pedacos(numeros: np.ndarray, usados: np.ndarray) -> list[np.ndarray]:
    """A linha dos pontos `numeros` sem os que a malha não usa: um pedaço de cada lado deles."""
    pedacos = [p[usados[p]] for p in np.split(numeros, np.flatnonzero(~usados[numeros]))]
    return [p for p in pedacos if len(p) > 1]


def rotulo_do_lado(malha: Malha, i: int, k: int, direita: np.ndarray, cima: np.ndarray, raio: float) -> list[Rotulo]:
    """O nome do lado de fora da curva ou do ramal do tê, junto da parede; nenhum num alvo reto."""
    lado = _lado_nomeado(malha, malha.tubos[i], k)
    if lado is None:
        return []
    longe = raio + 2.0 * FOLGA_TEXTO * raio
    x, y = float(np.array(lado[0]) @ direita), float(np.array(lado[0]) @ cima)
    return [Rotulo((longe * x, longe * y), lado[1], encaixe=((1.0 - x) / 2.0, (1.0 + y) / 2.0), ident="malha:lado")]


def notas_da_secao(malha: Malha, i: int, k: int, retalhos: list[Retalho]) -> list[str]:
    return ["des.nota.cfd_malha_secao", *([] if redonda(malha, i, k) else ["des.nota.cfd_secao_carcaca"]), *retalho.notas_do_solido(retalhos)]


def desenhar_secao(res: ResultadoCFD) -> Desenho:
    malha = res.malha
    plano = retalho.plano_da_secao(malha)
    if plano is not None:
        return _numa_fatia(malha, plano)
    s = malha.secao
    i, k = janela_malha.estacao_do_meio(malha)
    tubo = malha.tubos[i]
    da_secao, direita, cima = no_papel_da_secao(tubo, k)
    volta, n_aneis = s.n_volta, s.n_aneis
    quadrilateros, usados = secao_malha.quadrilateros(s), np.zeros(s.n_pontos, dtype=bool)
    usados[quadrilateros[malha.na_estacao(i, k)]] = True
    numeros = [[*range(m * volta, (m + 1) * volta), m * volta] for m in range(1, n_aneis)]
    numeros += [range(j, n_aneis * volta, volta) for j in range(volta)]
    nucleo = quadrilateros[volta * (n_aneis - 1):].reshape(s.n_lado, s.n_lado, 4)
    # as linhas de dentro do núcleo; as da borda já saíram com o último anel
    numeros += [[*nucleo[i, :, 0], nucleo[i, -1, 3]] for i in range(1, s.n_lado)]
    numeros += [[*nucleo[:, i, 0], nucleo[-1, i, 1]] for i in range(1, s.n_lado)]
    linhas = [em_pontos(da_secao[p]) for linha in numeros for p in _pedacos(np.array(linha), usados)]
    retalhos = retalho.no_plano(malha, False) if nas_avulsas(malha, i, k) else []
    linhas += [em_pontos(no_papel(tubo, k, linha)) for r in retalhos for linha in r.linhas]
    raio = float(tubo.raios[k])
    des = Desenho("cfd_malha")
    des.add(Tracado(tuple(linhas)), *([Circulo((0.0, 0.0), raio, "parede")] if redonda(malha, i, k) else []), *contorno_das_avulsas(tubo, k, retalhos))
    des.add(*rotulo_do_lado(malha, i, k, direita, cima, raio_desenhado(tubo, k, retalhos)))
    legenda(des, malha)
    des.notas += [*notas_da_secao(malha, i, k, retalhos), "des.nota.cfd_malha_prevista"]
    return des


def _numa_fatia(malha: Malha, plano: PlanoDaSecao) -> Desenho:
    """A seção que não é uma estação de um tubo."""
    retalhos = retalho.no_plano(malha, False)
    des = Desenho("cfd_malha")
    des.add(Tracado(tuple(em_pontos(plano.papel(linha)) for r in retalhos for linha in r.linhas)), *contorno(plano, retalhos))
    legenda(des, malha)
    des.notas += ["des.nota.cfd_secao_choke", "des.nota.cfd_malha_prevista"]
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
