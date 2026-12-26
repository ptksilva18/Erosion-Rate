"""SIMULAR O ESCOAMENTO NO TEMPO (execucao/simular_tempo.py), do permanente gravado às médias, com o solver imitado (tests/solver_no_tempo.py)."""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from threading import Event

import numpy as np
import pytest

from core.cfd import caso_disco, dicionario, dominio, energia, escrita_tempo, ordem_celulas, tempo_disco
from core.cfd.assentou_no_tempo import NoTempo
from core.cfd.caso_disco import INTERROMPIDO, PAROU
from core.cfd.caso_escoamento import CasoEscoamento
from core.cfd.caso_tempo import CasoTempo
from core.cfd.dominio import ResultadoCFD
from core.cfd.media_no_tempo import Media
from core.cfd.monitores import P_ENTRADA, TENSAO, Historico
from core.cfd.tempo_disco import ASSENTOU, ESGOTOU
from core.dnv import executor
from core.dnv.avisos import ErroEntrada
from execucao import corrida_solver, gerar_malha, pastas, prova, simular, simular_tempo
from execucao.erros import Divergiu, ErroExecucao, Parado
from execucao.simular_tempo import DIVIDIR, JUNTAR, MEDIR, PASSOS, PREPARAR, RESOLVER, Andamento, Pedido
from tests.solver_imitado import IMITADA, imitar
from tests.solver_no_tempo import AndarNoTempo, oscila

BASE = prova.conta_da_prova()
TEMPO = CasoTempo(ligado=True, descarte=0.0, janela=3.0, quadro=0.1, erro_pct=2.0, duracao=12.0)              # 30 intervalos; 120 quadros por corrida


def _conta(**mudancas) -> ResultadoCFD:
    return dominio.calcular(replace(BASE.entradas, escoamento=CasoEscoamento(iteracoes=60), tempo=replace(TEMPO, **mudancas)), BASE.caso,
                            executor.calcular(BASE.caso))


CONTA = _conta()
QUADRO = escrita_tempo.duracao_do_quadro(CONTA)


@pytest.fixture(autouse=True)
def _sem_esperar(monkeypatch):
    monkeypatch.setattr(corrida_solver, "LEITURA", 0.0)


@pytest.fixture
def pasta(tmp_path, monkeypatch) -> Path:
    """Um caso com o permanente gravado: chegou ao máximo de iterações sem convergir, e serve de partida."""
    imitar(monkeypatch)
    simular.simular(simular.Pedido(CONTA, 1, False, lambda _l: CONTA), IMITADA, tmp_path / "caso", lambda _a: None, Event())
    return tmp_path / "caso"


class _Ouvinte:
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


def _simular(caso: Path, conta: ResultadoCFD = CONTA, processos: int = 2, do_zero: bool = False, ouvinte: _Ouvinte | None = None,
             parar: Event | None = None):
    ouvinte = ouvinte or _Ouvinte()
    return simular_tempo.simular(Pedido(conta, processos, do_zero), IMITADA, caso, ouvinte, parar or Event()), ouvinte


def _parar_em(quadros: float, parar: Event) -> _Ouvinte:
    return _Ouvinte(lambda a: parar.set() if isinstance(a, Andamento) and a.agora >= quadros * TEMPO.quadro else None)


def _no_disco(caso: Path) -> list[int]:
    return sorted(tempo_disco.quadros(caso / tempo_disco.PASTA, QUADRO))


