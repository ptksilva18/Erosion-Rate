# Handoff — Erosion Rate · 2026-12-19 (os gráficos de caso no riser)

## Estado

- O GitHub está em `4514532`. A fase 4 (`79e7412`, `bfc0e66`, `41cd3df`) está no PC do dono, com o roteiro todo OK,
  mas NÃO publicada: o push dele leva a fase 4 e estes gráficos juntos.
- Quatro commits LOCAIS sobre `41cd3df`, no ramo `claude/project-thread-0sdpyx`: `docs` (o RESULTADO da fase 4, o
  arquivo que o dono mandou, byte a byte), `feat(core)` (`ResultadoRiser.caso_governante`, a régua, a catraca PROVA),
  `feat(gui)` (os três gráficos com o riser selecionado, os textos, as réguas da tela) e `docs` (BUGS.md §15, a
  D-2026-12-19-2, a confirmação na D-2026-12-19-1, o roteiro). ⛔ sem push.
- O dono recebe o pacote `erosion-rate-2026-12-19-graficos-riser.bundle` (NOME NOVO) e segue
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_graficos_riser.md`: o §0 guarda o commit `test(gates)` win32 dele
  num ramo (`salva-fase4-2026-12-19`) e o que estiver solto num stash, volta ao `41cd3df` e traz os commits por
  fast-forward; o §1 registra a plataforma win32 de novo (63 vigiados) e roda a suíte (411 passam + 2 puladas no
  Windows); as Partes A–C conferem a tela; a Parte D pede a confirmação das duas leituras W5 da D-2026-12-19-2 e o
  que o controle de casas decimais deve cobrir.
- Os números: `docs/sessions/SESSAO_2026-12-19_graficos_riser.md`.

## O push (o dono, DEPOIS do RESULTADO do roteiro)

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log -9 --format='%h %ae %ce %s'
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

1. O RESULTADO do roteiro, o registro win32 e o push do dono; as respostas da Parte D.
2. A fase 5 (o 3D; pyqtgraph.opengl; as réguas offscreen não desenham OpenGL: testar os dados da geometria) e o
   controle de casas decimais da tela (3 por padrão, D-2026-12-19-2; a forma decide-se na fase 5, com a resposta da
   Parte D; até lá a tela segue em repr), «na ordem»; o plano: https://claude.ai/artifact/EU866ha4C2nqaKHsYTWEsu.
3. Ainda sem resposta do dono: a linha anular leva areia? O que mais ele quer no Properties? A cópia licenciada da
   especificação do duto flexível (`FLEX-ESPECIFICACAO`).

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §12 a §15,
`docs/MAPA_DEBITOS.md`.
