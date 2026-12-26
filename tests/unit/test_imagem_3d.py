"""A IMAGEM da vista 3D, com o OpenGL de verdade (o débito REGUA-IMAGEM-3D, BUGS.md §31).

As outras réguas do 3D rodam no «offscreen», que não cria contexto OpenGL, e conferem os dados que iriam a ele. Esta
abre a aba Model na plataforma nativa num processo à parte (tests/imagem_3d.py), grava o PNG que o programa exporta e
confere os PIXELS, com a projeção refeita aqui à mão (a câmera em perspectiva, sem as matrizes do pyqtgraph):
  - a linha de centro de cada trecho está no lugar projetado, na cor do seu item (a escala da perda);
  - cada marca de componente, idem;
  - cada texto tem tinta escura no lugar dele, ao lado do ponto;
  - as malhas aparecem na cor de cada item, escurecida só pela luz (a fração LUZ_AMBIENTE a 1 da cor);
  - o desenho inteiro cabe na imagem, com branco em volta, e está no centro dela;
  - o controle: a mesma conferência, com as cores trocadas de item ou com o desenho espelhado, NÃO passa.

No Linux a régua abre um X virtual próprio (Xvfb) com o OpenGL por software; sem o Xvfb instalado ela FALHA e diz o que
instalar (docs/ARQUITETURA.md): uma régua pulada não prova nada."""
from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import pytest

from gui.vista3d.vista3d import COR_GRADE, DESLOCAMENTO_TEXTO, LUZ_AMBIENTE, TAMANHO_MARCA
from tests.harness_janelas import VARIAVEL_FONTES

pytestmark = pytest.mark.xdist_group("imagem_3d")   # um processo filho só para o arquivo inteiro
RAIZ = Path(__file__).resolve().parents[2]
CENAS = ("rota", "riser", "choke", "rota_virada")
DOS_CAMPOS = ("campo_linear", "campo_log", "campo_por_face")
EM_PARTE = "campo_em_parte"
DAS_VISTAS_PADRAO = "textos_por_vista"      # não é uma cena: os textos da rota de cada vista padrão
PASSO_COR = 10          # a diferença de cor aceita [0–255 por canal]: a borda suavizada da linha e o arredondamento
RAIO_PX = 2             # a cor da linha é procurada a até 2 px do ponto projetado (a linha tem 3 px)
SEGMENTO_MINIMO = 2.0   # o comprimento na tela de um segmento da linha para a cor dele se conferir [px]


