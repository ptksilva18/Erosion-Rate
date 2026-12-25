"""O escoamento no tempo (core/cfd/caso_tempo.py, assentou_no_tempo.py, tempo_disco.py, numerica_no_tempo.py e a leitura dos monitores), sem solver."""
import json
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import assentou_no_tempo, caso_cfd, caso_tempo, monitores, numerica, numerica_no_tempo, passagem, tempo_disco
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_disco import INTERROMPIDO, ErroRegistro
from core.cfd.caso_escoamento import K_OMEGA_SST, LAMINAR
from core.cfd.caso_tempo import CasoTempo
from core.cfd.monitores import P_ENTRADA, TENSAO, Historico, Leitura
from core.cfd.tempo_disco import ASSENTOU, ESGOTOU, MediaGravada, NumerosNoTempo, TempoGravado
from core.dnv.avisos import ErroEntrada
from tests.malha_casos import isolado


# ---- as entradas -------------------------------------------------------------------------------------------------------------------------------
def test_as_entradas_vao_e_voltam_e_um_projeto_antigo_ganha_as_iniciais():
    caso = CasoTempo(ligado=True, courant=4.0, voltas=2, quadro=0.05, janela=12.0, erro_pct=1.5, descarte=7.5, duracao=80.0)
    assert caso_tempo.validar(json.loads(json.dumps(caso.para_dict()))) == caso
    antigo = CasoCFD().para_dict()
    del antigo["tempo"]
    assert caso_cfd.validar(antigo).tempo == CasoTempo() and not CasoTempo().ligado


@pytest.mark.parametrize("muda, erro", [
    ({"courant": 0.0}, "erro.fora_do_dominio"), ({"quadro": 11.0}, "erro.fora_do_dominio"), ({"voltas": 0}, "erro.fora_do_dominio"),
    ({"voltas": 2.0}, "erro.analise.opcao"), ({"voltas": True}, "erro.analise.opcao"), ({"ligado": 1}, "erro.analise.opcao"),
    ({"erro_pct": 0.0}, "erro.fora_do_dominio"),
    ({"janela": 0.35}, "erro.cfd.tempo_janela"),                     # menos de dois quadros
    ({"janela": 301.0}, "erro.cfd.tempo_janela"),                    # mais do que a corrida avança
    ({"descarte": 200.5}, "erro.cfd.tempo_nao_cabe"),                # não sobra uma janela na corrida
    ({"descarte": -1.0}, "erro.fora_do_dominio"),
])
def test_as_entradas_que_nao_valem(muda, erro):
    with pytest.raises(ErroEntrada) as e:
        caso_tempo.validar({**CasoTempo().para_dict(), **muda})
    assert e.value.chave == erro


def test_os_intervalos_cobrem_a_janela_e_o_descarte():
    for janela, quadro, n in ((20.0, 0.1, 200), (0.3, 0.1, 3), (1.0, 0.3, 4), (0.7, 0.1, 7)):
        assert CasoTempo(janela=janela, quadro=quadro).intervalos == n == CasoTempo(descarte=janela, quadro=quadro).descartados
    assert CasoTempo(descarte=0.0).descartados == 0


# ---- quando a conta acaba ------------------------------------------------------------------------------------------------------------------------
def _sinal(n: int, memoria: float, semente: int) -> np.ndarray:
    z = np.random.default_rng(semente).standard_normal(n)
    x = np.empty(n)
    x[0] = z[0]
    for k in range(1, n):
        x[k] = memoria * x[k - 1] + np.sqrt(1.0 - memoria ** 2) * z[k]
    return x


def _historico(t: np.ndarray, p: np.ndarray, tensao: np.ndarray) -> Historico:
    nada = np.zeros(len(t))
    return Historico(t, {}, np.zeros((len(t), 3)), p, tensao, nada, nada, nada)


QUADRO = 0.002
SEM_DESCARTE = CasoTempo(descarte=0.0, janela=20.0, quadro=0.1, erro_pct=2.0)


