# Handoff — Erosion Rate · 2026-12-18 (o desenho da rota: a entrada e a saída, os textos e as cotas que se arrastam)

## Estado

- O GitHub está em `60ce545` (a fase 3, publicada pelo dono depois do roteiro todo OK; as sete leituras da
  D-2026-12-18-6 confirmadas).
- Três commits LOCAIS sobre `60ce545`, no ramo `claude/project-thread-0sdpyx`: `feat(core)` (o arranjo no domínio,
  a entrada e a saída no isométrico, o arranjo na análise, a catraca PROVA), `feat(gui)` (os textos e as linhas de
  cota que se arrastam, o Reset layout, o Reverse flow, o arraste do fundo) e `docs` (BUGS.md §13, a confirmação na
  D-2026-12-18-6, a D-2026-12-18-7, o RESULTADO da fase 3 com as marcas, o roteiro). ⛔ sem push.
- O dono recebe o pacote `erosion-rate-2026-12-18-desenho-rota.bundle` (NOME NOVO) e segue
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_desenho_rota.md`: o §0 traz os commits por fast-forward e confere
  `class TextoMovel` e `def validar` (`Select-String`); o §1 registra a plataforma win32 da catraca
  (`PLATAFORMA PENDENTE` → `registrar --plataforma`, 57 vigiados, um commit `test(gates)` dele) e roda a suíte (354
  passam + 2 puladas no Windows); as Partes A–D conferem a tela; a Parte E pede a confirmação da leitura W5 «os nós
  não se arrastam».
- Os números: `docs/sessions/SESSAO_2026-12-18_desenho_rota.md`.
- Para pôr o arraste num desenho novo (o flexível da fase 4): dar `ident` às `Rotulo` e `Cota` que se arrastam,
  guardar o arranjo em `Analise.desenho` pelo `core/geometria/arranjo.py` e chamar `cena.desenhar(…, arranjo,
  ao_mover)` como `VistaModelo.mostrar_rota` faz.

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

1. O RESULTADO do roteiro, o registro win32 e o push do dono; a resposta da Parte E (a W5 da D-2026-12-18-7 vira a
   palavra do dono, ou uma decisão nova a muda).
2. A fase 4 (o flexível: a seção, os pontos com a curvatura de Menger, a catenária estática), «na ordem»; o plano:
   https://claude.ai/artifact/EU866ha4C2nqaKHsYTWEsu. O R da catenária ou dos pontos só por escolha explícita do
   usuário (o padrão é o MBR de projeto) — entrada nova em DECISOES.
3. Ainda sem resposta do dono: a linha anular leva areia? O que mais ele quer no Properties?

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §11 a §13,
`docs/MAPA_DEBITOS.md`.
