"""SIMULAR O ESCOAMENTO (execucao/simular.py), da pasta vazia aos números: com o solver imitado (tests/solver_imitado.py), em qualquer
máquina. Com o de verdade, em test_escoamento_de_verdade.py."""
from __future__ import annotations

import math
from dataclasses import replace
from pathlib import Path
from threading import Event

import numpy as np
import pytest

from core.cfd import campos, caso_disco, dicionario, dominio, escrita_escoamento, monitores, ordem_celulas, resultado_escoamento
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_disco import CONVERGIU, ESGOTOU, INTERROMPIDO, PAROU
from core.cfd.caso_escoamento import CasoEscoamento
from core.cfd.dominio import ResultadoCFD
from core.cfd.monitores import Leitura
from core.dnv import executor
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from execucao import corrida_solver, estado, gerar_malha, pastas, prova, simular
from execucao.erros import Parado
from execucao.simular import DIVIDIR, JUNTAR, MEDIR, PARTIR, PREPARAR, RESOLVER, Alongada, Andamento, Pedido
from tests import malha_util, solver_imitado
from tests.malha_casos import caso
from tests.solver_imitado import IMITADA, Andar, imitar

CONVERGE = 250      # onde a conta de Andar converge: nas 100 anteriores a pressão muda menos de 0.1 %, e na 200 ainda não
BASE = prova.conta_da_prova()


def _calcular(entradas: CasoCFD, objeto: Caso = BASE.caso) -> ResultadoCFD:
    return dominio.calcular(entradas, objeto, executor.calcular(objeto))


def _conta(**mudancas) -> ResultadoCFD:
    """O tubo pequeno da prova, com outras entradas do escoamento."""
    return _calcular(replace(BASE.entradas, escoamento=CasoEscoamento(**mudancas)))


def _pedido(conta: ResultadoCFD, processos: int = 2, do_zero: bool = False) -> Pedido:
    return Pedido(conta, processos, do_zero, lambda l_jusante_d: _calcular(replace(conta.entradas, l_jusante_d=l_jusante_d), conta.caso))


class _Ouvinte:
    """O que `simular` contou; `ao_ouvir` pode mandar parar ou fazer cair."""

    def __init__(self, ao_ouvir=lambda _aviso: None) -> None:
        self.avisos: list = []
        self.ao_ouvir = ao_ouvir

    def __call__(self, aviso) -> None:
        self.avisos.append(aviso)
        self.ao_ouvir(aviso)

    @property
    def passos(self) -> list[str]:
        return [a for a in self.avisos if isinstance(a, str)]

    @property
    def andamentos(self) -> list[Andamento]:
        return [a for a in self.avisos if isinstance(a, Andamento)]


def _simular(pasta: Path, pedido: Pedido, ouvinte: _Ouvinte | None = None, parar: Event | None = None):
    ouvinte = ouvinte or _Ouvinte()
    return simular.simular(pedido, IMITADA, pasta, ouvinte, parar or Event()), ouvinte


@pytest.fixture(autouse=True)
def _sem_esperar(monkeypatch):
    monkeypatch.setattr(corrida_solver, "LEITURA", 0.0)


def _nomes(pasta: Path) -> set[str]:
    return {p.relative_to(pasta).as_posix() for p in pasta.rglob("*") if p.is_file()}


