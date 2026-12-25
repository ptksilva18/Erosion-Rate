"""A PAREDE QUE RECUA, etapa por etapa (execucao/recuar.py): da erosão gravada da análise ao registro da conta, com o solver e as trajetórias
imitados (tests/solver_imitado.py, areia_imitada.py). A conta de cada passo está em test_cfd_recuo.py e test_cfd_parede_gasta.py."""
from __future__ import annotations

import functools
import json
import shutil
from dataclasses import replace
from pathlib import Path
from threading import Event

import numpy as np
import pytest

from core.cfd import campos, caso_disco, dominio, erosao_disco, escrita_escoamento, lancamento, meio_gasto, ordem_celulas, recuo, recuo_disco
from core.cfd import resultado_areia, secao_malha, superficie, tempo_disco
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_disco import INTERROMPIDO, PAROU
from core.cfd.caso_escoamento import CasoEscoamento
from core.cfd.caso_malha import CasoMalha
from core.cfd.caso_recuo import PASSO, CasoRecuo
from core.cfd.caso_tempo import CasoTempo
from core.cfd.dominio import ResultadoCFD
from core.cfd.recuo import HORIZONTE, LIMITE, MALHA, PERFUROU
from core.dnv import executor
from core.dnv.avisos import ErroEntrada
from execucao import corrida_solver, estado, gerar_malha, pastas, prova, recuar, simular, simular_areia, simular_tempo
from execucao.erros import ErroExecucao, Parado
from execucao.recuar import RECUAR, NaEtapa, Pedido
from tests.areia_imitada import ACOMPANHAR, LEVAR, Areia
from tests.malha_casos import isolado
from tests.solver_imitado import IMITADA, imitar, velocidade

MM = 1.0e-3
SOLVER, GERADOR, VERIFICADOR = "simpleFoam", "blockMesh", "checkMesh"


@functools.cache
def _curva() -> ResultadoCFD:
    """Uma malha de umas 15 mil células, e os grãos que bastam para a parede recuar."""
    malha = CasoMalha(h1_um=1500.0, tamanho_alvo_d=0.15, tamanho_componentes_d=0.2, tamanho_tubo_d=0.4, margem_d=0.0)
    return isolado("curva", malha, l_reciclo_d=0.5, l_montante_d=2.5, l_jusante_d=2.5, areia=CasoAreia(particulas=5000, erro_pct=40.0))


@pytest.fixture(scope="module")
def _pronta(tmp_path_factory) -> tuple[Path, float]:
    """(a pasta do caso com a erosão gravada, a maior taxa dela [mm/ano])."""
    with pytest.MonkeyPatch.context() as troca:
        imitar(troca)
        troca.setattr(corrida_solver, "LEITURA", 0.0)
        pasta, conta = tmp_path_factory.mktemp("recuo") / "caso", _curva()
        simular.simular(simular.Pedido(conta, 1, False, lambda _l: conta), IMITADA, pasta, lambda _a: None, Event())
        _erodir(pasta, conta)
    projeto = recuo.ParedeDeProjeto(conta, superficie.da_malha(conta.malha))
    return pasta, float(projeto.taxa(_mapa(pasta)).max()) / MM


@pytest.fixture
def pasta(_pronta, tmp_path, monkeypatch) -> Path:
    monkeypatch.setattr(corrida_solver, "LEITURA", 0.0)
    return Path(shutil.copytree(_pronta[0], tmp_path / "caso"))


@pytest.fixture
def anos(_pronta) -> float:
    """Em que a parede recua 1 mm, à maior taxa da análise."""
    return 1.0 / _pronta[1]


def _mapa(pasta: Path) -> np.ndarray:
    return resultado_areia.ler(pasta / erosao_disco.PASTA / erosao_disco.MAPA, len(superficie.da_malha(_curva().malha))).no_disco


def _com(anos: float, **recuo_) -> ResultadoCFD:
    base = _curva()
    return replace(base, entradas=replace(base.entradas, recuo=CasoRecuo(**{"ligado": True, "horizonte": anos, "etapas": 3, **recuo_})))


