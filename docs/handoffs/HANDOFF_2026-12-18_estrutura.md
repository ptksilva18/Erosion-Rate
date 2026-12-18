# Handoff — Erosion Rate · 2026-12-18 (a estrutura das análises: a árvore, o Properties e o Messages)

## Estado

- Três commits LOCAIS sobre `f3c9e7a` (o GitHub): `feat(core)` (as análises e o formato 2), `feat(gui)` (a árvore,
  o menu Edit, o Properties, o Messages, os avisos em repr) e `docs` (D-2026-12-18-5, BUGS.md §10, o roteiro). ⛔
  sem push.
- O dono recebe o pacote `erosion-rate-2026-12-18-estrutura.bundle` (NOME NOVO) e segue
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_estrutura.md`: o §0 traz os commits por fast-forward e confere
  `FORMATO = 2` e `class PainelPropriedades` (`Select-String`); o §1 REGISTRA a referência win32 da catraca (commit
  dele: `test(gates): register the Windows ratchet reference for the analyses structure`) e roda a suíte (282
  passam + 2 puladas no Windows); as Partes A–F conferem a tela.
- Os números: `docs/sessions/SESSAO_2026-12-18_estrutura.md` (SUITE 284/284 no Linux, catraca 52 vigiados, acervo 1
  de 1, censo 12 abertos e 8 fechados, varredura limpa).
- Um tipo novo de análise entra pelo registro `TIPOS` (`core/analises.py`), mais a janela dele e as linhas do
  Properties (`MainWindow._linhas_entradas`, `_linhas_resultado`) — ver `docs/ARQUITETURA.md`, «As análises».

## O push (o dono, DEPOIS do RESULTADO do roteiro)

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log -6 --format='%h %ae %ce %s'
$env:PUSH_GATE_DRY = "1"
& .\scripts\push_gate.ps1
Remove-Item Env:PUSH_GATE_DRY
```

⛔ PARE se o `status` lista algo, se um e-mail não é o noreply ou se o ensaio não termina em `SUITE: PASS`.

```powershell
& .\scripts\push_gate.ps1
git --no-pager ls-remote origin refs/heads/main
git --no-pager rev-parse HEAD
```

O veredito: o `ls-remote` = o `rev-parse HEAD`.

## Próximo

1. O RESULTADO do roteiro e o push do dono.
2. A fase 3 (a rota de produção e anular, com o isométrico) como o PRIMEIRO tipo novo de análise, «na ordem»
   (3, 4, 5); o plano: https://claude.ai/artifact/EU866ha4C2nqaKHsYTWEsu.
3. O que o dono quiser a mais no Properties (pedido no fim do roteiro); `GRAF-PARAMETROS-PROJETO` cabe agora como
   campo da análise de erosão.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §10, `docs/MAPA_DEBITOS.md`.
