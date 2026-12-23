"""Os COMPRIMENTOS do domínio: quanto tubo antes do alvo, para o escoamento e a areia chegarem prontos, e quanto depois,
para a saída não mexer no alvo. Cada termo sai com o valor e a origem, para o usuário ver de onde vem.

A MONTANTE. O mínimo é o maior de dois termos; o usuário pode pedir mais (ou menos, com aviso):
  1. a distância de reciclagem L_rec, em que a entrada copia o perfil de um plano L_rec adiante, com a vazão do caso imposta,
     até ele não mudar mais, e a FOLGA de tubo reto entre esse plano e o primeiro componente. Até o componente só pode haver
     tubo reto (core/cfd/recorte.py cuida disso);
  2. a relaxação da partícula L_p = U·t: o tempo t em que a diferença w entre a velocidade do fluido e a da partícula cai
     de U (a partícula solta parada, o pior caso) para U·e^(−N), com U a velocidade da mistura no tubo.

O tempo t. Com o arrasto de Schiller e Naumann (1933), C_D = 24/Re_p·(1 + 0.15·Re_p^0.687) até Re_p = 1000,
     dw/dt = −(w/τ)·(1 + 0.15·Re_p^0.687),    τ = ρ_p·d²/(18·μ),    Re_p = ρ·w·d/μ
que se integra na forma fechada (y = w/w0, m = 0.687, B = 0.15·Re_p0^m):
     t = τ·∫ dy/[y·(1 + B·y^m)] = τ·{N + (1/m)·ln[(1 + B·e^(−N·m))/(1 + B)]}
Acima de Re_p = 1000, C_D = 0.44 (o regime de Newton): dw/dt = −k·w², k = (3/4)·(ρ/ρ_p)·(0.44/d), e
     t = (1/w_final − 1/w_inicial)/k
até w = 1000·μ/(ρ·d), onde a primeira forma continua. L_p = U·t é um teto: a partícula, mais lenta que o fluido o tempo
todo, anda menos que isso até lá. ρ e μ são os da mistura, os mesmos da conta da base (o programa tem um fluido só).

A FOLGA. Um componente mexe no escoamento antes dele, e um plano copiado ali devolveria essa distorção à entrada, que a
traria de volta ao plano: a conta converge, num escoamento que não é o de um tubo longo. A perturbação da pressão é uma soma
de modos do tubo que caem para montante como e^(−2·j·x/D), com j os zeros da derivada das funções de Bessel; o que mais demora
a cair, o de uma curva, tem j = 1.8412. Ele está a 2.5 % em 1·D e a 0.06 % em 2·D. A medida, com o solver, está no BUGS.md §42:
sem folga, o atrito na entrada de uma curva sai 35 % acima do de um tubo longo, e a tensão média nela, 19 % acima; com
FOLGA_D, ela fica a 0.06 % da que se mede com 3·D.

A JUSANTE. O piso é L_JUSANTE_D diâmetros para todo componente (a decisão D5 do plano). A literatura dá cerca de 10·D para
o perfil depois de uma curva de 90° voltar a ser simétrico, e outros medem que ainda não voltou de todo: é um ponto de
partida, e quem decide é o teste de refluxo na saída, depois da simulação (a etapa F3).

SÓ PARA COMPARAR. O comprimento de entrada de um escoamento turbulento sem reciclagem (Bhatti e Shah, 1987):
     L_h = 1.359·D·Re_D^(1/4)
Ele não decide nada; só mede se um componente deixado de fora está perto demais da entrada. Abaixo de Re_D = 4000 o
escoamento não é turbulento de todo e ele não vale: sai None, com aviso.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from core.cfd.caso_cfd import CasoCFD
from core.dnv.avisos import Aviso, exigir_positivo

EXPOENTE = 0.687            # o m de Schiller e Naumann
COEFICIENTE = 0.15
RE_NEWTON = 1000.0
CD_NEWTON = 0.44
RE_TURBULENTO = 4000.0
L_JUSANTE_D = 10.0          # o piso a jusante, igual para todo componente [D]
FOLGA_D = 2.0               # o tubo reto entre o plano copiado e o primeiro componente [D]


@dataclass(frozen=True)
class Comprimentos:
    d: float                    # o diâmetro que dá a unidade D [m]
    u: float                    # a velocidade da mistura [m/s]
    re_d: float                 # Reynolds do tubo
    re_p: float                 # Reynolds da partícula solta parada
    tau: float                  # a constante de tempo de Stokes [s]
    tempo: float                # o tempo de relaxação com o arrasto corrigido [s]
    l_reciclo: float            # [m], como os outros
    l_folga: float              # o tubo reto depois do plano copiado
    l_particula: float
    l_minimo: float             # o maior dos dois
    l_montante: float           # o que vale: o pedido, ou o mínimo
    l_piso: float               # o piso a jusante
    l_jusante: float            # o que vale: o pedido, ou o piso
    l_desenvolvimento: float | None   # Bhatti e Shah; None fora do regime turbulento
    avisos: tuple[Aviso, ...] = ()

    @property
    def l_reto(self) -> float:
        """O tubo reto que a entrada reciclada precisa, da entrada ao primeiro componente."""
        return self.l_reciclo + self.l_folga


def tempo_relaxacao(n: float, u: float, rho: float, mu: float, d_p: float, rho_p: float) -> float:
    """O tempo [s] em que a diferença de velocidade cai de `u` para u·e^(−n) (o docstring do módulo)."""
    tau = rho_p * d_p * d_p / (18.0 * mu)
    re0 = rho * u * d_p / mu
    tempo = 0.0
    if re0 > RE_NEWTON:
        k = 0.75 * (rho / rho_p) * CD_NEWTON / d_p
        n_newton = min(n, math.log(re0 / RE_NEWTON))   # quanto da queda acontece no regime de Newton
        tempo = math.expm1(n_newton) / (k * u)         # 1/w_final − 1/u = (e^n − 1)/u
        if n <= n_newton:
            return tempo
        n, re0 = n - n_newton, RE_NEWTON
    b = COEFICIENTE * re0 ** EXPOENTE
    return tempo + tau * (n + (math.log1p(b * math.exp(-n * EXPOENTE)) - math.log1p(b)) / EXPOENTE)


def calcular(cfd: CasoCFD, *, d: float, u: float, rho: float, mu: float, d_p: float, rho_p: float) -> Comprimentos:
    u = exigir_positivo("U_p", u)
    re_d = rho * u * d / mu
    tempo = tempo_relaxacao(cfd.n_tempos, u, rho, mu, d_p, rho_p)
    l_reciclo, l_folga, l_particula = cfd.l_reciclo_d * d, FOLGA_D * d, u * tempo
    l_minimo = max(l_reciclo + l_folga, l_particula)
    l_piso = L_JUSANTE_D * d
    l_montante = l_minimo if cfd.l_montante_d is None else cfd.l_montante_d * d
    l_jusante = l_piso if cfd.l_jusante_d is None else cfd.l_jusante_d * d
    avisos = []
    if l_montante < l_minimo:
        avisos.append(Aviso("aviso.cfd.montante_curto", {"valor": l_montante, "minimo": l_minimo}))
    if l_jusante < l_piso:
        avisos.append(Aviso("aviso.cfd.jusante_curto", {"valor": l_jusante, "minimo": l_piso}))
    turbulento = re_d >= RE_TURBULENTO
    if not turbulento:
        avisos.append(Aviso("aviso.cfd.re_baixo", {"valor": re_d, "minimo": RE_TURBULENTO}))
    return Comprimentos(d=d, u=u, re_d=re_d, re_p=rho * u * d_p / mu, tau=rho_p * d_p * d_p / (18.0 * mu), tempo=tempo,
                        l_reciclo=l_reciclo, l_folga=l_folga, l_particula=l_particula, l_minimo=l_minimo, l_montante=l_montante,
                        l_piso=l_piso, l_jusante=l_jusante,
                        l_desenvolvimento=1.359 * d * re_d ** 0.25 if turbulento else None, avisos=tuple(avisos))