def _erodir(pasta: Path, conta: ResultadoCFD):
    return simular_areia.erodir(simular_areia.Pedido(conta, 1, False), pasta, lambda _a: None, Event())


class _Ouvinte:
    def __init__(self, ao_ouvir=lambda _aviso: None) -> None:
        self.avisos: list = []
        self.ao_ouvir = ao_ouvir

    def __call__(self, aviso) -> None:
        self.avisos.append(aviso)
        self.ao_ouvir(aviso)

    @property
    def etapas(self) -> list[NaEtapa]:
        return [a for a in self.avisos if isinstance(a, NaEtapa)]


def _recuar(pasta: Path, conta: ResultadoCFD, do_zero: bool = False, ao_ouvir=lambda _a: None, parar: Event | None = None):
    ouvinte = _Ouvinte(ao_ouvir)
    return recuar.recuar(Pedido(conta, 1, do_zero), IMITADA, pasta, ouvinte, parar or Event()), ouvinte


def _estado(pasta: Path, conta: ResultadoCFD) -> estado.EstadoRecuo:
    malha = estado.ler(pasta, True, conta.malha.impressao())
    erosao = estado.ler_erosao(malha, estado.ler_escoamento(malha, escrita_escoamento.impressao(conta)), lancamento.impressao(conta),
                               resultado_areia.impressao(conta))
    return estado.ler_recuo(malha, erosao, recuo.impressao(conta))


def _utilitarios(solver) -> list[str]:
    return [c[0] for c in solver.chamadas if c[0] in (GERADOR, VERIFICADOR, SOLVER, ACOMPANHAR)]


UMA_ETAPA = [GERADOR, VERIFICADOR, SOLVER, ACOMPANHAR]     # a areia, em quantas rodadas forem


def _retrato(pasta: Path) -> dict[str, bytes]:
    """O que há na pasta da análise, menos o que a conta grava."""
    return {str(p.relative_to(pasta)): p.read_bytes() for p in sorted(pasta.rglob("*")) if p.is_file() and recuo_disco.PASTA not in p.parts}


# ---- uma conta inteira -----------------------------------------------------------------------------------------------------------------------------
def test_as_etapas_ate_o_horizonte(pasta, anos, monkeypatch, tmp_path):
    solver, conta, antes = imitar(monkeypatch), _com(3.0 * anos), _retrato(pasta)
    g, ouvinte = _recuar(pasta, conta)
    assert (g.fim, len(g.etapas), g.furo, g.motivo) == (HORIZONTE, 3, None, None) and g.tempo == pytest.approx(3.0 * anos, rel=1.0e-12)
    assert recuo_disco.ler(pasta) == g and _estado(pasta, conta) == estado.EstadoRecuo(estado.ATUAL, g)
    assert _retrato(pasta) == antes and sorted(p.name for p in tmp_path.iterdir()) == ["caso", "caso.recede2", "caso.recede3"]
    assert pastas.do_programa(pasta) and sorted(p.name for p in (pasta / "recuo").iterdir()) == [
        "etapa1.npz", "etapa2.npz", "etapa3.npz", "recuo.json"]
    # a primeira etapa é a da análise: nada se simula nela
    assert [(a.numero, a.inicio) for a in ouvinte.etapas] == [(2, g.etapas[1].inicio), (3, g.etapas[2].inicio)]
    assert _utilitarios(solver) == 2 * UMA_ETAPA and ouvinte.avisos[0] == ouvinte.avisos[1] == RECUAR and ouvinte.etapas[0] is ouvinte.avisos[2]
    # cada uma anda pela erosão dela, e a profundidade é a soma das taxas vezes os tempos
    parede, soma = superficie.da_malha(conta.malha), 0.0
    projeto = recuo.ParedeDeProjeto(conta, parede)
    for k, etapa in enumerate(g.etapas, start=1):
        lidos = recuo_disco.ler_campos(pasta, k, len(parede), com_malha=True)
        assert np.array_equal(lidos.taxa, projeto.taxa(_mapa(recuar.pasta(pasta, k)))) and etapa.mais_rapido.valor == lidos.taxa.max()
        soma = soma + lidos.taxa * etapa.duracao
        assert etapa.mais_fundo.valor == lidos.fundo.max() == pytest.approx(soma.max(), rel=0.02)
        assert (len(lidos.malha) > 0) == (k < 3) and etapa.convergiu and etapa.erro == erosao_disco.ler(recuar.pasta(pasta, k)).numeros.erro_do_pico
    assert g.etapas[0].mais_rapido.valor / MM * anos == pytest.approx(1.0, rel=1.0e-12) and g.vida_sem_recuo is None
    assert g.historia.maior[-1] == g.etapas[-1].mais_fundo.valor and g.historia.ali[-1] == g.historia.maior[-1]


