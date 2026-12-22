# Roteiro de validação pela tela — 2026-12-22, a segunda verificação (D-2026-12-22-2)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_base_empirica.py`,
`test_janela_material_usuario.py`, `test_janela_analises.py` e `test_edicao_2007.py`; os valores esperados foram lidos da
janela principal com o projeto de exemplo (`arquivos/261222_leituras_roteiro_segunda.txt`, na nuvem). O resultado vai a
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_segunda_RESULTADO.md` (o dono), DEPOIS de trazer os commits: uma CÓPIA deste
arquivo, marcada.

O que entrou: o seu RESULTADO da verificação, e os ajustes das respostas 1 e 5. Nenhum número calculado mudou. Nenhuma
biblioteca nova.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os commits — PowerShell

O pacote é `erosion-rate-2026-12-22-segunda.bundle` e vem na mensagem da conversa com o `sha256`. Salve SÓ ele em
`E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\` nem em `docs\manual\`).

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager branch --show-current
git --no-pager ls-remote origin refs/heads/main
git --no-pager log --oneline f7aa818..HEAD
git --no-pager status -s
(Get-FileHash 'arquivos\erosion-rate-2026-12-22-segunda.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-22-segunda.bundle'
```

⛔ PARE se: o ramo não é `main`; o `ls-remote` não começa com `c99ff5f` (o pacote anterior já subiu: avise, o caminho é
outro); o `log` traz algo além do registro da catraca do Windows e, se você o fez, do commit do RESULTADO; o hash difere do
da mensagem; o `verify` não diz «is okay».

O seu `main` tem o registro da catraca do Windows por cima do pacote anterior, e ele se refaz na parte 1. O bloco guarda tudo
num ramo de segurança e no `stash` antes de avançar:

```powershell
git branch salva-2026-12-22-b
git stash push --include-untracked -m "antes da segunda verificacao"
git fetch 'arquivos\erosion-rate-2026-12-22-segunda.bundle' claude/project-thread-imq7j1
git reset --hard f7aa818
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -7
git --no-pager log -6 --format='%ae %ce'
Select-String -Path 'core\dnv\base_empirica.py' -Pattern '^def perda_relativa'
Select-String -Path 'tests\unit\test_edicao_2007.py' -Pattern 'def test_a_f_alfa_de_2007_e_a_causa_mais_provavel'
```

⛔ PARE se o `merge --ff-only` recusar ou se um dos `Select-String` não achar nada. («No local changes to save» no `stash` é
normal.)
- [ ok] Os 6 commits em cima do `f7aa818`, de baixo para cima: `docs: record the owner's basis warnings UI run`,
      `fix(erosion): say to which side the steel number errs for another material`, `fix(charts): count the points out of
      range in the velocity curves`, `test(validation): 2007 is the likely cause of Table E-4, not the only one`,
      `docs(manual): cover the side of the error and the likely cause of Table E-4`, `docs: record the second check of the
      readings`; os e-mails são o noreply.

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
git commit -m "test(gates): register the Windows ratchet reference for the side of the error"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_segunda
Get-Content 'arquivos\vigia\roteiro_segunda\status.json' -TotalCount 3
```

- [ok ] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 79 vigiados`** e depois **`CATRACA: OK`**.
- [ok ] A linha esperada: **`SUITE: PASS passed=938 failed=0 errors=0 skipped=2`**. Cole aqui a linha que saiu, por extenso
      (é a 2.ª linha do `status.json`):
      - vigia: `COLE_AQUI`

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 940: mande o arquivo
`arquivos\vigia\roteiro_segunda\log.txt`.

```powershell
Copy-Item 'docs\manual\exemplos\projeto_exemplo.json' 'arquivos\exemplo_segunda_261222.json'
.\.venv\Scripts\python.exe -m gui.main 'arquivos\exemplo_segunda_261222.json'
```

Deixe a tela em **English** e **View → Decimal places** em **3**.

## A · O lado do erro no tubo reto

- [ok ] **Erosion 1 — Pipe bend**, **Edit inputs…**, **Component: Smooth straight pipe**, **Target material: GRP/epoxy**,
      **Calculate**: E_L,m **9.140e-05** e «1 warning(s)». O aviso, no Messages, termina em «this material loses more
      thickness than steel: the expected erosion is higher than the one shown.».
- [ok ] **Target material: Silicon carbide SiC**, **Calculate**: o mesmo **9.140e-05**, e o aviso termina em «the program does
      not say to which side the number errs.».
- [ok ] **Target material: Carbon steel**, **Component: Pipe bend**. Na aba do fluido, **Superficial gas velocity** em `120`.
      **Calculate**: E_L,m **11.426**, «No warnings.». **OK**.

## B · Os pontos fora de faixa na gestão de areia

- [ok ] **Sand management 1**, **Edit inputs…**, **Calculate** (3 avisos), **OK**. Aba **Charts**, **Acceptable sand against
      velocity**: o texto abaixo do gráfico diz «20 of 101 points are outside a range: the application range of the model or
      the velocities of the material test.».
- [ ok] Feche o programa SEM gravar.

## F · As três leituras, para você confirmar (hoje W5; o texto inteiro em `docs/DECISOES.md`, D-2026-12-22-2)

- [ok ] 1. No tubo reto e no lado a jusante da solda, o aviso diz para que lado o número erra com um material dúctil da lista;
      com um material frágil, ou com o seu próprio material, ele diz que o programa não sabe o lado. **Confirmo**?
- [ok ] 2. As curvas contra a velocidade da gestão de areia e da sonda dizem quantos pontos estão fora de uma faixa, conferidos
      com a areia que cada ponto mostra. **Confirmo**?
- [ok ] 3. A F(α) de 2007 é a causa mais provável da Tabela E-4, e não a provada: um raio de 4.50 a 4.515 diâmetros com a F(α)
      de hoje também daria os 11 casos. **Confirmo**?

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_segunda_RESULTADO.md` (uma cópia deste arquivo,
marcada, com a linha da suíte colada). Depois, um bloco de cada vez:

```powershell
Set-Location 'E:\Erosion Rate'
git add docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_segunda_RESULTADO.md
git commit -m "docs: record the owner's second check UI run"
git --no-pager status -s
$env:PUSH_GATE_DRY = "1"
& .\scripts\push_gate.ps1
Remove-Item Env:PUSH_GATE_DRY
```

⛔ PARE se o `status` listar algo, ou se o ensaio não terminar em `SUITE: PASS passed=938 failed=0 errors=0 skipped=2` e
`PUSH_GATE: ENSAIO - tudo verde`.

```powershell
& .\scripts\push_gate.ps1
git --no-pager ls-remote origin refs/heads/main
git --no-pager rev-parse HEAD
```

O veredito: o `ls-remote` = o `rev-parse HEAD`. ⚠️ O commit da catraca do Windows nasce no SEU PC: se preferir o push pela
nuvem, mande o arquivo `tests\baselines\gates\catraca.json` e o `catraca_referencia_win32.txt` da mesma pasta.