# ---- uma corrida inteira -------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("processos", [1, 2, 4])
def test_da_pasta_vazia_ao_escoamento_convergido(tmp_path, monkeypatch, processos):
    solver = imitar(monkeypatch)
    conta = _conta()
    fim, ouvinte = _simular(tmp_path / "caso", _pedido(conta, processos))
    g = fim.escoamento
    assert (g.fim, g.iteracao, g.numeros.iteracao, g.tentativas) == (CONVERGIU, CONVERGE, CONVERGE, ())
    assert g.impressao == escrita_escoamento.impressao(conta) and g.criterios == (1.0e-3, 0.1, 100)
    paralelo = processos > 1
    esperados = [PREPARAR, *([DIVIDIR] if paralelo else []), PARTIR, RESOLVER, *([JUNTAR] if paralelo else []), MEDIR]
    assert ouvinte.passos == [*gerar_malha.PASSOS, *esperados]
    comandos = [("blockMesh", 1), ("checkMesh", 1), *([("decomposePar", 1)] if paralelo else []), ("potentialFoam", processos),
                ("simpleFoam", processos), *([("reconstructPar", 1)] if paralelo else [])]
    assert [(c[0], n) for c, n in zip(solver.chamadas, solver.processos)] == comandos
    # o que fica: a malha, os dicionários, os campos da iteração convergida e os monitores; nada de cada processo
    assert pastas.iteracoes(fim.pasta) == [CONVERGE] and not pastas.dos_processos(fim.pasta)
    assert not (fim.pasta / "CONVERGED").exists() and not (fim.pasta / "STOP").exists()
    assert caso_disco.ler_escoamento(fim.pasta) == g
    malha = estado.ler(fim.pasta, True, conta.malha.impressao())
    assert estado.ler_escoamento(malha, escrita_escoamento.impressao(conta)).situacao == estado.ATUAL
    # o escoamento só vale com as entradas dele e com a malha que vale
    assert estado.ler_escoamento(malha, "0" * 64).situacao == estado.DE_OUTRAS
    velha = estado.ler_escoamento(estado.ler(fim.pasta, True, "0" * 64), escrita_escoamento.impressao(conta))
    assert velha.situacao == estado.DE_OUTRAS and velha.gravado == g
    assert pastas.do_programa(fim.pasta) and pastas._apagar(fim.pasta), "sobrou um arquivo que o programa não reconhece"


@pytest.mark.parametrize("por_olhada", [1, 7, 60, 400])
def test_o_resultado_nao_depende_de_quanto_o_solver_andou_entre_duas_olhadas(tmp_path, monkeypatch, por_olhada):
    """O programa olha a conta de tempos em tempos, e o solver anda enquanto isso: o resultado é sempre o da iteração em que ela
    convergiu, com os números dela."""
    imitar(monkeypatch, andar=Andar(por_olhada=por_olhada))
    fim, _ = _simular(tmp_path / "caso", _pedido(_conta()))
    n = fim.escoamento.numeros
    assert (fim.escoamento.iteracao, n.iteracao) == (CONVERGE, CONVERGE)
    assert n.queda == BASE.fluido.rho * 100.0 * (1.0 + math.exp(-CONVERGE / 15.0))
    assert n.residuos["p"] == 10.0 ** (-(CONVERGE - 9) / 40.0)                   # o maior das dez últimas


def test_o_andamento(tmp_path, monkeypatch):
    imitar(monkeypatch)
    _fim, ouvinte = _simular(tmp_path / "caso", _pedido(_conta(iteracoes=400)))
    andamentos = ouvinte.andamentos
    assert [int(a.historico.iteracao[-1]) for a in andamentos] == [40, 80, 120, 160, 200, 240, 280]
    assert all(a.ultima == 400 for a in andamentos) and all(a.segundos > 0.0 for a in andamentos[1:])
    assert not andamentos[0].conta.residuos_ok and andamentos[-1].conta.convergiu


