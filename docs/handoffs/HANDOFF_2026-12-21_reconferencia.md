# Handoff — Erosion Rate · 2026-12-21 (a reconferência das decisões)

## Estado

- O GitHub está em `91e8122`. Doze commits LOCAIS por cima, no ramo `claude/project-thread-imq7j1`: os seis do pacote dos
  débitos (até o `5aeded9`), os quatro da reconferência (o RESULTADO do dono, o `fix`, os manuais e o `docs`, até o
  `fe5d9be`) e, depois deles, o RESULTADO da reconferência e a confirmação das leituras. ⛔ sem push.
- O dono confirmou as 27 leituras das D-2026-12-21-1 a -5 e pediu «dá uma verificada nas decisões, double check por
  favor»: 21 se sustentam, 6 ajustadas pela D-2026-12-21-6 (BUGS.md §35), as seis CONFIRMADAS (2026-12-21 22:36 UTC).
- No Linux: `SUITE: PASS passed=794`; a catraca OK (77 vigiados; a referência idêntica). No Windows do dono, no pacote da
  reconferência com a referência do win32 registrada: `SUITE: PASS passed=792 failed=0 errors=0 skipped=2` (o
  `status.json` mandado às 22:37 UTC). É a primeira prova de lá da régua da imagem 3D e da régua da fonte.
- O commit da catraca do win32 só existe no PC do dono, por cima do `fe5d9be`.
- Débitos abertos, 6: `CHOKE-GEOMETRIA` e `NORMA-APENDICE-C` (a fase CFD), `E3-DESVIO`, `E4-DESVIO`, `E5-DESVIO` (esperam
  uma fonte), `MATERIAL-ENSAIO-NA-CONTA` (a palavra do dono).

## O push — PowerShell, um bloco de cada vez

O pacote `erosion-rate-2026-12-21-confirmadas.bundle` (NOME NOVO, de `91e8122`) já traz o RESULTADO, igual byte a byte, e a
confirmação das leituras. O `rebase` põe o commit da catraca do Windows por cima deles; se o RESULTADO já estiver
commitado no PC, o git pula o repetido.

```powershell
Set-Location 'E:\Erosion Rate'
(Get-FileHash 'arquivos\erosion-rate-2026-12-21-confirmadas.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-21-confirmadas.bundle'
git --no-pager log --oneline -4
```

⛔ PARE se o hash difere do da mensagem, se o `verify` recusar, ou se o `fe5d9be docs: record the second check of the
decisions` não aparecer nas 4 linhas.

```powershell
git stash push --include-untracked -m "antes das confirmadas"
git fetch 'arquivos\erosion-rate-2026-12-21-confirmadas.bundle' claude/project-thread-imq7j1
git rebase FETCH_HEAD
git --no-pager status -s
git --no-pager log --oneline -4
```

⛔ PARE se o `rebase` falar em `CONFLICT` (então `git rebase --abort` e mande a saída) ou se o `status` listar algo. O
esperado no `log`, de cima para baixo: o commit da catraca do Windows, `docs: record the confirmed second check
readings`, `docs: record the owner's second check UI run`, `fe5d9be`.

```powershell
$env:PUSH_GATE_DRY = "1"
& .\scripts\push_gate.ps1
Remove-Item Env:PUSH_GATE_DRY
```

⛔ PARE se o ensaio não terminar em `SUITE: PASS passed=792 failed=0 errors=0 skipped=2` e `PUSH_GATE: ENSAIO - tudo
verde`.

```powershell
& .\scripts\push_gate.ps1
git --no-pager ls-remote origin refs/heads/main
git --no-pager rev-parse HEAD
```

O veredito: o `ls-remote` = o `rev-parse HEAD`. Depois dele, o ramo `salva-antes-da-reconferencia` e o `git stash list`
podem ir embora.

## Próximo

1. Conferir o GitHub por fetch depois do push. Se o dono pedir o push pela nuvem, ele manda o `catraca.json` dele (a
   referência do win32 só nasce no Windows), que entra num commit próprio por cima deste ramo.
2. `E4-DESVIO`: com a edição de novembro de 2007 da norma em `arquivos/fontes/`, refazer
   `arquivos/261221_apendice_e_edicao_anterior.py` com os coeficientes LIDOS (os de agora são de memória).
3. `MATERIAL-ENSAIO-NA-CONTA`: escopo novo, pede a palavra do dono. ⚠️ Se entrar, o ângulo do ensaio passa a importar: um K
   de 90° num dúctil é 40 % baixo (BUGS.md §35 c).
4. A F0 do CFD: SÓ quando o dono a iniciar («próximo passo, o CFD, mas quando eu inciar, ok?»).
5. Refazer as figuras, o Word e o PDF: `docs/handoffs/HANDOFF_2026-12-19_manuais.md`, sempre nas duas línguas. As
   capturas da janela principal mudam a cada corrida só pela hora do Messages: `git checkout` nelas.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §29 a §35,
`docs/MAPA_DEBITOS.md`.
