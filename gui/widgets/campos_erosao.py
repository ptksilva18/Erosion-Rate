"""A especificação dos campos da janela de erosão: para cada campo do Caso (core/dnv/caso.py), o rótulo
(chave de idiomas/), a unidade, as casas decimais e a faixa da caixa numérica.

As casas decimais são as que a caixa MOSTRA, escolhidas para um valor típico; um número com mais algarismos entra
inteiro e aparece com todos eles (gui/widgets/caixa_numerica.py, D-2026-12-21-1). A faixa da caixa é a do domínio
físico (≥ 0 ou > 0); a faixa de aplicação da norma é conferida pelo domínio e vira aviso, não trava.
Também diz quais campos de geometria cada componente usa e quais campos são opcionais (com a marca «informado»).
"""
from __future__ import annotations

from dataclasses import dataclass

from core.dnv.base_empirica import SEM_MATERIAL


@dataclass(frozen=True)
class Campo:
    rotulo: str        # chave em idiomas/
    unidade: str
    decimais: int
    minimo: float
    maximo: float
    opcional: bool = False   # None no Caso quando a marca «informado» está desligada


CAMPOS: dict[str, Campo] = {
    # geometria
    "d": Campo("ui.campo.d", "m", 5, 1.0e-5, 100.0),
    "r": Campo("ui.campo.r", "D", 3, 1.0e-3, 1.0e4),
    "d2": Campo("ui.campo.d2", "m", 5, 1.0e-5, 100.0),
    "alfa_reducao": Campo("ui.campo.alfa_reducao", "°", 3, 0.001, 90.0),
    "alfa_solda": Campo("ui.campo.alfa_solda", "°", 3, 0.001, 90.0, opcional=True),
    "h_solda": Campo("ui.campo.h_solda", "m", 6, 0.0, 1.0),
    "alfa_sonda": Campo("ui.campo.alfa_sonda", "°", 3, 0.001, 90.0),
    "mbr": Campo("ui.campo.mbr", "m", 4, 1.0e-4, 1.0e4),
    "gf_carcaca": Campo("ui.campo.gf_carcaca", "-", 3, 2.0, 100.0),
    "t_fita_mm": Campo("ui.campo.t_fita", "mm", 3, 0.001, 100.0, opcional=True),
    "fracao_toleravel": Campo("ui.campo.fracao_toleravel", "-", 3, 0.0, 1.0),
    "r_galeria": Campo("ui.campo.r_galeria", "m", 5, 1.0e-5, 100.0),
    "folga": Campo("ui.campo.folga", "m", 5, 1.0e-5, 100.0),
    "h_galeria": Campo("ui.campo.h_galeria", "m", 5, 1.0e-5, 100.0),
    "gf_valor": Campo("ui.campo.gf_valor", "-", 3, 1.0, 100.0),
    # fluido — fases
    "v_ls": Campo("ui.campo.v_ls", "m/s", 4, 0.0, 1.0e4),
    "v_gs": Campo("ui.campo.v_gs", "m/s", 4, 0.0, 1.0e4),
    "m_l": Campo("ui.campo.m_l", "kg/s", 5, 0.0, 1.0e7),
    "m_g": Campo("ui.campo.m_g", "kg/s", 5, 0.0, 1.0e7),
    # as propriedades de fase são opcionais: a fase ausente (V = 0) não as usa (Eq. 4.9/4.10) e o caso guarda None;
    # faltando a de uma fase presente, o domínio recusa com a mensagem (erro.falta_propriedade)
    "rho_l": Campo("ui.campo.rho_l", "kg/m³", 3, 1.0e-3, 1.0e5, opcional=True),
    "rho_g": Campo("ui.campo.rho_g", "kg/m³", 4, 1.0e-4, 1.0e5, opcional=True),
    "mu_l": Campo("ui.campo.mu_l", "kg/(m·s)", 9, 1.0e-9, 10.0, opcional=True),
    "mu_g": Campo("ui.campo.mu_g", "kg/(m·s)", 9, 1.0e-9, 10.0, opcional=True),
    # fluido — black oil
    "q_o": Campo("ui.campo.q_o", "Sm³/d", 3, 0.0, 1.0e9),
    "wc": Campo("ui.campo.wc", "Sm³/Sm³", 5, 0.0, 1.0),
    "gor": Campo("ui.campo.gor", "Sm³/Sm³", 3, 0.0, 1.0e7),
    "p_bara": Campo("ui.campo.p_bara", "bara", 3, 1.0e-3, 1.0e4),
    "t_c": Campo("ui.campo.t_c", "°C", 2, -273.0, 1.0e3),
    "rho_o": Campo("ui.campo.rho_o", "kg/m³", 3, 1.0, 1.0e5),
    "rho_w": Campo("ui.campo.rho_w", "kg/m³", 3, 1.0, 1.0e5),
    "mw": Campo("ui.campo.mw", "kg/kmol", 4, 0.1, 1.0e4),
    "z": Campo("ui.campo.z", "-", 5, 1.0e-3, 10.0),
    "mu_o": Campo("ui.campo.mu_o", "kg/(m·s)", 9, 1.0e-9, 10.0),
    "mu_w": Campo("ui.campo.mu_w", "kg/(m·s)", 9, 1.0e-9, 10.0),
    "mu_g_bo": Campo("ui.campo.mu_g_bo", "kg/(m·s)", 9, 1.0e-9, 10.0),
    # areia
    "d_p_um": Campo("ui.campo.d_p", "µm", 3, 1.0e-3, 1.0e5),
    "rho_p": Campo("ui.campo.rho_p", "kg/m³", 3, 1.0, 1.0e5, opcional=True),
    "carga_areia": Campo("ui.campo.carga", "", 9, 0.0, 1.0e9),
    "massa_total_ton": Campo("ui.campo.massa_total", "ton", 6, 0.0, 1.0e9, opcional=True),
    # o material do usuário (D-2026-12-21-7): opcionais, porque o número que falta o domínio recusa com o nome dele
    # (core/dnv/material_alvo.py) — um valor inicial da tela não pode passar por medido. O K aparece em notação
    # científica: nenhuma casa fixa o diz
    "mat_k": Campo("ui.campo.mat_k", "(m/s)^−n", 1, 1.0e-30, 1.0, opcional=True),
    "mat_n": Campo("ui.campo.mat_n", "-", 3, 1.0e-3, 20.0, opcional=True),
    "mat_rho_t": Campo("ui.campo.mat_rho_t", "kg/m³", 3, 1.0, 1.0e5, opcional=True),
}
MATERIAL_USUARIO = ("mat_k", "mat_n", "mat_rho_t")
PASSOS = {"mat_k": 1.0e-10, "mat_n": 0.1}   # o passo das setas, onde 1 não serve

