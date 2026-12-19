# Roteiro de validação pela tela — 2026-12-18, a fase 3: a rota com o isométrico (BUGS.md §12)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_janela_rota.py`. O
resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_fase3_RESULTADO.md` (o dono), DEPOIS de trazer os
commits.

O que mudou na tela: **Tools → New route analysis…** (a linha de produção ou a anular, nó a nó, com a perda anual
de cada componente); na aba Model o isométrico colorido pela perda; na Results uma linha por componente; na Charts
as barras por componente; o Properties não corta mais um valor longo (em toda análise). Nenhum número de erosão
mudou: a catraca do Linux deu PROVA (o código vigiado mudou, os números não), e o Windows pede o registro de
plataforma (§1).

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os 3 commits — PowerShell

O pacote tem um NOME NOVO, `erosion-rate-2026-12-18-fase3.bundle`, e vem na mensagem da conversa com o `sha256`.
Salve SÓ ele em `E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\`: um arquivo solto lá trava o
fast-forward; este roteiro chega pelo próprio pacote).

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager rev-parse --short HEAD
(Get-FileHash 'arquivos\erosion-rate-2026-12-18-fase3.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-18-fase3.bundle'
```

⛔ PARE se: o `status` lista algum arquivo; o HEAD não é `2daa84d`; o hash difere do da mensagem; o `verify` não diz
«is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-18-fase3.bundle' claude/project-thread-0sdpyx
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -4
git --no-pager log -3 --format='%ae %ce'
Select-String -Path 'gui\dialogs\rota.py' -Pattern 'class JanelaRota'
Select-String -Path 'core\geometria\isometrico.py' -Pattern 'COS_30 = '
```

⛔ PARE se o `merge --ff-only` recusar, ou se um dos `Select-String` não achar nada (o código novo não entrou).
- [ok ] Os 3 commits no topo, de baixo para cima: `feat(core): route analysis with isometric geometry and
      per-component erosion`, `feat(gui): route window, isometric Model view and per-component bars`, `docs: record
      phase 3, the route analysis`; os e-mails são o noreply.
- [ok ] Os `Select-String` mostram `class JanelaRota(JanelaAcessivel):` e `COS_30 = math.sqrt(3.0) / 2.0`.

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

- [ok ] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 56 vigiados`** e depois **`CATRACA: OK`**.
- [ok ] O `status` mostra só ` M tests/baselines/gates/catraca.json` (e o `catraca_referencia_win32.txt`, se ele
      mudar).

```powershell
git add tests/baselines/gates/catraca.json
git add tests/baselines/gates/catraca_referencia_win32.txt
git commit -m "test(gates): register the Windows ratchet reference for the route analysis"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_fase3
```

- [ok ] A última linha do vigia: **`SUITE: PASS passed=337 failed=0 errors=0 skipped=2`** com `quedas=0 limites=0
      orfaos_depois=0`. (Copie essa linha no RESULTADO, por extenso.)

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 339.

```powershell
.\.venv\Scripts\python.exe -m gui.main
```

## A · Uma rota de produção (em English)

- [ok ] **Tools → New erosion analysis…**, deixe os valores que abrem (eles têm areia), **Calculate**, feche.
- [ok ] **Tools → New route analysis…**: **Line** = Production line; **Base erosion analysis** = a Erosion 1. A nota
      embaixo diz o que vem da base.
- [ ok] A tabela nasce com 2 nós. Deixe 4 nós (**Add node**) e digite, nó a nó (x, y, z, componente, R):
      1: `0`, `0`, `0`, **Intrusive erosion probe** · 2: `12.5`, `0`, `0`, **Pipe bend**, R `1.5` ·
      3: `12.5`, `0`, `-7.25`, **Blinded tee** · 4: `12.5`, `6`, `-7.25`, **(none)**.
      A célula R fica apagada em todo nó que não é curva.
- [ok ] **Calculate**: a tabela de baixo com 6 linhas na ordem do escoamento (Node 1 — Intrusive erosion probe,
      Straight pipe 1–2, Node 2 — Pipe bend, Straight pipe 2–3, Node 3 — Blinded tee, Straight pipe 3–4) e o texto
      «Highest annual loss: …» com o item e o número inteiro.
- [ok ] **OK**. Na árvore, debaixo da Erosion 1: **Route 1 — Production line | Calculated**, selecionada.

⭐ **Bate?** Mande um print da janela da rota com a tabela de baixo.

## B · As abas e o Properties

- [ok ] **Model**: o título «Production line — isometric»; os tubos em perspectiva isométrica (os horizontais a
      30°), os nós numerados de 1 a 4, a seta no 1.º tubo, os eixos E (x), N (y), Up (z) num canto sem encavalar;
      as cotas **L = 12.5 m**, **L = 7.25 m**, **L = 6.0 m**. Cada componente numa cor: o de maior perda em vermelho.
- [ok ] A legenda: **Total route length (true length) = 25.75 m**, **Deflection at node 2 … = 90.0 °**, **… node 3 …
      = 90.0 °** e uma linha por componente com o quadradinho da cor e o número inteiro. A legenda rola depois de 8
      linhas e o desenho continua com a maior parte da aba.
