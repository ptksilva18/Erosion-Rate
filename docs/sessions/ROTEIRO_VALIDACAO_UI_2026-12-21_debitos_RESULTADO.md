# Roteiro de validação pela tela — 2026-12-21, oito débitos fechados (D-2026-12-21-1 a -5)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_caixa_numerica.py`,
`test_ok_recusado.py`, `test_janela_analises.py`, `test_erosao_entrada_invalida.py` e `test_imagem_3d.py`; os valores
esperados foram lidos da janela principal com o projeto de exemplo (`arquivos/261221_leituras_roteiro_debitos.txt`, na
nuvem).
O resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-21_debitos_RESULTADO.md` (o dono), DEPOIS de trazer os
commits: uma CÓPIA deste arquivo, marcada (o próprio roteiro fica sem marcas).

O que entrou:
1. **As caixas numéricas** guardam o número digitado inteiro, aceitam expoente e recusam à vista o que não é número. O
   **OK** não fecha a janela com uma entrada recusada.
2. **Quatro análises novas** no menu Tools: a areia pela sonda, a gestão de areia, o ensaio de material (K e n) e o
   diagnóstico de falha de choke.
3. Uma análise de erosão que o programa não lê diz o motivo nas abas Model e Charts; a janela do riser não troca mais
   a base em silêncio.
4. **As réguas**: a imagem da vista 3D conferida pelos pixels e, no Windows, os textos medidos com a fonte das janelas.
5. **Os manuais**: o português na edição 3 e o inglês na edição 2, com as quatro análises.

Nenhum número de erosão mudou: a referência da catraca é a mesma, linha a linha. Nenhuma biblioteca nova.
⚠️ Este pacote inteiro ainda NÃO rodou no Windows (só a parte das fontes rodou aí). A régua da imagem 3D roda no
Windows pela primeira vez agora.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os commits — PowerShell

O pacote tem um NOME NOVO, `erosion-rate-2026-12-21-debitos.bundle`, e vem na mensagem da conversa com o `sha256`.
Salve SÓ ele em `E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\` nem em `docs\manual\`: um arquivo solto lá
trava o fast-forward).

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager branch --show-current
git --no-pager log --oneline -1
(Get-FileHash 'arquivos\erosion-rate-2026-12-21-debitos.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-21-debitos.bundle'
```

⛔ PARE se: o `status` lista algum arquivo; o ramo não é `main`; o HEAD não é `91e8122 docs: record the confirmed
English manuals readings`; o hash difere do da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-21-debitos.bundle' claude/project-thread-imq7j1
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -7
git --no-pager log -6 --format='%ae %ce'
Select-String -Path 'gui\widgets\caixa_numerica.py' -Pattern '^class CaixaNumerica'
Select-String -Path 'gui\tipos\registro.py' -Pattern '^class Definicao'
Select-String -Path 'core\dnv\gestao_areia.py' -Pattern '^def densidade_seca'
Test-Path 'tests\imagem_3d.py'
```

⛔ PARE se o `merge --ff-only` recusar, se um dos `Select-String` não achar nada ou se o `Test-Path` disser `False`.
- [ok ] Os 6 commits em cima do `91e8122`, de baixo para cima: `feat(core): add four analyses from the calculation
      reference`, `test: check the 3D picture and measure text with a real font`, `feat(gui): open the four analyses and
      keep the exact typed numbers`, `docs(manual): cover the four analyses in both manuals`, `docs(gui): state what the
      field decimals mean now`, `docs: record the eight closed debts`; os e-mails são o noreply.

## 1 · A catraca e a suíte

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

- [ok ] **`CATRACA: PLATAFORMA PENDENTE`** (sistema win32), com a referência igual ou «difere da canônica só no último
      bit». É o esperado: há módulos novos em `core/`, e a referência do Windows se registra no Windows.

⛔ PARE se disser `DERIVA`, `VERSÃO` ou qualquer outra coisa que não `PLATAFORMA PENDENTE` ou `OK`.

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py registrar --plataforma
.\.venv\Scripts\python.exe scripts\catraca.py verificar
git --no-pager status -s
```

