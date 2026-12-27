# remember.md — as armadilhas e as regras do topo

> ⛔ **Toda sessão começa lendo ESTE arquivo INTEIRO e `docs/DECISOES.md` INTEIRO**, antes de qualquer escrita.
> Sessão que não leu não começa. As regras do topo valem **durante a sessão inteira**; o relatório final presta
> contas de cada uma (cumprida — ou violada, e por quê).

## As regras do topo

1. **W8 — prompt enviado = prompt 100 % feito.** Nada se corta; nada volta como pergunta. A ambiguidade prevista
   está decidida no prompt; a imprevista segue o **caminho conservador declarado (W5)** e o item conta FEITO, com a nota.
2. **O oráculo primeiro.** Hierarquia: o dado medido do domínio > a referência externa (o sistema/cliente de
   referência) > a literatura. **Passo #0 de qualquer frente: confirmar a premissa contra o oráculo antes de propor
   conserto.** ⛔ Nunca calibrar contra o placar; ⛔ nenhum fator de ajuste.
3. **Pela tela.** Conserto que muda número na tela confere-se pelo caminho da tela: a régua abre a janela
   principal real (*offscreen*), carrega o arquivo, faz os gestos do usuário e lê o que a tela mostra. Régua verde
   só no caminho do motor NÃO é pronto.
4. **O vigia.** Toda corrida de suíte por `scripts/roda_suite.py` — sem exceção. ⛔ `pytest` solto; ⛔ duas
   corridas ao mesmo tempo; ⛔ ler ou editar ao lado de uma corrida (só o status do vigia).
5. **A catraca.** `python scripts/catraca.py verificar` antes de CADA commit de código; PROVA, VERSÃO ou
   REFERÊNCIA — nunca número mudando calado. DERIVA (o número mudou sem nenhum arquivo vigiado mudar) investiga-se
   ANTES de tudo: uma biblioteca, a plataforma, um não-determinismo.
6. **Evidência.** Todo gate numérico imprime o VALOR e o CAMINHO da base; «exit 0» não é evidência; todo
   comparador imprime quantas folhas comparou e tem controle positivo (perturbado, ele acusa); «idêntico» sobre
   zero folhas não prova nada.
7. **O acervo é UM arquivo** (`tests/baselines/fixture/`): as réguas fabricam os seus casos a partir dele.
8. **Textos da tela só com nomes** (o nome e o ano de um método; nada de seção de manual ou de SPEC). ⛔ Nome de
   produto comercial no código, na tela e no GitHub — cita-se a literatura original.
9. **Fontes só do disco** (`arquivos/`): uma fonte entra no disco antes de ser usada; ⛔ coeficiente de memória;
   equações e tabelas lidas na página RENDERIZADA. **`grep` é índice, não leitura**; leitura truncada ⇒ declarar e PARAR.
10. **Retomada.** Depois de interrupção ou compactação do contexto — TODA —: re-ler este topo, re-aplicar a R3 e a
    R5 e AUDITAR a parte anterior pelo *transcript* ANTES de qualquer edição.
11. **Git.** Commits LOCAIS; o push é do dono, pelo `scripts/push_gate.ps1`, DEPOIS do RESULTADO do roteiro de UI.
    `git add` arquivo a arquivo (⛔ `-A`, `-f`); `git --no-pager` sempre; Conventional Commits em inglês; uma
    correção de física por commit; UTF-8 sem BOM e LF; ⛔ `Co-Authored-By`.
12. **Arquivos só pela ferramenta de edição.** ⛔ heredoc, `sed -i`, `cat >>`, `printf` ou `python -c` para editar.

## R1–R7 (o rito de cada mudança)

* **R1** — READ-ONLY até o item começar.
* **R2** — a ISCA: o defeito devolvido de propósito, UMA de cada vez, pela ferramenta de edição; a régua tem de
  CAIR (e só ela); desfeita POR CÓPIA, conferida pelo `sha256`.
* **R3** — as réguas que podem mover, NOMEADAS ANTES de cada commit de código (`scripts/r3_alcance.py`) e LIDAS;
  por commit, a suíte sem os pesados; no fim do item, a INTEIRA — ⛔ item fechado sem a suíte inteira sobre o
  estado final dele.
* **R4** — o hash da árvore (`git --no-pager rev-parse HEAD^{tree}`) no início e no fim.
* **R5** — nada ao lado de uma corrida; um nó pendurado ⇒ mata-se a árvore do pytest, nunca o vigia.
* **R6** — depois de um incidente, re-medir TUDO; depois de compactação, a regra 10.
* **R7** — nenhum subagente, nenhum *workflow* paralelo dentro da sessão.

## M1–M5 (o registro)

* **M1** — `[MODELO] <nome>` no início; troca de modelo ⇒ checkpoint; o veredito sob UM modelo.
* **M2** — todo número nasce de SCRIPT salvo (`arquivos/AAMMDD_*.py`), com `sha256`, e a saída vai a um ARQUIVO.
* **M3** — `[CHECKPOINT E<N> OK] <números-chave> · <hora> · <acumulado>` no gesto do commit.
* **M4** — a ambiguidade imprevista segue o W5; nunca bloqueio.
* **M5** — leitura integral, ou a sessão não começa.

## As lições (só se acrescenta: data · a lição · como se aplica)

- 2026-12-17 · a fundação: o método veio de um projeto longo; cada regra acima custou pelo menos uma sessão
  perdida. · Ler o porquê de cada uma em `docs/ARQUITETURA.md` antes de discutir uma exceção.
- 2026-12-17 · a tela declarada do offscreen vai por caminho RELATIVO: o Qt separa os argumentos da plataforma por
  «:», e o «C:» de um caminho do Windows os parte (o Qt aborta ou cai na tela padrão de 800 × 600). · O arnês
  confere a tela aplicada (`conferir_tela`) antes de medir; régua de tela sem esse controle não prova nada.
