# Handoff — Erosion Rate · 2026-12-18 (a fase 3: a rota com o isométrico)

## Estado

- O GitHub está em `2daa84d` (os ajustes do print da estrutura, publicados pelo dono depois do roteiro todo OK).
- Três commits LOCAIS sobre `2daa84d`, no ramo `claude/project-thread-0sdpyx`: `feat(core)` (o domínio da rota, o
  tipo `rota` no registro, a catraca PROVA), `feat(gui)` (a janela da rota, o isométrico na Model, as barras na
  Charts, o Properties que não corta valor longo) e `docs` (BUGS.md §12, D-2026-12-18-6, o roteiro). ⛔ sem push.
- O dono recebe o pacote `erosion-rate-2026-12-18-fase3.bundle` (NOME NOVO) e segue
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_fase3.md`: o §0 traz os commits por fast-forward e confere
  `class JanelaRota` e `COS_30 = ` (`Select-String`); o §1 registra a plataforma win32 da catraca
  (`PLATAFORMA PENDENTE` → `registrar --plataforma`, 56 vigiados, um commit `test(gates)` dele) e roda a suíte (337
  passam + 2 puladas no Windows); as Partes A–D conferem a tela; a Parte E pede a confirmação das sete leituras W5
  da D-2026-12-18-6, a pergunta da areia na linha anular e o que ele quer a mais no Properties.
- Os números: `docs/sessions/SESSAO_2026-12-18_fase3.md`.
- Um tipo novo de análise com base segue a rota: a linha em `TIPOS` com `base=True`, a janela em `gui/dialogs/`,
  `abrir_…`/`_calcular_…`/`_aceitar_…` e os ramos de `_linhas_entradas`, `_linhas_resultado`, `_mostrar_vistas` e
  `editar_analise` em `gui/main.py`; um valor do Properties é um `_valor` (estica até a borda).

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

1. O RESULTADO do roteiro, o registro win32 e o push do dono; as respostas da Parte E (as leituras W5 viram a
   palavra do dono na D-2026-12-18-6, ou uma decisão nova as muda).
2. A fase 4 (o flexível: a seção, os pontos com a curvatura de Menger, a catenária estática), «na ordem»; o plano:
   https://claude.ai/artifact/EU866ha4C2nqaKHsYTWEsu. O R da catenária ou dos pontos só por escolha explícita do
   usuário (o padrão é o MBR de projeto) — entrada nova em DECISOES.
3. O que o dono quiser a mais no Properties.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §10 a §12,
`docs/MAPA_DEBITOS.md`.
