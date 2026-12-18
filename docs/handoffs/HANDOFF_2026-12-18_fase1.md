# Handoff — Erosion Rate · 2026-12-18 (a fase 1 da janela principal: o desenho e os gráficos)

## Estado

- Sete commits LOCAIS sobre `d297d30`: os 4 da persistência (`docs/handoffs/HANDOFF_2026-12-18_persistencia.md`,
  topo `f7dab5c`) e, rebaseados por cima, os 3 desta fase: `feat(core)` (a geometria, a sensibilidade e a vida,
  com as réguas e a catraca em PROVA), `feat(gui)` (as abas Model e Charts, o matplotlib) e `docs`. ⛔ sem push.
- O dono recebe UM pacote (`git bundle`, as duas entregas) e segue UM roteiro,
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_combinado.md`: o §0 traz os 7 commits por fast-forward, o §1
  instala o matplotlib, REGISTRA a referência win32 da catraca uma vez (commit dele:
  `test(gates): register the Windows ratchet reference for the 2026-12-18 code`) e roda a suíte; a Parte A confere
  a persistência e a Parte B, o desenho e os gráficos.
- Os números: `docs/sessions/SESSAO_2026-12-18_fase1.md` (SUITE 211/211 depois do rebase, catraca 50 vigiados,
  acervo 1 de 1, censo 14 abertos, varredura limpa).
- Do rebase: em `gui/main.py` ficaram as duas frentes — a pergunta antes de descartar e o título com `*` (a
  persistência) e o `caso_calculado`, a limpeza do resultado e `_atualizar_vistas` (esta fase). `_atualizar_arvore`
  atualiza o título: chame-o depois de toda mudança do projeto.

## O push (o dono, DEPOIS do RESULTADO do roteiro)

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log -5 --format='%h %ae %ce %s'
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

1. O RESULTADO do roteiro único de 2026-12-18 e o push (o dono).
2. A escolha da próxima fase do plano (https://claude.ai/artifact/EU866ha4C2nqaKHsYTWEsu): 2 (a janela da abertura
   de choke e o gráfico de validação do Apêndice E), 3 (a rota com isométrico), 4 (o flexível: seção, pontos,
   catenária — pede a cópia licenciada da API 17B em `arquivos/fontes/`), 5 (o 3D).
3. Os débitos da fase: `GRAF-PARAMETROS-PROJETO` (os controles dos gráficos no arquivo do projeto — tocar no
   formato do projeto pede combinar com a conversa de persistência) e `DES-ZOOM-REDIMENSIONAR`.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §5 e §6, `docs/MAPA_DEBITOS.md`.
