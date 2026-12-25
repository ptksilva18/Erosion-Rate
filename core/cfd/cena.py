"""A vista 3D do corte (a aba Model da análise de CFD): o tubo do domínio no diâmetro interno e na escala verdadeiros, em
metros, no sistema da base, com as mesmas peças da vista 3D da rota (core/geometria/cena3d.py).

Cada peça leva o `item` da base, o da cor da perda calculada; as extensões, que a base não tem, saem neutras. Uma parte curva
sai em cordas de no máximo PASSO_ARCO_GRAUS de giro, com os vértices na linha de centro exata; a redução é um tronco de cone
do comprimento verdadeiro, e a perna cega de um tê vai até o fundo dela. O cordão de uma solda fica por dentro do tubo, onde não se
vê: um anel por fora mostra o lugar e a largura dele. A haste de uma sonda sai para fora do tubo (core/cfd/desenho_haste.py). O corpo de um choke sai
aberto, com a gaiola e o obturador inteiros dentro dele (core/cfd/desenho_choke.py). Com um choke, ou com uma sonda como alvo, a vista ajustada mostra só o
lugar dele e o começo dos tubos: na linha inteira as janelas e a haste somem. A sonda de que a análise não tem as medidas e a solda sem cordão são o anel esquemático da rota.
"""
from __future__ import annotations

from core.cfd import desenho_choke
from core.cfd.desenho import TOL_PLANO, amostrar, nome_alvo, nome_componente
from core.cfd.desenho_haste import malhas
from core.cfd.dominio import ResultadoCFD
from core.cfd.linha_centro import CHOKE, CURVA, REDUCAO, RISER, angulo_entre
from core.cfd.tracado import NA_EMENDA
from core.geometria import cena3d
from core.geometria import malha3d as m
from core.geometria.cena3d import Cena3D, Linha3D, Marca3D, Peca3D, Rotulo3D
from core.geometria.malha3d import Ponto3

FOCO_HASTE_D = 1.5   # quanto a vista ajustada mostra em volta de uma sonda que é o alvo: o raio, em diâmetros do tubo


def cena_cfd(res: ResultadoCFD) -> Cena3D:
    dom, d = res.dominio, res.caso.d
    linha = dom.linha
    cena = Cena3D("cfd", d)
    pontos: list[Ponto3] = [linha.ponto(0.0)]
    itens: list[int | None] = []
    tipos: list[str] = []

    def fechar(novo: Ponto3) -> None:
        """O tubo juntado até aqui vira malha; o seguinte começa em `novo`."""
        nonlocal pontos, itens, tipos
        if len(pontos) > 1:
            cena3d.varrer(cena, pontos, itens, tipos, d / 2.0)
            cena.linhas.extend(cena3d.linhas_por_item(pontos, itens))
        pontos, itens, tipos = [novo], [], []

    for i, seg in enumerate(linha.segmentos):
        inicio, fim = seg.peca.ponto(0.0), seg.peca.ponto(seg.comprimento)
        if seg.tipo == CHOKE:   # as peças dele vêm no fim
            fechar(fim)
            continue
        if i > 0:
            chega = linha.segmentos[i - 1].peca
            w = chega.tangente(chega.comprimento)
            if angulo_entre(w, seg.peca.tangente(0.0)) > TOL_PLANO:   # um tê: o canto e a perna cega
                fechar(inicio)
                te = next(c for c in dom.componentes if c.s_no == linha.s[i])
                ponta = m.soma(inicio, m.vezes(te.fundo, w))
                cena.pecas += [Peca3D(cena3d.JUNTA, te.item, m.esfera(inicio, d / 2.0)),
                               Peca3D(cena3d.TOCO, te.item, m.tronco(inicio, ponta, d / 2.0, d / 2.0)),
                               Peca3D(cena3d.TAMPA, te.item, m.disco(ponta, w, d / 2.0))]
        if seg.d0 != seg.d1 or seg.d0 != d:   # o cone, e o tubo de D2 depois dele
            fechar(fim)
            tipo = cena3d.REDUCAO if seg.tipo == REDUCAO else cena3d.TUBO
            cena.pecas.append(Peca3D(tipo, seg.item, m.tronco(inicio, fim, seg.d0 / 2.0, seg.d1 / 2.0)))
            cena.linhas.append(Linha3D((inicio, fim), seg.item))
            continue
        for s in amostrar(seg, cena3d.PASSO_ARCO_GRAUS)[1:]:
            pontos.append(seg.peca.ponto(s))
            itens.append(seg.item)
            tipos.append(cena3d.CURVA if seg.tipo in (CURVA, RISER) else cena3d.TUBO)
    fechar(linha.ponto(linha.comprimento))
    for c in dom.componentes:
        no_meio = (c.s0 + c.s1) / 2.0
        if c.choke is not None:
            canto = linha.ponto(c.s_no)
            cena.pecas += [Peca3D(cena3d.CHOKE, item, peca)
                           for item, peca in desenho_choke.malhas(c.choke.medidas, c.item, canto, linha.tangente(c.s0), linha.tangente(c.s1))]
            cena.linhas.append(Linha3D((linha.ponto(c.s0), canto, linha.ponto(c.s1)), c.item))
            cena.foco = (canto, c.choke.medidas.raio_corpo + c.choke.medidas.comprimento_boca + d)
        elif c.haste is not None:
            cena.pecas += [Peca3D(cena3d.HASTE, c.item, peca) for peca in malhas(c.haste, linha.ponto(no_meio), linha.tangente(no_meio), linha.diametro(no_meio))]
            if c.item == res.alvo.item:
                cena.foco = (linha.ponto(no_meio), FOCO_HASTE_D * linha.diametro(no_meio))
        elif c.chave in NA_EMENDA:
            cena3d.colar(cena, linha.ponto(no_meio), linha.tangente(no_meio), d, c.item,
                         None if c.cordao is None else c.cordao.largura)
        if c.item != res.alvo.item:   # o do alvo leva um texto só, com o número dele
            meio = c.s_no if c.s_no is not None else (c.s0 + c.s1) / 2.0
            cena.rotulos.append(Rotulo3D(linha.ponto(meio), *nome_componente(c)))
    cena.marcas.append(Marca3D(res.alvo.lugar, None))
    cena.rotulos += [Rotulo3D(linha.ponto(0.0), "des.cfd.entrada"),
                     Rotulo3D(linha.ponto(linha.comprimento), "des.cfd.saida"),
                     Rotulo3D(res.alvo.lugar, *nome_alvo(res))]
    cena.notas.append(("des3d.nota.escala", ()))
    if any(c.cordao is not None for c in dom.componentes):
        cena.notas.append(("des3d.nota.cfd_cordao", ()))
    if any(c.haste is not None for c in dom.componentes):
        cena.notas.append(("des3d.nota.cfd_haste", ()))
    if any(c.choke is not None for c in dom.componentes):
        cena.notas.append(("des3d.nota.cfd_choke", ()))
    if any(c.chave in NA_EMENDA and c.cordao is None and c.haste is None for c in dom.componentes):
        cena.notas.append(("des3d.nota.cfd_marcas", ()))
    cena3d.por_eixos(cena, linha.comprimento)
    return cena
