"""OS ARQUIVOS do solver: o formato (core/cfd/dicionario.py), o relatório do verificador e a recusa da malha (core/cfd/qualidade.py)
e o registro da pasta de um caso (core/cfd/caso_disco.py)."""
from __future__ import annotations

import json
import math
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from core.cfd import caso_disco, conferencia_erosao, dicionario, qualidade, referencia
from core.cfd.caso_disco import FINS, INTERROMPIDO, ErroRegistro, EscoamentoGravado, MalhaGravada
from core.cfd.dicionario import ErroFormato
from core.cfd.monitores import P_ENTRADA, TENSAO, VAZAO
from core.cfd.qualidade import ErroRelatorio, Qualidade
from core.dnv.avisos import ErroEntrada
from tests import malha_util
from tests.malha_casos import caso
from tests.unit.test_cfd_campos import NUMEROS


# ---- o dicionário --------------------------------------------------------------------------------------------------------
def test_a_ida_e_a_volta_de_um_dicionario(tmp_path):
    corpo = {"escala": 1, "exato": 0.1 + 0.2, "pequeno": 1.0e-300, "liga": True, "desliga": False, "palavra": "Gauss",
             "lista": [1, 2.5, "x"], "dentro": {"a": 1, "mais": {"b": -3}}, "vazio": {}, "nada": [],
             "regioes": ["entrada", {"type": "patch", "faces": ["(0 1 2 3)"]}]}
    arquivo = tmp_path / "system" / "teste"
    dicionario.escrever(arquivo, corpo)
    lido = dicionario.ler(arquivo)
    assert lido.pop("FoamFile") == {"version": 2.0, "format": "ascii", "class": "dictionary", "location": "system", "object": "teste"}
    assert lido.pop("liga") == "yes" and lido.pop("desliga") == "no"            # o formato não distingue: são palavras
    assert lido.pop("regioes") == ["entrada", {"type": "patch", "faces": [[0, 1, 2, 3]]}]
    assert lido == {c: v for c, v in corpo.items() if c not in ("liga", "desliga", "regioes")}
    assert b"\r" not in arquivo.read_bytes()
    with pytest.raises(TypeError):
        dicionario.texto({"a": None})


def test_o_que_o_leitor_entende_e_o_que_recusa():
    lido = dicionario.ler_texto('a 1; // comentário\n/* outro\n */ b "x y"; "c.*" (1 (2 3)) ; d uniform (0 0 1); n nan; m 1_000;')
    assert lido == {"a": 1, "b": "x y", "c.*": [1, [2, 3]], "d": ["uniform", [0, 0, 1]], "n": "nan", "m": "1_000"}
    for ruim in ("#include <x>;", "a $b;", "a 1", "a { b 1;", "a (1 2;", "} a 1;", "a );", '"aberta'):
        with pytest.raises(ErroFormato):
            dicionario.ler_texto(ruim)


@pytest.mark.parametrize("n", [0, 1, 1000])
def test_os_vetores_em_binario(tmp_path, n):
    valores = np.random.default_rng(1).normal(size=(n, 3)) * 10.0 ** np.random.default_rng(2).integers(-9, 9, size=(n, 1))
    arquivo = tmp_path / "points"
    dicionario.escrever_vetores(arquivo, valores, "vectorField", "constant/polyMesh")
    assert np.array_equal(dicionario.ler_vetores(arquivo), valores)              # ao bit
    bruto = arquivo.read_bytes()
    if n:
        arquivo.write_bytes(bruto[:-20])
        with pytest.raises((ErroFormato, ValueError)):
            dicionario.ler_vetores(arquivo)
    arquivo.write_bytes(bruto.replace(b"LSB;label=32", b"MSB;label=32"))
    with pytest.raises(ErroFormato):
        dicionario.ler_vetores(arquivo)
    arquivo.write_bytes(bruto.replace(b"LSB;label=32", b"LSB;label=64"))        # os índices de 64 bits não mudam os pontos
    assert np.array_equal(dicionario.ler_vetores(arquivo), valores)