@pytest.mark.parametrize("nome", ["curva", "te"])
def test_os_campos_voltam_ao_lugar_deles(tmp_path, monkeypatch, nome):
    """O solver grava na ordem dele, e o valor de cada célula e de cada face da parede é uma conta do lugar dela: lidos de volta, eles
    têm de cair no mesmo lugar da malha."""
    imitar(monkeypatch)
    conta = caso(nome)
    fim, _ = _simular(tmp_path / "caso", _pedido(conta, 4))
    lidos = resultado_escoamento.ler(fim.pasta, conta.malha, fim.escoamento.iteracao, conta.fluido.rho)
    centros = conta.malha.pontos()[malha_util.hexaedros(conta.malha)].mean(axis=1)
    volta, antes = conta.malha.secao.n_volta, 0
    for i, tubo in enumerate(conta.malha.tubos):
        n = tubo.n_ao_longo * conta.malha.secao.n_celulas
        aqui = centros[antes:antes + n].reshape(tubo.n_ao_longo, conta.malha.secao.n_celulas, 3)
        antes += n
        assert np.allclose(lidos.pressao[i], conta.fluido.rho * solver_imitado.pressao(aqui.reshape(-1, 3)).reshape(aqui.shape[:2]), rtol=1e-12)
        assert np.allclose(lidos.velocidade[i], np.linalg.norm(solver_imitado.velocidade(aqui.reshape(-1, 3)), axis=1).reshape(aqui.shape[:2]),
                           rtol=1e-12)
        da_parede = aqui[:, :volta].reshape(-1, 3)
        assert np.allclose(lidos.tensao.lados[i].ravel(), conta.fluido.rho * solver_imitado.tensao(da_parede), rtol=1e-12)
        assert np.allclose(lidos.y_mais.lados[i].ravel(), solver_imitado.y_mais(da_parede), rtol=1e-12)
        if tubo.cego:
            assert np.allclose(lidos.tensao.fundos[i], conta.fluido.rho * solver_imitado.tensao(aqui[-1]), rtol=1e-12)
    assert antes == conta.malha.n_celulas


def test_mais_processos_do_que_a_malha_deixa(tmp_path, monkeypatch):
    solver = imitar(monkeypatch)
    maximo = sum(tubo.n_ao_longo for tubo in BASE.malha.tubos)
    with pytest.raises(ErroEntrada) as erro:
        _simular(tmp_path / "caso", _pedido(BASE, maximo + 1))
    assert erro.value.chave == "erro.cfd.processos_demais" and erro.value.params == {"n": maximo + 1, "maximo": maximo}
    assert solver.chamadas == [] and not (tmp_path / "caso").exists()


def test_a_malha_de_outras_entradas_se_refaz_e_a_de_agora_nao(tmp_path, monkeypatch):
    solver = imitar(monkeypatch)
    _simular(tmp_path / "caso", _pedido(_conta()))
    _simular(tmp_path / "caso", _pedido(_conta(rugosidade_um=50.0)))
    assert [c[0] for c in solver.chamadas].count("blockMesh") == 1
    outra = _calcular(replace(BASE.entradas, l_jusante_d=2.0))
    fim, _ = _simular(tmp_path / "caso", _pedido(outra))
    assert [c[0] for c in solver.chamadas].count("blockMesh") == 2 and fim.malha.impressao == outra.malha.impressao()


# ---- parar e continuar -----------------------------------------------------------------------------------------------------------
def _parar_em(iteracao: int, parar: Event) -> _Ouvinte:
    def ouvir(aviso) -> None:
        if isinstance(aviso, Andamento) and aviso.historico.iteracao[-1] >= iteracao:
            parar.set()
    return _Ouvinte(ouvir)


@pytest.mark.parametrize("processos, depois", [(1, 3), (2, 3), (2, 1)])
def test_parar_guarda_onde_estava_e_continuar_parte_dali(tmp_path, monkeypatch, processos, depois):
    """A continuação grava, e é olhada, de 50 em 50 contadas de onde parte, com o contador do solver guardado ou não."""
    solver = imitar(monkeypatch)
    parar = Event()
    fim, ouvinte = _simular(tmp_path / "caso", _pedido(_conta(), processos), _parar_em(120, parar), parar)
    # o solver ainda andou até a olhada seguinte, a 160, e gravou a iteração em que viu a ordem
    assert (fim.escoamento.fim, fim.escoamento.iteracao) == (PAROU, 161) and ouvinte.passos[-1] == MEDIR
    assert pastas.iteracoes(fim.pasta) == [161] and fim.escoamento.numeros.iteracao == 161
    solver.chamadas.clear()
    # continua, com outro número de processos: os campos ficaram juntos
    fim, ouvinte = _simular(tmp_path / "caso", _pedido(_conta(), depois))
    assert (fim.escoamento.fim, fim.escoamento.iteracao) == (CONVERGIU, 211) and pastas.iteracoes(fim.pasta) == [211]
    if depois > 1:
        assert [c[0] for c in solver.chamadas] == ["decomposePar", "simpleFoam", "reconstructPar"]
        assert ("decomposePar", "-time", "161", "-force", "-fileHandler", "collated") in solver.chamadas
    assert PARTIR not in ouvinte.passos and ouvinte.andamentos[0].historico.iteracao[0] == 1, "os monitores de antes se perderam"


