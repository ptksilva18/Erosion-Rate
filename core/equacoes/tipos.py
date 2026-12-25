"""A CONFERÊNCIA de uma equação sem dado nenhum: a dimensão do que ela dá, se é um número ou um vetor, e em que lugares tem valor. É o que a janela diz
enquanto se escreve, e o que tem de estar certo para a equação se guardar.

UMA VARIÁVEL EM CADA LUGAR. A equação só tem valor onde todas as variáveis dela têm: a interseção dos lugares. Vazia, a equação mistura o que não se encontra,
como a tensão na parede e um resíduo.

DO QUE SAI, o que se pode mostrar: um valor em cada ponto do espaço é um mapa de cores; um que só muda ao longo das iterações ou do tempo é uma curva; e um
que não muda em nenhum dos dois é um número.

O QUE JUNTA MUITOS VALORES NUM SÓ. `average(p, inlet)` é um número do escoamento permanente, o mesmo em todo o campo; nos instantes e nas curvas ela não
entra: seria pôr o permanente no meio deles sem o dizer. `time_average(u.mag)` é o contrário: tira-se da sequência, e fica no lugar dela.

O EXPOENTE de um valor com dimensão tem de ser um número escrito na equação ou uma constante de valor exato, como o n do material, senão não se sabe a
dimensão do resultado.
"""
from __future__ import annotations

import difflib
import enum
from dataclasses import dataclass, replace
from fractions import Fraction

from core.equacoes import unidades
from core.equacoes.catalogo import DOMINIO, FUNCOES, NENHUM, NO_CAMPO, NOS_PONTOS, PAREDE, REGIOES, TODOS, Catalogo, Lugar
from core.equacoes.erros import ErroEquacao
from core.equacoes.sintaxe import Comparacao, Conta, Funcao, Logica, Menos, Nao, No, Nome, Numero, Parte
from core.equacoes.unidades import NENHUMA, Dimensao

EXPOENTE_MAXIMO = 100


class Forma(enum.Enum):
    ESCALAR = "escalar"
    VETOR = "vetor"
    LOGICO = "logico"                    # o que sai de uma comparação


@dataclass(frozen=True)
class Tipo:
    dimensao: Dimensao
    forma: Forma = Forma.ESCALAR
    lugares: frozenset[Lugar] = TODOS
    pontos: frozenset[Lugar] = NENHUM    # aqueles em que muda de um ponto a outro do espaço
    muda: frozenset[Lugar] = NENHUM      # aqueles em que muda ao longo da sequência

    @property
    def numero(self) -> bool:
        """Se é um só em toda parte."""
        return not self.pontos and not self.muda


def conferir(no: No, catalogo: Catalogo) -> Tipo:
    """ErroEquacao no primeiro pedaço que não faz sentido."""
    return _Conferencia(catalogo).de(no)


def da_equacao(no: No, catalogo: Catalogo) -> Tipo:
    """O de uma equação inteira, que tem de dar um número em cada ponto, e não um vetor nem um sim ou não."""
    tipo = conferir(no, catalogo)
    if tipo.forma is Forma.VETOR:
        raise ErroEquacao("resultado_vetor", no.onde)
    if tipo.forma is Forma.LOGICO:
        raise ErroEquacao("resultado_logico", no.onde)
    return tipo


def regiao_de(no: Funcao, catalogo: Catalogo) -> str:
    """A de uma função de região: a que se escreveu ou a que o que está dentro pede."""
    if len(no.argumentos) == 2:
        return no.argumentos[1].nome
    return DOMINIO if Lugar.FLUIDO in conferir(no.argumentos[0], catalogo).lugares else PAREDE


