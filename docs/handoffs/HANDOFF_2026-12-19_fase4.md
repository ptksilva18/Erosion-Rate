# Handoff — Erosion Rate · 2026-12-19 (a fase 4: o riser flexível)

## Estado

- O GitHub está em `4514532` (o desenho da rota, publicado pelo dono depois do roteiro todo OK; a leitura «os nós
  não se arrastam» confirmada).
- Três commits LOCAIS sobre `4514532`, no ramo `claude/project-thread-0sdpyx`: `feat(core)` (o riser no domínio, o
  tipo no registro, os textos, a catraca PROVA), `feat(gui)` (a janela, os desenhos, os gráficos, as réguas da tela)
  e `docs` (BUGS.md §14, a D-2026-12-19-1, a confirmação na D-2026-12-18-7, o roteiro). ⛔ sem push.
- O dono recebe o pacote `erosion-rate-2026-12-19-fase4.bundle` (NOME NOVO) e segue
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_fase4.md`: o §0 traz os commits por fast-forward e confere
  `class JanelaRiser` e `def resolver` (`Select-String`); o §1 registra a plataforma win32 da catraca
  (`PLATAFORMA PENDENTE` → `registrar --plataforma`, 63 vigiados, um commit `test(gates)` dele) e roda a suíte (410
  passam + 2 puladas no Windows); as Partes A–E conferem a tela; a Parte F pede a confirmação das cinco leituras W5
  da D-2026-12-19-1.
- Os números: `docs/sessions/SESSAO_2026-12-19_fase4.md`.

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

1. O RESULTADO do roteiro, o registro win32 e o push do dono; as respostas da Parte F (as W5 da D-2026-12-19-1
   viram a palavra do dono, ou uma decisão nova as muda) e, se ele disser, as colunas do arquivo de pontos do
   programa de análise global dele.
2. A fase 5 (o 3D; pyqtgraph.opengl; as réguas offscreen não desenham OpenGL: testar os dados da geometria),
   «na ordem»; o plano: https://claude.ai/artifact/EU866ha4C2nqaKHsYTWEsu.
3. Ainda sem resposta do dono: a linha anular leva areia? O que mais ele quer no Properties? A cópia licenciada da
   especificação do duto flexível (`FLEX-ESPECIFICACAO`).

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §12 a §14,
`docs/MAPA_DEBITOS.md`.
