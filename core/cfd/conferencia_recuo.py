"""O QUE SE DIZ da conta da parede que recua: a perda da geometria de projeto no mesmo tempo, que é a conta sem o recuo, e os avisos.

SEM O RECUO a parede perde sempre à mesma taxa, a do lugar mais rápido da geometria de projeto, E(t) = r·t, e a vida é a espessura dividida por ela
(core/dnv/vida.py). A do modelo empírico no alvo põe-se ao lado, com a mesma vazão de areia.
"""
from __future__ import annotations

from dataclasses import dataclass

from core.cfd import recuo
from core.cfd.dominio import ResultadoCFD
from core.cfd.recuo import MM
from core.cfd.recuo_disco import RecuoGravado
from core.dnv import vida
from core.dnv.avisos import Aviso


@dataclass(frozen=True)
class SemRecuo:
    """`gravado` com pelo menos uma etapa."""

    taxa: float                      # a do lugar mais rápido da parede de projeto [mm/ano]
    perda: float                     # a dela até onde a conta chegou [mm]
    vida: float | None               # até a parede de fora gastar a espessura [anos]; None sem ela
    empirico: float                  # a taxa do modelo empírico no alvo [mm/ano]


def sem_recuo(res: ResultadoCFD, gravado: RecuoGravado) -> SemRecuo:
    taxa = gravado.etapas[0].mais_rapido.valor / MM
    return SemRecuo(taxa, vida.perda_acumulada(taxa, gravado.tempo), gravado.vida_sem_recuo, res.alvo.e_ly_mm_ano)


def avisos(gravado: RecuoGravado) -> list[Aviso]:
    """Os de uma conta das entradas de agora, com pelo menos uma etapa."""
    erro, saida = recuo.erro_das_etapas(gravado.historia), []
    if erro is None:
        saida.append(Aviso("aviso.cfd.recuo_uma_etapa"))
    elif abs(erro) > recuo.ERRO_MAXIMO:
        saida.append(Aviso("aviso.cfd.recuo_etapas", {"erro": 100.0 * erro, "maximo": round(100.0 * recuo.ERRO_MAXIMO)}))
    na_malha = min((e.mostrado for e in gravado.etapas[:-1]), default=1.0)           # as formas em que se calculou outro escoamento
    if na_malha < recuo.MOSTRADO_MINIMO:
        saida.append(Aviso("aviso.cfd.recuo_cova_rasa", {"parte": 100.0 * na_malha}))
    for chave, quais in (("aviso.cfd.recuo_nao_convergiu", [i for i, e in enumerate(gravado.etapas, start=1) if not e.convergiu]),
                         ("aviso.cfd.recuo_nao_assentou", [i for i, e in enumerate(gravado.etapas, start=1) if not e.assentou])):
        if quais:
            saida.append(Aviso(chave, {"etapas": ", ".join(map(str, quais))}))
    return saida
