# Handoff — Erosion Rate · 2026-12-19 (a abertura mínima de choke nas abas Model e Charts)

## Estado

- **ATUALIZAÇÃO 2026-12-19 20:14 UTC**: o dono publicou tudo — GitHub `main` = `2a2ab46` (conferido por fetch): os
  quatro commits do pacote (`0fb3938`, `613b685`, `dbf7082`, `e0bb172`), o win32 dele (`bbded11`, 70 vigiados) e o
  RESULTADO todo OK (`2a2ab46`, sha256 ca8e92ce…7d57; 33 marcas, Windows 526 + 2 pulados). As 8 leituras da
  D-2026-12-19-9 CONFIRMADAS. O próximo trabalho parte do `main` publicado. O que segue abaixo é o estado da entrega,
  antes do push.

- O GitHub está em `ddbb6f8` (as camadas, publicadas pelo dono). Quatro commits LOCAIS por cima, no ramo
  `claude/project-thread-uedtys`: `0fb3938` `docs` (as confirmações das camadas, que o dono não tinha aplicado),
  `613b685` `feat(choke)` (o domínio: os degraus e a curva da Figura 4-8, o corte esquemático, a cena 3D e
  `malha3d.setor_anular`; os textos), `dbf7082` `fix(gui)` (o ramo do choke e o do tipo sem desenho em
  `_mostrar_vistas`; a Model e a Charts) e o `docs` desta sessão (D-2026-12-19-9, BUGS.md §24). ⛔ sem push.
- No Linux: `SUITE: PASS passed=528`; a catraca OK (70 vigiados; PROVA registrada, a referência IDÊNTICA). No
  Windows: a catraca `PLATAFORMA PENDENTE` até o registro do dono; depois 526 passam + 2 pulados.
- O dono recebe `erosion-rate-2026-12-19-choke.bundle` (NOME NOVO, de `ddbb6f8`) com o roteiro
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_choke.md` dentro. O PC dele deve estar limpo no `ddbb6f8` (ou no
  `0fb3938`, se ele aplicou o pacote das confirmações: o fast-forward passa igual).
- As 8 leituras W5 da D-2026-12-19-9 esperam a Parte F do roteiro.

## Depois do RESULTADO do dono — PowerShell, um bloco de cada vez

O roteiro, §0 e §1, traz os commits e registra o win32 (o commit `test(gates): register the Windows ratchet
reference for the choke opening views`). Depois do RESULTADO marcado e commitado (`docs: record the owner's choke
opening UI run`):

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log --oneline -7
$env:PUSH_GATE_DRY = "1"
& .\scripts\push_gate.ps1
Remove-Item Env:PUSH_GATE_DRY
```

⛔ PARE se o `status` listar algo, ou se o ensaio não terminar em `SUITE: PASS passed=526 failed=0 errors=0
skipped=2` e `PUSH_GATE: ENSAIO - tudo verde`.

```powershell
& .\scripts\push_gate.ps1
git --no-pager ls-remote origin refs/heads/main
git --no-pager rev-parse HEAD
```

O veredito: o `ls-remote` = o `rev-parse HEAD`.

## Próximo

1. Conferir o GitHub por fetch depois do push do dono; as 8 leituras W5 da D-2026-12-19-9 voltam no RESULTADO
   (marcar CONFIRMADAS na letra, no próximo commit de docs, a partir do `main` publicado).
2. Os débitos abertos: `python scripts/censo_debitos.py` (12: C:2 D:1 E:3 F:6) e `docs/MAPA_DEBITOS.md`; os dois
   novos são `CHOKE-GEOMETRIA` (as dimensões do choke, com o CFD) e `DES-EROSAO-ENTRADA-INVALIDA`.
3. A ordem do dono depois disto: os manuais do usuário e técnico, depois a F0 do CFD (o plano é outra conversa).
4. Capturas de gráfico na nuvem: `MATPLOTLIBRC` no padrão do matplotlib (remember.md, 2026-12-19).

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §24,
`docs/MAPA_DEBITOS.md`.
