# Roteiro de validação pela tela — 2026-12-22, a verificação das dez respostas (D-2026-12-22-1)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_base_empirica.py`,
`test_janela_material_usuario.py`, `test_janela_graficos.py` e `test_edicao_2007.py`; os valores esperados foram lidos da
janela principal com o projeto de exemplo (`arquivos/261222_leituras_roteiro_verificacao.txt`, na nuvem). O resultado vai a
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_verificacao_RESULTADO.md` (o dono), DEPOIS de trazer os commits: uma CÓPIA
deste arquivo, marcada.

O que entrou: os ajustes das suas respostas 7.2, 7.4, 7.5, 8.1 e 8.2 do roteiro do material. O programa passa a avisar onde o
número não é o do material ou o do agente escolhido, e recusa o cavaco metálico sobre um material que não é aço. Nenhum
número calculado mudou. Nenhuma biblioteca nova. Este pacote SUBSTITUI o do material: ele leva os quatro commits dele e o seu
RESULTADO.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os commits — PowerShell

O pacote é `erosion-rate-2026-12-22-verificacao.bundle` e vem na mensagem da conversa com o `sha256`. Salve SÓ ele em
`E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\` nem em `docs\manual\`).

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager branch --show-current
git --no-pager ls-remote origin refs/heads/main
git --no-pager log --oneline c99ff5f..HEAD
git --no-pager status -s
(Get-FileHash 'arquivos\erosion-rate-2026-12-22-verificacao.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-22-verificacao.bundle'
```

⛔ PARE se: o ramo não é `main`; o `ls-remote` não começa com `c99ff5f` (o pacote do material já subiu: avise, o caminho é
outro); o `log` traz algo além dos quatro commits do material (`801b1c1`, `d5b2904`, `bdbd3cc`, `e5032ca`), do registro da
catraca do Windows e, se você o fez, do commit do RESULTADO; o hash difere do da mensagem; o `verify` não diz «is okay».

O seu `main` tem o registro da catraca do Windows por cima do pacote anterior, e ele se refaz na parte 1. O bloco guarda tudo
num ramo de segurança e no `stash` antes de avançar:

```powershell
git branch salva-2026-12-22
git stash push --include-untracked -m "antes da verificacao"
git fetch 'arquivos\erosion-rate-2026-12-22-verificacao.bundle' claude/project-thread-imq7j1
git reset --hard e5032ca
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -6
git --no-pager log -5 --format='%ae %ce'
Select-String -Path 'core\dnv\base_empirica.py' -Pattern '^def avisos'
Select-String -Path 'tests\unit\test_edicao_2007.py' -Pattern 'def test_a_causa_do_caso_10'
```

⛔ PARE se o `merge --ff-only` recusar ou se um dos `Select-String` não achar nada. («No local changes to save» no `stash` é
normal.)
- [ok ] Os 5 commits em cima do `e5032ca`, de baixo para cima: `docs: record the owner's user material UI run`, `fix(erosion):
      warn where the equation does not use the material or the agent`, `test(validation): tell the 2007 cause table by
      table`, `docs(manual): cover the basis of the equations without K`, `docs: record the check of the ten readings`; os
      e-mails são o noreply.

## 1 · A catraca e a suíte

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

- [ok ] **`CATRACA: PLATAFORMA PENDENTE`** (sistema win32). É o esperado: módulos de `core/` mudaram.

⛔ PARE se disser `DERIVA`, `VERSÃO` ou qualquer outra coisa que não `PLATAFORMA PENDENTE` ou `OK`.

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py registrar --plataforma
.\.venv\Scripts\python.exe scripts\catraca.py verificar
git add tests/baselines/gates/catraca.json
git add tests/baselines/gates/catraca_referencia_win32.txt
git commit -m "test(gates): register the Windows ratchet reference for the basis warnings"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_verificacao
Get-Content 'arquivos\vigia\roteiro_verificacao\status.json' -TotalCount 3
```

- [ok ] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 79 vigiados`** e depois **`CATRACA: OK`**.
- [ok ] A linha esperada: **`SUITE: PASS passed=927 failed=0 errors=0 skipped=2`**. Cole aqui a linha que saiu, por extenso
      (é a 2.ª linha do `status.json`):
      - vigia: `COLE_AQUI`

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 929: mande o arquivo
`arquivos\vigia\roteiro_verificacao\log.txt`.

```powershell
Copy-Item 'docs\manual\exemplos\projeto_exemplo.json' 'arquivos\exemplo_verificacao_261222.json'
.\.venv\Scripts\python.exe -m gui.main 'arquivos\exemplo_verificacao_261222.json'
```

Deixe a tela em **English** e **View → Decimal places** em **3**.

## A · O tubo reto

