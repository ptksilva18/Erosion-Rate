"""A conta da ROTA: cada componente da rota (core/geometria/rota.py) calculado pelo executor da DNV-RP-O501 com o
caso da análise de erosão de que a rota depende (a «base»). Nenhuma física nova: é o executor, um componente por
vez, com UM campo trocado — o componente (e, na curva, o raio R do nó).

O que vem da base (o mesmo para todos os componentes da linha): o diâmetro interno D, o fluido (secção 4.4.2), a
areia (4.4.3), o agente, o material, o arranjo (GF, Tabela 4-2) e a geometria da solda (h, α), da sonda (α, F(α) = 1)
e da redução (D2, α). O componente da própria base é ignorado: ela é o caso da LINHA.

Os limites que a conta não esconde (o plano da janela principal, secção «Rota e isométrico»):
  1. o modelo de curva (Eq. 4.28) depende só de R, não da deflexão do nó: a deflexão é mostrada, não entra;
  2. uma linha usa UM estado de escoamento (o da base): o programa não faz hidráulica ao longo da rota. Quem quer
     pressão e velocidade variando divide a linha em rotas, cada uma com a sua base. Inventar uma queda de pressão
     seria uma simplificação fora da norma.
A base precisa de D = o diâmetro interno do tubo: o flexível (D mínimo da carcaça) e a galeria de choke (outra
geometria) não servem de base e são recusados.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

from core.dnv import executor
from core.dnv.avisos import Aviso, ErroEntrada
from core.dnv.caso import Caso
from core.dnv.resultado import Resultado
from core.geometria.rota import NO, TRECHO, ItemRota, Rota, itens

BASES = ("curva", "te_cego", "reducao", "tubo_reto", "solda_face", "solda_jusante", "sonda")


@dataclass
class ItemCalculado:
    item: ItemRota
    caso: Caso
    resultado: Resultado


@dataclass
class ResultadoRota:
    rota: Rota
    itens: list[ItemCalculado]
    avisos: list[Aviso]

    @property
    def pior(self) -> ItemCalculado | None:
        """O componente com a MAIOR perda anual E_L,y (o primeiro, no empate); None se nenhum tem E_L,y."""
        com_taxa = [i for i in self.itens if i.resultado.e_ly_mm_ano is not None]
        if not com_taxa:
            return None
        maior = max(i.resultado.e_ly_mm_ano for i in com_taxa)
        return next(i for i in com_taxa if i.resultado.e_ly_mm_ano == maior)


def caso_do_item(base: Caso, item: ItemRota, rota: Rota) -> Caso:
    """O caso de UM componente: a base com o componente trocado (e, na curva, o R do nó)."""
    if item.tipo == TRECHO:
        return replace(base, componente=item.componente)
    no = rota.nos[item.inicio - 1]
    if item.componente == "curva":
        return replace(base, componente="curva", r=no.r)
    return replace(base, componente=item.componente)


def calcular(rota: Rota, base: Caso) -> ResultadoRota:
    """Todos os componentes da rota, na ordem do escoamento. Um ErroEntrada de um componente para a conta e diz
    qual (o nó ou o trecho), com o erro dele dentro."""
    if base.componente not in BASES:
        raise ErroEntrada("erro.rota.base_componente", componente=base.componente)
    calculados: list[ItemCalculado] = []
    avisos: list[Aviso] = []
    for item in itens(rota):
        caso = caso_do_item(base, item, rota)
        try:
            resultado = executor.calcular(caso)
        except ErroEntrada as erro:
            if item.tipo == NO:
                raise ErroEntrada("erro.rota.item_no", no=item.inicio, erro=erro) from erro
            raise ErroEntrada("erro.rota.item_trecho", de=item.inicio, ate=item.fim, erro=erro) from erro
        calculados.append(ItemCalculado(item, caso, resultado))
        avisos += resultado.avisos
    return ResultadoRota(rota, calculados, executor.sem_repeticao(avisos))
