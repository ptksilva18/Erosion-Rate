"""A PAREDE QUE RECUA com a erosão acumulada (core/cfd/caso_recuo.py, recuo.py, recuo_disco.py, conferencia_recuo.py): as entradas, o tamanho das
etapas, o avanço até furar, o que se conta dele e o registro no disco."""
from __future__ import annotations

import json
import math
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import conferencia_recuo, recuo, recuo_disco, superficie
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_disco import PAROU, ErroRegistro
from core.cfd.caso_recuo import NUMERO, PASSO, CasoRecuo, validar
from core.cfd.dicionario import ErroFormato
from core.cfd.recuo import HORIZONTE, LIMITE, MALHA, PERFUROU, Etapa, Historia, ParedeDeProjeto
from core.cfd.recuo_disco import CamposDaEtapa, RecuoGravado
from core.dnv.avisos import ErroEntrada
from tests import malha_casos
from tests.malha_casos import caso

MM = 1.0e-3
ANO = 365.0 * 24.0 * 3600.0                          # [s]


def _projeto(nome: str = "tubo_reto", **entradas) -> ParedeDeProjeto:
    res = malha_casos.sonda() if nome == "sonda" else caso(nome)
    res = replace(res, entradas=replace(res.entradas, recuo=CasoRecuo(**{"ligado": True, **entradas})))
    return ParedeDeProjeto(res, superficie.da_malha(res.malha))


def _parado(p: ParedeDeProjeto) -> tuple[np.ndarray, np.ndarray]:
    return np.zeros((len(p.beira.parede), 3)), np.zeros(len(p.parede))


# ---- as entradas ----------------------------------------------------------------------------------------------------------------------------------------
def test_as_entradas_guardam_e_voltam():
    certo = CasoRecuo(ligado=True, horizonte=12.5, por=PASSO, etapas=7, passo=0.8, maximo=33, espessura=6.35)
    assert validar(json.loads(json.dumps(certo.para_dict()))) == certo and validar(CasoRecuo().para_dict()) == CasoRecuo()
    assert not CasoRecuo().ligado and CasoRecuo().espessura is None


@pytest.mark.parametrize("troca, chave", [
    ({"horizonte": 0.0}, "erro.fora_do_dominio"), ({"horizonte": "10"}, None), ({"passo": 1001.0}, "erro.fora_do_dominio"),
    ({"etapas": 0}, "erro.fora_do_dominio"), ({"etapas": 201}, "erro.fora_do_dominio"), ({"etapas": 3.0}, "erro.analise.opcao"),
    ({"maximo": True}, "erro.analise.opcao"), ({"ligado": 1}, "erro.analise.opcao"), ({"por": "sozinho"}, "erro.analise.opcao"),
    ({"espessura": 0.0}, "erro.nao_positivo"), ({"espessura": -3.0}, "erro.nao_positivo"), ({"outra": 1}, None)])
def test_uma_entrada_impossivel_e_recusada(troca, chave):
    with pytest.raises(ErroEntrada) as erro:
        validar({**CasoRecuo().para_dict(), **troca})
    assert chave is None or erro.value.chave == chave
    with pytest.raises(ErroEntrada):
        validar([1, 2])


def test_a_conta_muda_so_com_o_que_ela_usa():
    base = caso("tubo_reto")

    def impressao(**entradas) -> str:
        return recuo.impressao(replace(base, entradas=replace(base.entradas, recuo=CasoRecuo(**entradas))))

    assert impressao(ligado=True) == impressao() == impressao(passo=3.0, maximo=5)         # o que a outra maneira de fixar as etapas usaria
    assert len({impressao(), impressao(horizonte=11.0), impressao(etapas=6), impressao(por=PASSO), impressao(por=PASSO, maximo=5),
                impressao(espessura=5.0)}) == 6
    mais_areia = replace(base, caso=replace(base.caso, carga_areia=2.0 * base.caso.carga_areia))
    outra_areia = replace(base, entradas=replace(base.entradas, areia=CasoAreia(espalhamento=0.05)))
    assert len({recuo.impressao(x) for x in (base, mais_areia, outra_areia)}) == 3


