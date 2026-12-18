# Roteiro de validação pela tela — 2026-12-18, a fase 2 da janela principal: o choke e os ensaios de validação

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_janela_choke.py`,
`tests/unit/test_janela_graficos.py::test_validacao_pela_tela_sem_caso`, `tests/unit/test_dnv_equacoes.py` (o choke)
e `tests/unit/test_dnv_validacao.py`; os valores saem da tela real, offscreen, em
`arquivos/261218_confere_roteiro_fase2.py` → `.txt`. O resultado vai a
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_fase2_RESULTADO.md` (o dono).

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os commits — PowerShell

O pacote `erosion-rate-2026-12-18-fase2.bundle` vem na mensagem da conversa, com o `sha256`. Salve-o em
`E:\Erosion Rate\arquivos\` (fora do git). Ele traz 8 commits sobre `0a88abd` (o GitHub de hoje): os 6 da fase 2 e
os 2 dos dois ajustes que você marcou nos prints da primeira tentativa (o conserto e o docs; a Parte C).

Na primeira tentativa o `merge` recusou por causa deste roteiro e do RESULTADO soltos em `docs\sessions\` (não
rastreados), e o teste rodou no código antigo: aquelas marcas não valem. Este roteiro chega SÓ pelo pacote;
escreva o RESULTADO depois do merge.

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager rev-parse --short HEAD
(Get-FileHash 'arquivos\erosion-rate-2026-12-18-fase2.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-18-fase2.bundle'
```

