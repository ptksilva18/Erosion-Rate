# Sessão 2026-12-26 — os acabamentos da primeira versão pública (D-2026-12-26-2, BUGS.md §53)

## O ponto de partida

O publicado, `20441fd`: a F6 e a F7 inteiras, com as 57 leituras confirmadas. O dono pediu, na letra: «Também, vamos focar nos acabamentos internos do software, questão de ícones e se ainda tem algo que precisar fechar, o F8 vamos em uma nova revisão daqui a um tempo, antes, vamos focar na liberação deste primeiro pack pra o mundo.» Num print, junto do botão **Colours**: «Do mesmo tamanho dos outros». O instalador, as licenças e o vídeo fazem-se noutras frentes.

## O que se fez

1. **A revisão de todas as telas** com o projeto de exemplo, nas três línguas, em 1920 × 1040 e em 1366 × 728, no tema claro e no escuro. Os achados estão na §53.
2. **Os ícones** (`gui/icones/`): 21 de ações, um por tipo de análise e os das gravidades, na barra, nos menus, na árvore e no Messages. O ícone do programa sai também em `instalador/erosion_rate.ico`, em nove tamanhos.
3. **O About** com a versão 1.0.0, a licença e os avisos de terceiros, e o projeto de exemplo no menu File.
4. **Os textos dos desenhos** em 2D, em 3D e nos arquivos exportados, o que fecha `DES-ROTA-NUMEROS`.
5. **O Properties sem linha cortada, a legenda com teto e os botões do mesmo tamanho.**
6. **O manual do usuário** nas duas línguas, com as figuras que mostram um desenho ou a janela principal refeitas. As que saem de uma simulação ficaram as de antes: esta máquina não tem o solver, e nelas só o lugar de alguns textos mudaria.
7. **As impressões digitais do CFD que outro computador reconhece** (`core/cfd/digital.py`): um projeto simulado no Windows abria no Linux como se os resultados fossem de outras entradas.

## Os portões

- A catraca: `PROVA`, a referência idêntica, 684 linhas de número, 291 módulos vigiados (dois novos, `core/geometria/lado_livre.py` e `core/cfd/digital.py`). A referência do Windows vem registrada neste pacote, de uma cópia à parte no computador do dono.
- A suíte no Linux: `SUITE: PASS passed=3435 failed=0 errors=0 skipped=33`, 593.0 s. No Windows: `SUITE: PASS passed=3456 failed=0 errors=0 skipped=12`, 834.9 s. Das 33 puladas do Linux, 29 pedem o solver, que esta máquina não tem.
- `VARREDURA: LIMPA arquivos=927 achados=0 nomes_proibidos=0 (lista ausente) controle_positivo=OK`; `ACERVO: 1 de 1 íntegros`; o censo: `abertos = 0`, `fechados = 32`.
- As iscas: 22, uma de cada vez; as 22 derrubam a régua.

## As medições (em `arquivos/`)

- `261226_captura_telas.py`: as telas antes e depois. As das figuras dos manuais pedem o `xvfb` em 1920 × 1000: com 1080 as janelas saem de outra altura.
- `261226_mede_propriedades.py`: as linhas do Properties mais baixas que o texto delas.
- `261226_folha_icones.py`: os ícones todos numa folha, claros e escuros.
- `261226_iscas.py`: os 22 defeitos.
- `261226_impressoes.py`: as impressões digitais de 30 casos num JSON, para comparar versões e computadores. Entre o Windows e o Linux, 85 das 210 partes exatas são iguais, e as 210 impressões se reconhecem.
- `261226_textos_componentes.py`: os nove componentes, com os traços que passam por baixo de cada texto.
