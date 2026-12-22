"""A análise «gestão de areia»: quanta areia a linha aceita por ano — DNV-RP-O501, secção 2 (2.4, 2.6.1, 2.6.2, 2.7.1).

A areia aceitável (2.4, «acceptable sand rate») é a MENOR de duas:

1. pela erosão (2.6.1): a taxa que gasta a sobre-espessura de erosão e_adm [mm] só no fim da vida restante t [ano],
       E_adm = e_adm / t            [mm/ano]
       m_erosao = E_adm / E_L,m     [ton/ano]        (E_L,m [mm/ton] do componente da base, executor)
   Com E_L,m = 0 a erosão não limita. A e_adm e a t são as que RESTAM hoje: a sobre-espessura já gasta não volta.
   O aviso de cada componente (D-2026-12-21-6): a carcaça do flexível confere-se com a erosão tolerável dela (4.11 d),
   10 % da espessura da fita, salvo indicação do fabricante); a galeria de choke pede o valor do fabricante; a erosão
   da face da solda só arredonda a solda, e em geral não limita a linha (4.6).
2. pela capacidade de tratar a areia (2.6.2), dada em VOLUME de areia assentada, saturada de água:
       por ano: V [m³/ano]; ou o acúmulo aceito V_ac [m³] dividido pelo intervalo entre remoções [ano].
   Toda a areia da linha conta como assentada no vaso (o lado seguro). Um vaso que recebe outras linhas divide a
   capacidade entre elas: V é só a parte DESTA linha (a tela o diz).
   O volume vira massa de areia SECA (a massa do E_L,m) pelo balanço de volumes do leito saturado, com φ a fração
   sólida: ρ_sat = φ·ρ_p + (1 − φ)·ρ_a, logo
       ρ_seca = φ·ρ_p = ρ_p · (ρ_sat − ρ_a) / (ρ_p − ρ_a)     [kg de areia seca por m³ de leito]
   O padrão ρ_sat = 2000 kg/m³ é o da 2.6.2 (1 m³ ≈ 2 ton de areia saturada de água). Sem capacidade informada, só a
   erosão limita, e um aviso o diz.

A classe de serviço erosivo (2.7.1, Tabela 2-1) sai da velocidade da mistura no tubo; na redução, a de JUSANTE (a maior,
Eq. 4.52). Os intervalos da tabela tocam-se nas pontas: a fronteira é da classe de CIMA (a mais severa), e a última
fecha em 70 m/s; acima dela o programa diz «acima da última classe», sem extrapolar o potencial. O potencial relativo é
uma ordem de grandeza, na velocidade média de cada intervalo (a nota da tabela), não na velocidade calculada. A tabela é
da tubulação: com a base numa galeria de choke, a classe é a do tubo, não a da galeria.

A areia atual é a carga da base. A utilização é atual / aceitável.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

from core.dnv import agentes, areia, executor, materiais, salvaguardas, vida
from core.dnv.avisos import Aviso, ErroEntrada, exigir_positivo
from core.dnv.caso import Caso
from core.dnv.constantes import KG_POR_TON
from core.dnv.entradas import exatas, lista_de_opcoes, numero, opcao
from core.dnv.escala_escoamento import PontoVelocidade, escalar, ponto
from core.dnv.materiais import Ductilidade, Grupo
from core.dnv.resultado import Resultado

CHAVES = ("e_adm_mm", "vida_anos", "capacidade", "volume_ano_m3", "volume_acumulo_m3", "intervalo_anos",
          "rho_saturada", "rho_agua", "risco_sem", "risco_com", "salvaguardas")
SEM_CAPACIDADE, POR_ANO, POR_ACUMULO = "nao_informada", "por_ano", "por_acumulo"
CAPACIDADES = (SEM_CAPACIDADE, POR_ANO, POR_ACUMULO)
E_ADM_MINIMA_MM = 0.5          # 2.6.1: a menor sobre-espessura para tubulação de aço (a precisão da medida por UT)
RHO_SATURADA_PADRAO = 2000.0   # [kg/m³] 2.6.2: 1 m³ ≈ 2 ton de areia saturada de água
RHO_AGUA_PADRAO = 1000.0       # [kg/m³]
EROSAO, CAPACIDADE = "erosao", "capacidade"   # o que limita
SEM_BASE = ("sonda",)          # a sonda é instrumento: não tem sobre-espessura de erosão da tubulação
TUBULACAO = ("curva", "te_cego", "reducao", "tubo_reto", "solda_face", "solda_jusante")
REL_IGUAL = 1.0e-12            # 0.07 mm digitado é igual a 10 % de uma fita de 0.7 mm (0.7 · 0.1 em ponto flutuante)


@dataclass(frozen=True)
class Classe:
    """Uma linha da Tabela 2-1: [inicio, fim) em m/s; o potencial relativo à classe 1."""

    numero: int
    inicio: float
    fim: float
    potencial: float


TABELA_2_1 = (Classe(1, 0.0, 5.0, 1.0), Classe(2, 5.0, 10.0, 25.0), Classe(3, 10.0, 20.0, 100.0),
              Classe(4, 20.0, 30.0, 500.0), Classe(5, 30.0, 50.0, 1500.0), Classe(6, 50.0, 70.0, 5000.0))


def classe_de(v_m: float) -> Classe | None:
    """A classe da Tabela 2-1 da velocidade da mistura [m/s]; None acima de 70 m/s."""
    for c in TABELA_2_1:
        if c.inicio <= v_m < c.fim:
            return c
    return TABELA_2_1[-1] if v_m == TABELA_2_1[-1].fim else None


@dataclass(frozen=True)
class EntradasGestao:
    e_adm_mm: float
    vida_anos: float
    capacidade: str
    volume_ano_m3: float
    volume_acumulo_m3: float
    intervalo_anos: float
    rho_saturada: float
    rho_agua: float
    risco_sem: str
    risco_com: str
    salvaguardas: tuple[str, ...]


@dataclass
class ResultadoGestao:
    entradas: EntradasGestao
    caso_base: Caso
    base: Resultado
    v_m: float                              # a velocidade da classe [m/s]
    classe: Classe | None                   # None = acima da última
    taxa_admissivel_mm_ano: float           # e_adm / vida
    erosao_ton_ano: float | None            # a areia que a erosão aceita (None: a erosão não limita)
    volume_ano_m3: float | None             # a capacidade em volume (None: não informada)
    rho_seca: float | None                  # [kg de areia seca por m³ de leito]
    capacidade_ton_ano: float | None
    atual_ton_ano: float
    vida_atual_anos: float | None           # e_adm / E_L,y com a areia atual (None: a perda não avança)
    avisos: list[Aviso] = field(default_factory=list)

    @property
    def aceitavel_ton_ano(self) -> float | None:
        """A areia aceitável: a menor das que limitam; None se nada limita."""
        limites = [v for v in (self.erosao_ton_ano, self.capacidade_ton_ano) if v is not None]
        return min(limites) if limites else None

    @property
    def limite(self) -> str | None:
        """O que limita: EROSAO (também no empate) ou CAPACIDADE."""
        aceitavel = self.aceitavel_ton_ano
        if aceitavel is None:
            return None
        return EROSAO if self.erosao_ton_ano == aceitavel else CAPACIDADE

    @property
    def utilizacao(self) -> float | None:
        """atual / aceitável."""
        aceitavel = self.aceitavel_ton_ano
        return None if aceitavel is None else self.atual_ton_ano / aceitavel


def densidade_seca(rho_p: float, rho_saturada: float, rho_agua: float) -> float:
    """ρ_seca = ρ_p · (ρ_sat − ρ_a) / (ρ_p − ρ_a) [kg de areia seca por m³ de leito saturado]; pede ρ_a < ρ_sat < ρ_p."""
    a, s, p = (exigir_positivo(nome, valor) for nome, valor in
               (("rho_agua", rho_agua), ("rho_saturada", rho_saturada), ("rho_p", rho_p)))
    if not a < s < p:
        raise ErroEntrada("erro.gestao.densidades", agua=a, saturada=s, areia=p)
    return p * (s - a) / (p - a)


def validar(bruto: Any) -> EntradasGestao:
    dados = exatas(bruto, CHAVES)
    modo = opcao(dados, "capacidade", CAPACIDADES)
    numeros = {c: numero(dados, c) for c in ("e_adm_mm", "vida_anos", "volume_ano_m3", "volume_acumulo_m3",
                                             "intervalo_anos", "rho_saturada", "rho_agua")}
    # só os campos que a conta usa têm de ser positivos: os do outro modo ficam guardados como estão
    usados = {SEM_CAPACIDADE: (), POR_ANO: ("volume_ano_m3",), POR_ACUMULO: ("volume_acumulo_m3", "intervalo_anos")}
    for chave in ("e_adm_mm", "vida_anos", *usados[modo]):
        exigir_positivo(chave, numeros[chave])
    return EntradasGestao(**numeros, capacidade=modo,
                          risco_sem=opcao(dados, "risco_sem", salvaguardas.OPCOES_RISCO),
                          risco_com=opcao(dados, "risco_com", salvaguardas.OPCOES_RISCO),
                          salvaguardas=lista_de_opcoes(dados, "salvaguardas", salvaguardas.SALVAGUARDAS))


def velocidade_da_classe(caso: Caso, resultado: Resultado) -> float:
    """A velocidade da mistura no tubo; na redução, a de jusante (V_m,2 = U_p, Eq. 4.52), a maior das duas."""
    return resultado.intermediarios["U_p" if caso.componente == "reducao" else "V_m"].valor


def _erosao_ton_ano(entradas: EntradasGestao, resultado: Resultado) -> float | None:
    taxa = entradas.e_adm_mm / entradas.vida_anos
    return taxa / resultado.e_lm_mm_ton if resultado.e_lm_mm_ton > 0.0 else None


def calcular(entradas: EntradasGestao, base: Caso) -> ResultadoGestao:
    if base.componente in SEM_BASE:
        raise ErroEntrada("erro.gestao.base_componente", componente=base.componente)
    res = executor.calcular(base)
    v_m = velocidade_da_classe(base, res)
    volume = rho_seca = capacidade = None
    if entradas.capacidade != SEM_CAPACIDADE:
        volume = (entradas.volume_ano_m3 if entradas.capacidade == POR_ANO
                  else entradas.volume_acumulo_m3 / entradas.intervalo_anos)
        rho_p = executor.densidade_particula(base, agentes.agente(base.agente))
        rho_seca = densidade_seca(rho_p, entradas.rho_saturada, entradas.rho_agua)
        capacidade = volume * rho_seca / KG_POR_TON
    m_p = res.intermediarios["m_p"].valor
    saida = ResultadoGestao(entradas, base, res, v_m, classe_de(v_m), entradas.e_adm_mm / entradas.vida_anos,
                            _erosao_ton_ano(entradas, res), volume, rho_seca, capacidade, areia.para_ton_ano(m_p),
                            vida.vida_anos(entradas.e_adm_mm, res.e_ly_mm_ano))
    saida.avisos = executor.sem_repeticao(_avisos(saida) + res.avisos)
    return saida


def _avisos(r: ResultadoGestao) -> list[Aviso]:
    avisos: list[Aviso] = []
    e, base = r.entradas, r.caso_base
    if r.utilizacao is not None and r.utilizacao > 1.0:
        avisos.append(Aviso("aviso.gestao.acima", {"atual": r.atual_ton_ano, "aceitavel": r.aceitavel_ton_ano}))
    if r.capacidade_ton_ano is None:
        avisos.append(Aviso("aviso.gestao.sem_capacidade", {}))
    if base.componente in TUBULACAO and _pode_ser_aco(base) and e.e_adm_mm < E_ADM_MINIMA_MM:
        avisos.append(Aviso("aviso.gestao.e_adm_pequena", {"valor": e.e_adm_mm, "minimo": E_ADM_MINIMA_MM}))
    if base.componente == "flexivel":
        avisos += _aviso_carcaca(e.e_adm_mm, r.base, base.fracao_toleravel)
    elif base.componente not in TUBULACAO:
        avisos.append(Aviso("aviso.gestao.fabricante", {"componente": base.componente}))
    if base.componente == "solda_face":
        avisos.append(Aviso("aviso.gestao.solda_face", {}))
    if r.classe is None:
        avisos.append(Aviso("aviso.gestao.acima_das_classes", {"valor": r.v_m, "maximo": TABELA_2_1[-1].fim}))
    classe = r.classe.numero if r.classe is not None else TABELA_2_1[-1].numero + 1
    return avisos + salvaguardas.conferir(e.risco_sem, e.risco_com, e.salvaguardas, classe, r.atual_ton_ano > 0.0)


def _pode_ser_aco(base: Caso) -> bool:
    """Um aço da biblioteca, ou um material dúctil do usuário (que pode ser um aço ensaiado: na dúvida, o aviso sai)."""
    if base.material == materiais.USUARIO:   # sem os números dele: a base de tubo reto não os lê, e podem faltar
        return base.mat_ductilidade == Ductilidade.DUCTIL.value
    return materiais.material(base.material).grupo is Grupo.ACO


def _aviso_carcaca(e_adm_mm: float, base: Resultado, fracao: float) -> list[Aviso]:
    """4.11 d): a sobre-espessura contra a erosão tolerável da carcaça da base (a espessura da fita × a fração dela)."""
    toleravel = base.intermediarios.get("erosao_toleravel_mm")
    if toleravel is None:
        return [Aviso("aviso.gestao.carcaca_sem_fita", {"fracao": fracao})]
    if e_adm_mm <= toleravel.valor or math.isclose(e_adm_mm, toleravel.valor, rel_tol=REL_IGUAL):
        return []
    return [Aviso("aviso.gestao.carcaca_acima", {"valor": e_adm_mm, "toleravel": toleravel.valor})]


def curva_velocidade(resultado: ResultadoGestao, v_inicio: float, v_fim: float,
                     pontos: int = 101) -> list[PontoVelocidade]:
    """(V [m/s], a areia que a erosão aceita [ton/ano], fora de uma faixa ou não) com todas as vazões da base escaladas
    (core/dnv/escala_escoamento.py), de `v_inicio` a `v_fim`; V é a velocidade da classe (a de jusante na redução).
    A areia é None onde a erosão não limita."""
    a, b = exigir_positivo("V_m", v_inicio), exigir_positivo("V_m", v_fim)
    if not a < b:
        raise ErroEntrada("erro.sensibilidade_faixa", inicio=a, fim=b)
    saida: list[PontoVelocidade] = []
    for i in range(pontos):
        v = a + (b - a) * i / (pontos - 1)
        caso = escalar(resultado.caso_base, v / resultado.v_m)
        saida.append(ponto(caso, v, _erosao_ton_ano(resultado.entradas, executor.calcular(caso))))
    return saida
