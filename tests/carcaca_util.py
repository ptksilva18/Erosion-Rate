"""A CARCAÇA EXATA FEITA À PARTE, contra a qual as réguas medem a da malha e a que o grão encontra: tiras rígidas em hélice num duto com um trecho reto, uma
curva e outro trecho reto. Do programa só entram a linha que o fluido molha no corte (core/cfd/carcaca/linha.py), que tem as réguas dela, e um ponto da
parede da malha, que diz onde a primeira tira passa: a hélice em si não tem começo.

Uma tira passa em s_t = s_0 + q·P ± E·P·ψ/2π no ângulo ψ, contado do lado de fora da curva para a binormal. O corte dela fica no plano do eixo do duto e
desse ângulo, com a origem na linha de centro em s_t e o eixo na tangente ali:
    S(ψ, σ) = C(s_t) + t(s_t)·(x(σ) − x_t)/sen φ + (R + y(σ))·(cos ψ·f(s_t) + sen ψ·b),      tan φ = π·D_m/(E·P)
Um PONTO desenrola-se ao contrário: o ângulo dele no plano da tira sai de umas poucas voltas da conta, porque a curva torce pouco os planos."""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from core.cfd.carcaca.enrolado import FAIXA, VAO
from core.cfd.carcaca.malha_carcaca import MalhaComCarcaca
from core.geometria.camadas.tira import Tira
from tests.malha_casos import ALTURA_DA_TIRA, DUTO

R, RC = DUTO.d / 2.0, DUTO.mbr                                        # o raio do furo e o da curva [m]
MM = 1.0e-3


