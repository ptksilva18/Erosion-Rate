# Sessão 2026-12-22 — a fase CFD: a etapa F1, a preparação do CFD (D-2026-12-22-3, BUGS.md §40)

## O ponto de partida

GitHub `ef1a165` (a segunda verificação, publicada pelo dono) e um commit local de documentos por cima, `c5e7096`. A suíte de
partida, no Linux: `SUITE: PASS passed=940`. O dono, 2026-12-22 09:45 UTC: «Vamos para fase do CFD».

A leitura do pedido: começar a fase pelo plano aceito («aceita as recomendações», 2026-12-19). A F0, a prova do solver, tem a
parte da nuvem feita e espera o computador dele; a F1 não depende do solver e entra agora.

## O que se fez

1. As fontes dos critérios de comprimento conferidas antes do código. A distância de reciclagem ficou sem fonte publicada, e a
   tela e o manual o dizem.
2. O domínio (`core/cfd/`): os pontos quentes em ordem, a linha de centro exata, os comprimentos com a origem de cada um e o
   corte que não parte componente.
3. A tela: a análise **CFD setup** com base numa rota, num riser ou num componente; na Model, os pontos quentes, o corte em
   escala e o 3D, e o clique que escolhe o alvo.
4. Os manuais, nas duas línguas: a Seção 22 do manual do usuário e a 23 do técnico, com as figuras, as capturas, o Word e o PDF.
5. Os achados consertados na sessão: BUGS.md §40.

## O que entrou, por commit

1. `feat(cfd): find the hot spots and cut the exact geometry around one`: `core/cfd/`, `core/analises.py` (`bases`), as peças
   partilhadas de `core/geometria/`, os textos nas três línguas, as réguas do domínio e a PROVA da catraca.
2. `feat(gui): add the CFD setup analysis`: a janela, as linhas, os três desenhos, o clique e as réguas da tela. Neste commit
   sozinho caem as réguas do anexo das mensagens e do projeto de exemplo, que entram no seguinte.
3. `docs(manual): add the CFD setup to both manuals`.
4. `fix(gui): count the colour square when measuring a legend column`: um defeito já publicado, achado na captura da entrega: o
   nome mais longo da legenda da rota e do riser saía cortado.
5. `docs: record the first step of the CFD phase`: este registro.

## As medições

- `arquivos/261222_cfd_prova.py` (`.txt`): o corte de cada tipo de base, número a número.
- `arquivos/261222_iscas_cfd.py` (`.txt`): as 14 iscas, uma de cada vez, numa cópia do repositório.
- `arquivos/261222_leituras_roteiro_cfd.py` e `261222_leituras_roteiro_cfd_b.py` (`.txt`): os valores do roteiro, lidos da
  janela principal real.

## Os números

```
$ python scripts/roda_suite.py completo --saida arquivos/vigia/F1_final2
SUITE: PASS passed=1066 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 90 vigiados · 0 mudados · 0 novos · 0 retirados · referência 684 linhas de número
$ python scripts/censo_debitos.py
abertos = 3 (A:0 B:0 C:1 D:0 E:0 F:2) | fechados = 26 | sem data de medição = 0
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
```

No Windows esperam-se 1064 passed + 2 skipped, depois de registrar a referência do win32.

## O que ficou

- Abertos, 3: `CHOKE-GEOMETRIA`, `NORMA-APENDICE-C` (em curso) e `DES-ROTA-NUMEROS` (novo: os números dos nós no isométrico
  exportado da rota).
- A W5: as 9 leituras da D-2026-12-22-3, na Parte F do roteiro `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_cfd_f1.md`.
- A F0 no computador do dono, e depois a F2 (a malha).
