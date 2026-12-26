"""ONDE FICA CADA PONTO da carcaça (core/cfd/carcaca/enrolado.py) num tubo de linha de centro qualquer.

CADA TIRA É RÍGIDA no corte: numa curva ela não se deforma, acompanha a linha de centro, e quem muda é o vão entre ela e a seguinte. Em cada passo κ em
volta, o corte de uma tira é o do molde posto no plano que passa pelo eixo do duto, com a origem no lugar dela da linha de centro:

    P(x, y) = C(s_t) + t(s_t)·(x − x_t)/sen φ_h + (D/2 + y)·e_r(s_t, κ),       s_t = s(c) + x_t/sen φ_h

com x_t o meio da tira, c = e·m + κ/N a coluna em que ela começa, contada sem arredondar, s(c) o lugar dela pelo passo da carcaça ali
(core/cfd/carcaca/passo.py) e φ_h o ângulo da hélice, que estica ao longo do duto o que o corte normal mede. Numa curva o vão abre no extradorso e fecha no
intradorso, em volta do que o passo da linha de centro dá: é o que a geometria faz com uma carcaça que acompanha o duto sem escorregar. A conta não sabe se
o vão passou da folga que o intertravamento deixa, e por isso ele se confere (`folgas`).

OS PONTOS DO VÃO andam com a média das duas tiras dele, pelo peso w do molde; os da parede ficam na de cada uma. Os da parede do fundo escorregam por ela:
do lugar que a média dá, conta só o x.

ACIMA DA BOCA e das camadas as linhas da malha são retas, até o ponto do tubo no encontro com o miolo.

JUNTO DAS PONTAS a parede vai do furo liso à carcaça: P = (1 − λ)·P_liso + λ·P_carcaça, com λ = 3·x² − 2·x³ e x de 0 a 1 ao longo da passagem.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from functools import cached_property

import numpy as np

from core.cfd import secao_malha
from core.cfd.carcaca.enrolado import Enrolado
from core.cfd.carcaca.passo import Passo
from core.cfd.malha_tubo import Tubo

MM = 1.0e-3


@dataclass(frozen=True)
class Tiras:
    """O referencial de algumas tiras num passo em volta cada uma."""

    centro: np.ndarray                # (n, 3) [m]
    ao_longo: np.ndarray              # (n, 3): para onde x cresce
    para_fora: np.ndarray             # (n, 3)
    curvatura: np.ndarray             # (n, 3): a da linha de centro ali, para o centro da curva [1/m]
    seno: np.ndarray                  # (n,): sen φ_h
    meio: float                       # x_t [mm]

    def pontos(self, x: np.ndarray, r: np.ndarray) -> np.ndarray:
        """`x` do molde [mm] e `r` do eixo do duto [m]: (n, p) ou (1, p) → (n, p, 3)."""
        ao_longo = (x - self.meio) / self.seno[:, None] * MM
        return self.centro[:, None] + ao_longo[..., None] * self.ao_longo[:, None] + r[..., None] * self.para_fora[:, None]

    def no_molde(self, pontos: np.ndarray) -> np.ndarray:
        """O x [mm] de cada um dos `pontos` (n, p, 3)."""
        return ((pontos - self.centro[:, None]) * self.ao_longo[:, None]).sum(axis=2) * self.seno[:, None] / MM + self.meio


@dataclass(frozen=True)
class Lugar:
    enrolado: Enrolado
    tubo: Tubo                        # com as estações da caixa nas colunas, menos as `liso` de cada ponta
    passo: Passo

    # ---- as medidas ------------------------------------------------------------------------------------------------------------------------------------
    @cached_property
    def raio(self) -> float:
        """O do furo [m]."""
        return float(self.tubo.raios[self.enrolado.encaixe.k0])

    @cached_property
    def _tiras_no_zero(self) -> float:
        """As tiras até onde a coluna zero estaria, se a caixa não tivesse as `liso` da ponta."""
        liso = self.enrolado.encaixe.liso
        return float(self.passo.tiras(self._estacoes[liso])) - self.sinal * liso / self.enrolado.m

    @cached_property
    def _estacoes(self) -> np.ndarray:
        """(K + 1,): o s de cada uma da caixa, da ponta em que as colunas começam [m]."""
        x = self.enrolado.encaixe
        s = self.tubo.estacoes[x.k0:x.k0 + x.estacoes + 1]
        return s[::-1] if x.ao_contrario else s

    @property
    def sinal(self) -> float:
        return -1.0 if self.enrolado.encaixe.ao_contrario else 1.0

    @cached_property
    def meio_da_tira(self) -> float:
        """x_t [mm]"""
        m = self.enrolado.molde
        return float(m.moldura[0, 0, 0] + m.moldura[m.n_faixa, 0, 0]) / 2.0

    @cached_property
    def comeco(self) -> float:
        """Quanto a origem do molde fica atrás da primeira coluna [mm, no corte]: o que deixa as colunas, na borda das camadas, em média nas estações."""
        borda = self.enrolado.molde.moldura[:, -1, 0]
        passo = self.enrolado.molde.vao.molhada.perfil.p
        return float(np.mean(borda[:-1] - passo * np.arange(self.enrolado.m) / self.enrolado.m))

    def s(self, coluna: np.ndarray) -> np.ndarray:
        """O da linha de centro em que está uma coluna, contada sem arredondar [m]."""
        return self.passo.s(self._tiras_no_zero + self.sinal * coluna / self.enrolado.m)

    def _coluna(self, kappa: np.ndarray, e: np.ndarray) -> np.ndarray:
        return e * self.enrolado.m + kappa / self.enrolado.passos

    def _direcoes(self, kappa: np.ndarray) -> np.ndarray:
        x = self.enrolado.encaixe
        if np.issubdtype(kappa.dtype, np.inexact):                 # entre dois passos
            angulo = 2.0 * math.pi * x.giro * kappa / x.n_volta
            return np.stack([np.cos(angulo), np.sin(angulo)], axis=1)
        return secao_malha.forma(self.tubo.secao).direcoes[x.giro * kappa % x.n_volta]

    def _triedros(self, s: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """(o triedro, a curvatura) em cada `s`; numa tira que a ponta da caixa corta, os do último lugar da linha."""
        unicos, onde = np.unique(np.clip(s, 0.0, self.tubo.varredura.linha.comprimento), return_inverse=True)
        return self.tubo.varredura.triedros(unicos)[onde], self.tubo.varredura.curvaturas(unicos)[onde]

    def tiras(self, kappa: np.ndarray, e: np.ndarray) -> Tiras:
        s = self.s(self._coluna(kappa, e))
        seno = self.passo.seno(s)
        tri, curvatura = self._triedros(s + self.sinal * (self.meio_da_tira - self.comeco) / seno * MM)
        d = self._direcoes(kappa)
        return Tiras(tri[:, 0], self.sinal * tri[:, 1], d[:, :1] * tri[:, 2] + d[:, 1:] * tri[:, 3], curvatura, seno, self.meio_da_tira)

    def avanco(self, kappa: np.ndarray, e: np.ndarray) -> np.ndarray:
        """Quanto a hélice de cada uma anda ao longo do duto por radiano em volta dele [m]."""
        return self.passo.entradas * self.passo.em(self.s(self._coluna(kappa, e))) / (2.0 * math.pi)

    def onde(self, kappa: np.ndarray, e: np.ndarray) -> np.ndarray:
        """O s da linha de centro em que cada tira começa [m]."""
        return self.s(self._coluna(kappa, e))

    def folgas(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """(κ, e, a folga do vão à frente da tira [mm]) em cada passo do vão."""
        x, perf = self.enrolado.encaixe, self.enrolado.molde.vao.molhada.perfil
        kappa = np.concatenate([np.arange(a, b + 1) for a, b in self.enrolado.do_vao.tolist()])
        e = np.repeat(np.arange(x.entradas), self.enrolado.do_vao[:, 1] - self.enrolado.do_vao[:, 0] + 1)
        uma, outra = self._as_duas(kappa, e)
        # os dois lados do vão na face de dentro
        ate_o_gancho = uma.no_molde(outra.pontos(np.zeros((1, 1)), np.array([[self.raio]])))[:, 0]
        return kappa, e, ate_o_gancho - (perf.p - perf.folga)

    def _as_duas(self, kappa: np.ndarray, e: np.ndarray) -> tuple[Tiras, Tiras]:
        """A tira e a que vem à frente dela."""
        x = self.enrolado.encaixe
        volta = e == x.entradas - 1
        return self.tiras(kappa, e), self.tiras(kappa + x.n_volta * volta, np.where(volta, 0, e + 1))

    # ---- os pontos -------------------------------------------------------------------------------------------------------------------------------------
    def _pelo_molde(self, kappa: np.ndarray, e: np.ndarray, nos: np.ndarray, peso: np.ndarray, do_fundo: np.ndarray) -> np.ndarray:
        """(n, p, 3): os pontos `nos` (p, 2) do molde no corte de cada tira."""
        uma, outra = self._as_duas(kappa, e)
        passo = self.enrolado.molde.vao.molhada.perfil.p
        x, r = nos[None, :, 0], self.raio + MM * nos[None, :, 1]
        saida = uma.pontos(x, r)
        quais = np.flatnonzero(peso != 0.0)
        w = peso[quais, None]
        saida[:, quais] = (1.0 - w) * saida[:, quais] + w * outra.pontos(x[:, quais] - passo, r[:, quais])
        quais = quais[do_fundo[quais] != 0.0]
        ali = uma.no_molde(saida[:, quais])
        f = do_fundo[quais, None]
        saida[:, quais] = (1.0 - f) * saida[:, quais] + f * uma.pontos(ali, np.broadcast_to(r[:, quais], ali.shape))
        return saida

    def novos(self, caixa: np.ndarray) -> np.ndarray:
        """(n_novos, 3) [m], na numeração de Enrolado, com nan nos que nenhuma célula usa. `caixa` (K + 1, n_fora + 1, n_volta, 3): os do tubo."""
        x, t = self.enrolado, self.enrolado.encaixe
        a, b = x.kappas
        saida = np.full((x.n_novos, 3), np.nan)
        moldura = saida[:x.n_da_moldura].reshape(b - a + 1, t.entradas, x.m, t.n_fora, 3)
        for e in range(t.entradas):
            moldura[:, e] = self._da_moldura(np.arange(a, b + 1), e, caixa)
            de, ate = x.do_vao[e]
            kappa = np.arange(de, ate + 1)
            r, novos = x.molde.recheio, np.flatnonzero(x.molde.recheio.na_moldura[:, 0] < 0)
            inicio = x.n_da_moldura + int((x.do_vao[:e, 1] - x.do_vao[:e, 0] + 1).sum()) * len(novos)
            saida[inicio:inicio + len(kappa) * len(novos)] = self._pelo_molde(kappa, np.full(len(kappa), e), r.nos[novos], r.peso[novos],
                                                                              r.do_fundo[novos]).reshape(-1, 3)
        return saida

    def _formada(self, coluna: np.ndarray) -> np.ndarray:
        """λ do docstring do módulo; `coluna`: contada sem arredondar."""
        x = self.enrolado.encaixe
        na_passagem = np.clip((np.minimum(coluna, x.estacoes - coluna) - x.liso) / (x.passagem - 1), 0.0, 1.0)
        return na_passagem * na_passagem * (3.0 - 2.0 * na_passagem)

    def formada(self, coluna: np.ndarray) -> np.ndarray:
        """Se a parede numa `coluna`, contada sem arredondar, já tem a forma das tiras."""
        return self._formada(coluna) == 1.0

    def e_carcaca(self, kappa: np.ndarray, e: np.ndarray, j: np.ndarray) -> np.ndarray:
        """Se a face da parede de κ a κ + 1 e da coluna j à j + 1 já tem a forma da tira."""
        coluna = self._coluna(kappa, e) + j
        return self.formada(coluna) & self.formada(coluna + 1.0 + 1.0 / self.enrolado.passos)

    def _da_moldura(self, kappa: np.ndarray, e: int, caixa: np.ndarray) -> np.ndarray:
        """(κ, colunas, fileiras, 3); nan nos que são do tubo."""
        x, t, molde = self.enrolado, self.enrolado.encaixe, self.enrolado.molde
        j = np.arange(x.m)
        q = x.coluna(kappa[:, None], np.int64(e), j)
        saida = np.full((len(kappa), x.m, t.n_fora, 3), np.nan)
        quais = np.flatnonzero(((q > 0) & (q < t.estacoes)).any(axis=1))
        kappa, q = kappa[quais], q[quais]
        fileiras = x.n_camadas + 1
        nos = molde.moldura[:-1].reshape(-1, 2)
        peso = np.repeat(molde.peso[:-1], fileiras)
        em_baixo = self._pelo_molde(kappa, np.full(len(kappa), e), nos, peso, np.zeros(len(nos))).reshape(len(kappa), x.m, fileiras, 3)
        coluna = self._coluna(kappa, np.int64(e))[:, None] + j
        da_ponta, lam = np.minimum(coluna, t.estacoes - coluna), self._formada(coluna)
        i, k = np.nonzero(lam < 1.0)
        parte = lam[i, k][:, None, None]
        em_baixo[i, k] = (1.0 - parte) * self._no_furo(kappa[i], coluna[i, k], q[i, k], da_ponta[i, k]) + parte * em_baixo[i, k]
        z = secao_malha.profundidades(self.tubo.secao.h1, self.tubo.secao.crescimento, t.n_fora)
        v = ((z[fileiras - 1:-1] - z[fileiras - 1]) / (z[-1] - z[fileiras - 1]))[:, None]
        estacao = np.clip(q, 0, t.estacoes)
        do_miolo = caixa[t.estacoes - estacao if t.ao_contrario else estacao, t.n_fora, (t.giro * kappa % t.n_volta)[:, None]]
        prontos = np.concatenate([em_baixo[:, :, :-1], (1.0 - v) * em_baixo[:, :, -1:] + v * do_miolo[:, :, None]], axis=2)
        prontos[(q <= 0) | (q >= t.estacoes)] = np.nan
        saida[quais] = prontos
        return saida

    def _no_furo(self, kappa: np.ndarray, coluna: np.ndarray, q: np.ndarray, da_ponta: np.ndarray) -> np.ndarray:
        """(n, fileiras, 3): as camadas num furo liso. Junto da ponta a coluna está na estação dela; longe, no lugar que não salta."""
        peso = np.clip(da_ponta / self.enrolado.encaixe.liso, 0.0, 1.0)
        tri, _curvatura = self._triedros(np.interp(q + peso * (coluna - q), np.arange(len(self._estacoes)), self._estacoes))
        d = self._direcoes(kappa)
        z = secao_malha.profundidades(self.tubo.secao.h1, self.tubo.secao.crescimento, self.enrolado.n_camadas)
        return tri[:, None, 0] + (self.raio - z)[None, :, None] * (d[:, :1] * tri[:, 2] + d[:, 1:] * tri[:, 3])[:, None]

