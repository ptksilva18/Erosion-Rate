"""O duto flexível com carcaça intertravada — DNV-RP-O501, secção 4.11.

A norma não traz um modelo novo: manda usar o modelo de curva (secção 4.7) com estas regras:
  a) D = o MENOR diâmetro interno da carcaça;
  b) R = o menor raio de curvatura em operação (considerando o comportamento dinâmico); conservadoramente o MBR
     de projeto (nota 3). Na Eq. 4.28, R entra em número de diâmetros: R = MBR / D;
  c) um fator de geometria mínimo GF = 2 para a borda de ataque da carcaça, aplicado POR CIMA do modelo de curva
     (nota 4: «the erosion rate calculated with the elbow model … should be multiplied with a factor of 2»);
  d) a erosão tolerável da carcaça: 10 % da espessura da fita, salvo outra indicação do fabricante (o texto da
     secção também cita, como prática da indústria, 10 a 30 % — e 0.1 a 0.3 mm para uma fita de 1 mm).
O modelo de curva vale para flexíveis até R = 50 diâmetros (aviso acima disso).

Leitura de c) (D-2026-12-17-2): o fator da carcaça (≥ 2) MULTIPLICA o resultado do modelo de curva, que já leva
o GF do arranjo da tubulação (Tabela 4-2). É a leitura conservadora de «on top of the elbow model».
"""
from __future__ import annotations

from core.dnv.avisos import Aviso, ErroEntrada, exigir_intervalo, exigir_positivo
from core.dnv.componentes import curva
from core.dnv.limites import conferir
from core.dnv.materiais import Material
from core.dnv.resultado import Resultado

GF_CARCACA_MIN = 2.0
R_MAX_DIAMETROS = 50.0
FRACAO_TOLERAVEL_PADRAO = 0.10


def calcular(*, d_min: float, mbr: float, u_p: float, rho_m: float, mu_m: float, d_p: float, rho_p: float,
             material: Material, k: float, gf: float, gf_carcaca: float = GF_CARCACA_MIN,
             espessura_fita_mm: float | None = None, fracao_toleravel: float = FRACAO_TOLERAVEL_PADRAO,
             m_p: float | None = None, massa_p_ton: float | None = None) -> Resultado:
    d_min, mbr = exigir_positivo("D", d_min), exigir_positivo("MBR", mbr)
    if gf_carcaca < GF_CARCACA_MIN:
        raise ErroEntrada("erro.gf_carcaca_minimo", valor=gf_carcaca, minimo=GF_CARCACA_MIN)
    r = mbr / d_min                                                      # b)
    base = curva.calcular(d=d_min, r=r, u_p=u_p, rho_m=rho_m, mu_m=mu_m, d_p=d_p, rho_p=rho_p,
                          material=material, k=k, gf=gf, m_p=m_p, massa_p_ton=massa_p_ton,
                          componente="flexivel", conferir_r=False)
    res = Resultado("flexivel", base.e_lm_mm_ton * gf_carcaca,
                    None if base.e_ly_mm_ano is None else base.e_ly_mm_ano * gf_carcaca,
                    None if base.e_mm is None else base.e_mm * gf_carcaca)
    res.intermediarios.update(base.intermediarios)
    res.anotar("R_diametros", r, "-", "4.11 b)")
    res.anotar("GF_carcaca", gf_carcaca, "-", "4.11 c)")
    avisos: list[Aviso] = list(base.avisos)
    if r > R_MAX_DIAMETROS:
        avisos.append(Aviso("aviso.flexivel_r_maximo", {"valor": r, "maximo": R_MAX_DIAMETROS}))
    if r < 0.5:
        avisos += conferir("r_curvatura", r)
    if espessura_fita_mm is not None:
        fr = exigir_intervalo("fracao_toleravel", fracao_toleravel, 0.0, 1.0)
        toleravel = exigir_positivo("t_fita", espessura_fita_mm) * fr
        res.anotar("erosao_toleravel_mm", toleravel, "mm", "4.11 d)")
        if res.e_ly_mm_ano is not None and res.e_ly_mm_ano > 0.0:
            res.anotar("vida_anos", toleravel / res.e_ly_mm_ano, "ano", "4.11 d)")
    res.avisos.extend(avisos)
    return res