@contextmanager
def _ambiente_nativo() -> Iterator[dict[str, str]]:
    """As variáveis do processo filho: a plataforma nativa. No Linux, um X virtual próprio, fechado no fim."""
    ambiente = {k: v for k, v in os.environ.items() if k not in ("QT_QPA_PLATFORM", VARIAVEL_FONTES)}
    if not sys.platform.startswith("linux"):
        yield ambiente
        return
    xvfb = shutil.which("Xvfb")
    assert xvfb, "a régua da imagem 3D precisa de uma tela com OpenGL: instale o Xvfb (apt install xvfb libgl1-mesa-dri)"
    leitura, escrita = os.pipe()
    processo = subprocess.Popen([xvfb, "-displayfd", str(escrita), "-screen", "0", "1600x1200x24", "-nolisten", "tcp"],
                                pass_fds=(escrita,), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.close(escrita)
    try:
        with os.fdopen(leitura) as fonte:
            numero = fonte.readline().strip()   # o Xvfb escreve o número da tela quando está pronto
        assert numero, "o Xvfb não abriu"
        yield {**ambiente, "DISPLAY": f":{numero}", "QT_QPA_PLATFORM": "xcb", "LIBGL_ALWAYS_SOFTWARE": "1"}
    finally:
        processo.terminate()
        processo.wait(timeout=30)


@pytest.fixture(scope="module")
def imagens(tmp_path_factory) -> dict[str, dict]:
    """Por cena: o que o arnês gravou, com a imagem em array (altura, largura, 3)."""
    from PyQt6.QtGui import QImage

    pasta = tmp_path_factory.mktemp("imagem_3d")
    with _ambiente_nativo() as ambiente:
        feito = subprocess.run([sys.executable, str(RAIZ / "tests" / "imagem_3d.py"), str(pasta)], cwd=RAIZ,
                               env=ambiente, capture_output=True, text=True, timeout=300)
    print(feito.stdout.strip())
    assert feito.returncode == 0, (feito.returncode, feito.stdout, feito.stderr)
    lido = json.loads((pasta / "cenas.json").read_text(encoding="utf-8"))
    dados = lido["cenas"]
    dados[DAS_VISTAS_PADRAO] = lido["textos_por_vista"]
    for nome, cena in lido["cenas"].items():
        if nome == DAS_VISTAS_PADRAO:
            continue
        imagem = QImage(str(pasta / f"{nome}.png")).convertToFormat(QImage.Format.Format_RGB888)
        assert not imagem.isNull(), nome
        bruto = np.frombuffer(imagem.constBits().asstring(imagem.sizeInBytes()), dtype=np.uint8)
        cena["pixels"] = bruto.reshape(imagem.height(), imagem.bytesPerLine())[:, :3 * imagem.width()].reshape(
            imagem.height(), imagem.width(), 3).astype(int)
        cena["escala"] = imagem.width() / cena["largura"]   # os pixels da imagem por pixel lógico da vista
    return dados


def _projetar(cena: dict, pontos: list[list[float]]) -> np.ndarray:
    """Os pontos do mundo → (x, y) em pixels lógicos da vista, y para baixo. A câmera à distância d do centro, girada do
    quatérnio (w, u): cada eixo dela no mundo é o da tela girado ao contrário, v' = v − 2w(u × v) + 2u × (u × v); o fov é o
    horizontal: x = (p·direita)/(prof·tan(fov/2)), y com a mesma escala em pixels; sem perspectiva, prof = d em todo lugar."""
    w, u = cena["rotacao"][0], np.array(cena["rotacao"][1:])

    def no_mundo(eixo: list[float]) -> np.ndarray:
        t = np.cross(u, eixo)
        return np.array(eixo) - 2.0 * w * t + 2.0 * np.cross(u, t)

    direita, cima, para_o_olho = (no_mundo(eixo) for eixo in ([1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]))
    relativo = np.array(pontos, dtype=float).reshape(-1, 3) - np.array(cena["centro"])
    profundidade = np.full(len(relativo), cena["distancia"]) if cena["ortografica"] else cena["distancia"] - relativo @ para_o_olho
    foco = cena["largura"] / 2.0 / math.tan(math.radians(cena["fov"]) / 2.0)   # em pixels
    x = cena["largura"] / 2.0 + foco * (relativo @ direita) / profundidade
    y = cena["altura"] / 2.0 - foco * (relativo @ cima) / profundidade
    return np.stack([x, y], axis=1)


def _tem_cor(cena: dict, ponto: np.ndarray, cor: list[float], raio: float = RAIO_PX) -> bool:
    """Se há um pixel da cor a até `raio` px lógicos do ponto."""
    s, px = cena["escala"], cena["pixels"]
    x, y = ponto * s
    folga = max(1, math.ceil(raio * s))
    recorte = px[max(0, int(y) - folga):int(y) + folga + 1, max(0, int(x) - folga):int(x) + folga + 1]
    alvo = np.array(cor[:3]) * 255.0
    return bool(recorte.size) and bool((np.abs(recorte - alvo).max(axis=2) <= PASSO_COR).any())


def _segmentos(cena: dict) -> tuple[np.ndarray, list[float], list[list[float]]]:
    """Os segmentos da linha de centro: o meio de cada um, projetado, o comprimento na tela [px] e a cor dele."""
    pontas = _projetar(cena, cena["linhas"]).reshape(-1, 2, 2)
    meios = _projetar(cena, np.array(cena["linhas"]).reshape(-1, 2, 3).mean(axis=1))
    return meios, [math.dist(a, b) for a, b in pontas], cena["cores_linhas"][::2]


@pytest.mark.parametrize("nome", CENAS)
def test_linha_de_centro_e_marcas_na_cor_do_item(imagens, nome):
    cena = imagens[nome]
    meios, comprimentos, cores = _segmentos(cena)
    marcas = _projetar(cena, cena["marcas"])
    # fora da conferência: os segmentos debaixo de uma marca (ela os cobre) e os com menos de SEGMENTO_MINIMO px (os do
    # arco de uma curva vista de longe): a suavização os mistura com o tubo; a cor do arco se confere na malha
    livres = [i for i, m in enumerate(meios) if comprimentos[i] >= SEGMENTO_MINIMO
              and all(math.dist(m, p) > TAMANHO_MARCA for p in marcas)]
    certos = [i for i in livres if _tem_cor(cena, meios[i], cores[i])]
    print(f"{nome}: {len(certos)} de {len(livres)} trechos da linha na cor do item ({len(meios)} ao todo)")
    assert len(livres) >= 3 and certos == livres
    assert all(_tem_cor(cena, p, c) for p, c in zip(marcas, cena["cores_marcas"]))
    # o controle: a cor de OUTRO item no lugar da certa não passa; o desenho espelhado também não
    distintas = [c for c in {tuple(c) for c in cores}]
    if len(distintas) > 1:
        trocadas = [next(d for d in distintas if max(abs(x - y) for x, y in zip(d, cores[i])) > 0.2) for i in livres]
        assert not all(_tem_cor(cena, meios[i], c) for i, c in zip(livres, trocadas))
    espelho = [np.array([cena["largura"] - meios[i][0], meios[i][1]]) for i in livres]
    assert not all(_tem_cor(cena, p, cores[i]) for p, i in zip(espelho, livres))


@pytest.mark.parametrize("nome", ("rota", "choke", "rota_virada"))
def test_malhas_na_cor_do_item(imagens, nome):
    """Para cada cor das malhas há pixels dela vezes uma luz de LUZ_AMBIENTE a 1 (a mesma razão nos três canais). Os de
    luz ≤ 0.97 contam-se à parte: a linha de centro, as marcas e os textos têm a cor cheia (luz 1) e bastariam sozinhos
    para a conta total. O riser fica fora: o tubo dele tem menos de um pixel (0.184 m em 120 m) e a linha de centro, que
    a outra régua confere, o cobre."""
    cena = imagens[nome]
    px = cena["pixels"].reshape(-1, 3).astype(float)
    cores = sorted({tuple(c) for c in cena["cores_vertices"]})
    contagem = {}
    for cor in cores:
        alvo = np.array(cor[:3]) * 255.0
        luz = (px @ alvo) / (alvo @ alvo)
        da_cor = (np.abs(px - luz[:, None] * alvo).max(axis=1) <= 3.0) & (luz >= LUZ_AMBIENTE - 0.02) & (luz <= 1.02)
        contagem[cor] = (int(da_cor.sum()), int((da_cor & (luz <= 0.97)).sum()))
    print(f"{nome}: pixels (todos, os de luz até 0.97) por cor da malha "
          f"{[(tuple(round(v, 3) for v in c[:3]), n) for c, n in contagem.items()]}")
    assert cores and all(todos >= 10 and na_sombra >= 5 for todos, na_sombra in contagem.values()), contagem


@pytest.mark.parametrize("nome", CENAS)
def test_textos_ao_lado_dos_pontos(imagens, nome):
    """Cada texto tem tinta escura (a cor do texto) na faixa ao lado do seu ponto, deslocada DESLOCAMENTO_TEXTO; o
    mesmo retângulo espelhado para o outro lado do ponto, não em todos."""
    cena = imagens[nome]
    px, s = cena["pixels"], cena["escala"]

    def tinta(x0: float, y0: float, x1: float, y1: float) -> int:
        recorte = px[max(0, int(y0 * s)):max(0, int(y1 * s)), max(0, int(x0 * s)):max(0, int(x1 * s))]
        return int((recorte.max(axis=2) < 90).sum()) if recorte.size else 0

    assert cena["textos"], "a cena não tem texto: a régua não provaria nada"
    direita, esquerda = [], []
    for ponto, texto in cena["textos"]:
        x, y = _projetar(cena, [ponto])[0]
        x0, y0 = x + DESLOCAMENTO_TEXTO[0], y + DESLOCAMENTO_TEXTO[1]
        largura = 5.0 * len(texto)                      # ao menos 5 px por letra em 9 pt; só a parte de dentro conta
        direita.append(tinta(x0, y0 - 14.0, x0 + largura, y0 + 2.0))
        esquerda.append(tinta(x - DESLOCAMENTO_TEXTO[0] - largura, y0 - 14.0, x - DESLOCAMENTO_TEXTO[0], y0 + 2.0))
    print(f"{nome}: pixels escuros por texto {list(zip([t for _, t in cena['textos']], direita, esquerda))}")
    assert all(n >= 6 for n in direita) and not all(n >= 6 for n in esquerda)


def test_nenhum_texto_por_cima_de_outro(imagens):
    """As caixas dos textos de cada cena, e da rota de cada vista padrão, não se cobrem: de cima, o eixo z vê-se de ponta e o nome dele ia para cima do de
    um nó, e na captura do programa «inlet» saía por cima de «Up (z)» (BUGS.md §53)."""
    de_onde = {**{nome: imagens[nome]["caixas"] for nome in CENAS}, **imagens[DAS_VISTAS_PADRAO]}
    for nome, textos in de_onde.items():
        assert len(textos) >= 3, (nome, textos)
        for i, (um, a) in enumerate(textos):
            for outro, b in textos[i + 1:]:
                cobre = min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])
                assert not cobre, (nome, um, a, outro, b)


