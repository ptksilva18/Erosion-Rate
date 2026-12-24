# Roteiro de validação pela tela — 2026-12-24, o ricochete da areia no CFD (D-2026-12-24-1)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_janela_cfd_areia.py`, `test_relatorio_cfd.py`, `test_execucao_areia.py` e
`test_execucao_levar_graos.py`; os valores esperados foram lidos da janela principal com o projeto de exemplo e o solver de verdade, no Windows, no computador do dono, com 10 processos
(`arquivos/261224_leituras_roteiro_ricochete.py`), numa cópia do repositório. O resultado vai a
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_ricochete_RESULTADO.md` (o dono), DEPOIS de trazer os commits: uma CÓPIA deste arquivo, marcada.

O que entrou: na aba **Sand** da análise **CFD setup**, o modelo do ricochete e a aspereza da parede. As trajetórias dos grãos são agora calculadas pelo próprio programa, no escoamento que o
solver já simulou, e não há nada para instalar. Nenhum número das fórmulas da norma mudou, nem a malha, nem o escoamento. A erosão do CFD calculada antes aparece como de outras entradas: ela pede
outro cálculo, de minutos.

Três erros meus da F4 foram corrigidos com isto: o espalhamento dos grãos pela turbulência saía com um terço da força devida, e juntava a areia fina perto da parede sem motivo físico; o choque era o do centro do grão na face plana da malha, e não o da superfície
dele na parede; e o aviso da areia no fundo do tubo não contava os grãos que escorregam.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os commits — PowerShell

O pacote é `erosion-rate-2026-12-24-ricochete.bundle` e vem na mensagem da conversa com o `sha256`. Salve SÓ ele em `E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\` nem em
`docs\manual\`).

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager branch --show-current
git --no-pager ls-remote origin refs/heads/main
git --no-pager log --oneline dbb2dde..HEAD
git --no-pager status -s
(Get-FileHash 'arquivos\erosion-rate-2026-12-24-ricochete.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-24-ricochete.bundle'
```

⛔ PARE se: o ramo não é `main`; o `ls-remote` não começa com `dbb2dde`; o `log` traz algo; o `status` lista algo; o hash difere do da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-24-ricochete.bundle' claude/project-thread-k1wonf
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -9
git --no-pager log -8 --format='%ae %ce'
Select-String -Path 'core\cfd\ricochete.py' -Pattern '^def '
Select-String -Path 'core\cfd\trajetoria.py' -Pattern '^class Caminhada'
Select-String -Path 'execucao\levar_graos.py' -Pattern '^def levar'
Test-Path 'core\cfd\fluido_do_grao.py'
```

⛔ PARE se o `merge --ff-only` recusar, se um dos `Select-String` não achar nada, ou se o `Test-Path` não disser `False`.
- [ok ] Os 8 commits em cima do `dbb2dde`, de baixo para cima:
      `docs: record the confirmed CFD erosion readings`,
      `feat(cfd): add the measured rebounds, the turbulence and the mesh for grain paths`,
      `feat(cfd): carry the sand grains in the program, with the measured rebounds`,
      `test: shorten the wait only for the processes that refuse to stop`,
      `feat(i18n): point the sand-on-the-bottom warning to the wall roughness`,
      `docs(manual): describe the measured rebounds and compare them with 14 tests`,
      `test: tell the grain processes apart by their part`,
      `docs: record the measured rebounds of the CFD phase`.
      Os e-mails são o noreply.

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
git commit -m "test(gates): register the Windows ratchet reference for the sand rebound"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_ricochete
Get-Content 'arquivos\vigia\roteiro_ricochete\status.json' -TotalCount 3
```

