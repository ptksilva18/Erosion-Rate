# Roteiro de validação pela tela — 2026-12-19, os gráficos de caso no riser (BUGS.md §15, D-2026-12-19-2)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_janela_riser.py`.
O resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_graficos_riser_RESULTADO.md` (o dono), DEPOIS de
trazer os commits: uma CÓPIA deste arquivo, marcada (o próprio roteiro fica sem marcas). Confira, antes do commit,
que a cópia salva tem mesmo as suas marcas.

O que entrou: com um riser calculado selecionado, a **sensibilidade**, a **vida** e o **F(α)** da aba Charts
funcionam (antes diziam «No erosion analysis selected»). Eles usam o caso que governa: com o MBR de projeto, o caso
da base; com o raio local, o caso do ponto que governa, com o raio dele no lugar do MBR. A primeira linha do texto
abaixo do gráfico diz qual. O seu RESULTADO da fase 4 (o roteiro marcado que você mandou, byte a byte) entra no
primeiro commit, e as cinco leituras da Parte F ficam como CONFIRMADAS na D-2026-12-19-1. O controle de casas
decimais («3 fica bom para tudo») ficou anotado para a fase 5 (D-2026-12-19-2). Nenhum número de erosão mudou: a
catraca do Linux deu PROVA, e o Windows pede o registro de plataforma de novo (§1).

Os números abaixo são os do Linux. No Windows, o último algarismo de um número pode diferir (a biblioteca matemática
de lá difere no último bit): confira os 14 primeiros algarismos.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Guardar o que está no seu PC e trazer os 4 commits — PowerShell

O pacote tem um NOME NOVO, `erosion-rate-2026-12-19-graficos-riser.bundle`, e vem na mensagem da conversa com o
`sha256`. Salve SÓ ele em `E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\`).

O pacote começa no `41cd3df` (o docs da fase 4). No seu PC, depois do roteiro da fase 4, pode haver por cima dele o
seu commit `test(gates)` do registro win32 e, soltos, o roteiro marcado ou o RESULTADO. Nada disso se perde: o bloco
abaixo guarda o seu commit num ramo e os arquivos soltos num stash, e volta ao `41cd3df`. O registro win32 se refaz
no §1 (o código vigiado mudou de novo, a catraca vai pedir).

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log --oneline -3
git merge-base --is-ancestor 41cd3df HEAD; $LASTEXITCODE
(Get-FileHash 'arquivos\erosion-rate-2026-12-19-graficos-riser.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-19-graficos-riser.bundle'
```

⛔ PARE se: o `$LASTEXITCODE` não é `0` (o seu HEAD não contém o `41cd3df`); o `log` mostra por cima do `41cd3df`
outra coisa que não o seu `test(gates): register the Windows ratchet reference for the flexible riser` (e, se você
já tiver feito, o commit do RESULTADO da fase 4); o `status`
lista algo FORA de `tests/baselines/gates/` e `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_fase4*`; o hash
difere do da mensagem; o `verify` não diz «is okay».

```powershell
git branch salva-fase4-2026-12-19
git stash push --include-untracked -m 'fase4 no PC antes dos graficos do riser'
git reset --hard 41cd3df
git --no-pager status -s
git --no-pager rev-parse --short HEAD
```

⛔ PARE se o `status` listar algo, ou se o HEAD não for `41cd3df`. (O ramo `salva-fase4-2026-12-19` e o stash ficam
como cópia de segurança; ⛔ NÃO faça `stash pop`: o RESULTADO da fase 4 já vem no pacote.)

```powershell
git fetch 'arquivos\erosion-rate-2026-12-19-graficos-riser.bundle' claude/project-thread-0sdpyx
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -5
git --no-pager log -4 --format='%ae %ce'
Select-String -Path 'core\dnv\riser.py' -Pattern 'def caso_governante'
Select-String -Path 'gui\graficos\painel.py' -Pattern 'def _caso_do_riser'
```

⛔ PARE se o `merge --ff-only` recusar, ou se um dos `Select-String` não achar nada (o código novo não entrou).
- [ ok] Os 4 commits no topo, de baixo para cima: `docs: record the owner's phase 4 UI run`, `feat(core): governing
      case of the flexible riser`, `feat(gui): sensitivity, life and F(alpha) charts for the selected riser`,
      `docs: record the riser case charts`; em cima do `41cd3df`; os e-mails são o noreply.