@dataclass
class Helice:
    malha: MalhaComCarcaca
    tira: Tira
    rc: float = RC                                                   # o raio da curva [m]
    origem: float = field(init=False)

    def __post_init__(self) -> None:
        linha, dom = self.malha.dominio.linha, self.malha.dominio
        self.s0, self.s1 = dom.s0_alvo, dom.s1_alvo
        self.c, self.t, n = (np.array(v) for v in (linha.ponto(self.s0), linha.tangente(self.s0), linha.normal((self.s0 + self.s1) / 2.0)))
        meio = (self.s1 - self.s0) / 2.0 / self.rc                                    # a normal do começo da curva: a do meio dela, rodada de volta
        self.n = math.cos(meio) * n + math.sin(meio) * np.array(linha.tangente((self.s0 + self.s1) / 2.0))
        self.b = np.cross(self.t, self.n)
        self.passo = self.tira.passo * MM
        em_volta = math.pi * (DUTO.d + ALTURA_DA_TIRA * MM)
        self.seno = em_volta / math.hypot(em_volta, self.tira.entradas * self.passo)
        # à direita no sentido de quem anda com o escoamento: de f para b, f × b = −n × b = −t
        self.por_radiano = (-1.0 if self.tira.sentido == "direita" else 1.0) * self.tira.entradas * self.passo / (2.0 * math.pi)
        self.contra = -1.0 if self.tira.frente == "alma" else 1.0                     # com a alma de frente, as cotas andam contra o escoamento
        self.molhada, self.meio = self.malha.enrolado.molde.vao.molhada, self.malha.lugar.meio_da_tira
        self.origem = 0.0
        self.origem = self._achar_a_origem()

    # ---- a linha de centro ---------------------------------------------------------------------------------------------------------------------------
    def triedro(self, s: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """(C, t, f) em cada s; f aponta para fora da curva."""
        na_curva = np.clip(s, self.s0, self.s1) - self.s0
        cos, sen = np.cos(na_curva / self.rc)[:, None], np.sin(na_curva / self.rc)[:, None]
        t, n = cos * self.t + sen * self.n, cos * self.n - sen * self.t
        return self.c + self.rc * (sen * self.t + (1.0 - cos) * self.n) + (s - self.s0 - na_curva)[:, None] * t, t, -n

    def lugar(self, pontos: np.ndarray) -> np.ndarray:
        """O s da linha de centro mais perto de cada um dos `pontos`."""
        ate = pontos - self.c
        s = np.arctan2(ate @ self.t, self.rc - ate @ self.n) * self.rc
        fim, t_fim, _f = self.triedro(np.array([self.s1]))
        return np.select([s < 0.0, s > self.s1 - self.s0], [self.s0 + ate @ self.t, self.s1 + (pontos - fim[0]) @ t_fim[0]], self.s0 + s)

    # ---- a parede ------------------------------------------------------------------------------------------------------------------------------------
    def superficie(self, q: np.ndarray, psi: np.ndarray, sigma: np.ndarray) -> np.ndarray:
        """S(ψ, σ) da tira q; `sigma` em mm."""
        c, t, f = self.triedro(self.origem + q * self.passo + self.por_radiano * psi)
        xy = self.molhada.linha.em(sigma)[0]
        fora = np.cos(psi)[:, None] * f + np.sin(psi)[:, None] * self.b
        return c + (self.contra * (xy[:, 0] - self.meio) / self.seno * MM)[:, None] * t + (R + xy[:, 1] * MM)[:, None] * fora

    def no_corte(self, pontos: np.ndarray, mais: int = 0) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """(as cotas (x, y) de cada um dos `pontos` no corte da tira mais perto dele, ou da que está `mais` tiras adiante [mm]; a tira; o ângulo ψ)."""
        s = self.lugar(pontos)
        c, _t, f = self.triedro(s)
        psi = np.arctan2((pontos - c) @ self.b, ((pontos - c) * f).sum(axis=1))
        q = np.round((s - self.origem - self.por_radiano * psi) / self.passo) + mais
        for _vez in range(8 if self.rc >= RC else 60):                # quanto mais a curva fecha, mais devagar ele chega
            c, t, f = self.triedro(self.origem + q * self.passo + self.por_radiano * psi)
            ate = pontos - c
            x, y = ate @ self.b, (ate * f).sum(axis=1)
            psi = psi + (np.arctan2(x, y) - psi + math.pi) % (2.0 * math.pi) - math.pi
        return np.stack([self.contra * (ate * t).sum(axis=1) * self.seno / MM + self.meio, (np.hypot(x, y) - R) / MM], axis=1), q, psi

    def distancia(self, pontos: np.ndarray, com_o_fundo: bool = False) -> np.ndarray:
        """A de cada um dos `pontos` à tira mais perto, no corte normal a ela [mm]. `com_o_fundo`: a parede do fundo segue para lá do bico, com a tira."""
        menor, perf = np.full(len(pontos), np.inf), self.molhada.perfil
        for mais in (-1, 0, 1):
            xy = self.no_corte(pontos, mais)[0]
            ate = self.molhada.linha.pe(xy)[0]
            no_fundo = com_o_fundo & (xy[:, 0] > perf.x_fundo) & (xy[:, 0] < perf.x_fundo + perf.fora)
            menor = np.minimum(menor, np.where(no_fundo, np.minimum(ate, np.abs(xy[:, 1] - perf.profundidade)), ate))
        return menor

    # ---- a origem ------------------------------------------------------------------------------------------------------------------------------------
    def da_parede(self) -> np.ndarray:
        """Os cantos das faces das tiras no alvo, menos as que ficam a um passo das pontas dele."""
        x = self.malha.enrolado
        quais = np.isin(x.parede[:, 2], (FAIXA, VAO)) & self.malha.avulsa_no_alvo & (x.parede[:, 3] == 0)
        pontos = self.malha.cantos_das_avulsas[quais].reshape(-1, 3)
        s, borda = self.lugar(pontos), 1.2 * self.passo
        return pontos[(s > self.s0 + borda) & (s < self.s1 - borda)]

    def _achar_a_origem(self) -> float:
        """Onde os cantos das faces ficam na parede: varre-se um passo, e aperta-se em volta do melhor lugar."""
        pontos = self.da_parede()[::23]

        def longe(origem: float) -> float:
            self.origem = origem
            return float(np.minimum(self.distancia(pontos, True), 0.5).mean())

        tentativas = self.s0 + self.passo * np.linspace(0.0, 1.0, 31)
        a = float(tentativas[int(np.argmin([longe(o) for o in tentativas]))])
        de, ate = a - self.passo / 30.0, a + self.passo / 30.0
        for _ in range(45):
            um, dois = de + (ate - de) * 0.382, de + (ate - de) * 0.618
            de, ate = (de, dois) if longe(um) < longe(dois) else (um, ate)
        return (de + ate) / 2.0
