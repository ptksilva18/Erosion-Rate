# Handoff — Erosion Rate · 2026-12-18 (a persistência, o tamanho da janela de erosão e o nome fora da tela)

## Estado

- Commits LOCAIS sobre `d297d30` (o que está no GitHub); ⛔ sem push. O dono puxa o pacote, registra a catraca do
  Windows e roda o roteiro `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_persistencia.md`; o push é dele, pelo
  `scripts/push_gate.ps1`, DEPOIS do RESULTADO.
- A catraca: PROVA registrada no Linux (`core/projeto.py` mudou, a referência saiu idêntica). O win32 está
  PENDENTE (D-2026-12-17-5): o bloco 0 do roteiro registra e faz o commit no PC do dono.
- Os números: `docs/sessions/SESSAO_2026-12-18_persistencia.md` (SUITE 147/147, catraca OK, acervo 1 de 1, censo
  11 abertos, varredura limpa). Os achados: BUGS.md §5.
- As decisões novas: D-2026-12-18-1 (a regra C′, a janela de erosão a 57 % × 78,4 % da área útil) e D-2026-12-18-2
  (nenhum «DNV» na tela; a referência e o aviso de independência no README).
- A frente dos gráficos e desenhos trabalha em paralelo, no ramo `claude/project-thread-7t1pri` sobre `d297d30`,
  em `gui/main.py` (as abas centrais, `_guardar_caso`, `_ao_calcular`, 3 linhas em `novo_projeto` e
  `abrir_arquivo`) e em blocos novos de `idiomas/`. Quem entregar depois faz o rebase. Ela já limpa a aba Results
  ao abrir outro projeto (visto aqui, BUGS.md §5.1, e deixado para ela).

## Próximo

1. O RESULTADO do roteiro de 2026-12-18 e o push.
2. Opcional, se o dono quiser: a lista **File → Recent projects**.
3. O que segue aberto no mapa: os desvios E-3, E-4 e E-5 (classe E); as janelas da Figura 4-8, do Apêndice B.10 e
   da Eq. 4.63; as casas decimais; a Tabela 4-4, a secção 2 e o Apêndice C; `arquivos/NOMES_PROIBIDOS.txt` (o dono).

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §5, `docs/MAPA_DEBITOS.md`.
