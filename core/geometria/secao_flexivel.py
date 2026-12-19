"""A SEÇÃO do duto flexível NÃO ADERIDO pela especificação de dutos flexíveis (API RP 17B, 5ª edição, maio de 2014,
a cópia licenciada do dono em arquivos/fontes/, fora do git): as famílias de produto que esta conta aceita, a pilha
típica de cada uma e a CONFERÊNCIA da pilha que o usuário deu. Tudo lido nas páginas renderizadas da cópia:

  Tabela 1 (pp. 22–23) — as camadas do duto não aderido, a função e a descrição de cada uma; os nomes da tela
                         (idiomas/, chaves «camada.*») são os dela, mais a «outer layer» da Tabela 2, linha 9.
  Tabela 2 (p. 26)     — as famílias de produto do duto não aderido: I (furo liso), II (furo rugoso) e III (furo
                         rugoso reforçado), as camadas de cada função (linhas 1 a 9) e as notas 1 a 7.
  4.3.4 (p. 21)        — a família II não tem armadura de pressão; a III tem, enrolada perto de 90°.
  Figura 6 b) (p. 24)  — a pilha típica do furo rugoso, de dentro para fora: carcaça, barreira de pressão interna,
                         armadura de pressão (intertravada e a de reforço), camada antidesgaste, armadura de tração
                         interna, camada antidesgaste, armadura de tração externa, camada antiflambagem, capa externa.

A escolha do dono (D-2026-12-19-6, «Nomes, família e conferência»): os nomes das camadas pela especificação; a
família II ou III escolhida preenche a pilha típica (as espessuras são dele); avisos quando a pilha não bate. A seção
continua SÓ DESENHO: nada daqui entra na conta da erosão, e a conferência dá AVISOS, nunca erro (a especificação
admite variações: nota 1, camadas não estruturais; nota 2, a camada de pressão subdividida; nota 4, as capas em
subcamadas).

AS FAMÍLIAS (`FAMILIAS`): só as de furo RUGOSO, II e III — a conta do riser é a erosão da CARCAÇA (a análise base é
um flexível, cuja D é o diâmetro mínimo da carcaça); a família I (furo liso) não tem carcaça (Tabela 2, linha 1:
«pressure armor layer(s)» contra o colapso).

A PILHA TÍPICA (`PILHA_TIPICA`): as camadas que a Tabela 2 dá à família nas linhas 1 a 6 (as funções que não são
opcionais), de dentro para fora na ordem da Figura 6 b), com DUAS armaduras de tração (nota 3: «generally is either
two or four»; Tabela 1: «two or four layers, cross wound for torsional balance»). Ficam FORA as opcionais e as não
estruturais — o isolamento (linha 7, «optional»), a antiflambagem (linha 8), a camada externa (linha 9), as camadas
antidesgaste (nota 1) —, que o usuário acrescenta quando o duto as tem.
  II:  carcaça (linha 1) · barreira de pressão interna (2) · 2 × armadura de tração (3 e 5) · capa externa (6)
  III: carcaça (1) · barreira de pressão interna (2) · armadura de pressão (3) · 2 × armadura de tração (5) · capa
       externa (6)

A CONFERÊNCIA (`conferir`), só quando há camadas (sem camadas, a seção não foi descrita):
  1. com a família escolhida, cada tipo da pilha típica dela tem de aparecer (um aviso por tipo que falta);
  2. na família II, nenhuma armadura de pressão (4.3.4; Tabela 2, linha 3: na II, as armaduras de tração cruzadas
     resistem ao esforço circunferencial);
  3. com qualquer família ou nenhuma, as armaduras de tração em número PAR quando existem (Tabela 1: «cross wound
     for torsional balance», em pares cruzados; nota 3: duas ou quatro, em geral);
  4. com qualquer família ou nenhuma, a ORDEM (`REGRAS_ORDEM`), cada regra «o tipo A fica dentro do tipo B»:
     «todas» = toda camada A dentro de toda camada B; «última» = toda camada A dentro da camada B mais de fora (a
     Tabela 1 admite mais de uma capa externa: «A pipe may have more than one outer sheaths»). As fontes:
       barreira → armadura de pressão   Tabela 1, armadura de pressão: «to partially support the internal sheath»
       barreira → anticolapso           Tabela 1, anticolapso: impede a pressão da água sobre a barreira
       barreira → capa intermediária    Tabela 1: «located between the internal pressure sheath and the outer sheath»
       barreira → armadura de tração    Figura 6 b); Tabela 2, linha 3 (na II, as trações seguram a pressão interna)
       armadura de pressão → tração     Figura 6 b)
       tração → antiflambagem           Tabela 1: «resistance against radial expansion of the tensile armor wires»
       tração → isolamento              Tabela 1: «located between the tensile armor layers and outer sheath»
       tração → capa externa            Tabela 1: «extruded over the tensile armor layers»
       anticolapso → capa externa (última)        Tabela 1: atua quando a capa externa se rompe
       capa intermediária → capa externa (última) Tabela 1, como acima
       antiflambagem → capa externa (última)      Figura 6 b)
       isolamento → capa externa (última)         Tabela 1, como acima
       capa externa → camada externa              Tabela 2, linha 9: a proteção (abrasão, fogo) por fora
     A carcaça é a de dentro por erro de entrada (core/geometria/riser.py), não por aviso. A camada antidesgaste não
     tem regra: vai entre camadas metálicas (Tabela 1, «to prevent metal-to-metal contact»), onde houver.
  Cada regra avisa UMA vez, com o par que a quebra: a camada A mais de fora e a B mais de dentro («todas»), ou a A
  mais de fora e a B mais de fora («última»); os números das camadas contam de 1, de dentro para fora, como a tabela
  da janela.

Os textos dos avisos moram em idiomas/ (chaves «aviso.secao.*»); nenhum cita a especificação na tela (a regra do
nome da referência fora da tela, D-2026-12-18-2, vale também aqui).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from core.dnv.avisos import Aviso

if TYPE_CHECKING:  # o riser importa FAMILIAS daqui: a importação de volta seria circular
    from core.geometria.riser import Camada

FAMILIAS = ("II", "III")

PILHA_TIPICA: dict[str, tuple[str, ...]] = {
    "II": ("carcaca", "barreira_pressao", "armadura_tracao", "armadura_tracao", "capa_externa"),
    "III": ("carcaca", "barreira_pressao", "armadura_pressao", "armadura_tracao", "armadura_tracao", "capa_externa"),
}

# a chave do aviso de cada tipo que falta na pilha da família (literais: a régua dos idiomas as acha no código)
AVISO_FALTA = {
    "carcaca": "aviso.secao.falta.carcaca",
    "barreira_pressao": "aviso.secao.falta.barreira_pressao",
    "armadura_pressao": "aviso.secao.falta.armadura_pressao",
    "armadura_tracao": "aviso.secao.falta.armadura_tracao",
    "capa_externa": "aviso.secao.falta.capa_externa",
}
AVISO_PRESSAO_NA_II = "aviso.secao.pressao_na_ii"
AVISO_TRACAO_IMPAR = "aviso.secao.tracao_impar"

TODAS, ULTIMA = "todas", "ultima"


@dataclass(frozen=True)
class RegraOrdem:
    dentro: str   # o tipo A, que fica dentro
    fora: str     # o tipo B, que fica fora
    modo: str     # TODAS ou ULTIMA (o docstring do módulo)
    chave: str    # o aviso, com os campos «dentro» e «fora» (os números das camadas do par que quebra a regra)


REGRAS_ORDEM = (
    RegraOrdem("barreira_pressao", "armadura_pressao", TODAS, "aviso.secao.ordem.barreira_armadura_pressao"),
    RegraOrdem("barreira_pressao", "anticolapso", TODAS, "aviso.secao.ordem.barreira_anticolapso"),
    RegraOrdem("barreira_pressao", "capa_intermediaria", TODAS, "aviso.secao.ordem.barreira_intermediaria"),
    RegraOrdem("barreira_pressao", "armadura_tracao", TODAS, "aviso.secao.ordem.barreira_tracao"),
    RegraOrdem("armadura_pressao", "armadura_tracao", TODAS, "aviso.secao.ordem.pressao_tracao"),
    RegraOrdem("armadura_tracao", "antiflambagem", TODAS, "aviso.secao.ordem.tracao_antiflambagem"),
    RegraOrdem("armadura_tracao", "isolamento", TODAS, "aviso.secao.ordem.tracao_isolamento"),
    RegraOrdem("armadura_tracao", "capa_externa", TODAS, "aviso.secao.ordem.tracao_capa_externa"),
    RegraOrdem("anticolapso", "capa_externa", ULTIMA, "aviso.secao.ordem.anticolapso_capa_externa"),
    RegraOrdem("capa_intermediaria", "capa_externa", ULTIMA, "aviso.secao.ordem.intermediaria_capa_externa"),
    RegraOrdem("antiflambagem", "capa_externa", ULTIMA, "aviso.secao.ordem.antiflambagem_capa_externa"),
    RegraOrdem("isolamento", "capa_externa", ULTIMA, "aviso.secao.ordem.isolamento_capa_externa"),
    RegraOrdem("capa_externa", "camada_externa", TODAS, "aviso.secao.ordem.capa_externa_camada_externa"),
)


def pilha_tipica(familia: str) -> tuple[str, ...]:
    """Os tipos da pilha típica da família, de dentro para fora (o docstring do módulo); KeyError fora de FAMILIAS."""
    return PILHA_TIPICA[familia]


def _par_que_quebra(tipos: list[str], regra: RegraOrdem) -> tuple[int, int] | None:
    """(o número da camada A, o da camada B), de 1, do par que quebra a regra; None se a regra vale ou não se aplica
    (falta A ou B)."""
    a = [i for i, tipo in enumerate(tipos, start=1) if tipo == regra.dentro]
    b = [i for i, tipo in enumerate(tipos, start=1) if tipo == regra.fora]
    if not a or not b:
        return None
    referencia = min(b) if regra.modo == TODAS else max(b)
    return (max(a), referencia) if max(a) > referencia else None


def conferir(camadas: tuple[Camada, ...], familia: str | None) -> list[Aviso]:
    """Os avisos da conferência da pilha (o docstring do módulo), na ordem: os tipos que faltam à família, a
    armadura de pressão na família II, as armaduras de tração em número ímpar, a ordem. Vazio sem camadas."""
    if not camadas:
        return []
    tipos = [c.tipo for c in camadas]
    avisos: list[Aviso] = []
    if familia is not None:
        for tipo in dict.fromkeys(PILHA_TIPICA[familia]):
            if tipo not in tipos:
                avisos.append(Aviso(AVISO_FALTA[tipo], {"familia": familia}))
        if familia == "II" and "armadura_pressao" in tipos:
            avisos.append(Aviso(AVISO_PRESSAO_NA_II, {"camada": tipos.index("armadura_pressao") + 1}))
    tracoes = tipos.count("armadura_tracao")
    if tracoes % 2 == 1:
        avisos.append(Aviso(AVISO_TRACAO_IMPAR, {"n": tracoes}))
    for regra in REGRAS_ORDEM:
        par = _par_que_quebra(tipos, regra)
        if par is not None:
            avisos.append(Aviso(regra.chave, {"dentro": par[0], "fora": par[1]}))
    return avisos
