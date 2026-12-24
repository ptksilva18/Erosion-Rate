"""As entradas do ESCOAMENTO (dentro das da análise de CFD, a chave «escoamento») e os valores iniciais delas.

  modelo          como a turbulência entra: «automatico» (pelo Reynolds do tubo, core/cfd/fluido.py), «k_omega_sst» ou «laminar»
  rugosidade_um   a rugosidade da parede, em grão de areia equivalente [µm]; zero = parede lisa
  p_bara          a pressão absoluta no domínio [bara], a da entrada dele num fluido que se comprime; num incompressível só entra na conta
                  do Mach (core/cfd/fluido.py). None = a da base, quando ela tem uma (o black oil), e sem ela a conta do Mach não se faz
  residuo         o resíduo inicial abaixo do qual cada equação está resolvida (core/cfd/convergencia.py)
  variacao_pct    quanto cada monitor pode variar na janela, em partes do maior valor dele [%]
  janela          a janela dos monitores [iterações]
  iteracoes       o máximo de iterações de cada corrida; continuar uma que chegou a ele faz outras tantas
  relaxacao_u     a parte da mudança que cada iteração aceita na velocidade,
  relaxacao_p     a mesma parte na pressão, e
  relaxacao_k     na turbulência
  saida_passo_d   quanto a saída se alonga quando o fluido volta por ela [D]
  saida_tentativas  quantas vezes, no máximo; zero = só dizer que o fluido voltou
  fluido          «incompressivel» (a densidade é a da análise de base em toda parte) ou «compressivel» (ela muda com a pressão e a
                  temperatura; core/cfd/mistura_compressivel.py). Num fluido que se comprime contam também:
  t_c             a temperatura na entrada [°C]; None = a da base, quando ela tem uma (o black oil)
  cp_gas          o calor específico do gás a pressão constante [J/(kg·K)]
  c_liquido       o do líquido [J/(kg·K)]
  relaxacao_pc    a parte da mudança que cada iteração aceita na pressão, e
  relaxacao_rho   na densidade; a da energia é a da turbulência, e a da velocidade é a de cima

De onde vêm os valores iniciais da convergência e da relaxação: de cada geometria simulada muito além da parada (BUGS.md §42; a tabela
está em 25.4 do manual técnico). São os monitores que decidem. Só com os resíduos não bastaria: numa curva de parede fina eles já
estão todos abaixo de 1e-3 na iteração 350, com a queda de pressão ainda a andar 3.3 %. Com os monitores a 0.5 % em vez de 0.1 %, uma
curva de R = 0.8·D pararia com a queda de pressão a 1.3 % do valor final. E apertar os resíduos não melhora nada: a 1e-4 os tubos, as
curvas, as reduções e os cordões param na mesma iteração, e um tê cego comum nunca pararia, porque o resíduo da pressão dele fica
entre 2.6e-4 e 3.8e-4 com a pressão a ±0.02 %. A relaxação de 0.7 é a do tê cego: com 0.9 na velocidade a conta dele oscila, e com a
parede fina ele diverge sem relaxação na pressão; na curva, entre 0.7 e 0.9 a queda de pressão muda 0.04 %.

O FLUIDO QUE SE COMPRIME só entra a pedido: uma análise de antes continua a mesma. Os calores específicos do começo são o do metano a 27 °C e a baixa
pressão (35.8 J/(mol·K), 2230 J/(kg·K); Gurvich e outros, 1989, no NIST Chemistry WebBook) e o da água; os do caso são de quem o conhece. As duas
relaxações são as que convergem em toda a prova (BUGS.md §47): num tê cego a Mach 0.2 a conta diverge com a da pressão em 0.7, e também sem a da
densidade; num tubo devagar as duas podiam ser maiores.

O número de processos NÃO está aqui: ele é do computador, e fica nas configurações do programa.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from core.dnv import entradas as en
from core.dnv.avisos import ErroEntrada

AUTOMATICO, K_OMEGA_SST, LAMINAR = "automatico", "k_omega_sst", "laminar"
MODELOS = (AUTOMATICO, K_OMEGA_SST, LAMINAR)
INCOMPRESSIVEL, COMPRESSIVEL = "incompressivel", "compressivel"
FLUIDOS = (INCOMPRESSIVEL, COMPRESSIVEL)
# (a chave: o mínimo, o máximo)
FAIXAS = {"rugosidade_um": (0.0, 1.0e4), "p_bara": (0.01, 1.0e4), "residuo": (1.0e-10, 0.1), "variacao_pct": (1.0e-6, 10.0),
          "relaxacao_u": (0.05, 1.0), "relaxacao_p": (0.05, 1.0), "relaxacao_k": (0.05, 1.0), "saida_passo_d": (0.5, 100.0),
          "t_c": (-200.0, 1000.0), "cp_gas": (100.0, 2.0e4), "c_liquido": (100.0, 2.0e4), "relaxacao_pc": (0.01, 1.0),
          "relaxacao_rho": (1.0e-3, 1.0)}
OPCIONAIS = ("p_bara", "t_c")
DO_COMPRESSIVEL = ("fluido", "t_c", "cp_gas", "c_liquido", "relaxacao_pc", "relaxacao_rho")
INTEIROS = {"janela": (10, 10_000), "iteracoes": (50, 1_000_000), "saida_tentativas": (0, 20)}
CHAVES = ("modelo", "fluido", *FAIXAS, *INTEIROS)


@dataclass(frozen=True)
class CasoEscoamento:
    modelo: str = AUTOMATICO
    rugosidade_um: float = 0.0
    p_bara: float | None = None
    residuo: float = 1.0e-3
    variacao_pct: float = 0.1
    relaxacao_u: float = 0.7
    relaxacao_p: float = 0.7
    relaxacao_k: float = 0.7
    saida_passo_d: float = 5.0
    janela: int = 100
    iteracoes: int = 3000
    saida_tentativas: int = 2
    fluido: str = INCOMPRESSIVEL
    t_c: float | None = None
    cp_gas: float = 2230.0
    c_liquido: float = 4180.0
    relaxacao_pc: float = 0.3
    relaxacao_rho: float = 0.05

    @property
    def rugosidade(self) -> float:
        """[m]"""
        return self.rugosidade_um * 1.0e-6

    @property
    def variacao(self) -> float:
        """Em fração."""
        return self.variacao_pct / 100.0

    @property
    def criterios(self) -> tuple[float, float, int]:
        """Os da convergência, como o registro do caso os guarda (core/cfd/caso_disco.py)."""
        return self.residuo, self.variacao_pct, self.janela

    def para_dict(self) -> dict[str, Any]:
        return asdict(self)


def validar(bruto: Any) -> CasoEscoamento:
    """As entradas guardadas (JSON) → CasoEscoamento, ou ErroEntrada com o campo e o motivo."""
    if not isinstance(bruto, dict):
        raise ErroEntrada("erro.analise.opcao", campo="escoamento", valor=type(bruto).__name__)
    do_comeco = CasoEscoamento().para_dict()                   # um projeto de antes do fluido que se comprime não tem as entradas dele
    bruto = {**{c: do_comeco[c] for c in DO_COMPRESSIVEL}, **bruto}
    en.exatas(bruto, CHAVES)
    lidos: dict[str, Any] = {"modelo": en.opcao(bruto, "modelo", MODELOS), "fluido": en.opcao(bruto, "fluido", FLUIDOS)}
    for chave, (minimo, maximo) in FAIXAS.items():
        if chave in OPCIONAIS and bruto[chave] is None:
            continue
        lidos[chave] = _na_faixa(chave, en.numero(bruto, chave), minimo, maximo)
    for chave, (minimo, maximo) in INTEIROS.items():
        valor = bruto[chave]
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise ErroEntrada("erro.analise.opcao", campo=chave, valor=str(valor))
        lidos[chave] = _na_faixa(chave, valor, minimo, maximo)
    return CasoEscoamento(**lidos)


def _na_faixa(chave: str, valor: Any, minimo: float, maximo: float) -> Any:
    if not minimo <= valor <= maximo:
        raise ErroEntrada("erro.fora_do_dominio", nome=chave, valor=valor, minimo=minimo, maximo=maximo)
    return valor
