"""OS CAMPOS do escoamento na parede, em 3D, na aba Model: a tensão, a pressão ou o y⁺ de cada face da parede do tubo, com as cores suaves
(core/geometria/suave.py) ou uma por face. É a cena da malha (core/cfd/cena_malha.py) com os valores, e as linhas dela só quando se pedem: a mesma parte
do tubo, com o mesmo foco no alvo.
"""
from __future__ import annotations

import numpy as np

from core.cfd import cena_malha, janela_malha, secao_malha
from core.cfd.dominio import ResultadoCFD
from core.cfd.faces_parede import NaParede
from core.cfd.janela_malha import Janela
from core.cfd.resultado_escoamento import CamposDaMalha
from core.geometria import grade3d
from core.geometria.cena3d import Cena3D, Escala3D
from core.geometria.exibicao import Exibicao

TENSAO, PRESSAO, Y_MAIS = "tensao", "pressao", "y_mais"
# o campo → (a chave do nome dele, a unidade)
NOMES = {TENSAO: ("des.leg.cfd.tensao", "Pa"), PRESSAO: ("des.leg.cfd.pressao_parede", "Pa"),
         Y_MAIS: ("des.leg.cfd.y_calculado", "")}


def da_parede(campos: CamposDaMalha, campo: str) -> NaParede | None:
    """None quando o escoamento não tem esse campo: o y⁺ no laminar."""
    return {TENSAO: campos.tensao, PRESSAO: campos.pressao_parede, Y_MAIS: campos.y_mais}[campo]


def cena_campo(res: ResultadoCFD, campos: CamposDaMalha, campo: str, exibicao: Exibicao = Exibicao(),
               maximo: int = cena_malha.FACES_DESENHO) -> Cena3D:
    cena = cena_pintada(res, da_parede(campos, campo), *NOMES[campo], exibicao, maximo)
    if campo == PRESSAO:
        cena.notas.append(("des.nota.cfd_pressao", ()))
    return cena


def cena_pintada(res: ResultadoCFD, valores: NaParede, chave: str, unidade: str, exibicao: Exibicao = Exibicao(),
                 maximo: int = cena_malha.FACES_DESENHO, nome: str = "", tambem: tuple[NaParede, ...] = ()) -> Cena3D:
    """A parede com um valor em cada face; `chave`: a do nome dele, e `nome`: o que o usuário lhe deu. Uma face com nan não tem valor, e sai sem cor; quando
    nenhuma tem, a cena não leva escala. `tambem`: os de outros instantes da mesma parede, que a escala cobre com estes: de um para o outro as cores
    dizem o mesmo."""
    cena, janela = cena_da_parede(res, maximo, exibicao.linhas)
    mostrados = _mostrados(janela, valores)
    cena.grades = [parte for grade, na_parte in zip(cena.grades, mostrados) for parte in grade3d.com_e_sem_valor(grade, na_parte)]
    todos = np.concatenate(mostrados)
    tem = np.isfinite(todos)
    if tem.any():
        # a média em cada nó fica entre o menor e o maior: a escala é a mesma com as cores suaves e sem elas
        dela = np.concatenate([todos[tem], *(np.concatenate(_mostrados(janela, outro))[tem] for outro in tambem)])
        cena.escala = Escala3D(exibicao.faixa.em(dela), chave, unidade, (float(dela.min()), float(dela.max())), nome)
        if exibicao.suave:
            cena.superficie = grade3d.suavizar(cena.grades)
    cena_malha.por_o_resto(cena, res, janela)
    cena_malha.aberta(cena, res)
    das_cores = [] if cena.escala is None else exibicao.notas(cena.escala.faixa)
    cena.notas[:0] = [("des3d.nota.cfd_campo", ()), *((nota, ()) for nota in das_cores), *_sem_valor(janela, valores, int((~tem).sum()))]
    return cena


def _sem_valor(janela: Janela, valores: NaParede, n: int) -> list[tuple[str, tuple]]:
    """Por que `n` das faces que se desenham saem sem cor."""
    fechos = janela.malha.fechos_do_vao
    nos_fechos = 0 if fechos is None or not n else sum(int(np.isnan(valores.avulsas[quais][fechos[quais]]).sum())
                                                      for _cantos, quais, _no_alvo in cena_malha.paredes_avulsas(janela))
    return [*([("des3d.nota.cfd_fechos_do_vao", ())] if nos_fechos else []), *([("des3d.nota.cfd_sem_valor", ())] if n > nos_fechos else [])]


def _mostrados(janela: Janela, valores: NaParede) -> list[np.ndarray]:
    """Os das faces que se desenham, uma parte por grade de `cena_da_parede`."""
    malha, partes = janela.malha, []
    for t, a, b in _partes(janela):
        partes.append(valores.lados[t][a:b][malha.existem(t)[a:b]])
        if malha.tubos[t].cego:
            partes.append(valores.fundos[t])
    return partes + [valores.avulsas[quais] for _cantos, quais, _no_alvo in cena_malha.paredes_avulsas(janela)]


def cena_da_parede(res: ResultadoCFD, maximo: int, linhas: bool = False) -> tuple[Cena3D, Janela]:
    """A parede em volta do alvo sem cor: uma grade para o lado de cada tubo e outra para cada fundo cego, na ordem de `_partes`; e as das células que
    não são de tubo nenhum. `linhas`: com as da malha."""
    malha = res.malha
    janela = janela_malha.em_volta_do_alvo(malha, max(1, maximo // malha.faces_por_estacao))
    cena, faces = Cena3D("cfd_campo", res.caso.d), secao_malha.quadrilateros(malha.secao)
    for t, a, b in _partes(janela):
        tubo = malha.tubos[t]
        cena.grades.append(grade3d.tubo(tubo.secoes(slice(a, b + 1), aneis=1), None, malha.existem(t)[a:b]))
        if tubo.cego:
            cena.grades.append(grade3d.de_quadrilateros(tubo.secoes(slice(-1, None))[0], faces, None))
    cena.grades += [grade3d.soltos(cantos, None) for cantos, _quais, _no_alvo in cena_malha.paredes_avulsas(janela)]
    if not linhas:
        cena.grades = [grade3d.sem_linhas(grade) for grade in cena.grades]
    return cena, janela


def _partes(janela: Janela) -> list[tuple[int, int, int]]:
    """(o tubo, a primeira estação e a última) do que se desenha: a linha de centro e depois as pernas cegas."""
    return [*janela.trechos(), *((c, 0, janela.malha.tubos[c].n_ao_longo) for c in janela.cegas())]
