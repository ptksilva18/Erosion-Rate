"""LANÇAR A AREIA e O ESTUDO DE MALHA (execucao/simular_areia.py, estudar_malha.py), do escoamento gravado ao registro da erosão: com o
solver e a conta das trajetórias imitados (tests/solver_imitado.py, areia_imitada.py). Os de verdade, em test_execucao_levar_graos.py e
test_areia_de_verdade.py."""
from __future__ import annotations

import functools
import shutil
from dataclasses import replace
from pathlib import Path
from threading import Event

import numpy as np
import pytest

from core.cfd import campos, caso_disco, conferencia_erosao, dicionario, dominio, erosao_disco, erosao_impacto, escrita_escoamento, impactos
from core.cfd import injecao_areia, lancamento, meio_do_grao, ordem_celulas, resultado_areia, secao_malha, superficie, trajetorias
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_disco import INTERROMPIDO, PAROU
from core.cfd.contorno import NU_T
from core.cfd.ricochete import CONSTANTE
from core.cfd.dominio import ResultadoCFD
from core.cfd.erosao_disco import ASSENTOU, ESGOTOU
from core.cfd.malha_bloco import PAREDE, PAREDE_ALVO
from core.dnv import executor
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from execucao import corrida_solver, estado, estudar_malha, pastas, simular, simular_areia
from execucao.erros import ErroExecucao, Parado
from execucao.levar_graos import LOG
from execucao.meio_gravado import Leitor
from execucao.simular_areia import CAMINHOS, LANCAR, MEDIR, SEMEAR, Andamento, Pedido
from tests.areia_imitada import ACOMPANHAR, ANGULO, LEVAR, PELO_FUNDO, QUEDA, VELOCIDADE, Areia
from tests.malha_casos import caso
from tests.solver_imitado import IMITADA, Andar, imitar, nu_na_parede, turbulencia, velocidade

DENTRO = 5                 # uma em mil delas
N = 5000                   # menos que o mínimo da tela: aqui se conferem as contas, e não a erosão
FOLGADO = 40.0             # um erro que o pico das partículas imitadas atinge na primeira rodada
APERTADO = 0.1             # e um que ele nunca atinge


def _com(conta: ResultadoCFD, objeto: dict | None = None, **areia) -> ResultadoCFD:
    """A mesma conta, na mesma malha, com outras entradas da areia; `objeto`: na análise de erosão de baixo."""
    return replace(conta, entradas=replace(conta.entradas, areia=replace(conta.entradas.areia, **areia)), caso=replace(conta.caso, **(objeto or {})))


@functools.cache
def _curva() -> ResultadoCFD:
    res = caso("curva")
    return replace(res, entradas=replace(res.entradas, areia=CasoAreia(particulas=N, erro_pct=FOLGADO)))


@pytest.fixture(scope="module")
def _pronta(tmp_path_factory) -> Path:
    """A pasta do caso com o escoamento gravado."""
    with pytest.MonkeyPatch.context() as troca:
        imitar(troca)
        troca.setattr(corrida_solver, "LEITURA", 0.0)
        pasta = tmp_path_factory.mktemp("areia") / "caso"
        simular.simular(simular.Pedido(_curva(), 1, False, lambda _l: _curva()), IMITADA, pasta, lambda _aviso: None, Event())
    return pasta


@pytest.fixture
def pasta(_pronta, tmp_path, monkeypatch) -> Path:
    monkeypatch.setattr(corrida_solver, "LEITURA", 0.0)
    return Path(shutil.copytree(_pronta, tmp_path / "caso"))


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


def _erodir(pasta: Path, conta: ResultadoCFD, processos: int = 1, do_zero: bool = False, ouvinte: _Ouvinte | None = None,
            parar: Event | None = None):
    ouvinte = ouvinte or _Ouvinte()
    return simular_areia.erodir(Pedido(conta, processos, do_zero), pasta, ouvinte, parar or Event()), ouvinte


def _estado(pasta: Path, conta: ResultadoCFD) -> estado.EstadoErosao:
    malha = estado.ler(pasta, True, conta.malha.impressao())
    return estado.ler_erosao(malha, estado.ler_escoamento(malha, escrita_escoamento.impressao(conta)), lancamento.impressao(conta),
                             resultado_areia.impressao(conta))


def _da_erosao(pasta: Path) -> list[str]:
    return sorted(p.name for p in (pasta / "erosao").iterdir())