def _corrida(n_quadros: int, largura: float, passos: int = 5):
    """Um valor por passo, cinco passos por quadro, com um começo que se perde em 15 quadros."""
    t = QUADRO / passos * np.arange(1, n_quadros * passos + 1)
    comeco = np.exp(-t / (15 * QUADRO))
    return _historico(t, 40.0 * (1.0 + largura * np.repeat(_sinal(n_quadros, 0.3, 1), passos) + comeco),
                      0.9 * (1.0 + largura * np.repeat(_sinal(n_quadros, 0.3, 2), passos) + 0.5 * comeco))


def test_acaba_quando_as_duas_medias_se_sabem_e_a_janela_coube_depois_do_comeco():
    caso, h = SEM_DESCARTE, _corrida(600, 0.1)
    conta, n = assentou_no_tempo.quando(h, caso, QUADRO, 0)
    assert conta.assentou and conta.ate == pytest.approx(n * QUADRO, rel=1e-14)
    corte = round(conta.comeco / QUADRO)
    assert 30 <= corte <= 150 and n - corte >= caso.intervalos                 # três tempos do começo, pelo menos
    assert conta.medias[P_ENTRADA].media == pytest.approx(40.0, rel=0.03) and conta.medias[TENSAO].media == pytest.approx(0.9, rel=0.03)
    assert max(conta.erro(P_ENTRADA), conta.erro(TENSAO)) <= 0.02
    for m in range(assentou_no_tempo.MINIMO, n):                                # o primeiro em que as três se cumprem
        antes = assentou_no_tempo.avaliar(h, caso, QUADRO, m * QUADRO)
        assert not antes.assentou, m


@pytest.mark.parametrize("muda", [{"erro_pct": 0.02}, {"janela": 100.0}])
def test_nao_acaba_com_um_erro_grande_nem_sem_a_janela(muda):
    h = _corrida(600, 0.1)
    assert assentou_no_tempo.quando(h, SEM_DESCARTE, QUADRO, 0)[1] is not None
    conta, n = assentou_no_tempo.quando(h, replace(SEM_DESCARTE, **muda), QUADRO, 0)
    assert n is None and conta is not None and not conta.assentou


def test_nao_acaba_enquanto_um_dos_dois_ainda_anda():
    h = _corrida(600, 0.02)
    anda = replace(h, tensao=0.9 * (1.0 + np.linspace(0.0, 1.0, len(h))))
    assert assentou_no_tempo.quando(h, SEM_DESCARTE, QUADRO, 0)[1] is not None
    assert assentou_no_tempo.quando(anda, SEM_DESCARTE, QUADRO, 0)[1] is None


def test_uma_oscilacao_que_demora_a_nascer_so_se_ve_com_o_descarte():
    """Quase parado até ao quadro 450, e depois a balançar: sem o descarte a corrida acaba antes de a oscilação nascer, com uma média que não é a dela."""
    n, por_quadro = 1200, 5
    t = QUADRO / por_quadro * np.arange(1, n * por_quadro + 1)
    cresce = np.clip((t / QUADRO - 450.0) / 50.0, 0.0, 1.0)
    onda = np.sin(2.0 * np.pi * t / (37.0 * QUADRO))
    h = _historico(t, 40.0 * (1.0 + 0.3 * cresce * (1.0 + 0.2 * onda)), 0.9 * (1.0 + 0.2 * cresce * (1.0 + 0.2 * onda)))
    sem, cedo = assentou_no_tempo.quando(h, SEM_DESCARTE, QUADRO, 0)
    assert cedo == SEM_DESCARTE.intervalos and sem.erro(P_ENTRADA) < 1e-12
    caso = replace(SEM_DESCARTE, descarte=50.0)
    com, tarde = assentou_no_tempo.quando(h, caso, QUADRO, 0)
    assert tarde >= caso.descartados + caso.intervalos == 700 and com.comeco >= 500 * QUADRO * (1.0 - 1e-12)
    assert com.medias[P_ENTRADA].media == pytest.approx(40.0 * 1.3, rel=0.03) and com.medias[TENSAO].media == pytest.approx(0.9 * 1.2, rel=0.03)


