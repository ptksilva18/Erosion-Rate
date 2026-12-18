# Handoff — Erosion Rate · 2026-12-17 (a 1.ª frente: DNV-RP-O501, três línguas, janela de erosão)

## Estado

- ✅ **A referência da catraca do Windows está registrada** no PC do dono (D-2026-12-17-5, BUGS.md §3.2): commit
  LOCAL `test(gates): register the Windows ratchet reference` (`b727290` antes do rebase), `CATRACA: OK` no win32.
  A régua `test_registro_por_sistema_numa_copia` caiu lá (BUGS.md §3.3) e foi consertada; o dono puxa o conserto
  com REBASE, porque o commit do registro só existe no PC dele (o conserto só toca a régua e a documentação, que
  não são vigiadas pela catraca, então o registro continua válido):

  ```powershell
  Set-Location 'E:\Erosion Rate'
  git pull --rebase "<o pacote conferido pelo sha256>" main
  .\.venv\Scripts\python.exe scripts\catraca.py verificar
  .\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_frente1_d
  ```

  O `verificar` diz `CATRACA: OK` (sistema win32, canônico linux); o vigia, `SUITE: PASS passed=114 failed=0`.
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

1. O RESULTADO da 1.ª frente chegou (`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-17_frente1_RESULTADO.md`: a tela
   OK; a catraca do Windows resolvida pela D-2026-12-17-5 e registrada no PC do dono). Falta puxar o conserto da
   régua (o bloco acima), o RESULTADO do roteiro da fundação (a janela principal e a janela-modelo) e o push.
2. ✅ As 11 leituras da D-2026-12-17-2 confirmadas pelo dono (débito `LEITURAS-NORMA-DONO` fechado; o efeito de
   cada alternativa em BUGS.md §4.1). Os desvios E-3, E-4 e E-5 estão investigados em §4.2 e seguem abertos como
   classe E (sem conserto de código: as entradas que os explicariam não estão impressas no Apêndice E).
3. As janelas que faltam para o que o domínio já faz: abertura de choke (Figura 4-8), ajuste de ensaio
   (Apêndice B.10), vazão de areia pela sonda (Eq. 4.63) — débitos `GUI-*`.
4. A lista de nomes proibidos em `arquivos/NOMES_PROIBIDOS.txt` (o dono).

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §2, `docs/MAPA_DEBITOS.md`.
