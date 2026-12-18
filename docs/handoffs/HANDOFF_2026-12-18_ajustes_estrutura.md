# Handoff — Erosion Rate · 2026-12-18 (os ajustes do print da estrutura)

## Estado

- O GitHub está em `d164d07` (a estrutura das análises, publicada pelo dono depois do roteiro todo OK).
- Dois commits LOCAIS sobre `d164d07`: `fix(gui)` (as larguras das colunas medidas pelo programa e as linhas do
  Messages que trocam de língua) e `docs` (BUGS.md §11, o roteiro). ⛔ sem push.
- O dono recebe o pacote `erosion-rate-2026-12-18-ajustes-estrutura.bundle` (NOME NOVO) e segue
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_ajustes_estrutura.md`: o §0 traz os commits por fast-forward e
  confere `class DelegadoSemQuebra` e `class NomeAnalise` (`Select-String`); o §1 roda a catraca (OK, nada a
  registrar) e a suíte (292 passam + 2 puladas no Windows); as Partes A–D conferem a tela.
- Os números: `docs/sessions/SESSAO_2026-12-18_ajustes_estrutura.md`.
- Uma coluna de tabela que não pode cortar texto usa `gui/widgets/colunas.py` (`sem_quebra` + `largura_coluna`);
  uma linha nova do Messages vai como texto guardado (`gui/widgets/textos.py`: `chave(...)`, o nome pela
  `MainWindow.nome_guardado`), nunca como texto pronto.

## O push (o dono, DEPOIS do RESULTADO do roteiro)

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log -4 --format='%h %ae %ce %s'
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
3. O que o dono quiser a mais no Properties (pedido no roteiro da estrutura, ainda sem resposta).

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §10 e §11,
`docs/MAPA_DEBITOS.md`.