- [ok ] **Results**: a variável **Annual thickness loss E_L,y [mm/year]**: os mesmos 6 itens e os mesmos números da
      janela da rota.
- [ok ] **Charts**: **Route: loss per component** já desenhado: uma barra por item, nas cores do Model, o maior com a
      borda grossa; o rótulo do eixo de baixo inteiro, sem corte na borda; os números exatos no texto à esquerda.
- [ok ] **Properties**: Inputs com Line, Base erosion analysis, Number of nodes = 4 e cada nó
      («(12.5, 0.0, 0.0) m · Pipe bend · R = 1.5 D»); Results com Summary, «Node 1», «Pipe 1–2», … e o número
      inteiro. NENHUM valor cortado: estreite o dock Properties arrastando a divisa — os valores quebram a linha e
      continuam inteiros. Selecione a Erosion 1: os valores dela também inteiros.

⭐ **Bate?** Mande um print da janela principal com a aba Model.

## C · O que é recusado, o CSV e a cadeia

- [ ok] **Edit inputs…** da Route 1; no nó 2, x = `12,5` (vírgula) → **Calculate**: a mensagem diz que «12,5» não é
      um número (ponto decimal), também no Messages; nada foi guardado. Volte a `12.5`.
- [ ok] Troque o componente do nó 2 para **(none)** → **Calculate**: recusa dizendo que a direção muda 90.0° sem curva
      nem tê; a Route 1 fica **Input error** na árvore (o Calculate guarda as entradas, como na janela de erosão) e
      o Model mostra o erro. Volte o nó 2 para **Pipe bend**, R `1.5`, **Calculate** (Calculated de novo) e **OK**.
- [ok ] Crie o CSV de teste:

```powershell
Set-Content -Path 'arquivos\rota_teste.csv' -Encoding ascii -Value 'x;y;z;component;r','0;0;0;;','10;0;0;curva;3','10;10;0;;'
```

- [ok ] **Tools → New route analysis…**, **Line** = Annulus line, **Import CSV…** → `arquivos\rota_teste.csv`: 3 nós
      na tabela (o 2 com Pipe bend, R 3.0) e, embaixo, «3 nodes read from …». **Calculate**, **OK**: na árvore,
      **Route 2 — Annulus line**.
- [ok ] Mude a Erosion 1 (**Edit inputs…**, outro valor de areia, **OK** sem calcular): a Erosion 1 e as duas
      rotas ficam **Out of date**. Selecione a Route 1 e **F5**: o Messages diz «Calculated: Erosion 1 …» ANTES de
      «Calculated: Route 1 …»; as duas ficam Calculated, e a Route 2 segue Out of date (ela não está na cadeia da
      Route 1) até o F5 dela.
- [ ok] Tente apagar a Erosion 1 (**Del**): recusado, porque as rotas dependem dela.
- [ok ] **File → Save As…** em `arquivos\teste_fase3.json`, **File → New**, **File → Open** o arquivo: a árvore volta
      com as três análises (sem resultado: abrir não calcula); **F5** na Route 1 refaz tudo.

⭐ **Bate?**ok

## D · As línguas

- [ok ] **View → Language → Português**: a janela da rota, a árvore («Rota 1 — Linha de produção»), o título do Model
      («Linha de produção — isométrico»), os eixos «L (x)», «N (y)», «Cima (z)», a legenda, as barras e o Properties
      em português, sem texto cortado. **Español** o mesmo. Volte a **English**.

⭐ **Bate?**ok

## E · As leituras para você confirmar (D-2026-12-18-6, hoje W5)

Para cada uma, marque **Confirmo** ou diga o que prefere:
- [Confirmo ] 1. Uma linha usa UM estado de escoamento, o da análise de erosão base (sem hidráulica ao longo da linha).
- [ Confirmo] 2. Curva e tê só onde a direção muda; solda e sonda só onde não muda; redução só no último nó; esquina sem
      curva nem tê é recusada.
- [Confirmo ] 3. A deflexão aparece mas não entra no modelo da curva (ele depende só do R).
- [Confirmo ] 4. Deflexão comparada com zero EXATO: um quase reto é recusado com o ângulo, e você corrige a coordenada.
- [ Confirmo] 5. Recalcular a rota calcula antes a base que não estiver calculada.
- [ Confirmo] 6. Números só com ponto decimal (a vírgula é recusada, nunca adivinhada).
- [ Confirmo] 7. A linha anular usa a areia da base. **Pergunta**: no seu uso, a linha anular leva areia?

E uma pergunta aberta desde a estrutura: **o que mais você quer ver no Properties?**

Ficou bom, mas é preciso definir entrada e saída da tubulação, além disso, ser possível arrastar com mouse, alterar posição dos textos, dimensões de forma bem dinamica, mas sempre atrelado ao ponto para não ficar bagunçado.

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_fase3_RESULTADO.md` (uma cópia deste arquivo,
marcada — o próprio roteiro fica sem marcas), faça o commit dele e siga o `scripts/push_gate.ps1` como no handoff
(`docs/handoffs/HANDOFF_2026-12-18_fase3.md`), com o ensaio (`PUSH_GATE_DRY`) primeiro.
