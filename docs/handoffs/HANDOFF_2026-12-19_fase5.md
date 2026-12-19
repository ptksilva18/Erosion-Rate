# Handoff — Erosion Rate · 2026-12-19 (a fase 5: as casas decimais e a vista 3D)

## Estado

- O GitHub está em `51c69b5` (a fase 4, os gráficos do riser e a lista por seleção, publicados pelo dono).
- Cinco commits LOCAIS sobre `51c69b5`, no ramo `claude/project-thread-67cxmg`: `3e35438` `feat(gui)` (as casas
  decimais, D-2026-12-19-4, BUGS.md §17), `ba2c349` `feat(core)` (a geometria 3D, `malha3d.py` e `cena3d.py`, a
  catraca PROVA), `2410bbe` `feat(gui)` (a vista 3D na aba Model, D-2026-12-19-5, BUGS.md §18), `c9c16aa`
  `fix(gui)` (os achados das capturas da janela real, BUGS.md §18 e–h) e o `docs` desta sessão. ⛔ sem push.
- O dono recebe `erosion-rate-2026-12-19-fase5.bundle` (NOME NOVO) e segue
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_fase5.md`: o §0 traz os commits por fast-forward do `51c69b5`; o
  §1 instala pyqtgraph e PyOpenGL, registra o win32 (`65 vigiados`) e espera `passed=468 skipped=2`; as Partes A a
  D conferem as casas e a vista 3D; a Parte E pede as 6 leituras da D-2026-12-19-4 e as 8 da D-2026-12-19-5.
- As cinco fases do plano da janela principal estão entregues (`JANELA-FASES-3-A-5` fechado). Novo débito D:
  `REGUA-IMAGEM-3D` (a régua offscreen confere os dados do OpenGL, não a imagem).
- Os números: `docs/sessions/SESSAO_2026-12-19_fase5.md`.

## O push (o dono, DEPOIS do RESULTADO do roteiro)

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log -8 --format='%h %ae %ce %s'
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

1. O RESULTADO, o registro win32 e o push do dono; marcar CONFIRMADAS na D-2026-12-19-4 e na D-2026-12-19-5 as
   leituras que ele confirmar (na letra).
2. Se a vista 3D mostrar no Windows o aviso de que não há OpenGL: o modelo da placa e o driver; o 2D segue.
3. Ainda sem resposta do dono: a linha anular leva areia? O que mais ele quer no Properties (a 1500 px, no riser,
   os rótulos longos empurram os valores para a barra horizontal: BUGS.md §18, «visto e não mexido»)? As colunas do
   CSV de pontos do programa de análise global dele? A cópia licenciada da especificação do duto flexível
   (`FLEX-ESPECIFICACAO`)?
4. Os débitos abertos do plano: `GRAF-PARAMETROS-PROJETO`, `DES-ZOOM-REDIMENSIONAR`.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §17 e §18,
`docs/MAPA_DEBITOS.md`.