def test_durante_o_descarte_as_medias_veem_se_mas_nao_acabam_nada():
    h = _corrida(600, 0.1)
    antes, depois = (assentou_no_tempo.avaliar(h, caso, QUADRO, 400 * QUADRO) for caso in (SEM_DESCARTE, replace(SEM_DESCARTE, descarte=39.5)))
    assert antes.assentou and not depois.assentou and depois.medias == antes.medias and depois.comeco == antes.comeco


def test_olhar_aos_bocados_da_o_mesmo_quadro():
    caso, h = SEM_DESCARTE, _corrida(600, 0.1)
    de_uma_vez, olhado, achado = assentou_no_tempo.quando(h, caso, QUADRO, 0)[1], 0, None
    for ate in range(7, len(h) + 1, 37):
        parte = _historico(h.iteracao[:ate], h.p_entrada[:ate], h.tensao[:ate])
        achado = assentou_no_tempo.quando(parte, caso, QUADRO, olhado)[1]
        if achado is not None:
            break
        olhado = int(parte.iteracao[-1] / QUADRO * (1.0 + 1e-9))
    assert achado == de_uma_vez


def test_sem_quadros_nao_ha_conta():
    vazio = _historico(np.zeros(0), np.zeros(0), np.zeros(0))
    assert assentou_no_tempo.avaliar(vazio, CasoTempo(), QUADRO) is None
    assert assentou_no_tempo.quando(vazio, CasoTempo(), QUADRO, 0) == (None, None)


# ---- os monitores ----------------------------------------------------------------------------------------------------------------------------------
def _monitor(caso, nome: str, comeco: str, cabecalho: str, linhas: list[str]) -> None:
    pasta = caso / monitores.PASTA / nome / comeco
    pasta.mkdir(parents=True)
    (pasta / f"{nome}.dat").write_text("\n".join([cabecalho, *linhas]) + "\n", encoding="ascii")


def _monitores(caso, comeco: str, tempos: list[str], p: float) -> None:
    _monitor(caso, monitores.RESIDUOS, comeco, "# Time\tUx_initial\tp_initial", [f"{t}\t1e-4\t2e-3" for t in tempos])
    _monitor(caso, monitores.FAIXA, comeco, "# Time\tmin\tmax", [f"{t}\t(-1 -2 -3)\t(4 1 2)" for t in tempos])
    for nome, valor in ((P_ENTRADA, p), (TENSAO, 0.5), (monitores.VAZAO_ENTRADA, -2.0), (monitores.VAZAO, 2.0), (monitores.VAZAO_ABS, 2.2)):
        _monitor(caso, nome, comeco, "# Time\tvalor", [f"{t}\t{valor}" for t in tempos])


def test_os_monitores_leem_se_com_o_instante_no_lugar_da_iteracao(tmp_path):
    """A segunda corrida parte do último quadro gravado, 0.0025: o que a primeira fez depois dele não vale."""
    _monitores(tmp_path, "0", ["0.001", "0.002", "0.0025", "0.0031"], 7.0)
    _monitores(tmp_path, "0.0025", ["0.0026", "1.25e-02"], 8.0)
    h = Leitura(tmp_path, 0.0025, float).ler()
    assert h.iteracao.tolist() == [0.001, 0.002, 0.0025, 0.0026, 0.0125]
    assert h.p_entrada.tolist() == [7.0, 7.0, 7.0, 8.0, 8.0]
    assert h.velocidade[0].tolist() == [4.0, 2.0, 3.0] and h.refluxo[0] == pytest.approx(0.05, rel=1e-12)
    assert monitores.instante("1.25e-02") == 0.0125 and monitores.instante("constant") is None and monitores.instante("0.1.2") is None


