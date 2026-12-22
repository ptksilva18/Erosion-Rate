# Roteiro de validação pela tela — 2026-12-22, a preparação do CFD (a etapa F1, D-2026-12-22-3)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_janela_cfd.py` e
`test_cfd_*.py`; os valores esperados foram lidos da janela principal com o projeto de exemplo
(`arquivos/261222_leituras_roteiro_cfd.txt`, na nuvem). O resultado vai a
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_cfd_f1_RESULTADO.md` (o dono), DEPOIS de trazer os commits: uma CÓPIA deste
arquivo, marcada.

O que entrou: uma análise nova, **CFD setup**, que escolhe o ponto de maior erosão e corta a geometria em volta dele. Ela ainda
não simula nada e não usa o solver: este roteiro não depende da F0. Nenhum número que já existia mudou. Nenhuma biblioteca nova.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os commits — PowerShell

O pacote é `erosion-rate-2026-12-22-cfd-f1.bundle` e vem na mensagem da conversa com o `sha256`. Salve SÓ ele em
`E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\` nem em `docs\manual\`).

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager branch --show-current
git --no-pager ls-remote origin refs/heads/main
git --no-pager log --oneline ef1a165..HEAD
git --no-pager status -s
(Get-FileHash 'arquivos\erosion-rate-2026-12-22-cfd-f1.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-22-cfd-f1.bundle'
```

⛔ PARE se: o ramo não é `main`; o `ls-remote` não começa com `ef1a165`; o `log` traz algo além de, no máximo, o `c5e7096`; o
`status` lista algo; o hash difere do da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-22-cfd-f1.bundle' claude/project-thread-k1wonf
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -7
git --no-pager log -6 --format='%ae %ce'
Select-String -Path 'core\cfd\recorte.py' -Pattern '^def recortar'
Select-String -Path 'gui\dialogs\cfd.py' -Pattern '^class JanelaCFD'
```

⛔ PARE se o `merge --ff-only` recusar ou se um dos `Select-String` não achar nada.
- [ ok] Os 6 commits em cima do `ef1a165`, de baixo para cima: `docs: record the confirmed second check readings`,
      `feat(cfd): find the hot spots and cut the exact geometry around one`, `feat(gui): add the CFD setup analysis`,
      `docs(manual): add the CFD setup to both manuals`, `fix(gui): count the colour square when measuring a legend column`,
      `docs: record the first step of the CFD phase`; os e-mails são o noreply.

## 1 · A catraca e a suíte

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

- [ok ] **`CATRACA: PLATAFORMA PENDENTE`** (sistema win32). É o esperado: módulos novos em `core/`.

⛔ PARE se disser `DERIVA`, `VERSÃO` ou qualquer outra coisa que não `PLATAFORMA PENDENTE` ou `OK`.

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py registrar --plataforma
.\.venv\Scripts\python.exe scripts\catraca.py verificar
git add tests/baselines/gates/catraca.json
git add tests/baselines/gates/catraca_referencia_win32.txt
git commit -m "test(gates): register the Windows ratchet reference for the CFD setup"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_cfd_f1
Get-Content 'arquivos\vigia\roteiro_cfd_f1\status.json' -TotalCount 3
```

- [ok ] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 90 vigiados`** e depois **`CATRACA: OK`**.
- [ ok] A linha esperada: **`SUITE: PASS passed=1064 failed=0 errors=0 skipped=2`**. Cole aqui a linha que saiu, por extenso
      (é a 2.ª linha do `status.json`):
      - vigia: `COLE_AQUI`

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 1066: mande o arquivo
`arquivos\vigia\roteiro_cfd_f1\log.txt`.

```powershell
Copy-Item 'docs\manual\exemplos\projeto_exemplo.json' 'arquivos\exemplo_cfd_f1_261222.json'
.\.venv\Scripts\python.exe -m gui.main 'arquivos\exemplo_cfd_f1_261222.json'
```

Deixe a tela em **English** e **View → Decimal places** em **3**.

## A · Os pontos quentes e o corte da rota

- [ok ] Na árvore, **CFD setup 1** está debaixo da **Route 1 — Production line**. **Edit inputs…** e **Calculate**: a lista
      **Hot spot** passa a ter 10 pontos, do `#1 · Node 6 — Reducer` ao `#10 · Straight pipe 5–6`.
- [ ok] No resumo: **Upstream length 0.500**, **Target length 0.043**, **Downstream length 1.000**, **Total length 1.543**, e
      «2 warning(s)». **OK**.
- [ok ] No Messages, os dois avisos: a linha acaba antes da saída (1.000 m de tubo reto acrescentados) e a sonda do nó 5 ficou de
      fora, a 4.500 m da entrada; com 55.000 D ela entra.

## B · Os três desenhos

