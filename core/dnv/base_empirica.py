"""O que as equações SEM K trazem dentro do coeficiente: um tubo de AÇO e areia de QUARTZO — DNV-RP-O501, secções 4.2, 4.5,
4.6 e 5 (D-2026-12-22-1 e D-2026-12-22-2).

A Eq. 4.21/4.22 (o tubo reto) e a Eq. 4.27 (o lado a jusante da solda) não têm K, n nem ρ_t: a secção 4.5 dá a primeira
para tubos de aço, a 4.6 a segunda para o tubo de aço depois da solda, e a 4.2 limita os modelos à areia de quartzo, com
os outros agentes pela secção 5. Com outro alvo ou outro agente a conta sai igual, e quem a lê precisa saber de quê ela é
e, onde a norma dá como o saber, para que lado ela erra:
  - um material DÚCTIL da biblioteca, com quartzo: com o mesmo impacto, a perda de espessura é proporcional a K·U_p^n/ρ_t
    (Eq. 3.1; a F(α) dúctil é a mesma do aço, Eq. 3.3). Acima do maior dos quatro aços da Tabela 3-2 a erosão esperada é
    maior que a mostrada (o lado INSEGURO), abaixo do menor é menor, e entre os dois é a de um aço;
  - um material FRÁGIL: a F(α) é outra (Eq. 3.4), a razão com a do aço muda com o ângulo do impacto, e estas equações não
    o dão: o programa não diz o lado;
  - o material do usuário: aqui a conta não lê os números dele, que podem faltar, e o programa não sabe se ele é um aço;
  - um agente com um K para aço (Tabela 5-2) diferente do K do quartzo (Tabela 3-2), num tubo de aço: o propante triturado
    erode mais, e o número fica do lado INSEGURO; a calcita e a barita erodem menos.
Um agente que não é quartzo sobre um material da biblioteca que não é aço não chega aqui: a conta o recusa em todo
componente (agentes.k_efetivo), porque a Tabela 5-2 é só de aço.
A norma não dá como levar o K a essas equações: multiplicar o coeficiente pela razão dos K seria um fator de ajuste. O
programa diz o que falta, e não corrige.
"""
from __future__ import annotations

from core.dnv import materiais
from core.dnv.agentes import Agente
from core.dnv.avisos import Aviso
from core.dnv.caso import Caso
from core.dnv.materiais import Ductilidade, Material

SEM_MATERIAL = ("tubo_reto", "solda_jusante")   # os modelos sem K, n e ρ_t (Eq. 4.21 e 4.22; Eq. 4.27)
ACOS = tuple(m for m in materiais.TABELA_3_2 if materiais.e_aco(m))


def perda_relativa(m: Material, u_p: float) -> float:
    """K·U_p^n/ρ_t da Eq. 3.1: a perda de espessura de dois materiais com o mesmo impacto (e a mesma F(α)) está na razão
    destes números."""
    return m.k * u_p ** m.n / m.rho_t


def _do_material(alvo: Material, u_p: float) -> Aviso:
    """O aviso de um material da biblioteca que não é aço: de quê é o número e, se há como o saber, de que lado ele erra."""
    if alvo.ductilidade is Ductilidade.FRAGIL:
        return Aviso("aviso.equacao_de_aco_fragil", {"material": alvo.chave})
    perda, dos_acos = perda_relativa(alvo, u_p), [perda_relativa(m, u_p) for m in ACOS]
    if perda > max(dos_acos):
        return Aviso("aviso.equacao_de_aco_baixa", {"material": alvo.chave})
    if perda < min(dos_acos):
        return Aviso("aviso.equacao_de_aco_alta", {"material": alvo.chave})
    return Aviso("aviso.equacao_de_aco", {"material": alvo.chave})


def avisos(caso: Caso, agente: Agente, u_p: float) -> list[Aviso]:
    """Os avisos de um modelo sem K num caso fora da base dele, com a velocidade de impacto `u_p` [m/s] da conta; nenhum nos
    modelos que têm K."""
    if caso.componente not in SEM_MATERIAL:
        return []
    saida: list[Aviso] = []
    if caso.material == materiais.USUARIO:
        saida.append(Aviso("aviso.equacao_de_aco_usuario", {}))
    elif not materiais.e_aco(materiais.material(caso.material)):
        saida.append(_do_material(materiais.material(caso.material), u_p))
    k_quartzo = materiais.material(materiais.PADRAO).k   # o mesmo nos quatro aços da Tabela 3-2
    if agente.k_aco is not None and agente.k_aco != k_quartzo:
        chave = "aviso.equacao_de_quartzo_baixa" if agente.k_aco > k_quartzo else "aviso.equacao_de_quartzo_alta"
        saida.append(Aviso(chave, {"agente": agente.chave, "k": agente.k_aco, "k_quartzo": k_quartzo}))
    return saida