- 2026-12-17 · uma coleta que falha não pode parecer «0 nós»: o python fora do venv não tem o pytest. · O vigia
  imprime a causa e o caminho do python; «0 nós» é FALHA.
- 2026-12-17 · a régua que só exige «não diminuiu» deixa passar o tamanho fixo. · Toda régua de gesto exige o
  efeito do gesto (diminuir DIMINUI, maximizar CRESCE, restaurar VOLTA) — e a isca prova.
- 2026-12-18 · a dica de tamanho que o Qt dá a uma célula ou a uma caixa cobre o texto no Linux e NÃO no Windows do
  dono (as caixas de escolha, §8 e §9; as colunas, §11): a régua no Fusion passa e o dono vê «…». · Largura que
  não pode cortar texto é medida pelo programa (`gui/widgets/colunas.py`, `CaixaEscolha`) e a régua roda também
  num estilo que imita o defeito (`EstiloComoNoWindows`), com a isca que volta à dica do Qt.
- 2026-12-19 · a régua da legenda que estica (BUGS.md §20 c) passou COM o defeito: com outro número de linhas a
  altura da legenda muda, o Qt manda um tamanho novo e ele esconde o defeito. · Régua de defeito que some com um
  tamanho novo repete o caso com o MESMO tamanho (as mesmas linhas); a isca prova que ela cai.
- 2026-12-19 · a régua `test_properties_do_choke` AFIRMAVA «nenhuma análise de erosão selecionada» com o choke
  selecionado (BUGS.md §24): o texto errado era o comportamento registrado, e a suíte verde o protegia. · Régua que
  afirma um texto de «vazio» confere que o texto diz a verdade sobre a seleção; um tipo de análise sem ramo próprio
  na janela principal cai no ramo do tipo sem desenho, que diz o nome dele.
- 2026-12-19 · o contêiner da nuvem tem `/etc/matplotlib/matplotlibrc` com `figure.dpi` 200 (o Windows do dono usa o
  padrão, 100): as capturas mostravam os textos dos gráficos em dobro e a legenda cortada, que no Windows cabe — e
  escondiam uma legenda que no Windows ficava no limite. · Captura ou medida de gráfico na nuvem roda com
  `MATPLOTLIBRC=<venv>/…/matplotlib/mpl-data/matplotlibrc` no MESMO comando; a largura da legenda mede-se a 100 dpi
  na menor janela (1280 × 800) e nas três línguas.
- 2026-12-21 · a caixa numérica do Qt come a tecla que não entende e segue (BUGS.md §29): num Windows em português,
  `0.2545` virava 25, sem aviso. O débito dizia só «as casas fixas». · Antes de fechar um débito de entrada, medir as
  TECLAS digitadas uma a uma, nos três sistemas (C, en_US, pt_BR), e não só o `setValue`.
- 2026-12-21 · a isca da troca de língua passou pela janela principal, que refaz as abas por outro caminho (BUGS.md
  §33). · Uma peça com o próprio `traduzir` tem régua sozinha, fora da janela principal.
- 2026-12-21 · as réguas do Windows mediam texto sem fonte nenhuma, e a 1.ª versão do conserto só valia fora da corrida
  paralela (BUGS.md §32): os processos filhos herdam as variáveis do principal. · Conserto de arnês confere-se na suíte
  INTEIRA em paralelo, no sistema onde o defeito mora.
- 2026-12-21 · uma entrada nova obrigatória parava a conta do componente que não a usa, por um campo que a tela esconde
  (BUGS.md §36): o domínio a exigia em toda conta. · Entrada nova confere-se nos NOVE componentes, também com o
  componente trocado DEPOIS de ela ser escolhida; quem decide se ela conta é o domínio, e não a janela.
- 2026-12-21 · três desvios contra o oráculo ficaram abertos quatro dias porque a tabela de validação não é da edição que a
  contém (BUGS.md §37). · Um impresso que não sai das equações da própria edição confere-se contra a edição anterior, lida
  na página, antes de procurar o defeito no programa; e o critério é o alcance das entradas impressas, não o do valor
  central.
- 2026-12-22 · a tela escondia o material no tubo reto porque a equação não o usa, e o número do aço saía calado para uma
  linha de GRP (BUGS.md §38): esconder a entrada escondeu a limitação. · Uma entrada que o modelo não lê fica à vista, e um
  aviso diz de que é o número e para que lado ele erra.
- 2026-12-22 · a §37 dizia provada uma causa que era só UMA das explicações (o caso 10). · Antes de escrever «a causa»,
  procurar outra que dê os mesmos números impressos; se houver, escrever «não se determina».
- 2026-12-22 · a leitura e os manuais diziam que o aviso conta para que lado o número erra, e o texto dele não contava
  (BUGS.md §39); a régua conferia a chave do aviso, e não a conclusão. · O que uma leitura promete confere-se contra o TEXTO
  da tela, nas três línguas; e o lado, contra uma conta que use o dado que falta.
- 2026-12-22 · uma régua de alcance deixava quatro entradas no arredondamento e prendia a quinta (o R) no valor exato, sem o
  dizer (BUGS.md §39). · Toda entrada impressa entra na caixa do arredondamento; a que fica fora declara-se no texto.
- 2026-12-27 · o erro do pico de um choke, medido entre os pedaços de uma janela, dizia 5 %, e outra corrida deu 28 % a menos (BUGS.md §55). · Um
  erro medido dentro de uma amostra só não vê o que muda mais devagar do que ela: antes de publicar um número de um escoamento no
  tempo, repetir a corrida com outro número de processos.