def test_continuar_o_que_chegou_ao_maximo_faz_outras_tantas(tmp_path, monkeypatch):
    imitar(monkeypatch)
    fim, _ = _simular(tmp_path / "caso", _pedido(_conta(iteracoes=150)))
    assert (fim.escoamento.fim, fim.escoamento.iteracao) == (ESGOTOU, 150)
    fim, ouvinte = _simular(tmp_path / "caso", _pedido(_conta(iteracoes=150)))
    assert ouvinte.andamentos[0].ultima == 300 and (fim.escoamento.fim, fim.escoamento.iteracao) == (CONVERGIU, CONVERGE)


def test_do_zero_e_com_outras_entradas_nao_se_continua(tmp_path, monkeypatch):
    solver = imitar(monkeypatch)
    _simular(tmp_path / "caso", _pedido(_conta(iteracoes=150)))
    for pedido in (_pedido(_conta(iteracoes=150), do_zero=True), _pedido(_conta(iteracoes=150, modelo="laminar"))):
        solver.chamadas.clear()
        fim, ouvinte = _simular(tmp_path / "caso", pedido)
        assert fim.escoamento.iteracao == 150 and PARTIR in ouvinte.passos
        assert ouvinte.andamentos[0].historico.iteracao[0] == 1 and ouvinte.andamentos[0].ultima == 150
    assert not (fim.pasta / "0/k").exists() and fim.escoamento.numeros.y_mais_alvo is None, "o laminar ficou com a turbulência de antes"


@pytest.mark.parametrize("em", [gerar_malha.VERIFICAR, PREPARAR, DIVIDIR, PARTIR, RESOLVER])
def test_parar_antes_de_o_solver_gravar(tmp_path, monkeypatch, em):
    """Não fica escoamento nenhum; e a malha, se já estava pronta, fica."""
    imitar(monkeypatch, andar=Andar(por_olhada=1, surdo=True))
    monkeypatch.setattr(corrida_solver, "PACIENCIA", 0.0)
    parar = Event()
    with pytest.raises(Parado):
        _simular(tmp_path / "caso", _pedido(_conta()), _Ouvinte(lambda aviso: parar.set() if aviso == em else None), parar)
    if em == gerar_malha.VERIFICAR:
        assert not list(tmp_path.iterdir())
        return
    pasta = tmp_path / "caso"
    assert caso_disco.ler_registro(pasta).impressao == BASE.malha.impressao() and caso_disco.ler_escoamento(pasta) is None
    assert not pastas.iteracoes(pasta) and not pastas.dos_processos(pasta) and not (pasta / "postProcessing").exists()


@pytest.mark.parametrize("processos", [1, 2])
def test_parar_enquanto_o_solver_se_carrega(tmp_path, monkeypatch, processos):
    """No fim de se carregar ele apaga a ordem que já lá está: ela manda-se outra vez, e ele acaba na primeira iteração."""
    imitar(monkeypatch, andar=Andar(demora=4, por_olhada=1))
    parar = Event()
    fim, _ = _simular(tmp_path / "caso", _pedido(_conta(), processos), _Ouvinte(lambda aviso: parar.set() if aviso == RESOLVER else None), parar)
    assert (fim.escoamento.fim, fim.escoamento.iteracao) == (PAROU, 1)


