# Roteiro de validação pela tela — 2026-12-21, o material do usuário e a edição de 2007 (D-2026-12-21-7 e -8)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_material_usuario.py`,
`test_janela_material_usuario.py` e `test_edicao_2007.py`; os valores esperados foram lidos da janela principal com o
projeto de exemplo (`arquivos/261221_leituras_roteiro_material.txt`, na nuvem). O resultado vai a
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-21_material_RESULTADO.md` (o dono), DEPOIS de trazer os commits: uma CÓPIA
deste arquivo, marcada.

O que entrou: quatro débitos fechados. O **material do usuário** na análise de erosão (o K e o n digitados, ou os de uma
análise de ensaio do projeto), e a **causa dos desvios** E-3, E-4 e E-5, achada com a edição de 2007 da norma. Nenhum
número que já existia mudou. Nenhuma biblioteca nova.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os commits — PowerShell

O pacote é `erosion-rate-2026-12-21-material.bundle` e vem na mensagem da conversa com o `sha256`. Salve SÓ ele em
`E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\` nem em `docs\manual\`).

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager branch --show-current
git --no-pager log --oneline -1
(Get-FileHash 'arquivos\erosion-rate-2026-12-21-material.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-21-material.bundle'
```

⛔ PARE se: o ramo não é `main`; a última linha do `log` não começa com `c99ff5f`; o `status` lista algo; o hash difere do
da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-21-material.bundle' claude/project-thread-imq7j1
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -5
git --no-pager log -4 --format='%ae %ce'
Select-String -Path 'core\dnv\material_alvo.py' -Pattern '^def conta'
Select-String -Path 'tests\unit\test_edicao_2007.py' -Pattern '^def f_2007'
```

⛔ PARE se o `merge --ff-only` recusar ou se um dos `Select-String` não achar nada.
- [ok ] Os 4 commits em cima do `c99ff5f`, de baixo para cima: `test(validation): reproduce Appendix E with the 2007 edition
      of the reference`, `feat(material): use a user-defined material in the erosion calculation`, `docs(manual): cover the
      user-defined material and the 2007 edition`, `docs: record the 2007 edition and the user-defined material`; os
      e-mails são o noreply.

## 1 · A catraca e a suíte

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

- [ ok] **`CATRACA: PLATAFORMA PENDENTE`** (sistema win32). É o esperado: módulos de `core/` mudaram, e a referência do
      Windows se registra no Windows.

⛔ PARE se disser `DERIVA`, `VERSÃO` ou qualquer outra coisa que não `PLATAFORMA PENDENTE` ou `OK`.

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py registrar --plataforma
.\.venv\Scripts\python.exe scripts\catraca.py verificar
git add tests/baselines/gates/catraca.json
git add tests/baselines/gates/catraca_referencia_win32.txt
git commit -m "test(gates): register the Windows ratchet reference for the user material"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_material
Get-Content 'arquivos\vigia\roteiro_material\status.json' -TotalCount 3
```