# ---- o registro ------------------------------------------------------------------------------------------------------------------------------------
NUMEROS = NumerosNoTempo(0.31, 0.04, MediaGravada(41.0, 0.012, 0.05, -0.013), MediaGravada(0.9, 0.018, 0.11, 0.019), 0.002)
GRAVADO = TempoGravado(("2026-12-24T05:00:00+00:00", 800), "a" * 64, "v2606", "2026-12-24T06:00:00+00:00", ASSENTOU, QUADRO, 20, 220, (50.0, 20.0, 2.0), NUMEROS)


def test_o_registro_vai_e_volta(tmp_path):
    assert tempo_disco.ler(tmp_path) is None
    (tmp_path / tempo_disco.PASTA).mkdir()
    for gravado in (GRAVADO, replace(GRAVADO, fim=INTERROMPIDO, numeros=None)):
        tempo_disco.escrever(tmp_path / tempo_disco.PASTA, gravado)
        assert tempo_disco.ler(tmp_path) == gravado


@pytest.mark.parametrize("estraga", [
    lambda b: b.update(formato=2), lambda b: b.update(fim="outro"), lambda b: b.update(numeros=None), lambda b: b.pop("quadro"),
    lambda b: b.update(criada="2026-12-24T06:00:00"), lambda b: b["numeros"]["queda"].update(erro="x"), lambda b: b.update(ultimo=1.5),
    lambda b: b.update(criterios=[50.0, 20.0]),
])
def test_um_registro_estragado_nao_se_le(tmp_path, estraga):
    pasta = tmp_path / tempo_disco.PASTA
    pasta.mkdir()
    tempo_disco.escrever(pasta, GRAVADO)
    bruto = json.loads((pasta / tempo_disco.REGISTRO).read_text("utf-8"))
    estraga(bruto)
    (pasta / tempo_disco.REGISTRO).write_text(json.dumps(bruto), "utf-8")
    with pytest.raises(ErroRegistro):
        tempo_disco.ler(tmp_path)


@pytest.mark.parametrize("monitor", ["queda", "tensao"])
@pytest.mark.parametrize("afasta, avisa", [(0.0199, False), (0.0201, True), (-0.0201, True)])
def test_a_janela_que_nao_representa_a_media_avisa(monitor, afasta, avisa):
    """Afastada da média inteira mais que o erro pedido, 2 %, para um lado ou para o outro."""
    numeros = replace(NUMEROS, refluxo=0.0, **{monitor: replace(getattr(NUMEROS, monitor), janela=afasta)})
    avisos = replace(GRAVADO, numeros=numeros).avisos()
    assert [a.chave for a in avisos] == (["aviso.cfd.tempo_janela"] if avisa else [])
    if avisa:
        outro = {"queda": ("tensao", 1.9), "tensao": ("pressao", -1.3)}[monitor]
        do_monitor = {"queda": "pressao", "tensao": "tensao"}[monitor]
        assert avisos[0].params == pytest.approx({do_monitor: 100.0 * afasta, outro[0]: outro[1], "maximo": 2.0}, rel=1e-12)


