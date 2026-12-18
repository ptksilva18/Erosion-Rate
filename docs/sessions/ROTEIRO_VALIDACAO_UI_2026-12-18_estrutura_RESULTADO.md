# Roteiro de validação pela tela — 2026-12-18, a estrutura das análises (D-2026-12-18-5, BUGS.md §10)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_arvore_projeto.py`,
`tests/unit/test_janela_choke.py`, `tests/unit/test_janela_erosao.py` e `tests/unit/test_persistencia.py`. O
resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_estrutura_RESULTADO.md` (o dono), DEPOIS de trazer
os commits.

O que mudou na tela: cada cálculo vira uma ANÁLISE na árvore do painel Project (o nome e o estado), com o menu
Edit (editar as entradas, recalcular, duplicar, renomear, apagar); o Properties resume a análise selecionada; o
Messages é uma lista só (hora, gravidade, origem, texto) com filtro, cópia e exportação; a abertura de choke vira
análise e guarda as entradas; os números dos avisos aparecem inteiros. O arquivo do projeto passa ao formato 2.
Nenhum número de erosão mudou (a referência da catraca do Linux saiu idêntica).

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os 3 commits — PowerShell

O pacote tem um NOME NOVO, `erosion-rate-2026-12-18-estrutura.bundle`, e vem na mensagem da conversa com o
`sha256`. Salve-o em `E:\Erosion Rate\arquivos\`.

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager rev-parse --short HEAD
(Get-FileHash 'arquivos\erosion-rate-2026-12-18-estrutura.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-18-estrutura.bundle'
```

