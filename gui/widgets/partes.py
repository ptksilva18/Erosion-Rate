"""AS PARTES DA PAREDE-ALVO na tela, quando ela as tem (core/cfd/erosao_por_parte.py): o nome de cada uma e, por extenso, onde está um ponto de maior erosão.

  num choke                 a parte dele (core/cfd/choke/superficies.py), numa janela qual ela é, e a altura a partir do meio da galeria;
  numa tira da carcaça      a parte dela (core/cfd/carcaca/linha.py) e a distância à entrada, como num tubo.
"""
from __future__ import annotations

import numpy as np

from core.cfd.carcaca import linha
from core.cfd.choke import superficies
from core.cfd.choke.superficies import ENTRADA, JANELAS
from core.cfd.dominio import ResultadoCFD
from core.cfd.pontos_erosao import PontoErosao
from idiomas import Tradutor

# as chaves de texto (literais: a régua dos idiomas as varre)
DO_CHOKE = {superficies.ENTRADA: "ui.cfd.choke.parte.entrada", superficies.CORPO: "ui.cfd.choke.parte.corpo", superficies.GAIOLA: "ui.cfd.choke.parte.gaiola",
            superficies.JANELAS: "ui.cfd.choke.parte.janelas", superficies.OBTURADOR: "ui.cfd.choke.parte.obturador",
            superficies.FURO: "ui.cfd.choke.parte.furo"}
DA_CARCACA = {linha.GANCHO: "ui.cfd.carcaca.parte.gancho", linha.FACE: "ui.cfd.carcaca.parte.face", linha.DOBRA: "ui.cfd.carcaca.parte.dobra",
              linha.ALMA: "ui.cfd.carcaca.parte.alma", linha.FUNDO: "ui.cfd.carcaca.parte.fundo"}
CHAVES = {**DO_CHOKE, **DA_CARCACA}


def nome(parte: str, t: Tradutor) -> str:
    return t(CHAVES[parte])


def onde(res: ResultadoCFD, p: PontoErosao, t: Tradutor) -> str:
    if p.parte in DA_CARCACA:
        return t("ui.cfd.carcaca.lugar", parte=nome(p.parte, t), s=p.s)
    x = res.malha.no_choke(np.array(p.lugar))
    if p.parte == JANELAS:
        fileira, janela = res.malha.medidas.janela_em(x)
        return t("ui.cfd.choke.lugar.janela", janela=str(janela + 1), fileira=str(fileira + 1), z=float(x[2]))
    parte = nome(p.parte, t)
    return parte if p.parte == ENTRADA else t("ui.cfd.choke.lugar.altura", parte=parte, z=float(x[2]))
