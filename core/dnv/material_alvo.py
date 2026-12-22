"""O material do alvo de um Caso: o da biblioteca (a Tabela 3-2) ou o do USUÁRIO (D-2026-12-21-7), com o K e o n digitados
ou os de uma análise de ensaio do projeto (Apêndice B.10, core/dnv/ensaio_ajuste.py).

A conta é a mesma, a Eq. 3.1: E = K·U_p^n·F(α). Do material do usuário ela pede quatro coisas:
  - a densidade ρ_t [kg/m³]: a perda de massa vira espessura por ela;
  - o K [(m/s)^-n] no ângulo em que F(α) = 1 (B.10), e o n: maiores que zero (com n ≤ 0 a perda não cresce com a
    velocidade, e a Eq. 3.1 não descreve o material);
  - a curva F(α): a dúctil (Eq. 3.3) ou a frágil (Eq. 3.4), as duas que a norma dá.
Nada é completado em silêncio: o número que falta para a conta com o nome dele.

Os avisos, em toda conta que usa o material (também a de uma rota, a de um riser e a da gestão de areia):
  - o ângulo do K. Num dúctil, F(90°) = 0.6 (Eq. 3.3): um K tirado da perda a 90° sai 40 % mais baixo que o certo. Num
    frágil, F(30°) = 1/3 (Eq. 3.4): um K tirado da perda a 30° sai um terço do certo. A erosão sai baixa na mesma razão,
    o lado inseguro. O programa não tem como saber o ângulo do ensaio, e por isso o diz com todo material do usuário
    (D-2026-12-22-1);
  - com o K e o n de um ensaio do projeto, a velocidade de impacto da conta fora das velocidades ensaiadas é uma
    extrapolação da lei de potência (a B.6 manda escolher as velocidades pela aplicação);
  - com cavacos metálicos, a Tabela 5-2 só os trata como quartzo sobre aço, e o programa não sabe se o material é um aço.
O K de um ensaio vale para o agente erosivo do ensaio. Com quartzo ou cavacos metálicos usa-se o K do material; os outros
agentes só têm K para aço (Tabela 5-2), e a conta é recusada, como já é com qualquer material que não é aço
(core/dnv/agentes.py). Os modelos que não leem o material têm os avisos deles em core/dnv/base_empirica.py.
"""
from __future__ import annotations

from dataclasses import replace

from core.dnv import agentes, materiais
from core.dnv.avisos import Aviso, ErroEntrada, exigir_positivo
from core.dnv.base_empirica import SEM_MATERIAL
from core.dnv.caso import Caso
from core.dnv.ensaio_ajuste import ResultadoEnsaio
from core.dnv.materiais import Ductilidade, Grupo, Material
from core.dnv.resultado import Resultado

ANGULO = {Ductilidade.DUCTIL: "aviso.material.angulo", Ductilidade.FRAGIL: "aviso.material.angulo_fragil"}
NOMES = {"mat_k": "K [(m/s)^−n]", "mat_n": "n [-]", "mat_rho_t": "ρ_t [kg/m³]"}   # como a tela os chama, na ordem dela


def conta(caso: Caso) -> bool:
    """Se a conta do caso lê o material. O do usuário não é lido nos modelos que não o usam (a janela esconde os números
    dele): um que falta não recusa a conta de um tubo reto. O da biblioteca é sempre completo, e segue como antes."""
    return caso.material != materiais.USUARIO or caso.componente not in SEM_MATERIAL


def do_caso(caso: Caso) -> Material:
    """O material do caso. O do usuário é recusado (ErroEntrada) se falta um número dele, ou se um não é maior que
    zero."""
    if caso.material != materiais.USUARIO:
        return materiais.material(caso.material)
    if caso.usa_ensaio and (caso.mat_k is None or caso.mat_n is None):
        raise ErroEntrada("erro.material.ensaio_nao_calculado")
    for campo, nome in NOMES.items():
        if getattr(caso, campo) is None:
            raise ErroEntrada("erro.material.falta", nome=nome)
    k, n, rho_t = (exigir_positivo(nome, getattr(caso, campo)) for campo, nome in NOMES.items())
    return Material(materiais.USUARIO, Grupo.USUARIO, rho_t, k, n, Ductilidade(caso.mat_ductilidade))


def com_ensaio(caso: Caso, ensaio: ResultadoEnsaio) -> Caso:
    """O caso completo: o K e o n do ensaio no lugar dos que faltam, e a faixa de velocidades em que eles foram
    medidos (os pontos do resultado vêm em ordem crescente de velocidade)."""
    return replace(caso, mat_k=ensaio.k, mat_n=ensaio.n, mat_u_min=ensaio.pontos[0].u_p,
                   mat_u_max=ensaio.pontos[-1].u_p)


def anotar(res: Resultado, material: Material) -> None:
    """O n e a ρ_t do material do usuário no resultado (o K entra em todo resultado, pelo executor)."""
    if material.grupo is Grupo.USUARIO:
        res.anotar("n", material.n, "-", "3.1")
        res.anotar("rho_t", material.rho_t, "kg/m³", "3.1")


def avisos(caso: Caso, material: Material, res: Resultado) -> list[Aviso]:
    """Os avisos do material do usuário numa conta que o lê (`conta`)."""
    if material.grupo is not Grupo.USUARIO:
        return []
    saida = [Aviso(ANGULO[material.ductilidade], {})]
    if caso.agente != agentes.PADRAO:   # só o cavaco chega aqui: os outros a conta recusa (agentes.k_efetivo)
        saida.append(Aviso("aviso.agente_so_aco_usuario", {"agente": caso.agente}))
    if caso.usa_ensaio and caso.mat_u_min is not None and caso.mat_u_max is not None:
        u_p = res.intermediarios["U_p"].valor
        if not caso.mat_u_min <= u_p <= caso.mat_u_max:
            saida.append(Aviso("aviso.material.fora_do_ensaio",
                               {"u_p": u_p, "inicio": caso.mat_u_min, "fim": caso.mat_u_max}))
    return saida
