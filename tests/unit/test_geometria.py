"""A geometria dos desenhos (core/geometria/): as coordenadas refeitas À MÃO — o ponto de impacto da curva na parede
externa com a tangente a α (Eq. 4.28), o cone da redução com a parede a α (Figura 4-3), o flanco da solda e a face
da sonda a α, os círculos da galeria de choke (Tabela 4-5) — e as cotas levando os valores exatos das entradas."""
from __future__ import annotations

import math

import pytest

from core.dnv.avisos import ErroEntrada
from core.dnv.caso import COMPONENTES, Caso
from core.geometria.desenho_componente import desenhar
from core.geometria.primitivas import Arco, Circulo, Cota, CotaAngulo, Linha, Marca

TOL = 1e-12


def _pecas(desenho, tipo, estilo=None):
    return [p for p in desenho.pecas if isinstance(p, tipo) and (estilo is None or getattr(p, "estilo", None) == estilo)]


def _legenda(desenho) -> dict[str, float]:
    return {item.chave: item.valor for item in desenho.legenda}


@pytest.mark.parametrize("r", [0.3, 0.6, 1.0, 1.5, 5.0, 50.0])
def test_curva_ponto_de_impacto_a_mao(r):
    d = 0.1
    des = desenhar(Caso(componente="curva", d=d, r=r))
    alfa = math.atan(1.0 / math.sqrt(2.0 * r))                # Eq. 4.28 à mão
    r_e = r * d + d / 2.0
    (marca,) = _pecas(des, Marca)
    px, py = marca.ponto
    assert abs(math.hypot(px, py) - r_e) / r_e < TOL               # P está na parede externa
    assert abs(math.atan2(px, -py) - alfa) < TOL                   # no ângulo central α
    (trajetoria,) = _pecas(des, Linha, "trajetoria")
    assert trajetoria.a[1] == trajetoria.b[1] == py and trajetoria.b == marca.ponto   # reta horizontal até P
    assert py <= -(r * d - d / 2.0) + 1e-15                        # parte de dentro do furo da entrada
    (tangente,) = _pecas(des, Linha, "tangente")
    angulo_tangente = math.atan2(tangente.b[1] - tangente.a[1], tangente.b[0] - tangente.a[0])
    assert abs(angulo_tangente - alfa) < TOL                       # a tangente em P faz α com a entrada
    (cota_alfa,) = _pecas(des, CotaAngulo)
    assert abs(cota_alfa.valor - math.degrees(alfa)) < TOL * 90
    assert abs((cota_alfa.fim - cota_alfa.inicio) - alfa) < TOL
    raios = sorted(a.raio for a in _pecas(des, Arco, "parede"))
    assert raios[-1] == r_e and (len(raios) == 2) == (r * d - d / 2.0 > 0.0)
    assert ("des.nota.raio_interno" in des.notas) == (r <= 0.5)
    leg = _legenda(des)
    assert leg["des.leg.d"] == d and leg["des.leg.r"] == r and leg["des.leg.r_c"] == r * d
    print(f"R = {r}: P = {marca.ponto}, α = {math.degrees(alfa)!r}°")


def test_flexivel_e_a_curva_com_r_mbr_sobre_d():
    des = desenhar(Caso(componente="flexivel", d=0.2, mbr=3.0, gf_carcaca=2.5))
    r = 3.0 / 0.2
    leg = _legenda(des)
    assert leg["des.leg.r"] == r and leg["des.leg.mbr"] == 3.0 and leg["des.leg.gf_carcaca"] == 2.5
    assert abs(leg["des.leg.alfa"] - math.degrees(math.atan(1.0 / math.sqrt(2.0 * r)))) < TOL * 90
    assert _pecas(des, Arco, "carcaca") and not _pecas(des, Arco, "parede")