# ---- a taxa -------------------------------------------------------------------------------------------------------------------------------------------------
def test_a_taxa_e_a_do_mapa_com_a_areia_de_um_ano():
    """r = E_L,m·m_p, em metros por ano; nada até o plano de onde a entrada copia o escoamento, e o inteiro um diâmetro depois dele."""
    p = _projeto()
    e = 3.0e-9                                                                          # [m/kg]
    taxa, s = p.taxa(np.full(len(p.parede), e)), p.parede.lugares[0]
    copia, d = p.res.comprimentos.l_reciclo, p.res.caso.d
    # a areia desta conta: 0.1 ton/ano
    certo = e * 0.1 * 1000.0
    assert p.vazao * ANO == pytest.approx(100.0, rel=1.0e-12)
    assert not taxa[s <= copia].any() and np.allclose(taxa[s >= copia + d], certo, rtol=1.0e-12)
    no_meio = (s > copia) & (s < copia + d)
    assert no_meio.any() and np.allclose(taxa[no_meio], certo * (s[no_meio] - copia) / d, rtol=1.0e-9)


def test_sem_areia_a_parede_nao_recua():
    p = _projeto()
    recuo.exigir_areia(p)
    p.vazao = 0.0
    with pytest.raises(ErroEntrada) as erro:
        recuo.exigir_areia(p)
    assert erro.value.chave == "erro.cfd.recuo_sem_areia"


# ---- o avanço ------------------------------------------------------------------------------------------------------------------------------------------------
def test_a_parede_anda_a_taxa_vezes_o_tempo():
    """A menos da inclinação da rampa da entrada, em que a distância à parede de projeto é um pouco menor."""
    p = _projeto()
    taxa = p.quanto * 0.2 * MM
    fim = recuo.avancar(p, *_parado(p), taxa, 5.0)
    assert fim.furou is None and fim.duracao == 5.0 and np.allclose(fim.fundo, taxa * 5.0, rtol=0.0, atol=2.0e-4 * MM)
    # em duas etapas, o mesmo lugar: a taxa é a mesma
    meio = recuo.avancar(p, *_parado(p), taxa, 2.0)
    fim2 = recuo.avancar(p, meio.andou, meio.falta, taxa, 3.0)
    assert np.allclose(fim2.fundo, fim.fundo, rtol=0.0, atol=2.0e-4 * MM)


def test_a_parede_fura_quando_a_espessura_acaba():
    """Na parede do tubo, onde ela é mais rápida: o instante é a espessura dividida pela taxa, também na segunda etapa."""
    p = _projeto(espessura=3.0)
    alto = np.exp(-((p.parede.lugares[0] - p.parede.lugares[0].max() / 2.0) / (0.5 * p.res.caso.d)) ** 2)
    taxa = p.quanto * alto * 0.2 * MM
    pico = float(taxa.max())
    vida = 3.0 * MM / pico
    fim = recuo.avancar(p, *_parado(p), taxa, 100.0)
    print("fura em", fim.duracao, "contra", vida, "profundidade", fim.fundo[fim.furou])
    assert taxa[fim.furou] == pytest.approx(pico, rel=1.0e-9) and fim.duracao == pytest.approx(vida, rel=2.0e-3)
    assert fim.fundo[fim.furou] == pytest.approx(3.0 * MM, rel=1.0e-3) and p.vida_sem_recuo(taxa) == pytest.approx(vida, rel=1.0e-12)
    antes = recuo.avancar(p, *_parado(p), taxa, 0.6 * vida)
    depois = recuo.avancar(p, antes.andou, antes.falta, taxa, 100.0)
    s = p.parede.lugares[0]                                                             # em volta do tubo todas as faces são iguais
    assert antes.furou is None and s[depois.furou] == pytest.approx(s[fim.furou], abs=1.0e-9) and 0.6 * vida + depois.duracao == pytest.approx(vida, rel=2.0e-3)
    # sem a espessura não há onde acabar
    livre = _projeto()
    assert recuo.avancar(livre, *_parado(livre), taxa, 100.0).furou is None and livre.vida_sem_recuo(taxa) is None


class _Oca:
    """O metal em frente de uma haste com um furo dentro: o que havia, menos `oco` [m]."""

    def __init__(self, frente, oco: float) -> None:
        self.faces, self.outra, self._cheia, self._oco = frente.faces, frente.outra, frente, oco

    def sobra(self, cantos: np.ndarray, faces: int) -> np.ndarray:
        return self._cheia.sobra(cantos, faces) - self._oco