def test_parar_quando_so_falta_juntar_e_tarde(tmp_path, monkeypatch):
    imitar(monkeypatch)
    parar = Event()
    fim, _ = _simular(tmp_path / "caso", _pedido(_conta()), _Ouvinte(lambda aviso: parar.set() if aviso == JUNTAR else None), parar)
    assert fim.escoamento.fim == CONVERGIU


def test_um_solver_que_nao_responde_e_encerrado(tmp_path, monkeypatch):
    """Fica a última gravação inteira dele."""
    imitar(monkeypatch, andar=Andar(surdo=True, por_olhada=30))
    monkeypatch.setattr(corrida_solver, "PACIENCIA", 0.0)
    monkeypatch.setattr(simular, "PACIENCIA_ITERACOES", 0)
    parar = Event()
    fim, _ = _simular(tmp_path / "caso", _pedido(_conta()), _parar_em(120, parar), parar)
    assert (fim.escoamento.fim, fim.escoamento.iteracao) == (PAROU, 150)


# ---- as falhas ----------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("como, chave", [
    ({"andar": Andar(cai_em=180)}, "erro.cfd.divergiu"), ({"falha": "decomposePar"}, "erro.cfd.passo"),
    ({"falha": "potentialFoam"}, "erro.cfd.passo")])
@pytest.mark.parametrize("continuando", [False, True])
def test_uma_falha_deixa_o_que_havia(tmp_path, monkeypatch, como, chave, continuando):
    if continuando and como.get("falha") == "potentialFoam":
        pytest.skip("uma continuação não o chama")
    pasta, anterior = tmp_path / "caso", None
    imitar(monkeypatch)
    if continuando:
        anterior = _simular(pasta, _pedido(_conta(iteracoes=150)))[0].escoamento
    else:
        gerar_malha.gerar(BASE.malha, IMITADA, pasta, lambda _p: None, Event())
    imitar(monkeypatch, **como)
    with pytest.raises(ErroEntrada) as erro:
        _simular(pasta, _pedido(_conta(iteracoes=300)))
    assert erro.value.chave == chave
    if chave == "erro.cfd.divergiu":
        assert erro.value.params["iteracao"] == 179
    assert caso_disco.ler_registro(pasta).impressao == BASE.malha.impressao()
    assert caso_disco.ler_escoamento(pasta) == anterior and not pastas.dos_processos(pasta)
    assert pastas.iteracoes(pasta) == ([150] if continuando else [])
    if continuando:
        assert Leitura(pasta).ler().iteracao[-1] == 150, "ficaram os monitores da corrida que falhou"
    # e o que ficou serve: a corrida seguinte vai até o fim
    imitar(monkeypatch)
    assert _simular(pasta, _pedido(_conta()))[0].escoamento.fim == CONVERGIU


@pytest.mark.parametrize("cai_em", [None, 60])
@pytest.mark.parametrize("velocidade", [lambda i: 10.0 ** (i / 6.0), lambda i: 25.0 if i < 30 else math.nan])
def test_uma_velocidade_sem_sentido_e_uma_conta_que_divergiu(tmp_path, monkeypatch, velocidade, cai_em):
    """O solver pode seguir até o máximo de iterações com números cada vez maiores, ou sair com outro erro: a velocidade diz o que
    houve, e o programa não espera."""
    solver = imitar(monkeypatch, andar=Andar(cai_em=cai_em, velocidade_maxima=velocidade))
    monkeypatch.setattr(solver_imitado, "QUEDA", "Segmentation fault\n")
    with pytest.raises(ErroEntrada) as erro:
        _simular(tmp_path / "caso", _pedido(_conta(iteracoes=3000)))
    assert erro.value.chave == "erro.cfd.divergiu" and erro.value.params["iteracao"] <= 80
    assert solver.andar.por_olhada == 40, "a conta das iterações acima supõe 40 entre duas olhadas"


