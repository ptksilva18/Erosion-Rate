# Roteiro de validação pela tela — 2026-12-18, ÚNICO: a persistência e a fase 1 da janela principal

Este roteiro junta as duas entregas de 2026-12-18 numa corrida só e SUBSTITUI os dois roteiros separados
(`ROTEIRO_VALIDACAO_UI_2026-12-18_persistencia.md` fica como registro; não rode o §0 dele). A preparação, o
matplotlib, o registro da catraca do Windows e a suíte acontecem UMA vez, no §0 e no §1.

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_persistencia.py`,
`tests/unit/test_projeto.py`, `tests/unit/test_janela_graficos.py`, `tests/unit/test_geometria.py` e
`tests/unit/test_sensibilidade_vida.py`; os valores da Parte B saem de `arquivos/261218_valores_roteiro_fase1.py` e
foram conferidos pela tela real em `arquivos/261218_confere_roteiro_fase1.py` (depois do rebase, a mesma saída). O
resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_combinado_RESULTADO.md` (o dono).

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os commits — PowerShell

O pacote `erosion-rate-2026-12-18.bundle` vem na mensagem da conversa, com o `sha256`. Salve-o em
`E:\Erosion Rate\arquivos\` (fora do git). Ele traz 7 commits sobre `d297d30`: os 4 da persistência e os 3 da
fase 1.

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager rev-parse --short HEAD
(Get-FileHash 'arquivos\erosion-rate-2026-12-18.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-18.bundle'
```

⛔ PARE se: o `status` lista algum arquivo; o HEAD não é `d297d30` (ou `f7dab5c`, se você já tinha puxado o pacote
da persistência — o fast-forward funciona igual); o hash difere do da mensagem; o `verify` não
diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-18.bundle' claude/project-thread-7t1pri
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -8
git --no-pager log -7 --format='%ae %ce'
```

⛔ PARE se o `merge --ff-only` recusar.
- [ ok] Os 7 commits novos no topo, de baixo para cima: `fix(i18n): …`, `feat(project): …`, `feat(gui): complete the
      file actions…`, `docs: record the persistence front…`, `feat(core): component geometry…`, `feat(gui): draw
      the component…`, `docs: record the main window phase 1…`; todos os e-mails são o noreply.

## 1 · O matplotlib, a catraca do Windows (uma vez) e a suíte

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -c "import matplotlib; print(matplotlib.__version__)"
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

- [ok ] O matplotlib imprime a versão (3.10 ou mais nova).
- [ok ] A última linha da catraca diz **`CATRACA: PLATAFORMA PENDENTE`** e, acima, **`8 diferentes`** e **`(2 ulps)`**
      — esperado: as duas entregas mudaram código vigiado (`core/projeto.py`; os desenhos e as varreduras) sem
      mudar nenhum número, e a referência do Windows é do código anterior.

⛔ PARE se a catraca disser `DERIVA`, `VERSÃO` ou `PROVA`, ou outra contagem de diferentes: me mande a saída inteira.

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py registrar --plataforma
.\.venv\Scripts\python.exe scripts\catraca.py verificar
git --no-pager status -s
```