def test_cada_etapa_tem_a_malha_da_parede_gasta(pasta, anos, monkeypatch):
    """A que está na pasta dela é a que o programa moveu, e a parede dela, a que a etapa de antes deixou."""
    imitar(monkeypatch)
    conta = _com(3.0 * anos)
    _g, ouvinte = _recuar(pasta, conta)
    parede = superficie.da_malha(conta.malha)
    projeto = recuo.ParedeDeProjeto(conta, parede)
    for aviso in ouvinte.etapas:
        lidos, destino = recuo_disco.ler_campos(pasta, aviso.numero - 1, len(parede), com_malha=True), recuar.pasta(pasta, aviso.numero)
        assert np.array_equal(aviso.conta.malha.pontos(), conta.malha.pontos() + lidos.malha)
        assert estado.ler(destino, True, aviso.conta.malha.impressao()).situacao == estado.ATUAL
        assert np.array_equal(superficie.da_malha(aviso.conta.malha).cantos, projeto.gasta(lidos.na_parede).cantos)


def test_o_escoamento_parte_do_da_etapa_de_antes(pasta, anos, monkeypatch):
    """Célula por célula: a velocidade imitada é uma conta do lugar da célula, e na partida está a do lugar em que ela estava."""
    imitar(monkeypatch)
    _g, ouvinte = _recuar(pasta, _com(2.0 * anos, etapas=2))
    (segunda,) = ouvinte.etapas
    destino, iteracao = recuar.pasta(pasta, 2), caso_disco.ler_escoamento(pasta).iteracao
    partida, de_antes = campos.ler(destino / "0" / "U").dentro, campos.ler(pasta / str(iteracao) / "U").dentro
    centros = simular.campos_gravados(pasta, iteracao, _curva().malha)["U"]
    assert np.allclose(partida, de_antes, rtol=1.0e-12) and np.array_equal(centros, de_antes)
    agora = campos.ler(destino / str(caso_disco.ler_escoamento(destino).iteracao) / "U").dentro
    assert np.abs(agora - partida).max() > 1.0e-3                          # 2 vezes o que o centro da célula mais funda andou: perto de 1 mm
    assert np.allclose(agora, velocidade(_centros(segunda.conta)), rtol=1.0e-9, atol=1.0e-12)


def _centros(conta: ResultadoCFD) -> np.ndarray:
    """O de cada célula, na ordem do solver."""
    q = secao_malha.quadrilateros(conta.malha.secao)
    planos = [tubo.secoes()[:, q].mean(axis=2) for tubo in conta.malha.tubos]
    return ordem_celulas.lugares(conta.malha).no_solver([(p[:-1] + p[1:]) / 2.0 for p in planos])


# ---- as outras maneiras de acabar --------------------------------------------------------------------------------------------------------------------
def test_a_parede_fura_antes_do_horizonte(pasta, anos, monkeypatch):
    """1.5 mm de parede: fura na segunda etapa, e a vida sem o recuo é a da taxa da análise."""
    imitar(monkeypatch)
    conta = _com(3.0 * anos, espessura=1.5)
    g, _ = _recuar(pasta, conta)
    assert g.fim == PERFUROU and len(g.etapas) == 2 and anos < g.tempo < 2.0 * anos
    assert g.furo.valor == pytest.approx(1.5 * MM, rel=1.0e-3) and g.vida_sem_recuo == pytest.approx(1.5 * anos, rel=1.0e-12)
    assert recuo_disco.ler(pasta) == g and not recuo_disco.ler_campos(pasta, 2, _faces(), com_malha=True).malha.size