# ---- uma corrida inteira ----------------------------------------------------------------------------------------------------------------------
def test_o_grao_encontra_o_escoamento_gravado(pasta, monkeypatch):
    """O que se dá a core/cfd/meio_do_grao.py: os campos da iteração, a viscosidade de cada face da parede, o raio do d50 e o do maior grão; uma
    vez só, para as rodadas todas; e a velocidade de partida das partículas é a da célula da entrada."""
    recebidas, partidas, meio, parte, medir = [], [], meio_do_grao.Medidas.meio, injecao_areia.partir, meio_do_grao.Medidas.__init__
    maiores = []
    monkeypatch.setattr(meio_do_grao.Medidas, "__init__", lambda self, *args: maiores.append(args[2]) or medir(self, *args))
    monkeypatch.setattr(meio_do_grao.Medidas, "meio", lambda self, *args: recebidas.append(args) or meio(self, *args))
    monkeypatch.setattr(injecao_areia, "partir", lambda malha, u, *resto: partidas.append(u) or parte(malha, u, *resto))
    imitar(monkeypatch)
    conta = _com(_curva(), erro_pct=APERTADO, rodadas=2, espalhamento=0.1)
    _erodir(pasta, conta)
    malha, lugares = conta.malha, ordem_celulas.lugares(conta.malha)
    q, encostadas, todas = secao_malha.quadrilateros(malha.secao), [], []
    for tubo in malha.tubos:
        p = tubo.secoes()[:, q].mean(axis=2)
        todas.append((p[:-1] + p[1:]) / 2.0)
        encostadas.append(todas[-1][:, :malha.secao.n_volta].reshape(-1, 3))
    centros = lugares.no_solver(todas)
    ((_lugares, u, dos_dois, nu_w, nu, raio, no_tempo, densidade),), (maior,) = recebidas, maiores
    assert no_tempo is None and densidade is None
    assert np.allclose(u, velocidade(centros), rtol=1.0e-9, atol=1.0e-6) and set(dos_dois) == {"k", "omega"}
    assert all(np.allclose(campo, turbulencia(centros), rtol=1.0e-9, atol=1.0e-6) for campo in dos_dois.values())
    assert np.allclose(nu_w, nu_na_parede(np.concatenate(encostadas)), rtol=1.0e-9) and nu == conta.fluido.nu
    assert raio == 0.5e-6 * conta.caso.d_p_um and maior == pytest.approx(1.6 * raio)
    assert len(partidas) == 3 and all(np.array_equal(x, lugares.em_ordem(malha, u)[0][0]) for x in partidas)


def test_a_viscosidade_de_cada_face_fica_na_face_dela(pasta, monkeypatch):
    """O solver guarda as faces de cada parede na ordem dele, qualquer que ela seja."""
    conta = _curva()
    malha, lugares, parede = conta.malha, ordem_celulas.lugares(conta.malha), superficie.da_malha(conta.malha)
    certo, da_face = campos.ler, np.random.default_rng(3).uniform(1.0e-5, 9.0e-5, len(parede))
    contorno = dicionario.ler_contorno(pasta / "constant/polyMesh/boundary")
    mistura = np.random.default_rng(4).permutation(len(parede))
    comeco = contorno[PAREDE]["nFaces"]
    da_regiao = {PAREDE: mistura[:comeco], PAREDE_ALVO: mistura[comeco:]}

    def do_solver(*_args) -> np.ndarray:
        saida = np.full(max(c["startFace"] + c["nFaces"] for c in contorno.values()), -1)
        for regiao, quais in da_regiao.items():
            saida[contorno[regiao]["startFace"]:][:len(quais)] = quais
        return saida

    def ler(arquivo):
        campo = certo(arquivo)
        return replace(campo, paredes={r: da_face[quais] for r, quais in da_regiao.items()}) if arquivo.name == NU_T else campo
    monkeypatch.setattr(superficie.Superficie, "do_solver", do_solver)
    monkeypatch.setattr(campos, "ler", ler)
    iteracao = max(int(p.name) for p in pasta.iterdir() if p.name.isdigit())
    assert np.array_equal(Leitor(conta, pasta, parede, lugares).campos(pasta / str(iteracao)).nu_w, da_face)


def test_um_grao_maior_que_o_tubo_aguenta_diz_isso(pasta, monkeypatch):
    imitar(monkeypatch)
    with pytest.raises(ErroEntrada) as erro:
        _erodir(pasta, _com(_curva(), {"d_p_um": 6.0e4}))
    assert erro.value.chave == "erro.cfd.grao_grande" and not (pasta / "areia").exists()