⛔ PARE se: o `status` lista algum arquivo (um arquivo solto em `docs\sessions\` trava o fast-forward: mova-o para
`arquivos\`); o HEAD não é `0a88abd` (ou `cfbabc6` / `a18cf38`, se você já tinha puxado um pacote anterior desta
fase — o fast-forward funciona igual); o hash difere do da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-18-fase2.bundle' claude/project-thread-7t1pri
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -9
git --no-pager log -8 --format='%ae %ce'
```

⛔ PARE se o `merge --ff-only` recusar.
- [ok ] Os 8 commits novos no topo, de baixo para cima: `feat(core): minimum choke opening…`, `feat(gui): minimum
      choke opening window…`, `feat(core): program against the measured Appendix E tests`, `feat(gui): validation
      tests chart…`, `docs: record the main window phase 2…`, `docs: record the owner's confirmation of the
      factor-2 reading`, `fix(gui): combo boxes keep their longest item; erosion window keeps the print's
      proportion`, `docs: record the phase 2 screen adjustments`; todos os e-mails são o noreply.

## 1 · A catraca do Windows e a suíte

Nenhuma biblioteca nova (o `requirements.txt` não mudou).

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

- [ok ] A última linha diz **`CATRACA: PLATAFORMA PENDENTE`**, com a mesma contagem da última vez acima dela
      (**`8 diferentes`**, **`(2 ulps)`**) — esperado: os commits mudaram código vigiado (`choke_abertura.py`) e
      criaram outro (`validacao.py`) sem mudar nenhum número; a referência do Windows é do código anterior.

⛔ PARE se a catraca disser `DERIVA`, `VERSÃO` ou `PROVA`, ou outra contagem de diferentes: me mande a saída inteira.

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py registrar --plataforma
.\.venv\Scripts\python.exe scripts\catraca.py verificar
git --no-pager status -s
```

- [ok ] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 51 vigiados`** e depois **`CATRACA: OK`**
      (sistema win32, canônico linux).
- [ok ] O `status` mostra só ` M tests/baselines/gates/catraca.json` (e o `catraca_referencia_win32.txt`, se ele
      mudar).

```powershell
git add tests/baselines/gates/catraca.json
git add tests/baselines/gates/catraca_referencia_win32.txt
git commit -m "test(gates): register the Windows ratchet reference for the phase 2 code"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_fase2
```

- [ok ] A última linha do vigia: **`SUITE: PASS passed=232 failed=0 errors=0 skipped=2`** com `quedas=0 limites=0
      orfaos_depois=0` (as 2 puladas são as de sempre, só POSIX, em `test_projeto.py`).

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 234.

```powershell
.\.venv\Scripts\python.exe -m gui.main
```

# Parte A — a janela da abertura mínima de choke

## A1 · A janela abre pelo menu

- [ok ] **Tools** mostra, nesta ordem: **Erosion calculation…**, **Minimum choke opening…**, **Example dialog…**.
- [ok ] **Tools → Minimum choke opening…** abre a janela «Minimum choke opening», inteira na tela, com um botão só no
      pé: **Close**. Os campos vêm com: P1 **100.000** bara, P2 **40.000** bara, ρ1,m **300.0000** kg/m³, ρ2,m
      **200.0000** kg/m³, **Load unit** = **g/s**, **Sand load** = **0.050000000** g/s; os campos alinhados numa
      coluna só, nas duas molduras.

⭐ **Bate?**ok

## A2 · Calcular com os valores iniciais

- [ok ] **Calculate**: a tabela mostra
      **Throttling velocity V_c [m/s] = 219.08902300206645**, **Sand load [g/s] = 0.05**,
      **Minimum opening [% of maximum trim Cv] = 20.0**.
- [ ok] Embaixo: «Recommended operating range: 20.0 % to 100 % of the maximum trim Cv.» e «1 warning(s) — see the
      Messages panel.».
- [ok ] Na **Guidance table**, a célula da linha **0.01 ≤ sand < 0.1 g/s** e da coluna **200.0 ≤ V_c ≤ 400.0 m/s**
      (o **20.0 %**) aparece em destaque (fundo da cor de seleção, negrito); as outras, normais.
- [ok ] O painel **Messages → Warnings** diz «- Choke opening guidance is an example; adjust it to the choke vendor's
      recommendations.»; o **Log** termina com «Calculated: minimum choke opening.».

⭐ **Bate?**ok

## A3 · As outras unidades da carga

- [ok ] Troque **Load unit** para **ton/year**: a unidade ao lado do campo da carga passa a «ton/year».
- [ ok] P1 **30**, P2 **20**, ρ1,m **600**, ρ2,m **400**, a carga **10** ton/year, **Calculate**: V_c =
      **63.245553203367585**, Sand load [g/s] = **0.31709791983764585**, abertura **20.0**; a célula em destaque é a
      da linha **sand ≥ 0.1 g/s** e da coluna **50.0 ≤ V_c < 100.0 m/s**.
- [ ok] **Load unit** = **kg/s**, P1 **50**, P2 **49**, ρ1,m **800**, ρ2,m **790**, a carga **0.000005** kg/s,
      **Calculate**: V_c = **15.861031714362882**, Sand load [g/s] = **0.005**, abertura **5.0**; em destaque a linha
      **sand < 0.01 g/s** e a coluna **0.0 ≤ V_c < 50.0 m/s**; a faixa «5.0 % to 100 %».

⭐ **Bate?**ok

## A4 · Acima da tabela e o erro de entrada

- [ok ] **Load unit** = **g/s**, P1 **200**, P2 **1**, ρ1,m **1**, ρ2,m **1**, a carga **1**, **Calculate**: a tabela
      mostra só V_c = **6308.724118235002** e Sand load = **1.0** (sem abertura); a frase «The throttling velocity
      is above the guidance table: no minimum opening is given.»; nenhuma célula em destaque; o Warnings diz
      «- Throttling velocity 6309 m/s is above the guidance table (400 m/s).» (o aviso arredonda: débito conhecido
      `AVISOS-ARREDONDAM`; o número inteiro está na tabela).
- [ok ] P1 **40**, P2 **100**, ρ1,m **300**, ρ2,m **200**, a carga **0.05**, **Calculate**: a tabela fica vazia e a
      janela diz «Cannot calculate: P1-P2 must not be negative (got -60.0).».
- [ ok] **Close** fecha. Abra de novo: os campos voltaram aos iniciais de A1 (esperado, débito
      `CHOKE-PARAMETROS-PROJETO`).

⭐ **Bate?**ok

# Parte B — os ensaios de validação na aba Charts

## B1 · O gráfico sem caso no projeto

Com o programa recém-aberto (ou depois de **File → New**), sem calcular nenhum caso:

- [ok ] Aba **Charts**, **Chart** = **Validation tests**, **Draw**: o gráfico log-log com «Measured erosion rate
      [mm/ton]» na horizontal e «Calculated erosion rate [mm/ton]» na vertical; a reta preta da igualdade, as duas
      tracejadas vermelhas do fator 2; círculos azuis (o programa) e quadrados vazados cinza (o cálculo impresso);
      a legenda EMBAIXO do gráfico, fora dos eixos: «Calculated = measured», «Factor of 2», «Reference (printed)»,
      «This program».
- [ok ] O texto embaixo do **Draw** começa com «13 of 17 tests within a factor of 2 of the measured value (program /
      measured from 0.4249190107016897 to 2.121796028484691).».
- [ok ] A 3.ª linha: «Bend, air, 5 in: program 0.17061864971320195, measured 0.08041237113402062, ratio
      2.121796028484691 (printed calculation 0.17) mm/ton — outside the factor of 2».
- [ok ] Também marcados «— outside the factor of 2»: «Bend, air, 2 in (small scale)» (ratio 2.091823316094678) e
      «Bend, gas–liquid, 1 in, case 7» (0.4249190107016897) e «case 8» (0.47090157975630037). Os outros 13 sem a
      marca.
- [ok ] Nenhum texto do gráfico tem o nome da norma, número de tabela ou de secção, nem nome comercial de areia.

⭐ **Bate?**ok

## B2 · A língua e a exportação

- [ok ] **View → Language → Português**: a escolha vira «Ensaios de validação» e o texto começa com «13 de 17 ensaios
      dentro do fator 2 do valor medido…»; a linha da curva de 5 pol. diz «Curva, ar, 5 pol.: programa
      0.17061864971320195, medido 0.08041237113402062, razão 2.121796028484691 (cálculo impresso 0.17) mm/ton —
      fora do fator 2». O mesmo em **Español**. Volte a **English**.
- [ ok] A ferramenta de exportação da barra do gráfico grava `arquivos\validacao_fase2.png`; a imagem tem o gráfico
      e a legenda inteiros.

⭐ **Bate?**ok

# Parte C — os dois ajustes que você marcou nos prints

## C1 · A janela de erosão não nasce esticada

Com a janela principal no mesmo monitor de 2560 × 1440 da primeira tentativa:

- [ok ] **Tools → Erosion calculation…**: a janela nasce com cerca de 1459 × 1091 px por fora (a proporção do seu
      print de ontem, ~1,34 : 1), inteira num monitor, sem atravessar para o segundo. Na primeira tentativa ela
      nasceu com ~2910 px de largura (o sistema entregou os dois monitores como uma área só, ~5120 px).
- [ok ] Você ainda aumenta, diminui e maximiza a janela pela borda.

⭐ **Bate?** (Se ainda nascer larga, mande um print como o de ontem: a régua reproduz o caso de ~5120 px, mas não
o seu sistema.)

## C2 · As caixas de escolha mostram o texto inteiro

- [ok ] Em **English**, **Tools → Erosion calculation…**, os valores iniciais, **Calculate**, feche a janela. Depois
      **View → Language → Português**, aba **Gráficos**: a caixa **Gráfico** mostra
      «Sensibilidade a uma entrada» inteiro; abrindo a lista, «Função do ângulo de impacto F(α)» também cabe
      quando escolhido.
- [ ok] Com **Sensibilidade a uma entrada**: a caixa **Saída** mostra «Perda de espessura relativa E_L,m [mm/ton]»
      inteiro; a caixa **Entrada** mostra o nome inteiro de cada entrada da lista.
- [ok ] O mesmo em **Español** e em **English**; a coluna dos controles acompanha a língua (fica mais larga em
      português e espanhol) e nada dela some à direita.

⭐ **Bate?**ok

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_fase2_RESULTADO.md`, faça o commit dele e
siga o `scripts/push_gate.ps1` como no handoff (`docs/handoffs/HANDOFF_2026-12-18_fase2.md`), com o ensaio
(`PUSH_GATE_DRY`) primeiro.
