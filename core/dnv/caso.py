"""O CASO de cálculo: todas as entradas de uma conta, com nomes estáveis (vão ao arquivo do projeto em JSON).

As unidades de entrada são as do usuário (µm para a partícula, °C para a temperatura, ton para a carga total);
a conversão para o SI acontece no executor, explícita. Um campo que o componente não usa é ignorado.
`de_dict` aceita um dicionário parcial (os ausentes tomam o padrão) e recusa chave desconhecida — perder ou
inventar campo em silêncio é perder dado.

O material do usuário (`material` = materiais.USUARIO; D-2026-12-21-7): a densidade, o K, o n e a curva F(α) dele estão
nos campos `mat_*`. Com `mat_do_ensaio`, o K e o n não são digitados: vêm da análise de ensaio de que a análise de erosão
depende (core/analises.py), e o caso guardado no projeto leva None no lugar deles. Quem monta o material é
core/dnv/material_alvo.py.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, fields
from typing import Any

from core.dnv.avisos import ErroEntrada
from core.dnv.materiais import USUARIO, Ductilidade

COMPONENTES = ("curva", "te_cego", "reducao", "tubo_reto", "solda_face", "solda_jusante", "sonda", "flexivel",
               "choke_galeria")
MODOS_FLUIDO = ("velocidades", "vazoes", "black_oil")
DUCTILIDADES = tuple(d.value for d in Ductilidade)
CAMPOS_MATERIAL = ("mat_rho_t", "mat_k", "mat_n", "mat_ductilidade", "mat_do_ensaio", "mat_u_min",
                   "mat_u_max")   # os do material do usuário
KELVIN_0C = 273.15


@dataclass
class Caso:
    componente: str = "curva"
    # ---- o fluido ----
    modo_fluido: str = "velocidades"
    d: float = 0.1                 # diâmetro interno [m] (na redução: D1, a montante)
    v_ls: float = 5.0              # [m/s]
    v_gs: float = 10.0             # [m/s]
    m_l: float = 0.0               # [kg/s]
    m_g: float = 0.0               # [kg/s]
    rho_l: float = 800.0           # [kg/m³]
    rho_g: float = 100.0           # [kg/m³]
    mu_l: float = 1.0e-3           # [kg/(m·s)]
    mu_g: float = 1.5e-5           # [kg/(m·s)]
    # black oil (Tabela 4-3)
    q_o: float = 1000.0            # [Sm³/d]
    wc: float = 0.0                # [Sm³/Sm³]
    gor: float = 100.0             # [Sm³/Sm³]
    p_bara: float = 50.0           # [bara]
    t_c: float = 60.0              # [°C]
    rho_o: float = 800.0
    rho_w: float = 1000.0
    mw: float = 20.0
    z: float = 0.9
    mu_o: float = 1.0e-3
    mu_w: float = 1.0e-3
    mu_g_bo: float = 1.5e-5
    # ---- a areia ----
    agente: str = "quartzo"
    d_p_um: float = 250.0          # [µm]
    rho_p: float | None = None     # [kg/m³]; None = a da Tabela 5-1 do agente
    unidade_areia: str = "ton_ano"
    carga_areia: float = 0.1       # na unidade escolhida
    massa_total_ton: float | None = None  # carga total para a perda acumulada E [ton]
    # ---- o alvo e o arranjo ----
    material: str = "aco_carbono"  # uma chave da Tabela 3-2, ou materiais.USUARIO (os números nos campos mat_*)
    mat_rho_t: float | None = None   # a densidade do material do usuário [kg/m³]
    mat_k: float | None = None       # a constante de erosão K dele [(m/s)^-n], a F(α) = 1
    mat_n: float | None = None       # o expoente de velocidade n dele [-]
    mat_ductilidade: str = "ductil"  # a curva F(α) dele: «ductil» (Eq. 3.3) ou «fragil» (Eq. 3.4)
    mat_do_ensaio: bool = False      # o K e o n vêm da análise de ensaio de que a de erosão depende
    mat_u_min: float | None = None   # a menor e a maior velocidade desse ensaio [m/s]: quem as põe é a cadeia, junto
    mat_u_max: float | None = None   # com o K e o n (core/dnv/material_alvo.py); a tela não as edita
    arranjo: str = "desconhecido"
    gf_valor: float | None = None  # fora_do_plano ∈ [3, 4] ou personalizado ≥ 1
    # ---- a geometria de cada componente ----
    r: float = 1.5                 # curva: raio de curvatura [diâmetros]
    d2: float = 0.05               # redução: diâmetro a jusante [m]
    alfa_reducao: float = 30.0     # [°]
    alfa_solda: float | None = None  # [°]; None = 60° (4.6 passo 1)
    h_solda: float = 0.002         # [m]
    alfa_sonda: float = 45.0       # [°]
    f_conservador: bool = False    # sonda: F(α) = 1
    mbr: float = 1.0               # flexível: menor raio de curvatura em operação [m]
    gf_carcaca: float = 2.0
    t_fita_mm: float | None = None
    fracao_toleravel: float = 0.10
    r_galeria: float = 0.1         # choke: raio da galeria [m]
    folga: float = 0.02            # choke: folga gaiola-corpo [m]
    h_galeria: float = 0.1         # choke: altura da galeria [m]

    def para_dict(self) -> dict[str, Any]:
        """Todos os campos. Os do material do usuário só entram quando não estão no padrão: um caso com um material da
        biblioteca grava-se como antes deles, e uma versão anterior do programa ainda o lê."""
        dados = asdict(self)
        padrao = {f.name: f.default for f in fields(self)}
        return {nome: valor for nome, valor in dados.items()
                if nome not in CAMPOS_MATERIAL or valor != padrao[nome]}

    @property
    def usa_ensaio(self) -> bool:
        """Se o K e o n do material vêm de uma análise de ensaio do projeto."""
        return self.material == USUARIO and self.mat_do_ensaio

    @classmethod
    def de_dict(cls, bruto: dict[str, Any]) -> "Caso":
        conhecidos = {f.name for f in fields(cls)}
        desconhecidos = sorted(set(bruto) - conhecidos)
        if desconhecidos:
            raise ErroEntrada("erro.caso_chave_desconhecida", chaves=", ".join(desconhecidos))
        caso = cls(**bruto)
        if caso.componente not in COMPONENTES:
            raise ErroEntrada("erro.componente_desconhecido", chave=caso.componente)
        if caso.modo_fluido not in MODOS_FLUIDO:
            raise ErroEntrada("erro.modo_fluido_desconhecido", chave=caso.modo_fluido)
        if caso.mat_ductilidade not in DUCTILIDADES:
            raise ErroEntrada("erro.analise.opcao", campo="mat_ductilidade", valor=str(caso.mat_ductilidade))
        if not isinstance(caso.mat_do_ensaio, bool):
            raise ErroEntrada("erro.analise.opcao", campo="mat_do_ensaio", valor=str(caso.mat_do_ensaio))
        return caso

    @property
    def t_k(self) -> float:
        return self.t_c + KELVIN_0C
