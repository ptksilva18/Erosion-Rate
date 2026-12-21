# Roteiro de validação pela tela — 2026-12-21, a reconferência das decisões (D-2026-12-21-6)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_sonda_inversa.py`,
`test_gestao_areia.py`, `test_choke_diagnostico.py`, `test_ensaio_ajuste.py` e `test_janela_analises.py`; os valores
esperados foram lidos da janela principal com o projeto de exemplo
(`arquivos/261221_leituras_roteiro_reconferencia.txt`, na nuvem). O resultado vai a
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-21_reconferencia_RESULTADO.md` (o dono), DEPOIS de trazer os commits: uma
CÓPIA deste arquivo, marcada.

O que entrou: das 27 leituras que você confirmou, 21 se sustentam e 6 foram ajustadas. Nenhuma conta estava errada, e
nenhum número calculado mudou (a referência da catraca é a mesma): entram avisos, notas nas janelas e nomes certos.
Nenhuma biblioteca nova. Este roteiro é curto e NÃO repete os passos do roteiro dos débitos, que você já marcou.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os commits — PowerShell

O pacote tem um NOME NOVO, `erosion-rate-2026-12-21-reconferencia.bundle`, e vem na mensagem da conversa com o `sha256`.
Salve SÓ ele em `E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\` nem em `docs\manual\`).

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager branch --show-current
git --no-pager log --oneline -4
(Get-FileHash 'arquivos\erosion-rate-2026-12-21-reconferencia.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-21-reconferencia.bundle'
```

⛔ PARE se: o ramo não é `main`; o `5aeded9 docs: record the eight closed debts` não aparece nas 4 linhas; o hash difere
do da mensagem; o `verify` não diz «is okay». O `status` pode listar o seu RESULTADO: ele já vem no pacote, igual byte a
byte.

O seu commit da catraca do Windows (e o do RESULTADO, se você o fez) fica guardado num ramo, e o `main` volta ao
`5aeded9` para receber o pacote. Nada se perde:

```powershell
git branch salva-antes-da-reconferencia
git stash push --include-untracked -m "antes da reconferencia"
git fetch 'arquivos\erosion-rate-2026-12-21-reconferencia.bundle' claude/project-thread-imq7j1
git reset --hard 5aeded9
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -5
git --no-pager log -4 --format='%ae %ce'
Select-String -Path 'core\dnv\sonda_inversa.py' -Pattern '^def _aviso_f_conservador'
Select-String -Path 'core\dnv\gestao_areia.py' -Pattern '^def _aviso_carcaca'
```

⛔ PARE se o `merge --ff-only` recusar ou se um dos `Select-String` não achar nada. «No local changes to save» no
`stash` é normal.
- [ ok] Os 4 commits em cima do `5aeded9`, de baixo para cima: `docs: record the owner's closed debts UI run`, `fix: warn
      where the new analyses lean to the unsafe side`, `docs(manual): state the safe side of the new analyses`, `docs:
      record the second check of the decisions`; os e-mails são o noreply.

## 1 · A catraca e a suíte

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

- [ok ] **`CATRACA: PLATAFORMA PENDENTE`** (sistema win32). É o esperado: quatro módulos de `core/` mudaram, e a referência
      do Windows se registra no Windows.

⛔ PARE se disser `DERIVA`, `VERSÃO` ou qualquer outra coisa que não `PLATAFORMA PENDENTE` ou `OK`.

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py registrar --plataforma
.\.venv\Scripts\python.exe scripts\catraca.py verificar
git add tests/baselines/gates/catraca.json
git add tests/baselines/gates/catraca_referencia_win32.txt
git commit -m "test(gates): register the Windows ratchet reference for the four analyses"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_reconferencia
Get-Content 'arquivos\vigia\roteiro_reconferencia\status.json' -TotalCount 3
```

- [ok ] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 77 vigiados`** e depois **`CATRACA: OK`**.
- [ok ] A linha esperada: **`SUITE: PASS passed=792 failed=0 errors=0 skipped=2`**. Ela vale também pela do roteiro dos
      débitos, que ficou em branco. Cole aqui a linha que saiu, por extenso (é a 2.ª linha do `status.json`):
      - vigia: `COLE_AQUI`

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 794: mande o arquivo
`arquivos\vigia\roteiro_reconferencia\log.txt`.

```powershell
Copy-Item 'docs\manual\exemplos\projeto_exemplo.json' 'arquivos\exemplo_reconferencia_261221.json'
.\.venv\Scripts\python.exe -m gui.main 'arquivos\exemplo_reconferencia_261221.json'
```

Deixe a tela em **English** e **View → Decimal places** em **3**.

## A · A areia pela sonda com F(α) = 1 na base

- [ ok] **Erosion 3 — Intrusive erosion probe**, **Edit inputs…**, marque **F(α) = 1 (conservative)**, **OK**. Depois **Sand
      rate from probe 1**, **Edit inputs…**, **Calculate**: a areia deduzida é **0.831** ton/year, «1 warning(s) — see the
      Messages panel.», e no Messages: «The base analysis uses F(α) = 1, conservative for the erosion but not for the
      deduced sand, which comes out as 0.831 ton/year. With the F(α) of the curve, 0.962, the same measured loss gives
      0.863 ton/year. Clear F(α) = 1 in the base analysis.». **OK**.
