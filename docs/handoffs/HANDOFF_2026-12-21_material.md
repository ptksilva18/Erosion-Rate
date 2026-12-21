# Handoff — Erosion Rate · 2026-12-21 (a edição de 2007 e o material do usuário)

## Estado

- O GitHub está em `c99ff5f` (o push do dono de 2026-12-21 22:42 UTC). Quatro commits LOCAIS por cima, no ramo
  `claude/project-thread-imq7j1`: a régua da edição de 2007, o material do usuário, os manuais e o `docs`. ⛔ sem push.
- No Linux: `SUITE: PASS passed=897`; a catraca OK (78 vigiados; a referência idêntica). No Windows esperam-se 895 passed
  + 2 skipped, depois de registrar a referência do win32.
- Débitos abertos, 2: `CHOKE-GEOMETRIA` e `NORMA-APENDICE-C`, os dois da fase CFD.
- As 10 leituras (D-2026-12-21-7, seis; D-2026-12-21-8, quatro) estão W5, na Parte F do roteiro
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-21_material.md`.
- O pacote é `erosion-rate-2026-12-21-material.bundle`, de `c99ff5f`; a parte 0 do roteiro o traz para o PC.

## O push — PowerShell, um bloco de cada vez, DEPOIS do RESULTADO

```powershell
Set-Location 'E:\Erosion Rate'
git add docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-21_material_RESULTADO.md
git commit -m "docs: record the owner's user material UI run"
git --no-pager status -s
$env:PUSH_GATE_DRY = "1"
& .\scripts\push_gate.ps1
Remove-Item Env:PUSH_GATE_DRY
```

⛔ PARE se o `status` listar algo, ou se o ensaio não terminar em `SUITE: PASS passed=895 failed=0 errors=0 skipped=2` e
`PUSH_GATE: ENSAIO - tudo verde`.

```powershell
& .\scripts\push_gate.ps1
git --no-pager ls-remote origin refs/heads/main
git --no-pager rev-parse HEAD
```

O veredito: o `ls-remote` = o `rev-parse HEAD`.

## Próximo

1. Com o RESULTADO: marcar as leituras das D-2026-12-21-7 e -8 como CONFIRMADAS (ou ajustar) num commit de docs, e
   conferir o GitHub por fetch depois do push.
2. A F0 do CFD: SÓ quando o dono a iniciar («próximo passo, o CFD, mas quando eu inciar, ok?»). O `CHOKE-GEOMETRIA` e o
   `NORMA-APENDICE-C` fecham nela.
3. As fontes no contêiner novo: os dois PDFs da norma (a edição de hoje e a de 2007) copiam-se dos arquivos do projeto para
   `arquivos/fontes/`; nenhuma régua os lê.
4. Refazer as figuras, o Word e o PDF: `docs/handoffs/HANDOFF_2026-12-19_manuais.md`, sempre nas duas línguas e com a tela
   do `xvfb` em 1920 × 1080 (noutra, as janelas saem de outro tamanho). As capturas da janela principal mudam a cada
   corrida só pela hora do Messages: `git checkout` nelas.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §36 e §37,
`docs/MAPA_DEBITOS.md`.
