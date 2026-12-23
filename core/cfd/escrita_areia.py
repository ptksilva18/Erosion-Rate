"""OS ARQUIVOS DAS PARTÍCULAS para o solver, numa pasta só delas dentro da do caso (core/cfd/erosao_disco.PASTA_SOLVER), sem rodar nada:

    constant/polyMesh/, 0/      a malha e os campos do escoamento convergido (execucao/pastas.py os põe lá, sem copiar quando o disco deixa)
    constant/                   a gravidade, o fluido, a turbulência, a nuvem e de onde cada partícula parte (um arquivo por leva)
    system/                     o controle do tempo e os esquemas mínimos para o solver abrir a malha

O ESCOAMENTO FICA PARADO (a referência de cálculo, C.4) e a areia não o muda (C.2: a areia é pouca, e a troca é de uma via só). Cada
partícula é uma esfera (C.8) que obedece à segunda lei de Newton com
    o arrasto           o de uma esfera lisa, com o Reynolds dela até Re_p = 1000, C_D·Re_p = 24·(1 + Re_p^(2/3)/6) (Putnam, 1961); acima, C_D =
                        0.424 (Amsden, O'Rourke e Butler, 1989), a forma do solver
    o peso e o empuxo   m_p·g·(1 − ρ/ρ_p)
    o gradiente de pressão do escoamento, ρ/ρ_p·m_p·Du/Dt, e
    a massa virtual     C_vm = 1/2, a da esfera
A turbulência espalha as partículas (C.2): a cada redemoinho que uma encontra, a velocidade do fluido que ela vê ganha uma parte sorteada,
numa direção qualquer e com o tamanho de desvio padrão √(2k/3), que dura o tempo do redemoinho ou o de a partícula o atravessar (a ideia
de Gosman e Ioannides, 1983). O solver só a sorteia onde o passo da partícula é menor que esse tempo. O PASSO é o que leva a partícula por
no máximo `courant` da célula em que está.

O CHOQUE. A partícula bate quando o CENTRO dela chega à parede, e não a superfície: o solver não conta o raio dela. Por isso o fluido que ela
encontra perto da parede é o da altura em que o centro dela estaria (core/cfd/fluido_do_grao.py). Ela volta com
    contra a parede     −e_n·U_n
    ao longo dela        e_t·U_t
e o solver registra o choque com a velocidade de antes (core/cfd/impactos.py).

AS LEVAS. As partículas de uma rodada partem em LEVAS iguais ao longo de um tempo de travessia do domínio, e não todas juntas: num instante
qualquer elas estão espalhadas por todo o tubo, e os processos, cada um com um pedaço dele, trabalham por igual. Como o escoamento está
parado e uma partícula não vê a outra, a hora em que ela parte não muda nada nela.

AS TRAJETÓRIAS que a tela desenha são as de umas poucas partículas, as primeiras da sequência, numa corrida à parte: a de uma rodada pediria
ao solver os lugares de todas (core/cfd/trajetorias.py).

OS CHOQUES vão para o disco a cada PASSOS_GRAVACAO passos, num arquivo por gravação: o solver guarda cada um na memória, como texto, até
gravá-lo, e um tubo comprido dá milhões. Do instante em que ele grava, os campos vão juntos; só os do último ficam.

A RODADA ACABA quando as partículas saíram (execucao/simular_areia.py manda o solver acabar) ou, para as que ficam presas num canto sem
escoamento, em TRAVESSIAS tempos de travessia.
"""
from __future__ import annotations

import hashlib
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np

from core.cfd import campos, contorno, decomposicao, dicionario, escrita_escoamento, gravidade, numerica, quinas, trajetorias
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_escoamento import LAMINAR
from core.cfd.contorno import VELOCIDADE
from core.cfd.dominio import ResultadoCFD
from core.cfd.fluido_do_grao import Visto
from core.cfd.impactos import CAMPOS
from core.cfd.injecao_areia import Partida
from core.cfd.malha_bloco import ENTRADA, PAREDE, PAREDE_ALVO, REGIOES, SAIDA
from core.cfd.monitores import CAMPOS as DOS_CAMPOS
from core.cfd.monitores import PARAR, UTILIDADES
from core.cfd.ordem_celulas import Lugares
from core.dnv import agentes, executor
from core.dnv.caso import Caso
from core.geometria.malha3d import Ponto3

