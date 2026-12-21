# Handoff — Erosion Rate · 2026-12-21 (a reconferência das decisões)

## Estado

- O GitHub está em `91e8122`. Dez commits LOCAIS por cima, no ramo `claude/project-thread-imq7j1`: os seis do pacote dos
  débitos (até o `5aeded9`) e os quatro da reconferência (o RESULTADO do dono, o `fix`, os manuais e o `docs`). ⛔ sem
  push.
- O dono confirmou as 27 leituras das D-2026-12-21-1 a -5 e pediu «dá uma verificada nas decisões, double check por
  favor»: 21 se sustentam, 6 ajustadas pela D-2026-12-21-6 (BUGS.md §35), W5 a confirmar.
- No Linux: `SUITE: PASS passed=794`; a catraca OK (77 vigiados; a referência idêntica). No Windows esperam-se 792
  passed + 2 skipped, DEPOIS de registrar a referência do win32.
- ⚠️ A linha da suíte do Windows com o pacote dos débitos nunca chegou (o RESULTADO trouxe `COLE_AQUI`): a régua da
  imagem 3D e a da fonte ainda não têm prova de lá.
- O dono recebe `erosion-rate-2026-12-21-reconferencia.bundle` (NOME NOVO, de `91e8122`), que substitui o dos débitos, com
  o roteiro `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-21_reconferencia.md`. O commit da catraca do Windows que ele tem
  em cima do `5aeded9` fica no ramo `salva-antes-da-reconferencia` e refaz-se.
- Débitos abertos, 6: `CHOKE-GEOMETRIA` e `NORMA-APENDICE-C` (a fase CFD), `E3-DESVIO`, `E4-DESVIO`, `E5-DESVIO` (esperam
  uma fonte), `MATERIAL-ENSAIO-NA-CONTA` (a palavra do dono).

## Depois do RESULTADO do dono — PowerShell, um bloco de cada vez

Depois do RESULTADO marcado e commitado (`docs: record the owner's second check UI run`):

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log --oneline -13
$env:PUSH_GATE_DRY = "1"
& .\scripts\push_gate.ps1
Remove-Item Env:PUSH_GATE_DRY
```

⛔ PARE se o `status` listar algo, ou se o ensaio não terminar em `SUITE: PASS passed=792 failed=0 errors=0
skipped=2` e `PUSH_GATE: ENSAIO - tudo verde`.

```powershell
& .\scripts\push_gate.ps1
git --no-pager ls-remote origin refs/heads/main
git --no-pager rev-parse HEAD
```

O veredito: o `ls-remote` = o `rev-parse HEAD`. Depois dele, `git branch -D salva-antes-da-reconferencia` e
`git stash drop` (se o `stash` guardou algo que não falta).

## Próximo

1. Conferir o GitHub por fetch depois do push; marcar CONFIRMADAS na letra as 6 leituras da D-2026-12-21-6.
2. Se a régua da imagem 3D cair no Windows: ler o `log.txt` do dono antes de mexer. ⛔ afrouxar a régua sem a medição de
   lá.
3. `E4-DESVIO`: com a edição de novembro de 2007 da norma em `arquivos/fontes/`, refazer
   `arquivos/261221_apendice_e_edicao_anterior.py` com os coeficientes LIDOS (os de agora são de memória).
4. `MATERIAL-ENSAIO-NA-CONTA`: escopo novo, pede a palavra do dono. ⚠️ Se entrar, o ângulo do ensaio passa a importar: um K
   de 90° num dúctil é 40 % baixo (BUGS.md §35 c).
5. A F0 do CFD: SÓ quando o dono a iniciar («próximo passo, o CFD, mas quando eu inciar, ok?»).
6. Refazer as figuras, o Word e o PDF: `docs/handoffs/HANDOFF_2026-12-19_manuais.md`, sempre nas duas línguas. As
   capturas da janela principal mudam a cada corrida só pela hora do Messages: `git checkout` nelas.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §29 a §35,
`docs/MAPA_DEBITOS.md`.
