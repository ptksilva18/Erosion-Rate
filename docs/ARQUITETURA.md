# A arquitetura — as camadas, onde cada peça entra, e o porquê

## As camadas

| pasta | o que mora ali | a regra |
|---|---|---|
| `core/` | o DOMÍNIO: os modelos, as contas, o arquivo do projeto (`core/projeto.py`), a versão do modelo | ⛔ nenhum import de interface (a régua `tests/unit/test_camadas.py` varre pela AST); vigiado pela catraca |
| `gui/` | a interface: `gui/main.py` (a janela principal), `gui/dialogs/` (as janelas), `gui/widgets/` (as peças partilhadas) | ⛔ conta de domínio aqui; uma peça partilhada existe UMA vez |
| `scripts/` | os portões e as ferramentas: o vigia, o push gate, a catraca, o censo, o alcance, o acervo, o pré-portão, a varredura | ⛔ produto aqui |
| `scripts/gates/` | as réguas numéricas de portão (`gate_*.py`, uma linha `nome = valor` por número, repr) | determinísticas |
| `tests/unit/` | as réguas (pytest) — as de tela abrem a janela principal real | ⛔ teste que sai da suíte; ⛔ `skip`/`xfail` sem decisão |
| `tests/baselines/fixture/` | o ACERVO: o(s) arquivo(s) de caso, com o `sha256` em `ACERVO.txt` | muda só por decisão registrada |
| `tests/baselines/gates/` | as bases versionadas dos portões e da catraca | regenera-se só por decisão, nunca para passar |
| `docs/` | a memória: decisões, débitos, sessões, handoffs, prompts, roteiros, manual, SPECs | ver o CLAUDE.md |
| `arquivos/` | ⛔ fora do git: os oráculos, as fontes (PDFs), os pacotes de referência, as medições `AAMMDD_*.py` e as saídas | inventariar a pasta inteira antes de dizer que um dado não existe |

⛔ `.py` novo na raiz; ⛔ módulo ou função duplicada — antes de criar um arquivo, imprime-se o caminho e a justificativa por esta tabela.

## A janela principal (`gui/main.py`)

```
┌───────────────────────────────────────────────────────────────────────────┐
│ File  Edit  View  Tools  Help                                             │
│ [New][Open][Save]                                    (barra de ferramentas)│
├───────────────┬───────────────────────────────────────┬───────────────────┤
│ Project       │  [ Model | Results ]                  │ Properties        │
│ (a árvore     │                                       │ (o formulário do  │
│  dos objetos) │   a vista do modelo  /  a variável    │  objeto escolhido,│
│               │   num combobox + a tabela dos valores │  numa área que    │
│               │                                       │  rola)            │
├───────────────┴───────────────────────────────────────┴───────────────────┤
│ Messages: [ Warnings | Log ] — os avisos do último cálculo, cada um UMA vez │
├───────────────────────────────────────────────────────────────────────────┤
│ Ready                                        Project: …   Units: SI       │
└───────────────────────────────────────────────────────────────────────────┘
```

- Os docks movem-se, empilham-se em abas e fecham-se (View reabre); a geometria e o estado gravam-se ao sair e
  voltam ao abrir. Sem nada gravado, a janela nasce em 85 % da área útil, centrada, com os docks laterais em 18 % da
  largura e o de mensagens em 22 % da altura: a área de trabalho é a MAIOR (o invariante (viii), medido nas 4 telas).
- O mínimo (800 × 500) cabe na menor área útil prevista: 1366 × 728 a 125 % = 1093 × 582 px lógicos.
- Os resultados ficam PRONTOS e SELECIONÁVEIS: escolhe-se a variável no combobox; a tabela (e, depois, o gráfico) mostra.
- Os avisos do último cálculo aparecem UMA vez, num lugar só (o dock Messages); o mesmo aviso em duas áreas é defeito.

## As janelas (`gui/widgets/accessible_window.py` — a peça ÚNICA)

