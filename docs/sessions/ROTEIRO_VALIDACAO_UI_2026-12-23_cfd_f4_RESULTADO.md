# Roteiro de validação pela tela — 2026-12-23, a areia e a erosão por impacto do CFD (a etapa F4, D-2026-12-23-2)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_janela_cfd_areia.py`, `test_relatorio_cfd.py` e
`test_execucao_areia.py`; os valores esperados foram lidos da janela principal com o projeto de exemplo e o solver de verdade, no seu
computador (`arquivos/261223_leituras_roteiro_areia.py`), numa cópia do repositório. O resultado vai a
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-23_cfd_f4_RESULTADO.md` (o dono), DEPOIS de trazer os commits: uma CÓPIA deste arquivo,
marcada.

O que entrou: a análise **CFD setup** ganha as abas **Sand** e **Erosion**. O programa lança os grãos no escoamento já calculado, guarda cada
choque na parede e calcula a perda com as equações da norma, com o erro do acaso, o estudo de malha, o mapa em 3D, as trajetórias, três gráficos e um
relatório. Nenhum número da erosão que já existia mudou, e não há nada para instalar. Um erro meu da F3 foi corrigido: num corte muito
comprido, o escoamento de partida saía errado e levava minutos; o resultado final não dependia dele.

A malha de um corte com redução mudou: as células junto das duas bocas do cone ficaram mais curtas, porque o pico da erosão mora ali. O exemplo tem uma
redução, e por isso a malha e o escoamento dele se fazem outra vez neste roteiro. As malhas de tubo reto, solda, curva, tê, flexível e riser não mudaram.

Junto vem um aviso novo na análise de erosão (D-2026-12-23-3): a fórmula da norma para curvas dá dezenas de vezes menos que o medido com gás a
baixa pressão e devagar. O número continua o da norma, e o aviso diz isso.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os commits — PowerShell

O pacote é `erosion-rate-2026-12-23-cfd-f4.bundle` e vem na mensagem da conversa com o `sha256`. Salve SÓ ele em
`E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\` nem em `docs\manual\`).

O RESULTADO da F3, que ficou solto no seu `docs\sessions\`, vem dentro do pacote; a cópia solta sai do caminho antes. Se ela não
estiver lá, o primeiro bloco não faz nada.

```powershell
Set-Location 'E:\Erosion Rate'
$solto = 'docs\sessions\ROTEIRO_VALIDACAO_UI_2026-12-23_cfd_f3_RESULTADO.md'
if (Test-Path -LiteralPath $solto) { Move-Item -LiteralPath $solto -Destination 'arquivos\RESULTADO_cfd_f3_solto.md' }
git --no-pager branch --show-current
git --no-pager ls-remote origin refs/heads/main
git --no-pager log --oneline decd439..HEAD
git --no-pager status -s
(Get-FileHash 'arquivos\erosion-rate-2026-12-23-cfd-f4.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-23-cfd-f4.bundle'
```

⛔ PARE se: o ramo não é `main`; o `ls-remote` não começa com `decd439`; o `log` traz algo; o `status` lista algo; o hash difere do da
mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-23-cfd-f4.bundle' claude/project-thread-k1wonf
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -19
git --no-pager log -18 --format='%ae %ce'
Select-String -Path 'core\cfd\numerica.py' -Pattern '"Phi": _conjugado'
Select-String -Path 'core\cfd\erosao_impacto.py' -Pattern '^def '
Select-String -Path 'core\cfd\aceleracao.py' -Pattern '^def '
Select-String -Path 'core\cfd\projeto_malha.py' -Pattern '^def _das_bocas'
Select-String -Path 'core\cfd\areia_no_fundo.py' -Pattern '^def medir'
Select-String -Path 'execucao\estudar_malha.py' -Pattern '^def estudar'
Select-String -Path 'gui\relatorio_cfd.py' -Pattern '^def '
Select-String -Path 'core\dnv\parada_grao.py' -Pattern '^def '
```

⛔ PARE se o `merge --ff-only` recusar ou se um dos `Select-String` não achar nada.
- [ok ] Os 18 commits em cima do `decd439`, de baixo para cima: `docs: record the owner's CFD flow UI run`,
      `docs: record the confirmed CFD flow readings`,
      `fix(cfd): solve the starting flow with the solver of the pressure`,
      `feat(dnv): warn when the bend formula discounts sand that does hit the bend`,
      `feat(cfd): sand grains on the computed flow and the erosion of each impact`,
      `feat(execution): run the sand rounds and the mesh study without a terminal`,
      `feat(gui): compute the sand erosion from the CFD setup analysis`,
      `fix(cfd): do not throw the sand onto the wall before a sharp edge`,
      `fix(cfd): refine the mesh along the pipe next to the mouths of a cone`,
      `fix(cfd): keep the average around the pipe below the highest value`,
      `fix(execution): wait for the last solver process to end after a stop on Windows`,
      `feat(cfd): warn when the sand reaches the target along the bottom of the pipe`,
      `fix(scripts): never kill a process that took the number of a finished one`,
      `fix(gui): keep the CFD erosion curves readable under a much higher empirical value`,
      `docs(manual): add the CFD erosion to both manuals`,
      `fix(gui): say the step in the status bar until the solver reports progress`,
      `test: wait for the sleeping process to start before reading its command line`,
      `docs: record the fourth step of the CFD phase`; os e-mails são o noreply.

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
git commit -m "test(gates): register the Windows ratchet reference for the CFD erosion"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_cfd_f4
Get-Content 'arquivos\vigia\roteiro_cfd_f4\status.json' -TotalCount 3
```

- [ok ] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 150 vigiados`** e depois **`CATRACA: OK`**.
- [ ok] A linha esperada: **`SUITE: PASS passed=2154 failed=0 errors=0 skipped=12`**. Cole aqui a linha que saiu, por extenso (é a 2.ª linha do `status.json`):
      - vigia: `COLE_AQUI`

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 2166: mande o arquivo
`arquivos\vigia\roteiro_cfd_f4\log.txt`.

```powershell
Copy-Item 'docs\manual\exemplos\projeto_exemplo.json' 'arquivos\exemplo_cfd_f4_261223.json'
.\.venv\Scripts\python.exe -m gui.main 'arquivos\exemplo_cfd_f4_261223.json'
```

Deixe a tela em **English** e **View → Decimal places** em **3**. A pasta dos casos é a que você escolheu no roteiro da malha
(**Tools → CFD environment…**); com o estudo de malha, o exemplo ocupa cerca de 252 MB nela.

## A · A areia

- [ok ] Na árvore, **CFD setup 1**, **Edit inputs…**: a janela tem duas abas novas, **Sand** e **Erosion**.
- [ok ] Aba **Sand**, com os valores do exemplo: **200000** partículas por rodada, até **4** rodadas, erro de **5 %**, espalhamento **0.1**, passo
      **0.3**, dispersão pela turbulência marcada, as restituições **0.85** e **1**, o disco de **0.1** D e as razões do estudo **1.5** e **1.5**.
- [ok ] **Particles per round** não aceita menos que 50000: digite 40000 e saia do campo com a tecla Tab. Ele volta a **200000**, o último valor que vale.
      Aperte **Calculate**.

## B · A malha, o escoamento e a erosão do exemplo (cerca de 15 e de 13 minutos no seu computador)

- [ok ] Aba **Generate**: a malha do roteiro da F2 aparece como de outras entradas. **Generate**: **734976** células, com todas as conferências **ok**.
- [ok ] Aba **Simulate**, **Simulate the flow**: **converged at iteration 350** (pode mudar em algumas iterações com o número de processos), com a malha maior que a
      da F3. Pressão da entrada **702798.552 Pa** e tensão na parede do alvo **517.624 Pa**, com diferenças só nas últimas casas. No Messages, o aviso de que a diferença entre a maior e a menor pressão
      mudaria a densidade do fluido em **9.815 %**, mais que os **4.500 %** aceitos. Na F3 eram 7.528 %: a menor pressão está na quina do fim da redução, e a malha agora
      a vê mais fina.

- [ ok] Aba **Erosion**: **not computed yet**, e o que o modelo empírico da análise de base dá no alvo: **0.309 mm/ton**.
- [ok ] **Compute the erosion**: os passos aparecem um a um, e a linha do andamento diz a rodada, quantas partículas partiram, quantas saíram e o
      tempo. Feche a janela com **OK**: a conta continua, com o andamento na barra de estado.
- [ok ] Abra de novo a janela, aba **Erosion**, no meio de uma rodada, e aperte **Stop**. Sem uma rodada inteira, fica **not computed yet**; com
      uma ou mais, **the peak did not settle: it was stopped with … particles**, e o botão vira **Continue**.
- [ok ] Aperte de novo o botão e deixe acabar: **the peak settled with 600000 particles**.

## C · O resultado

A dispersão pela turbulência é sorteada pelo solver, e o sorteio muda com o número de processos: os seus números diferem dos meus em alguns
por cento, dentro do erro que a tabela mostra.

- [ok ] A tabela **Points of highest erosion**: o ponto 1 deu **0.018** mm/ton (0.01843 na dica) e **0.002** mm/ano, com erro de **4.891** %, **0.060** vez o modelo empírico, a
      **0.742** m da entrada e perto de 2° em volta do tubo, com **696** choques, ângulo médio de **4.610**° e velocidade de **45.895** m/s. No servidor, com outro número de processos, o mesmo
      ponto deu 0.0179 mm/ton com erro de 5.0 %.
- [ ok] **Run the mesh study** (cerca de 15 minutos): a tabela embaixo ganha uma linha por malha. No meu, com **734976**, **225280** e **85680** células, o pico deu **0.018**, **0.019** e **0.021** mm/ton, com erros de 4.891, 4.342 e 4.696 %,
      sempre a 0.74 m da entrada. A incerteza da malha fica perto de **1.7 %**, e o texto diz que a diferença entre as duas malhas mais finas é do tamanho do
      acaso (**it cannot be told from chance**); ele pode mudar com o sorteio.
- [ok ] No Messages, os avisos da erosão: antes do estudo de malha, um só: **The mesh study is missing** (…). Depois do estudo ele some, e não fica nenhum. O fluido do exemplo é denso e o
      grão encosta de leve na parede: por isso os avisos dos ricochetes e do fundo do tubo não saem.
- [ok ] Aba **Results**: as seções **Impact erosion**, uma por ponto, **Erosion: number of particles** e **Erosion: mesh study**.
- [ok ] Aba **Model**, caixa ao lado do título: **Erosion: wall map in 3D**, com os pontos numerados e a vista virada para o pico, e
      **Erosion: particle trajectories in 3D**, com os caminhos na cor da velocidade. Gire as duas com o mouse.
- [ok ] Aba **Charts**: **Erosion: along the pipe**, **Erosion: number of particles** e **Erosion: mesh study**, com **Draw** em cada uma.
- [ok ] Na janela, aba **Erosion**, **Save report…**, em PDF e depois em HTML, para `arquivos\`: os dois abrem, com o resultado, os avisos, os
      desenhos, os gráficos, o que a conta não inclui e as entradas.

## D · Medir de novo, outras entradas, recomeçar

- [ok ] Aba **Sand**, **Diameter of the averaging disc** = 0.2, **Calculate**; aba **Erosion**: **the impacts of … still apply, but the material or
      the averaging disc changed**, e as tabelas ficam vazias. O botão, agora **Continue**, calcula de novo em segundos, sem o solver, e o pico cai.
      Volte o disco para 0.1, **Calculate**, e calcule de novo.
- [ok ] Aba **Sand**, **Restitution along the wall** = 0.9, **Calculate**; aba **Erosion**: **computed on … with other inputs or another flow**. Volte
      para 1, **Calculate**: o resultado vale outra vez, sem calcular.
- [ok ] **Start over**: a pergunta diz que a erosão e o estudo de malha serão apagados. Responda **No**. **Cancel**.
- [ok ] Aba **Simulate**, **Start over**: a pergunta diz que a erosão sai junto com o escoamento. Responda **No**. **Cancel**.

## E · A curva com gás leve e devagar

- [ok ] Menu **Edit**, uma análise de erosão nova: componente **Pipe bend**, material **SS316 stainless steel**, D = 0.0762 m, raio de 1.5 D, velocidades
      superficiais de 0 (líquido) e 15 m/s (gás), densidade do gás 1.2 kg/m³, viscosidade 1.8e-05 kg/ms, grão de 300 µm e 1 g/s de areia. **Calculate**:
      a perda é **0.006** mm/ton (0.006096202760072053 na dica), e no Messages sai o aviso de que a correção do tamanho do grão divide a erosão
      por **25.4** e de que o grão anda **32.22** diâmetros antes de parar.
- [ok ] Velocidade do gás = 20 m/s, **Calculate**: a perda salta para **0.327** mm/ton (0.3271401398741749 na dica), e o aviso não sai mais.
- [ok ] Feche o programa SEM gravar.

## F · As vinte e duas leituras, para você confirmar (hoje W5; o texto inteiro em `docs/DECISOES.md`, D-2026-12-23-2 e, a última, D-2026-12-23-3)

- [ok ] 1. A areia não muda o escoamento, e um grão não vê o outro. A erosão usa o escoamento já calculado: o botão dela não o calcula sozinho.
      **Confirmo**?
- [ok ] 2. Os grãos entram com o fluido, na mesma concentração em toda a seção e com a velocidade dele. Cada partícula leva a mesma massa de
      areia. Os diâmetros se espalham em volta do d50 com desvio de 10 % dele, como a norma pede. **Confirmo**?
- [ok ] 3. O mínimo é 50 000 partículas, o da norma, e a tela recusa menos. O lugar de partida de cada grão não é sorteado: segue uma sequência fixa que
      cobre a entrada por igual, e uma rodada nova continua a anterior. O sorteio é só o da dispersão pela turbulência, no solver. **Confirmo**?
- [ok ] 4. As duas restituições são entradas. Elas começam nos valores da norma: 1.0 ao longo da parede, e 0.85 contra ela, o meio da faixa de
      0.8 a 0.9. Um aviso sai quando elas saem disso, e eu nunca as ajusto para acertar um ensaio. **Confirmo**?
- [ok ] 5. O solver faz bater o centro do grão, e não a superfície dele. Por isso o programa dá ao grão junto da parede o fluido que o centro de um
      grão de verdade encontra, a meio diâmetro dela (Zhang, McLaury e Shirazi, 2009). O lugar do choque continua a ser o do centro. **Confirmo**?
- [ok ] 6. O que cada choque tira é a equação da norma com o ângulo e a velocidade dele e o material da análise de base, sem o fator de
      geometria, que é das fórmulas empíricas. Trocar o material não pede outra simulação. **Confirmo**?
- [ok ] 7. A erosão num ponto é a média num disco de 10 % do diâmetro do tubo, o mínimo da norma; a tela aceita maior, e recusa menor.
      **Confirmo**?
- [ok ] 8. O programa mostra até cinco pontos de maior erosão, a pelo menos meio diâmetro um do outro, e só os que têm um décimo ou mais do
      primeiro. **Confirmo**?
- [ok ] 9. O pico assentou quando o erro do acaso dele é de até 5 % e a metade das partículas dá o mesmo valor. Enquanto não assenta, o programa lança
      outra rodada, até quatro, e diz quando acabaram. **Confirmo**?
- [ok ] 10. Uma rodada acaba quando no máximo uma partícula em mil ainda está no tubo, ou depois de 30 travessias. As que ficam saem num aviso.
      **Confirmo**?
- [ok ] 11. O estudo de malha usa duas malhas mais grossas, com as células e a primeira célula da parede 1.5 vez maiores em cada uma. Quando os
      três picos vão para um valor, ele dá a incerteza pelo método de Roache; quando não vão, dá a diferença, e avisa se ela passa do que o
      acaso explica. **Confirmo**?
- [ok ] 12. A coluna **CFD / empirical** compara com a perda da análise de base, com o fator de geometria dela, e só nos pontos do alvo.
      **Confirmo**?
- [ok ] 13. Um aviso sai quando mais de metade do pico vem de grãos que já tinham batido no alvo. Ele diz que o ricochete liso da norma junta a areia
      num lugar e que a conta pode dar várias vezes o que um ensaio mede, como no E-2. **Confirmo**?
- [ok ] 14. Uma rota e um riser já dizem para onde é o chão. Um componente sozinho pede a posição, e começa deitado. **Confirmo**?
- [ok ] 15. As trajetórias aparecem na vista 3D que o programa já tem, e não num visualizador novo, como o plano dizia: são as das primeiras
      200 partículas. **Confirmo**?
- [ok ] 16. O relatório sai em PDF ou numa página HTML de um arquivo só, com o resultado, os avisos, os desenhos, o que a conta não inclui e todas as
      entradas. **Confirmo**?
- [ok ] 17. Um escoamento novo, uma malha nova ou **Start over** apagam a erosão gravada, depois de perguntar. **Confirmo**?
- [ok ] 18. Acima de 0.1 kg de areia por kg de fluido, um aviso diz que a conta não inclui os choques entre os grãos, e que o pico tende a sair maior que
      o real. **Confirmo**?
- [ok ] 19. Numa quina viva da parede (a boca de um cone, o pé de um cordão, o canto de um tê), a aceleração do fluido que empurra o grão sai do
      programa, e não do solver, que a espalha por células inteiras e joga a areia na parede antes da quina. A quina é perfeita: o raio de uma
      peça de verdade não está na geometria. **Confirmo**?
- [ok ] 20. A malha de uma redução aperta-se ao longo do tubo junto das duas bocas do cone, até a altura da primeira célula: 13 % mais células no
      exemplo, de 40 a 50 % num corte curto. Uma
      malha com redução gerada antes aparece como de outras entradas. **Confirmo**?
- [ok ] 21. Um aviso sai quando mais de metade da areia chega ao alvo correndo pelo fundo do tubo, porque a conta não a levanta de novo e pode dar várias
      vezes MENOS que um ensaio. Ele toma o lugar do aviso da leitura 13, que diz o contrário. **Confirmo**?
- [ok ] 22. Na curva, na carcaça de duto flexível e na galeria de choke, a análise de erosão avisa quando a fórmula da norma desconta uma areia que o
      fluido não desvia: o desconto existe, e um grão solto na velocidade do escoamento anda mais de um diâmetro antes de parar. O número continua
      o da norma. **Confirmo**?

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-23_cfd_f4_RESULTADO.md` (uma cópia deste arquivo, marcada, com a
linha da suíte colada). Depois, um bloco de cada vez:

```powershell
Set-Location 'E:\Erosion Rate'
git add docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-23_cfd_f4_RESULTADO.md
git commit -m "docs: record the owner's CFD erosion UI run"
git --no-pager status -s
$env:PUSH_GATE_DRY = "1"
& .\scripts\push_gate.ps1
Remove-Item Env:PUSH_GATE_DRY
```

⛔ PARE se o `status` listar algo, ou se o ensaio não terminar em `SUITE: PASS passed=2154 failed=0 errors=0 skipped=12` e
`PUSH_GATE: ENSAIO - tudo verde`.

```powershell
& .\scripts\push_gate.ps1
git --no-pager ls-remote origin refs/heads/main
git --no-pager rev-parse HEAD
```

O veredito: o `ls-remote` = o `rev-parse HEAD`. ⚠️ O commit da catraca do Windows nasce no SEU PC: se preferir o push pela
nuvem, mande o arquivo `tests\baselines\gates\catraca.json` e o `catraca_referencia_win32.txt` da mesma pasta.
