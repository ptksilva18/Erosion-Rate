# Handoff — Erosion Rate · 2026-12-19 (a seção do riser pela especificação, os parâmetros da aba Charts, o zoom 2D)

## Estado

- **ATUALIZAÇÃO 2026-12-19 18:49 UTC**: o dono publicou tudo — GitHub `main` = `ddbb6f8` (conferido por fetch):
  os quatro commits das camadas, o win32 dele (`a16fc25`), os dois do perfil por `cherry-pick` (`a34603f`,
  `7ddd137`; os `38b7f5f` e `4b5a8c6` daqui ficam fora) e os dois RESULTADOS todos OK (`ddbb6f8`). As 19 leituras
  das D-2026-12-19-6 a -8 CONFIRMADAS. O próximo trabalho parte do `main` publicado. Windows 504 + 2 pulados.
  O que segue abaixo é o estado da entrega, antes do push.

- O GitHub está em `82b426a` (a fase 5, publicada pelo dono). Quatro commits LOCAIS por cima, no ramo
  `claude/project-thread-67cxmg`: `42d9f94` `feat(riser)` (as camadas pela especificação, a família e a conferência;
  D-2026-12-19-6, BUGS.md §20), `91a01d4` `feat(charts)` (os parâmetros da aba Charts por análise; D-2026-12-19-7,
  §21), `ff27cca` `fix(gui)` (o zoom do desenho 2D fica; D-2026-12-19-8, §22) e o `docs` desta sessão. ⛔ sem push.
- No Linux: `SUITE: PASS passed=505`; a catraca OK (67 vigiados; PROVA registrada duas vezes, a referência IDÊNTICA).
  No Windows: a catraca `PLATAFORMA PENDENTE` até o registro do dono; depois 503 passam + 2 pulados.
- A especificação do duto flexível: a cópia do dono em `arquivos/fontes/API-17B-2014.pdf` (fora do git; a página do
  PDF = a impressa + 8). Digitalizada: ler as páginas renderizadas (`pdftoppm -r 150`), nunca de memória.
- O dono recebe `erosion-rate-2026-12-19-camadas.bundle` (NOME NOVO) com o roteiro
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_camadas.md` dentro. O PC dele deve estar limpo no `82b426a`.
- O complemento, do print dele no meio do roteiro (BUGS.md §23): `38b7f5f` `fix(gui)` e o `docs` dele, no pacote
  `erosion-rate-2026-12-19-camadas-perfil.bundle` (de `c182b64`), com o roteiro
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_camadas_perfil.md`: entram por `cherry-pick` por cima do que ele
  tiver (o win32, o RESULTADO) — no PC dele os dois commits ganham OUTROS hashes; o próximo pacote parte do `main`
  que ele publicar, nunca do ramo daqui. A suíte passa a 506 no Linux, 504 + 2 pulados no Windows.

## Depois do RESULTADO do dono — PowerShell, um bloco de cada vez

O roteiro, §0 e §1, traz os commits e registra o win32 (o commit `test(gates): register the Windows ratchet
reference for the flexible pipe layers`). Depois do RESULTADO marcado e commitado (`docs: record the owner's
flexible pipe layers UI run`):

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log --oneline -7
$env:PUSH_GATE_DRY = "1"
& .\scripts\push_gate.ps1
Remove-Item Env:PUSH_GATE_DRY
```

⛔ PARE se o `status` listar algo, ou se o ensaio não terminar em `SUITE: PASS passed=504 failed=0 errors=0
skipped=2` (com o complemento do perfil; 503 sem ele) e `PUSH_GATE: ENSAIO - tudo verde`.

```powershell
& .\scripts\push_gate.ps1
git --no-pager ls-remote origin refs/heads/main
git --no-pager rev-parse HEAD
```

O veredito: o `ls-remote` = o `rev-parse HEAD`.

## Próximo

1. Conferir o GitHub por fetch depois do push do dono; as 19 leituras W5 das D-2026-12-19-6, -7 e -8 voltam no
   RESULTADO (marcar CONFIRMADAS na letra).
2. Os débitos abertos: `python scripts/censo_debitos.py` (10: C:1 D:1 E:3 F:5) e `docs/MAPA_DEBITOS.md`.
3. Dito pelo dono e não se pergunta de novo: o CSV de pontos fica `x, y, z` («deixa como está por hora»); a linha
   anular é igual à de produção; o Properties «por hora, está bom».

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §20 a §22,
`docs/MAPA_DEBITOS.md`.