# a geometria de cada componente (o «d» troca de rótulo em alguns)
GEOMETRIA: dict[str, tuple[str, ...]] = {
    "curva": ("d", "r"),
    "te_cego": ("d",),
    "reducao": ("d", "d2", "alfa_reducao"),
    "tubo_reto": ("d",),
    "solda_face": ("d", "alfa_solda"),
    "solda_jusante": ("d", "h_solda"),
    "sonda": ("d", "alfa_sonda", "f_conservador"),
    "flexivel": ("d", "mbr", "gf_carcaca", "t_fita_mm", "fracao_toleravel"),
    "choke_galeria": ("d", "r_galeria", "folga", "h_galeria"),
}
ROTULO_D = {"reducao": "ui.campo.d1", "flexivel": "ui.campo.d_flexivel", "choke_galeria": "ui.campo.d_choke"}
USA_MATERIAL = {c for c in GEOMETRIA if c not in SEM_MATERIAL}   # onde os números do material do usuário aparecem
USA_GF = {"curva", "te_cego", "reducao", "flexivel", "choke_galeria"}
GF_COM_VALOR = {"fora_do_plano", "personalizado"}
FASES = ("v_ls", "v_gs", "m_l", "m_g", "rho_l", "rho_g", "mu_l", "mu_g")
POR_MODO: dict[str, tuple[str, ...]] = {
    "velocidades": ("v_ls", "v_gs", "rho_l", "rho_g", "mu_l", "mu_g"),
    "vazoes": ("m_l", "m_g", "rho_l", "rho_g", "mu_l", "mu_g"),
    "black_oil": (),
}
BLACK_OIL = ("q_o", "wc", "gor", "p_bara", "t_c", "rho_o", "rho_w", "mw", "z", "mu_o", "mu_w", "mu_g_bo")
