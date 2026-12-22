"""A vista 3D do corte (a aba Model da análise de CFD): o tubo do domínio no diâmetro interno e na escala verdadeiros, em
metros, no sistema da base, com as mesmas peças da vista 3D da rota (core/geometria/cena3d.py).

Cada peça leva o `item` da base, o da cor da perda calculada; as extensões, que a base não tem, saem neutras. Uma parte curva
sai em cordas de no máximo PASSO_ARCO_GRAUS de giro, com os vértices na linha de centro exata; a redução é um tronco de cone
do comprimento verdadeiro. A perna cega do tê (até D/2 depois da boca do ramal), a solda e a sonda são marcas, como na rota: a
análise não tem as medidas delas.
"""
from __future__ import annotations

from core.cfd.desenho import TOL_PLANO, amostrar, nome_alvo, nome_componente
from core.cfd.dominio import ResultadoCFD
from core.cfd.linha_centro import CURVA, REDUCAO, RISER, angulo_entre
from core.cfd.tracado import boca_do_te
from core.geometria import cena3d
from core.geometria import malha3d as m
from core.geometria.cena3d import Cena3D, Linha3D, Marca3D, Peca3D, Rotulo3D
from core.geometria.malha3d import Ponto3

MARCAS = ("solda_face", "solda_jusante", "sonda")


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
        if i > 0:
            chega = linha.segmentos[i - 1].peca
            w = chega.tangente(chega.comprimento)
            delta = angulo_entre(w, seg.peca.tangente(0.0))
            if delta > TOL_PLANO:   # um tê: o canto e a perna cega
                fechar(inicio)
                te = next(c for c in dom.componentes if c.chave == "te_cego" and c.s_no == linha.s[i])
                ponta = m.soma(inicio, m.vezes(boca_do_te(d, delta).fundo + d / 2.0, w))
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
        if c.chave in MARCAS:
            cena3d.colar(cena, linha.ponto(c.s0), linha.tangente(c.s0), d, c.item)
        if c.item != res.alvo.item:   # o do alvo leva um texto só, com o número dele
            meio = c.s_no if c.s_no is not None else (c.s0 + c.s1) / 2.0
            cena.rotulos.append(Rotulo3D(linha.ponto(meio), *nome_componente(c)))
    cena.marcas.append(Marca3D(res.alvo.lugar, None))
    cena.rotulos += [Rotulo3D(linha.ponto(0.0), "des.cfd.entrada"),
                     Rotulo3D(linha.ponto(linha.comprimento), "des.cfd.saida"),
                     Rotulo3D(res.alvo.lugar, *nome_alvo(res))]
    cena.notas.append(("des3d.nota.escala", ()))
    if any(c.chave == "te_cego" or c.chave in MARCAS for c in dom.componentes):
        cena.notas.append(("des3d.nota.cfd_marcas", ()))
    cena3d.por_eixos(cena, linha.comprimento)
    return cena
