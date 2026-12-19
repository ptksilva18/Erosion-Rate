# Roteiro de validação pela tela — 2026-12-18, o desenho da rota: a entrada e a saída, os textos e as cotas que se arrastam (BUGS.md §13)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_janela_rota_arranjo.py`.
O resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_desenho_rota_RESULTADO.md` (o dono), DEPOIS de
trazer os commits: uma CÓPIA deste arquivo, marcada (o próprio roteiro fica sem marcas). Confira, antes do commit,
que a cópia salva tem mesmo as suas marcas (o RESULTADO da fase 3 foi publicado sem elas; o arquivo marcado que você
mandou na conversa entrou no lugar, neste pacote).

O que mudou na tela, pedido no fim do roteiro da fase 3: no isométrico da rota, a entrada e a saída marcadas;
**Reverse flow** na janela da rota; o número dos nós, o nome dos eixos e o texto das cotas arrastam-se com o mouse,
presos ao seu ponto por uma linha tracejada; a linha de cota anda só na perpendicular do tubo; o arranjo vai com o
projeto, sem mudar o cálculo; **Reset layout** volta ao automático. Nenhum número de erosão mudou: a catraca do
Linux deu PROVA (o código vigiado mudou, os números não), e o Windows pede o registro de plataforma (§1).

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os 3 commits — PowerShell

O pacote tem um NOME NOVO, `erosion-rate-2026-12-18-desenho-rota.bundle`, e vem na mensagem da conversa com o
`sha256`. Salve SÓ ele em `E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\`: um arquivo solto lá trava o
fast-forward; este roteiro chega pelo próprio pacote).

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager rev-parse --short HEAD
(Get-FileHash 'arquivos\erosion-rate-2026-12-18-desenho-rota.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-18-desenho-rota.bundle'
```

⛔ PARE se: o `status` lista algum arquivo; o HEAD não é `60ce545`; o hash difere do da mensagem; o `verify` não diz
«is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-18-desenho-rota.bundle' claude/project-thread-0sdpyx
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -4
git --no-pager log -3 --format='%ae %ce'
Select-String -Path 'gui\desenhos\cena.py' -Pattern 'class TextoMovel'
Select-String -Path 'core\geometria\arranjo.py' -Pattern 'def validar'
```

⛔ PARE se o `merge --ff-only` recusar, ou se um dos `Select-String` não achar nada (o código novo não entrou).
- [ ok] Os 3 commits no topo, de baixo para cima: `feat(core): route drawing layout and marked inlet and outlet`,
      `feat(gui): drag route labels and dimension lines tied to their points`, `docs: record the route drawing
      adjustments`; em cima do `60ce545`; os e-mails são o noreply.
- [ ok] Os `Select-String` mostram `class TextoMovel(QGraphicsSimpleTextItem):` e `def validar(bruto: Any) -> dict[str,
      dict]:`.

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

- [ok ] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 57 vigiados`** e depois **`CATRACA: OK`**.
- [ok ] O `status` mostra só ` M tests/baselines/gates/catraca.json` (e o `catraca_referencia_win32.txt`, se ele
      mudar).

```powershell
git add tests/baselines/gates/catraca.json
git add tests/baselines/gates/catraca_referencia_win32.txt
git commit -m "test(gates): register the Windows ratchet reference for the route drawing layout"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_desenho_rota
```

- [ok ] A última linha do vigia: **`SUITE: PASS passed=354 failed=0 errors=0 skipped=2`** com `quedas=0 limites=0
      orfaos_depois=0`. (Copie essa linha no RESULTADO, por extenso.)

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 356.

```powershell
.\.venv\Scripts\python.exe -m gui.main
```

## A · A entrada e a saída (em English)

- [ ok] **Tools → New erosion analysis…**, deixe os valores que abrem, **Calculate**, feche.
- [ok ] **Tools → New route analysis…**, **Line** = Production line, **Base erosion analysis** = a Erosion 1, e os
      mesmos 4 nós da fase 3 (x, y, z, componente, R): 1: `0`, `0`, `0`, **Intrusive erosion probe** ·
      2: `12.5`, `0`, `0`, **Pipe bend**, R `1.5` · 3: `12.5`, `0`, `-7.25`, **Blinded tee** ·
      4: `12.5`, `6`, `-7.25`, **(none)**. O botão **Reverse flow** fica entre **Remove node** e **Import CSV…**.
      **Calculate**, **OK**.
