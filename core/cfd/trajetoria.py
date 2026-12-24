"""O CAMINHO DE CADA GRÃO no escoamento calculado, da entrada até sair, com todos os choques na parede.

O ESCOAMENTO FICA PARADO (a referência de cálculo, C.4) e a areia não o muda (C.2: a areia é pouca, e a troca é de uma via só). Cada grão é uma
esfera (C.8) que obedece à segunda lei de Newton, e um não vê o outro.

AS FORÇAS (por massa do grão, com ρ e µ do fluido e ρ_p do grão)
    o arrasto           (u − v)/τ,  τ = (4/3)·ρ_p·d²/(µ·C_D·Re_p), o de uma esfera lisa, com Re_p = ρ·|u − v|·d/µ: até 1000, C_D·Re_p =
                        24·(1 + Re_p^(2/3)/6) (Putnam, 1961); acima, C_D = 0.424 (Amsden, O'Rourke e Butler, 1989)
    o peso e o empuxo   g·(1 − ρ/ρ_p)
    a pressão           (ρ/ρ_p)·Du/Dt, a do escoamento sem o grão
    a massa virtual     C_vm·(ρ/ρ_p)·(Du/Dt − dv/dt), com C_vm = 1/2, a da esfera
Juntas, com m = 1 + C_vm·ρ/ρ_p, dão  dv/dt = (v∞ − v)/(m·τ),  v∞ = u + τ·[g·(1 − ρ/ρ_p) + (ρ/ρ_p)·(1 + C_vm)·Du/Dt].

A TURBULÊNCIA soma à velocidade média do fluido u' = σ·s, com σ = √(2k/3) e s sorteado passo a passo pela equação de Langevin normalizada
(core/cfd/flutuacao.py). No choque a parte de s contra a parede volta com o grão: o fluido em volta dele também não passa dela, e sem isso quem anda
com o fluido se juntaria ali (Wilson e Flesch, 1993).

NUM FLUIDO QUE SE COMPRIME ρ é a do lugar do grão, e s ganha mais uma parte, σ·∇(ln ρ): quem anda com o fluido tem de ficar espalhado como a massa dele, mais
junta onde ele é mais denso (Stohl e Thomson, 1999).

O PASSO. Meio caminho com a velocidade de antes, em linha reta; ali, com os campos daquele ponto, a velocidade nova, pela solução exata da equação
de cima com τ e v∞ constantes (o τ é o do meio do passo); e a outra metade do caminho com ela. O erro cai com o quadrado do passo, e um grão muito
leve não o obriga a ser curto. Num passo o grão anda no máximo `courant` da célula em que está, em cada direção dela, contando com o que a
velocidade dele muda nesse tempo: de v para v∞, num passo Δt, não muda mais que a parte min(1, Δt/(m·τ)) da diferença. Na turbulência o passo também
não é maior que DA_MEMORIA·(T + m·τ), com T o tempo em que u' se esquece do que era: quem segue u' tem de ver a turbulência mudar com o lugar.

O CAMINHO NA MALHA. Cada metade de passo atravessa um tetraedro depois do outro (core/cfd/tetraedros.py): dentro de um, as quatro coordenadas λ do
grão variam em linha reta, e a primeira que chega a zero diz por que face ele sai. O lugar do grão é o tetraedro e as λ dele, e passar para o do
lado não muda nenhuma: ele não se perde (a ideia de Macpherson, Nordin e Weller, 2009).

O CHOQUE. O grão bate quando a superfície dele encosta na parede: o centro está a Y = d/2 dela. A parede é a lisa, e não a de faces planas da
malha: com y_i a altura de cada vértice do tetraedro (core/cfd/meio_do_grao.py), n_i a normal da parede ali e x_i o lugar dele,
    Y = Σ λ_i·y_i + Σ_{i<j} λ_i·λ_j·(n_j − n_i)·(x_j − x_i)/2
a segunda parte é o quanto a parede curva passa da face plana. Ao longo de uma reta, Y é um polinômio do segundo grau, e o instante do choque sai
exato. A normal do choque é −∇Y/|∇Y|. O grão chega com a velocidade que tem naquele instante, e volta com a de core/cfd/ricochete.py. Um grão
menor que a distância entre as duas paredes bate na da malha.
Depois de um choque o passo não é maior que o tempo de o grão voltar à parede. Nem um passo nem o tempo entre dois contatos são menores que
PASSO_MINIMO, e metade dele, do passo que a célula dá: T cai a zero na parede e encurtaria o passo sem fim. Nesse tempo o grão anda um centésimo da
célula, e pode afundar um pouco na parede; o contato seguinte põe-no de volta encostado nela.

O GRÃO QUE ESCORREGA. O que o fluido ou o peso apertam contra a parede, e na parede de fora de uma curva qualquer um, dá saltos cada vez menores:
infinitos num tempo que acaba. Daí em diante ele anda encostado nela, com o ângulo do choque zero. Se cada contato dessa conta fosse um choque, o
desgaste e a velocidade que ele perde dependeriam de quantos cabem num passo; com e_t < 1 o grão pararia na parede. Por isso o contato que vem depois
de um salto rente não é um choque: só tira ao grão a velocidade contra a parede, e ele segue por ela em passos ESCORREGANDO. O salto é rente quando a
superfície do grão não se afasta da parede mais que o maior destes dois: o vão entre a parede lisa e a face plana da malha, em que não se sabe se ele
está encostado ou não, e RENTE (core/cfd/meio_do_grao.py) do raio dele. É um choque, com o ângulo que tiver, quando a parede vira mais de QUINA entre
um contato e o outro, na boca de um cone ou num canto. Um contato com menos de RASANTE também é de quem escorrega: nenhuma parede é plana a menos
disso, nem a desta conta numa malha grossa, e o desgaste dele não chega a um centésimo do de um choque de frente. Numa parede áspera ninguém
escorrega: cada contato o joga para cima.

O grão que partiria com a superfície dentro da parede parte encostado nela: é onde uma esfera do tamanho dele cabe.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, fields
from typing import NamedTuple

import numpy as np

from core.cfd import flutuacao, impactos, ricochete, sorteio, tetraedros
from core.cfd.impactos import Chegadas, Impactos
from core.cfd.injecao_areia import Graos
from core.cfd.meio_do_grao import RENTE, Meio, lei
from core.cfd.tetraedros import CENTRO
from core.geometria.malha3d import Ponto3

MASSA_VIRTUAL = 0.5
LOTE = 8192                          # os grãos que se calculam juntos: os arranjos cabem na memória rápida do processador
PASSO_MINIMO = 1.0 / 16.0            # em partes do passo da célula (o docstring do módulo)
DA_MEMORIA = 0.1                     # o maior passo de quem segue o fluido, em partes do tempo em que u' se esquece do que era
ESCORREGANDO = 1.0 / 4.0             # o mesmo, para quem escorrega: numa curva, entre dois contatos ele afunda na parede cerca de 1e-5·D
QUINA = np.radians(1.0)              # numa parede lisa e curva a normal vira menos que isto de um contato ao outro
RASANTE = np.radians(0.1)
CONTAR = 100                         # de quantas em quantas voltas se diz por onde a conta vai
FOLGA = 1.0e-6                       # a menor parte da velocidade com que um grão deixa a face da malha
NO_LUGAR = 1.0e-12                   # o arredondamento de uma coordenada λ, e o da direção de uma velocidade
PARADO = 1.0e-3                      # abaixo desta parte da velocidade do escoamento, o passo não cresce mais


@dataclass(frozen=True)
class Fisica:
    rho: float                       # do fluido [kg/m³]; num que se comprime vale a do lugar (core/cfd/meio_do_grao.Meio.densidade)
    mu: float                        # [Pa·s]
    rho_p: float                     # do grão [kg/m³]
    peso: Ponto3                     # [m/s²]
    turbulencia: bool
    courant: float
    modelo: str                      # o do ricochete (core/cfd/ricochete.py)
    constantes: tuple[float, float]  # (e_n, e_t) do modelo constante
    aspereza: float                  # Δγ [rad]
    u: float                         # a velocidade média do escoamento [m/s]
    idade_maxima: float              # quanto tempo se segue um grão que não sai [s]
    chegada: tuple[int, int]         # as células da primeira camada do alvo, da primeira à que vem depois da última


@dataclass
class _Lote:
    """Os que estão a caminho. O passo de cada um é só dele."""

    numero: np.ndarray
    raio: np.ndarray
    celula: np.ndarray
    tetra: np.ndarray
    lam: np.ndarray                  # (n, 4)
    v: np.ndarray                    # a velocidade desta metade do passo
    antes: np.ndarray                # a do começo do passo
    v_inf: np.ndarray
    tempo: np.ndarray                # m·τ
    s: np.ndarray                    # u'/σ no fim do passo
    turbulenta: np.ndarray           # u', a média no passo
    dela: np.ndarray                 # a parte da velocidade do grão que veio de u'
    memoria: np.ndarray              # T, o menor dos dois; infinito antes do primeiro passo e num escoamento laminar
    passo: np.ndarray                # Δt
    segunda: np.ndarray              # se é a segunda metade do passo
    andou: np.ndarray                # quanto dela já andou, de 0 a 1
    contato: np.ndarray              # há quanto tempo encostou na parede; infinito em quem ainda não encostou
    espera: np.ndarray               # quanto tempo depois do contato outro não pode acontecer
    subiu: np.ndarray                # o mais longe da parede que a superfície dele esteve desde então
    saiu: np.ndarray                 # a velocidade com que saiu do contato
    idade: np.ndarray
    relogio: np.ndarray              # quanto tempo depois do primeiro dos dois instantes do escoamento o passo começa; zero num escoamento parado
    sorteios: np.ndarray             # quantos passos já sorteou
    choques: np.ndarray
    chegou: np.ndarray               # se já entrou no alvo

    def __len__(self) -> int:
        return len(self.numero)

    def ficar(self, quais: np.ndarray) -> None:
        for campo in fields(self):
            setattr(self, campo.name, getattr(self, campo.name)[quais])

    def juntar(self, *outros: _Lote) -> None:
        for campo in fields(self):
            setattr(self, campo.name, np.concatenate([getattr(lote, campo.name) for lote in (self, *outros)]))

    def copia(self, quais: np.ndarray | slice) -> _Lote:
        return _Lote(*(np.array(getattr(self, campo.name)[quais]) for campo in fields(self)))


class _Canto(NamedTuple):
    """O tetraedro de cada grão: os números dos três pontos de fora, os cantos da célula em que estão e as arestas que saem do centro dela."""

    cantos: np.ndarray               # (n, 3)
    pontos: np.ndarray               # (n, 3)
    arestas: np.ndarray              # (n, 3, 3): a segunda dimensão é a do vértice


def _cruz(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    a0, a1, a2, b0, b1, b2 = a[:, 0], a[:, 1], a[:, 2], b[:, 0], b[:, 1], b[:, 2]
    return np.stack([a1 * b2 - a2 * b1, a2 * b0 - a0 * b2, a0 * b1 - a1 * b0], axis=1)


def _ponto(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return a[:, 0] * b[:, 0] + a[:, 1] * b[:, 1] + a[:, 2] * b[:, 2]


def arrasto(re: np.ndarray) -> np.ndarray:
    """C_D·Re_p."""
    return np.where(re > 1000.0, 0.424 * re, 24.0 * (1.0 + np.cbrt(re * re) / 6.0))


class Caminhada:
    """`acompanhar`: chamada com (os números, os lugares, os módulos da velocidade) dos grãos no meio de cada passo, em cada choque e na saída, para
    o desenho."""

    def __init__(self, meio: Meio, fisica: Fisica,
                 acompanhar: Callable[[np.ndarray, np.ndarray, np.ndarray], None] | None = None) -> None:
        self.depois: Meio | None = None                           # o do instante `duracao` depois, num escoamento que muda no tempo
        self.duracao = np.inf
        self.meio, self.fisica, self.tetra, self.acompanhar = meio, fisica, meio.tetra, acompanhar
        self.peso = np.array(fisica.peso)
        self.n_encostadas = len(meio.junto.velocidade)
        self.choques: list[Impactos] = []
        self.entraram: list[Chegadas] = []
        self.ficaram = 0                                          # os que passaram da idade máxima sem sair

    # ---- a corrida ---------------------------------------------------------------------------------------------------------------------------
    def andar(self, graos: Graos, contar: Callable[[int, int], None]) -> None:
        """Leva todos até saírem. `contar` recebe (os que partiram, os que acabaram) de vez em quando."""
        lote, proximo = self._partir(graos, slice(0, LOTE)), min(LOTE, len(graos.numero))
        volta = 0
        while len(lote):
            acabou = self._avancar(lote)
            if acabou.any():
                lote.ficar(~acabou)
            if proximo < len(graos.numero) and 8 * len(lote) <= 7 * LOTE:
                n = min(LOTE - len(lote), len(graos.numero) - proximo)
                lote.juntar(self._partir(graos, slice(proximo, proximo + n)))
                proximo += n
            volta += 1
            if volta % CONTAR == 0:
                contar(proximo, proximo - len(lote))

    def _partir(self, graos: Graos, quais: slice, relogio: np.ndarray | None = None) -> _Lote:
        """`relogio`: o instante em que cada um parte, num escoamento que muda no tempo."""
        numero, celula, v, d = graos.numero[quais], graos.celula[quais].astype(np.int64), graos.velocidade[quais], graos.diametro[quais]
        n = len(numero)
        zeros = np.zeros(n)
        s = sorteio.normais(sorteio.TURBULENCIA, numero, np.zeros(n, dtype=np.int64))[:3].T
        lote = _Lote(numero.copy(), d / 2.0, celula, np.zeros(n, dtype=np.int64), np.full((n, 4), 0.25), v.copy(), v.copy(), v.copy(),
                     np.full(n, np.inf), s, np.zeros((n, 3)), np.zeros((n, 3)), np.full(n, np.inf), zeros.copy(), np.zeros(n, dtype=bool),
                     zeros.copy(), zeros.copy(), zeros.copy(), zeros.copy(), np.zeros((n, 3)), zeros.copy(), zeros.copy(), np.ones(n, dtype=np.int64),
                     np.zeros(n, dtype=np.int64), np.zeros(n, dtype=bool))
        lote.contato[:] = lote.subiu[:] = np.inf
        if relogio is not None:
            lote.relogio[:] = relogio
        todos = np.arange(n)
        self._por(lote, todos, graos.posicao[quais])
        canto, linha = self._canto(lote, todos), self.meio.junto.linhas[lote.celula, 0]
        perto = np.flatnonzero(linha >= 0)
        self._encostar(lote, perto, linha[perto], _Canto(*(x[perto] for x in canto)))
        self._comecar(lote, todos)
        return lote

    def _por(self, lote: _Lote, i: np.ndarray, posicao: np.ndarray) -> None:
        """Leva os grãos `i` a um lugar, pela reta até ele: acha o tetraedro."""
        no_lugar = np.empty((len(lote), 3))
        no_lugar[i] = posicao
        faltam = i
        while len(faltam):
            canto = self._canto(lote, faltam)
            falta = no_lugar[faltam] - self._lugar(lote, faltam, canto)
            d_lam = self._variacao(canto, falta)
            quando, por_onde = _saida(lote.lam[faltam], d_lam)
            # um lugar bem num vértice ou numa aresta está em todos os tetraedros em volta, e o arredondamento o levaria de um a outro sem fim
            fora = (lote.lam[faltam] + d_lam).min(axis=1) < -NO_LUGAR
            lote.lam[faltam] += d_lam * np.where(fora, quando, 1.0)[:, None]
            sai = faltam[fora]
            borda = self._atravessar(lote, sai, por_onde[fora], _Canto(*(x[fora] for x in canto)))
            lote.lam[faltam[~fora]] = np.maximum(lote.lam[faltam[~fora]], 0.0)
            faltam = sai[borda == 0]                        # o arredondamento pode pôr um deles na própria borda
        lote.lam[i] /= lote.lam[i].sum(axis=1, keepdims=True)

    def _encostar(self, lote: _Lote, i: np.ndarray, linha: np.ndarray, canto: _Canto) -> None:
        """Põe a um raio da parede da `linha` o centro de quem está mais perto dela que isso."""
        falta = lote.raio[i] - self._altura(linha, canto, lote.lam[i])
        dentro = np.flatnonzero(falta > NO_LUGAR * lote.raio[i])
        if len(dentro):
            c = _Canto(*(x[dentro] for x in canto))
            normal = self._normal(linha[dentro], c, lote.lam[i[dentro]])
            self._por(lote, i[dentro], self._lugar(lote, i[dentro], c) - falta[dentro, None] * normal)

    # ---- a geometria ---------------------------------------------------------------------------------------------------------------------------
    def _canto(self, lote: _Lote, i: np.ndarray | slice) -> _Canto:
        celula = lote.celula[i]
        cantos = self.tetra.cantos(celula, lote.tetra[i])
        pontos = self.tetra.celulas[celula[:, None], cantos]
        return _Canto(cantos, pontos, self.tetra.pontos[pontos] - self.tetra.centros[celula][:, None])

    def _lugar(self, lote: _Lote, i: np.ndarray | slice, canto: _Canto) -> np.ndarray:
        lam, a = lote.lam[i], canto.arestas
        return self.tetra.centros[lote.celula[i]] + lam[:, 1:2] * a[:, 0] + lam[:, 2:3] * a[:, 1] + lam[:, 3:4] * a[:, 2]

    def _gradientes(self, canto: _Canto) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """∇λ_1, ∇λ_2 e ∇λ_3; o de λ_0 é menos a soma."""
        a, b, c = canto.arestas[:, 0], canto.arestas[:, 1], canto.arestas[:, 2]
        bc = _cruz(b, c)
        det = 1.0 / _ponto(a, bc)[:, None]
        return bc * det, _cruz(c, a) * det, _cruz(a, b) * det

    def _variacao(self, canto: _Canto, caminho: np.ndarray) -> np.ndarray:
        um, dois, tres = (_ponto(g, caminho) for g in self._gradientes(canto))
        return np.stack([-(um + dois + tres), um, dois, tres], axis=1)

    def _atravessar(self, lote: _Lote, i: np.ndarray, por_onde: np.ndarray, canto: _Canto) -> np.ndarray:
        """Passa os grãos `i` pela face oposta ao vértice `por_onde`. Devolve o que há do outro lado de quem chegou à borda (core/cfd/tetraedros.py),
        e 0 para os outros; os da borda ficam onde estão."""
        t, celula, tetra = self.tetra, lote.celula[i], lote.tetra[i]
        para_fora = por_onde == 0
        vizinha = t.vizinhas[celula, tetra // 2]
        borda = np.where(para_fora & (vizinha < 0), vizinha, 0)
        nova_celula = np.where(para_fora & (vizinha >= 0), vizinha, celula)
        novo = np.where(para_fora, t.do_outro[celula, tetra], tetraedros.AO_LADO[t.paridades[celula], tetra, np.maximum(por_onde - 1, 0)])
        lam = lote.lam[i]
        lam[np.arange(len(i)), por_onde] = 0.0
        vao = np.flatnonzero(borda == 0)
        nova_celula, novo = nova_celula[vao], novo[vao]
        pontos = t.celulas[nova_celula[:, None], t.cantos(nova_celula, novo)]
        passada = np.empty((len(vao), 4))
        passada[:, 0] = lam[vao, 0]
        iguais = pontos[:, :, None] == canto.pontos[vao][:, None, :]
        for j in range(3):
            passada[:, j + 1] = (lam[vao, 1:] * iguais[:, j]).sum(axis=1)
        lote.lam[i] = lam
        quem = i[vao]
        lote.celula[quem], lote.tetra[quem], lote.lam[quem] = nova_celula, novo, passada / passada.sum(axis=1, keepdims=True)
        do_alvo, depois = self.fisica.chegada
        entra = quem[(nova_celula >= do_alvo) & (nova_celula < depois) & ~lote.chegou[quem]]
        if len(entra):
            lote.chegou[entra] = True
            self.entraram.append(Chegadas(lote.numero[entra], self._lugar(lote, entra, self._canto(lote, entra)),
                                          np.sqrt(_ponto(lote.v[entra], lote.v[entra]))))
        return borda

    # ---- os campos -----------------------------------------------------------------------------------------------------------------------------
    def _misturar(self, par: tuple[np.ndarray, np.ndarray], celula: np.ndarray, canto: _Canto, lam: np.ndarray) -> np.ndarray:
        nos_pontos, nos_centros = par
        saida = lam[:, :1] * nos_centros[celula]
        for j in range(3):
            saida += lam[:, j + 1:j + 2] * nos_pontos[canto.pontos[:, j]]
        return saida

    def _altura(self, linha: np.ndarray, canto: _Canto, lam: np.ndarray) -> np.ndarray:
        """Y em cima da parede da `linha`."""
        return _acima(*self._da_parede(linha, canto), lam)

    def _normal(self, linha: np.ndarray, canto: _Canto, lam: np.ndarray) -> np.ndarray:
        """−∇Y/|∇Y|."""
        y, curva = self._da_parede(linha, canto)
        for k, (p, q) in enumerate(_PARES):
            y[:, p] += lam[:, q] * curva[:, k]
            y[:, q] += lam[:, p] * curva[:, k]
        subida = sum((y[:, j + 1] - y[:, 0])[:, None] * g for j, g in enumerate(self._gradientes(canto)))
        return -subida / np.sqrt(_ponto(subida, subida))[:, None]

    def _da_parede(self, linha: np.ndarray, canto: _Canto) -> tuple[np.ndarray, np.ndarray]:
        """(os y_i, (n, 4), os seis (n_j − n_i)·(x_j − x_i)/2 na ordem de `_PARES`)."""
        junto = self.meio.junto
        y = np.empty((len(linha), 4))
        y[:, 0], y[:, 1:] = junto.altura[linha, CENTRO], junto.altura[linha[:, None], canto.cantos]
        n0 = junto.normal[linha, CENTRO]
        n = junto.normal[linha[:, None], canto.cantos] - n0[:, None]
        a, curva = canto.arestas, np.empty((len(linha), 6))
        for j in range(3):
            curva[:, j] = _ponto(n[:, j], a[:, j])
        for k, (p, q) in enumerate(((0, 1), (0, 2), (1, 2)), 3):
            curva[:, k] = _ponto(n[:, q] - n[:, p], a[:, q] - a[:, p])
        return y, curva / 2.0

    def _no_instante(self, valor: Callable[[Meio], np.ndarray], instante: np.ndarray) -> np.ndarray:
        """O `valor` do escoamento em cada `instante`, entre os dois de que se sabe, em linha reta."""
        antes = valor(self.meio)
        return antes if self.depois is None else antes + (instante / self.duracao)[:, None] * (valor(self.depois) - antes)

    def _velocidade(self, meio: Meio, celula: np.ndarray, canto: _Canto, lam: np.ndarray) -> np.ndarray:
        """A média do fluido."""
        saida = self._misturar(meio.velocidade, celula, canto, lam)
        junto = meio.junto
        linha = junto.linhas[celula]
        perto = np.flatnonzero((linha[:, 0] >= 0) & (linha[:, 0] < self.n_encostadas))
        if len(perto):
            f = linha[perto, 0]
            c, w = _Canto(*(x[perto] for x in canto)), lam[perto]
            u, n = (w[:, :1] * tudo[f, CENTRO] + w[:, 1:2] * tudo[f, c.cantos[:, 0]] + w[:, 2:3] * tudo[f, c.cantos[:, 1]]
                    + w[:, 3:4] * tudo[f, c.cantos[:, 2]] for tudo in (junto.velocidade, junto.normal))
            razao = np.maximum(self._altura(f, c, w), 0.0) / junto.altura[f, CENTRO]
            contra = (_ponto(u, n) / _ponto(n, n))[:, None] * n
            u = (u - contra) * lei(razao, junto.excesso[f], junto.lam[f])[:, None] + contra * razao[:, None]
            outra = linha[perto, 1]
            no_canto = np.flatnonzero((outra >= 0) & (outra < self.n_encostadas))
            if len(no_canto):
                f = outra[no_canto]
                razao = np.maximum(self._altura(f, _Canto(*(x[no_canto] for x in c)), w[no_canto]), 0.0) / junto.altura[f, CENTRO]
                u[no_canto] *= lei(razao, junto.excesso[f], junto.lam[f])[:, None]
            saida[perto] = u
        return saida

    # ---- o passo -------------------------------------------------------------------------------------------------------------------------------
    def _comecar(self, lote: _Lote, i: np.ndarray, contra: np.ndarray | None = None, escorrega: np.ndarray | None = None) -> None:
        """Um passo novo. `contra`: a normal da parede em que o grão acabou de encostar; `escorrega`: se ele escorrega por ela."""
        por_celula, v = self.tetra.por_celula[lote.celula[i]], lote.v[i]
        f = self.fisica
        ritmo, muda = (np.max([np.abs(_ponto(por_celula[:, j], u)) for j in range(3)], axis=0) for u in (v, lote.v_inf[i] - v))
        ritmo = np.maximum(ritmo, PARADO * f.u * np.abs(por_celula).max(axis=(1, 2)))
        # o maior Δt com ritmo·Δt + muda·Δt·min(1, Δt/(m·τ)) até `courant`
        da_celula = np.maximum(f.courant / (ritmo + muda), 2.0 * f.courant / (ritmo + np.sqrt(ritmo ** 2 + 4.0 * f.courant * muda / lote.tempo[i])))
        menor = da_celula * (PASSO_MINIMO if escorrega is None else np.where(escorrega, ESCORREGANDO, PASSO_MINIMO))
        passo = np.minimum(da_celula, DA_MEMORIA * (lote.memoria[i] + lote.tempo[i]))
        if contra is not None:
            aperta = _ponto(lote.v_inf[i] - v, contra) / lote.tempo[i]
            sobe = -_ponto(v, contra)
            volta = np.divide(2.0 * sobe, aperta, out=np.full(len(i), np.inf), where=aperta > 0.0)
            passo = np.minimum(passo, np.maximum(volta, menor))
            lote.contato[i], lote.espera[i], lote.subiu[i], lote.saiu[i] = 0.0, menor / 2.0, 0.0, v
        if self.depois is not None:                               # cada passo acaba antes do segundo instante, ou nele
            passo = np.minimum(passo, np.maximum(self.duracao - lote.relogio[i], 0.0))
        lote.passo[i] = passo
        lote.antes[i] = lote.v[i]
        lote.segunda[i], lote.andou[i] = False, 0.0

    def _forcas(self, lote: _Lote, i: np.ndarray, canto: _Canto, quanto: np.ndarray, andado: np.ndarray) -> np.ndarray:
        """A velocidade dos grãos `i` depois de um tempo `quanto` com os campos do lugar em que eles estão, a que chegaram num tempo `andado` desde o
        começo do passo; guarda u', v∞ e m·τ."""
        f, celula, lam, v, instante = self.fisica, lote.celula[i], lote.lam[i], lote.v[i], lote.relogio[i] + andado
        media = self._no_instante(lambda meio: self._velocidade(meio, celula, canto, lam), instante)
        d = 2.0 * lote.raio[i]
        rho = f.rho if self.meio.densidade is None else \
            self._no_instante(lambda meio: self._misturar(meio.densidade, celula, canto, lam), instante)[:, 0]
        por_tau = 0.75 * f.mu / (f.rho_p * d * d)
        do_re, razao = rho * d / f.mu, rho / f.rho_p
        massa = 1.0 + MASSA_VIRTUAL * razao
        if f.turbulencia and self.meio.turbulencia is not None:
            self._sortear(lote, i, canto, media, por_tau, do_re, massa, quanto, instante)
        u = media + lote.turbulenta[i]
        aceleracao = self._no_instante(lambda meio: self._misturar(meio.aceleracao, celula, canto, lam), instante)
        por_eixo = razao if self.meio.densidade is None else razao[:, None]
        fora = self.peso * (1.0 - por_eixo) + por_eixo * (1.0 + MASSA_VIRTUAL) * aceleracao

        def solucao(vista: np.ndarray, tempo: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
            relativa = u - vista
            um_tau = por_tau * arrasto(do_re * np.sqrt(_ponto(relativa, relativa)))
            v_inf = u + fora / um_tau[:, None]
            m_tau = massa / um_tau
            return v_inf + (v - v_inf) * np.exp(-tempo / m_tau)[:, None], v_inf, m_tau

        no_meio, _v, _t = solucao(v, quanto / 2.0)
        nova, lote.v_inf[i], lote.tempo[i] = solucao(no_meio, quanto)
        return nova

    def _sortear(self, lote: _Lote, i: np.ndarray, canto: _Canto, media: np.ndarray, por_tau: np.ndarray, do_re: np.ndarray,
                 massa: float | np.ndarray, quanto: np.ndarray, instante: np.ndarray) -> None:
        """Leva s um tempo `quanto` adiante e guarda u', a média dele nesse tempo (core/cfd/flutuacao.py)."""
        celula, lam = lote.celula[i], lote.lam[i]
        k, escala = np.maximum(self._no_instante(lambda meio: self._misturar(meio.turbulencia, celula, canto, lam), instante), 0.0).T
        sigma, s = np.sqrt(2.0 * k / 3.0), lote.s[i]
        # ∇k: k varia em linha reta dentro do tetraedro. ∇σ = ∇k/(3·σ)
        gradientes = self._gradientes(canto)

        def subida(meio: Meio) -> np.ndarray:
            nos_pontos, nos_centros = meio.turbulencia
            return sum((nos_pontos[canto.pontos[:, j], 0] - nos_centros[celula, 0])[:, None] * g for j, g in enumerate(gradientes))

        sobe = self._no_instante(subida, instante)
        sobe = np.divide(sobe, 3.0 * sigma[:, None], out=np.zeros_like(sobe), where=sigma[:, None] > 0.0)
        if self.meio.densidade is not None:                       # σ·∇(ln ρ): o fluido que se comprime tem mais massa onde é mais denso
            def da_densidade(meio: Meio) -> np.ndarray:
                nos_pontos, nos_centros = meio.densidade
                return sum(np.log(nos_pontos[canto.pontos[:, j]] / nos_centros[celula]) * g for j, g in enumerate(gradientes))

            sobe = sobe + sigma[:, None] * self._no_instante(da_densidade, instante)
        agora = media + sigma[:, None] * s - lote.v[i]
        m_tau = massa / (por_tau * arrasto(do_re * np.sqrt(_ponto(agora, agora))))
        w = media - (lote.v[i] - lote.dela[i])
        modulo = np.sqrt(_ponto(w, w))
        eixo = np.divide(w, modulo[:, None], out=np.zeros_like(w), where=modulo[:, None] > 0.0)
        ao_longo, de_lado = flutuacao.tempos(sigma, flutuacao.DO_TEMPO * escala, modulo)
        z = np.stack([sorteio.normais(sorteio.TURBULENCIA, lote.numero[i], lote.sorteios[i], vez)[:3].T for vez in (0, 1)])
        lote.sorteios[i] += 1

        def solucao(partes: np.ndarray, t: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
            r = np.divide(quanto, t, out=np.full(len(t), np.inf), where=t > 0.0)[:, None]
            return flutuacao.passo(partes[0], partes[1] * (t * t / (t + m_tau))[:, None], r, partes[2:])

        tudo = np.stack([s, sobe, z[0], z[1]])
        do_eixo = _ponto(tudo.reshape(-1, 3), np.tile(eixo, (4, 1))).reshape(4, -1, 1)
        fim_eixo, media_eixo = solucao(do_eixo, ao_longo)
        fim, no_passo = solucao(tudo - do_eixo * eixo, de_lado)
        lote.s[i] = fim + fim_eixo * eixo
        lote.turbulenta[i] = sigma[:, None] * (no_passo + media_eixo * eixo)
        lote.memoria[i] = de_lado

    def _avancar(self, lote: _Lote) -> np.ndarray:
        """Cada grão anda até a próxima coisa que lhe acontece: sair do tetraedro, bater ou acabar a metade do passo. Devolve quem acabou."""
        canto = self._canto(lote, slice(None))
        falta = lote.passo / 2.0 * (1.0 - lote.andou)
        caminho = lote.v * falta[:, None]
        d_lam = self._variacao(canto, caminho)
        quando, por_onde = _saida(lote.lam, d_lam)
        quando = np.minimum(quando, 1.0)
        livre = np.divide(lote.espera - lote.contato, falta, out=np.zeros(len(lote)), where=lote.contato < lote.espera)
        bate, longe = np.full(len(lote), -1, dtype=np.int64), np.full(len(lote), np.inf)
        for coluna in (0, 1):
            linha = self.meio.junto.linhas[lote.celula, coluna]
            perto = np.flatnonzero(linha >= 0)
            if len(perto):
                da_parede = self._da_parede(linha[perto], _Canto(*(x[perto] for x in canto)))
                longe[perto] = np.minimum(longe[perto], _acima(*da_parede, lote.lam[perto]) - lote.raio[perto])
                desde = livre[perto]
                antes = desde + _quando_bate(*da_parede, lote.lam[perto] + d_lam[perto] * desde[:, None], d_lam[perto], lote.raio[perto])
                primeiro = antes <= quando[perto]
                quem = perto[primeiro]
                quando[quem], bate[quem] = antes[primeiro], linha[quem]
        lote.subiu = np.maximum(lote.subiu, longe)
        lote.lam += d_lam * quando[:, None]
        lote.andou += quando * (1.0 - lote.andou)
        lote.contato += quando * falta
        acabou = np.zeros(len(lote), dtype=bool)
        batem = bate >= 0
        inteiro = ~batem & (quando >= 1.0)
        sai = np.flatnonzero(~batem & ~inteiro)
        if len(sai):
            borda = self._atravessar(lote, sai, por_onde[sai], _Canto(*(x[sai] for x in canto)))
            fora = (borda == tetraedros.ENTRADA) | (borda == tetraedros.SAIDA)
            acabou[sai[fora]] = True
            self._mostrar(lote, sai[fora], _Canto(*(x[sai[fora]] for x in canto)))
            na_malha = borda <= tetraedros.PAREDE                # um grão pequeno na barriga de uma face curva
            quem = sai[na_malha]
            bate[quem] = tetraedros.PAREDE - borda[na_malha]
        quem = np.flatnonzero(bate >= 0)
        if len(quem):
            lote.lam[quem] = np.maximum(lote.lam[quem], 0.0)
            self._bater(lote, quem, bate[quem], ~batem[quem], _Canto(*(x[quem] for x in canto)))
        quem = np.flatnonzero(inteiro)
        if len(quem):
            lote.lam[quem] = np.maximum(lote.lam[quem], 0.0)
            segunda = lote.segunda[quem]
            acabam, no_meio = quem[segunda], quem[~segunda]
            if len(no_meio):
                c = _Canto(*(x[no_meio] for x in canto))
                lote.v[no_meio] = self._forcas(lote, no_meio, c, lote.passo[no_meio], lote.passo[no_meio] / 2.0)
                lote.segunda[no_meio], lote.andou[no_meio] = True, 0.0
                self._mostrar(lote, no_meio, c)
            if len(acabam):
                self._passar_o_tempo(lote, acabam, lote.passo[acabam])
                self._comecar(lote, acabam)
        velhos = ~acabou & (lote.idade > self.fisica.idade_maxima)
        self.ficaram += int(velhos.sum())
        return acabou | velhos

    def _passar_o_tempo(self, lote: _Lote, i: np.ndarray, quanto: np.ndarray) -> None:
        lote.idade[i] += quanto
        if self.depois is not None:
            lote.relogio[i] += quanto
        lote.dela[i] = lote.turbulenta[i] + (lote.dela[i] - lote.turbulenta[i]) * np.exp(-quanto / lote.tempo[i])[:, None]

    # ---- o choque ------------------------------------------------------------------------------------------------------------------------------
    def _bater(self, lote: _Lote, i: np.ndarray, linha: np.ndarray, na_malha: np.ndarray, canto: _Canto) -> None:
        """`linha`: a da parede (core/cfd/meio_do_grao.Junto); `na_malha`: os que chegaram à face plana da malha antes de Y = d/2."""
        lam, segunda, antes = lote.lam[i], lote.segunda[i], lote.antes[i]
        tempo = lote.passo[i] / 2.0 * (lote.andou[i] + segunda)
        v = lote.v_inf[i] + (antes - lote.v_inf[i]) * np.exp(-tempo / lote.tempo[i])[:, None]
        primeira = np.flatnonzero(~segunda)
        if len(primeira):
            v[primeira] = self._forcas(lote, i[primeira], _Canto(*(x[primeira] for x in canto)), tempo[primeira], tempo[primeira])
        normal = self._normal(linha, canto, lam)
        f, contra, modulo = self.fisica, _ponto(v, normal), np.sqrt(_ponto(v, v))
        encosta = contra > NO_LUGAR * modulo                                                # quem corre rente a ela não bate
        saiu = lote.saiu[i]
        logo = ((lote.subiu[i] <= np.maximum(self.meio.junto.vao[linha], RENTE * lote.raio[i]))
                & (_ponto(saiu, normal) <= QUINA * np.sqrt(_ponto(saiu, saiu))))
        escorrega = encosta & (logo | (contra <= RASANTE * modulo)) & (f.aspereza == 0.0)
        v[escorrega] -= contra[escorrega, None] * normal[escorrega]
        bate = np.flatnonzero(encosta & ~escorrega)
        quem = i[bate]
        altura = np.maximum(self._altura(linha, canto, lam), 0.0)
        lugar = self._lugar(lote, i, canto)
        contra = contra[bate]
        ao_longo = v[bate] - contra[:, None] * normal[bate]
        self.choques.append(Impactos(lote.numero[quem], self.meio.junto.face[linha[bate]], (lugar + altura[:, None] * normal)[bate],
                                     np.sqrt(_ponto(v[bate], v[bate])), np.arctan2(contra, np.sqrt(_ponto(ao_longo, ao_longo)))))
        v[bate] = ricochete.voltar(f.modelo, v[bate], normal[bate], f.constantes, f.aspereza, lote.numero[quem], lote.choques[quem])
        lote.choques[quem] += 1
        if na_malha.any():                                        # a face da malha está para dentro da parede lisa: ninguém passa dela
            para_dentro = -sum(g[na_malha] for g in self._gradientes(canto))
            para_dentro /= np.sqrt(_ponto(para_dentro, para_dentro))[:, None]
            falta = FOLGA * np.sqrt(_ponto(v[na_malha], v[na_malha])) - _ponto(v[na_malha], para_dentro)
            v[na_malha] += np.maximum(falta, 0.0)[:, None] * para_dentro
        lote.v[i] = v
        self._passar_o_tempo(lote, i, tempo)
        for parte in (lote.s, lote.dela):
            parte[i] -= 2.0 * _ponto(parte[i], normal)[:, None] * normal
        self._mostrar(lote, i, canto)
        self._encostar(lote, i, linha, canto)
        self._comecar(lote, i, normal, escorrega)

    def _mostrar(self, lote: _Lote, i: np.ndarray, canto: _Canto) -> None:
        if self.acompanhar is not None and len(i):
            self.acompanhar(lote.numero[i], self._lugar(lote, i, canto), np.sqrt(_ponto(lote.v[i], lote.v[i])))

    def resultado(self) -> Impactos:
        """Os choques de cada grão em seguida, na ordem em que aconteceram."""
        if not self.choques:
            vazio = np.empty(0, dtype=np.int64)
            return Impactos(vazio, vazio, np.empty((0, 3)), np.empty(0), np.empty(0))
        return impactos.juntar_colunas(self.choques).em_ordem()

    def chegadas(self) -> Chegadas:
        """Na ordem dos grãos."""
        if not self.entraram:
            return Chegadas(np.empty(0, dtype=np.int64), np.empty((0, 3)), np.empty(0))
        juntas = impactos.juntar_colunas(self.entraram)
        ordem = np.argsort(juntas.particula)
        return Chegadas(*(getattr(juntas, campo)[ordem] for campo in Chegadas.__dataclass_fields__))


_PARES = ((0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3))


def _curva(a: np.ndarray, b: np.ndarray, curva: np.ndarray) -> np.ndarray:
    """Σ_{i<j} (a_i·b_j + a_j·b_i)·c_ij."""
    return sum((a[:, i] * b[:, j] + a[:, j] * b[:, i]) * curva[:, k] for k, (i, j) in enumerate(_PARES))


def _acima(y: np.ndarray, curva: np.ndarray, lam: np.ndarray) -> np.ndarray:
    """Y, com o que `_da_parede` devolve."""
    return (lam * y).sum(axis=1) + _curva(lam, lam, curva) / 2.0


def _quando_bate(y: np.ndarray, curva: np.ndarray, lam: np.ndarray, d_lam: np.ndarray, raio: np.ndarray) -> np.ndarray:
    """Em que parte do caminho Y desce a `raio`; infinito quando não desce. Um grão que já está encostado, ou um pouco dentro, bate se vai contra a
    parede e não quando se afasta dela; e o que se afasta sem chegar a sair, quando deixa de se afastar."""
    falta = _acima(y, curva, lam) - raio
    ritmo = (d_lam * y).sum(axis=1) + _curva(lam, d_lam, curva)
    dobra = _curva(d_lam, d_lam, curva)                       # Y = raio + falta + ritmo·t + dobra·t²/2
    raiz = ritmo * ritmo - 2.0 * falta * dobra
    por = np.sqrt(np.maximum(raiz, 0.0))
    # a raiz em que Y desce, em cada caso pela conta que não subtrai dois números quase iguais; e quem se afasta sem sair, no alto da subida
    desce = (ritmo < 0.0) | ((ritmo == 0.0) & (dobra < 0.0))
    quando = np.divide(ritmo + por, -dobra, out=np.full(len(raio), np.inf), where=~desce & (dobra < 0.0))
    np.divide(2.0 * falta, por - ritmo, out=quando, where=desce & (falta > 0.0) & (raiz >= 0.0))
    return np.where(desce & (falta <= 0.0), 0.0, quando)


def _saida(lam: np.ndarray, d_lam: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(em que parte do caminho o ponto sai do tetraedro, a face, pelo número do vértice oposto)."""
    quando = np.divide(lam, -d_lam, out=np.full(lam.shape, np.inf), where=d_lam < 0.0)
    por_onde = np.argmin(quando, axis=1)
    return quando[np.arange(len(lam)), por_onde], por_onde