Toda janela de diálogo herda `JanelaAcessivel`. As regras e o porquê:

| # | a regra | o porquê |
|---|---|---|
| A | o conteúdo rola; os botões de diálogo (OK, Cancel, Close…) numa barra FIXA fora da rolagem | numa tela pequena o usuário sempre alcança confirmar e cancelar |
| B | com abas, CADA página na sua própria rolagem | o Qt dá ao conjunto de abas o tamanho da aba mais alta: com uma rolagem só, a aba alta infla a janela e deixa sobra nas outras |
| C | nasce no tamanho NATURAL da página que abre, preso na área útil | numa tela grande nasce inteira; numa pequena, rola |
| D | depois de nascer, só o usuário muda o tamanho | o «dimensionamento automático» (um cálculo, uma aba, um aviso mexendo na janela) desorienta o usuário |
| E | nada de tamanho fixo na janela | o usuário aumenta, diminui e maximiza |
| F | formulários com `formulario()`, `campo_numerico()` e `campo_escolha()` dentro de molduras (`QGroupBox`); várias molduras na mesma página alinham-se com `alinhar_formularios()`: rótulos numa coluna, campos noutra — a MESMA coluna em todas as molduras —, os numéricos na mesma largura, as escolhas (combobox) com pelo menos essa largura, a unidade à direita | sem o alinhamento entre molduras, cada uma acha a sua coluna e os campos ficam em escada; nenhum parâmetro solto fora de moldura |
| G | textos longos com `rotulo_longo()` (quebram a linha) | um aviso comprido não pode alargar a janela |
| H | gráficos e tabelas com um MÍNIMO FUNCIONAL (a menor altura em que desenham), dentro da rolagem da página | um gráfico com 0 px de altura quebra o desenho (matriz singular) e some da vista |

**Os invariantes** que a régua `tests/unit/test_janelas_acessiveis.py` mede (pela janela principal, em processo filho,
em 1366 × 728 e 1920 × 1040, a 100 % e a 125 %): (i) nasce inteira na área útil · (ii) os botões de diálogo visíveis,
dentro da janela e da área útil, em todo gesto · (iii) trocar de aba e calcular não mudam o tamanho · (iv) diminuída
ao mínimo, a janela DIMINUI de fato e a página rola · (v) maximizar faz crescer e restaurar volta ao tamanho de antes ·
(vi) o mínimo cabe na área útil · (vii) numa tela em que caiba, a página que abre aparece inteira · (viii) na
janela principal, a área de trabalho (as abas do centro) tem pelo menos metade da altura e da largura. A página «General»
da janela-modelo é mais alta que 582 px de propósito: em 1366 × 728 a 125 % a régua prova o caminho «presa à área útil
e rolando»; nas outras telas, o caminho «nasce inteira». O arnês confere, antes de medir, que o Qt aplicou MESMO a
tela declarada (`conferir_tela`): o caminho do arquivo da tela vai relativo, porque o Qt separa os argumentos da
plataforma por «:» e o «C:» do Windows os partiria. A régua `tests/unit/test_formularios.py` prova o alinhamento:
todo campo numérico na mesma coordenada x e na mesma largura, entre as molduras. Toda janela nova entra no arnês
(`tests/harness_janelas.py`) e na régua dos formulários.

## Os portões (o fluxo de uma mudança)

```
Discovery (read-only, passo #0 contra o oráculo) → aprovação do dono → o selo (a previsão, em arquivo)
→ a medição «antes» → a mudança (uma correção por commit) → R3 (as réguas nomeadas) → a catraca
→ a suíte sem os pesados (pelo vigia) → a isca (a régua cai) → o commit LOCAL → … → a suíte INTEIRA
→ os docs → o roteiro de UI → o RESULTADO do dono → o push gate (o dono: a varredura, o acervo,
a catraca e a suíte inteira, de novo, antes do push)
```
