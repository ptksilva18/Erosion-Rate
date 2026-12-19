# Roteiro de validação pela tela — 2026-12-19, a abertura mínima de choke nas abas Model e Charts (BUGS.md §24)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_choke_vistas.py` e
`tests/unit/test_choke_dominio.py`, e os do script `arquivos/261219_leituras_roteiro_choke.py` (que leu os textos
abaixo na janela principal real).
O resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_choke_RESULTADO.md` (o dono), DEPOIS de trazer os
commits: uma CÓPIA deste arquivo, marcada (o próprio roteiro fica sem marcas). Confira, antes do commit, que a cópia
salva tem mesmo as suas marcas.

O que entrou, pelo seu «o problema do choke e agora, om o que temos já registrado no pc e no git»:
1. Com a análise de abertura mínima de choke selecionada, a aba **Model** mostra o **corte esquemático** e a
   **vista 3D** de um choke de gaiola (antes ela dizia «No erosion analysis selected»).
2. A aba **Charts** mostra **abertura mínima × V_c** (os degraus da tabela para a carga do caso e o ponto de
   operação) e **V_c × queda de pressão**, além da validação.
3. Uma análise de um tipo que o programa não desenha diz qual é, em vez de «No erosion analysis selected».

Nenhum número de erosão nem de choke mudou: a catraca do Linux deu PROVA (a referência idêntica); o Windows pede o
registro de plataforma (§1). Nenhuma biblioteca nova. O pacote traz também o commit `docs: record the confirmed
flexible pipe layers, Charts parameters and zoom readings` (as confirmações das camadas), que você ainda não tinha.

Os números abaixo são os do Linux. No Windows, o último algarismo de um número pode diferir: confira os 14 primeiros.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os 4 commits — PowerShell

O pacote tem um NOME NOVO, `erosion-rate-2026-12-19-choke.bundle`, e vem na mensagem da conversa com o `sha256`.
Salve SÓ ele em `E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\`: um arquivo solto lá trava o fast-forward;
este roteiro chega pelo próprio pacote).

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log --oneline -3
(Get-FileHash 'arquivos\erosion-rate-2026-12-19-choke.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-19-choke.bundle'
```