def test_os_nomes_das_camadas_nao_passam_por_cima_delas(imagens):
    """O nome de cada camada do duto corre para o lado da ponta inteira dele, na altura da linha de chamada: ali não há duto nenhum. Para o outro lado, como
    os outros textos, o de uma camada de fora passava por cima das de dentro (BUGS.md §51)."""
    cena = imagens["camadas"]
    px, s, camadas = cena["pixels"], cena["escala"], _projetar(cena, cena["vertices"])

    def vertices_e_tinta(x0: float, y0: float, x1: float, y1: float) -> tuple[int, int]:
        nele = (camadas[:, 0] > x0) & (camadas[:, 0] < x1) & (camadas[:, 1] > y0) & (camadas[:, 1] < y1)
        recorte = px[int(y0 * s):int(y1 * s), int(x0 * s):int(x1 * s)]
        return int(nele.sum()), int((recorte.max(axis=2) < 90).sum())

    da_ponta, do_outro = [], []
    for ponto, texto in cena["textos"][:6]:            # depois deles vêm os dos eixos
        (x, y), largura = _projetar(cena, [ponto])[0], 5.0 * len(texto)
        cima, baixo = y + DESLOCAMENTO_TEXTO[1] - 12.0, y + DESLOCAMENTO_TEXTO[1] + 2.0
        da_ponta.append(vertices_e_tinta(x - DESLOCAMENTO_TEXTO[0] - largura, cima, x - DESLOCAMENTO_TEXTO[0], baixo))
        do_outro.append(vertices_e_tinta(x + DESLOCAMENTO_TEXTO[0], cima, x + DESLOCAMENTO_TEXTO[0] + largura, baixo))
    print(f"(vértices das camadas, pixels escuros) no lugar de cada nome {da_ponta}; do outro lado {do_outro}")
    assert all(n == 0 and tinta >= 6 for n, tinta in da_ponta)
    assert sum(n > 0 for n, _tinta in do_outro) >= 2


