"""AS EQUAÇÕES DO USUÁRIO na janela principal: as que ele escreveu para a análise de CFD selecionada, a janela em que as escreve, e as contas delas em
segundo plano para as três abas.

    Model       cada equação que muda de um ponto a outro do espaço, desenhada (gui/desenhos/vista_equacoes.py)
    Charts      cada uma que muda com as iterações ou com o tempo (gui/graficos/equacao_cfd.py)
    Results     cada uma, com o número que ela dá (gui/tipos/linhas_equacoes.py)

Elas ficam na análise, fora das entradas (core/parametros_campos.py): escrever uma não muda conta nenhuma nem desatualiza o cálculo.

Uma classe de mistura de gui/main.py (MainWindow), ao lado das outras do CFD, que sabem que escoamento e que erosão valem.
"""
from __future__ import annotations

from collections.abc import Callable, Iterator
from pathlib import Path
from threading import Lock
from typing import Any, TypeVar

from core import analises as an
from core import parametros_campos
from core.analises import Analise
from core.cfd import desenho_equacao, numero_equacao, tempo_disco
from core.cfd.caso_disco import EscoamentoGravado
from core.cfd.dominio import ResultadoCFD
from core.cfd.variaveis import catalogo_cfd, nas_curvas, nos_instantes
from core.cfd.variaveis.malha_lida import MalhaLida
from core.cfd.variaveis.nas_curvas import NasCurvas
from core.cfd.variaveis.no_permanente import NoPermanente
from core.dnv.avisos import ErroEntrada
from core.equacoes import equacao
from core.equacoes.catalogo import Lugar
from core.equacoes.equacao import Conferida, Equacao
from core.equacoes.erros import ErroEquacao
from gui.desenhos.vista_equacoes import EquacoesDoModelo
from gui.dialogs.equacoes import JanelaEquacoes
from gui.graficos import equacao_cfd as grafico
from gui import leitor
from gui.leitor import Leitor, Leitura, Pedido
from gui.servico_cfd import MALHA
from gui.tipos import linhas_equacoes
from gui.widgets.celulas import TradutorDuplo
from idiomas import Tradutor

T = TypeVar("T")
ABA_MODELO, ABA_RESULTADOS, ABA_GRAFICOS = 0, 1, 2                # as do centro da janela principal
Numeros = dict[tuple[str, Lugar], float | ErroEntrada]            # (o nome da equação, de onde sai o número) → ele, ou por que não há


class Aberto:
    """A malha gravada e as variáveis de um escoamento permanente. O desenho e os números, que correm cada um na sua linha de execução, dividem-nas: cada
    arquivo lê-se uma vez, e uma conta de cada vez."""

    def __init__(self, abrir: Callable[[], NoPermanente]) -> None:
        self._abrir, self._tranca = abrir, Lock()
        self._dados: NoPermanente | None = None

    def calcular(self, conta: Callable[[NoPermanente], T]) -> T:
        with self._tranca:
            if self._dados is None:
                self._dados = self._abrir()
            return conta(self._dados)


