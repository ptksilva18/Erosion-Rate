"""A sensibilidade de um caso: a mesma conta da DNV-RP-O501 (core.dnv.executor) repetida variando UMA entrada.

Não há física nova aqui: cada ponto é `executor.calcular` sobre uma cópia do Caso com um único campo trocado
(`dataclasses.replace`), e o resultado de cada ponto é o MESMO objeto que a conta isolada daria (a régua compara
ao bit). Um ponto cuja entrada a conta recusa (ErroEntrada, ex.: velocidade zero) não é inventado nem pulado em
silêncio: ele volta com a chave do erro, e a tela mostra a lacuna e diz quantos pontos caíram. Um ponto calculado fora de
uma faixa (a de aplicação do modelo, ou a das velocidades do ensaio do material) fica na curva, e a tela diz quantos são
(D-2026-12-22-1).

A grade de valores é a progressão aritmética x_i = a + (b − a)·i/(N − 1), i = 0…N−1, com x_0 = a e x_{N−1} = b
EXATOS (o último ponto não acumula erro de soma), e a curva F(α) de 0° a 90° usa a função do material
(Eq. 3.3 dúctil, Eq. 3.4 frágil — core.dnv.angulo).
"""
from __future__ import annotations

import dataclasses
import math
from dataclasses import dataclass

from core.dnv import executor, materiais
from core.dnv.angulo import f_alfa
from core.dnv.avisos import ErroEntrada, exigir_finito
from core.dnv.caso import Caso
from core.dnv.resultado import Resultado

N_MINIMO = 2
N_MAXIMO = 2001
SAIDAS = ("e_lm_mm_ton", "e_ly_mm_ano", "e_mm")
# os avisos de um valor fora de uma faixa: a Tabela 4-1, a de um componente (4.9, 4.10 e 4.11) ou a do ensaio do material
FORA_DE_FAIXA = frozenset(("aviso.fora_tabela_4_1", "aviso.reducao_angulo", "aviso.sonda_angulo", "aviso.flexivel_r_maximo",
                           "aviso.material.fora_do_ensaio"))

# as entradas que se podem variar: as do escoamento (pelo modo), as da areia e as da geometria do componente
POR_MODO: dict[str, tuple[str, ...]] = {
    "velocidades": ("v_ls", "v_gs"),
    "vazoes": ("m_l", "m_g"),
    "black_oil": ("q_o", "wc", "gor", "p_bara", "t_c"),
}
AREIA = ("d_p_um", "carga_areia")
GEOMETRIA: dict[str, tuple[str, ...]] = {
    "curva": ("d", "r"),
    "te_cego": ("d",),
    "reducao": ("d", "d2", "alfa_reducao"),
    "tubo_reto": ("d",),
    "solda_face": ("d", "alfa_solda"),
    "solda_jusante": ("d", "h_solda"),
    "sonda": ("d", "alfa_sonda"),
    "flexivel": ("d", "mbr"),
    "choke_galeria": ("r_galeria", "folga", "h_galeria"),
}


@dataclass(frozen=True)
class Ponto:
    """Um ponto da varredura: o valor da entrada e o Resultado da conta, ou a chave do erro que a parou."""

    x: float
    resultado: Resultado | None
    erro: ErroEntrada | None = None

    def saida(self, nome: str) -> float | None:
        if self.resultado is None:
            return None
        return getattr(self.resultado, nome)

    @property
    def fora_de_faixa(self) -> bool:
        """Se a conta do ponto deu um aviso de faixa (um ponto recusado não tem conta)."""
        return self.resultado is not None and any(a.chave in FORA_DE_FAIXA for a in self.resultado.avisos)


def campos_variaveis(caso: Caso) -> tuple[str, ...]:
    """Os campos do Caso que a sensibilidade pode variar para este componente e este modo de fluido."""
    campos = POR_MODO[caso.modo_fluido] + AREIA + GEOMETRIA[caso.componente]
    if caso.componente == "solda_face" and caso.alfa_solda is None:
        campos = tuple(c for c in campos if c != "alfa_solda")  # o ângulo desconhecido usa o padrão (4.6 passo 1)
    return campos


def valor_atual(caso: Caso, campo: str) -> float:
    valor = getattr(caso, campo)
    if valor is None:
        raise ErroEntrada("erro.sensibilidade_campo_vazio", campo=campo)
    return float(valor)


def grade(inicio: float, fim: float, n: int) -> list[float]:
    """x_i = a + (b − a)·i/(N − 1), com x_0 = a e x_{N−1} = b exatos; a < b; N_MINIMO ≤ N ≤ N_MAXIMO."""
    a, b = exigir_finito("inicio", inicio), exigir_finito("fim", fim)
    if not a < b:
        raise ErroEntrada("erro.sensibilidade_faixa", inicio=a, fim=b)
    if isinstance(n, bool) or not isinstance(n, int) or not N_MINIMO <= n <= N_MAXIMO:
        raise ErroEntrada("erro.sensibilidade_pontos", n=n, minimo=N_MINIMO, maximo=N_MAXIMO)
    passo = b - a
    valores = [a + passo * i / (n - 1) for i in range(n)]
    valores[0], valores[-1] = a, b
    return valores


def variar(caso: Caso, campo: str, valores: list[float]) -> list[Ponto]:
    """A conta da DNV em cada valor do campo; o resto do caso fica como está."""
    if campo not in campos_variaveis(caso):
        raise ErroEntrada("erro.sensibilidade_campo", campo=campo)
    pontos: list[Ponto] = []
    for x in valores:
        try:
            pontos.append(Ponto(x, executor.calcular(dataclasses.replace(caso, **{campo: x}))))
        except ErroEntrada as erro:
            pontos.append(Ponto(x, None, erro))
    return pontos


def alfa_do_caso_graus(caso: Caso, resultado: Resultado) -> float | None:
    """O ângulo de impacto que entrou em F(α) neste caso [°], ou None quando o modelo não usa F(α)
    (tê cego, tubo reto, solda a jusante) ou usa F = 1 (a sonda conservadora, 4.10 passo 2)."""
    c = caso.componente
    if c in ("curva", "flexivel", "choke_galeria"):
        return resultado.intermediarios["alpha_graus"].valor            # Eq. 4.28
    if c == "solda_face":
        return resultado.intermediarios["alpha_graus"].valor            # 4.6 passo 1
    if c == "reducao":
        return caso.alfa_reducao                                         # Figura 4-3
    if c == "sonda":
        return None if caso.f_conservador else caso.alfa_sonda          # Figura 4-4
    return None


def curva_f_alfa(ductilidade: materiais.Ductilidade, n: int = 181) -> list[tuple[float, float]]:
    """F(α) de 0° a 90° (Eq. 3.3 ou 3.4): pares (α [°], F). Os graus vêm da grade exata; o radiano é
    math.radians(α), o mesmo caminho dos modelos de componente."""
    pontos = []
    for graus in grade(0.0, 90.0, n):
        radianos = min(math.radians(graus), math.pi / 2.0)  # 90° → π/2 exato (o domínio fecha em π/2)
        pontos.append((graus, f_alfa(radianos, ductilidade)))
    return pontos