def _faces() -> int:
    return len(superficie.da_malha(_curva().malha))


def test_o_maximo_de_etapas(pasta, anos, monkeypatch):
    """O passo manda, e a conta para onde o usuário mandou, longe do horizonte."""
    imitar(monkeypatch)
    conta = _com(1000.0 * anos, por=PASSO, passo=10.0, maximo=2)
    g, _ = _recuar(pasta, conta)
    assert (g.fim, len(g.etapas)) == (LIMITE, 2) and g.tempo < 1000.0 * anos


def test_uma_malha_que_nao_aguenta_acaba_a_conta(pasta, anos, monkeypatch):
    """O motivo fica no registro, com as etapas prontas; e nada se simula na malha recusada."""
    solver, medir, malhas = imitar(monkeypatch), meio_gasto.medir, set()

    def recusar(malha, *args):
        malhas.add(malha.impressao())
        if len(malhas) == 2:                               # a da terceira etapa: a da segunda mede-se também quando a areia anda nela
            raise ErroEntrada("erro.cfd.malha_torcida", celula=7)
        return medir(malha, *args)
    monkeypatch.setattr(meio_gasto, "medir", recusar)
    g, _ = _recuar(pasta, _com(3.0 * anos))
    assert (g.fim, len(g.etapas), g.motivo.chave, g.motivo.params) == (MALHA, 2, "erro.cfd.malha_torcida", {"celula": 7})
    assert recuo_disco.ler(pasta).motivo.params == {"celula": 7} and _utilitarios(solver) == UMA_ETAPA
    # outro erro não é um fim da conta
    monkeypatch.setattr(meio_gasto, "medir", lambda *_a: (_ for _ in ()).throw(ErroEntrada("erro.cfd.caminhos")))
    with pytest.raises(ErroEntrada) as erro:
        _recuar(pasta, _com(3.0 * anos), do_zero=True)
    assert erro.value.chave == "erro.cfd.caminhos" and recuo_disco.ler(pasta).fim == INTERROMPIDO


# ---- parar, continuar, recomeçar --------------------------------------------------------------------------------------------------------------------------
def test_uma_conta_parada_continua_dali(pasta, anos, monkeypatch, tmp_path):
    """Parada na areia da segunda etapa: a primeira fica pronta, a malha e o escoamento da segunda também, e o fim é o mesmo de uma conta sem parar."""
    solver, conta, parar = imitar(monkeypatch), _com(3.0 * anos), Event()
    inteira = _recuar(Path(shutil.copytree(pasta, tmp_path / "outra")), conta)[0]
    parada, _ = _recuar(pasta, conta, ao_ouvir=lambda a: parar.set() if a == simular_areia.LANCAR else None, parar=parar)
    assert (parada.fim, len(parada.etapas)) == (PAROU, 1) and parada.etapas == inteira.etapas[:1] and recuo_disco.ler(pasta) == parada
    assert _estado(pasta, conta).situacao == estado.ATUAL
    solver.chamadas.clear()
    g, ouvinte = _recuar(pasta, conta)
    assert g.etapas == inteira.etapas and g.historia == inteira.historia and [a.numero for a in ouvinte.etapas] == [2, 3]
    assert _utilitarios(solver) == [ACOMPANHAR, *UMA_ETAPA]
    # acabada, rodar de novo não faz nada
    solver.chamadas.clear()
    assert _recuar(pasta, conta)[0] == g and solver.chamadas == []


def test_parada_a_mover_a_malha(pasta, anos, monkeypatch):
    """O deslocamento da malha não chegou ao disco: ele faz-se antes de a segunda etapa correr."""
    solver, conta, parar, passos = imitar(monkeypatch), _com(2.0 * anos, etapas=2), Event(), []

    def ouvir(aviso) -> None:
        passos.append(aviso)
        if passos == [RECUAR]:
            parar.set()
    parada, _ = _recuar(pasta, conta, ao_ouvir=ouvir, parar=parar)
    assert (parada.fim, len(parada.etapas), solver.chamadas) == (PAROU, 1, [])
    assert not recuo_disco.ler_campos(pasta, 1, _faces(), com_malha=True).malha.size
    g, _ = _recuar(pasta, conta)
    assert (g.fim, len(g.etapas)) == (HORIZONTE, 2) and recuo_disco.ler_campos(pasta, 1, _faces(), com_malha=True).malha.size