class EquacoesCFD:
    def _criar_equacoes_cfd(self) -> None:
        self.leitor_equacao, self.leitor_numeros = Leitor(self), Leitor(self)
        self.leitor_equacao.mudou.connect(self.vista_modelo.equacao_andou)
        self.leitor_numeros.mudou.connect(self._numeros_andaram)
        self._aberto: tuple[Any, Aberto] | None = None           # o do último escoamento de que se pediu uma conta
        self.janela_equacoes: JanelaEquacoes | None = None
        self.vista_modelo.botao_equacoes.clicked.connect(lambda _marcado: self.abrir_equacoes())

    def _criar_acao_equacoes(self) -> None:
        self.acao_equacoes = self._acao(lambda: self.abrir_equacoes())
        self.menu_ferramentas.addAction(self.acao_equacoes)

    def _largar_leituras(self) -> None:
        """Os arquivos do CFD vão mudar ou apagar-se: nenhuma leitura fica no meio, nem o que elas leram na memória."""
        for leitor in (self.leitor_instantes, self.leitor_equacao, self.leitor_numeros):
            leitor.esquecer()
        self._aberto = None

    def _malha_a_refazer(self, analise: Analise) -> bool:
        """Se o que o escoamento gravou se está a apagar."""
        trabalho = self.servico_cfd.trabalho
        return trabalho is not None and trabalho.tipo == MALHA and trabalho.ident == analise.id

    def _escoamento_no_disco(self, analise: Analise, conta: ResultadoCFD) -> tuple[Path, EscoamentoGravado] | None:
        """O permanente que vale e que se pode ler."""
        return None if self._malha_a_refazer(analise) else self._que_vale(analise, conta)

    # ---- as da análise ------------------------------------------------------------------------------------------------------------------
    def _conferir(self, analise: Analise, conta: ResultadoCFD) -> list[tuple[Equacao, Conferida | ErroEquacao]]:
        """Cada uma, com o que ela é nesta análise ou por que não serve a ela. `conta`: com malha."""
        catalogo, saida = catalogo_cfd.do_caso(conta), []
        for e in parametros_campos.equacoes_de(analise.campos):
            try:
                saida.append((e, equacao.conferir(e, catalogo)))
            except ErroEquacao as erro:
                saida.append((e, erro))
        return saida

    def chave_das_equacoes(self, analise: Analise) -> Any:
        """Muda quando as abas têm de se refazer por causa delas."""
        return parametros_campos.equacoes_de(analise.campos), self._malha_a_refazer(analise)

    def equacoes_nos_graficos(self, analise: Analise, conta: ResultadoCFD | None) -> tuple[Conferida, ...]:
        if conta is None or conta.malha is None:
            return ()
        return tuple(c for _e, c in self._conferir(analise, conta) if isinstance(c, Conferida))

    # ---- na aba Model ---------------------------------------------------------------------------------------------------------------------
    def equacoes_no_modelo(self, analise: Analise, conta: ResultadoCFD | None) -> EquacoesDoModelo:
        """Os desenhos delas que se podem fazer com o que está no disco."""
        achado = None if conta is None else self._escoamento_no_disco(analise, conta)
        if achado is None:
            return EquacoesDoModelo()
        no_tempo = self.tempo_que_vale(analise, conta)
        desenhos = {parametros_campos.do_desenho(onde, e.nome): (c, onde) for e, c in self._conferir(analise, conta) if isinstance(c, Conferida)
                    for onde in desenho_equacao.desenhos_de(c) if onde != desenho_equacao.INSTANTES or no_tempo is not None}

        def pedir(chave: str) -> Leitura:
            return self._pedir_desenho(analise, conta, achado, *desenhos[chave])
        return EquacoesDoModelo(desenhos, pedir)

    def _aberto_de(self, analise: Analise, conta: ResultadoCFD, achado: tuple[Path, EscoamentoGravado]) -> tuple[Any, Aberto]:
        """(o que o distingue, ele)"""
        pasta, gravado = achado
        chave = pasta, gravado.iteracao, gravado.criada, self.chave_da_erosao(analise, conta), conta.caso, conta.entradas
        if self._aberto is None or self._aberto[0] != chave:
            dados = self.dados_da_erosao(analise, conta)
            mapa = None if dados is None else lambda: dados.mapa()[1]
            self._aberto = chave, Aberto(lambda: NoPermanente(conta, MalhaLida(conta, pasta), pasta, gravado.iteracao, mapa,
                                                              lambda: self._ler_historico(pasta, gravado)))
        return self._aberto

    def _pedir_desenho(self, analise: Analise, conta: ResultadoCFD, achado: tuple[Path, EscoamentoGravado], c: Conferida, onde: str) -> Leitura:
        """ErroEntrada quando os arquivos saíram do lugar."""
        chave, aberto = self._aberto_de(analise, conta, achado)
        catalogo, da_iteracao = catalogo_cfd.do_caso(conta), achado[0] / str(achado[1].iteracao)
        if onde != desenho_equacao.INSTANTES:
            def passos() -> Iterator[Any]:
                aberto.calcular(lambda _dados: None)
                yield None
                yield aberto.calcular(lambda dados: desenho_equacao.do_permanente(conta, dados.malha, c, catalogo, dados, onde))
            return self.leitor_equacao.pedir((chave, c.equacao, onde), lambda: Pedido(2, passos, lambda _k: da_iteracao))
        g = self.tempo_que_vale(analise, conta)
        pastas, tempos = self.quadros_da_janela(analise, conta, g)

        def em_cada_um() -> Iterator[Any]:
            malha = aberto.calcular(lambda dados: dados.malha)
            yield None
            yield from desenho_equacao.dos_instantes(conta, malha, c, catalogo, pastas, tempos)
        return self.leitor_equacao.pedir((chave, c.equacao, onde, g.criada, g.ultimo), lambda: Pedido(
            1 + nos_instantes.leituras(c, catalogo, len(pastas)), em_cada_um,
            lambda k: da_iteracao if k == 0 else pastas[(k - 1) % len(pastas)]))

    # ---- na aba Results --------------------------------------------------------------------------------------------------------------------
    def _pedido_dos_numeros(self, analise: Analise, conta: ResultadoCFD) -> tuple[Any, Pedido]:
        """(o que o distingue, a conta de todos os que se podem tirar do que está no disco)."""
        conferidas = [c for _e, c in self._conferir(analise, conta) if isinstance(c, Conferida)]
        catalogo, constantes = catalogo_cfd.do_caso(conta), catalogo_cfd.constantes(conta)
        achado = self._escoamento_no_disco(analise, conta)
        g = None if achado is None else self.tempo_que_vale(analise, conta)
        chave_aberto, aberto = (None, None) if achado is None else self._aberto_de(analise, conta, achado)
        pasta = self.estado_da_malha(analise, conta).pasta
        contas: dict[tuple[str, Lugar], tuple[Callable[[], float], Path | None]] = {}      # e o arquivo de que cada uma mais depende

        def na_curva(c: Conferida, lugar: Lugar) -> float:
            if lugar is Lugar.ITERACOES:
                dados = NasCurvas(self._ler_historico(*achado), constantes, conta.fluido.por_pressao)
            else:
                du = conta.fluido.d / conta.fluido.u
                dados, _conta = nas_curvas.no_tempo(self._ler_historico_no_tempo(pasta, g), constantes, conta.fluido.por_pressao, conta.entradas.tempo, du,
                                                    g.ultimo * g.quadro)
            return numero_equacao.valor(c, dados, lugar, catalogo)

        for c in conferidas:
            for lugar in numero_equacao.lugares_de(c):
                chave = c.equacao.nome, lugar
                if numero_equacao.e_constante(c.arvore, constantes):
                    contas[chave] = (lambda c=c, lugar=lugar: numero_equacao.valor(c, numero_equacao.SoConstantes(constantes), lugar, catalogo)), None
                elif lugar is Lugar.TEMPO and g is not None:
                    contas[chave] = (lambda c=c, lugar=lugar: na_curva(c, lugar)), pasta / tempo_disco.PASTA
                elif lugar is Lugar.ITERACOES and achado is not None:
                    contas[chave] = (lambda c=c, lugar=lugar: na_curva(c, lugar)), pasta
                elif lugar not in numero_equacao.CURVAS and achado is not None:
                    contas[chave] = ((lambda c=c, lugar=lugar: aberto.calcular(lambda dados: numero_equacao.valor(c, dados, lugar, catalogo))),
                                     pasta / str(achado[1].iteracao))

        def passos() -> Iterator[Numeros | None]:
            prontos: Numeros = {}
            for i, (chave, (conta_dela, arquivo)) in enumerate(contas.items()):
                try:
                    prontos[chave] = conta_dela()
                except Exception as erro:                        # a de outra equação pode dar certo
                    prontos[chave] = leitor.dito(erro, arquivo or pasta)
                yield prontos if i + 1 == len(contas) else None

        return ((conferidas, chave_aberto, None if g is None else (g.criada, g.ultimo), conta.caso, conta.entradas),
                Pedido(len(contas), passos, lambda _k: pasta))

    def _numeros(self, analise: Analise, conta: ResultadoCFD, esperar: bool = False) -> Numeros | ErroEntrada | None:
        """Os da aba Results; None enquanto se calculam. `esperar`: o relatório não os lê a meio."""
        chave, pedido = self._pedido_dos_numeros(analise, conta)
        if pedido.total == 0:
            return {}
        leitura = self.leitor_numeros.pedir(chave, lambda: pedido)
        if esperar and leitura.resultado is None and leitura.erro is None:
            leitura = self.leitor_numeros.esperar()
        return leitura.resultado if leitura.erro is None else leitura.erro

    def secoes_das_equacoes(self, analise: Analise, conta: ResultadoCFD, t: Tradutor, no_relatorio: bool = False) -> dict[str, linhas_equacoes.Linhas]:
        if conta.malha is None or not parametros_campos.equacoes_de(analise.campos):
            return {}
        numeros = self._numeros(analise, conta, esperar=no_relatorio)
        return {t("ui.cfd.sec.equacoes"): linhas_equacoes.linhas(self._conferir(analise, conta), numeros, catalogo_cfd.do_caso(conta), t, no_relatorio)}

    def _numeros_andaram(self) -> None:
        analise = self.selecionada()
        calculo = self.calculo_valido(analise)
        if analise is not None and analise.tipo == an.TIPO_CFD and calculo is not None:
            self.resultados.trocar(self.secoes_das_equacoes(analise, calculo.resultado, TradutorDuplo(self.t)))

    # ---- a janela em que se escrevem ---------------------------------------------------------------------------------------------------------
    def _pode_ter_equacoes(self, analise: Analise | None) -> ResultadoCFD | None:
        """A conta de que saem as variáveis; None quando a análise não as pode ter: não é uma de CFD, não está calculada ou não tem malha."""
        calculo = self.calculo_valido(analise) if analise is not None and analise.tipo == an.TIPO_CFD else None
        return None if calculo is None or calculo.resultado.malha is None else calculo.resultado

    def abrir_equacoes(self) -> None:
        """Tools → CFD equations…, ou o botão da aba Model."""
        analise = self.selecionada()
        conta = self._pode_ter_equacoes(analise)
        if conta is None:
            return
        # a que está à vista na aba Model abre-se escolhida
        a_vista = self.vista_modelo.equacoes.desenhos.get(self.vista_modelo.escolha_desenho.currentData())
        janela = JanelaEquacoes(self.t, parametros_campos.equacoes_de(analise.campos), catalogo_cfd.do_caso(conta),
                                None if a_vista is None else a_vista[0].equacao.nome, self)
        janela.aplicar_fn = lambda: self._guardar_equacoes(analise.id, janela)
        self.janela_equacoes = janela
        janela.open()

    def _guardar_equacoes(self, ident: str, janela: JanelaEquacoes) -> None:
        """O Apply e o OK: elas vão à análise, e a que estava escolhida aparece."""
        analise = self.analise(ident)
        if analise is None:
            return
        campos = parametros_campos.com_equacoes(analise.campos, janela.equacoes(), janela.chamavam_se())
        self._mudar_campos(ident, campos)
        self._mostrar_selecao()
        self._mostrar_equacao(analise, janela.escolhida())

    def _mostrar_equacao(self, analise: Analise, nome: str | None) -> None:
        """Na primeira aba que a mostra."""
        conta = self._pode_ter_equacoes(analise)
        if nome is None or conta is None or analise.id != self.id_selecionado:
            return
        c = next(c for e, c in self._conferir(analise, conta) if e.nome == nome)
        if isinstance(c, Conferida):
            # o mesmo desenho que já se via, se ela o tem
            antes = self.vista_modelo.escolhas["cfd"]
            for onde in sorted(desenho_equacao.desenhos_de(c), key=lambda onde: not antes.startswith(parametros_campos.do_desenho(onde, ""))):
                if self.vista_modelo.escolher_desenho(parametros_campos.do_desenho(onde, nome)):
                    self.abas_centrais.setCurrentIndex(ABA_MODELO)
                    return
            for qual in grafico.GRAFICOS:
                if self.graficos.escolher(grafico.chave(qual, nome)):
                    self.abas_centrais.setCurrentIndex(ABA_GRAFICOS)
                    return
        self.resultados.escolher(self.t("ui.cfd.sec.equacoes"))
        self.abas_centrais.setCurrentIndex(ABA_RESULTADOS)