- [ok ] Desmarque a caixa na Erosion 3, **OK**, e calcule a sonda de novo: **0.863** ton/year e «No warnings.». A nota da
      janela agora diz também «The calculation assumes sand evenly distributed over the section: …». **OK**.

## B · A gestão de areia

- [ok ] **Tools → New sand management analysis…**, a base **Erosion 2 — Flexible pipe (interlock carcass)**, sem mudar mais
      nada, **Calculate**: **4.838** ton/year e «3 warning(s) — see the Messages panel.»; um deles, «The erosion allowance
      of 0.500 mm exceeds the tolerable erosion of the carcass, 0.100 mm from the strip thickness of the base analysis: the
      acceptable sand comes out too high. Use the tolerable one, unless the manufacturer gives another.».
- [ok ] Troque a **Erosion allowance** para `0.1` e **Calculate**: **0.968** ton/year e «2 warning(s)»; o da carcaça some.
- [ok ] Na mesma janela, a nota debaixo da **Remaining life**: «Use the allowance that is still left today, …»; e, com a
      **Capacity** em **Volume per year**, a nota termina em «… enter only the share of the capacity that belongs to this
      line.». **Cancel**.
- [ok ] **Sand management 1**, **Recalculate**, **Results**, **Acceptable sand**: a última linha é **Erosion potential of
      the class, order of magnitude (class 1 = 1) [-]**, **100.000**; os outros números são os de antes (**6.424** e
      **8.336** ton/year).

## C · O ensaio e o diagnóstico de choke

- [ok ] **Material test 1**, **Edit inputs…**: a nota diz «For a ductile material, the loss at 90° is good for n, but it
      gives a K 40 % lower than the right one.». **Cancel**.
- [ ok] **Choke diagnosis 1**, **Edit inputs…**, marque também **The choke does not close**, **Calculate**: 7 causas; a
      primeira é **Collapse of the cage or of the nozzle** («explains 3 of 3 symptoms»), e a última, **Sand damage to the
      balance seal or to the moving seal surfaces** («explains 1 of 3 symptoms»). **OK**.
- [ok ] **Results**, a variável **Foreign object stuck in the cage, blocking the sleeve or the plug**: as origens típicas são
      **cage holes too small** e **poorly done well clean-up**.
- [ok ] **View → Language → Português** e depois **Español**: nenhum texto cortado nas janelas da gestão de areia e do
      ensaio. Volte para **English** e feche o programa SEM gravar.

⭐ **Bate?** Mande um print da janela da gestão com a carcaça e o aviso no Messages.

## D · Os manuais

- [ ok] **Help → User manual**: o PDF em inglês, 51 páginas; a Seção 17 com os três avisos por componente (a carcaça, a
      galeria de choke e a face da solda), e a Figura 28 depois do texto que a explica.
- [ok ] Com a tela em **Português**, **Ajuda → Manual técnico**: a 12.7 termina no lado seguro da inversa, e a 14 diz o que a
      perda a 90° faz com o K.

⭐ **Bate?**ok

## F · As seis leituras ajustadas, para você confirmar (hoje W5, D-2026-12-21-6; o texto inteiro em `docs/DECISOES.md`)

- [ ok] 6.1 A sonda segue o F(α) da base; com F(α) = 1, um aviso dá a areia da curva e manda desmarcar (o programa não troca
      sozinho). **Confirmo**?
- [ok ] 6.2 O ensaio usa uma perda por velocidade, a do ângulo em que F(α) = 1; a janela diz que, num dúctil a 90°, o n
      serve e o K sai 40 % mais baixo. **Confirmo**?
- [ok ] 6.3 A sobre-espessura e a vida são as que restam hoje, e a capacidade é só a parte desta linha. **Confirmo**?
- [ok ] 6.4 O potencial da classe é uma ordem de grandeza, e a tela o diz; ele não entra em conta nenhuma. **Confirmo**?
- [ok ] 6.5 Na carcaça, a sobre-espessura compara-se com a erosão tolerável da base (a espessura da fita × a fração dela);
      na face da solda, um aviso de que em geral ela não limita; na galeria de choke, o valor do fabricante.
      **Confirmo**?
- [ ok] 6.6 Os nomes das causas ganham o bocal e a vedação de equilíbrio, e o objeto preso ganha a origem da limpeza
      malfeita do poço. **Confirmo**?

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-21_reconferencia_RESULTADO.md` (uma cópia deste
arquivo, marcada, com a linha da suíte colada), faça o commit dele (`docs: record the owner's second check UI run`) e
siga o `scripts/push_gate.ps1` como no handoff (`docs/handoffs/HANDOFF_2026-12-21_reconferencia.md`), com o ensaio
(`PUSH_GATE_DRY`) primeiro: ele tem de terminar em `SUITE: PASS passed=792 failed=0 errors=0 skipped=2` e
`PUSH_GATE: ENSAIO - tudo verde`. ⚠️ O commit da catraca do Windows nasce no SEU PC: se preferir o push pela nuvem, mande
também o arquivo `tests\baselines\gates\catraca.json`.
