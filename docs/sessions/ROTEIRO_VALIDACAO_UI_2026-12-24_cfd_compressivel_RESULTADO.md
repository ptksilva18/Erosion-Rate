# Roteiro de validação pela tela — 2026-12-24, o fluido que se comprime (D-2026-12-24-3)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_janela_cfd_compressivel.py` e `test_execucao_compressivel.py`; os valores esperados foram lidos da janela principal com o projeto de exemplo e o solver de
verdade, no seu PC e no Linux (`arquivos/261224_leituras_roteiro_compressivel.py`), numa cópia do repositório. O resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_cfd_compressivel_RESULTADO.md` (o dono), DEPOIS de trazer os commits: uma CÓPIA
deste arquivo, marcada.

O que entrou: na página **Flow** da análise **CFD setup**, a densidade da mistura pode mudar com a pressão e a temperatura. Um gás que perde pressão ocupa mais espaço e anda mais depressa, e a areia vai com ele. Começa desligado: nenhuma análise que você já
tem muda de número, e nenhum cálculo do CFD já feito pede outro.

**Este pacote traz também o do ricochete e o do escoamento no tempo** (`erosion-rate-2026-12-24-ricochete.bundle` e `erosion-rate-2026-12-24-cfd-tempo.bundle`), que ficam dispensados. Se ainda não fez os roteiros deles, faça os três de uma vez, com uma
suíte e um push só: os blocos 0 e 1 daqui; as partes A a F de `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_ricochete.md` e de `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_cfd_tempo.md`; as partes A a E daqui; e o push do fim daqui. Os dois de antes
valem nesta versão como estão, menos nisto: os manuais já são os deste pacote, e no do tempo a mensagem da janela em **301** agora sai por extenso, como na parte C daqui. Se já trouxe um dos dois, ⛔ PARE no bloco 0 e me diga: refaço este em cima dos seus
commits.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os commits — PowerShell

O pacote é `erosion-rate-2026-12-24-cfd-compressivel.bundle`. Já o deixei em `E:\Erosion Rate\arquivos\`; o `sha256` vem na mensagem da conversa.

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager branch --show-current
git --no-pager ls-remote origin refs/heads/main
git --no-pager log --oneline dbb2dde..HEAD
git --no-pager status -s
(Get-FileHash 'arquivos\erosion-rate-2026-12-24-cfd-compressivel.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-24-cfd-compressivel.bundle'
```

⛔ PARE se: o ramo não é `main`; o `ls-remote` não começa com `dbb2dde`; o `log` traz algo; o `status` lista algo; o hash difere do da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-24-cfd-compressivel.bundle' claude/project-thread-k1wonf
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -19
git --no-pager log -18 --format='%ae %ce'
Select-String -Path 'core\cfd\mistura_compressivel.py' -Pattern '^class Mistura'
Select-String -Path 'core\cfd\em_uma_dimensao.py' -Pattern '^def '
Select-String -Path 'core\cfd\numerica_compressivel_no_tempo.py' -Pattern '^def '
```

⛔ PARE se o `merge --ff-only` recusar ou se um dos `Select-String` não achar nada.
- [ ok] Os 18 commits em cima do `dbb2dde`, de baixo para cima:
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
      `docs: record the flow in time of the CFD phase`,
      `fix(cfd): say in words which times of the flow in time do not fit`,
      `feat(cfd): let the density follow the pressure and the temperature`,
      `feat(gui): show the fluid whose density changes, its temperature and its Mach number`,
      `docs(manual): describe a gas that expands`,
      `docs: record the fluid that compresses of the CFD phase`.
      Os oito primeiros são os do ricochete, os cinco seguintes os do escoamento no tempo, e os cinco últimos os deste roteiro.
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
git commit -m "test(gates): register the Windows ratchet reference for the fluid that compresses"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_comprime
Get-Content 'arquivos\vigia\roteiro_comprime\status.json' -TotalCount 3
```