# ---- uma corrida inteira ---------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("processos", [1, 3])
def test_do_permanente_as_medias(pasta, monkeypatch, processos):
    solver = imitar(monkeypatch)
    antes = caso_disco.ler_escoamento(pasta)
    fim, ouvinte = _simular(pasta, processos=processos)
    assert fim.fim == ASSENTOU and fim == tempo_disco.ler(pasta) and fim.escoamento == (antes.criada, antes.iteracao)
    assert ouvinte.passos == (list(PASSOS) if processos > 1 else [PREPARAR, RESOLVER, MEDIR])
    # a janela inteira, depois do começo, e só ela no disco
    assert fim.ultimo - fim.primeiro == 30 and fim.primeiro * QUADRO >= fim.numeros.comeco * (1.0 - 1e-12)
    assert _no_disco(pasta) == list(range(fim.primeiro, fim.ultimo + 1))
    assert not pastas.dos_processos(pasta / tempo_disco.PASTA)
    # as médias são as do que o solver escreveu, com o erro que se pediu
    n = fim.numeros
    assert n.queda.media == pytest.approx(100.0, rel=0.05) and n.tensao.media == pytest.approx(2.0, rel=0.05)
    assert 0.0 < n.queda.erro <= 0.02 and 0.0 < n.tensao.erro <= 0.02 and 0.02 < n.queda.desvio < 0.08
    assert n.ate == pytest.approx(fim.ultimo * QUADRO, rel=1e-12)
    # o solver recebeu o que tem de receber
    rodados = [c[0] for c in solver.chamadas]
    assert rodados == (["decomposePar", "pimpleFoam", "reconstructPar", "reconstructPar"] if processos > 1 else ["pimpleFoam"])
    controle = dicionario.ler(pasta / tempo_disco.PASTA / "system/controlDict")
    assert (controle["maxCo"], controle["writeInterval"]) == (TEMPO.courant, QUADRO)
    assert controle["endTime"] == pytest.approx(120 * QUADRO, rel=1e-12) and controle["purgeWrite"] == 30 + 1 + escrita_tempo.FOLGA
    # e o permanente continua lá
    assert caso_disco.ler_escoamento(pasta) == antes and pastas.iteracoes(pasta) == [antes.iteracao]


@pytest.mark.parametrize("processos", [1, 3])
def test_a_energia_e_a_do_pior_instante_da_janela(pasta, monkeypatch, processos):
    """Todos os da janela se leem, já juntos quando a conta foi em paralelo, e o que se guarda é o pior deles; um que não se leia para a simulação."""
    imitar(monkeypatch)
    lidos, de_verdade = [], energia.medir

    def com_um_jato(pressao, velocidade, na_entrada, p_saida, fluido):
        achada = de_verdade(pressao, velocidade, na_entrada, p_saida, fluido)
        lidos.append(achada)
        return replace(achada, vezes=40.0, velocidade=333.0) if len(lidos) == 7 else achada

    monkeypatch.setattr(energia, "medir", com_um_jato)
    fim, _ = _simular(pasta, processos=processos)
    assert len(lidos) == fim.ultimo - fim.primeiro + 1 == 31
    assert fim.numeros.energia == energia.Energia(40.0, 333.0) and fim.avisos()[0].chave == "aviso.cfd.tempo_energia"
    monkeypatch.setattr(energia, "medir", de_verdade)
    instantes = tempo_disco.quadros(pasta / tempo_disco.PASTA, QUADRO).values()
    limpa = energia.nos_quadros(instantes, CONTA.malha, ordem_celulas.lugares(CONTA.malha), CONTA.fluido)
    assert limpa == max(lidos, key=lambda e: e.vezes) and not limpa.demais
    monkeypatch.setattr(energia, "medir", lambda *_a: (_ for _ in ()).throw(ValueError("quebrado")))
    with pytest.raises(ErroExecucao) as erro:
        _simular(pasta, processos=processos, do_zero=True)
    assert erro.value.chave == "erro.cfd.arquivo_do_solver" and erro.value.params["motivo"] == "quebrado"


def test_a_partida_sao_os_campos_e_a_malha_do_permanente(pasta, monkeypatch):
    imitar(monkeypatch)
    _simular(pasta)
    dentro = pasta / tempo_disco.PASTA
    for arquivo in caso_disco.ARQUIVOS_DA_MALHA:
        assert (dentro / arquivo).read_bytes() == (pasta / arquivo).read_bytes()
    iteracao = caso_disco.ler_escoamento(pasta).iteracao
    assert {p.name for p in (dentro / "0").iterdir()} >= {"U", "p", "k", "omega", "nut"}
    for campo in (dentro / "0").iterdir():
        assert campo.read_bytes() == (pasta / str(iteracao) / campo.name).read_bytes()