@pytest.mark.parametrize("queda, chave", [(OSError(28, "o disco encheu"), "erro.cfd.disco"), (MemoryError(), "erro.cfd.memoria")])
@pytest.mark.parametrize("onde, nome", [(escrita_escoamento, "escrever"), (resultado_escoamento, "ler")])
def test_o_disco_e_a_memoria(tmp_path, monkeypatch, queda, chave, onde, nome):
    """Antes de o solver começar não fica nada; ao medir, o que ele fez fica, e continuar parte dali."""
    solver, pasta = imitar(monkeypatch), tmp_path / "caso"

    def cair(*_a, **_k):
        raise queda
    with monkeypatch.context() as m:
        m.setattr(onde, nome, cair)
        with pytest.raises(ErroEntrada) as erro:
            _simular(pasta, _pedido(_conta()))
    g = caso_disco.ler_escoamento(pasta)
    assert erro.value.chave == chave
    if nome == "escrever":
        assert g is None and not pastas.iteracoes(pasta) and not pastas.dos_processos(pasta)
        return
    assert (g.fim, g.numeros) == (INTERROMPIDO, None) and pastas.iteracoes(pasta) == [CONVERGE]
    solver.chamadas.clear()
    fim, _ = _simular(pasta, _pedido(_conta()))
    assert (fim.escoamento.fim, fim.escoamento.iteracao) == (CONVERGIU, CONVERGE + 50)
    assert ("decomposePar", "-time", str(CONVERGE), "-force", "-fileHandler", "collated") in solver.chamadas


@pytest.mark.parametrize("como, ficou", [({"falha": "reconstructPar"}, CONVERGE), ({"andar": Andar(cai_em=180)}, 150)])
@pytest.mark.parametrize("continuando", [False, True])
def test_uma_falha_depois_de_gravar_nao_joga_fora_o_que_o_solver_fez(tmp_path, monkeypatch, como, ficou, continuando):
    """Os campos que não se juntaram, ou o solver encerrado por fora (aqui, sem ter divergido): o escoamento fica como interrompido, e
    continuar parte da última gravação dele."""
    pasta = tmp_path / "caso"
    if continuando:
        imitar(monkeypatch)
        _simular(pasta, _pedido(_conta(iteracoes=100)))
    monkeypatch.setattr(solver_imitado, "QUEDA", "Killed\n")
    imitar(monkeypatch, **como)
    with pytest.raises(ErroEntrada) as erro:
        _simular(pasta, _pedido(_conta()))
    assert erro.value.chave == "erro.cfd.passo"
    g = caso_disco.ler_escoamento(pasta)
    assert (g.fim, g.iteracao, g.numeros) == (INTERROMPIDO, 100 if continuando else 0, None)
    solver = imitar(monkeypatch)
    fim, ouvinte = _simular(pasta, _pedido(_conta()))
    assert ("decomposePar", "-time", str(ficou), "-force", "-fileHandler", "collated") in solver.chamadas
    assert fim.escoamento.fim == CONVERGIU and PARTIR not in ouvinte.passos and pastas.iteracoes(pasta) == [fim.escoamento.iteracao]


# ---- uma queda do programa no meio -------------------------------------------------------------------------------------------------
class _Queda(BaseException):
    """O programa morreu: nada do que ele faria depois acontece."""


def _cair_em(iteracao: int) -> _Ouvinte:
    def ouvir(aviso) -> None:
        if isinstance(aviso, Andamento) and aviso.historico.iteracao[-1] >= iteracao:
            raise _Queda
    return _Ouvinte(ouvir)