def test_os_vetores_em_texto_e_o_contorno(tmp_path):
    cab = "FoamFile\n{{\n version 2.0;\n format ascii;\n class {};\n object {};\n}}\n// * * //\n\n"
    arquivo = tmp_path / "points"
    arquivo.write_text(cab.format("vectorField", "points") + "2\n(\n(0 1e-3 -2.5)\n(3 4 5)\n)\n\n// ***** //\n")
    assert dicionario.ler_vetores(arquivo).tolist() == [[0.0, 0.001, -2.5], [3.0, 4.0, 5.0]]
    arquivo.write_text(cab.format("vectorField", "points") + "3\n(\n(0 1e-3 -2.5)\n(3 4 5)\n)\n")
    with pytest.raises(ErroFormato):
        dicionario.ler_vetores(arquivo)
    arquivo.write_text("2\n(\n(0 1 2)\n(3 4 5)\n)\n")
    with pytest.raises(ErroFormato):
        dicionario.ler_vetores(arquivo)
    contorno = tmp_path / "boundary"
    contorno.write_text(cab.format("polyBoundaryMesh", "boundary")
                        + "2\n(\n entrada\n {\n type patch;\n nFaces 960;\n startFace 10;\n }\n"
                          " parede\n {\n type wall;\n inGroups 1(wall);\n nFaces 5;\n startFace 970;\n }\n)\n// * //\n")
    lido = dicionario.ler_contorno(contorno)
    assert {n: (p["type"], p["nFaces"], p["startFace"]) for n, p in lido.items()} == {"entrada": ("patch", 960, 10),
                                                                                      "parede": ("wall", 5, 970)}
    contorno.write_text(contorno.read_text().replace("\n2\n", "\n3\n"))
    with pytest.raises(ErroFormato):
        dicionario.ler_contorno(contorno)


# ---- o relatório -----------------------------------------------------------------------------------------------------------
# a saída do verificador da v2606 com a malha da prova (execucao/prova.py), do «Mesh stats» ao fim; as reprovadas são a mesma malha
# com um ponto fora do lugar, cisalhada e esticada
CABECA = """Mesh stats
    points:           2170
    faces:            5896
    internal faces:   5336
    cells:            1872
    faces per cell:   6
    boundary patches: 4
    point zones:      0

Overall number of cells of each type:
    hexahedra:     1872
    prisms:        0
    polyhedra:     0

Checking topology...
    Boundary definition OK.
    Number of regions: 1 (OK).

Checking patch topology for multiply connected surfaces...
    Patch               Faces    Points     Surface topology
    entrada             208      217      ok (non-closed singly connected)
    saida               208      217      ok (non-closed singly connected)
    parede              96       128      ok (non-closed singly connected)
    parede_alvo         48       64       ok (non-closed singly connected)
    ".*"                560      562      ok (closed singly connected)


Checking faceZone topology for multiply connected surfaces...
    No faceZones found.

Checking geometry...
    Max cell openness = 9.6414437862689207e-16 OK.
"""
BOA = CABECA + """    Max aspect ratio = 194.18193842750355 OK.
    Minimum face area = 3.5141332191787314e-06. Maximum face area = 0.00069574983844788378.  Face area magnitudes OK.
    Min volume = 1.0172915229988655e-07. Max volume = 3.2004871490334239e-06.  Total volume = 0.0022961005941905329.  Cell volumes OK.
    Mesh non-orthogonality Max: 10.613054439073911 average: 2.160969053315811
    Non-orthogonality check OK.
    Face pyramids OK.
    Max skewness = 1.1637333741827869 OK.
    Coupled point location match (average 0) OK.

Mesh OK.

End
"""
UM_PONTO_FORA = CABECA + """ ***High aspect ratio cells found, Max aspect ratio: 6.3054400058172584e+96, number of cells 4
  <<Writing 4 cells with high aspect ratio to set highAspectRatioCells
    Minimum face area = 3.5141332191787314e-06. Maximum face area = 0.001621874393519022.  Face area magnitudes OK.
 ***Zero or negative cell volume detected.  Minimum negative volume: -2.6391060530936972e-06, Number of negative volume cells: 4
  <<Writing 4 zero volume cells to set zeroVolumeCells
    Mesh non-orthogonality Max: 122.38457277291334 average: 5.5589321509142415
   *Number of severely non-orthogonal (> 70 degrees) faces: 8.
 ***Number of non-orthogonality errors: 9.
  <<Writing 17 non-orthogonal faces to set nonOrthoFaces
 ***Error in face pyramids: 16 faces are incorrectly oriented.
    Max skewness = 1.1637333741827869 OK.

Failed 4 mesh checks.

End
"""
PREVISTA = {"celulas": 1872, "pontos": 2170, "paredes": {"entrada": 208, "saida": 208, "parede": 96, "parede_alvo": 48},
            "volume": 0.0022961005941905329}