- [ok ] **Model**: o nó 1 diz **1 (inlet)** e o nó 4 **4 (outlet)**, cada texto um pouco ao lado do círculo, sem
      cobri-lo; os nós 2 e 3 só com o número. Uma seta no começo do tubo 1–2, apontando para o nó 2, e outra no fim
      do tubo 3–4, chegando ao nó 4.
- [ok ] Ao lado de **Export…**, o botão **Reset layout**, apagado (nada foi arrastado). Embaixo, a nota que diz o que
      se arrasta, que fica preso ao ponto e que vai com o projeto sem mudar o cálculo.

⭐ **Bate?** Mande um print da aba Model.

## B · Arrastar (a aba Model, a Route 1 selecionada)

- [ok ] **File → Save As…** em `arquivos\teste_desenho_rota.json` (o título fica sem `*`).
- [ok ] Arraste o número **2** para longe do nó: uma linha tracejada cinza liga o nó 2 ao texto e acompanha o arraste.
      Ao soltar: o título ganha o `*`; a árvore segue **Route 1 — Production line | Calculated**; a aba Results e as
      cores do desenho não mudam; **Reset layout** acende.
- [ok ] Arraste o texto **L = 12.5 m**: a tracejada sai do meio da linha de cota até o texto.
- [ ok] Arraste o nome de um eixo (**E (x)**): ele também fica preso ao seu eixo pela tracejada.
- [ok ] Agarre a LINHA de cota do tubo 1–2 (a linha, não o texto) e arraste na diagonal: ela anda só na perpendicular
      do tubo (afasta ou aproxima, nunca escorrega ao longo dele); as duas linhas de chamada seguem presas às pontas
      do tubo; as pontas de seta e o texto vão junto.
- [ok ] Um clique num texto, sem arrastar: nada muda.
- [ok ] A roda aproxima e afasta; arrastar o FUNDO (fora de texto e de cota) move a vista, também com o desenho
      inteiro à vista.

⭐ **Bate?** Mande um print com os textos arrastados.

## C · As línguas, o arquivo e o Reset layout

- [ ok] **View → Language → Português**: os textos arrastados ficam onde estavam; **1 (entrada)**, **4 (saída)**, o
      botão **Restaurar arranjo**. **Español**: **1 (entrada)**, **4 (salida)**, **Restaurar disposición**. Volte a
      **English**.
- [ok ] **File → Save** (o `*` some), **File → New**, **File → Open** `arquivos\teste_desenho_rota.json`, selecione a
      Route 1: o desenho volta com os textos e a linha de cota onde você os deixou (sem cores: abrir não calcula;
      **F5** calcula e as cores voltam, os textos no lugar).
- [ ok] **Reset layout**: tudo volta ao automático, as tracejadas somem, o botão apaga, o título ganha o `*`.

⭐ **Bate?**ok

## D · Reverse flow

- [ok ] **Edit inputs…** da Route 1, **Reverse flow**: a tabela vira de cabeça para baixo — 1: `12.5`, `6.0`,
      `-7.25`, (none) · 2: Blinded tee · 3: Pipe bend, R `1.5` · 4: Intrusive erosion probe. **Reverse flow** de
      novo volta à ordem original; deixe invertida.
- [ok ] **Calculate**: as 6 linhas na nova ordem (Straight pipe 1–2, Node 2 — Blinded tee, Straight pipe 2–3, Node 3 —
      Pipe bend, Straight pipe 3–4, Node 4 — Intrusive erosion probe). **OK**.
- [ ok] **Model**: **1 (inlet)** agora no ponto (12.5, 6, -7.25) e **4 (outlet)** na sonda, em (0, 0, 0); as setas
      no sentido novo.
- [ok ] Saiba: o arranjo vale pelo NÚMERO do nó e pelo par da cota (D-2026-12-18-7). Se você arrastar um texto e
      depois inverter, ele segue preso pela tracejada ao ponto que tem aquele número agora; **Reset layout** volta ao
      automático.

⭐ **Bate?**ok

## E · A leitura para você confirmar (D-2026-12-18-7, hoje W5)

- [ ok] Os NÓS não se arrastam com o mouse: a coordenada é dado de projeto e muda-se na tabela, onde o número é
      exato. Arrastam-se só os textos e as linhas de cota. Marque **Confirmo** ou diga o que prefere.

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_desenho_rota_RESULTADO.md` (uma cópia deste
arquivo, marcada), confira que ela tem as marcas, faça o commit dela e siga o `scripts/push_gate.ps1` como no
handoff (`docs/handoffs/HANDOFF_2026-12-18_desenho_rota.md`), com o ensaio (`PUSH_GATE_DRY`) primeiro.
