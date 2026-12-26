"""O ESTUDO DE MALHA: a mesma análise em três malhas, a dela e duas mais grossas, e quanto o pico da erosão depende delas.

A referência de cálculo (C.3) diz que ele é indispensável, com alturas diferentes da primeira célula: há casos em que a erosão calculada depende
muito da malha perto da parede. As duas malhas a mais saem da da análise com
    todos os tamanhos                 × razao_malha,        uma vez na 2.ª malha e duas na 3.ª
    a primeira célula na parede       × razao_primeira,     idem
A primeira célula é a do y⁺ pedido, ou a altura pedida, conforme a análise a dê. O crescimento das camadas acompanha os tamanhos, g → g^razao_malha:
é a mesma função que estica as células, amostrada mais longe, e as três malhas são a mesma com outro passo. Com as duas razões iguais elas são
semelhantes, e vale a conta de Roache; com `razao_malha` = 1 muda só a primeira célula.

A CONTA DE ROACHE (1994), como Celik e outros (2008) a escrevem, com φ1 o pico na malha da análise e φ2 e φ3 nas mais grossas, e
r21 = (N1/N2)^(1/3), r32 = (N2/N3)^(1/3), N as células:
    ε21 = φ2 − φ1,  ε32 = φ3 − φ2,  s = sinal(ε32/ε21)
    p = |ln|ε32/ε21| + ln((r21^p − s)/(r32^p − s))| / ln r21       (a ordem aparente, resolvida por aproximações)
    φ_ext = (r21^p·φ1 − φ2)/(r21^p − 1)
    índice = 1.25·|ε21/φ1|/(r21^p − 1)                                (a faixa de incerteza em volta de φ1)
Ela só vale quando os três vão para o mesmo lado e cada vez menos (0 < ε21/ε32 < 1). Senão, e sempre que a primeira célula muda de outro
jeito que os tamanhos, fica a DISPERSÃO dos três: (maior − menor)/φ1. O pico tem também um erro estatístico: uma diferença entre malhas
menor que duas vezes o das duas juntas não se distingue do acaso, e o estudo diz isso. Quando nenhuma das três se distingue, não há aviso: o que
falta ao pico são mais partículas, e não mais células.
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import asdict, dataclass, replace
from itertools import combinations
from typing import Any

from core.cfd import caso_carcaca, caso_malha, digital, pontos_erosao
from core.cfd.caso_cfd import CasoCFD
from core.dnv.avisos import Aviso

MALHAS = 3
SEGURANCA = 1.25               # o de Roache para três malhas
MAXIMO_ORDENS = 200


@dataclass(frozen=True)
class Nivel:
    """O que cada malha deu."""

    celulas: int
    h1: float                  # a altura da primeira célula [m]
    pico: float                # E_L,m [m/kg]
    erro: float                # o estatístico, em partes do pico
    s: float                   # onde está o pico na linha de centro [m]
    atrito: float              # λ do trecho de entrada
    inteiro: bool              # se o escoamento convergiu e o pico assentou

    def para_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class EstudoMalha:
    impressao: str             # a de `impressao`: de que análise ele é
    niveis: tuple[Nivel, ...]  # da malha da análise para a mais grossa

    def para_dict(self) -> dict[str, Any]:
        return {"impressao": self.impressao, "niveis": [n.para_dict() for n in self.niveis]}


@dataclass(frozen=True)
class Convergencia:
    ordem: float
    extrapolado: float         # [m/kg]
    indice: float              # em partes de φ1


def entradas(cfd: CasoCFD, nivel: int) -> CasoCFD:
    """As da malha `nivel`: 0 é a da análise. ErroEntrada quando ela não cabe nos limites (core/cfd/caso_malha.py)."""
    m, a = cfd.malha, cfd.areia
    r, primeira = a.razao_malha ** nivel, a.razao_primeira ** nivel
    da_parede = {"y_mais": m.y_mais * primeira} if m.h1_um is None else {"h1_um": m.h1_um * primeira}         # o que a análise dá
    grossa = replace(m, **da_parede, crescimento=m.crescimento ** r,
                     camadas=None if m.camadas is None else max(1, round(m.camadas / r)), tamanho_alvo_d=m.tamanho_alvo_d * r,
                     tamanho_componentes_d=m.tamanho_componentes_d * r, tamanho_tubo_d=m.tamanho_tubo_d * r)
    if not nivel:
        return cfd
    carcaca = replace(cfd.carcaca, tamanho=cfd.carcaca.tamanho * r)
    return replace(cfd, malha=caso_malha.validar(grossa.para_dict()), carcaca=caso_carcaca.validar(carcaca.para_dict()) if carcaca.exata else cfd.carcaca)


def impressao(choques: str, medida: str, cfd: CasoCFD) -> str:
    """`choques` e `medida`: as da análise (core/cfd/lancamento.py e resultado_areia.py)."""
    a = cfd.areia
    razoes = (a.razao_malha, a.razao_primeira)
    exata = hashlib.sha256(repr((digital.exata(choques), digital.exata(medida), *razoes)).encode("ascii")).hexdigest()
    return digital.selar(exata, choques, medida, razoes)


def semelhantes(cfd: CasoCFD) -> bool:
    """Se as malhas do estudo são a mesma com outro passo."""
    return cfd.areia.razao_malha == cfd.areia.razao_primeira and cfd.malha.camadas is None


# ---- as contas -------------------------------------------------------------------------------------------------------------------------
def roache(niveis: tuple[Nivel, ...]) -> Convergencia | None:
    """None quando os três picos não vão para um valor (o docstring do módulo)."""
    if len(niveis) < MALHAS:
        return None
    (f1, f2, f3), (n1, n2, n3) = (n.pico for n in niveis), (n.celulas for n in niveis)
    e21, e32 = f2 - f1, f3 - f2
    if e21 == 0.0 or e32 == 0.0 or not 0.0 < e21 / e32 < 1.0 or not n1 > n2 > n3:
        return None
    r21, r32 = (n1 / n2) ** (1.0 / 3.0), (n2 / n3) ** (1.0 / 3.0)
    p = math.log(e32 / e21) / math.log(r21)                      # com r21 = r32 já é ela
    for _ in range(MAXIMO_ORDENS):
        nova = abs(math.log(e32 / e21) + math.log((r21 ** p - 1.0) / (r32 ** p - 1.0))) / math.log(r21)
        if not nova > 0.0 or abs(nova - p) <= 1.0e-14 * nova:
            break
        p = nova
    if not p > 0.0 or abs(nova - p) > 1.0e-9 * p:                # as aproximações não assentaram
        return None
    fator = r21 ** p - 1.0
    return Convergencia(p, f1 + (f1 - f2) / fator, SEGURANCA * abs(e21 / f1) / fator)


def dispersao(niveis: tuple[Nivel, ...]) -> float:
    picos = [n.pico for n in niveis]
    return (max(picos) - min(picos)) / picos[0]


def no_ruido(niveis: tuple[Nivel, ...]) -> bool:
    """Se a diferença entre as duas malhas mais finas é a que o acaso dá."""
    a, b = niveis[:2]
    return abs(a.pico - b.pico) <= 2.0 * math.hypot(a.erro * a.pico, b.erro * b.pico)


def avisos(estudo: EstudoMalha | None, atual: bool, similares: bool) -> list[Aviso]:
    """`atual`: se ele é o desta análise como ela está; `similares`: a de `semelhantes`."""
    if estudo is None or not atual:
        return [Aviso("aviso.cfd.sem_estudo_malha", {})]
    saida = [Aviso("aviso.cfd.estudo_malha_parcial", {"n": len(estudo.niveis)})] if len(estudo.niveis) < MALHAS else []
    conta = roache(estudo.niveis) if similares else None
    iguais = all(no_ruido(duas) for duas in combinations(estudo.niveis, 2))      # mais células não mudariam o pico; mais partículas, sim
    if len(estudo.niveis) >= MALHAS and conta is None and not iguais:
        saida.append(Aviso("aviso.cfd.malha_nao_converge", {"dispersao": 100.0 * dispersao(estudo.niveis)}))
    pela_metade = [str(i) for i, nivel in enumerate(estudo.niveis, start=1) if not nivel.inteiro]
    if pela_metade:
        saida.append(Aviso("aviso.cfd.estudo_malha_nao_inteiro", {"malhas": ", ".join(pela_metade)}))
    return saida


def de_dict(bruto: Any) -> EstudoMalha:
    """O caminho de volta do registro; ValueError quando ele não está inteiro."""
    try:
        niveis = []
        for nivel in bruto["niveis"]:
            lido = dict(nivel)
            inteiro = lido.pop("inteiro")
            if not isinstance(inteiro, bool):
                raise ValueError("inteiro")
            niveis.append(Nivel(celulas=pontos_erosao.inteiro(lido.pop("celulas")), inteiro=inteiro,
                                **{nome: pontos_erosao.numero(v) for nome, v in lido.items()}))
        if not isinstance(bruto["impressao"], str) or not 1 <= len(niveis) <= MALHAS or not all(n.pico > 0.0 for n in niveis):
            raise ValueError("niveis")
        return EstudoMalha(bruto["impressao"], tuple(niveis))
    except (TypeError, KeyError, AttributeError) as erro:
        raise ValueError(f"estudo de malha: {erro}") from None