- [ ok] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 78 vigiados`** e depois **`CATRACA: OK`**.
- [ok ] A linha esperada: **`SUITE: PASS passed=895 failed=0 errors=0 skipped=2`**. Cole aqui a linha que saiu, por extenso
      (é a 2.ª linha do `status.json`):
      - vigia: `COLE_AQUI`

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 897: mande o arquivo
`arquivos\vigia\roteiro_material\log.txt`.

```powershell
Copy-Item 'docs\manual\exemplos\projeto_exemplo.json' 'arquivos\exemplo_material_261221.json'
.\.venv\Scripts\python.exe -m gui.main 'arquivos\exemplo_material_261221.json'
```

Deixe a tela em **English** e **View → Decimal places** em **3**.

## A · O material digitado

- [ok ] **Erosion 1 — Pipe bend**, **Edit inputs…**, **Calculate**: E_L,m **0.014** e «No warnings.». O valor exato, na dica
      do número: `0.0143959673105467…`.
- [ok ] **Target material: User-defined material** (a última opção): aparece a moldura **User-defined material**, com o K
      `2e-09`, o n `2.600` e a densidade `7800.000` apagados, cada um com a marca **given** desmarcada. **Calculate**:
      «Cannot calculate: The user-defined material needs K [(m/s)^−n].».
- [ok ] Marque as três caixas **given** (os números são os do aço carbono) e **Calculate**: o mesmo **0.014**, com o mesmo
      valor exato na dica; as duas últimas linhas da tabela são **Material velocity exponent n**, **2.600**, e **Material
      density ρ_t**, **7800.000**; «1 warning(s) — see the Messages panel.»: «The K of the user-defined material must be the
      one at the angle where F(α) = 1 (close to 35° for a ductile material). A K measured at 90° gives an erosion 40 % lower
      than the right one.».

## B · O K e o n de um ensaio do projeto

- [ ok] Na mesma janela, **Material K and n: from a material test analysis of the project**: o K e o n somem, e aparece
      **Material test: Material test 1**. Troque a densidade para `7750` e **Calculate**: E_L,m **0.010** (na dica,
      `0.00959829068158…`), K **1.860e-09**, n **2.475**, «2 warning(s)»; o segundo: «The impact velocity of 15.000 m/s is
      outside the velocities of the material test (20.000 to 200.000 m/s): the loss there is an extrapolation of the
      fit.». **OK**.
- [ok ] Na árvore, a **Erosion 1** está debaixo da **Material test 1**, e a **Route 1** e a **Sand management 1** debaixo da
      Erosion 1. O **Properties** da Erosion 1 mostra **Material test: Material test 1**, o K, o n, a densidade e **Angle
      curve F(α): ductile**.
- [ok ] **Material test 1**, **Edit inputs…**, troque a primeira perda, `3.1e-06`, por `3.3e-06` e **OK** sem calcular: a
      Material test 1 e a Erosion 1 ficam **Out of date**. **Erosion 1**, **Recalculate**: a Material
      test 1, a Erosion 1, a Route 1 e a Sand management 1 ficam **Calculated**, com K **2.183e-09** e n **2.441** no
      Properties da Erosion 1.
- [ok ] **Material test 1**, **Edit → Delete**: recusado, com «Material test 1 cannot be deleted because other analyses depend
      on it: Erosion 1 — Pipe bend, Route 1 — Production line, Sand management 1. Delete those first.».

⭐ **Bate?** Mande um print da janela de erosão com a moldura do material.

## C · A curva frágil, a solda e o tubo reto

- [ok ] **Erosion 1**, **Edit inputs…**, **Angle curve F(α): brittle**, **Calculate**: E_L,m **0.003**, F(α) **0.333**, e só
      «1 warning(s)» (o da velocidade; o do ângulo some). **OK**. Aba **Charts**, **Impact angle function F(α)**: uma reta
      de 0 a 1.
- [ok ] **Edit inputs…**, **Angle curve F(α): ductile**, **Component: Welded joint — flow-facing side**, **Calculate**: «4
      warning(s)»; um deles, «This model was established for steel: check that the user-defined material is a steel.».
- [ ok] **Component: Smooth straight pipe**: a moldura do material some. **Calculate**: E_L,m **9.140e-05** e «No warnings.».
      **Cancel**.
- [ ok] **View → Language → Português** e depois **Español**, com a janela de erosão aberta de novo em cada língua numa
      **Curva** com o material do usuário: nenhum texto cortado. Volte para **English** e feche o programa SEM gravar.

⭐ **Bate?**ok

## D · Os manuais

- [ok ] **Help → User manual**: o PDF em inglês, 51 páginas, «Edition 3»; a Seção 10 com o **User-defined material** e a 18
      com a **Figure 33**.
- [ok ] Com a tela em **Português**, **Ajuda → Manual técnico**: 36 páginas, «Edição 4»; a 20.3 diz a causa dos desvios
      E-3, E-4 e E-5, e a 7 o material do usuário.

⭐ **Bate?**

## F · As dez leituras, para você confirmar (hoje W5; o texto inteiro em `docs/DECISOES.md`)

O material do usuário (D-2026-12-21-7):

- [ok ] 7.1 Nada é completado: o número que falta para a conta com o nome dele; os valores apagados da janela só contam com a
      marca «informado». **Confirmo**?
- [ok ] 7.2 Com todo material dúctil do usuário, o aviso do ângulo do K sai em toda conta; o programa não corrige sozinho.
      **Confirmo**?
- [ ok] 7.3 Fora das velocidades ensaiadas, um aviso de extrapolação; os avisos do ensaio vão também à erosão. **Confirmo**?
- [ ok] 7.4 O programa não sabe se o material é um aço: recusa um agente que não é quartzo nem cavaco metálico, e avisa na
      face da solda e na sobre-espessura pequena da gestão de areia. **Confirmo**?
- [ok ] 7.5 O tubo reto e o lado a jusante da solda não usam o material: nada dele é pedido nem mostrado ali. **Confirmo**?
- [ok ] 7.6 O arquivo com um material da biblioteca grava-se como antes; com o do usuário, uma versão anterior do programa
      mostra a análise com o motivo de não ser lida, sem a perder. O ensaio em uso não se apaga. **Confirmo**?

A edição de 2007 (D-2026-12-21-8):

- [ok ] 8.1 Os débitos E3, E4 e E5 fecham como «causa achada, sem conserto»: o Apêndice E sai da edição de 2007. A norma não o
      diz; é o que os números mostram, e os manuais o dizem assim. **Confirmo**?
- [ok ] 8.2 O caso 10 da E-4 (a velocidade do gás no lugar da mistura) e a densidade da E-5 são lidos como erros de entrada das
      tabelas, não do modelo. **Confirmo**?
- [ok ] 8.3 A F(α) de 2007 não é oferecida no programa, e os limites de desvio do acervo ficam como estavam. **Confirmo**?
- [ok ] 8.4 A régua leva os números que a edição de 2007 imprime, como o acervo já leva os do Apêndice E; nada do texto nem o
      PDF entram no GitHub. **Confirmo**?

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-21_material_RESULTADO.md` (uma cópia deste arquivo,
marcada, com a linha da suíte colada) e siga o handoff (`docs/handoffs/HANDOFF_2026-12-21_material.md`): o commit dele, o
ensaio (`PUSH_GATE_DRY`) e o push. ⚠️ O commit da catraca do Windows nasce no SEU PC: se preferir o push pela nuvem, mande
também o arquivo `tests\baselines\gates\catraca.json`.
