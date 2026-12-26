"""O arnês da IMAGEM da vista 3D: monta a aba Model na plataforma NATIVA do sistema, com o OpenGL de verdade, e grava a
imagem da vista de cada cena com o que ela tem de mostrar. Roda num processo FILHO (a suíte roda no «offscreen», que não
cria contexto OpenGL); a régua tests/unit/test_imagem_3d.py lê os PNG e confere os pixels.

Uso: python tests/imagem_3d.py <pasta de saída>
Saída: <cena>.png (a exportação do programa, VistaModelo.exportar) e cenas.json — por cena, o tamanho da vista, a câmera
e, em coordenadas do mundo, a linha de centro, as marcas e os textos com as cores que foram ao OpenGL. A projeção dos
pontos é conta da régua, não daqui.

No Windows a plataforma é «windows», com a placa de vídeo (ou o OpenGL por software que vem com o Qt); no Linux, um X
virtual (Xvfb), que a régua abre. A janela aparece por um instante, sem tomar o foco.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
LARGURA, ALTURA = 1100, 900   # o tamanho da aba Model (a vista 3D fica com a sobra da legenda e das notas)

BASE_ROTA = {"componente": "tubo_reto", "d": 0.5, "d2": 0.3, "v_ls": 3.0, "v_gs": 8.0, "carga_areia": 2.0,
             "h_solda": 0.003, "alfa_sonda": 30.0}
ROTA = {"linha": "producao", "nos": [
    {"x": 0.0, "y": 0.0, "z": 0.0, "componente": "sonda", "r": None},
    {"x": 12.5, "y": 0.0, "z": 0.0, "componente": "curva", "r": 1.5},
    {"x": 12.5, "y": 0.0, "z": -7.25, "componente": "te_cego", "r": None},
    {"x": 12.5, "y": 6.0, "z": -7.25, "componente": "", "r": None}]}
BASE_RISER = {"componente": "flexivel", "d": 0.15, "mbr": 3.0, "v_ls": 3.0, "v_gs": 8.0, "carga_areia": 2.0,
              "t_fita_mm": 1.0}
RISER = {"fonte": "catenaria", "pontos": [], "h": 120.0, "theta": 12.0, "passo": 5.0, "r_do_perfil": True,
         "camadas": [{"tipo": "carcaca", "espessura_mm": 7.0}, {"tipo": "capa_externa", "espessura_mm": 10.0}]}
CAMADAS = [{"tipo": "carcaca", "espessura_mm": 7.0}, {"tipo": "barreira_pressao", "espessura_mm": 8.0}, {"tipo": "armadura_pressao", "espessura_mm": 6.0},
           {"tipo": "armadura_tracao", "espessura_mm": 5.0}, {"tipo": "armadura_tracao", "espessura_mm": 5.0},
           {"tipo": "capa_externa", "espessura_mm": 10.0}]
CHOKE = {"p1_bara": 100.0, "p2_bara": 40.0, "rho1_m": 300.0, "rho2_m": 200.0, "carga": 0.05, "unidade": "g_s"}


def _mostrar(vista, cena: str) -> None:
    from core.dnv import choke_abertura
    from core.dnv import riser as riser_dnv
    from core.dnv import rota as rota_dnv
    from core.dnv.caso import Caso
    from core.geometria import riser as riser_geo
    from core.geometria import rota as rota_geo

    if cena == "rota":
        base = Caso.de_dict(BASE_ROTA)
        rota = rota_geo.validar(ROTA)
        vista.mostrar_rota(rota, rota_dnv.calcular(rota, base), {}, None, base)
    elif cena in ("riser", "camadas"):
        base = Caso.de_dict(BASE_RISER)
        entradas = riser_geo.validar(RISER if cena == "riser" else {**RISER, "camadas": CAMADAS})
        vista.mostrar_riser(entradas, riser_dnv.calcular(entradas, base), base)
    else:
        vista.mostrar_choke(CHOKE, choke_abertura.calcular(**CHOKE))


def _campo(logaritmica: bool, suave: bool, sem_valor: int = 0):
    """Um cilindro deitado, de poucas faces compridas, com um valor que só muda ao longo dele: sem alisar ficavam seis cores, e o que a placa interpola
    entre os nós é o que a régua confere. Linear: de 100 a 200; logarítmico: de 1 a 1000. `sem_valor`: quantos dos seis pedaços, no fim, não têm nenhum."""
    import numpy as np

    from core.geometria import grade3d
    from core.geometria.cena3d import Cena3D, Escala3D
    from core.geometria.faixa import FaixaPedida

    z = np.linspace(0.0, 2.4, 7)
    w = 2.0 * np.pi * np.arange(48) / 48
    aneis = np.stack([np.broadcast_to(z[:, None], (7, 48)), 0.5 * np.broadcast_to(np.cos(w), (7, 48)), 0.5 * np.broadcast_to(np.sin(w), (7, 48))], axis=-1)
    meios = np.repeat((z[:-1] + z[1:]) / 2.0, 48) / 2.4
    valores = 10.0 ** (3.0 * meios) if logaritmica else 100.0 + 100.0 * meios
    valores[len(valores) - 48 * sem_valor:] = np.nan
    grades, tem = grade3d.com_e_sem_valor(grade3d.sem_linhas(grade3d.tubo(aneis, None)), valores), np.isfinite(valores)
    faixa = FaixaPedida(logaritmica=logaritmica).em(valores[tem])
    escala = Escala3D(faixa, "des.leg.cfd.pressao", "Pa", (float(valores[tem].min()), float(valores[tem].max())))
    return Cena3D("cfd_campo", 1.0, grades=grades, escala=escala, superficie=grade3d.suavizar(grades) if suave else None, frente=(0.0, 0.0, 1.0))


def gravar(pasta: Path) -> None:
    from PyQt6.QtCore import Qt
    from PyQt6.QtWidgets import QApplication

    app = QApplication([])
    from core.geometria import camera3d
    from gui.desenhos.vista_modelo import VistaModelo
    from gui.vista3d.vista3d import gl_disponivel
    from idiomas import Tradutor

    if not gl_disponivel():
        raise RuntimeError(f"a plataforma {app.platformName()!r} não cria contexto OpenGL")
    saida: dict[str, object] = {"plataforma": app.platformName(), "cenas": {}}
    vista = VistaModelo(Tradutor("en", 3))
    vista.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
    vista.resize(LARGURA, ALTURA)
    for nome in ("rota", "riser", "choke", "rota_virada"):
        tipo = nome.partition("_")[0]
        vista.escolhas[tipo] = "vista3d"
        _mostrar(vista, tipo)
        vista.show()
        if nome == "rota_virada":              # de cabeça para baixo, de lado e sem perspectiva: o que um azimute e uma elevação não dão
            navegador = vista.vista3d.navegador
            virada = camera3d.produto(camera3d.em_volta((0.3, 0.2, 1.0), 2.0), camera3d.rotacao_dos_angulos(-50.0, 30.0))
            navegador.definir(camera3d.Camera(navegador.camera.centro, navegador.camera.distancia, virada))
            vista.vista3d.comandos.ortografica.trigger()
            vista.vista3d.enquadrar(animar=False)
        for _ in range(5):
            app.processEvents()
        gl, dados = vista.vista3d.gl, vista.vista3d.dados
        vista.exportar(pasta / f"{nome}.png")
        camera = vista.vista3d.navegador.camera
        saida["cenas"][nome] = {
            "largura": gl.width(), "altura": gl.height(),
            "centro": camera.centro, "distancia": camera.distancia, "rotacao": camera.rotacao, "fov": gl.opts["fov"],
            "ortografica": vista.vista3d.navegador.ortografica,
            "linhas": dados.linhas.tolist(), "cores_linhas": dados.cores_linhas.tolist(),
            "marcas": dados.marcas.tolist(), "cores_marcas": dados.cores_marcas.tolist(),
            "textos": [[list(ponto), texto] for ponto, texto in dados.textos],
            "caixas": [[item.text, item.caixa] for item in gl.items if hasattr(item, "vizinhos")],
            "vertices": dados.vertices.tolist(), "cores_vertices": dados.cores_vertices.tolist(),
        }
    # a rota de cada vista padrão, em que um eixo se vê de ponta e dois textos vão para o mesmo ponto: as caixas em que saíram
    vista.escolhas["rota"] = "vista3d"
    _mostrar(vista, "rota")
    saida["textos_por_vista"] = {}
    for padrao in camera3d.VISTAS:
        camera = vista.vista3d.navegador.camera
        vista.vista3d.navegador.definir(camera3d.Camera(camera.centro, camera.distancia, camera3d.rotacao_da_vista(padrao)))
        vista.vista3d.enquadrar(animar=False)
        for _ in range(3):
            app.processEvents()
        saida["textos_por_vista"][padrao] = [[item.text, item.caixa] for item in vista.vista3d.gl.items if hasattr(item, "vizinhos")]
    vista.escolhas["riser"] = "camadas3d"
    _mostrar(vista, "camadas")
    for _ in range(5):
        app.processEvents()
    gl, dados, camera = vista.vista3d.gl, vista.vista3d.dados, vista.vista3d.navegador.camera
    vista.vista3d.exportar(pasta / "camadas.png")
    saida["cenas"]["camadas"] = {
        "largura": gl.width(), "altura": gl.height(), "centro": camera.centro, "distancia": camera.distancia, "rotacao": camera.rotacao,
        "fov": gl.opts["fov"], "ortografica": vista.vista3d.navegador.ortografica,
        "textos": [[list(ponto), texto] for ponto, texto in dados.textos],
        "vertices": [p for grade in vista.cena3d.grades for p in grade.vertices.tolist()]}
    from core.geometria.exibicao import Exibicao
    from gui.desenhos import cores_campo

    for nome, logaritmica, suave, sem_valor in (("campo_linear", False, True, 0), ("campo_log", True, True, 0), ("campo_por_face", False, False, 0),
                                                ("campo_em_parte", False, True, 2)):
        exibicao, cena = Exibicao(suave=suave), _campo(logaritmica, suave, sem_valor)
        vista._mostrar_3d(cena, exibicao)
        for _ in range(5):
            app.processEvents()
        gl, camera = vista.vista3d.gl, vista.vista3d.navegador.camera
        vista.vista3d.exportar(pasta / f"{nome}.png")
        saida["cenas"][nome] = {
            "largura": gl.width(), "altura": gl.height(), "centro": camera.centro, "distancia": camera.distancia, "rotacao": camera.rotacao,
            "fov": gl.opts["fov"], "ortografica": vista.vista3d.navegador.ortografica, "faixa": [cena.escala.faixa.minimo, cena.escala.faixa.maximo],
            "tabela": cores_campo.de(exibicao).tabela.tolist()}
    (pasta / "cenas.json").write_text(json.dumps(saida), encoding="utf-8")
    print(f"plataforma {app.platformName()} · {len(saida['cenas'])} cenas", flush=True)
    os._exit(0)   # sem fechar a janela: o encerramento do Qt com o OpenGL não interessa aqui


if __name__ == "__main__":
    sys.path.insert(0, str(RAIZ))
    gravar(Path(sys.argv[1]))