@pytest.mark.parametrize("processos, pela_metade", [(1, None), (1, "U"), (1, "nut"), (1, "p"), (2, None), (2, "U")])
def test_depois_de_uma_queda_a_conta_continua_da_ultima_gravacao_inteira(tmp_path, monkeypatch, processos, pela_metade):
    solver = imitar(monkeypatch)
    pasta = tmp_path / "caso"
    with pytest.raises(_Queda):
        _simular(pasta, _pedido(_conta(), processos), _cair_em(200))
    g = caso_disco.ler_escoamento(pasta)
    assert (g.fim, g.iteracao, g.numeros) == (INTERROMPIDO, 0, None)
    # ficaram a última olhada e a de antes; as velhas saíram enquanto o solver andava
    onde = pasta if processos == 1 else pasta / f"processors{processos}"
    assert pastas.iteracoes(onde) == [150, 200]
    if pela_metade == "p":                              # legível, mas de outra malha: uma célula a menos
        valores = campos.ler(onde / "200/p").dentro
        solver_imitado.gravar_campo(onde / "200/p", "volScalarField", valores[:-1], {})
    elif pela_metade is not None:
        (onde / "200" / pela_metade).write_bytes((onde / "200" / pela_metade).read_bytes()[:5])
    solver.chamadas.clear()
    fim, ouvinte = _simular(pasta, _pedido(_conta(), 2))
    de = 200 if pela_metade is None else 150
    assert ("decomposePar", "-time", str(de), "-force", "-fileHandler", "collated") in solver.chamadas
    assert PARTIR not in ouvinte.passos and (fim.escoamento.fim, fim.escoamento.iteracao) == (CONVERGIU, CONVERGE)


def test_uma_queda_quando_a_conta_acabava_nao_acaba_a_seguinte(tmp_path, monkeypatch):
    """O programa morreu depois de mandar o solver acabar, com a última gravação pela metade: nem a ordem que ficou no disco nem os
    monitores daquela corrida, que já satisfaziam os critérios, valem para a que continua, também enquanto o solver só se carrega."""
    pasta = tmp_path / "caso"
    imitar(monkeypatch)
    with pytest.raises(_Queda):
        _simular(pasta, _pedido(_conta(), 1), _cair_em(CONVERGE))
    assert (pasta / monitores.CONVERGIU).exists()
    (pasta / f"{CONVERGE}/U").write_bytes(b"")
    imitar(monkeypatch, andar=Andar(demora=3))
    fim, ouvinte = _simular(pasta, _pedido(_conta(), 1))
    assert (fim.escoamento.fim, fim.escoamento.iteracao) == (CONVERGIU, CONVERGE) and PARTIR not in ouvinte.passos
    vistas = [int(a.historico.iteracao[-1]) for a in ouvinte.andamentos]
    assert vistas[:4] == [CONVERGE - 50] * 3 + [CONVERGE - 50 + Andar.por_olhada]


def test_uma_queda_antes_da_primeira_gravacao(tmp_path, monkeypatch):
    imitar(monkeypatch, andar=Andar(por_olhada=20))
    with pytest.raises(_Queda):
        _simular(tmp_path / "caso", _pedido(_conta()), _cair_em(20))
    fim, ouvinte = _simular(tmp_path / "caso", _pedido(_conta()))
    assert PARTIR in ouvinte.passos and fim.escoamento.iteracao == CONVERGE


