"""As salvaguardas e os níveis de risco da gestão de areia — DNV-RP-O501, secções 2.7.2 (Tabela 2-2) e 2.8.

Aqui só as CHAVES, na ordem da 2.8 (os textos, com palavras do programa, em idiomas/): o usuário marca as salvaguardas
que a instalação tem e dá o nível de risco com e sem elas, como a 2.7.2 pede («the risk level with and without active
safeguards»). O programa não calcula o risco: ele depende das consequências e dos critérios de aceitação da operação.
`conferir` só aponta o que as respostas têm de incoerente entre si ou com a classe de erosão calculada.
"""
from __future__ import annotations

from collections.abc import Sequence

from core.dnv.avisos import Aviso

SALVAGUARDAS = (
    "controle_mecanico", "controle_drawdown", "elevacao_artificial", "teste_valvulas", "monitor_areia",
    "amostragem", "modelo_erosao", "monitor_erosao", "controle_velocidade", "monitor_choke", "acumulo_vasos",
    "desareador", "remocao_vasos", "velocidade_liquidos", "pig", "ndt_online", "inspecao",
)
MONITOR_AREIA = "monitor_areia"      # o monitoramento contínuo da areia: a premissa da areia aceitável (2.4)
MONITOR_EROSAO = "monitor_erosao"    # o monitoramento contínuo da erosão (a classe 6 da Tabela 2-1 pede)
SEM_NIVEL = "nao_avaliado"
NIVEIS = ("baixo", "medio", "alto")  # Tabela 2-2, do menor ao maior
OPCOES_RISCO = (SEM_NIVEL,) + NIVEIS
CLASSE_EXTREMA = 6


def conferir(risco_sem: str, risco_com: str, marcadas: Sequence[str], classe: int, ha_areia: bool) -> list[Aviso]:
    """Os avisos das respostas. `classe`: a classe de erosão da Tabela 2-1 (acima da última = CLASSE_EXTREMA + 1)."""
    avisos: list[Aviso] = []
    if risco_sem in NIVEIS and risco_com in NIVEIS:
        antes, depois = NIVEIS.index(risco_sem), NIVEIS.index(risco_com)
        if depois > antes:
            avisos.append(Aviso("aviso.gestao.risco_incoerente", {}))
        elif depois < antes and not marcadas:
            avisos.append(Aviso("aviso.gestao.reducao_sem_salvaguarda", {}))
    vigente = risco_com if risco_com in NIVEIS else risco_sem
    if vigente == "alto":
        avisos.append(Aviso("aviso.gestao.risco_alto", {}))
    elif vigente == "medio":
        avisos.append(Aviso("aviso.gestao.risco_medio", {}))
    if classe >= CLASSE_EXTREMA and MONITOR_EROSAO not in marcadas:
        avisos.append(Aviso("aviso.gestao.classe_sem_monitoramento", {}))
    if ha_areia and MONITOR_AREIA not in marcadas:
        avisos.append(Aviso("aviso.gestao.areia_sem_monitoramento", {}))
    return avisos