VERSAO = 3                                    # sobe quando as mesmas entradas passam a dar outros choques
SOLVER = "icoUncoupledKinematicParcelFoam"    # o do solver que leva uma nuvem de partículas num escoamento parado
CHOQUES = "impacts"                           # o nome do registro dos choques no disco
LEVAS = 20
PASSOS_LEVA = 3                               # os passos de tempo entre duas levas
PASSOS_GRAVACAO = LEVAS * PASSOS_LEVA // 4   # o solver guarda os choques na memória até gravá-los: quatro vezes por travessia
TRAVESSIAS = 30.0                             # o tempo máximo de uma rodada, em tempos de travessia
MASSA_VIRTUAL = 0.5
MAXIMO_CHOQUES = 2_000_000_000                # os que o solver guarda de cada parede: todos
ACELERACAO = "fluidAcceleration"              # a do fluido (core/cfd/aceleracao.py) no disco
DO_SOLVER = "DUcDt"                           # o nome com que as forças do solver a procuram


def densidade(caso: Caso) -> float:
    return executor.densidade_particula(caso, agentes.agente(caso.agente))


def impressao(res: ResultadoCFD) -> str:
    """A dos choques: o escoamento, a areia e como ela anda e ricocheteia. O número de partículas fica de fora (mais delas continuam as
    mesmas), e também o que só entra depois, na conta da erosão: o material e o disco em que ela se mede."""
    a, caso = res.entradas.areia, res.caso
    tudo = (VERSAO, escrita_escoamento.impressao(res), densidade(caso), caso.d_p_um, a.espalhamento, a.e_normal, a.e_paralela, a.turbulencia,
            a.courant, peso(res))
    return hashlib.sha256(repr(tudo).encode("ascii")).hexdigest()


def peso(res: ResultadoCFD) -> Ponto3:
    """A gravidade no domínio [m/s²]."""
    return gravidade.vetor(res.entradas.areia.posicao, isinstance(res.base, Caso))


def travessia(res: ResultadoCFD) -> float:
    """O tempo que o fluido leva da entrada à saída com a velocidade média [s]."""
    return res.dominio.linha.comprimento / res.fluido.u


def passo(res: ResultadoCFD) -> float:
    """O passo de tempo do solver [s]: cabe um número inteiro deles entre duas levas. O das partículas é menor, o do `courant`."""
    return travessia(res) / (LEVAS * PASSOS_LEVA)


def escrever(pasta: Path, res: ResultadoCFD, partida: Partida, lugares: Lugares, processos: int, caminhos: bool = False) -> None:
    """`caminhos`: em vez dos choques, o solver grava por onde cada partícula passa."""
    registro = trajetorias.registro() if caminhos else choques()
    fluido, areia = res.fluido, res.entradas.areia
    dicionario.escrever(pasta / "constant/transportProperties", {"transportModel": "Newtonian", "nu": fluido.nu, "rhoInf": fluido.rho})
    dicionario.escrever(pasta / "constant/turbulenceProperties", numerica.turbulencia(fluido.modelo))
    _gravidade(pasta / "constant/g", peso(res))
    dicionario.escrever(pasta / f"constant/{trajetorias.NUVEM}Properties", nuvem(areia, densidade(res.caso), passo(res), fluido.modelo != LAMINAR,
                                                                         registro))
    dicionario.escrever(pasta / "system/controlDict", controle(res, caminhos))
    dicionario.escrever(pasta / "system/fvSchemes", {
        "ddtSchemes": {"default": "Euler"}, "gradSchemes": {"default": "Gauss linear"}, "divSchemes": {"default": "none"},
        "laplacianSchemes": {"default": "none"}, "interpolationSchemes": {"default": "linear"}, "snGradSchemes": {"default": "corrected"},
        "wallDist": {"method": "meshWave"}})
    dicionario.escrever(pasta / "system/fvSolution", {"solvers": {}})
    rho = densidade(res.caso)
    for leva, quais in enumerate(das_levas(len(partida.diametro))):
        _injecao(pasta / "constant" / _arquivo_da_leva(leva), partida, quais, rho)
    if processos > 1:
        decomposicao.escrever(pasta, res.malha, lugares, processos)