# ---- o fluido que volta pela saída ---------------------------------------------------------------------------------------------------
def test_com_refluxo_a_saida_se_alonga(tmp_path, monkeypatch):
    """A malha se refaz com a saída 5 D mais longe, a conta parte dos campos de antes, e o registro diz o que houve."""
    solver = imitar(monkeypatch, andar=Andar(refluxo=lambda _i: 0.03 if [c[0] for c in solver.chamadas].count("blockMesh") < 3 else 0.0))
    conta = _conta()
    fim, ouvinte = _simular(tmp_path / "caso", _pedido(conta))
    alongadas = [a for a in ouvinte.avisos if isinstance(a, Alongada)]
    assert [a.l_jusante_d for a in alongadas] == pytest.approx([6.0, 11.0], rel=1e-14)
    assert [a.refluxo for a in alongadas] == pytest.approx([0.03, 0.03], rel=1e-12)
    assert fim.escoamento.tentativas == ((1.0, alongadas[0].refluxo), (6.0, alongadas[1].refluxo))
    assert fim.conta.entradas.l_jusante_d == pytest.approx(11.0) and fim.malha.impressao == fim.conta.malha.impressao()
    assert fim.escoamento.fim == CONVERGIU and fim.escoamento.numeros.refluxo == 0.0
    assert [c[0] for c in solver.chamadas].count("potentialFoam") == 1, "a conta seguinte parte dos campos de antes"
    # a partida da última malha: na parte que havia, os campos gravados na de antes
    partida = campos.ler(fim.pasta / "0/p").dentro
    lugares = ordem_celulas.lugares(fim.conta.malha)
    centros = fim.conta.malha.pontos()[malha_util.hexaedros(fim.conta.malha)].mean(axis=1).reshape(-1, fim.conta.malha.secao.n_celulas, 3)
    primeira = lugares.em_ordem(fim.conta.malha, partida)[0][0]
    assert np.allclose(primeira, solver_imitado.pressao(centros[0]), rtol=1e-12)
    assert caso_disco.ler_escoamento(fim.pasta) == fim.escoamento


def test_acabaram_as_tentativas(tmp_path, monkeypatch):
    imitar(monkeypatch, andar=Andar(refluxo=lambda _i: 0.03))
    fim, ouvinte = _simular(tmp_path / "caso", _pedido(_conta(saida_tentativas=1, saida_passo_d=2.0)))
    assert [t[0] for t in fim.escoamento.tentativas] == pytest.approx([1.0]) and fim.conta.entradas.l_jusante_d == pytest.approx(3.0)
    assert fim.escoamento.numeros.refluxo == pytest.approx(0.03)
    assert [a.chave for a in resultado_escoamento.avisos(fim.escoamento.numeros)][0] == "aviso.cfd.refluxo"
    # continuar parte dali e tenta mais uma vez, sem esquecer a primeira
    fim, _ = _simular(tmp_path / "caso", _pedido(fim.conta))
    assert [t[0] for t in fim.escoamento.tentativas] == pytest.approx([1.0, 3.0]) and fim.conta.entradas.l_jusante_d == pytest.approx(5.0)


def test_parar_com_refluxo_nao_alonga(tmp_path, monkeypatch):
    imitar(monkeypatch, andar=Andar(refluxo=lambda _i: 0.03))
    parar = Event()
    fim, ouvinte = _simular(tmp_path / "caso", _pedido(_conta()), _parar_em(100, parar), parar)
    assert fim.escoamento.fim == PAROU and not [a for a in ouvinte.avisos if isinstance(a, Alongada)]


# ---- o que se escreve -----------------------------------------------------------------------------------------------------------------
def test_os_arquivos_da_corrida(tmp_path, monkeypatch):
    imitar(monkeypatch)
    conta = _conta(iteracoes=120, rugosidade_um=40.0)
    fim, _ = _simular(tmp_path / "caso", _pedido(conta, 3))
    controle = dicionario.ler(fim.pasta / "system/controlDict")
    assert (controle["endTime"], controle["writeInterval"], controle["writeFormat"]) == (150, 50, "binary")
    assert dicionario.ler(fim.pasta / "system/decomposeParDict")["numberOfSubdomains"] == 3
    assert dicionario.ler(fim.pasta / "constant/transportProperties")["nu"] == conta.fluido.mu / conta.fluido.rho
    assert {f"0/{n}" for n in ("U", "p", "k", "omega", "nut")} <= _nomes(fim.pasta)
    texto = (fim.pasta / "0/nut").read_text("ascii")
    assert "nutkRoughWallFunction" in texto and f"uniform {1.0e6 * conta.entradas.escoamento.rugosidade!r}" in texto