def test_parar_antes_da_primeira_etapa_nao_grava(pasta, anos, monkeypatch):
    imitar(monkeypatch)
    parar = Event()
    parar.set()
    with pytest.raises(Parado):
        _recuar(pasta, _com(anos), parar=parar)
    assert not (pasta / "recuo").exists() and _estado(pasta, _com(anos)).situacao == estado.NAO_CALCULADA


def test_do_zero_aproveita_o_que_serve(pasta, anos, monkeypatch):
    """A conta refaz-se, e os casos das etapas já prontos, da mesma malha e das mesmas entradas, não."""
    solver, conta = imitar(monkeypatch), _com(2.0 * anos, etapas=2)
    g, _ = _recuar(pasta, conta)
    solver.chamadas.clear()
    de_novo, ouvinte = _recuar(pasta, conta, do_zero=True)
    assert de_novo.etapas == g.etapas and solver.chamadas == [] and [a.numero for a in ouvinte.etapas] == [2]


@pytest.mark.parametrize("estraga", ["campos", "sem_campos", "registro"])
def test_o_que_nao_se_le_faz_se_de_novo(pasta, anos, monkeypatch, estraga):
    imitar(monkeypatch)
    conta = _com(2.0 * anos, etapas=2)
    g, _ = _recuar(pasta, conta)
    onde = pasta / "recuo" / ("recuo.json" if estraga == "registro" else "etapa1.npz")
    onde.unlink() if estraga == "sem_campos" else onde.write_bytes(onde.read_bytes()[:200])
    if estraga == "registro":
        assert _estado(pasta, conta).situacao == estado.ILEGIVEL
    de_novo, _ = _recuar(pasta, conta)
    assert de_novo.etapas == g.etapas and recuo_disco.ler(pasta) == de_novo


def test_com_outras_entradas_a_conta_e_outra(pasta, anos, monkeypatch):
    imitar(monkeypatch)
    primeira = _recuar(pasta, _com(2.0 * anos, etapas=2))[0]
    outra = _com(2.0 * anos, etapas=2, espessura=5.0)
    assert _estado(pasta, outra) == estado.EstadoRecuo(estado.DE_OUTRAS, primeira)
    assert _recuar(pasta, outra)[0].vida_sem_recuo == pytest.approx(5.0 * anos, rel=1.0e-12) and _estado(pasta, outra).situacao == estado.ATUAL


def test_a_conta_e_da_erosao_que_esta_no_disco(pasta, anos, monkeypatch):
    """A mesma análise com a erosão lançada outra vez: a primeira etapa já não é a que está na pasta."""
    imitar(monkeypatch)
    conta = _com(2.0 * anos, etapas=2)
    g = _recuar(pasta, conta)[0]
    registro = pasta / "erosao" / "erosao.json"
    bruto = json.loads(registro.read_text("utf-8"))
    registro.write_text(json.dumps({**bruto, "criada": "2026-01-01T00:00:00+00:00"}), "utf-8")
    assert _estado(pasta, conta) == estado.EstadoRecuo(estado.DE_OUTRAS, g)
    nova = _recuar(pasta, conta)[0]
    assert nova.erosao[0] == "2026-01-01T00:00:00+00:00" and _estado(pasta, conta).situacao == estado.ATUAL


# ---- o que a conta exige -------------------------------------------------------------------------------------------------------------------------------------
def test_a_conta_precisa_da_erosao(pasta, anos, monkeypatch):
    imitar(monkeypatch)
    aluminio = _com(anos)
    with pytest.raises(ErroExecucao) as erro:
        _recuar(pasta, replace(aluminio, caso=replace(aluminio.caso, material="aluminio")))
    assert erro.value.chave == "erro.cfd.sem_erosao" and not (pasta / "recuo").exists()
    sem_areia = replace(aluminio, caso=replace(aluminio.caso, carga_areia=0.0))
    with pytest.raises(ErroEntrada):
        _recuar(pasta, sem_areia)


