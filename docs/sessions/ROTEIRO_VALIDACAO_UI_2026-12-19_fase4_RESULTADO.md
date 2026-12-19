# Roteiro de validação pela tela — 2026-12-19, a fase 4: o riser flexível (BUGS.md §14, D-2026-12-19-1)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_janela_riser.py`.
O resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_fase4_RESULTADO.md` (o dono), DEPOIS de trazer os
commits: uma CÓPIA deste arquivo, marcada (o próprio roteiro fica sem marcas). Confira, antes do commit, que a cópia
salva tem mesmo as suas marcas.

O que entrou: **Tools → New flexible riser analysis…**, um tipo novo de análise com base numa análise de erosão de
duto flexível; o perfil por pontos (digitados ou de um CSV) ou pela catenária estática; o raio da conta é o MBR de
projeto da base e só passa ao raio local de cada ponto quando a caixa é marcada (a sua escolha «MBR de projeto;
perfil por escolha»); na aba Model, o perfil e a seção; na aba Charts, o raio e a perda ao longo do riser. Nenhum
número de erosão mudou: a catraca do Linux deu PROVA (o código vigiado mudou, os números não), e o Windows pede o
registro de plataforma (§1).

Os números abaixo são os do Linux. No Windows, o último algarismo de um número pode diferir (a biblioteca matemática
de lá difere no último bit, como nos 8 números já registrados): confira os 14 primeiros algarismos.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os 3 commits — PowerShell

O pacote tem um NOME NOVO, `erosion-rate-2026-12-19-fase4.bundle`, e vem na mensagem da conversa com o `sha256`.
Salve SÓ ele em `E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\`: um arquivo solto lá trava o fast-forward;
este roteiro chega pelo próprio pacote).

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager rev-parse --short HEAD
(Get-FileHash 'arquivos\erosion-rate-2026-12-19-fase4.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-19-fase4.bundle'
```

⛔ PARE se: o `status` lista algum arquivo; o HEAD não é `4514532`; o hash difere do da mensagem; o `verify` não diz
«is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-19-fase4.bundle' claude/project-thread-0sdpyx
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -4
git --no-pager log -3 --format='%ae %ce'
Select-String -Path 'gui\dialogs\riser.py' -Pattern 'class JanelaRiser'
Select-String -Path 'core\geometria\catenaria.py' -Pattern 'def resolver'
```

⛔ PARE se o `merge --ff-only` recusar, ou se um dos `Select-String` não achar nada (o código novo não entrou).
- [ok ] Os 3 commits no topo, de baixo para cima: `feat(core): flexible riser analysis with profile radius and static
      catenary`, `feat(gui): flexible riser window, profile and section drawings and charts`, `docs: record the
      flexible riser phase`; em cima do `4514532`; os e-mails são o noreply.
- [ ok] Os `Select-String` mostram `class JanelaRiser(JanelaAcessivel):` e `def resolver(h: float, theta: float) ->
      Catenaria:`.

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

- [ok ] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 63 vigiados`** e depois **`CATRACA: OK`**.
- [ok ] O `status` mostra só ` M tests/baselines/gates/catraca.json` (e o `catraca_referencia_win32.txt`, se ele
      mudar).

```powershell
git add tests/baselines/gates/catraca.json
git add tests/baselines/gates/catraca_referencia_win32.txt
git commit -m "test(gates): register the Windows ratchet reference for the flexible riser"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_fase4
```

- [ok ] A última linha do vigia: **`SUITE: PASS passed=410 failed=0 errors=0 skipped=2`** com `quedas=0 limites=0
      orfaos_depois=0`. (Copie essa linha no RESULTADO, por extenso.)

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 412.

```powershell
.\.venv\Scripts\python.exe -m gui.main
```

## A · O riser pela catenária, com o MBR de projeto (em English)

- [ ok] **Tools → New erosion analysis…**, **Component** = **Flexible pipe (interlock carcass)**, deixe os outros
      valores como abrem, **Calculate**, feche.