def test_o_resultado_nao_depende_de_quanto_o_solver_andou_entre_duas_olhadas(pasta, monkeypatch):
    fins = []
    for por_olhada in (3, 40, 90):
        imitar(monkeypatch, no_tempo=AndarNoTempo(por_olhada=por_olhada))
        fins.append(replace(_simular(pasta, do_zero=True)[0], criada=""))
    assert fins[0] == fins[1] == fins[2]


def test_o_andamento(pasta, monkeypatch):
    imitar(monkeypatch)
    _, ouvinte = _simular(pasta)
    tempos = [a.agora for a in ouvinte.andamentos]
    assert tempos == sorted(tempos) and tempos[0] == pytest.approx(1.0, rel=1e-9) and all(a.ultimo == pytest.approx(12.0) for a in ouvinte.andamentos)
    assert ouvinte.andamentos[0].conta is not None and ouvinte.andamentos[0].segundos is None and ouvinte.andamentos[-1].segundos > 0.0


# ---- parar, esgotar e continuar ----------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("processos, depois", [(1, 3), (2, 1), (2, 2)])
def test_parar_guarda_os_quadros_e_continuar_da_o_mesmo(pasta, monkeypatch, processos, depois):
    imitar(monkeypatch)
    de_uma_vez, _ = _simular(pasta, do_zero=True)
    parar = Event()
    parado, _ = _simular(pasta, processos=processos, do_zero=True, ouvinte=_parar_em(20, parar), parar=parar)
    assert parado.fim == PAROU and 20 <= parado.ultimo < de_uma_vez.ultimo and parado.numeros is not None
    assert _no_disco(pasta) == list(range(parado.primeiro, parado.ultimo + 1))
    solver = imitar(monkeypatch)
    fim, ouvinte = _simular(pasta, processos=depois)
    assert replace(fim, criada="") == replace(de_uma_vez, criada="")
    assert ouvinte.andamentos[-1].ultimo == pytest.approx((parado.ultimo + 120) * TEMPO.quadro)
    if depois > 1:
        de = f"{parado.ultimo * QUADRO:.12g}"
        assert ("decomposePar", "-time", de, "-force", "-fileHandler", "collated") in solver.chamadas


def test_sem_assentar_a_corrida_acaba_no_fim_da_duracao_e_continuar_avanca_outro_tanto(pasta, monkeypatch):
    imitar(monkeypatch)
    conta = _conta(erro_pct=0.05)
    fim, _ = _simular(pasta, conta)
    assert (fim.fim, fim.ultimo) == (ESGOTOU, 120) and fim.numeros.queda.erro > 0.0005
    fim, _ = _simular(pasta, conta)
    assert (fim.fim, fim.ultimo) == (ESGOTOU, 240) and _no_disco(pasta) == list(range(210, 241))
    # com um erro pedido maior, a mesma conta já serve: acaba no quadro seguinte
    fim, _ = _simular(pasta)
    assert (fim.fim, fim.ultimo) == (ASSENTOU, 241) and fim.criterios == (0.0, 3.0, 2.0)


@pytest.mark.parametrize("a_mais", [1, 5, 30])
def test_uma_janela_maior_do_que_a_gravada_enche_se_com_os_novos(pasta, monkeypatch, a_mais):
    """Continuar com outra janela: os quadros que faltam antes já não estão no disco, e as médias assentadas não chegam para acabar."""
    imitar(monkeypatch)
    antes, _ = _simular(pasta)
    fim, _ = _simular(pasta, _conta(janela=0.1 * (30 + a_mais)))
    assert fim.fim == ASSENTOU and _no_disco(pasta) == list(range(fim.primeiro, fim.ultimo + 1)) and fim.ultimo - fim.primeiro == 30 + a_mais
    assert fim.primeiro >= antes.primeiro and fim.ultimo >= antes.ultimo + a_mais