def test_uma_peca_acaba_quando_os_dois_lados_se_encontram():
    """Sem espessura nenhuma dada: o metal de uma haste com 1 mm de cada lado, gasta dos dois. A vida sem o recuo é só a da parede de fora."""
    p = _projeto("sonda")
    p.__dict__["frente"] = _Oca(p.frente, float(np.nanmin(np.where(np.isfinite(p.havia), p.havia, np.nan))) - 2.0 * MM)
    del p.__dict__["havia"]
    taxa = np.where(p.cercadas, 0.4 * MM, 0.01 * MM)
    fim = recuo.avancar(p, *_parado(p), taxa, 5.0)
    print("os dois lados encontram-se em", fim.duracao)
    assert p.cercadas[fim.furou] and fim.duracao == pytest.approx(2.0 / 0.8, rel=0.01) and p.vida_sem_recuo(taxa) is None
    assert recuo.avancar(p, *_parado(p), taxa, 2.4).furou is None
    com = _projeto("sonda", espessura=5.0)
    assert com.vida_sem_recuo(taxa) == pytest.approx(500.0, rel=1.0e-12)
    # a espessura é a do tubo: a haste perde mais do que ela, e tem ainda metal
    fina = _projeto("sonda", espessura=1.0)
    gasta = recuo.avancar(fina, *_parado(fina), np.where(fina.cercadas, 0.4 * MM, 0.0), 3.0)
    assert gasta.furou is None and gasta.fundo[fina.cercadas].max() == pytest.approx(1.2 * MM, rel=0.01)


def test_um_recuo_grande_demais_numa_etapa_e_recusado():
    """Meia haste de uma vez: a parede dobra-se, e a conta não a aceita."""
    p = _projeto("sonda")
    with pytest.raises(ErroEntrada) as erro:
        recuo.avancar(p, *_parado(p), np.where(p.cercadas, 1.0 * MM, 0.0), 6.3)
    assert erro.value.chave == "erro.cfd.parede_dobrada"


# ---- o tamanho das etapas ------------------------------------------------------------------------------------------------------------------------------------
def test_as_etapas_pelo_numero_sao_iguais_e_acabam_no_horizonte():
    p, taxa, inicio, fins = _projeto(horizonte=10.0, etapas=3), np.array([1.0]), 0.0, []
    for feitas in range(3):
        inicio += recuo.duracao(p, taxa, feitas, inicio)
        fins.append(inicio)
    assert fins == pytest.approx([10.0 / 3.0, 20.0 / 3.0, 10.0], rel=1.0e-12) and fins[-1] == 10.0


def test_as_etapas_pelo_passo_nao_passam_dele():
    """O que resta divide-se em partes iguais, as menos que caibam no recuo pedido, e a taxa maior encurta as que faltam."""
    p = _projeto(horizonte=10.0, por=PASSO, passo=2.0)
    h1 = p.res.malha.secao.h1
    taxa = np.array([0.1, 0.7]) * h1                                                     # 7 h1 em 10 anos: 4 partes de 1.75 h1
    assert recuo.duracao(p, taxa, 0, 0.0) == pytest.approx(2.5, rel=1.0e-12)
    assert recuo.duracao(p, 2.0 * taxa, 1, 2.5) == pytest.approx(7.5 / 6.0, rel=1.0e-12)    # 10.5 h1: 6 partes
    assert recuo.duracao(p, np.array([0.8 * h1]), 0, 0.0) == pytest.approx(2.5, rel=1.0e-12)   # exatamente 4 passos
    assert recuo.duracao(p, np.zeros(3), 0, 0.0) == 10.0


# ---- os números ----------------------------------------------------------------------------------------------------------------------------------------------
def test_o_erro_das_etapas_e_o_da_regra_do_trapezio():
    """Com uma taxa que cresce em linha reta, o que a conta explícita deixa de fora é a metade do que ela subiu em cada etapa."""
    tempo, taxa = np.array([0.0, 2.0, 4.0, 6.0, 8.0]), lambda t: 0.1 + 0.02 * t
    h = Historia(tuple(tempo), (0.0,) * 5, (0.0,) * 5, tuple(taxa(tempo[:-1])))
    conta, certo = float((taxa(tempo[:-1]) * 2.0).sum()), 0.1 * 8.0 + 0.01 * 64.0
    assert recuo.erro_das_etapas(h) == pytest.approx((certo - conta) / conta, rel=1.0e-9) and certo > conta
    assert recuo.erro_das_etapas(Historia((0.0, 1.0), (0.0, 1.0), (0.0, 1.0), (1.0,))) is None
    # uma taxa que cai até acabar não fica negativa no fim da última
    caindo = Historia((0.0, 1.0, 2.0), (0.0,) * 3, (0.0,) * 3, (1.0, 0.2))
    assert recuo.erro_das_etapas(caindo) == pytest.approx(-(0.8 + 0.2) / 2.0 / 1.2, rel=1.0e-9)