def test_o_relatorio_de_uma_malha_aprovada():
    q = qualidade.ler(BOA)
    assert q == Qualidade(True, 2170, 1872, 1872, PREVISTA["paredes"], 10.613054439073911, 2.160969053315811, 1.1637333741827869,
                          194.18193842750355, 1.0172915229988655e-07, 0.0022961005941905329, ())
    qualidade.conferir(q, **PREVISTA)
    assert Qualidade.de_dict(json.loads(json.dumps(q.para_dict()))) == q


def test_o_relatorio_de_uma_malha_reprovada():
    """Sem o volume, que ele não escreve; o motivo leva as frases dele."""
    q = qualidade.ler(UM_PONTO_FORA)
    assert not q.aprovada and q.volume_total is None and q.volume_minimo is None and len(q.reprovas) == 4
    assert q.aspecto == 6.3054400058172584e+96 and q.nao_ortogonal_maxima == 122.38457277291334
    with pytest.raises(ErroEntrada) as erro:
        qualidade.conferir(q, **PREVISTA)
    assert erro.value.chave == "erro.cfd.malha_reprovada"
    assert "Zero or negative cell volume detected" in erro.value.params["motivo"]
    assert Qualidade.de_dict(q.para_dict()) == q


@pytest.mark.parametrize("muda, chave", [
    ({"nao_ortogonal_maxima": 70.000001}, "malha_nao_ortogonal"), ({"aspecto": 1000.1}, "malha_aspecto"),
    ({"distorcao": 4.01}, "malha_distorcao"), ({"volume_total": PREVISTA["volume"] * (1.0 + 3e-9)}, "malha_volume"),
    ({"volume_total": math.nan}, "malha_volume"), ({"aspecto": math.nan}, "malha_aspecto"),
    ({"celulas": 1871}, "malha_outra"), ({"pontos": 2171}, "malha_outra"),
    ({"paredes": {**PREVISTA["paredes"], "parede": 48, "parede_alvo": 96}}, "malha_outra")])
def test_uma_malha_aprovada_por_ele_ainda_passa_pelos_limites(muda, chave):
    """O verificador escreve «Mesh OK.» com faces entre 70° e 90°: o programa recusa. Os limites são ≤."""
    q = qualidade.ler(BOA)
    with pytest.raises(ErroEntrada) as erro:
        qualidade.conferir(replace(q, **muda), **PREVISTA)
    assert erro.value.chave == "erro.cfd." + chave
    qualidade.conferir(replace(q, nao_ortogonal_maxima=70.0, aspecto=1000.0, distorcao=4.0,
                               volume_total=PREVISTA["volume"] * (1.0 + 5e-10)), **PREVISTA)


@pytest.mark.parametrize("ruim", [
    "", BOA.replace("Mesh OK.\n", ""), BOA + BOA, BOA.replace("    cells:            1872\n", ""),
    BOA.replace("Max skewness = 1.1637333741827869 OK.", ""), BOA.replace("  Total volume = 0.0022961005941905329. ", ""),
    BOA.replace("Checking patch topology", "Checking other topology")])
def test_um_relatorio_pela_metade_e_recusado(ruim):
    with pytest.raises(ErroRelatorio):
        qualidade.ler(ruim)


# ---- o registro da pasta ----------------------------------------------------------------------------------------------------
GRAVADA = MalhaGravada("ab" * 32, "v2606", "2026-12-22T12:00:00+00:00", qualidade.ler(BOA))


def test_o_registro_da_pasta(tmp_path):
    with pytest.raises(FileNotFoundError):
        caso_disco.ler_registro(tmp_path)
    caso_disco.escrever_registro(tmp_path, None)
    assert caso_disco.ler_registro(tmp_path) is None
    caso_disco.escrever_registro(tmp_path, GRAVADA)
    assert caso_disco.ler_registro(tmp_path) == GRAVADA


@pytest.mark.parametrize("estraga", [
    lambda b: "[]", lambda b: "{", lambda b: json.dumps({**b, "programa": "Outro"}), lambda b: json.dumps({**b, "formato": 2}),
    lambda b: json.dumps({**b, "malha": []}), lambda b: json.dumps({**b, "malha": {**b["malha"], "impressao": 3}}),
    lambda b: json.dumps({**b, "malha": {**b["malha"], "criada": "ontem"}}),
    lambda b: json.dumps({**b, "malha": {**b["malha"], "criada": "2026-12-22T12:00:00"}}),            # sem o fuso
    lambda b: json.dumps({**b, "malha": {**b["malha"], "qualidade": {}}}),
    lambda b: json.dumps({**b, "malha": {**b["malha"], "qualidade": {**b["malha"]["qualidade"], "aprovada": False}}}),
    lambda b: json.dumps(b).replace("194.18193842750355", "NaN")])