- [nok ] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 50 vigiados`** e depois **`CATRACA: OK`**
      (sistema win32, canônico linux).
- [ok ] O `status` mostra só ` M tests/baselines/gates/catraca.json` (e o `catraca_referencia_win32.txt`, se ele
      mudar).

```powershell
git add tests/baselines/gates/catraca.json
git add tests/baselines/gates/catraca_referencia_win32.txt
git commit -m "test(gates): register the Windows ratchet reference for the 2026-12-18 code"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_2026-12-18
```

- [ok ] A última linha do vigia: **`SUITE: PASS passed=211 failed=0 errors=0`** com `quedas=0 limites=0
      orfaos_depois=0`.

Uma pasta de rascunho e um arquivo inválido para a Parte A, e o programa:

```powershell
New-Item -ItemType Directory -Force 'arquivos\roteiro_persistencia' | Out-Null
Set-Content -Path 'arquivos\roteiro_persistencia\ruim.json' -Value '{' -NoNewline
.\.venv\Scripts\python.exe -m gui.main
```

# Parte A — a persistência, os ícones, o tamanho da janela de erosão e o nome

## A1 · Os ícones

- [ok ] A barra de ferramentas mostra **quatro ícones**: New, Open, Save e Save As (passe o mouse: aparece o nome).
- [ok ] O **File** mostra os mesmos quatro ícones ao lado de New, Open…, Save e Save As….
- [ok ] A barra de título e a **barra de tarefas do Windows** mostram o ícone do programa (um quadrado azul-petróleo
      com uma curva de tubo cinza e uma marca laranja), e não o ícone do Python.

⭐ **Bate?**ok

## A2 · A janela de erosão no tamanho do print

- [ok ] Com a janela principal maximizada, **Tools → Erosion calculation…** abre com cerca de **1459 × 1091 px**
      (o tamanho do seu print, ~57 % da largura e ~78 % da altura da tela), centrada.
- [ok ] O título da janela é **Erosion calculation** (sem «DNV»).
- [ok ] Aumentar, diminuir, maximizar e restaurar continuam funcionando; trocar de aba e **Calculate** não mudam o
      tamanho.

⭐ **Bate?**ok

## A3 · As alterações não salvas e o Save As

- [ ok] Programa recém-aberto: o título é **Untitled — Erosion Rate**, sem `*`.
- [ok ] **Tools → Erosion calculation…**, mudar **Inner diameter** para **0.20000** e dar **OK**: o título vira
      **Untitled* — Erosion Rate** (o `*` = alteração não salva).
- [ ok] **File → New**: aparece a pergunta **Unsaved changes** com **Save**, **Discard** e **Cancel**. Escolher
      **Cancel**: nada muda (o `*` continua e a árvore ainda mostra **Erosion case: Pipe bend**).
- [ok ] **File → Save As…**: ir até `E:\Erosion Rate\arquivos\roteiro_persistencia`, digitar só **teste** e salvar.
      O arquivo criado é **teste.json**; o título vira **teste.json — Erosion Rate**, sem `*`; o **Log** diz
      `Saved E:\Erosion Rate\arquivos\roteiro_persistencia\teste.json.`
- [ok ] Na janela de erosão, diâmetro **0.30000** e **OK**: `*` de novo. Fechar o programa pelo **X**: a pergunta
      aparece; **Cancel** → o programa continua aberto, com o `*`.
- [ ok] **File → Save** (Ctrl+S): o `*` some, sem diálogo (o projeto já tem arquivo).
- [ok ] O erro de gravação. Numa **SEGUNDA** janela do PowerShell (a primeira está presa ao programa):

```powershell
Set-Location 'E:\Erosion Rate'
Set-ItemProperty -Path 'arquivos\roteiro_persistencia\teste.json' -Name IsReadOnly -Value $true
```

- [ok ] De volta ao programa: diâmetro **0.40000** e **OK** (`*`), depois **Ctrl+S**: aparece a mensagem
      **Could not save teste.json: …** terminando em «The file on disk was not changed.»; o `*` continua.
      Na segunda janela do PowerShell, tirar o somente-leitura e conferir que não sobrou arquivo temporário:

```powershell
Set-ItemProperty -Path 'arquivos\roteiro_persistencia\teste.json' -Name IsReadOnly -Value $false
Get-ChildItem -Force 'arquivos\roteiro_persistencia' | Select-Object Name
```

- [ ok] ⛔ PARE se a lista tiver mais que **ruim.json** e **teste.json** (nenhum `.teste.json.….tmp`). De volta ao
      programa, **Ctrl+S**: agora salva e o `*` some.

⭐ **Bate?**

## A4 · Abrir

- [ok ] **File → Open…** começa na pasta `arquivos\roteiro_persistencia`. Abrir **ruim.json**: a mensagem diz
      **Could not open ruim.json: the file is not valid JSON (line 1, column 2)**; o projeto aberto continua o
      **teste.json**.
- [ok ] **File → New** (sem pergunta: não há alteração), depois **File → Open…** → **teste.json**: a árvore mostra
      **Erosion case: Pipe bend**; o título **teste.json — Erosion Rate**, sem `*`; a aba **Model** já mostra a curva
      desenhada (sem calcular) e a aba **Results** está vazia; na janela de erosão o diâmetro é **0.40000**
      (**Cancel** para fechar).
- [ok ] Fechar o programa (sem alteração, não pergunta nada). No PowerShell:

```powershell
.\.venv\Scripts\python.exe -m gui.main 'arquivos\roteiro_persistencia\teste.json'
```

- [ok ] O programa abre já com **teste.json** carregado (o título **teste.json — Erosion Rate**).

⭐ **Bate?**ok

## A5 · O nome da norma fora da tela

- [ok ] **Help → About**: o texto diz «Sand particle erosion in piping components.», a versão do modelo e que a
      referência e os termos de uso estão no README — sem «DNV».
- [ok ] Na aba **Results** da janela de erosão, a nota de precisão fala em «the calculation reference», sem «DNV».
- [ok ] **View → Language → Português** e **Español**: o título da janela de erosão, o About e a nota, nas duas
      línguas, também sem «DNV». Voltar a **English**.

⭐ **Bate?**ok

Feche o programa e abra de novo, vazio, para a Parte B:

```powershell
.\.venv\Scripts\python.exe -m gui.main
```

# Parte B — a fase 1 da janela principal: o desenho e os gráficos

## B1 · A aba Model: o desenho do componente

- [ ok] As abas do centro: **Model · Results · Charts**. Sem caso no projeto, a aba Model diz «No erosion case yet:
      open Tools → Erosion calculation… to define one.».
- [ok ] Monte o exemplo da norma pela **Tools → Erosion calculation…** (Pipe bend, Carbon steel, Quartz sand,
      **Single component (> 10 D upstream)**, D **0.10000 m**, R **1.500**; velocidades **5.0000** e **10.0000**;
      densidades **800.000** e **100.0000**; viscosidades **0.001000000** e **0.000015000**, as quatro com
      **given**; partícula **250.000 µm**, densidade desmarcada; **ton/year**, carga **0.1**; massa total
      desmarcada) e aperte **Calculate** e **OK**. A aba Results mostra **0.014395967310546785** [mm/ton].
- [ ok] A aba Model mostra «Pipe bend — dimensioned drawing»: a curva com a parede externa e a interna, a trajetória
      tracejada azul até o ponto vermelho na parede externa, e as cotas **`D = 0.1 m`**,
      **`R·D = 0.15000000000000002 m`** e **`α = 30.000000000000004 °`**.
- [ ok] A tabela abaixo: Inner diameter D **0.1** m; Radius of curvature R (pipe diameters) **1.5** D; Centreline
      radius R·D **0.15000000000000002** m; Impact angle α **30.000000000000004** °. A nota diz que a curva é
      desenhada com 90° de deflexão, que o modelo não usa.
- [ok] A roda do mouse aproxima e afasta; arrastar move; **Fit view** volta ao desenho inteiro.
- [ok ] **Export…** em `arquivos\roteiro_persistencia\fase1_curva.png`, `.svg` e `.pdf`: os três abrem e mostram o
      mesmo desenho (o PDF em A4 paisagem).

⭐ **Bate?**ok

## B2 · A aba Charts

- [ ok] O **Calculate** do B1 já desenhou a aba Charts (não precisa apertar **Draw**): **Chart: Sensitivity to one
      input**; Input varied **Superficial liquid velocity [m/s]**; Result plotted **Relative thickness loss E_L,m
      [mm/ton]**; From **1.2500**, To **10.0000**, Number of points **101**. A curva desce um pouco de
      0.011965759425261673 (1.25 m/s) até o mínimo 0.011744066367582167 (1.8625 m/s) e depois sobe até
      0.023869540188196713 (10 m/s); o ponto de operação vermelho em x = 5; o texto
      **`Operating point: x = 5.0, y = 0.014395967310546785`** (o mesmo número da aba Results) e nenhuma lacuna.
- [ ok] **Chart: Accumulated loss and life**, Erosion allowance **3.0000 mm**, Time span **25.00**. **Draw**: a reta
      E(t) de 0 a 25 anos, a linha horizontal da espessura admissível e os textos
      **`Annual loss E_L,y = 0.0014395967310546786 mm/year`**,
      **`Life to consume 3.0 mm: 2083.916929848915 years`** e
      **`The life is beyond the time span shown (25.0 years).`**
- [ ok] Erosion allowance **0.0100** → **Draw**: **`Life to consume 0.01 mm: 6.94638976616305 years`** e a linha
      vertical «Life» aparece no gráfico, perto de 7 anos.
- [ok ] **Chart: Impact angle function F(α)** → **Draw**: a curva de 0° a 90° com a legenda **F(α) — Carbon steel**
      e o texto **`Case: α = 30.000000000000004°, F(α) = 0.9889530017542579`**.
- [ ok] A barra do gráfico: o disquete exporta em PNG, SVG e PDF (`arquivos\roteiro_persistencia\fase1_grafico.*`).

⭐ **Bate?**ok

## B3 · Outro caso limpa o resultado antigo

- [ok ] Abra a janela de erosão, troque o componente para **Blinded tee** e aperte **OK** SEM calcular.
- [ok ] A aba **Results** fica vazia (o resultado era da curva); a aba Model mostra o tê cego cotado; a aba Charts
      diz «Press Draw to calculate and plot this case.». Com **F(α)** e **Draw**: «The Blinded tee model does not
      use the impact angle function F(α).».
- [ok ] **File → Save As…** `arquivos\roteiro_persistencia\caso_fase1.json`, **File → New**, **File → Open…** o mesmo
      arquivo: o desenho do tê volta sem calcular; a aba Results fica vazia.

⭐ **Bate?**ok

## B4 · As três línguas e a tela pequena

- [ok ] **View → Language → Português**: as abas **Modelo · Resultados · Gráficos**; o título do desenho, a tabela, as
      notas, os botões, os controles e os textos dos gráficos em português (ex.: «Sensibilidade a uma entrada»). O
      mesmo em **Español**. Volte a **English**. (Conhecido, débito `GRAF-ESCOLHA-CORTADA`: em português a caixa
      «Gráfico» corta o nome longo «Função do ângulo de impacto F(α)» até você alargar a coluna dos controles.)
- [ ok] Em nenhum texto novo da tela aparece o nome da norma nem número de secção.
- [ok ] Diminua a janela principal até o mínimo: as abas Model e Charts rolam por dentro, os controles dos gráficos
      não se sobrepõem.

⭐ **Bate?**ok

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_combinado_RESULTADO.md`, faça o commit dele e
siga o `scripts/push_gate.ps1` como no handoff (`docs/handoffs/HANDOFF_2026-12-18_fase1.md`), com o ensaio
(`PUSH_GATE_DRY`) primeiro.
