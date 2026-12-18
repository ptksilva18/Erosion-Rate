# Roteiro de validação pela tela — 2026-12-18, os ajustes dos prints por cima do GitHub `809b103` (BUGS.md §8 e §9)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas
`tests/unit/test_janela_graficos.py` (`test_escolhas_nao_cortam_o_texto_em_nenhuma_lingua`,
`test_entrada_variada_preenchida_depois_de_mostrada_cabe`, `test_caixa_de_escolha_mede_como_o_qt_sem_a_dica_guardada`)
e `tests/unit/test_persistencia.py` (`test_janela_de_erosao_nao_nasce_esticada_numa_area_larga`). O resultado vai a
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_entrada_RESULTADO.md` (o dono), DEPOIS de trazer os commits.

Por que este roteiro: o `main` publicado (`809b103`) NÃO tem os dois ajustes que você marcou nos prints (a
largura das caixas de escolha e a proporção da janela de erosão). O seu fast-forward da fase 2 parou em `a18cf38`
— provavelmente o pacote antigo, de mesmo nome, ainda estava em `arquivos\`. O print da «Input varied» cortada é
exatamente o código antigo. Este pacote traz 5 commits por cima de `809b103`: os 4 dos ajustes e o docs
deste roteiro.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os 5 commits — PowerShell

O pacote tem um NOME NOVO, `erosion-rate-2026-12-18-ajustes.bundle`, e vem na mensagem da conversa com o
`sha256`. Salve-o em `E:\Erosion Rate\arquivos\`.

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager rev-parse --short HEAD
(Get-FileHash 'arquivos\erosion-rate-2026-12-18-ajustes.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-18-ajustes.bundle'
```

⛔ PARE se: o `status` lista algum arquivo (um arquivo solto em `docs\sessions\` deve ir para `arquivos\`); o HEAD
não é `809b103`; o hash difere do da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-18-ajustes.bundle' claude/project-thread-7t1pri
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -6
git --no-pager log -5 --format='%ae %ce'
Select-String -Path 'gui\widgets\accessible_window.py' -Pattern 'class CaixaEscolha'
```

⛔ PARE se o `merge --ff-only` recusar, ou se o `Select-String` não achar nada (o código novo não entrou).
- [ok ] Os 5 commits no topo, de baixo para cima: `fix(gui): combo boxes keep their longest item; erosion window
      keeps the print's proportion`, `docs: record the phase 2 screen adjustments`, `fix(gui): combo boxes measure
      their own width from the current items`, `docs: record the Input varied fix on Windows`, `docs: record the
      adjustments on top of the published main`;
      os e-mails são o noreply.
- [ok ] O `Select-String` mostra uma linha com `class CaixaEscolha(QComboBox):`.

## 1 · A catraca e a suíte

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_ajustes
```

- [ok ] A catraca diz **`CATRACA: OK`** (sistema win32): nenhum arquivo vigiado mudou, a referência que você
      registrou em `67ebfdd` vale.
- [ok ] A última linha do vigia: **`SUITE: PASS passed=234 failed=0 errors=0 skipped=2`** com `quedas=0 limites=0
      orfaos_depois=0`. (Copie essa linha no RESULTADO, por extenso.)

⛔ PARE se a catraca não disser `OK`, se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 236.

```powershell
.\.venv\Scripts\python.exe -m gui.main
```

## C1 · A janela de erosão não nasce esticada

- [ok ] **Tools → Erosion calculation…**: a janela nasce com cerca de 1459 × 1091 px por fora (~1,34 : 1), inteira
      num monitor, sem atravessar para o segundo.

⭐ **Bate?** (Se nascer larga, mande um print.)ok

## C2 · A caixa «Input varied» preenchida depois

- [ok ] Com o programa recém-aberto, em **English**, abra a aba **Charts** ANTES de calcular (a «Input varied» está
      vazia e estreita).
- [ok ] **Tools → Erosion calculation…**: monte o mesmo caso do seu print (galeria de choke, entradas em black oil),
      **Calculate**, feche a janela.
- [ok ] Na aba **Charts**, **Input varied** = **Gas–oil ratio [Sm³/Sm³]**: o texto aparece inteiro, com a seta logo
      depois. Escolha cada entrada da lista: todas aparecem inteiras.

⭐ **Bate?**ok

## C3 · As caixas nas três línguas

- [ok ] **View → Language → Português**: na aba **Gráficos**, **Gráfico** = «Sensibilidade a uma entrada» inteiro;
      **Saída** = «Perda de espessura relativa E_L,m [mm/ton]» inteiro; a «Entrada variada» inteira.
- [ ok] O mesmo em **Español**; volte a **English**. A coluna dos controles acompanha a língua e nada dela some à
      direita.

⭐ **Bate?**ok

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_entrada_RESULTADO.md`, faça o commit dele e
siga o `scripts/push_gate.ps1` como no handoff (`docs/handoffs/HANDOFF_2026-12-18_fase2.md`), com o ensaio
(`PUSH_GATE_DRY`) primeiro.