- [ok ] **Tools → New flexible riser analysis…**: a janela nasce larga e alta (a tabela do resultado com a sobra da
      altura), sem barra horizontal, também depois do Calculate. **Base erosion analysis** já mostra a Erosion 1. **Profile source** = **Static catenary**; digite
      **h** `1000`, **θ** `10`, **Δs** `50`. A caixa **Use the local radius of the profile in the calculation**
      fica DESMARCADA.
- [ ok] Em **Cross-section (drawing only)**, **Add layer** duas vezes: 1 = **Carcass** `8`, 2 = **Inner pressure
      sheath** `10`.
- [ ok] **Calculate**: a tabela tem 25 linhas, sem a numeração repetida à esquerda; a 1.ª `1 | 0.0 |
      6968.908795874238 |` (vazia na E_L,y) e a última `25 | 1191.7535925942102 | 210.1383127306031 |`. Embaixo:
      **Design MBR: annual loss of 0.0016660873119324223 mm/year, the same along the whole riser.** e **No
      warnings.** O cabeçalho da 4.ª coluna é **E_L,y [mm/year]**, inteiro.
- [ ] **OK**. Na árvore, **Flexible riser 1 | Calculated** debaixo da Erosion 1.

⭐ **Bate?** Mande um print da janela antes do OK.

## B · O perfil e a seção (a aba Model, o Flexible riser 1 selecionado)

- [ok ] O título **Flexible riser — profile** e, ao lado, a caixa **Profile**. O desenho: a linha do topo ao fundo,
      o fundo tracejado, a cota **h = 1000.0 m** na vertical e **X = 511.94863512444476 m** na horizontal, o texto
      **Top** e, no fim, UM texto só **TDP · R min = 210.1383127306031 m** com uma marca vermelha. A linha sem cor
      (com o MBR de projeto a perda é uma só).
- [ok ] A legenda: o comprimento do topo ao TDP `1191.7535925942102`, o parâmetro **a** `210.1383127306031`, a
      distância horizontal X, o menor raio e a posição dele, o MBR de projeto da base, **Radius used in the
      calculation | Design MBR of the base** e a perda anual (SEM «governing point»).
- [ok ] A caixa → **Cross-section**: o título **Flexible riser — cross-section**, o furo com a cota **D = …** (o D da
      base) e dois anéis; os nomes **Carcass** e **Inner pressure sheath** FORA do círculo, numa coluna à direita,
      cada um ligado à sua camada por uma linha tracejada, sem se cruzar. A legenda: as duas espessuras em mm, o D e
      o diâmetro externo = D + 2 × 18 mm.
- [ok ] Arraste um nome de camada: a tracejada acompanha; **Reset layout** devolve à coluna.

⭐ **Bate?** Mande um print da seção.

## C · O raio local do perfil (a sua escolha: só com a caixa marcada)

- [ok ] **Edit inputs…** do Flexible riser 1, MARQUE **Use the local radius of the profile in the calculation**,
      **Calculate**: a coluna E_L,y preenchida em todas as 25 linhas; a última `25 | 1191.7535925942102 |
      210.1383127306031 | 4.648253580496536e-06`. Embaixo: **Local radius: highest annual loss of
      4.648253580496536e-06 mm/year at point 25 (s = 1191.7535925942102 m, R = 210.1383127306031 m).** e **4
      warning(s) — see the Messages panel.**
- [ok ] O **Messages**, 4 avisos: o raio local escolhido (a referência pede o de operação com a dinâmica; o MBR de
      projeto é o conservador); a catenária estática; **The smallest radius of the profile (210.1383127306031 m) is
      larger than the design MBR (1.0 m)…**; **25 points have a radius of curvature above 50.0 diameters (up to
      69689.08795874238)…**. **OK**.
- [ ok] **Model → Profile**: a linha colorida do azul (topo) ao vermelho (TDP); a legenda **Annual thickness loss
      E_L,y — governing point 25 | 4.648253580496536e-06** com a amostra vermelha e **Radius used in the calculation
      | Local radius of the profile**.
- [ ok] **Results**: a caixa traz **Outputs at the governing point 25**, **Intermediate values** e **Annual thickness
      loss E_L,y [mm/year]** (uma linha por ponto, «Point n (s = …, R = …)»).
