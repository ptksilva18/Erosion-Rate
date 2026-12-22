"""O que as equações SEM K trazem dentro do coeficiente: um tubo de AÇO e areia de QUARTZO — DNV-RP-O501, secções 4.2, 4.5,
4.6 e 5 (D-2026-12-22-1).

A Eq. 4.21/4.22 (o tubo reto) e a Eq. 4.27 (o lado a jusante da solda) não têm K, n nem ρ_t: a secção 4.5 dá a primeira
para tubos de aço, a 4.6 a segunda para o tubo de aço depois da solda, e a 4.2 limita os modelos à areia de quartzo, com
os outros agentes pela secção 5. Com outro alvo ou outro agente a conta sai igual, e quem a lê precisa saber de quê ela é:
  - um material que não é aço: o número é o do aço (com o material do usuário, o programa não sabe se ele é um aço);
  - um agente com um K para aço (Tabela 5-2) diferente do K do quartzo (Tabela 3-2): o número é o do quartzo. O propante
    triturado erode mais, e o número fica do lado INSEGURO; a calcita e a barita erodem menos.
A norma não dá como levar o K a essas equações: multiplicar o coeficiente pela razão dos K seria um fator de ajuste. O
programa diz o que falta, e não corrige.
"""
from __future__ import annotations

from core.dnv import materiais
from core.dnv.agentes import Agente
from core.dnv.avisos import Aviso
from core.dnv.caso import Caso

SEM_MATERIAL = ("tubo_reto", "solda_jusante")   # os modelos sem K, n e ρ_t (Eq. 4.21 e 4.22; Eq. 4.27)


def avisos(caso: Caso, agente: Agente) -> list[Aviso]:
    """Os avisos de um modelo sem K num caso fora da base dele; nenhum nos modelos que têm K."""
    if caso.componente not in SEM_MATERIAL:
        return []
    saida: list[Aviso] = []
    if caso.material == materiais.USUARIO:
        saida.append(Aviso("aviso.equacao_de_aco_usuario", {}))
    elif not materiais.e_aco(materiais.material(caso.material)):
        saida.append(Aviso("aviso.equacao_de_aco", {"material": caso.material}))
    k_quartzo = materiais.material(materiais.PADRAO).k   # o mesmo nos quatro aços da Tabela 3-2
    if agente.k_aco is not None and agente.k_aco != k_quartzo:
        chave = "aviso.equacao_de_quartzo_baixa" if agente.k_aco > k_quartzo else "aviso.equacao_de_quartzo_alta"
        saida.append(Aviso(chave, {"agente": agente.chave, "k": agente.k_aco, "k_quartzo": k_quartzo}))
    return saida