def das_levas(n: int) -> list[slice]:
    """As partículas de cada leva: a mesma quantidade em todas, a menos de uma."""
    cortes = [n * i // LEVAS for i in range(LEVAS + 1)]
    return [slice(a, b) for a, b in zip(cortes, cortes[1:])]


def _arquivo_da_leva(leva: int) -> str:
    return f"injection{leva}"


def _gravidade(arquivo: Path, g: Ponto3) -> None:
    corpo = dicionario.cabecalho("uniformDimensionedVectorField", arquivo.name, "constant") + dicionario.texto(
        {"dimensions": "[0 1 -2 0 0 0 0]", "value": "(" + " ".join(repr(float(x)) for x in g) + ")"})
    arquivo.write_bytes(corpo.encode("ascii"))


def escrever_fluido(pasta: Path, visto: Visto, da_regiao: Mapping[str, np.ndarray]) -> None:
    """Os campos do instante zero que o grão encontra (core/cfd/fluido_do_grao.py). `da_regiao`: que faces de `visto.gradiente` são as de cada
    parede, na ordem do solver. Nas pontas do domínio o campo é o da célula encostada.

    A velocidade na parede vai como o gradiente dela, e não como o valor: o solver das partículas trata uma parede que traz a velocidade como uma
    que anda, e devolve o grão que bate nela com essa velocidade a mais. A do gradiente ele entende como a do fluido junto dela."""
    for nome, valores in {VELOCIDADE: visto.velocidade, **visto.turbulencia}.items():
        classe, dimensoes = contorno.CLASSES[nome]
        corpo = {"dimensions": dimensoes, "boundaryField": {regiao: {"type": "zeroGradient"} for regiao in REGIOES}}
        gradientes = {regiao: visto.gradiente[quais] for regiao, quais in da_regiao.items()} if nome == VELOCIDADE else None
        campos.escrever(pasta / "0" / nome, classe, corpo, valores, gradientes, gradiente=True)
    if visto.aceleracao is not None:
        corpo = {"dimensions": "[0 1 -2 0 0 0 0]", "boundaryField": {regiao: {"type": "zeroGradient"} for regiao in REGIOES}}
        campos.escrever(pasta / "0" / ACELERACAO, "volVectorField", corpo, visto.aceleracao.celulas,
                        {regiao: visto.aceleracao.parede[quais] for regiao, quais in da_regiao.items()})


def _injecao(arquivo: Path, partida: Partida, quais: slice, rho: float) -> None:
    """Uma linha por partícula: o lugar, a velocidade, o diâmetro, a densidade e a vazão de massa dela, que não entra em conta nenhuma."""
    p, u, d = partida.posicao[quais].tolist(), partida.velocidade[quais].tolist(), partida.diametro[quais].tolist()
    linhas = [f"({x!r} {y!r} {z!r}) ({a!r} {b!r} {c!r}) {dp!r} {rho!r} 1.0" for (x, y, z), (a, b, c), dp in zip(p, u, d)]
    corpo = dicionario.cabecalho("dictionary", arquivo.name, "constant") + f"\n{len(linhas)}\n(\n" + "\n".join(linhas) + "\n)\n"
    arquivo.write_bytes(corpo.encode("ascii"))


def controle(res: ResultadoCFD, caminhos: bool = False) -> dict[str, Any]:
    dt = passo(res)
    n = round(TRAVESSIAS * LEVAS * PASSOS_LEVA)
    return {"application": SOLVER, "startFrom": "startTime", "startTime": 0, "stopAt": "endTime", "endTime": n * dt, "deltaT": dt,
            "writeControl": "timeStep", "writeInterval": n if caminhos else PASSOS_GRAVACAO, "purgeWrite": 0 if caminhos else 1,
            "writeFormat": "binary", "writePrecision": 17, "writeCompression": "off", "timePrecision": 12, "runTimeModifiable": False,
            "functions": {"stopNow": {"type": "abort", "libs": UTILIDADES, "file": f'"<case>/{PARAR}"', "action": "writeNow"},
                          **(_aceleracao() if quinas.tem(res.malha) else {})}}


def _aceleracao() -> dict[str, Any]:
    """A aceleração do fluido que o programa calculou (core/cfd/aceleracao.py) no lugar da do solver. As forças dele procuram um campo com o
    nome DO_SOLVER; sem ele, fazem a conta delas, e no fim do passo o jogam fora. O primeiro bloco lê o do disco, no começo; o segundo o põe
    com esse nome no fim de cada passo, para o seguinte. No primeiro passo não há nenhuma partícula (`nuvem`)."""
    return {"readAcceleration": {"type": "readFields", "libs": DOS_CAMPOS, "fields": f"({ACELERACAO})"},
            "giveAcceleration": {"type": "reference", "libs": DOS_CAMPOS, "field": ACELERACAO, "refValue": "(0 0 0)", "result": DO_SOLVER,
                                 "writeControl": "none"}}


def choques() -> dict[str, Any]:
    return {CHOQUES: {"type": "particlePostProcessing", "maxStoredParcels": MAXIMO_CHOQUES, "patches": f"({PAREDE} {PAREDE_ALVO})",
                      "fields": f"({' '.join(CAMPOS)})"}}


def nuvem(areia: CasoAreia, rho_p: float, dt: float, turbulento: bool, registro: dict[str, Any]) -> dict[str, Any]:
    """`registro`: o que o solver grava das partículas."""
    levas = {f"batch{i}": {
        "type": "kinematicLookupTableInjection", "inputFile": f'"{_arquivo_da_leva(i)}"', "duration": dt,
        # a leva parte no primeiro passo que começa depois desta hora; no meio de um passo, o arredondamento não a lança duas vezes
        "SOI": (i * PASSOS_LEVA + 0.5) * dt,
        # a leva inteira num passo só: o solver lança a parte inteira de (partículas da leva)·passo·parcelsPerSecond
        "parcelsPerSecond": (1.0 + 1.0e-9) / dt, "randomise": False, "massTotal": 0, "parcelBasisType": "fixed", "nParticle": 1}
        for i in range(LEVAS)}
    return {
        "solution": {"active": True, "coupled": False, "transient": True, "cellValueSourceCorrection": False, "maxCo": areia.courant,
                     "interpolationSchemes": {"rho": "cell", "U": "cellPoint", "mu": "cell", "DUcDt": "cellPoint", "curlUcDt": "cellPoint"},
                     "integrationSchemes": {"U": "analytical"}},
        "constantProperties": {"rho0": rho_p},
        "subModels": {
            "particleForces": {"sphereDrag": {}, "gravity": {}, "pressureGradient": {"U": "U"},
                               "virtualMass": {"U": "U", "Cvm": MASSA_VIRTUAL}},
            "injectionModels": levas,
            "dispersionModel": "stochasticDispersionRAS" if areia.turbulencia and turbulento else "none",
            "patchInteractionModel": "localInteraction",
            "localInteractionCoeffs": {"patches": [
                f'"({PAREDE}|{PAREDE_ALVO})"', {"type": "rebound", "e": areia.e_normal, "mu": 1.0 - areia.e_paralela},
                f'"({ENTRADA}|{SAIDA})"', {"type": "escape"}]},
            "surfaceFilmModel": "none", "stochasticCollisionModel": "none", "collisionModel": "none"},
        "cloudFunctions": registro}


def velocidade_na_entrada(res: ResultadoCFD, velocidade: np.ndarray, lugares: Lugares) -> np.ndarray:
    """A do fluido nas células da primeira camada, na ordem da seção (core/cfd/injecao_areia.partir). `velocidade`: a de cada célula, na
    ordem do solver."""
    return lugares.em_ordem(res.malha, velocidade)[0][0]
