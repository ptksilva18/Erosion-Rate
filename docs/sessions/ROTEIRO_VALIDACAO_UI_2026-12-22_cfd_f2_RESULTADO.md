# Roteiro de validação pela tela — 2026-12-22, a malha do CFD (a etapa F2, D-2026-12-22-4)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_janela_cfd_malha.py`,
`test_cfd_malha.py` e `test_execucao_*.py`; os valores esperados foram lidos da janela principal com o projeto de exemplo e o
solver de verdade (`arquivos/261222_leituras_roteiro_malha.txt`, na nuvem, e a mesma leitura no Windows). O resultado vai a
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_cfd_f2_RESULTADO.md` (o dono), DEPOIS de trazer os commits: uma CÓPIA deste
arquivo, marcada.

O que entrou: a malha da geometria que a análise **CFD setup** corta, calculada ponto a ponto pelo programa e gerada no disco com o
solver instalado no computador, sem terminal. Ainda não simula: o escoamento é a etapa seguinte. Nenhum número que já existia mudou.
O `requirements.txt` passa a citar o `numpy`, que já vinha com o `matplotlib`: não há nada para instalar.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os commits — PowerShell

O pacote é `erosion-rate-2026-12-22-cfd-f2.bundle` e vem na mensagem da conversa com o `sha256`. Salve SÓ ele em
`E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\` nem em `docs\manual\`).

O RESULTADO da F1, que ficou solto no seu `docs\sessions\`, vem dentro do pacote; a cópia solta sai do caminho antes. Se ela não
estiver lá, o primeiro bloco não faz nada.

```powershell
Set-Location 'E:\Erosion Rate'
$solto = 'docs\sessions\ROTEIRO_VALIDACAO_UI_2026-12-22_cfd_f1_RESULTADO.md'
if (Test-Path -LiteralPath $solto) { Move-Item -LiteralPath $solto -Destination 'arquivos\RESULTADO_cfd_f1_solto.md' }
git --no-pager branch --show-current
git --no-pager ls-remote origin refs/heads/main
git --no-pager log --oneline 736f065..HEAD
git --no-pager status -s
(Get-FileHash 'arquivos\erosion-rate-2026-12-22-cfd-f2.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-22-cfd-f2.bundle'
```

⛔ PARE se: o ramo não é `main`; o `ls-remote` não começa com `736f065`; o `log` traz algo; o `status` lista algo; o hash difere do
da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-22-cfd-f2.bundle' claude/project-thread-k1wonf
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -8
git --no-pager log -7 --format='%ae %ce'
Select-String -Path 'core\cfd\projeto_malha.py' -Pattern '^def '
Select-String -Path 'execucao\gerar_malha.py' -Pattern '^def gerar'
Select-String -Path 'gui\dialogs\ambiente_cfd.py' -Pattern '^class JanelaAmbienteCFD'
```

⛔ PARE se o `merge --ff-only` recusar ou se um dos `Select-String` não achar nada.
- [ok ] Os 7 commits em cima do `736f065`, de baixo para cima: `docs: record the owner's CFD setup UI run`,
      `docs: close the solver check and record the confirmed CFD setup readings`,
      `feat(cfd): build the structured mesh of the cut geometry point by point`,
      `feat(execution): find the solver, run it without a terminal and swap the mesh in`,
      `feat(gui): add the mesh to the CFD setup analysis`, `docs(manual): add the CFD mesh to both manuals`,
      `docs: record the second step of the CFD phase`; os e-mails são o noreply.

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
git commit -m "test(gates): register the Windows ratchet reference for the CFD mesh"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_cfd_f2
Get-Content 'arquivos\vigia\roteiro_cfd_f2\status.json' -TotalCount 3
```

- [ok ] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 112 vigiados`** e depois **`CATRACA: OK`**.
- [ok ] Os 7 pulados são os que só valem no Linux. A linha esperada: **`SUITE: PASS passed=1451 failed=0 errors=0 skipped=7`**. Cole aqui a linha que saiu, por extenso
      (é a 2.ª linha do `status.json`):
      - vigia: `COLE_AQUI`

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 1458: mande o arquivo
`arquivos\vigia\roteiro_cfd_f2\log.txt`.

```powershell
Copy-Item 'docs\manual\exemplos\projeto_exemplo.json' 'arquivos\exemplo_cfd_f2_261222.json'
New-Item -ItemType Directory -Force 'E:\simulacoes_cfd'
.\.venv\Scripts\python.exe -m gui.main 'arquivos\exemplo_cfd_f2_261222.json'
```

Deixe a tela em **English** e **View → Decimal places** em **3**. A pasta `E:\simulacoes_cfd` é só uma sugestão: serve qualquer
pasta do disco E.

## A · O ambiente de CFD (vale para o seu computador, em todos os projetos)

- [ok ] **Tools → CFD environment…**: a lista começa em **Automatic: the newest found, v2606**, e o texto embaixo diz «The program was
      proven with this version, v2606.», «32-bit indices.» e a pasta do MS-MPI.
- [ok ] **Test the solver**: em poucos segundos, **Test passed: v2606 generated and checked a mesh of 1872 cells.**
- [ok ] Marque **Store in another folder, not next to the project file**, clique em **Choose the case folder…** e escolha
      `E:\simulacoes_cfd`: aparece o espaço livre do disco. **OK**.

## B · A malha do exemplo (o alvo é a redução do nó 6)

- [ok ] Na árvore, **CFD setup 1**, **Edit inputs…**, aba **Mesh**, **Calculate**: **Mesh cells 774144**, **Height of the first cell
      0.049** mm, **y⁺ 50.000**, **Layers near the wall 15**, **Thickness of the layers 3.501** mm, **Faces around the pipe 96**,
      **Cells along the pipe 224**, **Faces on the target wall 2976**, **Estimated memory to generate the mesh 0.774** GB, e
      «3 warning(s)».
- [ok ] Aba **Generate**, **Generate mesh**: os cinco passos ganham ✓ um a um (também na barra de estado), e no fim **ready, generated
      on …, with the current inputs (v2606)**. **Open folder** abre a pasta debaixo de `E:\simulacoes_cfd\exemplo_cfd_f2_261222_cfd`.
      **OK**.
- [ok ] No Messages, o último recado: **Mesh of CFD setup 1: 774144 cells, generated and checked**, com a pasta. No Properties,
      **Mesh cells 774144** e **Mesh on disk: ready, generated on …**.

## C · Os desenhos da malha

- [ok ] Aba **Model**, caixa ao lado do título: **Mesh: cut along the axis**. O alvo em vermelho e as setas azuis dão o sentido do
      escoamento; aproxime com a roda do mouse e veja as camadas junto da parede.
- [ ok] **Mesh: section**: a seção inteira, com as camadas em volta. **Mesh: wall in 3D**: a parede do alvo em amarelo; gire com o
      mouse.

## D · O tê do nó 3, parar no meio, e o que não tem malha

- [ ] **Edit inputs…**, aba **Hot spot**, escolha **#5 · Node 3 — Blinded tee**; aba **Mesh**, **Calculate**: **Mesh cells 715968**
      e **Cells along the blind leg 57**.
- [ok ] Aba **Generate**: o texto diz que a malha do disco é de outras entradas. **Generate mesh** e logo **Stop**: a geração para, e
      a malha anterior continua lá. **Generate mesh** outra vez, até o fim: **ready**. **OK**.
- [ok ] Nos três desenhos, a malha do tê: a perna cega com o fundo e o encontro dos dois tubos sem falha.
- [ok ] **Edit inputs…**, alvo **#4 · Node 5 — Intrusive erosion probe**, aba **Mesh**, **Calculate**: **No mesh: Intrusive erosion
      probe: the mesh cannot handle this component yet.** **Cancel**.
- [ok ] Feche o programa SEM gravar. A pasta `E:\simulacoes_cfd` pode ser apagada por você quando quiser.

Opcional: a prova que eu rodei no seu computador antes de entregar deixou uma cópia do repositório e duas malhas em
`arquivos\prova_f2` (178 MB) e o pacote dela ao lado. Nada disso é usado; para apagar:

```powershell
Remove-Item -LiteralPath 'E:\Erosion Rate\arquivos\prova_f2' -Recurse -Force
Remove-Item -LiteralPath 'E:\Erosion Rate\arquivos\f2-prova-2026-12-22a.bundle'
```

## F · As treze leituras, para você confirmar (hoje W5; o texto inteiro em `docs/DECISOES.md`, D-2026-12-22-4)

- [ok ] 1. A altura da primeira célula sai do y⁺ que você pede, 50 no começo, com o atrito de um tubo liso no diâmetro mais estreito do
      alvo; o aviso aparece quando ela sai da faixa da lei de parede. **Confirmo**?
- [ok ] 2. A norma pede cuidado quando a célula e o grão são «da mesma ordem» e não diz quanto: o aviso aparece quando a razão entre os
      dois é menor que 10. **Confirmo**?
- [ok ] 3. Os tamanhos iniciais, em diâmetros: 0.033 na parede do alvo e 1 D para cada lado dele (cabem três faces no disco em que a
      erosão se mede), 0.066 nos outros componentes e 0.2 no tubo reto. São um ponto de partida que se edita. **Confirmo**?
- [ok ] 4. Nenhuma célula fica mais de 950 vezes mais comprida que a altura da primeira: o programa a encurta e avisa, porque o
      verificador do solver reprova acima de 1000. **Confirmo**?
- [ok ] 5. O programa calcula cada ponto na superfície exata, e o gerador do solver só monta as células; por isso o tê e a solda também
      são malhas em blocos. O plano previa para eles a malha recortada. **Confirmo**?
- [ok ] 6. O tê: a perna cega começa em 1 D além da boca do ramal e se edita; o ponto quente é o fundo dela; sem malha fora de 45° a
      135°, nem com dois tês do mesmo corte girados num ângulo que não é múltiplo de 90°. **Confirmo**?
- [ok ] 7. A solda: o cordão dá a volta no tubo, com o perfil de um arco de círculo e a altura e o ângulo da análise de erosão ou os
      que você informa; o alvo é o cordão e 1 D de tubo depois dele. **Confirmo**?
- [ok ] 8. O duto flexível tem a malha de um furo liso; as ondas da carcaça ficam para a etapa delas (F7). **Confirmo**?
- [ok ] 9. Um corte com uma sonda fica sem malha, com o motivo: a análise não tem as medidas dela, e ela entra na F5. **Confirmo**?
- [ok ] 10. A malha só vale se o verificador do solver a aprova e se as células, os pontos, as paredes e o volume são os que o programa
      calculou; a anterior só sai quando a nova passou. **Confirmo**?
- [ok ] 11. A pasta: ao lado do projeto, com o final `_cfd`, ou debaixo de outra que você escolhe e que fica guardada só no seu
      computador; o programa não apaga nem escreve por cima do que não é dele. **Confirmo**?
- [ok ] 12. Qualquer computador: o programa procura o solver ou você o aponta; nada no código é do seu; o tamanho da malha não tem
      limite pelo computador, e a tela mostra a memória estimada. **Confirmo**?
- [ok ] 13. O nome do solver aparece só na janela do ambiente de CFD, nos erros que mandam instalá-lo, no código que o chama, no README
      e naquele trecho do manual do usuário, com o aviso de que não há endosso. **Confirmo**?

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_cfd_f2_RESULTADO.md` (uma cópia deste arquivo, marcada,
com a linha da suíte colada). Depois, um bloco de cada vez:

```powershell
Set-Location 'E:\Erosion Rate'
git add docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_cfd_f2_RESULTADO.md
git commit -m "docs: record the owner's CFD mesh UI run"
git --no-pager status -s
$env:PUSH_GATE_DRY = "1"
& .\scripts\push_gate.ps1
Remove-Item Env:PUSH_GATE_DRY
```

⛔ PARE se o `status` listar algo, ou se o ensaio não terminar em `SUITE: PASS passed=1451 failed=0 errors=0 skipped=7` e
`PUSH_GATE: ENSAIO - tudo verde`.

```powershell
& .\scripts\push_gate.ps1
git --no-pager ls-remote origin refs/heads/main
git --no-pager rev-parse HEAD
```

O veredito: o `ls-remote` = o `rev-parse HEAD`. ⚠️ O commit da catraca do Windows nasce no SEU PC: se preferir o push pela
nuvem, mande o arquivo `tests\baselines\gates\catraca.json` e o `catraca_referencia_win32.txt` da mesma pasta.
