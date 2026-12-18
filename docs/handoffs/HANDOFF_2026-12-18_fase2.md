# Handoff — Erosion Rate · 2026-12-18 (a fase 2 da janela principal: o choke e os ensaios de validação)

## Estado

- Oito commits LOCAIS sobre `0a88abd` (o GitHub): `feat(core)` e `feat(gui)` da abertura de choke, `feat(core)` e
  `feat(gui)` dos ensaios de validação (com o acervo e a D-2026-12-18-3), `docs`, o `docs` da confirmação do
  fator 2, e os dois ajustes dos prints do dono (`fix(gui)`: as caixas de escolha e a janela de erosão pela
  D-2026-12-18-4, BUGS.md §8) com o `docs` deles. ⛔ sem push.
- A primeira tentativa do dono rodou no código antigo: o `merge --ff-only` recusou porque o roteiro e o RESULTADO
  estavam soltos em `docs\sessions\`. Lição: o roteiro chega só pelo pacote; um arquivo não rastreado ali trava o
  fast-forward. A Parte C do roteiro confere os dois ajustes.
- O dono recebe o pacote (`git bundle`) e segue `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_fase2.md`: o §0
  traz os commits por fast-forward, o §1 REGISTRA a referência win32 da catraca (commit dele:
  `test(gates): register the Windows ratchet reference for the phase 2 code`) e roda a suíte (232 passam + 2
  puladas no Windows); a Parte A confere a janela do choke, a Parte B o gráfico de validação e a Parte C os dois
  ajustes.
- Os números: `docs/sessions/SESSAO_2026-12-18_fase2.md` (SUITE 234/234 no Linux depois dos ajustes, catraca 51
  vigiados, acervo 1 de 1, censo 14 abertos e 6 fechados, varredura limpa).
- `core/dnv/validacao.py` lê o acervo (`tests/baselines/fixture/casos_dnv.json`) em tempo de execução: o acervo é a
  fonte única dos números; nada dele é copiado para o código.

## O push (o dono, DEPOIS do RESULTADO do roteiro)

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log -10 --format='%h %ae %ce %s'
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

1. A fase 2 está publicada (GitHub `809b103`), mas SEM os ajustes dos prints: o fast-forward do dono parou em
   `a18cf38`. Os 4 commits dos ajustes (BUGS.md §8 e §9) estão por cima de `809b103`; o dono os traz por
   fast-forward com `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_entrada.md` e publica depois do RESULTADO.
   Lição: pacote novo com NOME novo, e o roteiro confere uma linha do código novo (`Select-String`).
2. (Feito: o dono confirmou a leitura do «±2» como fator 2 — D-2026-12-18-3.)
3. A escolha da próxima fase do plano (https://claude.ai/artifact/EU866ha4C2nqaKHsYTWEsu): 3 (a rota de produção e
   anular com isométrico), 4 (o flexível: seção, pontos, catenária — pede a cópia licenciada da API 17B em
   `arquivos/fontes/`), 5 (o 3D).
4. Os débitos: `AVISOS-ARREDONDAM` (as 10 chaves juntas, para `repr`), `CHOKE-PARAMETROS-PROJETO` e
   `GRAF-PARAMETROS-PROJETO` (os dois tocam o formato do projeto).

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §6 e §7, `docs/MAPA_DEBITOS.md`.
