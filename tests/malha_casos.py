"""Os casos das réguas da malha: a mesma conta da tela (core/cfd/dominio.py), com tamanhos grossos e o trecho a montante curto,
para correrem em segundos."""
from __future__ import annotations

import functools
import math
from dataclasses import replace

from core.cfd import dominio
from core.cfd.caso_carcaca import CasoCarcaca
from core.cfd.caso_cfd import CasoCFD, Identidade
from core.cfd.caso_choke import CasoChoke
from core.cfd.caso_malha import CasoMalha
from core.cfd.dominio import ResultadoCFD
from core.dnv import executor
from core.dnv import rota as rota_dnv
from core.dnv.caso import Caso
from core.geometria import rota as rotag
from core.geometria.camadas.dados import Tira
from core.geometria.riser import CARCACA, Camada
from tests.unit.test_cfd_dominio import FLEXIVEL, _no, _riser

# o gás de um dos ensaios em escala real: a parede vê o mesmo y⁺ com uma célula bem maior que a da água
GAS = Caso(componente="curva", d=0.0978, r=1.75, d2=0.0762, alfa_reducao=30.0, h_solda=0.003, v_ls=0.0, v_gs=29.3, rho_g=30.0,
           mu_g=1.5e-5, rho_l=1000.0, mu_l=1.0e-3, d_p_um=280.0)
AGUA = replace(GAS, d=0.1, r=1.5, v_ls=5.0, v_gs=0.0, d_p_um=250.0)
GROSSA = CasoMalha(y_mais=200.0, tamanho_alvo_d=0.1, tamanho_componentes_d=0.15, tamanho_tubo_d=0.25)
MONTANTE_D = 8.0        # no lugar do comprimento da conta, que neste gás passa de 70 D
D = GAS.d
HASTE = 0.0127          # o diâmetro da haste das sondas destas réguas [m]
T2, T3 = Identidade("no", 2, "te_cego"), Identidade("no", 3, "te_cego")
# um choke pequeno: a galeria da análise de erosão, e a guarnição com as janelas abertas
GALERIA = replace(GAS, componente="choke_galeria", d=0.1, r_galeria=0.07, folga=0.04, h_galeria=0.12)
GUARNICAO = CasoChoke(d_furo=0.1, n_janelas=4, d_janela=0.04, abertura=0.045, l_furo=0.05)
# um duto flexível de 2 polegadas numa curva de 10 D, com uma tira do tamanho das publicadas (o passo, a folga e a altura)
DUTO = replace(FLEXIVEL, d=0.0508, mbr=0.508, v_ls=0.0, v_gs=20.0, rho_g=70.0, mu_g=1.3e-5, d_p_um=150.0)
TIRA = Tira(espessura=0.8, largura=45.0, passo=10.0, entradas=1, folga=3.0, folga_min=2.5, folga_max=3.6, r_gancho=0.4, r_alma=0.4, r_fundo=0.4,
            angulo_alma=75.0, sentido="direita", frente="gancho")
ALTURA_DA_TIRA = 4.2      # a espessura da camada [mm]


def isolado(componente: str, malha: CasoMalha = GROSSA, base: Caso = GAS, caso: dict | None = None, **cfd) -> ResultadoCFD:
    """Um componente sozinho; `caso`: o que muda na análise de erosão, e o resto, na de CFD."""
    objeto = replace(base, componente=componente, **(caso or {}))
    cfd.setdefault("l_montante_d", MONTANTE_D)
    return dominio.calcular(CasoCFD(malha=malha, **cfd), objeto, executor.calcular(objeto))


def sonda(malha: CasoMalha = CasoMalha(h1_um=1500.0, tamanho_alvo_d=0.15, tamanho_componentes_d=0.2, tamanho_tubo_d=0.4, margem_d=0.0),
          alfa: float = 45.0, **cfd) -> ResultadoCFD:
    """Uma sonda sozinha, com o corte curto e uma malha de umas 30 mil células."""
    entradas = {"d_haste": HASTE, "l_reciclo_d": 0.5, "l_montante_d": 2.5, "l_jusante_d": 2.5, **cfd}
    return isolado("sonda", malha, caso={"alfa_sonda": alfa}, **entradas)


def choke(malha: CasoMalha = CasoMalha(h1_um=1500.0, tamanho_alvo_d=0.14, tamanho_tubo_d=0.35, crescimento=1.4), guarnicao: dict | None = None,
          caso: dict | None = None, **cfd) -> ResultadoCFD:
    """Um choke com o corte curto e uma malha de umas 100 mil células; `guarnicao`: o que muda em GUARNICAO, e `caso`, em GALERIA."""
    entradas = {"choke": replace(GUARNICAO, **(guarnicao or {})), "l_montante_d": 4.0, "l_jusante_d": 4.0, **cfd}
    return isolado("choke_galeria", malha, GALERIA, caso, **entradas)


def carcaca(malha: CasoMalha = CasoMalha(h1_um=300.0, crescimento=1.4, tamanho_alvo_d=0.2, tamanho_componentes_d=0.3, tamanho_tubo_d=0.5, margem_d=0.0),
            tira: dict | None = None, caso: dict | None = None, altura: float = ALTURA_DA_TIRA, tamanho: float = 45.0,
            passos: tuple[tuple[float, float], ...] = (), disco_mm: float | None = None, **cfd) -> ResultadoCFD:
    """Um duto flexível com a carcaça exata, numa curva de 8° e com o corte curto: umas 50 mil células. `tira`: o que muda em TIRA."""
    entradas = {"l_reciclo_d": 0.5, "l_montante_d": 2.0, "l_jusante_d": 2.0, "deflexao": 8.0, **cfd}
    camada = Camada(CARCACA, altura, replace(TIRA, **(tira or {})))
    return isolado("flexivel", malha, DUTO, caso, carcaca=CasoCarcaca(True, camada, passos, tamanho, disco_mm), **entradas)