def test_a_historia_segue_o_lugar_que_acaba_mais_fundo():
    p = _projeto("curva")
    taxas = [np.zeros(len(p.parede)), np.zeros(len(p.parede))]
    taxas[0][[5, 900]], taxas[1][[5, 900]] = (3.0, 2.0), (1.0, 5.0)
    fundos = [taxas[0].copy(), taxas[0] + taxas[1]]
    etapas = [_etapa(p, 0.0, 1.0, taxas[0], fundos[0]), _etapa(p, 1.0, 1.0, taxas[1], fundos[1])]
    assert recuo.historia(etapas, taxas, fundos) == Historia((0.0, 1.0, 2.0), (0.0, 3.0, 7.0), (0.0, 2.0, 7.0), (2.0, 5.0))


def _etapa(p: ParedeDeProjeto, inicio: float, dura: float, taxa: np.ndarray, fundo: np.ndarray, **outros) -> Etapa:
    campos = {"erro": 0.03, "mostrado": 0.95, "convergiu": True, "assentou": True, "nao_ortogonal": 41.5, "distorcao": 0.9, **outros}
    return Etapa(inicio, dura, recuo.lugar(p.parede, taxa), campos["erro"], recuo.lugar(p.parede, fundo),
                 *list(campos.values())[1:])


def test_um_lugar_diz_onde_ele_fica():
    p = _projeto("te")
    valores = np.zeros(len(p.parede))
    cega = int(np.flatnonzero(p.parede.na_perna_cega)[3])
    valores[cega] = 2.0
    achado = recuo.lugar(p.parede, valores)
    assert achado.face == cega and achado.valor == 2.0 and achado.na_perna_cega and achado.parte is None
    assert achado.lugar == tuple(p.parede.centros[cega].tolist()) and achado.s == p.parede.lugares[0][cega]
    assert not recuo.lugar(p.parede, valores, 0).na_perna_cega


# ---- o registro ----------------------------------------------------------------------------------------------------------------------------------------------
def _gravado(p: ParedeDeProjeto, fim: str = HORIZONTE, **outros) -> RecuoGravado:
    taxa = np.linspace(0.0, 0.3 * MM, len(p.parede))
    etapas = (_etapa(p, 0.0, 4.0, taxa, 4.0 * taxa), _etapa(p, 4.0, 4.0, 2.0 * taxa, 12.0 * taxa, convergiu=False, assentou=False))
    historia = recuo.historia(etapas, [taxa, 2.0 * taxa], [4.0 * taxa, 12.0 * taxa])
    return replace(RecuoGravado("a" * 64, ("2026-12-25T10:00:00+00:00", 4), "v2606", "2026-12-25T11:30:00+00:00", fim, etapas, historia, 31.5), **outros)


@pytest.mark.parametrize("fim", [HORIZONTE, PERFUROU, MALHA, PAROU, LIMITE])
def test_o_registro_volta_igual(fim, tmp_path):
    p = _projeto("curva")
    outros = {PERFUROU: {"furo": recuo.lugar(p.parede, np.ones(len(p.parede)), 33)},
              MALHA: {"motivo": ErroEntrada("erro.cfd.malha_nao_ortogonal", valor=78.5, maximo=70)}}.get(fim, {})
    gravado = _gravado(p, fim, **outros)
    assert recuo_disco.ler(tmp_path) is None
    recuo_disco.escrever(tmp_path, gravado)
    lido = recuo_disco.ler(tmp_path)
    assert replace(lido, motivo=None) == replace(gravado, motivo=None) and lido.tempo == 8.0
    assert (lido.motivo is None) == (fim != MALHA)
    if fim == MALHA:
        assert (lido.motivo.chave, lido.motivo.params) == (gravado.motivo.chave, gravado.motivo.params)


@pytest.mark.parametrize("estraga", [
    lambda b: b.update(formato=2), lambda b: b.pop("fim"), lambda b: b.update(fim="acabou"), lambda b: b.update(historia=None),
    lambda b: b["etapas"].pop(), lambda b: b["etapas"][0].update(convergiu="sim"), lambda b: b["etapas"][0].pop("mostrado"),
    lambda b: b["etapas"][0]["mais_fundo"].update(lugar=[1.0, 2.0]),
    lambda b: b.update(criada="2026-12-25"), lambda b: b.update(erosao=["x", 1.5]), lambda b: b.update(vida_sem_recuo="muita"),
    lambda b: b.update(furo=b["etapas"][0]["mais_fundo"]), lambda b: b.update(motivo={"chave": "erro.cfd.parede_dobrada", "params": {}}),
    lambda b: b["historia"].update(tempo=[0.0, 1.0])])
