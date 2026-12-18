# Roteiro de validação pela tela — 2026-12-18, os ajustes do print da estrutura (BUGS.md §11)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas
`tests/unit/test_mensagens_lingua_e_colunas.py`. O resultado vai a
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_ajustes_estrutura_RESULTADO.md` (o dono), DEPOIS de trazer os commits.

O que mudou na tela: as colunas Time, Severity e Source do Messages, a legenda da aba Model, a coluna da grandeza da
aba Results e a da tabela da janela de erosão mostram o texto inteiro; as três colunas do Messages se arrastam, e o
duplo clique na divisa volta à largura do texto; as linhas antigas do Messages trocam de língua junto com a tela.
Nenhum número mudou (a catraca segue OK, sem registro novo).

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os 2 commits — PowerShell

O pacote tem um NOME NOVO, `erosion-rate-2026-12-18-ajustes-estrutura.bundle`, e vem na mensagem da conversa com o
`sha256`. Salve-o em `E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\`: um arquivo solto lá trava o
fast-forward).

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager rev-parse --short HEAD
(Get-FileHash 'arquivos\erosion-rate-2026-12-18-ajustes-estrutura.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-18-ajustes-estrutura.bundle'
```

⛔ PARE se: o `status` lista algum arquivo; o HEAD não é `d164d07`; o hash difere do da mensagem; o `verify` não diz
«is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-18-ajustes-estrutura.bundle' claude/project-thread-7t1pri
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -3
git --no-pager log -2 --format='%ae %ce'
Select-String -Path 'gui\widgets\colunas.py' -Pattern 'class DelegadoSemQuebra'
Select-String -Path 'gui\widgets\textos.py' -Pattern 'class NomeAnalise'
```

⛔ PARE se o `merge --ff-only` recusar, ou se um dos `Select-String` não achar nada (o código novo não entrou).
- [ ] Os 2 commits no topo, de baixo para cima: `fix(gui): measured column widths and Messages lines that follow
      the language`, `docs: record the adjustments from the structure print`; os e-mails são o noreply.
- [ ] Os `Select-String` mostram `class DelegadoSemQuebra(QStyledItemDelegate):` e `class NomeAnalise:`.

## 1 · A catraca e a suíte

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_ajustes_estrutura
```

- [ ] **`CATRACA: OK`** (sistema win32, 52 vigiados). Nada a registrar desta vez.
- [ ] A última linha do vigia: **`SUITE: PASS passed=292 failed=0 errors=0 skipped=2`** com `quedas=0 limites=0
      orfaos_depois=0`. (Copie essa linha no RESULTADO, por extenso.) As réguas novas rodam aqui também no estilo
      do próprio Windows: é a primeira prova no seu sistema.

⛔ PARE se a catraca não disser `OK`, se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 294.

```powershell
.\.venv\Scripts\python.exe -m gui.main
```

## A · As colunas do Messages (em English)

- [ ] **Tools → New erosion analysis…**, componente **Choke gallery**, **Calculate**, feche. **Tools → New minimum
      choke opening analysis…**, P1 200, P2 1, ρ1,m 1, ρ2,m 1, carga 1 g/s, **Calculate** e **OK**.
- [ ] No **Messages**, a hora inteira (ex.: `22:05:31`), **Info** / **Warning** inteiros e a origem inteira
      («Erosion 1 — Choke gallery», «Minimum choke opening 1»), sem «…».
- [ ] Arraste a divisa à direita de **Source** para a esquerda (a coluna fica estreita, com «…»). Calcule de novo
      (selecione a Erosion 1 e **F5**): a coluna **continua** na largura que você deixou. Passe o mouse sobre uma
      origem cortada: a dica mostra o nome inteiro.
- [ ] Duplo clique nessa divisa: a coluna volta à largura do nome mais largo.

⭐ **Bate?**

## B · As linhas antigas trocam de língua

- [ ] **View → Language → Português**: TODAS as linhas do Messages em português — a gravidade, a origem («Erosão 1
      — Galeria de choke», «Abertura mínima de choke 1») e o texto («Nova análise: …», «Calculada: …», o aviso da
      galeria e o da velocidade de estrangulamento) —, e as colunas ainda sem «…».
- [ ] **Español**: o mesmo em espanhol. Volte a **English**: as linhas voltam ao que eram.
- [ ] Renomeie a Erosion 1 (**F2**, «Galeria do poço 3»): a linha nova diz «Erosion 1 — Choke gallery renamed to
      Galeria do poço 3.»; as linhas ANTIGAS continuam com «Erosion 1 — Choke gallery» (o nome da hora delas).

⭐ **Bate?**

## C · A legenda da aba Model (em Português)

- [ ] Selecione a análise da galeria, aba **Modelo**: na tabela, «Diâmetro interno do tubo a montante d» inteiro e
      o valor da **Área da galeria A_g = 2·H·D** inteiro: **0.004** (antes saía «0....»).
- [ ] O mesmo em **Español** e **English** (nenhum nome nem valor com «…»).

⭐ **Bate?**

## D · A grandeza na aba Results e na janela de erosão

- [ ] Aba **Resultados**: «Perda de espessura relativa E_L,m [mm/ton]» e «Perda de espessura anual E_L,y [mm/ano]»
      inteiros (antes «Perda de …»).
- [ ] **Editar entradas…** da análise da galeria, aba dos resultados da janela, **Calcular**: a coluna da grandeza
      com os nomes inteiros. **Cancelar**.

⭐ **Bate?** Mande um print do Messages em português com algumas linhas.

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_ajustes_estrutura_RESULTADO.md` (uma cópia
deste arquivo, marcada — o próprio roteiro fica sem marcas), faça o commit dele e siga o `scripts/push_gate.ps1`
como no handoff (`docs/handoffs/HANDOFF_2026-12-18_ajustes_estrutura.md`), com o ensaio (`PUSH_GATE_DRY`) primeiro.