@pytest.mark.parametrize("nome", CENAS)
def test_desenho_inteiro_dentro_da_imagem(imagens, nome):
    """Todo vértice, marca e ponto da linha se projeta dentro da vista, com folga; a borda da imagem é branca (nada
    cortado); e a tinta cobre a caixa projetada das malhas."""
    cena = imagens[nome]
    pontos = _projetar(cena, cena["vertices"] + cena["linhas"] + cena["marcas"])
    menor, maior = pontos.min(axis=0), pontos.max(axis=0)
    print(f"{nome}: a cena em {menor.round(1).tolist()} a {maior.round(1).tolist()} px de "
          f"{cena['largura']} × {cena['altura']}")
    assert (menor > 5.0).all() and maior[0] < cena["largura"] - 5.0 and maior[1] < cena["altura"] - 5.0
    px = cena["pixels"]
    borda = np.concatenate([px[:3].reshape(-1, 3), px[-3:].reshape(-1, 3), px[:, :3].reshape(-1, 3),
                            px[:, -3:].reshape(-1, 3)])
    assert (borda == 255).all(), "há tinta na borda da imagem: o desenho está cortado"
    linhas, colunas = np.nonzero((px < 250).any(axis=2))
    tinta = np.array([colunas.min(), linhas.min(), colunas.max(), linhas.max()]) / cena["escala"]
    assert tinta[0] <= menor[0] + 3.0 and tinta[1] <= menor[1] + 3.0
    assert tinta[2] >= maior[0] - 3.0 and tinta[3] >= maior[1] - 3.0


def _na_linha_de_cima(cena: dict) -> tuple[np.ndarray, np.ndarray]:
    """(o lugar ao longo do cilindro [0 a 1], a cor de lá sem a luz): pelo meio das faces dele mais viradas para a câmera, 48 em volta. As cores da paleta
    têm sempre o maior canal em 255, e a luz multiplica os três: a divisão por ele tira-a."""
    w, u = cena["rotacao"][0], np.array(cena["rotacao"][1:])
    t = np.cross(u, [0.0, 0.0, 1.0])
    para_o_olho = np.array([0.0, 0.0, 1.0]) - 2.0 * w * t + 2.0 * np.cross(u, t)
    passo = 2.0 * math.pi / 48.0
    meio = (math.floor(math.atan2(para_o_olho[2], para_o_olho[1]) / passo) + 0.5) * passo
    fora = math.cos(passo / 2.0) * np.array([0.0, math.cos(meio), math.sin(meio)])
    ao_longo = np.linspace(0.02, 0.98, 97)
    lugares = _projetar(cena, (ao_longo[:, None] * np.array([2.4, 0.0, 0.0]) + 0.5 * fora).tolist()) * cena["escala"]
    px = cena["pixels"][lugares[:, 1].astype(int), lugares[:, 0].astype(int)].astype(float)
    return ao_longo, 255.0 * px / px.max(axis=1, keepdims=True)