⛔ PARE se: o `status` lista algum arquivo; o HEAD (a 1.ª linha do `log`) não é `ddbb6f8 docs: record the owner's
flexible pipe layers UI run` (ou `0fb3938 docs: record the confirmed flexible pipe layers, Charts parameters and zoom
readings`, se você já tinha aplicado o pacote das confirmações); o hash difere do da mensagem; o `verify` não diz
«is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-19-choke.bundle' claude/project-thread-uedtys
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -5
git --no-pager log -4 --format='%ae %ce'
Select-String -Path 'core\dnv\choke_abertura.py' -Pattern '^def velocidade_por_queda'
Select-String -Path 'gui\desenhos\vista_modelo.py' -Pattern 'def mostrar_choke'
Select-String -Path 'gui\main.py' -Pattern 'analise.tipo == an.TIPO_CHOKE'
```

⛔ PARE se o `merge --ff-only` recusar, ou se um dos `Select-String` não achar nada (o código novo não entrou).
- [ok ] Os 4 commits no topo, de baixo para cima: `docs: record the confirmed flexible pipe layers, Charts parameters
      and zoom readings`, `feat(choke): schematic cut, 3D scene and chart data for the minimum choke opening`,
      `fix(gui): show the choke opening in Model and Charts instead of the empty erosion case`, `docs: record the
      choke opening drawing and charts`; em cima do `ddbb6f8`; os e-mails são o noreply.
- [ ok] Os `Select-String` mostram `def velocidade_por_queda(dp_pa: float, rho1_m: float, rho2_m: float) -> float:`,
      `def mostrar_choke(…` e `elif analise is not None and analise.tipo == an.TIPO_CHOKE:`.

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

- [ok ] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 70 vigiados`** e depois **`CATRACA: OK`**.
- [ok ] O `status` mostra só ` M tests/baselines/gates/catraca.json` (e o `catraca_referencia_win32.txt`, se ele
      mudar).

```powershell
git add tests/baselines/gates/catraca.json
git add tests/baselines/gates/catraca_referencia_win32.txt
git commit -m "test(gates): register the Windows ratchet reference for the choke opening views"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_choke
```

- [ok ] A última linha do vigia: **`SUITE: PASS passed=526 failed=0 errors=0 skipped=2`** com `quedas=0 limites=0
      orfaos_depois=0`. (Copie essa linha no RESULTADO, por extenso.)

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 528.

```powershell
.\.venv\Scripts\python.exe -m gui.main
```

## A · A aba Model com o choke (em English, 3 casas decimais)

- [ok ] **Tools → New minimum choke opening analysis…**: deixe os valores como abrem (**P1** `100`, **P2** `40`,
      `300` e `200` kg/m³, **Load unit** **g/s**, **Sand load** `0.05`), **Calculate**, feche a janela.
- [ok ] Na árvore, **Minimum choke opening 1** fica selecionada e **Calculated**. Aba **Model**: o título **Minimum
      choke opening — schematic cut of a cage choke** (e NÃO «No erosion analysis selected»); a caixa ao lado do título
      com **Schematic cut** e **3D view**.
- [ok ] O desenho: o corpo, a gaiola com as janelas, o obturador com a haste, a entrada à esquerda com a seta azul e o
      texto **Inlet · P1 = 100.000 bara**, a saída para baixo com **Outlet · P2 = 40.000 bara**, o caminho tracejado
      passando pelas janelas; os nomes **Body**, **Cage**, **Plug and stem**, **Cage windows (throttling: V_c)**.
      NENHUMA cota.
- [ok ] A legenda (8 linhas): **Upstream pressure P1 | 100.000 | bara**, **Downstream pressure P2 | 40.000 | bara**,
      **Upstream mixture density ρ1,m | 300.000 | kg/m³**, **Downstream mixture density ρ2,m | 200.000 | kg/m³**,
      **Sand load | 0.050 | g/s**, **Throttling velocity V_c | 219.089 | m/s**, **Sand load in the unit of the guidance
      table | 0.050 | g/s**, **Minimum opening (of the maximum trim Cv) | 20.000 | %**. Pare o mouse sobre o
      `219.089`: a dica diz **219.08902300206645**.
- [ ok] As notas embaixo: **Schematic of an angle cage choke, not to scale and without dimensions: …** e **The plug
      position is illustrative and does not show the opening: the trim Cv against the plug travel depends on the trim
      design.**
- [ok ] Caixa = **3D view**: o título **Minimum choke opening — 3D view of a cage choke (schematic)**; o choke com a
      metade da frente cortada (o obturador amarelo e as janelas à vista), a entrada horizontal e a saída para baixo;
      os mesmos textos (**Inlet · P1 = 100.000 bara**, …). Gire com o mouse, aproxime com a roda, **Fit view** volta.
      As notas ganham **The body and the cage are cut away (the front half removed) to show the plug and the
      windows.** e a ajuda dos gestos termina com **Fit view brings back the whole choke, seen from the same
      direction as the isometric.**
- [ok ] **Export…** no 3D grava um PNG. Volte a **Schematic cut**.

⭐ **Bate?** Mande um print do corte e um do 3D.

## B · A aba Charts com o choke

- [ok ] Aba **Charts**: a caixa **Chart** lista **Choke: minimum opening against V_c**, **Choke: V_c against the pressure
      drop** e **Validation tests**, e abre na primeira, já desenhada.
- [ ok] **Abertura × V_c**: a faixa azul clara acima dos degraus até 100 %; os degraus em 5, 10 e 20 % (0–50, 50–100,
      100–400 m/s), círculo CHEIO na ponta de baixo de cada faixa e VAZADO na de cima (o último, em 400, cheio; em
      200 m/s as duas faixas têm 20 %, e o cheio cobre o vazado); o
      losango vermelho em (219.089, 20). A legenda embaixo, em uma coluna: **Recommended operating range**,
      **Minimum opening for the sand load of the case**, **Operating point** — inteira, sem corte.
- [ ok] O texto à esquerda: **Operating point: V_c = 219.089 m/s with a sand load of 0.050 g/s.**, **Recommended
      operating range: 20.000 % to 100 % of the maximum trim Cv.**, a frase das pontas das faixas e **The guidance
      table is an example: adjust it to the choke vendor's recommendations.** A dica dá os exatos
      (**219.08902300206645**, **0.05**).
- [ ok] **Chart** = **Choke: V_c against the pressure drop**, **Draw**: a curva de 0 a 100 bar, as linhas pontilhadas
      em 50, 100 e 200 m/s (a de 400 fica acima do eixo), o losango em (60, 219.089). O texto: **Operating point: P1 −
      P2 = 60.000 bar, V_c = 219.089 m/s.**, **V_c reaches 50.000 m/s at P1 − P2 = 3.125 bar.**, **… 100.000 m/s at
      P1 − P2 = 12.500 bar.**, **… 200.000 m/s at P1 − P2 = 50.000 bar.**, **V_c would reach 400.000 m/s at P1 − P2
      = 200.000 bar, above P1 = 100.000 bara: not reached with this upstream pressure.** e a frase da curva (ρ1,m,
      ρ2,m e P1 fixos; «not a model of the flow»).
- [ ok] **Edit → Recalculate**: o gráfico escolhido (**V_c against the pressure drop**) fica.
- [ ok] Selecione uma análise de erosão (crie uma, se o projeto não tiver) e volte ao choke: a Charts volta a abrir em
      **Choke: minimum opening against V_c**.

⭐ **Bate?** Mande um print de cada gráfico.

## C · O choke acima da tabela, o sem conta e a troca de língua

- [ok ] **Tools → New minimum choke opening analysis…**: **P1** `300`, **P2** `10`, `20` e `5` kg/m³, **Load unit**
      **ton/year**, **Sand load** `2`, **Calculate**, feche. A legenda da Model: **Throttling velocity V_c | 2154.066 |
      m/s**, **Sand load in the unit of the guidance table | 0.063 | g/s** e **Minimum opening (of the maximum trim
      Cv) | above the guidance table |** (a unidade vazia).
- [ ok] A Charts em **Choke: minimum opening against V_c**: os degraus em 5, 10, 20 % (a linha 0.01–0.1 g/s), NENHUM
      losango, uma linha vermelha tracejada em 2154 m/s (legenda **V_c of the case (above the guidance table)**) e o
      texto **The throttling velocity is above the guidance table: no minimum opening is given.**
- [ok ] **V_c against the pressure drop**: **V_c reaches 400.000 m/s at P1 − P2 = 10.000 bar.** (as quatro fronteiras
      alcançadas) e o ponto em 290 bar.
- [ok ] **Tools → New minimum choke opening analysis…** de novo, os valores como abrem, **OK** SEM **Calculate**: a
      Model mostra o corte com as 5 primeiras linhas da legenda e a nota **Calculate the analysis to see V_c and the
      minimum opening.**; a Charts diz **Calculate this minimum choke opening analysis (Edit inputs…, then
      Calculate) to see its charts.**
- [ok ] Selecione a **Minimum choke opening 1**, **View → Language → Português**: o título **Abertura mínima de choke —
      corte esquemático de um choke de gaiola**, a caixa **Corte esquemático**/**Vista 3D**, a legenda **Velocidade de
      estrangulamento V_c | 219.089 | m/s**, os textos **Entrada · P1 = 100.000 bara**, **Corpo**, **Gaiola**,
      **Obturador e haste**; na Charts **Choke: abertura mínima contra a V_c** e **Choke: V_c contra a queda de
      pressão**. **Español** também; volte a **English**.
- [ ok] **File → Save As…** `arquivos\choke.json`, **File → Exit**, abra e **File → Open** o arquivo: selecione o choke
      (sem conta, como toda análise ao abrir): o corte com a nota do cálculo; **Edit → Recalculate**: tudo de volta.

⭐ **Bate?**ok

## F · As leituras para você confirmar (hoje W5, D-2026-12-19-9)

- [ok ] 1. O desenho é um ESQUEMA de choke de gaiola em ângulo, sem escala e sem cota: a análise não tem as dimensões
      do choke (elas entram com o CFD do choke, F5 do plano). **Confirmo**?
- [ok ] 2. A posição do obturador é ilustrativa e NÃO mostra a abertura (dito na nota). **Confirmo**?
- [ ok] 3. A vista 3D é o mesmo esquema, com o corpo e a gaiola cortados (a metade da frente tirada); os nomes das
      peças vão como textos do desenho e a legenda traz só as grandezas. **Confirmo**?
- [ok ] 4. «Abertura × V_c»: os degraus da linha da tabela da carga do caso, a faixa até 100 %, o ponto de operação;
      círculo cheio = a ponta pertence à faixa, vazado = não; a última faixa fecha em 400 m/s; acima de 400, a V_c
      tracejada e nenhuma abertura. **Confirmo**?
- [ok ] 5. «V_c × queda de pressão»: a equação com ρ1,m, ρ2,m e P1 do caso FIXOS e P2 de P1 a zero, com as quedas das
      fronteiras 50/100/200/400 m/s; numa linha real ρ2,m muda com P2, e o texto diz que a curva não é um modelo do
      escoamento. **Confirmo**?
- [ok ] 6. A caixa Chart com o choke: os dois do choke e a validação; vindo de outra análise abre na «abertura × V_c»,
      de um choke para outro fica o escolhido. **Confirmo**?
- [ok ] 7. O choke sem conta: o desenho com as entradas e a nota pedindo o cálculo; a Charts pede o cálculo.
      **Confirmo**?
- [ok ] 8. Uma análise de um tipo que esta versão não lê (um arquivo de uma versão mais nova): as abas dizem **This
      analysis (<tipo>) has no drawing.** e **… has no charts of its own …**, nunca «No erosion analysis selected».
      **Confirmo**?

Fica anotado, sem mudança nesta entrega: uma análise de EROSÃO com entradas que não valem (um arquivo editado à mão)
ainda diz «No erosion analysis selected» (o débito `DES-EROSAO-ENTRADA-INVALIDA`; o Messages diz o erro).

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_choke_RESULTADO.md` (uma cópia deste
arquivo, marcada), confira que ela tem as marcas, faça o commit dela e siga o `scripts/push_gate.ps1` como no
handoff (`docs/handoffs/HANDOFF_2026-12-19_choke.md`), com o ensaio (`PUSH_GATE_DRY`) primeiro.