@pytest.mark.parametrize("como", [{"do_zero": True}, {"conta": _conta(courant=5.0)}, {"conta": _conta(voltas=2)}])
def test_com_outras_entradas_comeca_do_permanente(pasta, monkeypatch, como):
    imitar(monkeypatch, no_tempo=AndarNoTempo(tensao=oscila(2.0, 1, largura=1.0)))
    _simular(pasta)
    imitar(monkeypatch)
    _, ouvinte = _simular(pasta, **como)
    assert ouvinte.andamentos[0].historico.iteracao[0] == pytest.approx(QUADRO / 4.0) and ouvinte.andamentos[0].ultimo == pytest.approx(12.0)


@pytest.mark.parametrize("mesmo", [True, False])
def test_de_outro_permanente_comeca_dele(pasta, monkeypatch, mesmo):
    imitar(monkeypatch, no_tempo=AndarNoTempo(tensao=oscila(2.0, 1, largura=1.0)))
    antes, _ = _simular(pasta)
    if not mesmo:                                     # o permanente andou mais uma iteração depois dela
        de = antes.escoamento
        tempo_disco.escrever(pasta / tempo_disco.PASTA, replace(antes, escoamento=(de[0], de[1] - 1)))
    imitar(monkeypatch)
    fim, ouvinte = _simular(pasta)
    assert (ouvinte.andamentos[0].ultimo == pytest.approx(12.0)) is not mesmo and fim.escoamento == antes.escoamento


def test_parar_antes_de_haver_medias(pasta, monkeypatch):
    imitar(monkeypatch, no_tempo=AndarNoTempo(por_olhada=2))
    parar = Event()
    with pytest.raises(Parado):
        _simular(pasta, ouvinte=_parar_em(2, parar), parar=parar)
    assert tempo_disco.ler(pasta).fim == INTERROMPIDO
    imitar(monkeypatch)
    assert _simular(pasta)[0].fim == ASSENTOU


def test_parar_enquanto_o_solver_se_carrega(pasta, monkeypatch):
    """No fim de se carregar ele apaga a ordem que já lá está: ela manda-se outra vez, e ele não chega a um quadro."""
    imitar(monkeypatch, no_tempo=AndarNoTempo(demora=4, por_olhada=1))
    parar = Event()
    with pytest.raises(Parado):
        _simular(pasta, ouvinte=_Ouvinte(lambda aviso: parar.set() if aviso == RESOLVER else None), parar=parar)
    assert tempo_disco.ler(pasta).fim == INTERROMPIDO


def test_um_solver_que_nao_responde_e_encerrado(pasta, monkeypatch):
    imitar(monkeypatch, no_tempo=AndarNoTempo(surdo=True, por_olhada=20))
    monkeypatch.setattr(corrida_solver, "PACIENCIA", 0.0)
    parar = Event()
    fim, _ = _simular(pasta, ouvinte=_parar_em(20, parar), parar=parar)
    assert fim.fim == PAROU and fim.ultimo >= 20


# ---- as falhas -----------------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("no_tempo", [AndarNoTempo(cai_em=25.0), AndarNoTempo(velocidade_maxima=lambda q: 25.0 if q < 25 else 1.0e9),
                                      AndarNoTempo(velocidade_maxima=lambda q: 25.0 if q < 25 else float("nan"))])
def test_uma_conta_que_diverge(pasta, monkeypatch, no_tempo):
    imitar(monkeypatch, no_tempo=no_tempo)
    with pytest.raises(Divergiu) as e:
        _simular(pasta)
    assert e.value.chave == "erro.cfd.divergiu_no_tempo" and 24.7 * QUADRO < e.value.params["instante"] < 30.1 * QUADRO
    assert tempo_disco.ler(pasta).fim == INTERROMPIDO