def test_sem_erosao_nenhuma_nao_ha_recuo(pasta, anos, monkeypatch):
    imitar(monkeypatch, areia=Areia(batem=0.0))
    shutil.rmtree(pasta / "erosao")
    _erodir(pasta, _curva())
    with pytest.raises(ErroExecucao) as erro:
        _recuar(pasta, _com(anos))
    assert erro.value.chave == "erro.cfd.recuo_sem_erosao"


def test_o_disco_e_a_memoria_que_acabam_dizem_se(pasta, anos, monkeypatch):
    imitar(monkeypatch)

    def falhar(tipo):
        def _falhar(*_a, **_k):
            raise tipo("sem espaço")
        return _falhar
    for tipo, chave in ((OSError, "erro.cfd.disco"), (MemoryError, "erro.cfd.memoria")):
        monkeypatch.setattr(recuo_disco, "gravar_campos", falhar(tipo))
        with pytest.raises(ErroExecucao) as erro:
            _recuar(pasta, _com(anos))
        assert erro.value.chave == chave


def test_gerar_a_malha_leva_a_conta(pasta, anos, monkeypatch):
    """Outra malha na pasta da análise: as etapas eram da que saiu."""
    imitar(monkeypatch)
    _recuar(pasta, _com(anos, etapas=1))
    assert (pasta / "recuo").is_dir()
    gerar_malha.gerar(_curva().malha, IMITADA, pasta, lambda _a: None, Event())
    assert not (pasta / "recuo").exists()


# ---- no escoamento que muda no tempo -------------------------------------------------------------------------------------------------------------------------
def test_cada_etapa_tem_o_escoamento_no_tempo_dela(tmp_path, monkeypatch):
    """O permanente, o que muda no tempo e a areia, nesta ordem, em cada etapa."""
    monkeypatch.setattr(corrida_solver, "LEITURA", 0.0)
    solver, base = imitar(monkeypatch), prova.conta_da_prova()
    entradas = replace(base.entradas, escoamento=CasoEscoamento(iteracoes=60), areia=CasoAreia(particulas=5000, erro_pct=40.0, rodadas=2),
                       tempo=CasoTempo(ligado=True, descarte=0.0, janela=2.0, quadro=0.1, erro_pct=5.0, duracao=12.0))
    conta, pasta = dominio.calcular(entradas, base.caso, executor.calcular(base.caso)), tmp_path / "caso"
    parada = replace(conta, entradas=replace(entradas, tempo=replace(entradas.tempo, ligado=False)))
    simular.simular(simular.Pedido(parada, 1, False, lambda _l: parada), IMITADA, pasta, lambda _a: None, Event())
    simular_tempo.simular(simular_tempo.Pedido(conta, 1, False), IMITADA, pasta, lambda _a: None, Event())
    _erodir(pasta, conta)
    projeto = recuo.ParedeDeProjeto(conta, superficie.da_malha(conta.malha))
    mapa = resultado_areia.ler(pasta / "erosao" / erosao_disco.MAPA, len(projeto.parede))
    anos = 0.5 * MM / float(projeto.taxa(mapa.no_disco).max())
    conta = replace(conta, entradas=replace(conta.entradas, recuo=CasoRecuo(True, 2.0 * anos, etapas=2)))
    solver.chamadas.clear()
    g, _ = _recuar(pasta, conta)
    assert g.fim == HORIZONTE and [e.convergiu for e in g.etapas] == [True, True]
    corridas = [c[0] for c in solver.chamadas if c[0] not in ("decomposePar", "reconstructPar", "potentialFoam")]
    assert corridas[:3] == [GERADOR, VERIFICADOR, SOLVER] and corridas[3] not in (SOLVER, LEVAR) and corridas[4] == LEVAR and corridas[-1] == ACOMPANHAR
    assert tempo_disco.ler(recuar.pasta(pasta, 2)).fim == tempo_disco.ASSENTOU
    assert erosao_disco.ler(recuar.pasta(pasta, 2)).numeros.janela is not None
