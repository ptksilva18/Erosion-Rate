"""O QUE SE DIZ de uma erosão gravada, comparada com a análise de agora: de que análise é o estudo de malha dela, e os avisos juntos.

A conta dos avisos está em cada um dos módulos: os das partículas e do pico em core/cfd/resultado_areia.py, os da malha em
core/cfd/estudo_malha.py, e o do disco mais largo que a haste de uma sonda, ou que a volta de uma tira da carcaça, aqui.
Aqui eles se juntam, na ordem em que se leem: o que falta à conta, e depois o que o número não garante.
"""
from __future__ import annotations

from core.cfd import digital, estudo_malha, lancamento, resultado_areia
from core.cfd.caso_disco import CONVERGIU, EscoamentoGravado
from core.cfd.dominio import ResultadoCFD
from core.cfd.erosao_disco import ErosaoGravada
from core.cfd.tempo_disco import TempoGravado
from core.dnv.avisos import Aviso

# o que um escoamento no tempo mede por si, e de que ele tem o seu próprio aviso (core/cfd/tempo_disco.py)
SO_DO_PERMANENTE = frozenset({"aviso.cfd.nao_assentou", "aviso.cfd.energia", "aviso.cfd.refluxo", "aviso.cfd.pressao_da_entrada"})


RENTE = 1.0e-9                        # o arredondamento de um disco pedido igual ao da tira


def do_permanente(escoamento: EscoamentoGravado, tempo: TempoGravado | None) -> list[Aviso]:
    """Os do escoamento permanente que valem para a erosão. Quando os grãos andaram no que muda no tempo, os números dela não são os da última
    iteração, e o permanente é só a partida: ficam os da malha, do atrito, da densidade e do Mach, que o outro não mede de novo."""
    return [a for a in escoamento.avisos() if tempo is None or a.chave not in SO_DO_PERMANENTE]


def estudo_atual(res: ResultadoCFD, gravada: ErosaoGravada) -> bool:
    return gravada.estudo is not None and digital.mesma(gravada.estudo.impressao, estudo_malha.impressao(
        lancamento.impressao(res), resultado_areia.impressao(res), res.entradas))


def celula_do_grao(res: ResultadoCFD) -> float:
    """A altura da primeira célula na parede em partes do d50."""
    return res.malha.secao.h1 / (res.caso.d_p_um * 1.0e-6)


def _do_disco(res: ResultadoCFD) -> list[Aviso]:
    """O disco no meio da face da ponta passa da borda dela quando é mais largo que a haste; numa tira da carcaça, passa da volta que recebe o escoamento."""
    disco, da_tira = 2.0 * resultado_areia.raio_do_disco(res), res.malha.disco_da_tira
    if da_tira is not None:
        return [Aviso("aviso.cfd.disco_na_tira", {"disco": disco * 1.0e3, "volta": da_tira * 1.0e3})] if disco > da_tira * (1.0 + RENTE) else []
    haste = next((2.0 * c.haste.raio for c in res.dominio.componentes if c.haste is not None and res.malha.sonda_no_alvo), None)
    return [Aviso("aviso.cfd.disco_na_haste", {"disco": disco * 1.0e3, "haste": haste * 1.0e3})] if haste is not None and disco > haste else []


def avisos(res: ResultadoCFD, escoamento: EscoamentoGravado, gravada: ErosaoGravada, tempo: TempoGravado | None = None) -> list[Aviso]:
    """Os de uma erosão das entradas de agora, com números; `tempo`: o escoamento no tempo em que os grãos andaram. O permanente de onde ele partiu não
    precisa de ter convergido."""
    saida = [] if tempo is None else tempo.avisos()
    saida += resultado_areia.avisos(gravada.numeros, res.entradas.areia, tempo is not None or escoamento.fim == CONVERGIU, resultado_areia.carga(res.caso))
    if gravada.numeros.pico is not None:                 # sem erosão não há um pico que dependa da malha
        saida += _do_disco(res)
        saida += estudo_malha.avisos(gravada.estudo, estudo_atual(res, gravada), estudo_malha.semelhantes(res.entradas))
    return saida