def test_um_registro_que_nao_e_o_do_programa(tmp_path, estraga):
    caso_disco.escrever_registro(tmp_path, GRAVADA)
    arquivo = tmp_path / caso_disco.REGISTRO
    arquivo.write_text(estraga(json.loads(arquivo.read_text("utf-8"))), "utf-8")
    with pytest.raises(ErroRegistro):
        caso_disco.ler_registro(tmp_path)


ESCOAMENTO = EscoamentoGravado("cd" * 32, "v2606", "2026-12-23T00:12:00+00:00", caso_disco.CONVERGIU, 400, (5.0e-4, 0.1, 100),
                               ((10.0, 0.03), (20.0, 0.001)), NUMEROS)


def test_uma_queda_no_meio_da_gravacao_nao_estraga_o_registro(tmp_path, monkeypatch):
    """O registro novo se escreve ao lado do que vale, que só sai quando ele está inteiro: sem isso a pasta deixaria de ser do programa."""
    caso_disco.escrever_registro(tmp_path, GRAVADA)

    def pela_metade(self, corpo):
        with self.open("wb") as saida:
            saida.write(corpo[:10])
        raise OSError("o disco encheu")
    with monkeypatch.context() as m:
        m.setattr(Path, "write_bytes", pela_metade)
        with pytest.raises(OSError):
            caso_disco.escrever_registro(tmp_path, None)
    assert caso_disco.ler_registro(tmp_path) == GRAVADA
    caso_disco.escrever_registro(tmp_path, None)                 # e a gravação seguinte passa por cima do que sobrou
    assert caso_disco.ler_registro(tmp_path) is None and [p.name for p in tmp_path.iterdir()] == ["caso.json"]


def test_o_registro_do_escoamento(tmp_path):
    caso_disco.escrever_registro(tmp_path, GRAVADA)
    assert caso_disco.ler_escoamento(tmp_path) is None
    interrompido = replace(ESCOAMENTO, fim=INTERROMPIDO, iteracao=0, numeros=None, tentativas=())
    for gravado in (*(replace(ESCOAMENTO, fim=fim) for fim in FINS if fim != INTERROMPIDO), interrompido):
        caso_disco.escrever_registro(tmp_path, GRAVADA, gravado)
        assert caso_disco.ler_escoamento(tmp_path) == gravado and caso_disco.ler_registro(tmp_path) == GRAVADA
    # o registro de antes do escoamento existir: uma pasta com a malha, e só
    arquivo = tmp_path / caso_disco.REGISTRO
    bruto = json.loads(arquivo.read_text("utf-8"))
    del bruto["escoamento"]
    arquivo.write_text(json.dumps(bruto), "utf-8")
    assert caso_disco.ler_escoamento(tmp_path) is None and caso_disco.ler_registro(tmp_path) == GRAVADA


@pytest.mark.parametrize("muda", [
    {"fim": "acabou"}, {"fim": INTERROMPIDO}, {"numeros": None}, {"numeros": {}}, {"iteracao": 1.5}, {"iteracao": True}, {"impressao": 3},
    {"criada": "ontem"}, {"criada": "2026-12-23T00:12:00"}, {"criterios": [1.0, 2.0]}, {"criterios": None}, {"criterios": [1.0, 2.0, 3.5]},
    {"tentativas": [1.0]}, {"tentativas": None}, {"solver": None}, None])
def test_um_escoamento_que_nao_se_le(tmp_path, muda):
    """O registro do escoamento estraga, e o da malha continua valendo; None: falta uma chave."""
    caso_disco.escrever_registro(tmp_path, GRAVADA, ESCOAMENTO)
    arquivo = tmp_path / caso_disco.REGISTRO
    bruto = json.loads(arquivo.read_text("utf-8"))
    if muda is None:
        del bruto["escoamento"]["criterios"]
    else:
        bruto["escoamento"].update(muda)
    arquivo.write_text(json.dumps(bruto), "utf-8")
    with pytest.raises(ErroRegistro):
        caso_disco.ler_escoamento(tmp_path)
    assert caso_disco.ler_registro(tmp_path) == GRAVADA


