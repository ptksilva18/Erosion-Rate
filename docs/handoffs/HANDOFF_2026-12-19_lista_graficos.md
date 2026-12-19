# Handoff — Erosion Rate · 2026-12-19 (a caixa Chart por seleção)

## Estado

- O GitHub está em `4514532`. No PC do dono, sem push: a fase 4 (`79e7412`, `bfc0e66`, `41cd3df`) e os gráficos do
  riser (`96d8e19`, `4db46e7`, `5d76aaf`, `83419e5`), os dois roteiros todo OK.
- Três commits LOCAIS sobre `83419e5`, no ramo `claude/project-thread-0sdpyx`: `docs` (o RESULTADO dos gráficos do
  riser, o arquivo do dono byte a byte), `feat(gui)` (a lista por seleção, as réguas) e `docs` (BUGS.md §16, a
  D-2026-12-19-3, a confirmação na D-2026-12-19-2, o roteiro). ⛔ sem push.
- O dono recebe `erosion-rate-2026-12-19-lista-graficos.bundle` (NOME NOVO) e segue
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_lista_graficos.md`: o §0 guarda o commit win32 dele num ramo
  (`salva-graficos-riser-2026-12-19`) e o solto num stash, volta ao `83419e5` e traz os commits; o §1 registra o
  win32 de novo (412 passam + 2 puladas no Windows); a Parte A confere a lista; a Parte C pede as três leituras.
- Os números: `docs/sessions/SESSAO_2026-12-19_lista_graficos.md`.

## O push (o dono, DEPOIS do RESULTADO do roteiro)

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log -12 --format='%h %ae %ce %s'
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

1. O RESULTADO, o registro win32 e o push do dono (leva a fase 4, os gráficos do riser e a lista).
2. A fase 5: o 3D (pyqtgraph.opengl; as réguas offscreen não desenham OpenGL: testar os dados da geometria) e o
   controle de casas decimais (3 por padrão, D-2026-12-19-2): o dono não disse o que ele cobre — propor a forma
   (o que cobre, onde se escolhe, onde o valor exato continua à vista) num cartão antes de fazer. O plano:
   https://claude.ai/artifact/EU866ha4C2nqaKHsYTWEsu.
3. Ainda sem resposta do dono: a linha anular leva areia? O que mais ele quer no Properties? A cópia licenciada da
   especificação do duto flexível (`FLEX-ESPECIFICACAO`).

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §14 a §16,
`docs/MAPA_DEBITOS.md`.