@pytest.mark.parametrize("processos", [1, 2, 3])
def test_do_escoamento_ao_mapa(pasta, monkeypatch, processos):
    """O choque imitado cai no centro da face em que bate: lido de volta, ele tem de estar na face que tem aquele centro."""
    solver, conta = imitar(monkeypatch), _curva()
    fim, ouvinte = _erodir(pasta, conta, processos)
    g = fim.gravada
    assert (g.fim, g.rodadas, g.lancadas, g.dentro) == (ASSENTOU, 1, N, 0) and erosao_disco.ler(pasta) == g
    assert ouvinte.passos == [SEMEAR, SEMEAR, LANCAR, MEDIR, CAMINHOS]
    # as trajetórias, à parte, correm num processo só; e nada do solver se abre
    assert [(c[0], n) for c, n in zip(solver.chamadas, solver.processos)] == [(LEVAR, processos), (ACOMPANHAR, 1)]
    parede, i = superficie.da_malha(conta.malha), impactos.ler(erosao_disco.choques(pasta, 1)).choques
    assert len(i) == g.numeros.impactos > 0.5 * N
    assert np.allclose(i.posicao, parede.centros[i.face], atol=1.0e-9 * conta.caso.d), "um choque voltou noutra face"
    assert (i.angulo == ANGULO).all() and (i.velocidade == VELOCIDADE).all()
    w = erosao_impacto.calcular(i, erosao_impacto.resposta(conta.caso), N)
    assert fim.mapa.no_disco.max() <= erosao_impacto.por_face(i, w, parede).max(), "a média num disco passou da maior face"
    # o mapa e os caminhos no disco são os da conta; nada do solver sobra, e o que há é tudo do programa
    lido = resultado_areia.ler(pasta / "erosao/mapa.npz", len(parede))
    assert np.array_equal(lido.no_disco, fim.mapa.no_disco) and lido.no_disco.max() == g.numeros.pico.e_lm
    assert len(trajetorias.ler(pasta / "erosao/trajetorias.npz")) == trajetorias.QUANTAS
    assert _da_erosao(pasta) == ["choques1.npz", "erosao.json", "mapa.npz", "trajetorias.npz"] and not (pasta / "areia").exists()
    assert pastas.do_programa(pasta)
    assert _estado(pasta, conta) == estado.EstadoErosao(estado.ATUAL, g)


def test_o_numero_de_processos_nao_muda_o_resultado(pasta, monkeypatch, tmp_path):
    imitar(monkeypatch)
    outra = Path(shutil.copytree(pasta, tmp_path / "outra"))
    um, tres = _erodir(pasta, _curva(), 1)[0].gravada, _erodir(outra, _curva(), 3)[0].gravada
    assert um.numeros == tres.numeros