class _Conferencia:
    def __init__(self, catalogo: Catalogo) -> None:
        self.catalogo = catalogo

    def de(self, no: No) -> Tipo:
        match no:
            case Numero():
                return Tipo(no.unidade.dimensao)
            case Nome():
                return self._nome(no)
            case Parte():
                dentro = self.de(no.de)
                if dentro.forma is not Forma.VETOR:
                    raise ErroEquacao("parte_de_escalar", no.onde)
                return replace(dentro, forma=Forma.ESCALAR)
            case Menos():
                return self._numerico(no.de)
            case Nao():
                return self._logico(no.de)
            case Logica():
                return replace(self._juntos(no, self._logico(no.a), self._logico(no.b)), dimensao=NENHUMA, forma=Forma.LOGICO)
            case Comparacao():
                a, b = self.escalar(no.a), self.escalar(no.b)
                self._exigir_mesma(no, a, b)
                return replace(self._juntos(no, a, b), dimensao=NENHUMA, forma=Forma.LOGICO)
            case Conta():
                return self._conta(no)
            case Funcao():
                return self._funcao(no)
        raise TypeError(type(no).__name__)

    # ---- o que se exige -----------------------------------------------------------------------------------------------------
    def _numerico(self, no: No) -> Tipo:
        """Um número ou um vetor."""
        tipo = self.de(no)
        if tipo.forma is Forma.LOGICO:
            raise ErroEquacao("logico_no_lugar", no.onde)
        return tipo

    def escalar(self, no: No) -> Tipo:
        tipo = self._numerico(no)
        if tipo.forma is Forma.VETOR:
            raise ErroEquacao("vetor_no_lugar", no.onde)
        return tipo

    def _vetor(self, no: No) -> Tipo:
        tipo = self._numerico(no)
        if tipo.forma is not Forma.VETOR:
            raise ErroEquacao("escalar_no_lugar", no.onde)
        return tipo

    def _logico(self, no: No) -> Tipo:
        tipo = self.de(no)
        if tipo.forma is not Forma.LOGICO:
            raise ErroEquacao("falta_condicao", no.onde)
        return tipo

    @staticmethod
    def _exigir_mesma(no: No, a: Tipo, b: Tipo) -> None:
        if a.dimensao != b.dimensao:
            raise ErroEquacao("dimensoes", no.onde, a=unidades.escrever(a.dimensao) or "1", b=unidades.escrever(b.dimensao) or "1")

    @staticmethod
    def _juntos(no: No, *tipos: Tipo) -> Tipo:
        """O primeiro deles, nos lugares em que todos têm valor."""
        lugares = frozenset.intersection(*(t.lugares for t in tipos))
        if not lugares:
            raise ErroEquacao("lugares", no.onde)
        return replace(tipos[0], lugares=lugares, pontos=lugares & frozenset().union(*(t.pontos for t in tipos)),
                       muda=lugares & frozenset().union(*(t.muda for t in tipos)))

    # ---- cada espécie --------------------------------------------------------------------------------------------------------
    def _nome(self, no: Nome) -> Tipo:
        v = self.catalogo.get(no.nome)
        if v is None:
            if no.nome in FUNCOES:
                raise ErroEquacao("funcao_sem_argumentos", no.onde, nome=no.nome)
            if no.nome in REGIOES:
                raise ErroEquacao("regiao_solta", no.onde, nome=no.nome)
            self._desconhecido("nome", no, no.nome, [*self.catalogo, *FUNCOES])
        if v.falta:
            raise ErroEquacao("ausente_" + v.falta, no.onde, nome=no.nome)
        return Tipo(v.dimensao, Forma.VETOR if v.vetor else Forma.ESCALAR, v.lugares, NENHUM if v.fixa else v.lugares & NOS_PONTOS, v.muda)

    @staticmethod
    def _desconhecido(chave: str, no: No, nome: str, conhecidos: list[str]) -> None:
        perto = difflib.get_close_matches(nome, conhecidos, 1) or [c for c in conhecidos if c.lower() == nome.lower()][:1]
        onde = (no.onde[0], no.onde[0] + len(nome))
        if perto:
            raise ErroEquacao(chave + "_parecido", onde, nome=nome, perto=perto[0])
        raise ErroEquacao(chave + "_desconhecido", onde, nome=nome)

    def _conta(self, no: Conta) -> Tipo:
        a, b = self._numerico(no.a), self._numerico(no.b)
        if no.sinal in "+-":
            if a.forma is not b.forma:
                raise ErroEquacao("vetor_com_escalar", no.onde)
            self._exigir_mesma(no, a, b)
            return self._juntos(no, a, b)
        if no.sinal == "^":
            return self._potencia(no, a, b)
        if b.forma is Forma.VETOR and (no.sinal == "/" or a.forma is Forma.VETOR):
            raise ErroEquacao("divide_por_vetor" if no.sinal == "/" else "dois_vetores", no.onde)
        forma = Forma.VETOR if Forma.VETOR in (a.forma, b.forma) else Forma.ESCALAR
        dim = a.dimensao * b.dimensao if no.sinal == "*" else a.dimensao / b.dimensao
        return replace(self._juntos(no, a, b), dimensao=dim, forma=forma)

    def _potencia(self, no: Conta, a: Tipo, b: Tipo) -> Tipo:
        for lado, tipo in ((no.a, a), (no.b, b)):
            if tipo.forma is Forma.VETOR:
                raise ErroEquacao("vetor_no_lugar", lado.onde)
        if not b.dimensao.nenhuma:
            raise ErroEquacao("com_dimensao", no.b.onde, unidade=unidades.escrever(b.dimensao))
        juntos = self._juntos(no, a, b)
        if a.dimensao.nenhuma:
            return juntos
        n = self._fracao(no.b)
        if n is None:
            raise ErroEquacao("expoente", no.b.onde)
        return replace(juntos, dimensao=a.dimensao ** n)

    def _funcao(self, no: Funcao) -> Tipo:
        funcao = FUNCOES.get(no.nome)
        if funcao is None:
            if no.nome in self.catalogo:
                raise ErroEquacao("variavel_chamada", no.onde, nome=no.nome)
            self._desconhecido("funcao", no, no.nome, list(FUNCOES))
        menos, mais = funcao.argumentos
        if not menos <= len(no.argumentos) <= mais:
            raise ErroEquacao("argumentos" if menos == mais else "argumentos_entre", no.onde, nome=no.nome, n=menos, mais=mais, dados=len(no.argumentos))
        return getattr(self, "_" + funcao.regra.value)(no)

    def _sem_dimensao(self, no: Funcao) -> Tipo:
        tipo = self.escalar(no.argumentos[0])
        if not tipo.dimensao.nenhuma:
            raise ErroEquacao("com_dimensao", no.argumentos[0].onde, unidade=unidades.escrever(tipo.dimensao))
        return tipo

    def _mesma_dimensao(self, no: Funcao, argumentos: tuple[No, ...]) -> Tipo:
        tipos = [self.escalar(x) for x in argumentos]
        for argumento, tipo in zip(argumentos[1:], tipos[1:]):
            self._exigir_mesma(argumento, tipos[0], tipo)
        return self._juntos(no, *tipos)

    def _mesma(self, no: Funcao) -> Tipo:
        return self._mesma_dimensao(no, no.argumentos)

    def _razao(self, no: Funcao) -> Tipo:
        return replace(self._mesma(no), dimensao=NENHUMA)

    def _raiz(self, no: Funcao) -> Tipo:
        tipo = self.escalar(no.argumentos[0])
        return replace(tipo, dimensao=tipo.dimensao ** Fraction(1, 2))

    def _sinal(self, no: Funcao) -> Tipo:
        return replace(self.escalar(no.argumentos[0]), dimensao=NENHUMA)

    def _escolha(self, no: Funcao) -> Tipo:
        condicao, sim, nao = self._logico(no.argumentos[0]), self._numerico(no.argumentos[1]), self._numerico(no.argumentos[2])
        if sim.forma is not nao.forma:
            raise ErroEquacao("vetor_com_escalar", no.onde)
        self._exigir_mesma(no, sim, nao)
        return self._juntos(no, sim, nao, condicao)

    def _produto(self, no: Funcao) -> Tipo:
        return replace(self._vetorial(no), forma=Forma.ESCALAR)

    def _vetorial(self, no: Funcao) -> Tipo:
        a, b = (self._vetor(x) for x in no.argumentos)
        return replace(self._juntos(no, a, b), dimensao=a.dimensao * b.dimensao)

    def _juntar(self, no: Funcao) -> Tipo:
        return replace(self._mesma(no), forma=Forma.VETOR)

    def _derivada(self, no: Funcao) -> Tipo:
        dentro = self.escalar(no.argumentos[0]) if no.nome == "grad" else self._vetor(no.argumentos[0])
        if not NO_CAMPO <= dentro.lugares:
            raise ErroEquacao("derivada_do_que", no.argumentos[0].onde, nome=no.nome)
        return Tipo(dentro.dimensao / unidades.dimensao(m=1), Forma.ESCALAR if no.nome == "div" else Forma.VETOR, NO_CAMPO, dentro.pontos & NO_CAMPO)

    def _na_regiao(self, no: Funcao) -> Tipo:
        dentro = self.escalar(no.argumentos[0])
        if not dentro.lugares & NO_CAMPO:
            raise ErroEquacao("regiao_do_que", no.argumentos[0].onde, nome=no.nome)
        if len(no.argumentos) == 2:
            pedida = no.argumentos[1]
            if not isinstance(pedida, Nome) or pedida.nome not in REGIOES:
                raise ErroEquacao("regiao", pedida.onde, nome=no.nome, regioes=", ".join(REGIOES))
            if REGIOES[pedida.nome] not in dentro.lugares:
                raise ErroEquacao("regiao_sem_valor", no.onde, regiao=pedida.nome)
        medida = {Lugar.FLUIDO: 3}.get(REGIOES[regiao_de(no, self.catalogo)], 2) if no.nome == "integral" else 0
        return Tipo(dentro.dimensao * unidades.dimensao(m=medida), Forma.ESCALAR, NO_CAMPO)

    def _na_sequencia(self, no: Funcao) -> Tipo:
        dentro = self.escalar(no.argumentos[0])
        if not dentro.muda:
            raise ErroEquacao("sequencia_do_que", no.argumentos[0].onde, nome=no.nome)
        return replace(dentro, lugares=dentro.muda, pontos=dentro.pontos & dentro.muda, muda=NENHUM)

    def _fracao(self, no: No) -> Fraction | None:
        """O valor exato de uma conta só com números sem unidade e constantes de valor exato; None quando ela tem outra coisa ou passa de EXPOENTE_MAXIMO."""
        match no:
            case Numero() if no.unidade.dimensao.nenhuma and no.unidade.fator == 1.0:
                n = Fraction(no.escrito)
            case Nome():
                n = self.catalogo[no.nome].exato
            case Menos():
                n = self._fracao(no.de)
                n = None if n is None else -n
            case Conta() if no.sinal in "+-*/":
                a, b = self._fracao(no.a), self._fracao(no.b)
                if a is None or b is None or (no.sinal == "/" and b == 0):
                    return None
                n = {"+": lambda: a + b, "-": lambda: a - b, "*": lambda: a * b, "/": lambda: a / b}[no.sinal]()
            case _:
                return None
        return n if n is not None and abs(n) <= EXPOENTE_MAXIMO else None