@pytest.mark.parametrize("nome", DOS_CAMPOS)
def test_as_cores_de_um_campo(imagens, nome):
    """A cor de cada lugar é a do valor de lá. O campo linear varia a direito, e a cor suave de cada lugar é a da faixa, também no meio de uma face; o
    logarítmico varia em linha reta entre os nós, e a escala é que é logarítmica; sem alisar são seis cores, uma por face, sem nenhuma entre elas."""
    cena = imagens[nome]
    ao_longo, cores = _na_linha_de_cima(cena)
    menor, maior = cena["faixa"]
    faces, meios = np.minimum((ao_longo * 6.0).astype(int), 5), (np.arange(6) + 0.5) / 6.0
    por_face = 10.0 ** (3.0 * meios) if nome == "campo_log" else 100.0 + 100.0 * meios
    if nome == "campo_por_face":
        valores = por_face[faces]
    else:
        # os nós entre duas faces iguais em tamanho têm a média das duas, os das pontas o da face deles, e entre eles e o meio da face o valor é linear
        nos = np.concatenate([por_face[:1], (por_face[1:] + por_face[:-1]) / 2.0, por_face[-1:]])
        valores = np.interp(ao_longo, np.arange(13) / 12.0, np.stack([nos[:-1], por_face], axis=1).ravel().tolist() + [nos[-1]])
    fracoes = np.log(valores / menor) / math.log(maior / menor) if nome == "campo_log" else (valores - menor) / (maior - menor)
    tabela = np.array(cena["tabela"], dtype=float)
    certas = tabela[np.clip((fracoes * len(tabela)).astype(int), 0, len(tabela) - 1)]
    longe_de_um_lado = np.abs(ao_longo * 6.0 - np.round(ao_longo * 6.0)) > 0.03
    diferenca = np.abs(cores - certas).max(axis=1)[longe_de_um_lado]
    print(f"{nome}: a maior diferença de cor em {len(diferenca)} lugares é {diferenca.max():.1f} de 255")
    assert diferenca.max() <= 8.0
    distintas = len({tuple(c) for c in np.round(cores / 4.0).tolist()})
    assert (distintas == 6) if nome == "campo_por_face" else (distintas > 40)
    # o controle: ao contrário não passa
    assert np.abs(cores[::-1] - certas).max() > 100.0


def test_onde_o_campo_nao_tem_valor(imagens):
    """Os dois últimos pedaços do cilindro não têm: saem na cor de uma peça sem campo, e o nó entre eles e os outros leva só o valor dos que têm."""
    cena = imagens[EM_PARTE]
    ao_longo, cores = _na_linha_de_cima(cena)
    menor, maior = cena["faixa"]
    por_face = 100.0 + 100.0 * (np.arange(4) + 0.5) / 6.0
    assert (menor, maior) == pytest.approx((por_face[0], por_face[-1]), rel=1.0e-14)
    nos = np.concatenate([por_face[:1], (por_face[1:] + por_face[:-1]) / 2.0, por_face[-1:]])
    valores = np.interp(ao_longo, np.arange(9) / 12.0, np.stack([nos[:-1], por_face], axis=1).ravel().tolist() + [nos[-1]])
    tabela = np.array(cena["tabela"], dtype=float)
    certas = tabela[np.clip(((valores - menor) / (maior - menor) * len(tabela)).astype(int), 0, len(tabela) - 1)]
    com, sem = ao_longo < 4.0 / 6.0 - 0.005, ao_longo > 4.0 / 6.0 + 0.005
    assert com.sum() > 60 and sem.sum() > 25 and np.abs(cores[com] - certas[com]).max() <= 8.0
    cinza = np.array([int(COR_GRADE[i:i + 2], 16) for i in (1, 3, 5)], dtype=float)
    cinza *= 255.0 / cinza.max()                 # como as outras, sem a luz
    print("sem valor, a maior diferença para a cor de uma peça sem campo:", np.abs(cores[sem] - cinza).max())
    assert np.abs(cores[sem] - cinza).max() <= 8.0
