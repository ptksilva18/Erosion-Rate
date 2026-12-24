# Roteiro de validação pela tela — 2026-12-24, o escoamento que muda no tempo (D-2026-12-24-2)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_janela_cfd_tempo.py`, `test_execucao_simular_tempo.py` e `test_execucao_areia_no_tempo.py`; os valores
esperados foram lidos da janela principal com o projeto de exemplo e o solver de verdade, no seu PC e no Linux (`arquivos/261224_leituras_roteiro_tempo.py`), numa cópia do repositório. O resultado vai a
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_cfd_tempo_RESULTADO.md` (o dono), DEPOIS de trazer os commits: uma CÓPIA deste arquivo, marcada.

O que entrou: a página **In time** na análise **CFD setup**. Quando o escoamento permanente não assenta, o programa continua dele, agora no tempo, até as médias se saberem, e a areia anda no escoamento que muda. O
projeto de exemplo ganhou uma análise para isso: um tê com a perna cega de 0.2 D. Tudo isto começa desligado: nenhuma análise que você já tem muda de número, e nenhum cálculo do CFD já feito pede outro.

**Este pacote traz também o do ricochete** (`erosion-rate-2026-12-24-ricochete.bundle`), que fica dispensado. Se ainda não fez o roteiro dele, faça os dois de uma vez, com uma suíte e um push só: os blocos 0 e 1 daqui; as partes A a F de
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_ricochete.md`, que valem nesta versão como estão, menos a parte E (os manuais já são os deste pacote); as partes A a F daqui; e o push do fim daqui, com os dois RESULTADOS. Se já trouxe o do ricochete,
⛔ PARE no bloco 0 e me diga: refaço este em cima dos seus commits.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os commits — PowerShell

O pacote é `erosion-rate-2026-12-24-cfd-tempo.bundle`. Já o deixei em `E:\Erosion Rate\arquivos\`; o `sha256` vem na mensagem da conversa.

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager branch --show-current
git --no-pager ls-remote origin refs/heads/main
git --no-pager log --oneline dbb2dde..HEAD
git --no-pager status -s
(Get-FileHash 'arquivos\erosion-rate-2026-12-24-cfd-tempo.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-24-cfd-tempo.bundle'
```

⛔ PARE se: o ramo não é `main`; o `ls-remote` não começa com `dbb2dde`; o `log` traz algo; o `status` lista algo; o hash difere do da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-24-cfd-tempo.bundle' claude/project-thread-k1wonf
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -14
git --no-pager log -13 --format='%ae %ce'
Select-String -Path 'execucao\simular_tempo.py' -Pattern '^def simular'
Select-String -Path 'core\cfd\trajetoria_no_tempo.py' -Pattern '^class CaminhadaNoTempo'
Select-String -Path 'gui\dialogs\cfd_tempo.py' -Pattern '^class PaginaNoTempo'
```

⛔ PARE se o `merge --ff-only` recusar ou se um dos `Select-String` não achar nada.
- [ OK] Os 13 commits em cima do `dbb2dde`, de baixo para cima:
      `docs: record the confirmed CFD erosion readings`,
      `feat(cfd): add the measured rebounds, the turbulence and the mesh for grain paths`,
      `feat(cfd): carry the sand grains in the program, with the measured rebounds`,
      `test: shorten the wait only for the processes that refuse to stop`,
      `feat(i18n): point the sand-on-the-bottom warning to the wall roughness`,
      `docs(manual): describe the measured rebounds and compare them with 14 tests`,
      `test: tell the grain processes apart by their part`,
      `docs: record the measured rebounds of the CFD phase`,
      `fix(cfd): never give two analyses the same case folder`,
      `feat(cfd): simulate a flow that does not settle in time, and carry the sand in it`,
      `feat(gui): show the flow in time, instant by instant`,
      `docs(manual): describe the flow in time and the sand in it`,
      `docs: record the flow in time of the CFD phase`.
      Os oito primeiros são os do ricochete.
      Os e-mails são o noreply.

## 1 · A catraca e a suíte

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

- [ OK] **`CATRACA: PLATAFORMA PENDENTE`** (sistema win32). É o esperado: módulos novos em `core/`.

⛔ PARE se disser `DERIVA`, `VERSÃO` ou qualquer outra coisa que não `PLATAFORMA PENDENTE` ou `OK`.

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py registrar --plataforma
.\.venv\Scripts\python.exe scripts\catraca.py verificar
git add tests/baselines/gates/catraca.json
git add tests/baselines/gates/catraca_referencia_win32.txt
git commit -m "test(gates): register the Windows ratchet reference for the flow in time"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_tempo
Get-Content 'arquivos\vigia\roteiro_tempo\status.json' -TotalCount 3
```