- [ok ] Os `Select-String` mostram `def caso_governante(self) -> Caso:` e `def _caso_do_riser(self) -> str:`.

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
git commit -m "test(gates): register the Windows ratchet reference for the riser case charts"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_graficos_riser
```

- [ok ] A última linha do vigia: **`SUITE: PASS passed=411 failed=0 errors=0 skipped=2`** com `quedas=0 limites=0
      orfaos_depois=0`. (Copie essa linha no RESULTADO, por extenso.)

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 413.

```powershell
.\.venv\Scripts\python.exe -m gui.main
```

## A · Os três gráficos com o MBR de projeto (em English)

- [ok ] **Tools → New erosion analysis…**, **Component** = **Flexible pipe (interlock carcass)**, deixe os outros
      valores como abrem, **Calculate**, feche.
- [ ok] **Tools → New flexible riser analysis…**, **Profile source** = **Static catenary**, **h** `1000`, **θ** `10`,
      **Δs** `50`, a caixa do raio local DESMARCADA, **Calculate**, **OK**.
- [ok ] Aba **Charts**: abre em **Riser: radius of curvature along the riser** (como na fase 4).
- [ ok] **Chart** = **Sensitivity to one input**, **Input varied** = **Minimum bend radius in operation [m]**,
      **Result plotted** = **Annual thickness loss E_L,y [mm/year]**: **From** `0.25`, **To** `2.0`, **Number of
      points** `101`. **Draw**: a curva cai da esquerda para a direita (de `0.004373498030925179` em 0.25 m a
      `0.0009364997378860782` em 2.0 m) e o ponto vermelho em x = 1.0. O texto:
      **Flexible riser: the case of the base erosion analysis with the design MBR (1.0 m), the same along the whole
      riser.** e **Operating point: x = 1.0, y = 0.0016660873119324223**.
- [ok ] **Chart** = **Accumulated loss and life**, **Draw** (os 3.0 mm e os 25 anos como abrem): a mesma 1.ª linha,
      **Annual loss E_L,y = 0.0016660873119324223 mm/year**, **Life to consume 3.0 mm: 1800.6259206910534 years** e
      **The life is beyond the time span shown (25.0 years).**
- [ok ] **Chart** = **Impact angle function F(α)**, **Draw**: a curva do material e o ponto; a mesma 1.ª linha e
      **Case: α = 12.604382648379183°, F(α) = 0.7395735262936899**.

⭐ **Bate?** Mande um print da sensibilidade.

## B · Os três gráficos com o raio local

- [ok ] **Edit inputs…** do Flexible riser 1, MARQUE **Use the local radius of the profile in the calculation**,
      **Calculate**, **OK**. A Charts fica no **F(α)** (o gráfico escolhido fica quando o mesmo riser é recalculado)
      e o texto passa a: **Flexible riser: the case of the governing point 25 (s = 1191.7535925942102 m), with its
      local radius R = 210.1383127306031 m in place of the MBR; the other points are not in this chart.** e **Case:
      α = 0.8837319826313361°, F(α) = 0.04568334009440801**.
- [ ok] **Sensitivity to one input**, **Minimum bend radius in operation [m]** (a faixa passa a **From** `52.5346`,
      **To** `420.2766`), **Annual thickness loss E_L,y**, **Draw**: o ponto vermelho em x = 210.1383127306031; o
      texto **Operating point: x = 210.1383127306031, y = 4.648253580496536e-06**.
- [ ok] **Accumulated loss and life**, **Draw**: **Annual loss E_L,y = 4.648253580496536e-06 mm/year** e **Life to
      consume 3.0 mm: 645403.6872230051 years**.

⭐ **Bate?**ok

## C · O riser sem conta e as línguas

- [ok ] **View → Language → Português**: a 1.ª linha do gráfico aberto vira **Riser flexível: o caso do ponto que
      governa 25 (s = 1191.7535925942102 m), com o seu raio local R = 210.1383127306031 m no lugar do MBR; os outros
      pontos não entram neste gráfico.** Volte a **English**.
- [ok ] **File → Save As…** `arquivos\teste_graficos_riser.json`, **File → New**, **File → Open** o arquivo, selecione
      o Flexible riser 1 (abrir não calcula), **Chart** = **Sensitivity to one input**, **Draw**: o texto é **Select
      a calculated flexible riser analysis to see the radius and the loss along the riser.** (e não «No erosion
      analysis selected»).
- [ok ] **Recalculate**: a Charts abre em **Riser: radius of curvature along the riser** (vindo de um riser sem
      conta, como na fase 4).

⭐ **Bate?**ok

## D · As leituras para você confirmar (D-2026-12-19-2, hoje W5)

- [ok ] 1. Com o raio local, os três gráficos são os do ponto que governa com o raio dele FIXO: os outros pontos não
      entram, e numa sensibilidade (à velocidade, por exemplo) o ponto que governa não é recalculado ao longo da
      curva. **Confirmo**?
- [ok ] 2. Um riser selecionado ainda sem conta: os três gráficos pedem o riser calculado, não uma análise de erosão.
      **Confirmo**?
- [ ok] 3. O controle de casas decimais vai para a fase 5. Escreva aqui o que ele deve cobrir (só a tela? também a
      exportação e o Messages?) e se o valor exato continua à vista em algum lugar (a dica do mouse, o Properties,
      o Copy).

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_graficos_riser_RESULTADO.md` (uma cópia deste
arquivo, marcada), confira que ela tem as marcas, faça o commit dela e siga o `scripts/push_gate.ps1` como no
handoff (`docs/handoffs/HANDOFF_2026-12-19_graficos_riser.md`), com o ensaio (`PUSH_GATE_DRY`) primeiro. O push
leva a fase 4 e estes gráficos juntos.