@pytest.mark.parametrize("processos, pela_metade", [(1, False), (2, False), (2, True)])
def test_depois_de_uma_queda_a_conta_continua_do_ultimo_quadro_inteiro(pasta, monkeypatch, processos, pela_metade):
    class _Queda(BaseException):
        pass

    def cair(aviso) -> None:
        if isinstance(aviso, Andamento) and aviso.agora >= 1.99:
            raise _Queda

    imitar(monkeypatch)
    de_uma_vez, _ = _simular(pasta, do_zero=True)
    with pytest.raises(_Queda):
        _simular(pasta, processos=processos, do_zero=True, ouvinte=_Ouvinte(cair))
    if pela_metade:
        dos_processos = next(iter(pastas.dos_processos(pasta / tempo_disco.PASTA)))
        ultimo = max(tempo_disco.quadros(dos_processos, QUADRO).items())[1]
        (ultimo / "U").write_text("grav", "utf-8")
    solver = imitar(monkeypatch)
    fim, ouvinte = _simular(pasta, processos=2)
    assert replace(fim, criada="") == replace(de_uma_vez, criada="")
    continuou = next(c for c in solver.chamadas if c[0] == "decomposePar")[2]
    assert round(float(continuou) / QUADRO) == (19 if pela_metade else 20)
    assert DIVIDIR in ouvinte.passos and JUNTAR in ouvinte.passos


def test_sem_o_permanente_nao_ha_de_onde_partir(tmp_path, monkeypatch):
    imitar(monkeypatch)
    gerar_malha.gerar(CONTA.malha, IMITADA, tmp_path / "caso", lambda _a: None, Event())
    with pytest.raises(ErroEntrada) as e:
        _simular(tmp_path / "caso")
    assert e.value.chave == "erro.cfd.sem_escoamento"


def test_o_permanente_de_novo_apaga_o_do_tempo(pasta, monkeypatch):
    imitar(monkeypatch)
    _simular(pasta)
    simular.simular(simular.Pedido(CONTA, 1, True, lambda _l: CONTA), IMITADA, pasta, lambda _a: None, Event())
    assert not (pasta / tempo_disco.PASTA).exists() and tempo_disco.ler(pasta) is None


def test_os_numeros_pesam_cada_passo_pela_duracao_dele():
    """Quadros de 1 s com dois passos, um de 0.25 s e outro de 0.75 s: tudo se refaz à mão. Até ao décimo quadro a pressão é 2 no passo curto e 5 no
    comprido; dali em diante, 6 e 9. A janela vai do quadro 11 ao 20, e a média inteira que se dá é 4."""
    t = np.array([q + f for q in range(20) for f in (0.25, 1.0)])
    p = np.tile([2.0, 5.0], 20) + 4.0 * (t > 10.0)
    nada = np.zeros(40)
    h = Historico(t, {}, np.zeros((40, 3)), p, np.full(40, 3.0), nada, nada, np.tile([0.4, 0.0], 20))
    conta = NoTempo(20.0, 10.0, {P_ENTRADA: Media(10, True, 4.0, 0.1, 9.0), TENSAO: Media(10, True, 3.0, 0.0, 9.0)}, True)
    n = simular_tempo.medir(h, conta, 1.0, 11, 20)
    assert (n.ate, n.comeco, n.queda.media, n.queda.erro) == (20.0, 10.0, 4.0, 0.025)
    assert n.queda.desvio == pytest.approx(np.sqrt(0.25 * 2.0 ** 2 + 0.75 * 5.0 ** 2) / 4.0, rel=1e-14)        # 6 e 9 em volta de 4
    assert n.queda.janela == pytest.approx((7.5 - 4.0) / 4.0, rel=1e-14)
    assert (n.tensao.desvio, n.tensao.janela) == (0.0, 0.0) and n.refluxo == pytest.approx(0.1, rel=1e-14)


def test_os_numeros_do_refluxo(pasta, monkeypatch):
    imitar(monkeypatch, no_tempo=AndarNoTempo(refluxo=lambda _q: 0.04))
    assert _simular(pasta)[0].numeros.refluxo == pytest.approx(0.04, rel=1e-9)
    assert np.isfinite(tempo_disco.ler(pasta).numeros.tensao.desvio)