⛔ PARE se: o `status` lista algum arquivo (um arquivo solto em `docs\sessions\` deve ir para `arquivos\`); o HEAD
não é `f3c9e7a`; o hash difere do da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-18-estrutura.bundle' claude/project-thread-7t1pri
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -4
git --no-pager log -3 --format='%ae %ce'
Select-String -Path 'core\projeto.py' -Pattern '^FORMATO = 2'
Select-String -Path 'gui\widgets\propriedades.py' -Pattern 'class PainelPropriedades'
```

⛔ PARE se o `merge --ff-only` recusar, ou se um dos `Select-String` não achar nada (o código novo não entrou).
- [ok ] Os 3 commits no topo, de baixo para cima: `feat(core): project analyses as objects in a chain, project
      format 2`, `feat(gui): analyses in the project tree, Properties summary and one Messages list`, `docs: record
      the analyses structure (D-2026-12-18-5)`; os e-mails são o noreply.
- [ok ] Os `Select-String` mostram `FORMATO = 2  # sobe quando…` e `class PainelPropriedades(QWidget):`.

## 1 · A catraca do Windows e a suíte

O código do domínio mudou (os números não): a referência do Linux foi registrada como PROVA; a do Windows espera o
seu registro, como na fase 2.

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

- [ok ] **`CATRACA: PLATAFORMA PENDENTE`** (sistema win32), «difere da canônica só no último bit».

⛔ PARE se disser `DERIVA`, `VERSÃO` ou qualquer outra coisa que não `PLATAFORMA PENDENTE` ou `OK`.

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py registrar --plataforma
.\.venv\Scripts\python.exe scripts\catraca.py verificar
git --no-pager status -s
```

- [ok] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 52 vigiados`** e depois **`CATRACA: OK`**.
- [ok ] O `status` mostra só ` M tests/baselines/gates/catraca.json` (e o `catraca_referencia_win32.txt`, se ele
      mudar).

```powershell
git add tests/baselines/gates/catraca.json
git add tests/baselines/gates/catraca_referencia_win32.txt
git commit -m "test(gates): register the Windows ratchet reference for the analyses structure"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_estrutura
```

- [ok ] A última linha do vigia: **`SUITE: PASS passed=282 failed=0 errors=0 skipped=2`** com `quedas=0 limites=0
      orfaos_depois=0`. (Copie essa linha no RESULTADO, por extenso.)

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 284.

```powershell
.\.venv\Scripts\python.exe -m gui.main
```

## A · Uma análise de erosão

- [ok ] Em **English**, **Tools → New erosion analysis…** (o nome novo do item), **Results → Calculate**, feche a
      janela. Na árvore do **Project**: a raiz «Untitled» e a linha **Erosion 1 — Pipe bend | Calculated**,
      selecionada. O título da janela ganha o **\***.
- [ok ] O **Properties** mostra as molduras **Analysis** (Type, Name, State), **Inputs** (os campos da janela, com
      as unidades), **Results** (E_L,m e E_L,y com todos os algarismos, os mesmos da aba **Results**) e **Chain**
      (Depends on: none; Used by: none), e os botões **Edit inputs…** e **Recalculate**.
- [ok ] O **Messages** tem as linhas «New analysis: Erosion 1 — Pipe bend.» e «Calculated: Erosion 1 — Pipe
      bend.», com a hora, **Info** e a origem.
- [ok ] As abas **Model** e **Charts** mostram o desenho e os gráficos dessa análise, como antes.

⭐ **Bate?**ok

## B · Uma análise de abertura de choke

- [ok ] **Tools → New minimum choke opening analysis…**: a janela tem agora **OK** e **Cancel** (não mais Close).
      Ponha P1 200, P2 1, ρ1,m 1, ρ2,m 1, carga 1 g/s, **Calculate** e **OK**.
- [ok ] A árvore ganha **Minimum choke opening 1 | Calculated**; a aba **Results** mostra V_c **6308.724118235002**
      e a carga 1.0; o **Properties** mostra as entradas («Upstream pressure P1: 200.0 bara»…) e, em Results,
      «Minimum opening…: The throttling velocity is above the guidance table…».
- [ok ] No **Messages**, o aviso **Warning** «Throttling velocity **6308.724118235002** m/s is above the guidance
      table (400.0 m/s).» — o número inteiro (antes saía 6309).
- [ok ] As abas **Model** e **Charts** dizem que nenhuma análise de erosão está selecionada.

⭐ **Bate?**ok

## C · O menu Edit

- [ok ] Selecione **Erosion 1**. **Edit → Duplicate**: aparece **Erosion 2 — Pipe bend | Not calculated** logo
      abaixo, selecionada. Com o cursor na árvore, **F5** (Recalculate): ela fica **Calculated**, com os mesmos
      números da 1.
- [ok ] **F2** (Rename…): digite «Curva da plataforma», OK — a linha muda de nome. **F2** de novo com o campo
      vazio: volta a «Erosion 2 — Pipe bend».
- [ok ] Duplo clique em **Erosion 1**: abre a janela de erosão com as entradas dela. Mude o diâmetro, **OK**: a
      linha fica **Out of date** e as abas Results e Charts esvaziam; o **Properties** diz o motivo. **Recalculate**
      volta a **Calculated**.
- [ok ] Botão direito sobre uma análise: o menu com as cinco ações. **Delete** (ou a tecla **Del**) pergunta antes;
      **No** não apaga; **Yes** apaga e seleciona a vizinha.

⭐ **Bate?**ok

## D · O arquivo

- [ok ] **File → Save As…** em `arquivos\estrutura.json`. Feche o programa e abra de novo com o mesmo arquivo
      (**File → Open…**): as análises voltam na mesma ordem, todas **Not calculated** (abrir não recalcula), sem
      **\*** no título. O Messages diz «Opened …».
- [ok ] Selecione a de choke e **Edit inputs…**: a janela abre com P1 200, P2 1, ρ 1, 1 e carga 1 (as entradas
      ficaram no projeto). **Cancel**.
- [ok ] (Se você tiver um projeto salvo antes de hoje, abra uma CÓPIA dele em `arquivos\`.) O caso dele aparece
      como **Erosion 1**, o Messages diz «The file used project format 1 and was read as format 2…» e o título
      não ganha **\***.

⭐ **Bate?**ok

## E · O Messages

- [ok ] Na análise de choke, **Edit inputs…**, ponha P1 40 e P2 100, **Calculate**: a janela mostra o erro e o
      Messages ganha uma linha **Error** com a origem. **Cancel**.
- [ok ] **Show → Errors**: só essa linha. **Copy** e cole no Bloco de Notas: o cabeçalho e a linha, separados por
      tabulação. **Show → All**.
- [ ok] **Export…** grava um `.txt` com todas as linhas mostradas.
- [ok ] Clique numa linha cuja origem é **Erosion 1**: a árvore seleciona a Erosion 1.

⭐ **Bate?**ok

## F · As línguas

- [ok ] **View → Language → Português**: a árvore diz «Erosão 1 — Curva | Calculada» (ou o estado que ela tiver),
      as colunas «Nome» e «Estado», o menu **Editar** com **Editar entradas…**, **Recalcular**, **Duplicar**,
      **Renomear…**, **Apagar**; o Messages com **Mostrar**, **Copiar**, **Exportar…**, **Limpar**.
- [ok ] O mesmo em **Español**; volte a **English**.

⭐ **Bate?** Mande um print da janela principal com algumas análises — e diga o que mais quer ver no
**Properties**.

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_estrutura_RESULTADO.md` (uma cópia deste
arquivo, marcada — o próprio roteiro fica sem marcas), faça o commit dele e siga o `scripts/push_gate.ps1` como no handoff
(`docs/handoffs/HANDOFF_2026-12-18_estrutura.md`), com o ensaio (`PUSH_GATE_DRY`) primeiro.
