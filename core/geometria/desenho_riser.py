"""Os DESENHOS do riser flexível (a aba Model da análise «riser»), como peças do domínio (core/geometria/primitivas.py),
sem Qt.

O PERFIL (`desenhar_perfil`): a linha no plano vertical, com a coordenada horizontal DESENVOLVIDA u desde o topo
(core/geometria/riser.py) e a altura z, ambas em metros e na MESMA escala (o desenho não distorce a vertical). Cada
trecho entre pontos seguidos é um `Tubo` com o número (desde 0) do ponto de BAIXO do trecho: a tela o pinta pela
perda calculada naquele ponto, quando o raio do perfil é o da conta. O topo, o fim (o TDP, na catenária) e o ponto de
MENOR raio levam um texto que se arrasta (o arranjo, core/geometria/arranjo.py); o menor raio, uma marca. Quando o
menor raio é o do fim (sempre, na catenária: o TDP), o texto é um só, «TDP · R mín = …». Na catenária, o fundo e as
cotas da altura h e do alcance horizontal X (do topo ao TDP).

A SEÇÃO (`desenhar_secao`): o furo com o D mínimo da carcaça (o D da base) e as camadas de dentro para fora, cada uma
um círculo no raio de fora dela, nas espessuras que o usuário deu — o desenho em ESCALA, sem nenhum valor de
especificação. A camada que tem os dados dela (core/geometria/camadas/) mostra por dentro os fios, os perfis, as fitas
ou a tira da carcaça, na forma e no ângulo deles (core/geometria/camadas/secoes.py), e uma capa em subcamadas, as
divisões delas. Cada camada leva o seu nome num texto que se arrasta, posto fora do círculo numa coluna e ligado ao
meio da camada pela linha de chamada (os nomes dentro dos anéis finos saíam uns em cima dos outros: captura da fase 4).

Os tamanhos que não são dado (o afastamento das cotas, o fundo além do TDP) são frações da extensão do desenho:
esquemáticos.
"""
from __future__ import annotations

import math

from core.geometria import corte_camadas
from core.geometria.camadas import conferencia, secoes
from core.geometria.camadas.medidas import Medida
from core.geometria.lado_livre import ACIMA_E_A_DIREITA, direcao, encaixe, lado_livre
from core.geometria.primitivas import Circulo, Cota, Desenho, Linha, Marca, Poligono, Rotulo, Tubo
from core.geometria.riser import Camada, Perfil

FRACAO_COTA = 0.05     # o afastamento das cotas, em fração da extensão do desenho
FRACAO_FUNDO = 0.15    # quanto o fundo passa do TDP, idem
ANGULO_CHAMADA = 20.0  # a seção: o raio [°, do eixo x] em que cada nome de camada se liga à sua camada
FRACAO_TEXTOS = 1.3    # a seção: a coluna dos nomes, em raios externos à direita do centro
ALTURA_TEXTOS = 0.9    # a seção: os nomes de −0.9 a +0.9 raio externo na vertical, igualmente espaçados
IDENT_TOPO, IDENT_FIM, IDENT_R_MIN = "riser:topo", "riser:fim", "riser:rmin"


def ident_camada(numero: int) -> str:
    """O nome do texto da camada `numero` (desde 1, de dentro para fora) no arranjo."""
    return f"camada:{numero}"


def _extensao(pontos: list[tuple[float, float]]) -> float:
    xs = [p[0] for p in pontos]
    ys = [p[1] for p in pontos]
    return math.hypot(max(xs) - min(xs), max(ys) - min(ys))