def rota(nos: list[dict], alvo: Identidade, malha: CasoMalha = GROSSA, **cfd) -> ResultadoCFD:
    objeto = rotag.validar({"linha": "producao", "nos": nos})
    cfd.setdefault("l_montante_d", MONTANTE_D)
    return dominio.calcular(CasoCFD(malha=malha, alvo=alvo, **cfd), objeto, rota_dnv.calcular(objeto, GAS))


def dobra(graus: float, componente: str = "te_cego", giro: float = 0.0) -> list[dict]:
    """Três nós com o do meio virando `graus`; `giro`: o plano da dobra em volta do primeiro trecho [°]."""
    a, g = math.radians(graus), math.radians(giro)
    lado = 3.0 * math.sin(a)
    r = 1.5 if componente == "curva" else None
    return [_no(0, 0, 0), _no(3, 0, 0, componente, r), _no(3.0 + 3.0 * math.cos(a), lado * math.cos(g), lado * math.sin(g))]


def _riser_no_tdp(**mudancas) -> ResultadoCFD:
    entradas, conta = _riser(**mudancas)
    return dominio.calcular(CasoCFD(malha=GROSSA), entradas, conta)


def _riser_fora_do_plano() -> ResultadoCFD:
    """O alvo é um ponto do meio, e a curva dele muda de plano."""
    pontos = [dict(zip("xyz", p)) for p in ((0.0, 0.0, 0.0), (1.0, 0.0, -10.0), (5.0, 2.0, -20.0), (14.0, 9.0, -25.0),
                                            (40.0, 20.0, -26.0))]
    return _riser_no_tdp(fonte="pontos", pontos=pontos)


CASOS = {
    "tubo_reto": lambda: isolado("tubo_reto"),
    "curva": lambda: isolado("curva"),
    "curva_y50": lambda: isolado("curva", replace(GROSSA, y_mais=50.0)),
    "curva_fechada": lambda: isolado("curva", caso={"r": 0.8}),
    "flexivel": lambda: isolado("flexivel", base=FLEXIVEL),
    "riser": _riser_no_tdp,
    "riser_fora_do_plano": _riser_fora_do_plano,
    "reducao": lambda: isolado("reducao"),
    "reducao_60": lambda: isolado("reducao", caso={"alfa_reducao": 60.0}),
    "duas_curvas": lambda: rota([_no(0, 0, 0), _no(3, 0, 0, "curva", 1.5), _no(3, 0.8, 0, "curva", 1.5), _no(3, 0.8, 3)],
                                Identidade("no", 3, "curva")),
    "te": lambda: isolado("te_cego"),
    "te_y50": lambda: isolado("te_cego", replace(GROSSA, y_mais=50.0)),
    "te_curto": lambda: isolado("te_cego", perna_cega_d=0.2),
    "te_45": lambda: rota(dobra(45.0), T2),
    "te_120": lambda: rota(dobra(120.0), T2),
    "dois_tes": lambda: rota([_no(0, 0, 0), _no(3, 0, 0, "te_cego"), _no(3, 0.5, 0, "te_cego"), _no(3, 0.5, 3)], T2),
    "te_curva": lambda: rota([_no(0, 0, 0), _no(3, 0, 0, "te_cego"), _no(3, 0.25, 0, "curva", 1.5), _no(3, 0.25, 3)], T2),
    "curva_te": lambda: rota([_no(0, 0, 0), _no(3, 0, 0, "te_cego"), _no(3, 0.25, 0, "curva", 1.5), _no(3, 0.25, 3)],
                             Identidade("no", 3, "curva")),
    "te_reducao": lambda: rota([_no(0, 0, 0), _no(3, 0, 0, "te_cego"), _no(3, 0.2, 0, "reducao")], T2),
    "solda_face": lambda: isolado("solda_face"),
    "solda_jusante": lambda: isolado("solda_jusante"),
    "solda_5": lambda: isolado("solda_face", alfa_cordao=5.0),
    "solda_90": lambda: isolado("solda_face", alfa_cordao=90.0),
    "solda_alta": lambda: isolado("solda_face", h_cordao=0.020),
    "solda_te": lambda: rota([_no(0, 0, 0), _no(3, 0, 0, "solda_face"), _no(3.3, 0, 0, "te_cego"),
                              _no(3.3, 0.25, 0, "solda_jusante"), _no(3.3, 3, 0)], T3),
    "solda_na_ponta": lambda: rota([_no(0, 0, 0, "solda_jusante"), _no(0.05, 0, 0, "solda_jusante"), _no(3, 0, 0)],
                                   Identidade("no", 1, "solda_jusante")),
}


@functools.lru_cache(maxsize=None)
def caso(nome: str) -> ResultadoCFD:
    """O resultado de um caso, uma vez por processo; a malha dele existe."""
    res = CASOS[nome]()
    assert res.malha is not None, (nome, res.sem_malha.chave, res.sem_malha.params)
    return res
