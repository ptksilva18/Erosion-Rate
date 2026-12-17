# Handoff — Erosion Rate · 2026-12-17 (a 1.ª frente: DNV-RP-O501, três línguas, janela de erosão)

## Estado

- ⛔ **Commits LOCAIS de propósito** — ⛔ **sem push**; ⭐ **o push é do dono, DEPOIS do RESULTADO dos roteiros**
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-17_fundacao.md` e
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-17_frente1.md`, pelo `scripts/push_gate.ps1` (ensaio primeiro):

  ```powershell
  Set-Location 'E:\Erosion Rate'
  git --no-pager status -s
  git --no-pager rev-parse HEAD
  $env:PUSH_GATE_DRY = "1"
  & .\scripts\push_gate.ps1
  Remove-Item Env:PUSH_GATE_DRY
  & .\scripts\push_gate.ps1
  git --no-pager ls-remote origin refs/heads/main
  git --no-pager rev-parse HEAD
  git --no-pager rev-list --left-right --count origin/main...main
  ```

  O veredito: a linha do vigia `SUITE: PASS` (com `failed=0`, `errors=0`, `quedas=0`, `limites=0`,
  `orfaos_depois=0`), o `ls-remote` = o `rev-parse HEAD`, o `rev-list` = `0 0`.
- Os números: `docs/sessions/SESSAO_2026-12-17_frente1.md` (SUITE 111/111, catraca versão 2, acervo 1 de 1,
  censo 12 abertos, varredura limpa).
- ⛔ A norma em PDF fica em `arquivos/fontes/` (fora do git; licença de uso pessoal do dono).

## Próximo

1. O RESULTADO dos dois roteiros e o push.
2. A confirmação do dono das leituras da D-2026-12-17-2 (débito `LEITURAS-NORMA-DONO`).
3. As janelas que faltam para o que o domínio já faz: abertura de choke (Figura 4-8), ajuste de ensaio
   (Apêndice B.10), vazão de areia pela sonda (Eq. 4.63) — débitos `GUI-*`.
4. A lista de nomes proibidos em `arquivos/NOMES_PROIBIDOS.txt` (o dono).

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §2, `docs/MAPA_DEBITOS.md`.