def test_o_andamento_das_particulas(pasta, monkeypatch):
    imitar(monkeypatch, areia=Areia(por_olhada=5, demora=2))
    _fim, ouvinte = _erodir(pasta, _com(_curva(), erro_pct=APERTADO, rodadas=2))
    primeira = [a for a in ouvinte.andamentos if a.rodada == 1]
    assert [a.lancadas for a in primeira][:3] == [0, 0, N // 10] and primeira[-1].lancadas == N == primeira[-1].fora
    assert all(0 <= a.fora <= a.lancadas <= a.total == N and a.ultima == 2 for a in ouvinte.andamentos)
    assert all(a.numeros is None for a in primeira)
    segunda = [a for a in ouvinte.andamentos if a.rodada == 2]
    assert segunda and all(a.numeros.lancadas == N for a in segunda), "a segunda rodada mostra o que a primeira deu"


# ---- rodada por rodada ------------------------------------------------------------------------------------------------------------------------
def test_as_rodadas_continuam_a_sequencia(pasta, monkeypatch):
    solver, conta = imitar(monkeypatch), _com(_curva(), erro_pct=APERTADO, rodadas=2)
    partidas, partir = [], injecao_areia.partir
    monkeypatch.setattr(injecao_areia, "partir", lambda malha, u, primeira, n, *resto: (
        partidas.append((primeira, n)), partir(malha, u, primeira, n, *resto))[1])
    fim, _ = _erodir(pasta, conta)
    assert (fim.gravada.fim, fim.gravada.rodadas, fim.gravada.lancadas) == (ESGOTOU, 2, 2 * N)
    # as da segunda são outras: as mesmas outra vez não juntariam nada, e o erro calculado cairia assim mesmo
    assert partidas == [(1, N), (N + 1, N), (1, trajetorias.QUANTAS)]
    partes = [impactos.ler(erosao_disco.choques(pasta, k)).choques for k in (1, 2)]
    assert partes[0].particula.max() <= N < partes[1].particula.min() and partes[1].particula.max() <= 2 * N
    # continuar faz outras tantas, a partir de onde ela parou, e os caminhos já estavam feitos
    solver.chamadas.clear()
    fim, ouvinte = _erodir(pasta, conta, 2)
    assert (fim.gravada.fim, fim.gravada.rodadas, fim.gravada.lancadas) == (ESGOTOU, 4, 4 * N)
    assert {a.rodada for a in ouvinte.andamentos} == {3, 4} and {a.ultima for a in ouvinte.andamentos} == {4}
    assert ouvinte.passos[:2] == [SEMEAR, MEDIR], "as rodadas de antes medem-se antes de lançar outra"
    assert solver.chamadas == [(LEVAR,)] * 2 and CAMINHOS not in ouvinte.passos
    assert impactos.ler(erosao_disco.choques(pasta, 3)).choques.particula.min() > 2 * N and partidas[3:] == [(2 * N + 1, N), (3 * N + 1, N)]
    # com mais partículas o erro cai com a raiz do número delas, e a medida é a de todas juntas
    juntos = impactos.juntar([impactos.ler(erosao_disco.choques(pasta, k)) for k in range(1, 5)])
    assert len(juntos.choques) == fim.gravada.numeros.impactos
    assert np.array_equal(juntos.chegadas.particula, np.arange(1, 4 * N + 1)) and fim.gravada.numeros.fundo.parte == pytest.approx(PELO_FUNDO, abs=1.0e-9)
    erros = {a.particulas: a.erro for a in fim.gravada.numeros.estudo}
    assert erros[4 * N] == pytest.approx(erros[N] / 2.0, rel=0.25)


def test_a_primeira_celula_da_entrada_da_a_velocidade(pasta, monkeypatch):
    """A partícula parte com a velocidade do campo do solver na célula da entrada em que está."""
    imitar(monkeypatch)
    vistas = []
    partir = injecao_areia.partir
    monkeypatch.setattr(injecao_areia, "partir", lambda malha, u, *resto: (vistas.append(u), partir(malha, u, *resto))[1])
    _erodir(pasta, _curva())
    # o escoamento imitado é uma conta do lugar da célula: u_x = 20 + 2·x, no meio da primeira camada
    malha = _curva().malha
    x = float(np.mean(malha.tubos[0].secoes(slice(0, 2))[:, :, 0]))
    assert np.allclose(vistas[0][:, 0], 20.0 + 2.0 * x, atol=1.0e-6) and len(vistas[0]) == malha.secao.n_celulas


def test_outro_material_so_se_mede_de_novo(pasta, monkeypatch):
    """O K a dobrar dá o dobro da erosão nos mesmos choques, sem abrir o solver."""
    solver, conta = imitar(monkeypatch), _com(_curva(), dict(material="usuario", mat_rho_t=7800.0, mat_k=2.0e-9, mat_n=2.6))
    antes = _erodir(pasta, conta)[0].gravada
    solver.chamadas.clear()
    outra = _com(conta, dict(mat_k=4.0e-9))
    assert _estado(pasta, outra).situacao == estado.OUTRA_MEDIDA
    fim, ouvinte = _erodir(pasta, outra)
    assert solver.chamadas == [] and ouvinte.passos == [SEMEAR, MEDIR] and fim.gravada.lancadas == N
    assert fim.gravada.numeros.pico.e_lm == pytest.approx(2.0 * antes.numeros.pico.e_lm, rel=1.0e-12)
    assert _estado(pasta, outra).situacao == estado.ATUAL and _estado(pasta, conta).situacao == estado.OUTRA_MEDIDA
    # um disco maior dilui o pico
    largo = _com(outra, disco_d=0.3)
    assert _erodir(pasta, largo)[0].gravada.numeros.pico.e_lm < fim.gravada.numeros.pico.e_lm and solver.chamadas == []


@pytest.mark.parametrize("mudar", [
    dict(ricochete=CONSTANTE), dict(aspereza=2.0), dict(turbulencia=False), dict(espalhamento=0.0)])
def test_outra_areia_comeca_do_zero(pasta, monkeypatch, mudar):
    solver = imitar(monkeypatch)
    _erodir(pasta, _com(_curva(), erro_pct=APERTADO, rodadas=2))
    solver.chamadas.clear()
    outra = _com(_curva(), **mudar)
    assert _estado(pasta, outra).situacao == estado.DE_OUTRAS
    fim, _ = _erodir(pasta, outra)
    assert fim.gravada.rodadas == 1 and _da_erosao(pasta) == ["choques1.npz", "erosao.json", "mapa.npz", "trajetorias.npz"]
    assert solver.chamadas == [(LEVAR,), (ACOMPANHAR,)], "os caminhos eram os da areia de antes"


def test_do_zero_e_uma_rodada_que_sumiu(pasta, monkeypatch):
    imitar(monkeypatch)
    conta = _com(_curva(), erro_pct=APERTADO, rodadas=2)
    _erodir(pasta, conta)
    assert _erodir(pasta, conta, do_zero=True)[0].gravada.rodadas == 2
    # sem a primeira, a sequência ficaria com um buraco: começa outra vez
    erosao_disco.choques(pasta, 1).unlink()
    assert _erodir(pasta, conta)[0].gravada.rodadas == 2
    (pasta / "erosao/erosao.json").write_text("{", "utf-8")
    assert _estado(pasta, conta).situacao == estado.ILEGIVEL
    assert _erodir(pasta, conta)[0].gravada.rodadas == 2


def test_uma_queda_no_meio_nao_perde_as_rodadas_feitas(pasta, monkeypatch):
    """O programa caiu na terceira rodada: o registro diz que ela não acabou, com as duas que valem, e a pasta da conta ficou lá."""
    imitar(monkeypatch)
    conta = _com(_curva(), erro_pct=APERTADO, rodadas=2)
    g = _erodir(pasta, conta)[0].gravada
    erosao_disco.escrever(pasta, replace(g, fim=INTERROMPIDO, numeros=None))
    assert _estado(pasta, conta).gravada.numeros is None
    velha = pasta / erosao_disco.PASTA_DA_CONTA
    velha.mkdir()
    (velha / "graos.npz").write_bytes(b"pela metade")
    fim, _ = _erodir(pasta, replace(conta, entradas=replace(conta.entradas, areia=replace(conta.entradas.areia, rodadas=1))))
    assert (fim.gravada.fim, fim.gravada.rodadas) == (ESGOTOU, 3) and not velha.exists()


# ---- parar ----------------------------------------------------------------------------------------------------------------------------------------
def _parar_na(rodada: int, parar: Event) -> _Ouvinte:
    def ouvir(aviso) -> None:
        if isinstance(aviso, Andamento) and aviso.rodada == rodada and aviso.lancadas:
            parar.set()
    return _Ouvinte(ouvir)


def test_parar_na_primeira_rodada_nao_deixa_nada(pasta, monkeypatch):
    imitar(monkeypatch)
    parar, antes = Event(), {p.name for p in pasta.iterdir()}
    with pytest.raises(Parado):
        _erodir(pasta, _curva(), ouvinte=_parar_na(1, parar), parar=parar)
    assert {p.name for p in pasta.iterdir()} == antes
    assert _estado(pasta, _curva()).situacao == estado.NAO_CALCULADA


def test_parar_na_segunda_guarda_a_primeira(pasta, monkeypatch):
    imitar(monkeypatch)
    conta, parar = _com(_curva(), erro_pct=APERTADO, rodadas=3), Event()
    fim, ouvinte = _erodir(pasta, conta, ouvinte=_parar_na(2, parar), parar=parar)
    assert (fim.gravada.fim, fim.gravada.rodadas, fim.gravada.lancadas) == (PAROU, 1, N) and fim.gravada.numeros.pico is not None
    assert not (pasta / "areia").exists() and CAMINHOS not in ouvinte.passos and "trajetorias.npz" not in _da_erosao(pasta)
    fim, ouvinte = _erodir(pasta, conta)
    assert fim.gravada.rodadas == 4 and "trajetorias.npz" in _da_erosao(pasta)


# ---- o que falha ---------------------------------------------------------------------------------------------------------------------------------------
def _falha(pasta: Path, conta: ResultadoCFD, **como) -> ErroEntrada:
    with pytest.raises(ErroEntrada) as erro:
        _erodir(pasta, conta, **como)
    return erro.value


def test_uma_falha_na_primeira_rodada(pasta, monkeypatch):
    imitar(monkeypatch, areia=Areia(cai=True))
    erro = _falha(pasta, _curva())
    assert erro.chave == "erro.cfd.graos" and not (pasta / "erosao").exists() and not (pasta / "areia").exists()
    assert erro.params["log"] == str(pasta / LOG) and (pasta / LOG).read_text("utf-8") == QUEDA == erro.params["final"]


@pytest.mark.parametrize("arquivo, estraga", [("nut", b"outra coisa"), ("U", b"")])
def test_um_campo_que_nao_se_le(pasta, monkeypatch, arquivo, estraga):
    solver = imitar(monkeypatch)
    iteracao = max((p for p in pasta.iterdir() if p.name.isdigit()), key=lambda p: int(p.name))
    (iteracao / arquivo).write_bytes(estraga)
    assert _falha(pasta, _curva()).chave == "erro.cfd.arquivo_do_solver" and solver.chamadas == [] and not (pasta / "erosao").exists()


def test_um_escoamento_que_nao_entra(pasta, monkeypatch):
    """Um campo em que o fluido sai pela entrada não tem de onde lançar areia."""
    imitar(monkeypatch)
    ler = campos.ler
    monkeypatch.setattr(campos, "ler", lambda arquivo: replace(ler(arquivo), dentro=-ler(arquivo).dentro) if arquivo.name == "U" else ler(arquivo))
    assert _falha(pasta, _curva()).chave == "erro.cfd.arquivo_do_solver"


def test_uma_falha_na_segunda_guarda_a_primeira(pasta, monkeypatch):
    solver = imitar(monkeypatch)
    conta = _com(_curva(), erro_pct=APERTADO, rodadas=3)

    def ouvir(aviso) -> None:
        if isinstance(aviso, Andamento) and aviso.rodada == 2:
            solver.areia.cai = True
    assert _falha(pasta, conta, ouvinte=_Ouvinte(ouvir)).chave == "erro.cfd.graos"
    g = erosao_disco.ler(pasta)
    assert (g.fim, g.rodadas) == (PAROU, 1) and g.numeros.pico is not None
    assert _estado(pasta, conta).situacao == estado.ATUAL and not (pasta / "areia").exists()


def test_uma_falha_nos_caminhos_nao_desfaz_a_erosao(pasta, monkeypatch):
    imitar(monkeypatch)

    def ruim(*_args):
        raise OSError("disco cheio")
    monkeypatch.setattr(trajetorias, "gravar", ruim)
    fim, _ = _erodir(pasta, _curva())
    assert fim.gravada.fim == ASSENTOU and "trajetorias.npz" not in _da_erosao(pasta) and erosao_disco.ler(pasta) == fim.gravada


def test_particulas_que_nao_saem(pasta, monkeypatch):
    """Até uma em mil pode ficar; mais que isso, o resultado diz quantas ficaram."""
    imitar(monkeypatch, areia=Areia(dentro=DENTRO))
    poucas = _erodir(pasta, _curva())[0].gravada
    assert poucas.dentro == DENTRO and "areia_dentro" not in str(resultado_areia.avisos(poucas.numeros, CasoAreia(), True, 0.0))
    imitar(monkeypatch, areia=Areia(dentro=DENTRO + 1))
    muitas = _erodir(pasta, _curva(), do_zero=True)[0].gravada
    assert muitas.dentro == DENTRO + 1 and "areia_dentro" in str(resultado_areia.avisos(muitas.numeros, CasoAreia(), True, 0.0))


def test_sem_escoamento_nao_ha_erosao(pasta, monkeypatch):
    solver = imitar(monkeypatch)
    e = _curva().entradas
    outro = replace(_curva(), entradas=replace(e, escoamento=replace(e.escoamento, rugosidade_um=50.0)))
    assert _falha(pasta, outro).chave == "erro.cfd.sem_escoamento"
    assert _falha(pasta.with_name("nenhuma"), _curva()).chave == "erro.cfd.sem_escoamento" and solver.chamadas == []


@pytest.mark.parametrize("do_zero", [True, False])
def test_outro_escoamento_leva_a_erosao(pasta, monkeypatch, do_zero):
    """Outro escoamento, do começo ou continuado, muda os campos em que as partículas andaram: a erosão sai com os de antes."""
    imitar(monkeypatch)
    _erodir(pasta, _curva())
    e = _curva().entradas
    mais = replace(_curva(), entradas=replace(e, escoamento=replace(e.escoamento, residuo=1.0e-7)))
    simular.simular(simular.Pedido(mais, 1, do_zero, lambda _l: mais), IMITADA, pasta, lambda _aviso: None, Event())
    assert not (pasta / "erosao").exists() and _estado(pasta, _curva()).situacao == estado.NAO_CALCULADA


def test_a_erosao_de_outro_escoamento_nao_vale(pasta, monkeypatch):
    imitar(monkeypatch)
    g = _erodir(pasta, _curva())[0].gravada
    erosao_disco.escrever(pasta, replace(g, escoamento=(g.escoamento[0], g.escoamento[1] + 50)))
    assert _estado(pasta, _curva()).situacao == estado.DE_OUTRAS
    fim, _ = _erodir(pasta, _curva())
    assert fim.gravada.rodadas == 1 and _estado(pasta, _curva()).situacao == estado.ATUAL


# ---- o estudo de malha -----------------------------------------------------------------------------------------------------------------------------------
def _outra(entradas: CasoCFD, objeto: Caso) -> ResultadoCFD:
    return dominio.calcular(entradas, objeto, executor.calcular(objeto))


def _estudar(pasta: Path, conta: ResultadoCFD, ouvinte=None, parar=None):
    ouvinte = ouvinte or _Ouvinte()
    pedido = estudar_malha.Pedido(conta, lambda res: 1 if res.malha.n_celulas < 20_000 else 2, lambda entradas: _outra(entradas, conta.caso))
    return estudar_malha.estudar(pedido, IMITADA, pasta, ouvinte, parar or Event()), ouvinte


def test_as_tres_malhas(pasta, monkeypatch, tmp_path):
    solver, conta = imitar(monkeypatch), _curva()
    g = _erodir(pasta, conta)[0].gravada
    estudo, ouvinte = _estudar(pasta, conta)
    assert len(estudo.niveis) == 3 and sorted(p.name for p in tmp_path.iterdir()) == ["caso", "caso.mesh2", "caso.mesh3"]
    celulas = [n.celulas for n in estudo.niveis]
    malhas = [a for a in ouvinte.avisos if isinstance(a, estudar_malha.Malha)]
    assert [m.nivel for m in malhas] == [1, 2] and [conta.malha.n_celulas, *(m.conta.malha.n_celulas for m in malhas)] == celulas
    assert celulas[0] > celulas[1] > celulas[2] and estudo.niveis[0].pico == g.numeros.pico.e_lm
    for i, nivel in enumerate(estudo.niveis):
        dela = erosao_disco.ler(pasta if i == 0 else tmp_path / f"caso.mesh{i + 1}")
        assert dela.numeros.pico.e_lm == nivel.pico and dela.numeros.pico.erro == nivel.erro
        assert nivel.inteiro
    # o registro da análise ganha só o estudo, e ele é o dela
    agora = erosao_disco.ler(pasta)
    assert replace(agora, estudo=None) == g and agora.estudo == estudo and conferencia_erosao.estudo_atual(conta, agora)
    assert not conferencia_erosao.estudo_atual(_com(conta, dict(material="aluminio")), agora)
    # de novo: nada se refaz
    solver.chamadas.clear()
    assert _estudar(pasta, conta)[0] == estudo and solver.chamadas == []


def test_uma_malha_que_precisou_de_mais_saida_nao_se_refaz(pasta, monkeypatch, tmp_path):
    """A primeira das mais grossas teve refluxo, e a saída dela se alongou: a pasta tem outra malha que a pedida, e é ela que vale."""
    solver = imitar(monkeypatch, andar=Andar(refluxo=lambda _i: 0.03 if [c[0] for c in solver.chamadas].count("blockMesh") == 1 else 0.0))
    conta = _curva()
    _erodir(pasta, conta)
    estudo, ouvinte = _estudar(pasta, conta)
    longe = [a for a in ouvinte.avisos if isinstance(a, simular.Alongada)]
    assert len(longe) == 1 and [c[0] for c in solver.chamadas].count("blockMesh") == 3
    lido = caso_disco.ler_escoamento(tmp_path / "caso.mesh2")
    assert [t[0] for t in lido.tentativas] == [simular.saida_d(conta)] and lido.numeros.refluxo == 0.0
    solver.chamadas.clear()
    assert _estudar(pasta, conta)[0] == estudo and solver.chamadas == []


def test_o_escoamento_de_uma_malha_que_nao_convergiu_continua(pasta, monkeypatch, tmp_path):
    """Como o da análise: rodar o estudo de novo dá mais iterações a ele, e a areia dele se lança outra vez."""
    solver, conta = imitar(monkeypatch), _curva()
    _erodir(pasta, conta)
    _estudar(pasta, conta)
    dela = tmp_path / "caso.mesh3"
    escoado = caso_disco.ler_escoamento(dela)
    caso_disco.escrever_registro(dela, caso_disco.ler_registro(dela), replace(escoado, fim=caso_disco.ESGOTOU))
    solver.chamadas.clear()
    estudo, _ = _estudar(pasta, conta)
    corridas = [c[0] for c in solver.chamadas if c[0] in ("simpleFoam", LEVAR, ACOMPANHAR)]
    assert corridas == ["simpleFoam", *[LEVAR] * erosao_disco.ler(dela).rodadas, ACOMPANHAR]
    assert caso_disco.ler_escoamento(dela).iteracao > escoado.iteracao and estudo.niveis[2].inteiro


def test_medir_de_novo_guarda_o_estudo_no_registro(pasta, monkeypatch):
    """O estudo é de outra medida, e a tela o diz; mas ele não some do registro enquanto o escoamento for o mesmo."""
    imitar(monkeypatch)
    _erodir(pasta, _curva())
    estudo, _ = _estudar(pasta, _curva())
    outra = _com(_curva(), dict(material="aluminio"))
    g = _erodir(pasta, outra)[0].gravada
    assert g.estudo == estudo and not conferencia_erosao.estudo_atual(outra, g)
    assert _erodir(pasta, _curva())[0].gravada.estudo == estudo


def test_parar_o_estudo_guarda_as_malhas_prontas(pasta, monkeypatch):
    imitar(monkeypatch)
    _erodir(pasta, _curva())
    parar = Event()

    def ouvir(aviso) -> None:
        if isinstance(aviso, estudar_malha.Malha) and aviso.nivel == 2:
            parar.set()
    with pytest.raises(Parado):
        _estudar(pasta, _curva(), _Ouvinte(ouvir), parar)
    g = erosao_disco.ler(pasta)
    assert len(g.estudo.niveis) == 2 and g.fim == ASSENTOU
    assert len(_estudar(pasta, _curva())[0].niveis) == 3


def test_parar_no_meio_da_areia_de_uma_malha_nao_a_conta(pasta, monkeypatch):
    """A segunda rodada da malha 3 parada: o que ela já tem não é o pico dela, e o estudo fica com as duas prontas."""
    imitar(monkeypatch)
    conta, parar, malha = _com(_curva(), erro_pct=APERTADO, rodadas=2), Event(), []
    _erodir(pasta, conta)

    def ouvir(aviso) -> None:
        if isinstance(aviso, estudar_malha.Malha):
            malha.append(aviso.nivel)
        elif isinstance(aviso, Andamento) and malha[-1:] == [2] and aviso.rodada == 2 and aviso.lancadas:
            parar.set()
    with pytest.raises(Parado):
        _estudar(pasta, conta, _Ouvinte(ouvir), parar)
    assert parar.is_set() and len(erosao_disco.ler(pasta).estudo.niveis) == 2
    parada = erosao_disco.ler(pasta.with_name(pasta.name + ".mesh3"))
    assert (parada.fim, parada.lancadas) == (PAROU, N)
    estudo, _ = _estudar(pasta, conta)
    assert len(estudo.niveis) == 3 and erosao_disco.ler(pasta.with_name(pasta.name + ".mesh3")).lancadas == 3 * N


def test_o_estudo_precisa_da_erosao(pasta, monkeypatch):
    imitar(monkeypatch)
    with pytest.raises(ErroExecucao) as erro:
        _estudar(pasta, _curva())
    assert erro.value.chave == "erro.cfd.sem_erosao"
    # de outra medida também não: o pico da primeira malha não seria comparável
    _erodir(pasta, _curva())
    with pytest.raises(ErroExecucao) as erro:
        _estudar(pasta, _com(_curva(), dict(material="aluminio")))
    assert erro.value.chave == "erro.cfd.sem_erosao"


def test_um_estudo_sem_erosao_nenhuma(pasta, monkeypatch):
    imitar(monkeypatch, areia=Areia(batem=0.0))
    fim, _ = _erodir(pasta, _curva())
    assert fim.gravada.numeros.pico is None and fim.gravada.fim == ESGOTOU and fim.gravada.numeros.impactos == 0
    with pytest.raises(ErroExecucao) as erro:
        _estudar(pasta, _curva())
    assert erro.value.chave == "erro.cfd.estudo_sem_erosao"
