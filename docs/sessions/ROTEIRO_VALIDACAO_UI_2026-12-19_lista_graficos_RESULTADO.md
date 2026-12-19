# Roteiro de validação pela tela — 2026-12-19, a caixa Chart por seleção (BUGS.md §16, D-2026-12-19-3)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_janela_riser.py`,
`test_janela_rota.py` e `test_janela_graficos.py`.
O resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_lista_graficos_RESULTADO.md` (o dono), DEPOIS de
trazer os commits: uma CÓPIA deste arquivo, marcada (o próprio roteiro fica sem marcas). Confira, antes do commit,
que a cópia salva tem mesmo as suas marcas.

O que entrou: a caixa **Chart** lista só os gráficos que funcionam com a análise selecionada (o seu «único que não
fez»: a rota em branco com o riser). Com o riser: os dois do riser, a sensibilidade, a vida, o F(α) e a validação.
Com uma análise de erosão: a sensibilidade, a vida, o F(α) e a validação. Com uma rota: as barras e a validação.
Nenhum gráfico nem número mudou. O seu RESULTADO dos gráficos do riser (o arquivo que você mandou, byte a byte)
entra no primeiro commit, e as leituras 1 e 2 da D-2026-12-19-2 ficam CONFIRMADAS.

Os números abaixo são os do Linux. No Windows, o último algarismo pode diferir: confira os 14 primeiros.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Guardar o que está no seu PC e trazer os 3 commits — PowerShell

O pacote tem um NOME NOVO, `erosion-rate-2026-12-19-lista-graficos.bundle`, e vem na mensagem da conversa com o
`sha256`. Salve SÓ ele em `E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\`).

O pacote começa no `83419e5` (o docs dos gráficos do riser). Como da outra vez, o bloco abaixo guarda o seu commit
`test(gates)` win32 num ramo e o que estiver solto num stash, e volta ao `83419e5`; o registro win32 se refaz no §1.

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log --oneline -3
git merge-base --is-ancestor 83419e5 HEAD; $LASTEXITCODE
(Get-FileHash 'arquivos\erosion-rate-2026-12-19-lista-graficos.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-19-lista-graficos.bundle'
```

⛔ PARE se: o `$LASTEXITCODE` não é `0` (o seu HEAD não contém o `83419e5`); o `log` mostra por cima do `83419e5`
outra coisa que não o seu `test(gates): register the Windows ratchet reference for the riser case charts` (e, se
você já tiver feito, o commit do RESULTADO dos gráficos do riser); o `status` lista algo FORA de
`tests/baselines/gates/` e `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_graficos_riser*`; o hash difere do da
mensagem; o `verify` não diz «is okay».

```powershell
git branch salva-graficos-riser-2026-12-19
git stash push --include-untracked -m 'graficos do riser no PC antes da lista'
git reset --hard 83419e5
git --no-pager status -s
git --no-pager rev-parse --short HEAD
```

⛔ PARE se o `status` listar algo, ou se o HEAD não for `83419e5`. (O ramo e o stash ficam como cópia de segurança;
⛔ NÃO faça `stash pop`: o RESULTADO já vem no pacote.)

```powershell
git fetch 'arquivos\erosion-rate-2026-12-19-lista-graficos.bundle' claude/project-thread-0sdpyx
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -5
git --no-pager log -4 --format='%ae %ce'
Select-String -Path 'gui\graficos\painel.py' -Pattern 'POR_SELECAO: dict'
Select-String -Path 'gui\graficos\painel.py' -Pattern 'def _preencher_tipos'
```

⛔ PARE se o `merge --ff-only` recusar, ou se um dos `Select-String` não achar nada.
- [ ok] Os 3 commits no topo, de baixo para cima: `docs: record the owner's riser case charts UI run`, `feat(gui): list
      only the charts that work for the selected analysis`, `docs: record the chart list per selection`; em cima do
      `83419e5`; os e-mails são o noreply.
- [ok ] Os `Select-String` mostram `POR_SELECAO: dict[str, tuple[str, ...]] = {` e `def _preencher_tipos(self) ->
      None:`.

## 1 · A catraca e a suíte

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