def test_o_aviso_de_que_nao_assentou():
    """Numa conta que chegou ao fim das iterações, a pressão ou a tensão ainda variam mais que o limite com que ela foi julgada (0.1 %)."""
    limpo = replace(NUMEROS, refluxo=0.0, atrito=0.020, densidade=None)

    def avisos(fim, pressao, tensao, **mudancas):
        numeros = replace(limpo, variacoes={P_ENTRADA: pressao, TENSAO: tensao, VAZAO: 0.5}, **mudancas)
        return replace(ESCOAMENTO, fim=fim, numeros=numeros).avisos()

    for pressao, tensao in ((0.0011, 0.0), (0.0, 0.0011), (0.08, 0.02)):
        aviso, = avisos(caso_disco.ESGOTOU, pressao, tensao)
        assert aviso.chave == "aviso.cfd.nao_assentou"
        assert aviso.params == {"janela": 100, "pressao": 100.0 * pressao, "tensao": 100.0 * tensao}
    assert avisos(caso_disco.ESGOTOU, 0.001, 0.001) == [], "só os resíduos faltaram: a situação já diz que não convergiu"
    # parado pelo usuário no meio do caminho, ainda andar é o esperado; e, convergido, ele não anda
    assert avisos(caso_disco.PAROU, 0.08, 0.02) == [] and avisos(caso_disco.CONVERGIU, 0.0005, 0.0005) == []
    assert [a.chave for a in avisos(caso_disco.ESGOTOU, 0.08, 0.02, refluxo=0.03)] == ["aviso.cfd.nao_assentou", "aviso.cfd.refluxo"]
    assert replace(ESCOAMENTO, fim=INTERROMPIDO, numeros=None).avisos() == []


def test_o_que_o_permanente_diz_da_erosao():
    """Num escoamento no tempo, o permanente é só a partida: que ele não assentou, o refluxo e a pressão dele não são os da erosão. Os da malha, do atrito
    e da densidade ficam, porque o outro não os mede de novo."""
    def chaves(tempo, **mudancas):
        numeros = replace(NUMEROS, variacoes={P_ENTRADA: 0.08, TENSAO: 0.02, VAZAO: 0.5}, refluxo=0.03, **mudancas)
        e = replace(ESCOAMENTO, fim=caso_disco.ESGOTOU, numeros=numeros)
        return [a.chave.removeprefix("aviso.cfd.") for a in conferencia_erosao.do_permanente(e, tempo)]

    no_tempo = object()             # só se pergunta se há um
    com_densidade = {"atrito": 0.03, "densidade": 0.2}
    assert chaves(None, **com_densidade) == ["nao_assentou", "refluxo", "atrito", "densidade"]
    assert chaves(no_tempo, **com_densidade) == ["atrito", "densidade"]
    com_mach = {"atrito": 0.020, "densidade": None, "mach": 1.2, "desvio_p": 0.5}
    assert chaves(None, **com_mach) == ["nao_assentou", "refluxo", "transonico", "pressao_da_entrada"]
    assert chaves(no_tempo, **com_mach) == ["transonico"]


def test_os_dicionarios_do_caso(tmp_path):
    """Todos se leem de volta; o do gerador de blocos não tem o nome que ele procura sozinho."""
    malha = caso("te").malha
    caso_disco.escrever_sistema(tmp_path, malha)
    nomes = {p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*") if p.is_file()}
    assert nomes == {"system/controlDict", "system/fvSchemes", "system/fvSolution", "system/referenceBlocks"}
    assert dicionario.ler(tmp_path / "system/controlDict")["writePrecision"] == 17
    blocos = dicionario.ler(tmp_path / caso_disco.REFERENCIA)
    assert blocos["scale"] == 1 and blocos["edges"] == [] and len(blocos["boundary"]) == 8


def test_por_os_pontos_no_lugar(tmp_path):
    malha = caso("curva").malha
    pontos, celulas, _regioes = malha_util.montar(malha_util.reler(referencia.dicionario_blocos(malha)))
    arquivo = tmp_path / caso_disco.PONTOS
    arquivo.parent.mkdir(parents=True)
    dicionario.escrever_vetores(arquivo, pontos, "vectorField", "constant/polyMesh")
    caso_disco.por_os_pontos(tmp_path, malha)
    finais = dicionario.ler_vetores(arquivo)
    assert {tuple(p) for p in finais.tolist()} == {tuple(p) for p in malha.pontos().tolist()}
    m = malha_util.medir(finais, celulas)                  # as células do gerador, com os pontos no lugar deles
    assert m["volumes"].min() > 0.0 and math.isclose(math.fsum(m["volumes"]), malha.volume(), rel_tol=1e-11)
