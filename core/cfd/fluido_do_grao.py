"""O FLUIDO QUE O CENTRO DO GRÃO ENCONTRA junto da parede, para a conta das partículas.

O DEFEITO QUE ISTO TIRA. O solver faz o CENTRO do grão bater na parede. O centro de um grão de verdade para a meio diâmetro dela, r = d50/2.
Ao encostar na parede, o grão do solver encontra a velocidade do fluido na parede, que é zero, e a de um fluido que mal se move na camada
fina ali junto; o de verdade tem o centro onde o fluido já passa depressa. Num tubo deitado, o grão que o peso leva ao fundo quase para lá,
em vez de seguir com o fluido, e bate milhares de vezes sem sair do lugar. Zhang, McLaury e Shirazi (2009) mostraram os dois lados disto, o
choque a um raio da parede e o perfil da velocidade junto dela, e que sem eles aparecem choques que não existem.

O CONSERTO. A altura do grão do solver em cima da parede é a da SUPERFÍCIE do grão, e o centro dele está um raio acima. O fluido que ele
encontra à altura y é, então, o de verdade à altura
    η(y) = y + r·(1 − y/Y)
com Y a altura da última célula dos anéis da seção (core/cfd/secao_malha.py): o raio inteiro na parede, e nada no núcleo, em que a velocidade
muda pouco na distância de um raio. A malha fica como está, e com ela o lugar de cada choque; muda o campo que o solver das partículas lê: a
velocidade, k e ω de cada célula passam a ser os de η, e a velocidade na parede, a de η(0) = r. Num fundo de perna cega, a mesma conta ao
longo do tubo, com Y a altura da célula mais longe dele.

ENTRE DOIS CENTROS DE CÉLULA interpola-se no logaritmo da altura onde vale a lei de parede: a velocidade em ln y (ela é linear nele, na região
logarítmica), k e ω pelo logaritmo dos dois (ω cai com 1/y). Onde a parede é laminar, ou a primeira célula cai na subcamada viscosa, a
interpolação é linear em y.

ABAIXO DO CENTRO DA PRIMEIRA CÉLULA, à altura y_c, onde o raio cabe dentro dela, vale a lei de parede de que o solver tirou a tensão ali. Com
ν_w a viscosidade turbulenta que ele pôs na face (core/cfd/contorno.py) e y_c⁺ = C_µ^¼·√k·y_c/ν,
    U(y)/U(y_c) = o menor de (1 + ν_w/ν)·y/y_c, a subcamada viscosa com a tensão da face, e
                              1 + ln(y/y_c)/Λ,    Λ = ln(E·y_c⁺) = κ·y_c⁺/(1 + ν_w/ν), a região logarítmica
A rugosidade entra por ν_w, que a traz. A parte da velocidade perpendicular à parede cai com y.

O raio é um só, o do d50: os outros diâmetros ficam perto dele (C.8: o desvio padrão é um décimo).

NUMA QUINA DA PAREDE o que o solver faria com este campo não serve em dois lugares: a velocidade na aresta (core/cfd/quinas.py) e a aceleração
do fluido junto dela (core/cfd/aceleracao.py).
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np

from core.cfd import aceleracao, quinas, secao_malha
from core.cfd.aceleracao import Aceleracao
from core.cfd.contorno import C_MU, K, KAPPA
from core.cfd.malha_bloco import Malha, centro_das_celulas
from core.cfd.ordem_celulas import Lugares
from core.cfd.superficie import Superficie
from core.dnv.avisos import ErroEntrada


@dataclass(frozen=True)
class Visto:
    velocidade: np.ndarray                   # (células, 3), na ordem do solver [m/s]
    turbulencia: dict[str, np.ndarray]       # k e ω das células; vazio num escoamento laminar
    na_parede: np.ndarray                    # (faces, 3): a velocidade em cada face, na ordem de core/cfd/superficie.py [m/s]
    gradiente: np.ndarray                    # (faces, 3): da célula para a face, por metro da distância entre os centros [1/s]
    aceleracao: Aceleracao | None = None     # a do fluido; None onde a parede não tem quina, e o solver faz a conta dele


@dataclass(frozen=True)
class _Colunas:
    """As células empilhadas em cima de cada face da parede, a mais perto dela primeiro: (células, faces)."""

    altura: np.ndarray                       # a do centro de cada célula [m]; a da primeira, com o centro que o solver usa na lei de parede
    normal: np.ndarray                       # (faces, 3): para fora do fluido
    excesso: np.ndarray                      # (faces,): 1 + ν_w/ν
    lam: np.ndarray                          # (faces,): Λ; 1 onde ν_w é zero, e ali ele não entra em nada

    def das(self, quais: slice) -> _Colunas:
        return _Colunas(self.altura[:, quais], self.normal[quais], self.excesso[quais], self.lam[quais])

    def _entre(self, onde: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """(a célula de baixo, o peso da de cima) para a altura `onde` (faces,)."""
        a = np.clip((self.altura <= onde).sum(axis=0) - 1, 0, len(self.altura) - 2)
        baixo, cima = (np.take_along_axis(self.altura, (a + i)[None], axis=0)[0] for i in (0, 1))
        com_lei = self.excesso > 1.0
        return a, np.where(com_lei, np.log(onde / baixo) / np.log(cima / baixo), (onde - baixo) / (cima - baixo))

    def em(self, valores: np.ndarray, onde: np.ndarray, potencia: bool) -> np.ndarray:
        """Os `valores` das células (células, faces, …) à altura `onde`, que não fica abaixo do centro da primeira. `potencia`: pelo logaritmo
        deles onde vale a lei de parede."""
        a, peso = self._entre(onde)
        faces = np.arange(valores.shape[1])
        baixo, cima = valores[a, faces], valores[a + 1, faces]
        if potencia:
            pelo_log = np.exp((1.0 - peso) * np.log(baixo) + peso * np.log(cima))
            return np.where(self.excesso > 1.0, pelo_log, (1.0 - peso) * baixo + peso * cima)
        peso = peso.reshape(-1, *(1,) * (valores.ndim - 2))
        return (1.0 - peso) * baixo + peso * cima

    def na_parede(self, velocidade: np.ndarray, raio: float) -> np.ndarray:
        """A velocidade à altura `raio` (faces, 3)."""
        y_c, u_c = self.altura[0], velocidade[0]
        razao = raio / y_c
        lei = np.minimum(self.excesso * razao, np.where(self.excesso > 1.0, np.maximum(1.0 + np.log(razao) / self.lam, 0.0), np.inf))
        ao_longe = (u_c * self.normal).sum(axis=1, keepdims=True) * self.normal
        dentro = (u_c - ao_longe) * lei[:, None] + ao_longe * razao[:, None]
        return np.where((razao < 1.0)[:, None], dentro, self.em(velocidade, np.maximum(raio, y_c), False))


def _colunas(centros: np.ndarray, primeiras: np.ndarray, parede: np.ndarray, normal: np.ndarray, k: np.ndarray | None, nu_w: np.ndarray,
             nu: float, raio: float) -> _Colunas:
    """`centros` (células, faces, 3), a média dos vértices; `primeiras`, os vértices das que encostam na parede (faces, 8, 3); `parede`, `normal`
    (faces, 3); `k`, o da primeira célula, e `nu_w` (faces,)."""
    altura = ((parede - centros) * normal).sum(axis=2)
    altura[0] = ((parede - centro_das_celulas(primeiras)) * normal).sum(axis=1)
    if not raio < altura[-1].min():
        raise ErroEntrada("erro.cfd.grao_grande", raio=raio * 1.0e6, altura=float(altura[-1].min()) * 1.0e6)
    nu_w = np.maximum(nu_w, 0.0)                     # numa parede rugosa, o solver o deixa um pouco abaixo de zero na subcamada
    excesso, lam = 1.0 + nu_w / nu, np.ones(len(parede))
    if k is not None:
        lam = np.where(nu_w > 0.0, KAPPA * C_MU ** 0.25 * np.sqrt(k) * altura[0] / nu / excesso, 1.0)
    return _Colunas(altura, normal, excesso, lam)


def ver(malha: Malha, lugares: Lugares, parede: Superficie, velocidade: np.ndarray, turbulencia: Mapping[str, np.ndarray],
        nu_w: np.ndarray, nu: float, raio: float) -> Visto:
    """`velocidade` e `turbulencia`: os das células, na ordem do solver; `nu_w`: a viscosidade turbulenta em cada face da parede, na ordem de
    `parede` [m²/s]. ErroEntrada quando o grão é grande demais para o tubo."""
    volta, q = malha.secao.n_volta, secao_malha.quadrilateros(malha.secao)
    aneis = malha.secao.n_aneis - 1
    arrumados = {nome: lugares.em_ordem(malha, valores) for nome, valores in {"": velocidade, **turbulencia}.items()}
    centro, normal, nut = (parede.na_parede(valores) for valores in (parede.centros, parede.normais, nu_w))
    lados, fundos, d_lados, d_fundos, alturas = [], [], [], [], []                   # a velocidade nas faces, e o gradiente dela
    for i, tubo in enumerate(malha.tubos):
        pontos = tubo.secoes()
        meio = sum(pontos[:, canto] for canto in q.T) / 4.0
        meio = (meio[:-1] + meio[1:]) / 2.0                                          # (ao longo, da seção, 3)
        n, no_tubo = tubo.n_ao_longo, {nome: valores[i] for nome, valores in arrumados.items()}

        def em_colunas(valores: np.ndarray) -> np.ndarray:
            """Os dos anéis: (anel, faces do lado, …)."""
            por_anel = valores[:, :aneis * volta].reshape(n, aneis, volta, *valores.shape[2:])
            return np.moveaxis(por_anel, 1, 0).reshape(aneis, n * volta, *valores.shape[2:])

        do_lado = {nome: em_colunas(valores) for nome, valores in no_tubo.items()}
        k = no_tubo.get(K)
        encostadas = np.concatenate([pontos[:-1, q[:volta]], pontos[1:, q[:volta]]], axis=2).reshape(-1, 8, 3)
        colunas = _colunas(em_colunas(meio), encostadas, centro.lados[i].reshape(-1, 3), normal.lados[i].reshape(-1, 3),
                           None if k is None else do_lado[K][0], nut.lados[i].ravel(), nu, raio)
        na_face = colunas.na_parede(do_lado[""], raio).reshape(n, volta, 3)
        for nome, valores in do_lado.items():
            novos = _deslocar(colunas, valores, raio, potencia=nome != "")
            no_tubo[nome] = no_tubo[nome].copy()
            no_tubo[nome][:, :aneis * volta] = np.moveaxis(novos.reshape(aneis, n, volta, *valores.shape[2:]), 0, 1).reshape(
                n, aneis * volta, *valores.shape[2:])
        if tubo.cego:                                                                # ao longo do tubo, a partir do fundo
            encostadas = np.concatenate([pontos[-2, q], pontos[-1, q]], axis=1)
            colunas_do_fundo = _colunas(meio[::-1], encostadas, centro.fundos[i], normal.fundos[i], None if k is None else k[-1],
                                        nut.fundos[i], nu, raio)
            ao_contrario = {nome: valores[::-1] for nome, valores in no_tubo.items()}
            fundos.append(colunas_do_fundo.na_parede(ao_contrario[""], raio))
            no_tubo = {nome: _deslocar(colunas_do_fundo, valores, raio, potencia=nome != "")[::-1] for nome, valores in ao_contrario.items()}
            na_face = _deslocar(colunas_do_fundo.das(slice(volta)), na_face[::-1], raio, potencia=False)[::-1]
            d_fundos.append((fundos[-1] - no_tubo[""][-1]) / colunas_do_fundo.altura[0][:, None])
        lados.append(na_face.reshape(-1, 3))
        alturas.append(colunas.altura[0])
        d_lados.append((lados[-1] - no_tubo[""][:, :volta].reshape(-1, 3)) / colunas.altura[0][:, None])
        for nome, valores in no_tubo.items():
            arrumados[nome][i] = valores
    na_parede, gradiente, fluida = np.concatenate([*lados, *fundos]), np.concatenate([*d_lados, *d_fundos]), None
    encontros = quinas.encontros(malha)
    if encontros:
        por_tubo = aceleracao.calcular(malha, parede, arrumados[""], na_parede, raio, encontros)
        fluida = Aceleracao(lugares.no_solver(por_tubo.celulas), por_tubo.parede)
        _nas_arestas(malha, parede, encontros, na_parede, gradiente, np.concatenate(alturas))
    prontos = {nome: lugares.no_solver(valores) for nome, valores in arrumados.items()}
    return Visto(prontos.pop(""), prontos, na_parede, gradiente, fluida)


def _nas_arestas(malha: Malha, parede: Superficie, encontros: list[quinas.Encontro], na_parede: np.ndarray, gradiente: np.ndarray,
                 altura: np.ndarray) -> None:
    """Põe nas faces dos dois lados de cada quina a velocidade que não atravessa nenhuma das duas (core/cfd/quinas.py), e acerta o gradiente."""
    volta = malha.secao.n_volta
    comeco = np.cumsum([0, *(tubo.n_ao_longo * volta for tubo in malha.tubos)])
    novas = []
    for encontro in encontros:
        a, b = (comeco[x.tubo] + x.camada * volta + x.na_secao[encontro.a.na_secao < volta] for x in (encontro.a, encontro.b))
        vira = quinas.angulo(parede.normais[a], parede.normais[b]) > 0.0
        a, b = a[vira], b[vira]
        novas.append((a, b, quinas.sem_atravessar((na_parede[a] + na_parede[b]) / 2.0, parede.normais[a], parede.normais[b])))
    for a, b, nova in novas:
        for faces in (a, b):
            gradiente[faces] += (nova - na_parede[faces]) / altura[faces][:, None]
            na_parede[faces] = nova


def _deslocar(colunas: _Colunas, valores: np.ndarray, raio: float, potencia: bool) -> np.ndarray:
    """Cada célula com o valor de η (o docstring do módulo)."""
    y = colunas.altura
    eta = y + raio * (1.0 - y / y[-1])
    return np.stack([colunas.em(valores, e, potencia) for e in eta])