- [ok ] **Charts**: **Riser: radius of curvature along the riser** — R em escala log caindo do topo ao TDP, a linha
      tracejada **Design MBR** embaixo e o ponto vermelho no TDP. Troque para **Riser: annual loss along the
      riser** e aperte **Draw**: a perda subindo até o ponto vermelho no TDP; o texto igual ao resumo da janela.

⭐ **Bate?** Mande um print do perfil colorido e um do gráfico da perda.

## D · Os pontos de um CSV

```powershell
Set-Content -Path 'arquivos\teste_riser.csv' -Encoding utf8 -Value @('z;x;y', '0;0;0', '-1;1;0', '-2.5;1.5;0.5', '-5;1.5;0.5', '-7.5;1.5;0.5')
```

- [ok ] **Tools → New flexible riser analysis…**, **Profile source** = **Points (table or CSV file)**, **Import CSV…**
      → `arquivos\teste_riser.csv`: a tabela com 5 pontos (x, y, z nas colunas certas, mesmo com o arquivo na ordem
      z; x; y) e **5 points read from …**.
- [ ok] **Calculate** (caixa desmarcada): a coluna R = vazio, `2.832107577994405`, `4.763139720814412`, **∞**, vazio
      (as pontas não têm raio; o ponto 4 está num trecho reto). **No warnings.** (o menor raio, 2.83 m, é maior
      que o MBR de 1.0 m da base).
- [ok ] Marque a caixa, **Calculate**: E_L,y só nos pontos 2 e 3; os avisos do raio local e do menor raio acima do
      MBR (nenhum dos 50 diâmetros: 2.83 m é 28 D). **Model**: sem cotas h e X; o fim diz **Bottom**, e o texto
      **R min = 2.832107577994405 m** no ponto 2. **Cancel**.

⭐ **Bate?**ok

## E · As línguas, o arquivo e o Recalcular

- [ok ] **View → Language → Português**: a árvore **Riser flexível 1**, o título **Riser flexível — perfil**, a seção
      com **Carcaça** e **Barreira de pressão interna**. **Español**: **Riser flexible 1**. Volte a **English**.
- [ ok] **File → Save As…** `arquivos\teste_riser.json`, **File → New**, **File → Open** o arquivo, selecione o
      Flexible riser 1: o perfil aparece sem cor (abrir não calcula); **Recalculate** calcula a Erosion 1 e depois o
      riser (duas linhas **Calculated:** no Messages, nessa ordem) e as cores voltam.

⭐ **Bate?**ok

## F · As leituras para você confirmar (D-2026-12-19-1, hoje W5)

- [ok ] 1. Os pontos com raio acima de 50 D são CALCULADOS e avisados (o modelo fora da faixa), não tirados da conta.
      Marque **Confirmo** ou diga o que prefere.
- [ ok] 2. Os pontos sem raio finito (as pontas dos pontos importados, um trecho reto) não têm perda calculada.
      **Confirmo**?
- [ok ] 3. No perfil, cada trecho leva a cor da perda do seu ponto de BAIXO. **Confirmo**?
- [ok ] 4. O arquivo de pontos é x, y, z em metros (cabeçalho em qualquer ordem; `;`, tabulação ou `,`). Se o seu
      programa de análise global exporta outras colunas, escreva quais aqui. **Confirmo**?
- [ok ] 5. O perfil é desenhado DESENVOLVIDO (a distância horizontal acumulada desde o topo × a altura): um riser que
      vira em planta aparece desenrolado. **Confirmo**?
- [ ok] A seção só desenha as espessuras digitadas: o projeto não tem cópia licenciada da especificação do duto
      flexível. Se tiver uma, ponha em `arquivos\fontes\` (fora do git) e diga aqui.

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_fase4_RESULTADO.md` (uma cópia deste arquivo,
marcada), confira que ela tem as marcas, faça o commit dela e siga o `scripts/push_gate.ps1` como no handoff
(`docs/handoffs/HANDOFF_2026-12-19_fase4.md`), com o ensaio (`PUSH_GATE_DRY`) primeiro.
