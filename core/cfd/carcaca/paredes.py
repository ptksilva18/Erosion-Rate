"""A CARCAÇA COMO PAREDE para o grão (core/cfd/livre/meio.py): a altura e a normal exatas, as da linha que o fluido molha (core/cfd/carcaca/linha.py), em cada
célula em cima de uma tira a que o maior grão encostado nela ainda chega.

DE UM PONTO À LINHA. No plano que passa pelo ponto e pelo eixo do duto, x é o que se anda ao longo do duto do lugar da tira até ele, vezes sen φ_h, e y o
raio dele menos o do furo: são as cotas dele no corte da tira. A distância à linha, d, e a normal dela ali, (n_x, n_y), são as desse plano, em que
m = n_x·sen φ_h·t + n_y·e_r é quanto d muda. A superfície é a linha levada pela hélice, e ao dar uma volta no ângulo κ o pé, a z do lugar da tira e ao raio ρ,
anda
    T = A·[(1 − ρ·k·e_r)·t + z·k] + ρ·e_κ,        A o avanço da hélice por radiano, k a curvatura da linha de centro
A distância não muda quando se anda com ela: o que falta a m é só a parte em volta do duto, e com ela a normal é a da superfície e a distância, a até ela,
    g = m − (m·T)/(T·e_κ)·e_κ,        n = g/|g|,        a até a parede = d/|g|
Num duto reto e no raio médio da tira |g| é 1. O que se deixa é da ordem de d², e o maior grão é muito menor que o duto.
Os cantos de uma célula estão em planos em que a malha põe a tira, e as cotas deles são as do molde ao arredondamento; o centro e o miolo ficam entre dois
desses planos, e a tira deles é a do meio, levada pelo ângulo que falta: ao dar ε na hélice ela anda A·ε·[(1 − ρ·k·e_r)·t + z·k], e é isso que se desconta.

A PAREDE E A FACE PLANA. Entre os dois planos a face da malha é uma corda, e a parede de verdade passa dela D/2·(1 − cos(π/n)), com n as faces em volta. Na
face de dentro passa para longe do fluido, e a altura é a até a parede, como num tubo (core/cfd/meio_do_grao.py). No alto do gancho, que olha para fora do
duto, passa para dentro das células, e junto do bico elas são mais baixas que isso: ali a altura é a até a face plana. É sempre a maior das duas, e onde a
parede vira de um lado para o outro as duas são iguais.

A LINHA TODA DA TIRA conta em cada célula, e não só o trecho debaixo dela: numa dobra a distância passa de um lado ao outro sem salto. As faces da passagem
do furo liso à carcaça, as da tampa, as dos planos em que o vão começa e acaba e as da ponta do bico não têm forma conhecida: ficam com a das pilhas.
"""
from __future__ import annotations

import math

import numpy as np

from core.cfd.carcaca.enrolado import FAIXA, VAO
from core.cfd.carcaca.lugar import MM, Tiras
from core.cfd.carcaca.malha_carcaca import MalhaComCarcaca
from core.cfd.carcaca.molde import TIRA
from core.cfd.livre import pilhas
from core.cfd.livre.meio import CENTRO, Exatas, MalhaDeHexaedros
from core.cfd.livre.pilhas import Camada
from core.cfd.meio_do_grao import RENTE
from core.dnv.avisos import ErroEntrada


