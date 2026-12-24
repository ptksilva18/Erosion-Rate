"""QUANDO O ESCOAMENTO CONVERGIU: os resíduos embaixo do alvo E os monitores parados. Resíduo baixo sozinho não fecha a
conta: uma queda de pressão que ainda anda é um escoamento que ainda muda.

OS RESÍDUOS. O solver divide o de cada equação pelo tamanho dos termos dela. Uma componente da velocidade que quase não existe (as
transversais num tubo reto) fica assim dividida por quase nada, e o resíduo dela mede o ruído. Aqui o de cada componente da velocidade
pesa pelo maior módulo dela no domínio sobre o da maior das três: vira o erro dela na escala da velocidade do escoamento.
    R_i = r_i·max|U_i|/max(max|U_x|, max|U_y|, max|U_z|)
Vale o maior das últimas ULTIMAS iterações, porque um resíduo oscila.

OS MONITORES, na janela pedida: a queda de pressão entre a entrada e a saída e a tensão média na parede-alvo variam, do menor ao maior
valor, menos que a fração pedida do maior; e a vazão na saída é a da entrada, a menos da mesma fração.

A VAZÃO QUE NÃO PASSA. Num fluido que se comprime, a pressão da saída desce até a da entrada ser a do caso (core/cfd/contorno.py), e não desce além da que
daria a velocidade do som ali. Quando ela fica nesse piso e a da entrada, acima da do caso, ainda cresce, não há escoamento permanente para achar: com a
velocidade da entrada fixa, uma pressão maior nela leva mais massa, que pede mais pressão ainda. `presa_no_som` o vê em NO_SOM iterações seguidas.

A conta se olha de PASSO em PASSO iterações, contadas de onde a corrida parte: as em que o solver grava os campos (core/cfd/numerica.py).
O resultado é o da primeira em que ela convergiu, por mais que o solver tenha andado enquanto o programa a olhava: com o mesmo número
de processos, uma corrida repetida dá o mesmo resultado.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from core.cfd.caso_escoamento import CasoEscoamento
from core.cfd.contorno import VELOCIDADE
from core.cfd.monitores import P_ENTRADA, TENSAO, VAZAO, Historico

PASSO = 50                # de quantas em quantas iterações o solver grava e a convergência se olha
ULTIMAS = 10
NO_SOM = 100              # iterações seguidas com a saída no piso, para dizer que a vazão não passa


@dataclass(frozen=True)
class Convergencia:
    iteracao: int                     # a última do histórico
    residuos: dict[str, float]        # cada equação → o maior das últimas ULTIMAS iterações, com o peso
    variacoes: dict[str, float]       # cada monitor → quanto ele variou na janela, em fração
    janela_cheia: bool                # se já houve iterações para a janela inteira
    residuos_ok: bool
    monitores_ok: bool

    @property
    def convergiu(self) -> bool:
        return self.residuos_ok and self.monitores_ok


def pesados(h: Historico) -> dict[str, np.ndarray]:
    """O resíduo de cada equação em cada iteração, os da velocidade com o peso deles (o docstring do módulo)."""
    maior = h.velocidade.max(axis=1)
    pesos = {VELOCIDADE + eixo: h.velocidade[:, i] / np.where(maior > 0.0, maior, 1.0) for i, eixo in enumerate("xyz")}
    return {nome: valores * pesos.get(nome, 1.0) for nome, valores in h.residuos.items()}


def _variacao(valores: np.ndarray) -> float:
    maior = float(np.abs(valores).max())
    return 0.0 if maior == 0.0 else float(np.ptp(valores)) / maior        # um «nan» continua «nan», que não é menor que nada


def avaliar(h: Historico, caso: CasoEscoamento, ate: int | None = None) -> Convergencia | None:
    """Em que pé está a conta na iteração `ate` (a última, sem ela). None sem nenhuma iteração."""
    fim = len(h) if ate is None else int(np.searchsorted(h.iteracao, ate, side="right"))
    if fim == 0:
        return None
    ultimas, janela = slice(max(0, fim - ULTIMAS), fim), slice(max(0, fim - caso.janela), fim)
    residuos = {nome: float(valores[ultimas].max()) for nome, valores in pesados(h).items()}
    variacoes = {P_ENTRADA: _variacao(h.p_entrada[janela]), TENSAO: _variacao(h.tensao[janela]),
                 VAZAO: float(np.abs(h.vazao[janela] / h.vazao_entrada[janela] - 1.0).max())}
    cheia = fim >= caso.janela
    return Convergencia(int(h.iteracao[fim - 1]), residuos, variacoes, cheia, all(r <= caso.residuo for r in residuos.values()),
                        cheia and all(v <= caso.variacao for v in variacoes.values()))


def presa_no_som(h: Historico, p0: float, p_do_som: float) -> bool:
    """Se a vazão não passa pelo corte (o docstring do módulo). `p0`: a pressão da entrada pedida; `p_do_som`: o piso da pressão da saída [Pa]."""
    if h.p_absoluta is None or len(h) < NO_SOM:
        return False
    entrada = h.p_absoluta[-NO_SOM:]
    na_saida = entrada - h.p_entrada[-NO_SOM:]
    no_piso = na_saida <= p_do_som * (1.0 + 1.0e-6)                 # o arquivo do monitor é texto: as últimas casas ficam nele
    return bool(np.all(no_piso) and np.all(entrada > p0) and entrada[-1] > entrada[0])


def quando(h: Historico, caso: CasoEscoamento, desde: int) -> int | None:
    """A primeira das iterações `desde` + PASSO, `desde` + 2·PASSO, … em que a conta convergiu; None quando nenhuma. `desde`: a de onde a
    corrida parte, ou a última já olhada dela."""
    if len(h) == 0:
        return None
    for n in range(desde + PASSO, int(h.iteracao[-1]) + 1, PASSO):
        conta = avaliar(h, caso, n)
        if conta is not None and conta.convergiu:
            return n
    return None
