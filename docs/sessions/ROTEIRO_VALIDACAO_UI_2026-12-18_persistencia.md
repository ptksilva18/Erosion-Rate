# Roteiro de validação pela tela — 2026-12-18: a persistência, os ícones, o tamanho da janela de erosão e o nome

> ⚠️ SUBSTITUÍDO por `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_combinado.md` (as duas entregas de 2026-12-18
> numa corrida só: a Parte A dele é este roteiro, com a preparação e a catraca uma vez). Este fica como registro.

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_persistencia.py` e
`tests/unit/test_projeto.py`. O resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_persistencia_RESULTADO.md`
(o dono). Rode um bloco de cada vez e confira o ✔ antes do próximo.

## 0 · Preparação — PowerShell, na raiz do repositório

Bloco 0a — o registro da catraca deste sistema (a PROVA do Linux deixou o win32 pendente, D-2026-12-17-5):

```powershell
Set-Location 'E:\Erosion Rate'
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

- [ ] ✔ A última linha diz **`CATRACA: PLATAFORMA PENDENTE`** e, acima, **`8 diferentes`** e **`(2 ulps)`**. Se disser
      outra coisa, PARE e mande a saída.

Bloco 0b — registrar e conferir:

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py registrar --plataforma
.\.venv\Scripts\python.exe scripts\catraca.py verificar
git --no-pager status -s
```

- [ ] ✔ **`CATRACA: registrada PLATAFORMA`** e depois **`CATRACA: OK`** (sistema win32); o `status` mostra só
      ` M tests/baselines/gates/catraca.json` (e o `catraca_referencia_win32.txt`, se ele mudar).

Bloco 0c — o commit do registro (com o seu Git, como da outra vez) e a suíte:

```powershell
git add tests/baselines/gates/catraca.json
git add tests/baselines/gates/catraca_referencia_win32.txt
git commit -m "test(gates): register the Windows ratchet reference after the project-file proof"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_persistencia
```

- [ ] ✔ A última linha do vigia: **`SUITE: PASS passed=147 failed=0 errors=0`** com `quedas=0 limites=0 orfaos_depois=0`.

Bloco 0d — uma pasta de rascunho e um arquivo inválido para o passo 4:

```powershell
New-Item -ItemType Directory -Force 'arquivos\roteiro_persistencia' | Out-Null
Set-Content -Path 'arquivos\roteiro_persistencia\ruim.json' -Value '{' -NoNewline
.\.venv\Scripts\python.exe -m gui.main
```

## 1 · Os ícones

- [ ] A barra de ferramentas mostra **quatro ícones**: New, Open, Save e Save As (passe o mouse: aparece o nome).
- [ ] O **File** mostra os mesmos quatro ícones ao lado de New, Open…, Save e Save As….
- [ ] A barra de título e a **barra de tarefas do Windows** mostram o ícone do programa (um quadrado azul-petróleo
      com uma curva de tubo cinza e uma marca laranja), e não o ícone do Python.

⭐ **Bate?**

## 2 · A janela de erosão no tamanho do print

- [ ] Com a janela principal maximizada, **Tools → Erosion calculation…** abre com cerca de **1459 × 1091 px**
      (o tamanho do seu print, ~57 % da largura e ~78 % da altura da tela), centrada.
- [ ] O título da janela é **Erosion calculation** (sem «DNV»).
- [ ] Aumentar, diminuir, maximizar e restaurar continuam funcionando; trocar de aba e **Calculate** não mudam o
      tamanho.

⭐ **Bate?**

## 3 · As alterações não salvas e o Save As

- [ ] Programa recém-aberto: o título é **Untitled — Erosion Rate**, sem `*`.
- [ ] **Tools → Erosion calculation…**, mudar **Inner diameter** para **0.20000** e dar **OK**: o título vira
      **Untitled* — Erosion Rate** (o `*` = alteração não salva).
- [ ] **File → New**: aparece a pergunta **Unsaved changes** com **Save**, **Discard** e **Cancel**. Escolher
      **Cancel**: nada muda (o `*` continua e a árvore ainda mostra **Erosion case: Pipe bend**).
- [ ] **File → Save As…**: ir até `E:\Erosion Rate\arquivos\roteiro_persistencia`, digitar só **teste** e salvar.
      O arquivo criado é **teste.json**; o título vira **teste.json — Erosion Rate**, sem `*`; o **Log** diz
      `Saved E:\Erosion Rate\arquivos\roteiro_persistencia\teste.json.`
- [ ] Na janela de erosão, diâmetro **0.30000** e **OK**: `*` de novo. Fechar o programa pelo **X**: a pergunta
      aparece; **Cancel** → o programa continua aberto, com o `*`.
- [ ] **File → Save** (Ctrl+S): o `*` some, sem diálogo (o projeto já tem arquivo).
- [ ] O erro de gravação. Numa **SEGUNDA** janela do PowerShell (a primeira está presa ao programa):

```powershell
Set-Location 'E:\Erosion Rate'
Set-ItemProperty -Path 'arquivos\roteiro_persistencia\teste.json' -Name IsReadOnly -Value $true
```

- [ ] De volta ao programa: diâmetro **0.40000** e **OK** (`*`), depois **Ctrl+S**: aparece a mensagem
      **Could not save teste.json: …** terminando em «The file on disk was not changed.»; o `*` continua.
      Na segunda janela do PowerShell, tirar o somente-leitura e conferir que não sobrou arquivo temporário:

```powershell
Set-ItemProperty -Path 'arquivos\roteiro_persistencia\teste.json' -Name IsReadOnly -Value $false
Get-ChildItem -Force 'arquivos\roteiro_persistencia' | Select-Object Name
```

- [ ] ✔ A lista tem só **ruim.json** e **teste.json** (nenhum `.teste.json.….tmp`). De volta ao programa,
      **Ctrl+S**: agora salva e o `*` some.

⭐ **Bate?**

## 4 · Abrir

- [ ] **File → Open…** começa na pasta `arquivos\roteiro_persistencia`. Abrir **ruim.json**: a mensagem diz
      **Could not open ruim.json: the file is not valid JSON (line 1, column 2)**; o projeto aberto continua o
      **teste.json**.
- [ ] **File → New** (sem pergunta: não há alteração), depois **File → Open…** → **teste.json**: a árvore mostra
      **Erosion case: Pipe bend**; o título **teste.json — Erosion Rate**, sem `*`; na janela de erosão o diâmetro
      é **0.40000** (**Cancel** para fechar).
- [ ] Fechar o programa (sem alteração, não pergunta nada). No PowerShell:

```powershell
.\.venv\Scripts\python.exe -m gui.main 'arquivos\roteiro_persistencia\teste.json'
```

- [ ] O programa abre já com **teste.json** carregado (o título **teste.json — Erosion Rate**).

⭐ **Bate?**

## 5 · O nome da norma fora da tela

- [ ] **Help → About**: o texto diz «Sand particle erosion in piping components.», a versão do modelo e que a
      referência e os termos de uso estão no README — sem «DNV».
- [ ] Na aba **Results** da janela de erosão, a nota de precisão fala em «the calculation reference», sem «DNV».
- [ ] **View → Language → Português** e **Español**: o título da janela de erosão, o About e a nota, nas duas
      línguas, também sem «DNV». Voltar a **English**.

⭐ **Bate?**
