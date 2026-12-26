"""O RESULTADO do escoamento: os campos gravados pelo solver no lugar deles na malha, os números que saem deles e as conferências.

O QUE SE LÊ, de uma iteração gravada: a velocidade e a pressão de cada célula; a tensão e o y⁺ de cada face da parede. A pressão na
parede é a da célula encostada nela: a condição de contorno é o gradiente zero (core/cfd/contorno.py). A pressão e a tensão do solver
são divididas pela densidade: aqui elas voltam a Pa. A pressão é a diferença para a da saída, sem o peso da coluna de fluido.

AS CONFERÊNCIAS, cada uma com o aviso dela:
  - o ATRITO no trecho de entrada, entre a entrada e o plano de onde ela copia, contra o do tubo desenvolvido:
        λ = 8·τ/(ρ·U²),  com τ a média na área da parede desse trecho,
    contra 64/Re no laminar; McKeon, Zagarola e Smits (2005) ou Blasius (1913) no turbulento liso (core/cfd/camada_limite.py); e
    Colebrook (1939) com a parede rugosa:
        1/√λ = −2·log10(k_s/(3.7·D) + 2.51/(Re·√λ))
    É a prova de que a entrada reciclada chegou ao escoamento desenvolvido e de que a parede da malha serve ao modelo. Acima de
    ATRITO_MAXIMO de diferença sai um aviso. Num tubo reto liso o modelo k-ω SST com a lei de parede fica de 5 a 8 % abaixo dos ensaios
    com o centro da primeira célula em y⁺ de 50 a 200, e perto de 10 % abaixo em 30 (medido; o manual técnico traz a tabela);
    NUM DUTO COM A CARCAÇA EXATA a tensão na parede não diz a perda: o escoamento também empurra as tiras, e no fundo do vão ele volta para trás. O λ
    sai da queda da pressão média da seção, no miolo, entre duas estações desse trecho separadas por um número inteiro de tiras:
        λ = [(p1 − p2) − G²·(1/ρ2 − 1/ρ1)]·2·D·ρ/(G²·L),  com G = ρ·U e ρ a média das duas,
    e compara-se com Colebrook na rugosidade equivalente da regra prática (core/cfd/carcaca/malha_carcaca.py). Ela é a mesma para qualquer forma de tira:
    a diferença diz-se, sem aviso;
  - o y⁺ do centro da primeira célula na parede-alvo contra os limites da lei de parede (core/cfd/camada_limite.py), agora com o
    calculado em vez do estimado. O de cima é o mesmo da malha, y ≤ 0.12·R no lugar mais estreito, na escala do y⁺ médio calculado:
        y⁺_teto = y⁺·0.12·R/y,  com y = h1/2
    assim o resultado e a malha nunca discordam sobre a altura da célula passar dele;
  - a DENSIDADE: num gás ideal a temperatura constante, a mistura de fração de gás α muda de densidade de
        Δρ/ρ = α·(p_máx − p_mín)/P
    entre o ponto de maior e o de menor pressão do domínio. Acima de MACH_MAXIMO²/2, o mesmo limite do Mach (core/cfd/fluido.py), o
    fluido incompressível já não serve;
    A de um fluido que se comprime já entra na conta (core/cfd/mistura_compressivel.py): a mudança que se dá é a do campo calculado, sem aviso;
  - o SOM, num fluido que se comprime: o maior Mach do domínio, u/c com c da mistura na pressão e na temperatura de cada célula. Acima de 1 há uma
    bolha supersônica, que na volta de um canto pode existir com o tubo inteiro subsônico, e um choque no fim dela, que a malha espalha: sai um aviso. E a
    pressão da entrada, que a da saída acerta enquanto a conta anda (core/cfd/contorno.py): acima de DESVIO_P de diferença para a do caso, a conta parou
    antes de a acertar;
  - o REFLUXO: a parte da vazão da saída que volta por ela. Com ele, a saída está perto demais do que perturba o escoamento
    (execucao/simular.py a alonga e refaz a conta);
  - a ENERGIA do fluido em cada célula contra a com que ele entra (core/cfd/energia.py).
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any

import numpy as np

from core.cfd import campos, dicionario, energia, faces_parede, ordem_celulas, secao_malha
from core.cfd.camada_limite import FRACAO_LOG, RE_TURBULENTO, Y_MAIS_MINIMO, fator_atrito
from core.cfd.contorno import K, OMEGA, PRESSAO, TEMPERATURA, VELOCIDADE
from core.cfd.convergencia import Convergencia
from core.cfd.energia import Energia
from core.cfd.faces_parede import NaParede
from core.cfd.fluido import MACH_MAXIMO, Fluido
from core.cfd.caso_escoamento import K_OMEGA_SST, LAMINAR
from core.cfd.malha_bloco import PAREDE, PAREDE_ALVO, SAIDA, Malha, centro_e_area
from core.cfd.monitores import P_ENTRADA, TENSAO, TENSAO_PAREDE, VAZAO, Y_MAIS, Historico
from core.cfd.numerica_compressivel import ENTALPIA
from core.dnv.avisos import Aviso

ATRITO_MAXIMO = 0.10          # a diferença do atrito para o do tubo desenvolvido que ainda não é aviso
REFLUXO_MINIMO = 1.0e-9       # abaixo, a soma das faces é só o arredondamento dela
DENSIDADE_MAXIMA = MACH_MAXIMO ** 2 / 2.0
DESVIO_P = 0.01               # em partes da queda de pressão, ou de p0 quando ela é menor que isso dele
RESOLVIDOS = {*(VELOCIDADE + eixo for eixo in "xyz"), PRESSAO, K, OMEGA, ENTALPIA}       # os nomes que um resíduo pode ter


# ---- os campos no lugar deles ---------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class CamposDaMalha:
    malha: Malha
    iteracao: int
    velocidade: list[np.ndarray]         # um por tubo: o módulo, (células ao longo, células da seção) [m/s]
    pressao: list[np.ndarray]            # menos a da saída [Pa]
    pressao_parede: NaParede             # idem
    tensao: NaParede                     # o módulo da tensão na parede [Pa]
    y_mais: NaParede | None              # o do centro da primeira célula; None no laminar. nan nas paredes que fecham o vão da carcaça: as células
                                         # dali são muito maiores, e o y⁺ delas não diz nada das do duto
    p_saida: float = 0.0                 # a absoluta, num fluido que se comprime [Pa]
    temperatura: list[np.ndarray] | None = None        # idem [K]


def ler(pasta: Path, malha: Malha, iteracao: int, por_pressao: float) -> CamposDaMalha:
    """Os campos da iteração `iteracao` gravados em `pasta`. `por_pressao`: core/cfd/fluido.Fluido.por_pressao. OSError, ErroFormato ou ValueError
    quando eles não estão lá, não se leem ou não são os desta malha."""
    tempo, da_malha = pasta / str(iteracao), pasta / "constant/polyMesh"
    lugares = ordem_celulas.lugares(malha)
    faces = faces_parede.localizar(malha, lugares, dicionario.ler_rotulos(da_malha / "owner"),
                                   dicionario.ler_contorno(da_malha / "boundary"))

    def lido(nome: str) -> campos.Campo:
        campo = campos.ler(tempo / nome)
        if len(campo.dentro.shape) == 0 or len(campo.dentro) != malha.n_celulas:
            raise ValueError(f"{nome}: não é um campo desta malha")
        return campo

    def nas_faces(nome: str, fator: float) -> NaParede:
        campo, saida = campos.ler(tempo / nome), {}
        for regiao in (PAREDE, PAREDE_ALVO):
            valor = campo.paredes.get(regiao)
            if valor is None:
                raise ValueError(f"{nome}: sem os valores de {regiao}")
            modulo = np.linalg.norm(valor, axis=-1) if campo.vetorial else valor
            saida[regiao] = np.broadcast_to(fator * modulo, malha.n_faces_parede[regiao])
        return faces.arrumar(saida)

    p = lido(PRESSAO)
    na_saida = p.paredes.get(SAIDA)
    p_saida = 0.0 if na_saida is None else por_pressao * float(np.mean(na_saida))
    pressao = lugares.em_ordem(malha, por_pressao * p.dentro - p_saida)
    temperatura = lugares.em_ordem(malha, lido(TEMPERATURA).dentro) if (tempo / TEMPERATURA).is_file() else None
    na_parede = faces_parede.das_celulas(malha, pressao)
    y_mais = nas_faces(Y_MAIS, 1.0) if (tempo / Y_MAIS).is_file() else None
    if y_mais is not None and malha.fechos_do_vao is not None:
        y_mais = replace(y_mais, avulsas=np.where(malha.fechos_do_vao, np.nan, y_mais.avulsas))
    return CamposDaMalha(malha, iteracao, lugares.em_ordem(malha, np.linalg.norm(lido(VELOCIDADE).dentro, axis=1)), pressao,
                         na_parede, nas_faces(TENSAO_PAREDE, por_pressao), y_mais, p_saida, temperatura)


# ---- os números ---------------------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Faixa:
    minimo: float
    medio: float                         # na área
    maximo: float


@dataclass(frozen=True)
class NumerosDoEscoamento:
    """O que se grava no registro do caso (core/cfd/caso_disco.py)."""

    iteracao: int
    residuos: dict[str, float]           # os da última iteração (core/cfd/convergencia.py)
    variacoes: dict[str, float]
    queda: float                         # a pressão média da entrada menos a da saída [Pa]
    pressao: tuple[float, float]         # a menor e a maior do domínio, contadas da saída [Pa]
    velocidade_maxima: float             # [m/s]
    tensao_alvo: Faixa                   # [Pa]
    y_mais_alvo: Faixa | None
    y_mais_teto: float | None            # onde acaba a região logarítmica no lugar mais estreito, na escala de y_mais_alvo.medio
    atrito: float                        # λ do trecho de entrada
    atrito_tubo: float | None            # o do tubo desenvolvido; None entre os regimes. Com a carcaça exata, o da rugosidade equivalente
    densidade: float | None              # Δρ/ρ no domínio; None sem a pressão ou sem gás
    refluxo: float
    mach: float | None = None            # o maior do domínio, num fluido que se comprime
    temperatura: tuple[float, float] | None = None     # a menor e a maior [K], idem
    p_saida: float | None = None         # a absoluta na saída [Pa], idem
    desvio_p: float | None = None        # a pressão da entrada menos a do caso, em partes da queda de pressão ou de 1 % da do caso, a maior; idem
    pela_queda: bool = False             # se λ é o da queda de pressão, num duto com a carcaça exata
    energia: Energia | None = None       # None num registro de antes dela

    def para_dict(self) -> dict[str, Any]:
        return asdict(self)

    @property
    def desvio_atrito(self) -> float | None:
        return None if self.atrito_tubo is None else self.atrito / self.atrito_tubo - 1.0


def de_dict(bruto: Any) -> NumerosDoEscoamento:
    """O caminho de volta do registro; ValueError quando ele não está inteiro."""
    try:
        lido = dict(bruto)
        for chave in ("tensao_alvo", "y_mais_alvo"):
            if lido[chave] is not None:
                lido[chave] = Faixa(**{c: _numero(v) for c, v in lido[chave].items()})
        if lido.get("energia") is not None:
            lido["energia"] = Energia(**{c: _numero(v) for c, v in lido["energia"].items()})
        for chave in ("pressao", "temperatura"):
            if lido.get(chave) is not None or chave == "pressao":
                minimo, maximo = lido[chave]
                lido[chave] = (_numero(minimo), _numero(maximo))
        for chave in ("residuos", "variacoes"):
            lido[chave] = {str(nome): _numero(v) for nome, v in lido[chave].items()}
        if not set(lido["residuos"]) <= RESOLVIDOS or set(lido["variacoes"]) != {P_ENTRADA, TENSAO, VAZAO}:
            raise ValueError("residuos, variacoes")
        for chave in ("queda", "velocidade_maxima", "atrito", "refluxo"):
            lido[chave] = _numero(lido[chave])
        for chave in ("y_mais_teto", "atrito_tubo", "densidade", "mach", "p_saida", "desvio_p"):
            if lido.get(chave) is not None:
                lido[chave] = _numero(lido[chave])
        if isinstance(lido["iteracao"], bool) or not isinstance(lido["iteracao"], int):
            raise ValueError("iteracao")
        return NumerosDoEscoamento(**lido)
    except (TypeError, KeyError, AttributeError) as erro:
        raise ValueError(f"resultado: {erro}") from None


def _numero(valor: Any) -> float:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ValueError(str(valor))
    return float(valor)


def atrito_desenvolvido(re: float, modelo: str, rugosidade_d: float) -> float | None:
    """λ do tubo desenvolvido (o docstring do módulo). `rugosidade_d`: k_s/D. None quando não há um para o caso: o modelo turbulento
    abaixo de Re = 4000."""
    if modelo == LAMINAR:
        return 64.0 / re
    if re < RE_TURBULENTO:
        return None
    liso = fator_atrito(re)
    if rugosidade_d <= 0.0:
        return liso
    x = 1.0 / math.sqrt(liso)
    for _ in range(200):                        # contrai: a derivada do lado direito é menor que 0.1
        novo = -2.0 * math.log10(rugosidade_d / 3.7 + 2.51 * x / re)
        if abs(novo - x) <= 1.0e-15 * novo:
            break
        x = novo
    return 1.0 / (novo * novo)


def _pela_pressao(pressao: tuple[float, float], fluido: Fluido) -> float | None:
    """Quanto a densidade da mistura mudaria com a diferença de pressão do domínio (o docstring do módulo)."""
    menor, maior = pressao
    return fluido.alfa_gas * (maior - menor) / fluido.p if fluido.p is not None and fluido.alfa_gas > 0.0 else None


def com_o_fluido_de_agora(n: NumerosDoEscoamento, fluido: Fluido) -> NumerosDoEscoamento:
    """Os números gravados com a mudança de densidade da pressão absoluta de agora. Num fluido que não se comprime essa pressão não entra na simulação: quem a
    informa ou a muda depois não simula de novo, e a conferência que ela dá não pode ser a da pressão de antes."""
    return n if fluido.mistura is not None else replace(n, densidade=_pela_pressao(n.pressao, fluido))


def medir(c: CamposDaMalha, fluido: Fluido, l_reciclo: float, rugosidade: float, h: Historico,
          conta: Convergencia) -> NumerosDoEscoamento:
    malha = c.malha
    area = faces_parede.areas(malha)
    velocidade, pressao = (malha.em_fila(x) for x in (c.velocidade, c.pressao))
    tiras = malha.tiras_na_entrada(l_reciclo)

    def faixa(v: NaParede) -> Faixa:
        valores, pesos = (faces_parede.do_alvo(malha, x) for x in (v, area))
        vale = ~np.isnan(valores)
        valores, pesos = valores[vale], pesos[vale]
        return Faixa(float(valores.min()), float((valores * pesos).sum() / pesos.sum()), float(valores.max()))

    # o trecho de entrada: as células inteiras entre a entrada e o plano de onde ela copia
    entrada = malha.tubos[0]
    n = max(1, int(np.searchsorted(entrada.estacoes, l_reciclo, side="right")) - 1)
    tensao = float((c.tensao.lados[0][:n] * area.lados[0][:n]).sum() / area.lados[0][:n].sum())
    menor, maior = float(pressao.min()), float(pressao.max())
    densidade = _pela_pressao((menor, maior), fluido)
    queda, rho_u2, do_som = fluido.por_pressao * float(h.p_entrada[-1]), fluido.rho * fluido.u ** 2, {}
    if fluido.mistura is not None:
        m = fluido.mistura
        temperatura = malha.em_fila(c.temperatura)
        rho = m.rho(pressao + c.p_saida, temperatura)
        densidade = (float(rho.max()) - float(rho.min())) / fluido.rho
        rho_u2 = (fluido.rho * fluido.u) ** 2 / float(m.rho(c.pressao[0][:n] + c.p_saida, c.temperatura[0][:n]).mean())
        do_som = {"mach": float((velocidade / m.som(pressao + c.p_saida, temperatura)).max()),
                  "temperatura": (float(temperatura.min()), float(temperatura.max())),
                  "p_saida": c.p_saida, "desvio_p": (float(h.p_absoluta[-1]) - m.p0) / max(abs(queda), 0.01 * m.p0)}
    y_mais, em_cima = c.y_mais, malha.em_cima_das_tiras
    if y_mais is not None and em_cima is not None:              # dentro de um vão o fluido dá voltas, e a lei de parede não é a de lá
        y_mais = replace(y_mais, avulsas=np.where(em_cima, y_mais.avulsas, np.nan))
    y_alvo = faixa(y_mais) if fluido.modelo == K_OMEGA_SST and y_mais is not None else None
    teto = None if y_alvo is None else y_alvo.medio * FRACAO_LOG * fluido.d_minimo / malha.secao.h1
    return NumerosDoEscoamento(
        c.iteracao, conta.residuos, conta.variacoes, queda, (menor, maior),
        float(velocidade.max()), faixa(c.tensao), y_alvo, teto, 8.0 * tensao / rho_u2 if tiras is None else _pela_queda(c, fluido, *tiras),
        atrito_desenvolvido(fluido.re, fluido.modelo, (malha.rugosidade_equivalente or rugosidade) / fluido.d), densidade, float(h.refluxo[-1]), **do_som,
        pela_queda=tiras is not None, energia=energia.medir(pressao, velocidade, np.arange(*malha.camada(0, 0)), c.p_saida, fluido))


def _pela_queda(c: CamposDaMalha, fluido: Fluido, a: int, b: int) -> float:
    """λ entre as camadas `a` e `b` do primeiro tubo (o docstring do módulo)."""
    tubo, g2 = c.malha.tubos[0], (fluido.rho * fluido.u) ** 2
    area = np.linalg.norm(centro_e_area(tubo.secoes(slice(a, a + 1))[0][secao_malha.quadrilateros(tubo.secao)])[1], axis=1)
    no_miolo = ~np.isnan(c.pressao[0][a])
    pesos = area[no_miolo] / area[no_miolo].sum()
    p1, p2 = (float(c.pressao[0][k][no_miolo] @ pesos) for k in (a, b))
    rho1 = rho2 = fluido.rho
    if fluido.mistura is not None:
        rho1, rho2 = (float(fluido.mistura.rho(c.pressao[0][k][no_miolo] + c.p_saida, c.temperatura[0][k][no_miolo]) @ pesos) for k in (a, b))
    meio = (tubo.estacoes[:-1] + tubo.estacoes[1:]) / 2.0
    do_atrito = p1 - p2 - g2 * (1.0 / rho2 - 1.0 / rho1)
    return do_atrito * 2.0 * fluido.d * (rho1 + rho2) / 2.0 / (g2 * float(meio[b] - meio[a]))


def avisos(n: NumerosDoEscoamento) -> list[Aviso]:
    saida = []
    if n.energia is not None and n.energia.demais:
        saida.append(Aviso("aviso.cfd.energia", {"vezes": n.energia.vezes, "velocidade": n.energia.velocidade}))
    if n.refluxo > REFLUXO_MINIMO:
        saida.append(Aviso("aviso.cfd.refluxo", {"parte": 100.0 * n.refluxo}))
    if not n.pela_queda and n.desvio_atrito is not None and abs(n.desvio_atrito) > ATRITO_MAXIMO:
        saida.append(Aviso("aviso.cfd.atrito", {"calculado": n.atrito, "tubo": n.atrito_tubo, "desvio": 100.0 * n.desvio_atrito,
                                                "maximo": 100.0 * ATRITO_MAXIMO}))
    if n.y_mais_alvo is not None:
        if n.y_mais_alvo.medio < Y_MAIS_MINIMO:
            saida.append(Aviso("aviso.cfd.y_calculado_baixo", {"valor": n.y_mais_alvo.medio, "minimo": Y_MAIS_MINIMO}))
        elif n.y_mais_alvo.medio > n.y_mais_teto:
            saida.append(Aviso("aviso.cfd.y_calculado_alto", {"valor": n.y_mais_alvo.medio, "teto": n.y_mais_teto}))
    if n.mach is not None:
        if n.mach > 1.0:
            saida.append(Aviso("aviso.cfd.transonico", {"mach": n.mach}))
        if abs(n.desvio_p) > DESVIO_P:
            saida.append(Aviso("aviso.cfd.pressao_da_entrada", {"desvio": 100.0 * n.desvio_p, "maximo": 100.0 * DESVIO_P}))
    elif n.densidade is not None and n.densidade > DENSIDADE_MAXIMA:
        saida.append(Aviso("aviso.cfd.densidade", {"valor": 100.0 * n.densidade, "maximo": 100.0 * DENSIDADE_MAXIMA}))
    return saida


@dataclass(frozen=True)
class AoLongo:
    """Os valores médios em volta do tubo, por célula ao longo da linha de centro, da entrada à saída (sem as pernas cegas). Cada face
    pesa pelo tamanho dela EM VOLTA do tubo: pela área, numa curva o lado de fora, com faces mais compridas e mais pressão, contaria
    mais que o de dentro, e a média daria um salto em cada ponta dela que o escoamento não tem. Ao lado de uma sonda o tubo é reto e as faces não vão em
    fileiras: ali cada uma pesa pela área. nan no corpo de um choke, que não é um tubo."""

    s: np.ndarray                        # o do meio de cada célula, contado da entrada [m]
    pressao: np.ndarray                  # a da parede [Pa]
    tensao: np.ndarray                   # [Pa]


def ao_longo(c: CamposDaMalha) -> AoLongo:
    malha = c.malha
    s, partes, antes = [], [], 0.0
    pressoes, tensoes, areas = (faces_parede.em_volta(malha, v) for v in (c.pressao_parede, c.tensao, faces_parede.areas(malha)))
    for i, tubo in enumerate(malha.tubos[:malha.n_na_linha]):
        s.append(antes + (tubo.estacoes[:-1] + tubo.estacoes[1:]) / 2.0)
        antes += float(tubo.estacoes[-1])
        parede = tubo.pontos_da_parede()
        em_volta = np.linalg.norm(np.roll(parede, -1, axis=1) - parede, axis=2)
        pesos = em_volta[:-1] + em_volta[1:]
        if areas[i].shape != pesos.shape:                    # o tubo de uma sonda; nan: uma face que não existe
            na_caixa = ~np.isnan(areas[i][:, pesos.shape[1]:]).all(axis=1)
            pesos = np.where(na_caixa[:, None], areas[i], np.pad(pesos, ((0, 0), (0, areas[i].shape[1] - pesos.shape[1]))))
        ha = ~np.isnan(areas[i]).all(axis=1)                 # o corpo de um choke não tem nenhuma
        pesos[~ha] = np.nan
        pesos[ha] /= np.nansum(pesos[ha], axis=1, keepdims=True)
        partes.append([np.where(ha, np.nansum(v[i] * pesos, axis=1), np.nan) for v in (pressoes, tensoes)])
    pressao, tensao = (np.concatenate(parte) for parte in zip(*partes))
    return AoLongo(np.concatenate(s), pressao, tensao)