- [ok ] Aba **Model**, caixa **Hot spots**: a rota com os pontos numerados, o alvo em vermelho e a faixa clara do corte no nó 6. Os
      números não se cobrem.
- [ok ] Na tabela embaixo do desenho, nenhum nome acaba em «…»: a linha `#3 · Node 4 — Welded joint` termina em **E_L,y**.
- [ok ] Clique no **#2** (a curva do nó 2): ele vira o alvo, e o título diz **Target: #2 · Node 2 — Pipe bend**.
- [ok ] Caixa **Cut geometry**: a curva em escala, com as cotas dos três comprimentos: **0.500**, **0.236** e **1.000** m.
      Arraste uma cota; **Reset layout** a devolve.
- [ ok] Caixa **3D view**: o corte em 3D, com o tubo reto dos dois lados da curva; gire com o mouse.

## C · Um riser

- [ok ] **Tools → New CFD setup analysis…**, **Base analysis: Flexible riser 1**: aparece o campo **Flow direction**.
      **Calculate**: 36 pontos, em ordem de raio, o `#1 · Profile point 36`; **Upstream length 0.750**, **Target length
      17.057**, **Downstream length 1.500**, **Total length 19.307**. **Cancel**.
- [ok ] Feche o programa SEM gravar.

## F · As nove leituras, para você confirmar (hoje W5; o texto inteiro em `docs/DECISOES.md`, D-2026-12-22-3)

- [ok ] 1. Os pontos quentes vão da maior perda anual para a menor; num riser calculado com o MBR de projeto, do menor raio do
      perfil para o maior. **Confirmo**?
- [ ok] 2. O alvo é o componente inteiro; num trecho reto, 10 diâmetros no meio dele; num ponto de riser, o arco em que uma
      partícula vinda reta ainda bate na parede de fora (os 17 m do exemplo). Os dois últimos se editam. **Confirmo**?
- [ok ] 3. Antes do alvo vale o maior de dois comprimentos: 5 diâmetros para a entrada copiar o escoamento, e o que a areia,
      solta parada, precisa para alcançar o fluido (5 constantes de tempo). Não achei fonte publicada para os 5 diâmetros: é
      uma escolha minha, editável. **Confirmo**?
- [ok ] 4. Depois do alvo, 10 diâmetros para todo componente, como ponto de partida; o teste de refluxo decide depois da
      simulação. O plano previa um valor por tipo de componente. **Confirmo**?
- [ok ] 5. O corte nunca passa no meio de um componente e se alonga quando precisa; onde a linha acaba, segue com tubo reto, com
      aviso. No riser, a entrada ganha 5 diâmetros de tubo reto. **Confirmo**?
- [ ok] 6. A linha pelos pontos de um riser passa por todos sem quebra; o raio dela perto de um ponto fica em volta do raio da
      conta, e não igual, e a tela mostra os dois. **Confirmo**?
- [ok ] 7. São recusadas: a rota em que as curvas não cabem nos trechos, a curva de raio que não passa de meio diâmetro, a redução
      de 90°, o perfil que volta sobre si mesmo e a galeria de choke como base. **Confirmo**?
- [ok ] 8. A deflexão de uma curva calculada sozinha começa em 90° e o escoamento no riser começa de baixo para cima, os dois
      editáveis. O comprimento da perna cega do tê e a forma da solda e da sonda só se pedem na etapa da malha. **Confirmo**?
- [ ok] 9. O arquivo do projeto guarda só o ponto que você escolheu, e a lista se refaz da base; por isso ele fica no formato 2
      (o plano previa o 3). **Confirmo**?

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_cfd_f1_RESULTADO.md` (uma cópia deste arquivo, marcada,
com a linha da suíte colada). Depois, um bloco de cada vez:

```powershell
Set-Location 'E:\Erosion Rate'
git add docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_cfd_f1_RESULTADO.md
git commit -m "docs: record the owner's CFD setup UI run"
git --no-pager status -s
$env:PUSH_GATE_DRY = "1"
& .\scripts\push_gate.ps1
Remove-Item Env:PUSH_GATE_DRY
```

⛔ PARE se o `status` listar algo, ou se o ensaio não terminar em `SUITE: PASS passed=1064 failed=0 errors=0 skipped=2` e
`PUSH_GATE: ENSAIO - tudo verde`.

```powershell
& .\scripts\push_gate.ps1
git --no-pager ls-remote origin refs/heads/main
git --no-pager rev-parse HEAD
```

O veredito: o `ls-remote` = o `rev-parse HEAD`. ⚠️ O commit da catraca do Windows nasce no SEU PC: se preferir o push pela
nuvem, mande o arquivo `tests\baselines\gates\catraca.json` e o `catraca_referencia_win32.txt` da mesma pasta.