@pytest.mark.parametrize("componente, mais", [("reducao", {}), ("te_cego", {"perna_cega_d": 3.0}), ("curva", {})])
def test_a_passagem_e_o_volume_pela_vazao(componente, mais):
    conta = isolado(componente, **mais)
    s = (np.arange(20_000) + 0.5) * conta.dominio.linha.comprimento / 20_000
    a_mao = np.mean([(conta.dominio.linha.diametro(x) / conta.caso.d) ** 2 for x in s]) * conta.dominio.linha.comprimento / conta.caso.d
    q = passagem.em_du(conta.dominio, conta.caso.d)
    assert q == pytest.approx(a_mao, rel=2e-4)
    if componente == "reducao":
        assert q < 0.95 * conta.dominio.linha.comprimento / conta.caso.d
    # o começo que não a cobre avisa, e só com o escoamento no tempo
    for descarte, ligado, avisa in ((0.99 * q, True, True), (1.01 * q, True, False), (0.99 * q, False, False)):
        avisos = isolado(componente, tempo=CasoTempo(ligado=ligado, descarte=descarte), **mais).avisos
        assert [a.params for a in avisos if a.chave == "aviso.cfd.tempo_comeco"] == ([{"comeco": descarte, "passagem": q}] if avisa else [])
    # e uma janela mais curta que ela
    for janela, ligado, avisa in ((0.99 * q, True, True), (1.01 * q, True, False), (0.99 * q, False, False)):
        avisos = isolado(componente, tempo=CasoTempo(ligado=ligado, janela=janela), **mais).avisos
        assert [a.params for a in avisos if a.chave == "aviso.cfd.tempo_janela_curta"] == (
            [{"janela": janela, "passagem": q, "inicio": 100.0}] if avisa else [])


def test_uma_media_que_nao_se_sabe_nao_culpa_a_janela():
    def avisos(erro):
        numeros = replace(NUMEROS, refluxo=0.0, queda=replace(NUMEROS.queda, janela=0.05, erro=erro))
        return [a.chave for a in replace(GRAVADO, numeros=numeros, fim=ESGOTOU).avisos()]
    assert avisos(0.06) == ["aviso.cfd.tempo_nao_assentou"]
    assert avisos(0.04) == ["aviso.cfd.tempo_nao_assentou", "aviso.cfd.tempo_janela"]


def test_a_impressao_e_a_do_que_muda_os_campos():
    caso = CasoTempo()
    uma = tempo_disco.impressao(caso, QUADRO)
    for muda in ({"courant": 5.0}, {"voltas": 4}):
        assert tempo_disco.impressao(replace(caso, **muda), QUADRO) != uma
    assert tempo_disco.impressao(caso, 2.0 * QUADRO) != uma
    assert tempo_disco.impressao(replace(caso, descarte=3.0, janela=30.0, erro_pct=1.0, duracao=500.0, ligado=True), QUADRO) == uma


def test_os_quadros_pelo_numero(tmp_path):
    for nome in ("0", "0.002", "0.004", "0.0062", "0.4", "constant", "4e-05"):
        (tmp_path / nome).mkdir()
    (tmp_path / "0.008").write_bytes(b"")
    assert {n: p.name for n, p in tempo_disco.quadros(tmp_path, QUADRO).items()} == {1: "0.002", 2: "0.004", 200: "0.4"}


# ---- a numérica --------------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("modelo", (K_OMEGA_SST, LAMINAR))
def test_a_numerica_e_a_do_permanente_com_o_tempo_de_segunda_ordem(modelo):
    parado, no_tempo = numerica.esquemas(modelo), numerica_no_tempo.esquemas(modelo)
    assert no_tempo["ddtSchemes"] == {"default": "backward"}
    assert {k: v for k, v in no_tempo.items() if k not in ("ddtSchemes", "divSchemes")} \
        == {k: v for k, v in parado.items() if k not in ("ddtSchemes", "divSchemes")}
    assert not any("bounded" in v for v in no_tempo["divSchemes"].values()) and list(no_tempo["divSchemes"]) == list(parado["divSchemes"])
    solucao = numerica_no_tempo.solucao(numerica.equacoes(modelo), 3)
    assert solucao["PIMPLE"]["nOuterCorrectors"] == 3 and set(solucao["relaxationFactors"]["equations"].values()) == {1}


def test_a_corrida_grava_os_quadros_e_guarda_os_ultimos():
    c = numerica_no_tempo.controle(K_OMEGA_SST, 10.0, 1e-6, 0.4, QUADRO, 221)
    assert (c["maxCo"], c["endTime"], c["writeInterval"], c["purgeWrite"], c["startFrom"]) == (10.0, 0.4, QUADRO, 221, "latestTime")
    assert c["adjustTimeStep"] is True and c["writeControl"] == "adjustable"