class _DasTiras:
    """As tiras embaixo de algumas faces da parede: nos dois passos da célula e no meio deles."""

    def __init__(self, malha: MalhaComCarcaca, kappa: np.ndarray, e: np.ndarray, da_seguinte: np.ndarray) -> None:
        x, lugar = malha.enrolado.encaixe, malha.lugar
        volta = da_seguinte & (e == x.entradas - 1)
        self.kappa = kappa + x.n_volta * volta
        self.e = np.where(volta, 0, e + da_seguinte)
        self.lugar, self.gira = lugar, x.giro * lugar.sinal
        self.dos_lados = [lugar.tiras(self.kappa + mais, self.e) for mais in (0, 1)]
        self.no_meio = lugar.tiras(self.kappa + 0.5, self.e)
        self.cos_da_corda = math.cos(math.pi / x.n_volta)
        self.avanco = lugar.avanco(self.kappa + 0.5, self.e)

    def medir(self, tiras: Tiras, quais: np.ndarray, pontos: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """(a altura [m], a normal para fora do fluido) dos `pontos` (n, 3), cada um em cima da tira da face `quais`."""
        t, r, curva = tiras.ao_longo[quais], tiras.para_fora[quais], tiras.curvatura[quais]
        em_volta = self.gira * np.cross(t, r)
        ate = pontos - tiras.centro[quais]
        no_raio, de_lado = (ate * r).sum(axis=1), (ate * em_volta).sum(axis=1)
        angulo = np.arctan2(de_lado, no_raio)
        seno = tiras.seno[quais]
        # a tira ali é a do plano levada pelo ângulo que falta: o lugar dela na linha de centro anda, e com a curva a direção também
        anda, z = self.avanco[quais] * angulo, (ate * t).sum(axis=1)
        x = (z - anda * (1.0 - (ate * curva).sum(axis=1))) * seno / MM + tiras.meio
        raio = np.hypot(no_raio, de_lado) - anda * z * (curva * r).sum(axis=1)
        d, normal = self._ate_a_linha(x, raio)
        if tiras is self.no_meio:
            na_corda, da_corda = self._ate_a_linha(x, no_raio / self.cos_da_corda)
            maior = na_corda > d
            d[maior], normal[maior], raio[maior] = na_corda[maior], da_corda[maior], no_raio[maior] / self.cos_da_corda
        cos, sen = np.cos(angulo)[:, None], np.sin(angulo)[:, None]
        r, em_volta = cos * r + sen * em_volta, cos * em_volta - sen * r
        # a parte em volta do duto: o pé anda na hélice, e a distância não muda
        no_plano = (normal[:, 0] * seno)[:, None] * t + normal[:, 1:] * r
        rho, z = raio - d * normal[:, 1] * MM, (x - d * normal[:, 0] - tiras.meio) / seno * MM
        anda = self.avanco[quais, None] * ((1.0 - rho * (curva * r).sum(axis=1))[:, None] * t + z[:, None] * curva) + rho[:, None] * em_volta
        total = no_plano - ((no_plano * anda).sum(axis=1) / (em_volta * anda).sum(axis=1))[:, None] * em_volta
        tamanho = np.linalg.norm(total, axis=1)
        return d / tamanho * MM, -total / tamanho[:, None]

    def _ate_a_linha(self, x: np.ndarray, r: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """A distância [mm] e a normal, no corte, do ponto que está a `x` [mm] e ao raio `r` [m]."""
        return self.lugar.enrolado.molde.vao.molhada.linha.distancia(np.stack([x, (r - self.lugar.raio) / MM], axis=1))


def _faces(malha: MalhaComCarcaca) -> tuple[np.ndarray, _DasTiras]:
    """(as faces das avulsas que são de uma tira já formada, as tiras delas)."""
    x = malha.enrolado
    n, recheio = len(x.da_moldura), x.molde.recheio
    celula, _face, parte, pedaco, _camadas = x.parede.T
    faixa = np.flatnonzero(parte == FAIXA)
    k, e, j, _r = x.da_moldura[celula[faixa]].T
    formada = malha.lugar.e_carcaca(k, e, j)
    vao = np.flatnonzero((parte == VAO) & (pedaco == TIRA))
    seguinte = np.tile(recheio.da_seguinte, len(x.do_recheio) // len(recheio.quadrilateros))[pedaco[parte == VAO] == TIRA]
    k_v, e_v, _q = x.do_recheio[celula[vao] - n].T
    return (np.concatenate([faixa[formada], vao]),
            _DasTiras(malha, np.concatenate([k[formada], k_v]), np.concatenate([e[formada], e_v]),
                      np.concatenate([np.zeros(int(formada.sum()), dtype=bool), seguinte])))


def exatas(m: MalhaDeHexaedros, malha: MalhaComCarcaca, raio_maximo: float) -> Exatas:
    quais, tiras = _faces(malha)
    primeira = len(m.encostadas) - len(malha.enrolado.parede)
    linha = np.empty(len(m.encostadas), dtype=np.int64)                      # a de cada face entre as de `quais`
    linha[primeira + quais] = np.arange(len(quais))
    avesso, alcance, partes, n = malha.enrolado.do_avesso, (1.0 + RENTE) * raio_maximo, [], 1
    camada = pilhas.primeira(m.encostadas)
    camada = Camada(*(x[primeira + quais] for x in (camada.faces, camada.celula, camada.embaixo, camada.em_cima)))
    while len(camada.faces):
        f, nos = camada.faces, m.celulas[camada.celula]
        altura, normal, linhas = np.empty((len(f), CENTRO + 1)), np.empty((len(f), CENTRO + 1, 3)), np.arange(len(f))[:, None]
        for canto in range(CENTRO):
            lado = tiras.dos_lados[int((canto < 4) == avesso)]
            altura[:, canto], normal[:, canto] = tiras.medir(lado, linha[f], m.pontos[nos[:, canto]])
        if n == 1:
            altura[linhas, camada.embaixo] = 0.0
        altura[:, CENTRO], normal[:, CENTRO] = tiras.medir(tiras.no_meio, linha[f], m.tetra.centros[camada.celula])
        do_centro, _normal = tiras.medir(tiras.no_meio, linha[f], m.poliedros.centros[camada.celula])
        partes.append(Exatas(camada.celula, f, altura, normal, do_centro))
        # em cima de uma dobra o meio da face de cima fica mais perto dela que os cantos
        no_meio, _normal = tiras.medir(tiras.no_meio, linha[f], m.pontos[nos[linhas, camada.em_cima]].mean(axis=1))
        no_alto = np.minimum(np.take_along_axis(altura, camada.em_cima, axis=1).min(axis=1), no_meio)
        acaba = m.encostadas.camadas[f] <= n
        if np.any(acaba & (no_alto < raio_maximo)):
            raise ErroEntrada("erro.cfd.grao_grande", raio=raio_maximo * 1.0e6, altura=float(no_alto[acaba].min()) * 1.0e6)
        camada, n = pilhas.seguinte(camada, np.flatnonzero((no_alto < alcance) & ~acaba), m.celulas, m.vizinhas), n + 1
    return Exatas(*(np.concatenate([getattr(p, campo) for p in partes]) for campo in Exatas.__dataclass_fields__))