def desenhar_perfil(perfil: Perfil) -> Desenho:
    des = Desenho("riser")
    papel = [(p.u, p.z) for p in perfil.pontos]
    escala = _extensao(papel)
    for i in range(1, len(papel)):
        des.add(Tubo(papel[i - 1], papel[i], i))
    catenaria = perfil.catenaria
    if catenaria is not None:
        x_tdp = papel[-1][0]
        des.add(Linha((-FRACAO_FUNDO * escala, 0.0), (x_tdp + FRACAO_FUNDO * escala, 0.0), "eixo"),
                Cota((0.0, 0.0), (0.0, catenaria.h), FRACAO_COTA * escala, "des.cota.h_riser", catenaria.h, "m",
                     ident="cota:h"),
                Cota((x_tdp, 0.0), (0.0, 0.0), FRACAO_COTA * escala, "des.cota.x_riser", catenaria.alcance, "m",
                     ident="cota:x"))
    menor = perfil.menor_raio
    no_fim = menor is not None and menor.numero == len(papel)   # na catenária o menor raio é sempre o do TDP
    # os textos do lado que as linhas do ponto deixam livre. Na catenária o topo tem à esquerda a chamada da cota da altura; e o riser chega deitado
    # ao TDP e sobe logo ali: o texto começa À DIREITA do ponto, por cima do fundo
    no_topo = encaixe(lado_livre([direcao(papel[0], papel[1]), *([(-1.0, 0.0)] if catenaria is not None else [])]))
    no_ultimo = ACIMA_E_A_DIREITA if catenaria is not None else encaixe(lado_livre([direcao(papel[-1], papel[-2])]))
    des.add(Rotulo(papel[0], "des.riser.topo", ident=IDENT_TOPO, encaixe=no_topo))
    if no_fim:  # um texto só no fim: dois textos no mesmo ponto sairiam um em cima do outro (captura da fase 4)
        des.add(Rotulo(papel[-1], "des.riser.tdp_r_min" if catenaria is not None else "des.riser.fim_r_min",
                       (("r", menor.r),), ident=IDENT_FIM, encaixe=no_ultimo))
    else:
        des.add(Rotulo(papel[-1], "des.riser.tdp" if catenaria is not None else "des.riser.fim", ident=IDENT_FIM, encaixe=no_ultimo))
    if menor is not None:
        ponto = papel[menor.numero - 1]
        des.add(Marca(ponto))
        if not no_fim:
            lado = lado_livre([direcao(ponto, papel[menor.numero - 2]), direcao(ponto, papel[menor.numero])])
            des.add(Rotulo(ponto, "des.riser.r_min", (("r", menor.r),), ident=IDENT_R_MIN, encaixe=encaixe(lado)))
    ultimo = perfil.pontos[-1]
    if catenaria is not None:
        des.anotar("des.leg.riser.comprimento_arco", catenaria.comprimento, "m", "catenária")
        des.anotar("des.leg.riser.a", catenaria.a, "m", "catenária")
        des.anotar("des.leg.riser.alcance", catenaria.alcance, "m", "catenária")
    else:
        des.anotar("des.leg.riser.comprimento_poligonal", ultimo.s, "m", "geometria")
    if menor is not None:
        des.anotar("des.leg.riser.r_min", menor.r, "m", "geometria")
        des.anotar("des.leg.riser.s_r_min", menor.s, "m", "geometria")
    des.notas.append("des.nota.riser_desenvolvido")
    des.notas.append("des.nota.riser_catenaria" if catenaria is not None else "des.nota.riser_menger")
    return des


def _estilo_da_face(camada: Camada, m: Medida) -> str:
    """O das faces de uma camada. Uma carcaça com os dados dela já se vê na forma da tira: as faces são só até onde ela chega."""
    if camada.tipo != "carcaca":
        return "parede"
    return "tangente" if secoes.formas(m) else "carcaca"


def desenhar_secao(d: float, camadas: tuple[Camada, ...]) -> Desenho:
    """O furo de diâmetro `d` [m] e as camadas [mm] de dentro para fora (o docstring do módulo)."""
    des = Desenho("secao")
    raio = d / 2.0
    medidas = conferencia.medir(d, camadas).camadas
    des.add(Circulo((0.0, 0.0), raio, _estilo_da_face(camadas[0], medidas[0]) if camadas else "parede"),
            Cota((-raio, 0.0), (raio, 0.0), 0.0, "des.cota.d_min", d, "m"))
    espessuras: list[float] = []
    meios: list[float] = []
    for m in medidas:
        for f in secoes.formas(m):
            des.add(*(Poligono(tuple((x / 1000.0, y / 1000.0) for x, y in p.tolist()), corte_camadas.estilo(m))
                      for p in secoes.no_corte_transversal(f, m.dentro)))
        des.add(*(Circulo((0.0, 0.0), r / 1000.0, "tangente") for r in corte_camadas.subcamadas(m)))
    for camada, m in zip(camadas, medidas):
        espessuras.append(camada.espessura_mm)
        dentro = raio
        raio = d / 2.0 + math.fsum(espessuras) / 1000.0
        des.add(Circulo((0.0, 0.0), raio, _estilo_da_face(camada, m)))
        meios.append((dentro + raio) / 2.0)
        des.anotar("camada." + camada.tipo, camada.espessura_mm, "mm", "usuário")
    # os nomes FORA do círculo, numa coluna à direita (a de dentro embaixo, a de fora em cima), cada um ligado ao meio
    # da sua camada, num raio a ANGULO_CHAMADA, pela linha de chamada: as linhas não se cruzam (as âncoras e os textos
    # na mesma ordem). Esquemático: o lugar dos textos não é dado.
    n = len(camadas)
    angulo = math.radians(ANGULO_CHAMADA)
    for numero, (camada, meio) in enumerate(zip(camadas, meios), start=1):
        ancora = (meio * math.cos(angulo), meio * math.sin(angulo))
        altura = raio * (ALTURA_TEXTOS * (2.0 * (numero - 1) / (n - 1) - 1.0) if n > 1 else 0.0)
        des.add(Rotulo(ancora, "camada." + camada.tipo, ident=ident_camada(numero),
                       afastamento=(FRACAO_TEXTOS * raio - ancora[0], altura - ancora[1])))
    des.anotar("des.leg.riser.d_min", d, "m", "4.11 a)")
    if camadas:
        des.anotar("des.leg.riser.d_externo", d + 2.0 * math.fsum(espessuras) / 1000.0, "m", "geometria")
    des.notas.append("des.nota.secao_usuario")
    if any(camada.dados is not None for camada in camadas):
        des.notas += corte_camadas.notas(medidas)
    return des