@pytest.mark.parametrize("alfa", [10.0, 30.0, 45.0, 80.0])
def test_reducao_cone_a_mao(alfa):
    d1, d2 = 0.2, 0.08
    des = desenhar(Caso(componente="reducao", d=d1, d2=d2, alfa_reducao=alfa))
    l_c = (d1 - d2) / (2.0 * math.tan(alfa * math.pi / 180.0))
    cone = _pecas(des, Linha, "erosao")
    assert len(cone) == 2
    for linha in cone:
        dx, dy = linha.b[0] - linha.a[0], linha.b[1] - linha.a[1]
        assert abs(dx - l_c) / l_c < TOL
        assert abs(abs(math.atan2(dy, dx)) - math.radians(alfa)) < TOL    # a parede a α do eixo
        assert {abs(linha.a[1]), abs(linha.b[1])} == {d1 / 2.0, d2 / 2.0}
    assert abs(_legenda(des)["des.leg.l_cone"] - l_c) / l_c < TOL
    assert {c.valor for c in _pecas(des, Cota)} == {d1, d2}


@pytest.mark.parametrize("alfa,esperado", [(None, 60.0), (35.0, 35.0)])
def test_solda_face_flanco_a_alfa(alfa, esperado):
    des = desenhar(Caso(componente="solda_face", alfa_solda=alfa, h_solda=0.003))
    (flanco,) = _pecas(des, Linha, "erosao")
    angulo = math.degrees(math.atan2(flanco.b[1] - flanco.a[1], flanco.b[0] - flanco.a[0]))
    assert abs(angulo - esperado) < TOL * 90
    assert abs((flanco.b[1] - flanco.a[1]) - 0.003) < TOL
    assert ("des.nota.alfa_padrao" in des.notas) == (alfa is None)


def test_solda_jusante_cota_h():
    des = desenhar(Caso(componente="solda_jusante", h_solda=0.004))
    cotas = {c.chave: c for c in _pecas(des, Cota)}
    h = cotas["des.cota.h"]
    assert h.valor == 0.004 and abs((h.b[1] - h.a[1]) - 0.004) < TOL
    sem_cordao = desenhar(Caso(componente="solda_jusante", h_solda=0.0))
    assert "des.cota.h" not in {c.chave for c in _pecas(sem_cordao, Cota)}


def test_sonda_face_a_alfa():
    des = desenhar(Caso(componente="sonda", alfa_sonda=40.0, f_conservador=True))
    (face,) = _pecas(des, Linha, "erosao")
    assert abs(math.degrees(math.atan2(face.b[1] - face.a[1], face.b[0] - face.a[0])) - 40.0) < TOL * 90
    assert "des.nota.f_conservador" in des.notas


def test_choke_circulos_e_area_a_mao():
    des = desenhar(Caso(componente="choke_galeria", d=0.1, r_galeria=0.12, folga=0.03, h_galeria=0.08))
    raios = {c.estilo: c.raio for c in _pecas(des, Circulo)}
    assert raios == {"componente": 0.12, "erosao": 0.12 + 0.03}
    leg = _legenda(des)
    assert leg["des.leg.a_g"] == 2.0 * 0.08 * 0.03 and leg["des.leg.r_diametros"] == 0.12 / 0.03
    assert desenhar(Caso(componente="choke_galeria", d=1.0, r_galeria=0.1, folga=0.02)).notas == [
        "des.nota.entrada_maior", "des.nota.vista_cima"]


@pytest.mark.parametrize("componente", COMPONENTES)
def test_todo_componente_desenha_e_cota_entradas(componente):
    caso = Caso(componente=componente)
    des = desenhar(caso)
    assert des.componente == componente and des.pecas and des.legenda
    entradas = {caso.d, caso.d2, caso.r * caso.d, caso.h_solda, caso.r_galeria, caso.folga,
                caso.mbr / caso.d * caso.d}
    for cota in _pecas(des, Cota):
        assert cota.valor in entradas, (componente, cota)
        assert abs(math.hypot(cota.b[0] - cota.a[0], cota.b[1] - cota.a[1]) - cota.valor) <= TOL * cota.valor, cota


@pytest.mark.parametrize("bruto", [dict(componente="reducao", d=0.1, d2=0.1), dict(d=0.0), dict(r=0.0),
                                   dict(componente="sonda", alfa_sonda=0.0),
                                   dict(componente="sonda", alfa_sonda=95.0),
                                   dict(componente="solda_jusante", h_solda=-0.001)])
def test_entradas_impossiveis_recusadas(bruto):
    with pytest.raises(ErroEntrada):
        desenhar(Caso(**bruto))