- [OK ] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 166 vigiados`** e depois **`CATRACA: OK`**.
- [OK ] A linha esperada: **`SUITE: PASS passed=2393 failed=0 errors=0 skipped=12 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0`**. Cole aqui a linha que saiu, por extenso (é a 2.ª linha do `status.json`):
      - vigia: `COLE_AQUI`

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 2405: mande o arquivo `arquivos\vigia\roteiro_tempo\log.txt`.

```powershell
Copy-Item 'docs\manual\exemplos\projeto_exemplo.json' 'arquivos\exemplo_tempo.json'
.\.venv\Scripts\python.exe -m gui.main 'arquivos\exemplo_tempo.json'
```

Deixe a tela em **English** e **View → Decimal places** em **3**. A pasta dos casos é a mesma dos roteiros anteriores (**Tools → CFD environment…**).

## A · A página In time

- [ok ] Na árvore há uma análise nova, **CFD setup 2**. **Edit inputs…**, página **In time**: **Flow that carries the sand: changes in time** está marcado, e as entradas são **Largest Courant number** 10, **Loops in each step** 3, **Start that never counts** 50 D/U, **Window in which the sand travels** 100, **Save the flow every** 0.2, **Error of the averages, up to** 3 % e **Advance, at most** 300.
- [ok ] Desmarque: as caixas ficam cinzentas. Marque outra vez.
- [ok ] **Calculate**, página **Generate**, **Generate mesh**: **49728** células, com todas as conferências **ok**. Página **Simulate**, **Simulate**: o permanente não assenta: **did not converge: it reached the maximum number of iterations, at 3000**, em cerca de 3 minutos. É o esperado neste tê.

## B · A simulação no tempo

- [ok ] Página **In time**: **not simulated in time yet**, e o texto do tamanho: D/U é **0.007 s**, o fluido leva **18.000 D/U** para atravessar a geometria, a janela tem **501** instantes, e a simulação ocupa até cerca de **5.126 GB**, mais
      **3.736 GB** quando a areia anda. Se o disco não tiver esse espaço, o programa diz quanto falta e não começa.
- [ok ] **Simulate**: aparecem os cinco passos e, no andamento, o tempo em D/U, os segundos por D/U e quanto falta no máximo. No painel **Messages**, a linha **the simulation of 49728 cells in … process(es) started**.
- [ok ] Aperte **Stop** depois de alguns D/U: em uns 10 segundos a conta para, e a situação passa a **the averages did not settle: it was stopped at … D/U**. O botão passa a **Continue**.
- [ok ] **Continue**, e deixe acabar: cerca de **28 minutos** no seu PC. **the averages settled at 150.000 D/U**.
- [ok ] Aba **Results**, seção **Flow in time on disk**. Este escoamento balança sem regularidade, e cada corrida dá números um pouco diferentes: o que se repete são as médias, dentro do erro que a
      tela diz. Os meus, no seu PC e no Linux:

      | | seu PC | Linux |
      |---|---:|---:|
      | queda de pressão média [Pa] | 63481.337 | 64194.945 |
      | erro dela [%] | 2.270 | 2.606 |
      | quanto ela oscila [%] | 15.364 | 17.165 |
      | tensão média no alvo [Pa] | 181.752 | 182.607 |
      | erro dela [%] | 1.220 | 1.305 |
      | quanto ela oscila [%] | 7.718 | 7.686 |

      Confere se a sua queda de pressão ficou entre **59000** e **69000** Pa, a tensão entre **175** e **189** Pa, e os dois erros abaixo de **3 %**.
- [ok ] Na página **In time**, ponha a janela em **301** e aperte **Calculate**: **Cannot calculate: janela = 301.000 is outside [0.400, 300.000].** Volte para **100**, **Calculate**: o resultado vale outra vez, sem simular.
      A mensagem traz o nome interno da entrada, em português, como todas as deste tipo no programa: conserto isso no próximo pacote.
- [ok ] **Start over**: a pergunta diz que o escoamento no tempo e a erosão nele serão apagados. Responda **No**.

## C · O gráfico e os desenhos

- [ok ] Aba **Charts**, **Flow in time: monitors**: os dois monitores oscilam. As médias contam de **50.000 D/U** em diante, a faixa clara é a janela em que a areia anda, e o texto embaixo do gráfico diz o pico do primeiro D/U, que fica fora da
      escala (na minha corrida no seu PC, de **-1714912.189** a **3355562.331** Pa; na sua os números mudam).
- [ok ] Aba **Model**, **Flow in time: velocity at an instant**: o corte pelo eixo do tê, com uma barra embaixo, **Instant 1 of 501**. Arraste-a, e aperte **Play**: o jato bate de um lado e do outro da perna cega, com a mesma escala de cores em todos os
      instantes. **Stop**.
- [ok ] **Flow in time: average velocity** e **Flow in time: how much the velocity oscillates**: a maior oscilação fica na mistura do jato com o fluido da perna cega.

## D · A areia nele

- [ok ] Página **Erosion**: **not computed yet**, e **0.004 mm/ton** do modelo empírico. **Compute the erosion**: antes das trajetórias aparece **instant … of 501 of the flow ready for the sand**. Leva cerca de **23 minutos** no seu PC, com
      **200000** partículas: **the peak settled with 200000 particles**. No Linux bastaram 150000: uma rodada a mais ou a menos é normal.
- [ok ] A tabela **Points of highest erosion**. O primeiro ponto, no seu PC: **0.016 mm/ton**, com erro de **3.840 %**, **3.620** vezes o modelo empírico, a **0.837 m** da entrada. No Linux: **0.014**, com 4.726 %, 3.252 vezes, no mesmo lugar.
      Confere se o seu ficou entre **0.011** e **0.019** mm/ton. Um dos pontos fica **in the blind leg**.
- [ok ] Aba **Results**, seção **Impact erosion**: **Error of the peak, measured between the pieces of the window**, no seu PC **7.012 %** (no Linux, 6.527 %). Os avisos: falta o estudo de malha, e no seu PC mais um: **The peak changes
      by about 5.867 % with the stretch of the flow in time in which the particles travel**, mais do que os 5 % pedidos. No Linux esse não saiu: ele aparece quando a variação entre os pedaços passa do pedido, e aqui ela está no limite. O que o resolveria é
      uma janela maior, e não é preciso fazer.
- [ok ] Aba **Model**, **Erosion: wall map in 3D** e **Erosion: particle trajectories in 3D**. Aba **Charts**, **Erosion: along the pipe** e **Erosion: number of particles**.
- [ok ] **Save report…**, em PDF e em HTML, para `arquivos\`: os dois trazem a seção do escoamento no tempo, e nos limites do resultado, a frase da janela.
- [ok ] O estudo de malha desta análise simula o escoamento no tempo em cada malha, e leva horas: não precisa fazer.

## E · O que não muda, e os manuais

- [ ok] Selecione **CFD setup 1**: a página **In time** está desmarcada, e a página da simulação não fala de tempo. Se quiser conferir com um caso já calculado, abra um projeto seu que tenha o escoamento e a erosão prontos: os números são os de antes.
- [ok ] **Help → User manual** e **Help → Technical manual**: abrem as edições novas (a 11 em português, a 10 em inglês). No do usuário, a Seção 24 traz o escoamento no tempo; no técnico, 25.7 e 26.12.
- [ok ] Feche o programa SEM gravar.

## F · As 11 leituras, para você confirmar (hoje W5; o texto inteiro em `docs/DECISOES.md`, D-2026-12-24-2)

- [ok ] 1. O escoamento no tempo é uma escolha de cada análise, na página **In time**, e começa desligado. **Confirmo**?
- [ok ] 2. Ele continua da última iteração do permanente, tenha ela assentado ou não, com a mesma malha e a mesma turbulência: o que se vê mudar são as oscilações grandes. **Confirmo**?
- [ok ] 3. O tempo mede-se em D/U, o que o fluido leva para andar um diâmetro do tubo. A tela diz quantos segundos são. **Confirmo**?
- [ok ] 4. Os primeiros 50 D/U nunca contam. No tê de perna cega de 0.2 D a oscilação levou perto de 45 D/U para nascer, e até lá o escoamento parecia parado. **Confirmo**?
- [ok ] 5. A simulação acaba quando a queda de pressão média e a tensão média na parede do alvo se sabem com erro de até 3 % e, depois do começo, passou a janela inteira. **Confirmo**?
- [ok ] 6. O número de Courant começa em 10, com três voltas em cada passo. Com 1, as médias mudaram menos que o erro delas e a conta levou três vezes mais tempo. **Confirmo**?
- [ok ] 7. A areia anda numa janela de 100 D/U, com um instante gravado a cada 0.2 D/U. Com 20 D/U, a conta parava num trecho quieto, com a queda de pressão 8 % abaixo. **Confirmo**?
- [ok ] 8. Os grãos entram ao longo da janela inteira, e o que chega ao fim dela sem ter saído volta ao começo. **Confirmo**?
- [ok ] 9. A tela mostra o erro do pico medido entre dez pedaços da janela, e avisa quando ele passa do pedido e do que o acaso dos grãos explica. Aí o que resolve é uma janela maior. **Confirmo**?
- [ok ] 10. O estudo de malha simula o escoamento no tempo em cada malha. Demora na mesma proporção, e a tela diz isso antes. **Confirmo**?
- [ok ] 11. O programa não começa se o disco não tiver espaço para o que vai gravar. **Confirmo**?

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_cfd_tempo_RESULTADO.md` (uma cópia deste arquivo, marcada, com a linha da suíte colada), e o do ricochete em
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_ricochete_RESULTADO.md` (na linha da suíte dele, escreva «a do outro roteiro»). Depois, um bloco de cada vez:

```powershell
Set-Location 'E:\Erosion Rate'
git add docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_ricochete_RESULTADO.md
git add docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_cfd_tempo_RESULTADO.md
git commit -m "docs: record the owner's sand rebound and flow in time UI runs"
git --no-pager status -s
$env:PUSH_GATE_DRY = "1"
& .\scripts\push_gate.ps1
Remove-Item Env:PUSH_GATE_DRY
```

⛔ PARE se o `status` listar algo, ou se o ensaio não terminar em `SUITE: PASS passed=2393 failed=0 errors=0 skipped=12 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0` e `PUSH_GATE: ENSAIO - tudo verde`.

```powershell
& .\scripts\push_gate.ps1
git --no-pager ls-remote origin refs/heads/main
git --no-pager rev-parse HEAD
```

O veredito: o `ls-remote` = o `rev-parse HEAD`. ⚠️ O commit da catraca do Windows nasce no SEU PC: se preferir o push pela nuvem, mande o arquivo `tests\baselines\gates\catraca.json` e o
`catraca_referencia_win32.txt` da mesma pasta.