- [ok ] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 156 vigiados`** e depois **`CATRACA: OK`**.
- [ok ] A linha esperada: **`SUITE: PASS passed=2252 failed=0 errors=0 skipped=12 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0`**. Cole aqui a linha que saiu, por extenso (é a 2.ª linha do `status.json`):
      - vigia: `COLE_AQUI`

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 2264: mande o arquivo `arquivos\vigia\roteiro_ricochete\log.txt`.

```powershell
Copy-Item 'docs\manual\exemplos\projeto_exemplo.json' 'arquivos\exemplo_ricochete_261224.json'
.\.venv\Scripts\python.exe -m gui.main 'arquivos\exemplo_ricochete_261224.json'
```

Deixe a tela em **English** e **View → Decimal places** em **3**. A pasta dos casos é a mesma dos roteiros anteriores (**Tools → CFD environment…**).

## A · A aba Sand

- [ok ] Na árvore, **CFD setup 1**, **Edit inputs…**, aba **Sand**: **Rebound model** está em **Measured, random (Grant and Tabakoff)**, e **Wall roughness, deviation of its slope** está em **0**. As duas
      restituições não aparecem.
- [ok ] Escolha **Constant restitutions**: aparecem os dois campos, com **0.85** e **1**. Escolha **Measured, not random (Forder)**: eles somem. Volte para **Grant and Tabakoff** e aperte **Calculate**.

## B · A erosão do exemplo

- [ok ] Aba **Generate**, **Generate**: **734976** células, com todas as conferências **ok**. Aba **Simulate**, **Simulate the flow**: **converged at iteration 350**, em cerca de 11 minutos (com outro número de processos a iteração pode mudar um pouco).
      No Messages, o aviso da densidade, **9.815 %** contra **4.500 %** aceitos, o mesmo do roteiro da F4. Se a malha e o escoamento já aparecerem prontos, siga para a aba seguinte.
- [ok ] Aba **Erosion**: **not computed yet**, e **0.309 mm/ton** do modelo empírico da análise de base. **Compute the erosion**: aparecem os passos e a linha **round 1 of at most 4**, com quantas partículas partiram e quantas saíram. Aperte **Stop**:
      em um ou dois segundos a conta para, e fica **not computed yet**.
- [ok ] **Compute the erosion** de novo, e deixe acabar, cerca de 10 minutos: **the peak settled with 400000 particles**, em duas rodadas.
- [ok ] A tabela **Points of highest erosion** tem um ponto: **0.030** mm/ton (0.03049071962220536 na dica) e **0.003** mm/ano, com erro de **4.596** %, **0.099** vez o modelo empírico, a **0.743** m da entrada e a **24.375**°, com **815** choques, ângulo médio de **3.964**° e
      velocidade de **48.692** m/s. No Linux deu 0.0311, com erro de 4.6 %. O sorteio é de cada grão e não muda com o número de processos; o que muda um pouco é o escoamento, e o seu número pode diferir do meu em alguns por cento, dentro do erro.
- [ok ] Os avisos embaixo, dois: **54.226 % of the erosion of the peak comes from particles that had already hit the target**, com o conselho de experimentar outro modelo de ricochete, e **The mesh study is missing**.
- [ok ] **Run the mesh study**, cerca de 11 minutos: com **734976**, **225280** e **85680** células, o pico deu **0.030**, **0.035** e **0.037** mm/ton, com erros de 4.596, 3.978 e 4.765 %, sempre a 0.74 m da entrada. Os três não vão para um valor só, e o texto diz a diferença:
      **19.710 %** do pico da análise. O segundo aviso passa a dizer isso.

## C · Trocar o ricochete

- [ok ] Aba **Sand**, **Rebound model** = **Constant restitutions**, **Calculate**; aba **Erosion**: **computed on … with other inputs or another flow**, e o botão **Compute the erosion** liga. Não precisa calcular. Volte para **Measured, random (Grant and Tabakoff)**,
      **Calculate**: o resultado vale outra vez, sem calcular.
- [ok ] Aba **Sand**, **Diameter of the averaging disc** = 0.2, **Calculate**; aba **Erosion**: **the impacts of … still apply, but the material or the averaging disc changed**. Volte para 0.1, **Calculate**: o resultado vale outra vez.
- [ok ] **Start over**: a pergunta diz que a erosão e o estudo de malha serão apagados. Responda **No**.
- [ok ] **Save report…**, em PDF e em HTML, para `arquivos\`: os dois abrem, e nas entradas aparecem o modelo do ricochete e a aspereza. Feche a janela com **OK**.
- [ok ] Aba **Model**: **Erosion: wall map in 3D** e **Erosion: particle trajectories in 3D**. Aba **Charts**: **Erosion: along the pipe**, **Erosion: number of particles** e **Erosion: mesh study**, com **Draw** em cada uma.

## D · Um projeto gravado antes

- [ok ] **File → Open…**, `arquivos\exemplo_cfd_f4_261223.json`, a cópia do roteiro da F4 (se ela não estiver lá, pule este item). Na aba **Sand**, o modelo é **Constant restitutions**, com **0.85** e **1**: uma
      análise gravada antes fica com o ricochete que era o dela. **Cancel**.
- [ok ] Feche o programa SEM gravar.

## E · Os manuais

- [ok ] **Help → User manual** e **Help → Technical manual**: abrem as edições novas (a 10.ª em português, a 9.ª em inglês, de 2026-12-24). No técnico, a Seção 26 traz o movimento do grão, os três modelos, e as Tabelas 9 a 11: o que cada entrada pesa, o CFD contra
      os ensaios e os três modelos lado a lado.

## F · As onze leituras, para você confirmar (hoje W5; o texto inteiro em `docs/DECISOES.md`, D-2026-12-24-1)

- [ok ] 1. Quem leva a areia agora é o programa, e não o solver, que fica com a malha e o escoamento. **Confirmo**?
- [ok ] 2. O grão bate com a superfície dele, na parede lisa: o centro para a meio diâmetro dela. **Confirmo**?
- [ok ] 3. Uma análise nova começa com o ricochete de Grant e Tabakoff, medido com areia de quartzo e com o acaso de cada choque. As duas restituições constantes, que a norma recomenda, continuam na lista, e as
      análises antigas ficam com elas. Nos 14 ensaios medidos, o de Forder ficou um pouco mais perto (8 dentro do fator 2, contra 7) e deu mais erosão em todos. Mantive o de Grant e Tabakoff no começo porque ele traz o acaso medido de cada choque e foi escolhido antes da comparação. Se prefere que comece com o de Forder, escreva aqui. **Confirmo**?
- [ok ] 4. Abaixo de 15° do ângulo de choque, onde Grant e Tabakoff não mediram, a perda de velocidade ao longo da parede cai com a tangente do ângulo, até zero. **Confirmo**?
- [ok ] 5. A aspereza da parede começa em zero e vai até 10°. Com os 3.7° medidos num aço sem acabamento, os outros dois modelos chegam mais perto dos 14 ensaios: as constantes da norma dão 10 dentro do fator 2 e média geométrica de 1.06, e o de Forder, 9 e 0.91, contra 7 e 0.61 do modelo
      de início. Deixei zero porque o de Grant e Tabakoff já traz a aspereza da chapa em que o mediram, e porque não escolho a entrada pelo resultado dos ensaios. Se prefere que uma análise nova comece com uma parede áspera e um dos outros dois modelos, escreva qual aqui. **Confirmo**?
- [ok ] 6. A turbulência desvia o grão com a mesma força nas três direções, e não com um terço dela, como o solver fazia; e a areia fina fica espalhada como o fluido, em vez de se juntar perto da parede sem motivo. **Confirmo**?
- [ok ] 7. O grão que escorrega encostado na parede, sem saltar, não gasta nada: a equação da norma é a de choques. Onde a areia só raspa, a conta dá menos que o real, e a tela avisa. **Confirmo**?
- [ok ] 8. No mesmo escoamento, a mesma análise dá sempre o mesmo número, com qualquer número de processos. **Confirmo**?
- [ok ] 9. Uma rodada só acaba quando todos os grãos saíram; um preso num canto segue-se por 30 travessias, e um aviso diz quantos ficaram. **Confirmo**?
- [ok ] 10. A erosão do CFD calculada antes desta versão pede outro cálculo; a malha e o escoamento, não. **Confirmo**?
- [ok ] 11. O aviso da areia no fundo do tubo conta por onde cada grão entra no alvo, sai também quando não há erosão nenhuma, e manda comparar com outro modelo e com a aspereza da parede. O aviso do pico feito por ricochetes diz para experimentar outro modelo.
      **Confirmo**?

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_ricochete_RESULTADO.md` (uma cópia deste arquivo, marcada, com a linha da suíte colada). Depois, um bloco de cada vez:

```powershell
Set-Location 'E:\Erosion Rate'
git add docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_ricochete_RESULTADO.md
git commit -m "docs: record the owner's sand rebound UI run"
git --no-pager status -s
$env:PUSH_GATE_DRY = "1"
& .\scripts\push_gate.ps1
Remove-Item Env:PUSH_GATE_DRY
```

⛔ PARE se o `status` listar algo, ou se o ensaio não terminar em `SUITE: PASS passed=2252 failed=0 errors=0 skipped=12 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0` e `PUSH_GATE: ENSAIO - tudo verde`.

```powershell
& .\scripts\push_gate.ps1
git --no-pager ls-remote origin refs/heads/main
git --no-pager rev-parse HEAD
```

O veredito: o `ls-remote` = o `rev-parse HEAD`. ⚠️ O commit da catraca do Windows nasce no SEU PC: se preferir o push pela nuvem, mande o arquivo `tests\baselines\gates\catraca.json` e o
`catraca_referencia_win32.txt` da mesma pasta.
