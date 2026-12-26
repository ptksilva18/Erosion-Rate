"""Português: as cores dos campos do CFD na aba Model (gui/desenhos/comandos_cores.py, gui/dialogs/faixa_cores.py)."""
from __future__ import annotations

TEXTOS: dict[str, str] = {
    "ui.cores.botao": "Cores",
    "ui.cores.dica": "As cores do campo: suaves ou uma por célula, a paleta, o número de cores, as linhas da malha, a escala e a faixa de valores",
    "ui.cores.menu": "Cores dos campos do CFD",
    "ui.cores.suave": "Valores suaves",
    "ui.cores.por_celula": "Uma cor por célula",
    "ui.cores.paleta": "Paleta",
    "ui.cores.paleta.azul_vermelho": "Azul a vermelho",
    "ui.cores.paleta.viridis": "Roxo a amarelo (lê-se em preto e branco)",
    "ui.cores.paleta.azul_branco_vermelho": "Azul, branco, vermelho",
    "ui.cores.paleta.cinza": "Cinza",
    "ui.cores.numero": "Número de cores",
    "ui.cores.continua": "Contínuo",
    "ui.cores.linhas": "Linhas da malha",
    "ui.cores.logaritmica": "Escala logarítmica",
    "ui.cores.faixa": "Faixa de valores…",
    "ui.cores.automatica": "Faixa do desenho",
    "ui.cores.janela.titulo": "Faixa de cores",
    "ui.cores.janela.minimo": "Mínimo",
    "ui.cores.janela.maximo": "Máximo",
    "ui.cores.janela.minimo_do_desenho": "O menor do desenho é {valor}",
    "ui.cores.janela.maximo_do_desenho": "O maior do desenho é {valor}",
    "ui.cores.janela.nota": "Sem a marca, vale o do desenho. Um valor fora da faixa leva a cor da ponta mais perto. A escolha é deste desenho e "
                            "guarda-se com a análise; ela não muda conta nenhuma.",
    "ui.cores.janela.ordem": "O máximo tem de ser maior que o mínimo.",
    "ui.cores.janela.logaritmica_positiva": "Na escala logarítmica os dois valores têm de ser maiores que zero.",
    "des.nota.cfd_suave": "As cores passam de uma célula à outra sem degrau: no meio de cada uma está o valor calculado nela, e em cada canto, a "
                          "média das que se encontram nele.",
    "des.nota.cfd_suave_parede": "As cores passam de uma célula à outra sem degrau: no meio de cada uma está o valor calculado nela, em cada canto, "
                                 "a média das que se encontram nele, e na parede a velocidade é zero.",
    "des.nota.cfd_suave_cortadas": "Nas células que o plano corta fora do centro, a cor é a do lugar em que ele passa, entre o valor calculado no "
                                   "centro da célula e a média, em cada canto dela, das que se encontram ali.",
    "des.nota.cfd_por_celula": "Cada célula tem uma cor só, a do valor calculado nela.",
    "des.nota.cfd_faixa_pedida": "A faixa de cores é a que você escolheu: um valor fora dela leva a cor da ponta mais perto.",
    "des.nota.cfd_log": "A escala de cores é logarítmica; um valor igual ou menor que zero leva a primeira cor.",
    "des.nota.cfd_sem_log": "A escala logarítmica pede valores maiores que zero, e este campo não tem nenhum: a escala é linear.",
}
