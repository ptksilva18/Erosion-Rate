# Sessão — 2026-12-18 · a persistência, o tamanho da janela de erosão e o nome da norma fora da tela

`[MODELO] Claude Opus 5.5` — um modelo só na sessão inteira.

## O pedido (a palavra do dono, na letra)

«parte de persistência, pronta? open, save, save as, icones... Sobre a DNV, acho que não podemos usar o nome dela
dento do software, janelas etc... melhor deixar sem, mas no git explicar a referencia, pq vai parecer oque é um
software da DNV, concorda?» — com um print da janela de erosão e, escrito nele, «Abrir esta janela neste tamanho».

## O que entrou

- A persistência completa (BUGS.md §5.1): a gravação atômica e a leitura estrita (`core/projeto.py`); o * das
  alterações não salvas no título e a pergunta antes de descartar em New, Open e ao fechar; o erro de gravação com
  mensagem, sem perder o arquivo anterior; o Save As com sufixo `.json`; a última pasta; o projeto pela linha de
  comando; os ícones das quatro ações e o do programa (`gui/widgets/icones.py`), com o AppUserModelID no Windows.
- A janela de erosão nasce em 57 % × 78,4 % da área útil (a regra C′, D-2026-12-18-1).
- «DNV» e «O501» fora de todo texto de tela (D-2026-12-18-2); o README cita a norma e diz que o projeto é
  independente e não afiliado, nas três línguas.
- O tradutor aceita um parâmetro de texto chamado «chave» (BUGS.md §5.2).
- A coordenação com a frente dos gráficos (ramo dela sobre `d297d30`): ela mexe nas abas centrais, em
  `_guardar_caso`, `_ao_calcular` e em 3 linhas de `novo_projeto` e `abrir_arquivo`; esta sessão mexeu no menu File,
  na barra, no título, no `closeEvent` e nos métodos de arquivo. Quem entregar depois faz o rebase.

## Os números (cada um com o comando e a saída)

```
$ python scripts/varredura.py --repositorio
VARREDURA: LIMPA arquivos=109 achados=0 nomes_proibidos=0 (lista ausente) controle_positivo=OK
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 35 vigiados · 0 mudados · 0 novos · 0 retirados · sistema linux (canônico linux) · referência 684 linhas de número (tests/baselines/gates/catraca_referencia.txt)
$ python scripts/censo_debitos.py
abertos = 11 (A:0 B:0 C:1 D:0 E:3 F:7) | fechados = 1 | sem data de medição = 0
$ python scripts/roda_suite.py coleta --saida arquivos/vigia/261218_coleta --comparar-com arquivos/vigia/coleta_frente1b/coleta.txt
COLETA: antes 111 (arquivos/vigia/coleta_frente1b/coleta.txt) · agora 147 · novos 36 · retirados 0
$ python scripts/roda_suite.py completo --saida arquivos/vigia/261218_completo_2
SUITE: PASS passed=147 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=3.0s
```

(dos 36 novos contra a coleta da 1.ª frente, 3 são da régua da catraca por sistema de 2026-12-17; 33 são desta
sessão: 17 em `test_projeto.py`, 16 em `test_persistencia.py`.)

- A catraca: PROVA registrada (só `core/projeto.py` mudou; a referência saiu idêntica). O win32 ficou pendente
  (D-2026-12-17-5); com o `sin` do Windows imitado, o `verificar` diz «difere da canônica só no último bit» (8
  números, 2 ulps) — o registro no PC do dono será aceito.
- As iscas 8 a 11 caíram e foram desfeitas por cópia, com o sha256 conferido (BUGS.md §5.2 e §5.3).
- O censo não muda: nenhum débito do mapa tratava da persistência, do tamanho da janela ou do nome da norma.

## O roteiro de tela

`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_persistencia.md` (há janela e comportamento novos na tela).
