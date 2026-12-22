# Handoff — Erosion Rate · 2026-12-22 (a verificação das dez respostas)

## Estado

- O GitHub está em `c99ff5f`. Nove commits LOCAIS por cima, no ramo `claude/project-thread-imq7j1`: os quatro do material do
  usuário e da edição de 2007 (até `e5032ca`) e os cinco desta sessão. ⛔ sem push.
- No Linux: `SUITE: PASS passed=929`; a catraca OK (79 vigiados; a referência idêntica). No Windows esperam-se 927 passed
  + 2 skipped, depois de registrar a referência do win32.
- Débitos abertos, 2: `CHOKE-GEOMETRIA` e `NORMA-APENDICE-C`, os dois da fase CFD.
- As dez leituras das D-2026-12-21-7 e -8 estão CONFIRMADAS e verificadas; as 5 da D-2026-12-22-1 estão W5, na Parte F do
  roteiro `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_verificacao.md`.
- O pacote é `erosion-rate-2026-12-22-verificacao.bundle`, de `c99ff5f`; ele substitui o do material. No PC do dono o `main`
  tem o registro da catraca do Windows por cima do pacote anterior: a parte 0 do roteiro o guarda num ramo e o refaz.

## O push — PowerShell, um bloco de cada vez, DEPOIS do RESULTADO

```powershell
Set-Location 'E:\Erosion Rate'
git add docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_verificacao_RESULTADO.md
git commit -m "docs: record the owner's basis warnings UI run"
git --no-pager status -s
$env:PUSH_GATE_DRY = "1"
& .\scripts\push_gate.ps1
Remove-Item Env:PUSH_GATE_DRY
```

⛔ PARE se o `status` listar algo, ou se o ensaio não terminar em `SUITE: PASS passed=927 failed=0 errors=0 skipped=2` e
`PUSH_GATE: ENSAIO - tudo verde`.

```powershell
& .\scripts\push_gate.ps1
git --no-pager ls-remote origin refs/heads/main
git --no-pager rev-parse HEAD
```

O veredito: o `ls-remote` = o `rev-parse HEAD`.

## Próximo

1. Com o RESULTADO: marcar as 5 leituras da D-2026-12-22-1 como CONFIRMADAS (ou ajustar) num commit de docs, e conferir o
   GitHub por fetch depois do push.
2. A F0 do CFD: SÓ quando o dono a iniciar («próximo passo, o CFD, mas quando eu inciar, ok?»). O `CHOKE-GEOMETRIA` e o
   `NORMA-APENDICE-C` fecham nela.
3. Refazer as figuras, o Word e o PDF: `docs/handoffs/HANDOFF_2026-12-19_manuais.md`, sempre nas duas línguas e com a tela
   do `xvfb` em 1920 × 1080. As capturas da janela principal mudam a cada corrida só pela hora do Messages: `git checkout`
   nelas.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §36 a §38,
`docs/MAPA_DEBITOS.md`.
