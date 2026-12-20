# Roteiro de validação — 2026-12-20, a régua do PDF exportado no Windows (BUGS.md §26) e o push

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Nada muda na tela: o conserto é só da régua
`tests/unit/test_exportar_desenho.py::test_pdf_com_texto_legivel`, que no Windows media um processo sem fonte. Por
isso este roteiro não tem parte de tela: a prova é a suíte e o ensaio do `scripts/push_gate.ps1`, e o resultado vai
na conversa (as linhas pedidas abaixo, por extenso), sem arquivo RESULTADO.

O pacote traz, em cima do `c7a57ce` que você já aplicou:
1. `docs: record the owner's manuals UI run` — o seu RESULTADO do roteiro dos manuais, byte a byte (sha256
   `03cfd018349ec0f2cf9b974932dd530a5a4681c19b92f9098c0055eb6d21f41b`).
2. `test(gui): measure the exported PDF on the native platform when the test process has no font` — a régua.
3. `docs: record the Windows font finding and the manuals organization decision` — BUGS.md §26, as 8 leituras das
   D-2026-12-19-10 e -11 CONFIRMADAS (as suas marcas), a D-2026-12-20-1 (o estilo ISO nos manuais, na etapa 2), os
   débitos `MANUAIS-ORGANIZACAO` e `REGUA-FONTE-WINDOWS`, a sessão, o handoff e este roteiro.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os 3 commits — PowerShell

O pacote tem um NOME NOVO, `erosion-rate-2026-12-20-fonte-windows.bundle`, e vem na mensagem da conversa com o
`sha256`. Salve SÓ ele em `E:\Erosion Rate\arquivos\`.

O seu RESULTADO ainda está solto em `docs\sessions\` e o pacote traz o mesmo arquivo: tire o solto de lá ANTES (um
arquivo solto no caminho de um arquivo do pacote trava o fast-forward). Ele vai para `arquivos\`, que o git ignora.

```powershell
Set-Location 'E:\Erosion Rate'
Move-Item 'docs\sessions\ROTEIRO_VALIDACAO_UI_2026-12-19_manuais-word_RESULTADO.md' 'arquivos\RESULTADO_manuais-word_solto.md'
git --no-pager status -s
git --no-pager log --oneline -1
(Get-FileHash 'arquivos\erosion-rate-2026-12-20-fonte-windows.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-20-fonte-windows.bundle'
```

⛔ PARE se: o `status` lista algum arquivo; o HEAD não é `c7a57ce docs: record the Word and PDF manuals decision`; o
hash difere do da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-20-fonte-windows.bundle' claude/project-thread-ty0dco
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -4
git --no-pager log -3 --format='%ae %ce'
(Get-FileHash 'docs\sessions\ROTEIRO_VALIDACAO_UI_2026-12-19_manuais-word_RESULTADO.md' -Algorithm SHA256).Hash.ToLower()
(Get-FileHash 'arquivos\RESULTADO_manuais-word_solto.md' -Algorithm SHA256).Hash.ToLower()
Select-String -Path 'tests\unit\test_exportar_desenho.py' -Pattern '^def exportar_pdf_nativo'
```

⛔ PARE se o `merge --ff-only` recusar, se os dois hashes do RESULTADO não forem iguais a `03cfd018…f41b` ou se o
`Select-String` não achar nada.

## 1 · A catraca, a suíte e o push

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

⛔ PARE se não disser `CATRACA: OK` (70 vigiados, 0 mudados).

```powershell
.\.venv\Scripts\python.exe scripts\roda_suite.py nos --saida arquivos\vigia\fonte_windows -- tests\unit\test_exportar_desenho.py -n 0 -s -k pdf
Select-String -Path 'arquivos\vigia\fonte_windows\log.txt' -Pattern 'plataforma|pt$'
```

A régua, sozinha e sem paralelo (`-n 0`, para o `-s` mostrar o que ela imprime), diz o caminho que tomou. Espera-se
`SUITE: PASS passed=2` e, no `Select-String`, para a curva e para a rota: `plataforma windows` e
`escala 0.75, fontes [12.0] → 9.0 pt`.

⛔ PARE se não passar: mande a saída inteira.

```powershell
$env:PUSH_GATE_DRY = "1"
& .\scripts\push_gate.ps1
Remove-Item Env:PUSH_GATE_DRY
```

⛔ PARE se o ensaio não terminar em `SUITE: PASS passed=557 failed=0 errors=0 skipped=2` e
`PUSH_GATE: ENSAIO - tudo verde`.

```powershell
& .\scripts\push_gate.ps1
git --no-pager ls-remote origin refs/heads/main
git --no-pager rev-parse HEAD
```

O veredito: o `ls-remote` = o `rev-parse HEAD`.

## Para mandar na conversa

1. A linha `SUITE:` do ensaio do push e a do push.
2. As linhas `plataforma …` e `… pt` da régua sozinha.
3. A última linha da corrida do roteiro anterior (BUGS.md §26 a confere):
   `Get-Content 'arquivos\vigia\roteiro_manuais\log.txt' -Tail 1`