def test_um_registro_estragado_nao_passa(estraga, tmp_path):
    recuo_disco.escrever(tmp_path, _gravado(_projeto("curva")))
    arquivo = tmp_path / recuo_disco.PASTA / recuo_disco.REGISTRO
    bruto = json.loads(arquivo.read_text("utf-8"))
    estraga(bruto)
    arquivo.write_text(json.dumps(bruto), "utf-8")
    with pytest.raises(ErroRegistro):
        recuo_disco.ler(tmp_path)
    arquivo.write_bytes(b'{"formato": NaN}')
    with pytest.raises(ErroRegistro):
        recuo_disco.ler(tmp_path)


def test_os_campos_de_uma_etapa(tmp_path):
    sorteio = np.random.default_rng(2)
    campos = CamposDaEtapa(*(sorteio.random(20) for _ in range(3)), sorteio.random((7, 3)), sorteio.random((40, 3)))
    recuo_disco.gravar_campos(tmp_path, 3, campos)
    lido = recuo_disco.ler_campos(tmp_path, 3, 20, com_malha=True)
    assert all(np.array_equal(getattr(lido, c), getattr(campos, c)) for c in CamposDaEtapa.__dataclass_fields__)
    assert recuo_disco.ler_campos(tmp_path, 3, 20).malha.shape == (0, 3)
    with pytest.raises(ErroFormato):
        recuo_disco.ler_campos(tmp_path, 3, 21)                                          # de outra malha
    with pytest.raises(OSError):
        recuo_disco.ler_campos(tmp_path, 4, 20)
    recuo_disco.arquivo(tmp_path, 3).write_bytes(b"PK\x03\x04 cortado")
    with pytest.raises(ErroFormato):
        recuo_disco.ler_campos(tmp_path, 3, 20)


# ---- o que se diz dela ---------------------------------------------------------------------------------------------------------------------------------------
def test_sem_o_recuo_vale_a_taxa_da_parede_de_projeto():
    p = _projeto("curva")
    antes = conferencia_recuo.sem_recuo(p.res, _gravado(p))
    assert antes.taxa == pytest.approx(0.3, rel=1.0e-12) and antes.perda == pytest.approx(0.3 * 8.0, rel=1.0e-12)
    assert antes.vida == 31.5 and antes.empirico == p.res.alvo.e_ly_mm_ano


def test_os_avisos_da_conta():
    """A taxa dobrou da primeira etapa para a segunda, que não convergiu nem assentou."""
    p = _projeto("curva")
    gravado = _gravado(p)
    avisos = {a.chave: a.params for a in conferencia_recuo.avisos(gravado)}
    assert avisos["aviso.cfd.recuo_nao_convergiu"] == avisos["aviso.cfd.recuo_nao_assentou"] == {"etapas": "2"}
    # r = 1, 2 e, no fim da última, 3: (0.5 + 0.5)/(1 + 2)
    assert avisos["aviso.cfd.recuo_etapas"]["erro"] == pytest.approx(100.0 / 3.0, rel=1.0e-9) and avisos["aviso.cfd.recuo_etapas"]["maximo"] == 10
    uma = replace(gravado, etapas=gravado.etapas[:1], historia=Historia((0.0, 4.0), (0.0, 1.0), (0.0, 1.0), (0.1,)))
    assert [a.chave for a in conferencia_recuo.avisos(uma)] == ["aviso.cfd.recuo_uma_etapa"]
    parada = replace(gravado, etapas=(gravado.etapas[0],) * 2, historia=Historia((0.0, 4.0, 8.0), (0.0, 1.0, 2.0), (0.0, 1.0, 2.0), (0.25, 0.25)))
    assert conferencia_recuo.avisos(parada) == []
    # a malha mostra 80 % da cova da primeira etapa, em que se calculou a segunda; a forma da última não serve a escoamento nenhum
    rasa, funda = replace(gravado.etapas[0], mostrado=0.8), gravado.etapas[0]
    (aviso,) = conferencia_recuo.avisos(replace(parada, etapas=(rasa, funda)))
    assert (aviso.chave, aviso.params) == ("aviso.cfd.recuo_cova_rasa", {"parte": 80.0})
    assert conferencia_recuo.avisos(replace(parada, etapas=(funda, rasa))) == []
    assert math.isclose(recuo.ERRO_MAXIMO, 0.1) and NUMERO == "numero"