- [ ok] **Erosion 1 — Pipe bend**, **Edit inputs…**, **Component: Smooth straight pipe**: o **Target material** continua à
      vista. **Calculate**: E_L,m **9.140e-05** e «No warnings.».
- [ ok] **Target material: GRP/epoxy**, **Calculate**: o mesmo **9.140e-05** e «1 warning(s) — see the Messages panel.»: «The
      equation of this component is that of a steel pipe and does not use the material K. With «GRP/epoxy», the number shown is
      still the one for steel.».
- [ ok] **Target material: Carbon steel** e **Erosive agent: Proppant (crushed)**, **Calculate**: o mesmo **9.140e-05** e um
      aviso: «… With Proppant (crushed), steel erodes more than with quartz (K = 6.000e-09, against 2.000e-09): the expected
      erosion is higher than the one shown.».

## B · O cavaco metálico e o K de um material frágil

- [ok ] Na mesma janela: **Component: Pipe bend**, **Target material: GRP/epoxy**, **Erosive agent: Metal chips**; na aba
      **Sand**, marque **given** na **Particle density** e digite `7800`. **Calculate**: «Cannot calculate: There is no
      guidance for Metal chips on GRP/epoxy: the recommended practice gives it for steel only.».
- [ ok] **Target material: User-defined material**, marque as três caixas **given** da moldura (os números são os do aço
      carbono) e **Calculate**: E_L,m **0.037** e «3 warning(s)»; um deles, «For Metal chips, there is guidance on steel only:
      check that the user-defined material is a steel.».
- [ok ] **Erosive agent: Quartz sand**, desmarque o **given** da **Particle density**, e **Angle curve F(α): brittle**,
      **Calculate**: E_L,m **0.005** e «1 warning(s)»: «… (90° for a brittle material). A K measured at 30° gives one third of
      the right erosion.».

## C · A densidade da partícula na sonda e os pontos fora de faixa

- [ ok] **Target material: Carbon steel**, **Component: Intrusive erosion probe**, **Erosive agent: Barite**, **Calculate**:
      E_L,m **2.317e-04** e um aviso: «The particle density (4400.000 kg/m³) is outside the model application range [2000.000,
      3000.000] kg/m³.».
- [ ok] **Component: Pipe bend**, **Erosive agent: Quartz sand**, **Calculate**: E_L,m **0.014**, «No warnings.». **OK**.
- [ ok] Aba **Charts**, **Sensitivity to one input**, **Input varied: Inner diameter**, **From** `0.5`, **To** `1.5`, **Number
      of points** `11`, **Draw**: o texto abaixo do gráfico diz «5 of 11 points are outside a range: the application range of
      the model or the velocities of the material test.». Com **To** em `1.0`, o texto some.
- [ ok] Feche o programa SEM gravar.

⭐ **Bate?** Mande um print do Messages com os avisos.

## D · Os manuais

- [ok ] **Help → User manual**: «Edition 4», 53 páginas; a Seção 10 tem **The agent and the material** e **The straight pipe
      and the downstream side of the weld**.
- [ ok] Com a tela em **Português**, **Ajuda → Manual técnico**: «Edição 5», 37 páginas; a Seção 7 tem **As equações sem K**, e
      a 20.3 diz a causa tabela por tabela, com o caso 10 sem causa determinada.

⭐ **Bate?**ok

## F · As cinco leituras, para você confirmar (hoje W5; o texto inteiro em `docs/DECISOES.md`, D-2026-12-22-1)

- [ok ] 1. O tubo reto e o lado a jusante da solda são de tubo de aço com quartzo: com outro material ou outro agente o número é
      o mesmo, e um aviso diz de que ele é e para que lado erra. O programa não multiplica pela razão dos K. **Confirmo**?
- [ok ] 2. O cavaco metálico é recusado sobre um material da biblioteca que não é aço; sobre o material do usuário, a conta sai
      com um aviso. **Confirmo**?
- [ ok] 3. O aviso do ângulo do K sai com todo material do usuário, também o frágil. **Confirmo**?
- [ ok] 4. A densidade da partícula é conferida em todo componente, e a sensibilidade diz quantos pontos estão fora de uma
      faixa. **Confirmo**?
- [ok ] 5. A causa é dita por tabela: a E-4 sai da F(α) de 2007; o caso 10 fica sem causa determinada; a E-5 é um indício; a E-3
      sai das duas edições. **Confirmo**?

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_verificacao_RESULTADO.md` (uma cópia deste arquivo,
marcada, com a linha da suíte colada) e siga o handoff (`docs/handoffs/HANDOFF_2026-12-22_verificacao.md`): o commit dele, o
ensaio (`PUSH_GATE_DRY`) e o push. ⚠️ O commit da catraca do Windows nasce no SEU PC: se preferir o push pela nuvem, mande
também o arquivo `tests\baselines\gates\catraca.json`.
