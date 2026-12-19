# Handoff — Erosion Rate · 2026-12-19 (a fase 5: o RESULTADO e o push)

## Estado

- O GitHub está em `51c69b5`. No PC do dono, sem push: a fase 5 (`3e35438`, `ba2c349`, `2410bbe`, `c9c16aa`,
  `5729aa5`), o registro win32 dele e o commit do RESULTADO dele. O ensaio do `push_gate.ps1` RECUSOU: 467 passam, 1
  cai (`test_rota_em_3d_pela_janela`, a linha 103, a altura da aba Model; BUGS.md §19) — o roteiro, minutos antes,
  tinha dado 468.
- Três commits LOCAIS sobre `5729aa5`, no ramo `claude/project-thread-67cxmg`: `96bf41d` `docs` (o RESULTADO do dono,
  byte a byte, sha256 3ccc8826…09f5), `29f4182` `test(gui)` (a régua confere a dica da pilha, não a altura assentada)
  e o `docs` desta etapa (BUGS.md §19; as D-2026-12-19-4 e -5 CONFIRMADAS). ⛔ sem push.
- O dono recebe `erosion-rate-2026-12-19-fase5-push.bundle` (NOME NOVO). O pacote começa no `5729aa5`: os blocos
  abaixo guardam os dois commits dele num ramo, voltam ao `5729aa5`, trazem os três e registram o win32 de novo.

## Os blocos do dono — PowerShell, um de cada vez

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log --oneline -3
git merge-base --is-ancestor 5729aa5 HEAD; $LASTEXITCODE
(Get-FileHash 'arquivos\erosion-rate-2026-12-19-fase5-push.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-19-fase5-push.bundle'
```

⛔ PARE se: o `$LASTEXITCODE` não é `0`; o `log` mostra por cima do `5729aa5` outra coisa que não o
`test(gates): register the Windows ratchet reference for phase 5` e o `docs: record the owner's phase 5 UI run`
dele; o `status` lista algo fora de `arquivos\`; o hash difere do da mensagem; o `verify` não diz «is okay».

```powershell
git branch salva-fase5-2026-12-19
git stash push --include-untracked -m 'fase 5 no PC antes do pacote do push'
git reset --hard 5729aa5
git fetch 'arquivos\erosion-rate-2026-12-19-fase5-push.bundle' claude/project-thread-67cxmg
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -4
Select-String -Path 'tests\unit\test_vista3d.py' -Pattern 'vista.pilha.minimumSizeHint'
```

⛔ PARE se o `merge --ff-only` recusar ou se o `Select-String` não achar nada. (O ramo e o stash ficam como cópia de
segurança; ⛔ NÃO faça `stash pop`: o RESULTADO já vem no pacote.)

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
.\.venv\Scripts\python.exe scripts\catraca.py registrar --plataforma
.\.venv\Scripts\python.exe scripts\catraca.py verificar
git add tests/baselines/gates/catraca.json
git add tests/baselines/gates/catraca_referencia_win32.txt
git commit -m "test(gates): register the Windows ratchet reference for phase 5"
git --no-pager status -s
```

⛔ PARE se o 1.º `verificar` não disser `PLATAFORMA PENDENTE`, se o último não disser `CATRACA: OK` ou se o `status`
listar algo.

```powershell
$env:PUSH_GATE_DRY = "1"
& .\scripts\push_gate.ps1
Remove-Item Env:PUSH_GATE_DRY
```

⛔ PARE se não terminar em `SUITE: PASS passed=468 failed=0 errors=0 skipped=2` e `PUSH_GATE: ENSAIO - tudo verde`.

```powershell
& .\scripts\push_gate.ps1
git --no-pager ls-remote origin refs/heads/main
git --no-pager rev-parse HEAD
```

O veredito: o `ls-remote` = o `rev-parse HEAD`.

## Próximo

1. Conferir o GitHub por fetch depois do push do dono.
2. Ainda sem resposta do dono: a linha anular leva areia? O que mais ele quer no Properties? As colunas do CSV de
   pontos do programa dele? A cópia licenciada da especificação do duto flexível (`FLEX-ESPECIFICACAO`)?
3. Os débitos abertos do plano: `GRAF-PARAMETROS-PROJETO`, `DES-ZOOM-REDIMENSIONAR`.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §17 a §19,
`docs/MAPA_DEBITOS.md`.