- [ok ] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 77 vigiados`** e depois **`CATRACA: OK`**.
- [ok ] O `status` mostra só ` M tests/baselines/gates/catraca.json` (e o `catraca_referencia_win32.txt`, se ele mudar).

```powershell
git add tests/baselines/gates/catraca.json
git add tests/baselines/gates/catraca_referencia_win32.txt
git commit -m "test(gates): register the Windows ratchet reference for the four analyses"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_debitos
Get-Content 'arquivos\vigia\roteiro_debitos\status.json' -TotalCount 3
```

Durante a suíte uma janela com um desenho 3D aparece por um instante: é a régua da imagem.

- [ok ] A linha esperada: **`SUITE: PASS passed=779 failed=0 errors=0 skipped=2`**. Cole aqui a linha que saiu, por
      extenso (é a 2.ª linha do `status.json`):
      - vigia: `COLE_AQUI`

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 781: mande o arquivo
`arquivos\vigia\roteiro_debitos\log.txt`.

O projeto de exemplo e os anexos das mensagens têm de sair do script iguais, byte a byte:

```powershell
.\.venv\Scripts\python.exe scripts\manual_figuras.py exemplo
.\.venv\Scripts\python.exe scripts\manual_figuras.py mensagens --lingua pt
.\.venv\Scripts\python.exe scripts\manual_figuras.py mensagens --lingua en
git --no-pager status -s
```

⛔ PARE se o `status` listar algum arquivo (⛔ NÃO rode `manual_figuras.py figuras` nem `manual_word.py` no Windows).

```powershell
Copy-Item 'docs\manual\exemplos\projeto_exemplo.json' 'arquivos\exemplo_roteiro_261221.json'
.\.venv\Scripts\python.exe -m gui.main 'arquivos\exemplo_roteiro_261221.json'
```

Deixe a tela em **English** e **View → Decimal places** em **3** (os números abaixo são os dessa tela).

## A · As caixas numéricas

Selecione **Erosion 1 — Pipe bend**, **Edit inputs…**, e na caixa do diâmetro interno (**Inner diameter**), digite cada
texto e aperte Tab:

- [ok ] `0.25451234`: a caixa mostra **0.25451234** (antes virava 0.25451), e a dica (o mouse parado em cima) diz o mesmo.
- [ok ] `2.545e-1`: mostra **0.25450** (antes virava 2.5451).
- [ok ] `0.2545`: mostra **0.25450**, também num Windows com vírgula decimal (antes virava 25).
- [ok ] `0,2545`: num Windows com vírgula decimal, mostra **0.25450**; num com ponto decimal, fica **0,2545** em
      vermelho. Nos dois casos, nunca vira 25 nem 2545.
- [ok ] `abc`: fica **abc** em vermelho; a dica diz «Inner diameter: "abc" is not a number (use a decimal point, no
      thousands separator).».
- [ok ] Com o `abc` na caixa, **Calculate** (na última aba): «Cannot calculate: Inner diameter: "abc" is not a number …», e nenhum
      resultado novo com o diâmetro de antes.
- [ok ] Com o `abc` na caixa, **OK**: a janela NÃO fecha; ela vai para a caixa e mostra o motivo ao lado.
- [ok ] Com o foco em outra caixa, gire a roda do mouse por cima do diâmetro: o número não muda (a página rola, se houver
      o que rolar).
- [ok ] **Cancel**: a janela fecha, e a Erosion 1 fica como estava (diâmetro 0.1).

A tabela com uma célula ruim: selecione **Route 1 — Production line**, **Edit inputs…**:

- [ok ] No nó 2, troque o **x** (10.0) por `10,5` e aperte **OK**: a janela NÃO fecha; acima dos botões, «The inputs were
      not kept: Node 2: x "10,5" is not a number (use a decimal point, no thousands separator).», e a tabela continua
      com tudo o que você digitou.
- [ok ] **Cancel** fecha a janela.

⭐ **Bate?** Mande um print da caixa em vermelho com a dica.

## B · As quatro análises novas

- [ok ] O menu **Tools** tem, depois do riser: **New material test analysis (K and n)…**, **New sand rate from probe
      analysis…**, **New sand management analysis…** e **New choke failure diagnosis…**.

### B1 · A areia pela sonda

Selecione **Sand rate from probe 1** (debaixo da Erosion 3), **Edit inputs…**, **Calculate**:

- [ ok] A base é **Erosion 3 — Intrusive erosion probe**; a areia deduzida: **2.737e-05** kg/s, **0.027** g/s, **0.863**
      ton/year, **0.088** ppmV; «No warnings.».
- [ok ] **OK**. **Results**, a variável **Deduced sand**: a areia digitada na base **0.100** ton/year e a razão
      **8.631**. A variável **Check: the base with the deduced sand**: a **Annual thickness loss E_L,y** é **0.010**
      mm/year, a perda medida que você digitou (o fechamento).
- [ok ] **Charts**, **Probe: deduced sand against velocity**: a curva desce com a velocidade; o ponto de operação em 15 m/s;
      a linha tracejada em 5 m/s.

### B2 · A gestão de areia

Selecione **Sand management 1** (debaixo da Erosion 1), **Edit inputs…**, **Calculate**:

- [ok ] A areia aceitável **6.424** ton/year; o que limita, **The sand handling capacity**; a areia da base **0.100**
      ton/year; a razão **0.016**; «No warnings.».
- [ok ] Na aba **Risk and safeguards**, 4 salvaguardas marcadas, o risco **High** sem elas e **Low** com elas.
- [ok ] Desmarque **Continuous measurement of produced sand** e, na 1.ª aba, **Calculate**: «1 warning(s) — see the
      Messages panel.», e no Messages «The acceptable sand only holds if the produced sand is measured continuously, and
      that safeguard is not selected.». Marque de novo, **Calculate** outra vez («No warnings.») e **OK**.
- [ ok] **Results**, **Acceptable sand**: a que a erosão aceita, **8.336** ton/year; a vida com a areia da base,
      **2083.917** years; a classe, **Class 3 (10.000 to 20.000 m/s)**. **Capacity**: a areia seca por volume,
      **1606.061** kg/m³.
- [ok ] **Charts**, **Acceptable sand against velocity**: a curva da erosão, a reta da capacidade, as classes e o ponto da
      base em 15 m/s.

### B3 · O ensaio de material

Selecione **Material test 1**, **Edit inputs…**, **Calculate**:

- [ok ] **n = 2.475** e **K = 1.860e-09**; o aço-carbono da biblioteca, **2.600** e **2.000e-09**; «No warnings.». **OK**.
- [ok ] **Results**, **Measured / fitted loss [-]**: **1.005**, **0.974** e **1.021**. **Charts**: os três pontos, a reta
      do ajuste e a da biblioteca, em escala log-log.
- [ok ] **Edit inputs…** de novo, selecione a linha de 200 m/s, **Remove velocity** e **Calculate**: o Messages diz «The
      fit uses 2 impact velocities; at least 3 are recommended.». O Calculate guarda as entradas na análise, como nas
      outras janelas: **Add velocity**, digite `200` e `9.4e-4`, **Calculate** («No warnings.», n = 2.475 outra vez) e
      **OK**.

### B4 · O diagnóstico de falha de choke

Selecione **Choke diagnosis 1**, **Edit inputs…**, **Calculate**:

- [ok ] Os dois sintomas marcados (vazão com o choke fechado; vazão maior que a calculada) e 5 causas, nesta ordem: **Cage
      collapse**, **Erosion of the plug or sleeve tip, or of the seat**, **Brittle fracture of the plug tip or of the
      cage** (cada uma «explains 2 of 2 symptoms»), **Erosion of the cage holes** («explains 2 of 2 symptoms (1 only as
      possible)») e **Sand damage to the moving seals** («explains 1 of 2 symptoms»).
- [ok ] **OK**. **Results**, uma variável por causa, com o que ela explica, o que não explica, o que ainda conferir e as
      origens típicas. **Model** diz «This analysis (Choke diagnosis) has no drawing.».

### B5 · As línguas e o arquivo

- [ok ] **View → Language → Português** e depois **Español**: as abas das quatro análises trocam de língua, e nenhum texto
      fica cortado nem aparece entre ⟦ ⟧. Volte para **English**.
- [ok ] **File → Save**, feche o programa, abra de novo o mesmo arquivo: as 10 análises voltam com as entradas (não
      calculadas).

⭐ **Bate?** Mande um print da janela da gestão de areia calculada e um do gráfico dela.

## C · A erosão que o programa não lê, a base que some e a vista 3D

A base do riser que deixa de servir (na mesma cópia):

- [ ok] **Erosion 2 — Flexible pipe (interlock carcass)**, **Edit inputs…**, troque o componente para **Smooth straight
      pipe**, **OK**. Depois **Flexible riser 1**, **Edit inputs…**: a base continua sendo a **Erosion 2 — Smooth
      straight pipe**; **Calculate** diz «Cannot calculate: The base analysis is a Smooth straight pipe: the riser needs
      a flexible pipe erosion analysis as its base.». **Cancel**.
- [ ok] Feche o programa SEM gravar.

O arquivo editado à mão (numa outra cópia):

```powershell
$t = [IO.File]::ReadAllText("$PWD\docs\manual\exemplos\projeto_exemplo.json")
$t = $t.Replace('"componente": "flexivel"', '"componente": "xyz"')
[IO.File]::WriteAllText("$PWD\arquivos\exemplo_ruim_261221.json", $t)
.\.venv\Scripts\python.exe -m gui.main 'arquivos\exemplo_ruim_261221.json'
```

- [ok ] Selecione a **Erosion 2**: a aba Model diz «The drawing cannot be made: Unknown component: xyz.» e a Charts, «The
      chart cannot be drawn: Unknown component: xyz.» (antes as duas diziam que não havia análise selecionada).
- [ok ] Selecione a **Route 1 — Production line**, **Recalculate**; na aba Model, **3D view**: o desenho aparece como antes
      (o 3D não mudou; a novidade é a régua que o confere).
- [ok ] Feche o programa SEM gravar.

⭐ **Bate?**ok

## D · Os manuais

```powershell
Copy-Item 'docs\manual\pt\MANUAL_USUARIO.docx' 'arquivos\MANUAL_USUARIO_pt_ed3.docx'
Copy-Item 'docs\manual\pt\MANUAL_TECNICO.docx' 'arquivos\MANUAL_TECNICO_pt_ed3.docx'
git --no-pager status -s
```

- [ok ] `arquivos\MANUAL_USUARIO_pt_ed3.docx`: **Edição 3 — 2026-12-21**; as Seções **16 Vazão de areia pela sonda**, **17
      Gestão de areia**, **18 Ensaio de material** e **19 Diagnóstico de falha de choke**, com as Figuras 26 a 33 e as
      Tabelas 4 e 5.
- [ok ] `arquivos\MANUAL_TECNICO_pt_ed3.docx`: **Edição 3 — 2026-12-21**; a **10.2** (a areia aceitável, com o balanço de
      volumes), a **12.7** (a sonda), a **13.2** (o diagnóstico) e a **14** (o ensaio); clique numa fórmula: abre no
      editor de equações.
- [ok ] **Help → User manual** e **Technical manual** (tela em inglês): os PDF em inglês, **Edition 2 — 2026-12-21** (50 e
      36 páginas).

⭐ **Bate?**

## F · As leituras para você confirmar (hoje W5, D-2026-12-21-1 a -5; o texto inteiro em `docs/DECISOES.md`)

As caixas (D-2026-12-21-1):
- [ok ] 1.1 O ponto é sempre o decimal, com expoente opcional; a vírgula só vale num Windows de vírgula decimal; nas
      tabelas, só o ponto. **Confirmo**?
- [ok ] 1.2 O número entra inteiro; a caixa mostra as casas do campo quando elas o dizem e todos os dígitos quando não.
      **Confirmo**?
- [ok ] 1.3 O que não é um número da faixa fica em vermelho com o motivo, e a conta dá erro em vez de usar o valor de
      antes. **Confirmo**?
- [ok ] 1.4 O OK não fecha com uma entrada recusada; o Cancel fecha sempre. **Confirmo**?
- [ok ] 1.5 A roda do mouse só muda a caixa que está com o foco. **Confirmo**?

A sonda e o ensaio (D-2026-12-21-2):
- [ok ] 2.1 Na sonda, a areia digitada na base não entra na conta: só se compara com a deduzida. **Confirmo**?
- [ok ] 2.2 O programa refaz a conta com a areia deduzida e mostra que a perda volta à medida; abaixo de 5 m/s, o aviso de
      não usar. **Confirmo**?
- [ok ] 2.3 O gráfico da sonda vai de 5 m/s ao dobro da velocidade da base, com todas as vazões na mesma proporção.
      **Confirmo**?
- [ ok] 2.4 No ensaio, as velocidades vão à conta em ordem crescente, e a tela mostra a dispersão e o n entre velocidades
      vizinhas. **Confirmo**?
- [ok ] 2.5 Nenhum critério de aceitação do ajuste foi inventado; só os três avisos. **Confirmo**?
- [ok ] 2.6 O K e o n ajustados não mudam a biblioteca nem entram sozinhos numa conta (ficou o débito
      `MATERIAL-ENSAIO-NA-CONTA`). **Confirmo**?

A gestão de areia (D-2026-12-21-3):
- [ok ] 3.1 A areia aceitável é a menor entre a da erosão e a da capacidade; sem capacidade, só a erosão, com aviso.
      **Confirmo**?
- [ok ] 3.2 O volume da capacidade é de areia assentada, saturada de água, convertido em areia SECA pelo balanço de volumes
      (1606.061 kg/m³ no exemplo, não 2000). **Confirmo**?
- [ok ] 3.3 Os valores iniciais: 0.5 mm, 25 anos, 2000 e 1000 kg/m³, capacidade não informada. **Confirmo**?
- [ok ] 3.4 Na fronteira entre duas classes vale a mais severa; acima de 70 m/s, «acima da última classe», sem extrapolar.
      **Confirmo**?
- [ok ] 3.5 Na redução, a velocidade da classe é a de jusante. **Confirmo**?
- [ok ] 3.6 A sonda não serve de base; na carcaça e na galeria de choke, um aviso manda usar a sobre-espessura do
      fabricante. **Confirmo**?
- [ ok] 3.7 O programa não calcula o risco: você dá o nível, e ele só aponta incoerências. **Confirmo**?
- [ok ] 3.8 O gráfico vai de 0.25× a 2× a velocidade da base. **Confirmo**?

O diagnóstico (D-2026-12-21-4):
- [ ok] 4.1 A ordem das causas: mais sintomas explicados, depois mais marcas certas, depois a ordem da tabela.
      **Confirmo**?
- [ok ] 4.2 A ordem não é uma probabilidade, e a tela o diz. **Confirmo**?
- [ok ] 4.3 Cada causa mostra o que não explica, o que ainda conferir e as origens; sem origem na tabela, a tela diz.
      **Confirmo**?
- [ok ] 4.4 Os textos são palavras do programa; a tabela só é citada. **Confirmo**?

As réguas e as bases (D-2026-12-21-5):
- [ok ] 5.1 A régua da imagem 3D abre uma janela de verdade por um instante, e sem OpenGL ela falha, não pula.
      **Confirmo**?
- [ ok] 5.2 No Windows as réguas medem os textos com a Segoe UI 9. **Confirmo**?
- [ ok] 5.3 A erosão que o programa não lê diz o motivo nas abas. **Confirmo**?
- [ ok] 5.4 A base que deixou de servir continua na janela, e a conta diz por quê; o programa não escolhe outra.
      **Confirmo**?ok

Uma pergunta (não trava nada): você tem a edição ANTERIOR da norma, de novembro de 2007? Com ela eu confirmo, ou
derrubo, a explicação do desvio da Tabela E-4 (BUGS.md §34), e esse débito pode fechar.
- Resposta:

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-21_debitos_RESULTADO.md` (uma cópia deste arquivo,
marcada, com a linha da suíte colada), faça o commit dela (`docs: record the owner's closed debts UI run`) e siga o
`scripts/push_gate.ps1` como no handoff (`docs/handoffs/HANDOFF_2026-12-21_debitos.md`), com o ensaio
(`PUSH_GATE_DRY`) primeiro: ele tem de terminar em `SUITE: PASS passed=779 failed=0 errors=0 skipped=2` e
`PUSH_GATE: ENSAIO - tudo verde`. ⚠️ Desta vez o commit da catraca do Windows nasce no SEU PC: se preferir o push pela
nuvem, mande também o arquivo `tests\baselines\gates\catraca.json`.