- [ok ] **`CATRACA: PLATAFORMA PENDENTE`** (sistema win32), «difere da canônica só no último bit» ou a referência
      igual.

⛔ PARE se disser `DERIVA`, `VERSÃO` ou qualquer outra coisa que não `PLATAFORMA PENDENTE` ou `OK`.

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py registrar --plataforma
.\.venv\Scripts\python.exe scripts\catraca.py verificar
git --no-pager status -s
```

- [ok ] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 63 vigiados`** e depois **`CATRACA: OK`**.
- [ok ] O `status` mostra só ` M tests/baselines/gates/catraca.json` (e o `catraca_referencia_win32.txt`, se ele
      mudar).

```powershell
git add tests/baselines/gates/catraca.json
git add tests/baselines/gates/catraca_referencia_win32.txt
git commit -m "test(gates): register the Windows ratchet reference for the chart list"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_lista_graficos
```

- [ok ] A última linha do vigia: **`SUITE: PASS passed=412 failed=0 errors=0 skipped=2`** com `quedas=0 limites=0
      orfaos_depois=0`. (Copie essa linha no RESULTADO, por extenso.)

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 414.

```powershell
.\.venv\Scripts\python.exe -m gui.main
```

## A · A lista com cada seleção (em English, aba Charts)

- [ok ] Sem nada selecionado (o programa recém aberto): abra a caixa **Chart** — 4 itens: **Sensitivity to one
      input**, **Accumulated loss and life**, **Impact angle function F(α)**, **Validation tests**.
- [ok ] **Tools → New erosion analysis…**, **Component** = **Flexible pipe (interlock carcass)**, os outros valores
      como abrem, **Calculate**, feche. Com a Erosion 1 selecionada: os mesmos 4 itens (sem os dois do riser e sem a
      rota).
- [ok ] **Tools → New flexible riser analysis…**, **Static catenary**, **h** `1000`, **θ** `10`, **Δs** `50`,
      **Calculate**, **OK**. A Charts abre em **Riser: radius of curvature along the riser**, e a caixa tem 6 itens:
      **Riser: radius of curvature along the riser**, **Riser: annual loss along the riser**, **Sensitivity to one
      input**, **Accumulated loss and life**, **Impact angle function F(α)**, **Validation tests** — SEM **Route:
      loss per component**. Nenhum item cortado.
- [ ok] Escolha cada um e aperte **Draw**: todos desenham (nenhum em branco). Na **Validation tests**: **13 of 17
      tests within a factor of 2 of the measured value (program / measured from 0.4249190107016897 to
      2.121796028484691).**
- [ok ] Com a **Validation tests** escolhida, **Recalculate** no Flexible riser 1: a Charts continua na validação.
- [ ok] **View → Language → Português** e **Español**: a lista do riser nas duas línguas, nenhum item cortado. Volte a
      **English**.

⭐ **Bate?** Mande um print da caixa aberta com o riser selecionado.

## B · A rota (se quiser conferir; os números são os da fase 3)

- [ ok] Com uma rota calculada selecionada (a da fase 3, por exemplo): a caixa tem 2 itens, **Route: loss per
      component** e **Validation tests**, e abre nas barras.

⭐ **Bate?**ok

## C · As leituras para você confirmar (D-2026-12-19-3, hoje W5)

- [ok ] 1. Com o riser, a rota SAI da lista (um riser não tem componentes de rota; a perda ao longo do riser é o
      gráfico dele). **Confirmo**?
- [ ok] 2. A validação (os ensaios medidos) fica em todas as listas. **Confirmo**?
- [ok ] 3. Com uma rota, a sensibilidade, a vida e o F(α) saem da lista (cada componente da rota tem o seu caso).
      **Confirmo**? (Se quiser esses três na rota, diga com qual componente: o que governa?)

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_lista_graficos_RESULTADO.md` (uma cópia
deste arquivo, marcada), confira que ela tem as marcas, faça o commit dela e siga o `scripts/push_gate.ps1` como no
handoff (`docs/handoffs/HANDOFF_2026-12-19_lista_graficos.md`), com o ensaio (`PUSH_GATE_DRY`) primeiro. O push leva
a fase 4, os gráficos do riser e esta lista juntos.
