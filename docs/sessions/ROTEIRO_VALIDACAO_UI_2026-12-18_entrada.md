# Roteiro de validação pela tela — 2026-12-18, a caixa «Input varied» no Windows (BUGS.md §9)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas
`tests/unit/test_janela_graficos.py::test_entrada_variada_preenchida_depois_de_mostrada_cabe` e
`::test_caixa_de_escolha_mede_como_o_qt_sem_a_dica_guardada`. O resultado vai a
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_entrada_RESULTADO.md` (o dono), DEPOIS de trazer os commits.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os 2 commits — PowerShell

O pacote `erosion-rate-2026-12-18-entrada.bundle` vem na mensagem da conversa, com o `sha256`. Salve-o em
`E:\Erosion Rate\arquivos\`. Ele traz 2 commits sobre `885fc56` (o topo do pacote da fase 2): `fix(gui): combo
boxes measure their own width from the current items` e `docs: record the Input varied fix on Windows`.

O seu `main` tem, por cima de `885fc56`, os seus commits da catraca do Windows e do RESULTADO da fase 2; por isso
os 2 commits entram por `cherry-pick` (eles não mexem nos arquivos dos seus commits).

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log --oneline -4
(Get-FileHash 'arquivos\erosion-rate-2026-12-18-entrada.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-18-entrada.bundle'
```

⛔ PARE se: o `status` lista algum arquivo (um arquivo solto em `docs\sessions\` deve ir para `arquivos\`); o
`885fc56` não aparece no `log`; o hash difere do da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-18-entrada.bundle' claude/project-thread-7t1pri
git cherry-pick 885fc56..FETCH_HEAD
git --no-pager log --oneline -3
git --no-pager log -2 --format='%ae %ce'
```

⛔ PARE se o `cherry-pick` parar com conflito (`git cherry-pick --abort` e me mande a saída).
- [ ] Os 2 commits no topo (`fix(gui): combo boxes measure…` embaixo, `docs: record the Input varied fix…` em
      cima); os e-mails são o noreply.

## 1 · A catraca e a suíte

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_entrada
```

- [ ] A catraca diz **`CATRACA: OK`** (sistema win32): nenhum arquivo vigiado mudou, a referência que você
      registrou na fase 2 vale.
- [ ] A última linha do vigia: **`SUITE: PASS passed=234 failed=0 errors=0 skipped=2`** com `quedas=0 limites=0
      orfaos_depois=0`.

⛔ PARE se a catraca não disser `OK`, se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 236.

```powershell
.\.venv\Scripts\python.exe -m gui.main
```

## C3 · A «Input varied» acompanha a lista

- [ ] Com o programa recém-aberto, em **English**, abra a aba **Charts** ANTES de calcular (a «Input varied» está
      vazia e estreita).
- [ ] **Tools → Erosion calculation…**: monte o mesmo caso do seu print (galeria de choke, entradas em black oil),
      **Calculate**, feche a janela.
- [ ] Na aba **Charts**, **Input varied** = **Gas–oil ratio [Sm³/Sm³]**: o texto aparece inteiro, com a seta logo
      depois. Abrindo a lista, escolha cada entrada: todas aparecem inteiras.
- [ ] **View → Language → Português** e **Español**: a caixa acompanha os nomes de cada língua, inteiros. Volte a
      **English**.

⭐ **Bate?**

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_entrada_RESULTADO.md`, faça o commit dele e
siga o `scripts/push_gate.ps1` como no handoff (`docs/handoffs/HANDOFF_2026-12-18_fase2.md`), com o ensaio
(`PUSH_GATE_DRY`) primeiro.
