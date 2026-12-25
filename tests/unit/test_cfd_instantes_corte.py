"""A VELOCIDADE NO CORTE EM CADA INSTANTE (core/cfd/instantes_corte.py): cada cor contra as duas células que se encostam nela, achadas pela topologia
da malha, e a média, a oscilação e a escala contra as contas feitas à parte."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pytest

from core.cfd import campos, instantes_corte, ordem_celulas, plano_corte
from core.cfd.contorno import VELOCIDADE
from core.cfd.dicionario import ErroFormato
from core.geometria.exibicao import Exibicao
from core.geometria.faixa import FaixaPedida
from core.geometria.primitivas import EscalaCores, Mapa
from tests.malha_casos import caso
from tests.unit.test_cfd_desenho_campos import _chave, _faces_do_plano, _pecas

TEMPOS = [0.25, 0.5, 0.75]


def _gravados(tmp_path: Path, res) -> tuple[list[Path], list[np.ndarray]]:
    """Três instantes com uma velocidade ao acaso em cada célula, na ordem do solver."""
    sorteio, velocidades = np.random.default_rng(5), []
    pastas = [tmp_path / repr(t) for t in TEMPOS]
    for pasta in pastas:
        velocidades.append(sorteio.uniform(-30.0, 40.0, (res.malha.n_celulas, 3)))
        campos.escrever(pasta / VELOCIDADE, "volVectorField", {"dimensions": [0, 1, -1, 0, 0, 0, 0], "internalField": None, "boundaryField": {}},
                        velocidades[-1])
    return pastas, velocidades


def _lidos(res, pastas):
    return list(instantes_corte.ler(res, pastas, TEMPOS))


@pytest.mark.parametrize("nome", ["curva", "te", "reducao"])
def test_cada_instante_mostra_a_media_das_duas_celulas(tmp_path, nome):
    res, corte = caso(nome), plano_corte.do_corte(caso(nome))
    pastas, velocidades = _gravados(tmp_path, res)
    *antes, instantes = _lidos(res, pastas)
    assert antes == [None, None] and instantes.tempos == tuple(TEMPOS)
    lugares, chaves = ordem_celulas.lugares(res.malha), [_chave(q) for q in instantes.papel.faces.quadrilateros]
    por_instante = []
    for u, da_leitura in zip(velocidades, instantes.velocidade):
        modulo = lugares.em_ordem(res.malha, np.array([math.hypot(*linha) for linha in u.tolist()]))
        do_plano = _faces_do_plano(res.malha, modulo, np.array(corte.centro), corte.eixos)
        por_instante.append([do_plano[c][0] for c in chaves])
        assert da_leitura.tolist() == pytest.approx(por_instante[-1], rel=1e-14)
    # os campos que saem de todos
    medias = [math.fsum(v) / 3.0 for v in zip(*por_instante)]
    oscila = [math.sqrt(math.fsum((x - m) ** 2 for x in v) / 3.0) for v, m in zip(zip(*por_instante), medias)]
    assert instantes.valores(instantes_corte.MEDIA).tolist() == pytest.approx(medias, rel=1e-13)
    assert instantes.valores(instantes_corte.OSCILACAO).tolist() == pytest.approx(oscila, rel=1e-10)


def test_a_escala_e_uma_so_para_todos_os_instantes(tmp_path):
    res = caso("curva")
    instantes = _lidos(res, _gravados(tmp_path, res)[0])[-1]
    todos = instantes.velocidade.reshape(-1).tolist()
    # com as cores suaves a escala desce até à velocidade da parede, zero
    for exibicao, menor, nota in ((Exibicao(suave=False), min(todos), "des.nota.cfd_por_celula"), (Exibicao(), 0.0, "des.nota.cfd_suave_parede")):
        for k in range(3):
            des = instantes_corte.desenhar(instantes, instantes_corte.INSTANTE, k, exibicao)
            (mapa,), (escala,) = _pecas(des, Mapa), _pecas(des, EscalaCores)
            assert mapa.valores.tolist() == instantes.velocidade[k].tolist()
            assert mapa.faixa == escala.faixa and (mapa.faixa.minimo, mapa.faixa.maximo) == (menor, max(todos))
            assert [i.valor for i in des.legenda] == [menor, max(todos)] and escala.unidade == "m/s"
            assert des.notas == ["des.nota.cfd_campo_corte", "des.nota.cfd_tempo_instante", nota]
        for campo in (instantes_corte.MEDIA, instantes_corte.OSCILACAO):
            des = instantes_corte.desenhar(instantes, campo, exibicao=exibicao)
            mapa, = _pecas(des, Mapa)
            assert (mapa.faixa.minimo, mapa.faixa.maximo) == (min(mapa.valores) if menor else 0.0, max(mapa.valores)) == mapa.extremos()
            assert des.notas[1:] == ["des.nota.cfd_tempo_" + campo, nota]
    # a escala logarítmica começa no menor valor acima de zero da janela inteira, também quando ele é de outro instante
    log = instantes_corte.desenhar(instantes, instantes_corte.INSTANTE, 1, Exibicao(faixa=FaixaPedida(logaritmica=True)))
    mapa, = _pecas(log, Mapa)
    assert (mapa.faixa.minimo, mapa.faixa.maximo, mapa.faixa.logaritmica) == (min(v for v in todos if v > 0.0), max(todos), True)
    assert log.notas[-1] == "des.nota.cfd_log" and [i.valor for i in log.legenda] == [0.0, max(todos)]


def test_um_arquivo_que_nao_serve(tmp_path):
    """O de outra malha, um cortado ao meio e um que não está lá: quem lê sabe qual, pelos que já vieram."""
    res = caso("curva")
    pastas, velocidades = _gravados(tmp_path, res)
    arquivo = pastas[1] / VELOCIDADE
    inteiro = arquivo.read_bytes()

    def vieram(erro) -> int:
        lidos = 0
        with pytest.raises(erro):
            for _ in instantes_corte.ler(res, pastas, TEMPOS):
                lidos += 1
        return lidos
    campos.escrever(arquivo, "volVectorField", {"dimensions": [0, 1, -1, 0, 0, 0, 0], "internalField": None, "boundaryField": {}}, velocidades[1][:-1])
    assert vieram(ValueError) == 1
    arquivo.write_bytes(inteiro[:len(inteiro) // 2])
    assert vieram(ErroFormato) == 1
    arquivo.unlink()
    assert vieram(OSError) == 1