- [ok ] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 171 vigiados`** e depois **`CATRACA: OK`**.
- [ok ] A linha esperada: **`SUITE: PASS passed=2449 failed=0 errors=0 skipped=12 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0`**. Cole aqui a linha que saiu, por extenso (é a 2.ª linha do `status.json`):
      - vigia: `COLE_AQUI`

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 2461: mande o arquivo `arquivos\vigia\roteiro_comprime\log.txt`.

```powershell
Copy-Item 'docs\manual\exemplos\projeto_exemplo.json' 'arquivos\exemplo_comprime.json'
.\.venv\Scripts\python.exe -m gui.main 'arquivos\exemplo_comprime.json'
```

Deixe a tela em **English** e **View → Decimal places** em **3**. A pasta dos casos é a mesma dos roteiros anteriores (**Tools → CFD environment…**).

## A · O fluido na página Flow

- [ ok] **CFD setup 1**, **Edit inputs…**, página **Flow**, grupo **Fluid**: **The density** está em **Constant**, e a temperatura e os dois calores específicos ficam cinzentos. No grupo **Relaxation**, as duas últimas também.
- [ ok] Escolha **Changes with pressure and temperature** e aperte **Calculate**: **The temperature at the inlet is missing: with a density that changes, give it on the Flow page.**
- [ok ] Marque **given** na temperatura, ponha **60** e aperte **Calculate**. Na tabela: **Molar mass of the gas over the Z factor** **22.160** kg/kmol, **Speed of sound at the inlet** **239.554** m/s, **Mach number at the smallest diameter** **0.263** (com a densidade constante era
      0.253).
- [ok ] Ponha a pressão em **15** e aperte **Calculate**: **The flow rate does not pass at the narrowest place: it needs 4.000 times the flow rate per area of the inlet, and at the speed of sound only 3.104 fit.** Volte para **125** e **Calculate**.

## B · A simulação

- [ok ] **Calculate**, página **Generate**, **Generate mesh**: **734976** células, com todas as conferências **ok**. Se você já tem a malha do roteiro da areia nesta pasta, ela serve: a densidade não a muda.
- [ok ] Página **Simulate**, **Simulate**: **converged at iteration 350**, em cerca de **12 minutos** no seu PC. Na tabela dos critérios há uma linha nova, **Residual: energy**, e todas ficam com ✓.
- [ok ] Aba **Results**, seção **Flow on disk**, no seu PC e no Linux:

      | | seu PC | Linux |
      |---|---:|---:|
      | **Pressure drop, from inlet to outlet [Pa]** | 750424.105 | 750428.260 |
      | **Highest velocity [m/s]** | 98.836 | 98.837 |
      | **Density change in the cut [%]** | 10.763 | 10.763 |
      | **Highest Mach number [-]** | 0.435 | 0.435 |
      | **Lowest temperature [°C]** | 59.196 | 59.196 |
      | **Highest temperature [°C]** | 60.006 | 60.006 |
      | **Absolute pressure at the outlet [bara]** | 117.496 | 117.496 |

      Com a densidade constante a queda de pressão era de 703 kPa: o gás que se expande no cone anda mais depressa. A linha **Pressure at the inlet, above the one asked for [%]** fica perto de zero.
- [ok ] O aviso de que a densidade mudaria demais já não aparece em **Messages**: agora ela muda na conta.
- [ ok] Aba **Charts**, **Flow: residuals**: há mais uma linha, a da energia. Aba **Model**, **Flow: wall pressure in 3D** e **Flow: velocity on the section**, como antes.

## C · A areia nele

- [ok ] Página **Erosion**, **Compute the erosion**: cerca de **8 minutos** no seu PC. **the peak settled with 400000 particles**.
- [ok ] O primeiro ponto da tabela, no seu PC: **0.029 mm/ton**, com erro de **4.804 %**; no Linux, **0.030**, com 4.733 %. Com a densidade constante era 0.031, com 4.6 %: aqui a diferença é menor que o acaso dos grãos.
      Confere se o seu ficou entre **0.026** e **0.034** mm/ton.
- [ok ] **Save report…** em PDF, para `arquivos\`: a seção do escoamento traz a temperatura, a velocidade do som e o número de Mach.
- [ok ] **CFD setup 2**, página **In time**: ponha a janela em **301** e aperte **Calculate**: **Cannot calculate: The window in which the sand travels (301.000 D/U) has to be between two saved instants (0.400 D/U) and the most the simulation
      advances (300.000 D/U).** É a mensagem que antes saía com o nome interno da entrada.

## D · O que não muda, e os manuais

- [ ok] Na página **Flow**, volte a densidade para **Constant** e aperte **Calculate**: a página **Simulate** diz que o que está no disco é de outras entradas. Se você tem o caso do roteiro anterior com a densidade constante, abra-o: os números são os de antes.
- [ok ] **Help → User manual** e **Help → Technical manual**: abrem as edições novas (a 12 em português, a 11 em inglês). No do usuário, a Seção 24 traz «A gas that expands»; no técnico, 25.8.
- [ok ] Feche o programa SEM gravar.

## E · As 10 leituras, para você confirmar (hoje W5; o texto inteiro em `docs/DECISOES.md`, D-2026-12-24-3)

- [ok ] 1. A densidade que muda é uma escolha de cada análise e começa desligada. As análises já feitas ficam como estão. **Confirmo**?
- [ok ] 2. Gás e líquido são um fluido só, com a mesma velocidade e a mesma temperatura em cada lugar, e nada evapora nem condensa. O gás é ideal com o fator de compressibilidade da entrada, e o líquido não se comprime. **Confirmo**?
- [ok ] 3. A pressão e a temperatura são as da entrada do corte. Sem **given**, valem as da análise de base, que só o black oil tem. A densidade do gás continua a ser a da análise de base, e um aviso sai quando as três não combinam com um gás de verdade. **Confirmo**?
- [ok ] 4. Os calores específicos começam no do metano a 27 °C, 2230 J/(kg·K), e no da água, 4180. Os dois se mudam. **Confirmo**?
- [ok ] 5. A parede não troca calor, e a viscosidade é a da análise em todo lugar. **Confirmo**?
- [ok ] 6. A pressão que se cumpre é a da entrada, e a da saída sai da conta. **Confirmo**?
- [ok ] 7. O programa não simula uma vazão que não cabe no lugar mais estreito à velocidade do som, e diz quanto falta. Quando o atrito já deixa menos de 10 % de folga sai um aviso. **Confirmo**?
- [ok ] 8. Se o fluido passa da velocidade do som num lugar, a simulação vale, com um aviso. **Confirmo**?
- [ok ] 9. A areia sente a densidade de cada lugar, e a fórmula de cada choque não muda. **Confirmo**?
- [ok ] 10. O peso do fluido fica fora da simulação, com um aviso quando ele mudaria a densidade mais de 4.5 %. **Confirmo**?

## O push (só DEPOIS do RESULTADO acima)

Escreva os três RESULTADOS em `docs/sessions/`, cada um uma cópia do roteiro dele, marcada: `ROTEIRO_VALIDACAO_UI_2026-12-24_ricochete_RESULTADO.md`, `ROTEIRO_VALIDACAO_UI_2026-12-24_cfd_tempo_RESULTADO.md` e
`ROTEIRO_VALIDACAO_UI_2026-12-24_cfd_compressivel_RESULTADO.md`. A linha da suíte vai só no último; nos outros dois, escreva «a do outro roteiro». Depois, um bloco de cada vez:

```powershell
Set-Location 'E:\Erosion Rate'
git add docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_ricochete_RESULTADO.md
git add docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_cfd_tempo_RESULTADO.md
git add docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_cfd_compressivel_RESULTADO.md
git commit -m "docs: record the owner's sand rebound, flow in time and compressible fluid UI runs"
git --no-pager status -s
$env:PUSH_GATE_DRY = "1"
& .\scripts\push_gate.ps1
Remove-Item Env:PUSH_GATE_DRY
```

⛔ PARE se o `status` listar algo, ou se o ensaio não terminar em `SUITE: PASS passed=2449 failed=0 errors=0 skipped=12 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0` e `PUSH_GATE: ENSAIO - tudo verde`.

```powershell
& .\scripts\push_gate.ps1
git --no-pager ls-remote origin refs/heads/main
git --no-pager rev-parse HEAD
```

O veredito: o `ls-remote` = o `rev-parse HEAD`. ⚠️ O commit da catraca do Windows nasce no SEU PC: se preferir o push pela nuvem, mande o arquivo `tests\baselines\gates\catraca.json` e o
`catraca_referencia_win32.txt` da mesma pasta.
