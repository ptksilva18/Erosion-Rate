# Handoff — Erosion Rate · 2026-12-24 (a fase CFD, etapa F5, segunda parte: o fluido que se comprime)

## Estado

- O GitHub está em `dbb2dde` (a F4, publicada pelo dono em 2026-12-23). O pacote desta parte sai dele e traz também o do ricochete e o do escoamento no tempo, que ainda não se publicaram: `erosion-rate-2026-12-24-cfd-compressivel.bundle`. O dono pode fazer os três roteiros de uma vez, com uma suíte e um push.
- O roteiro voltou todo ok (`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_cfd_compressivel_RESULTADO.md`), e as 10 leituras da D-2026-12-24-3 estão CONFIRMADAS. O push dos três juntos foi recusado por uma régua do parar no Windows, e o que se fez está em `HANDOFF_2026-12-24_parar_windows.md`.
- A suíte: no Linux, 2459 passed + 2 skipped; no Windows, no computador do dono, 2449 passed + 12 skipped, com os mesmos arquivos.
- Débitos abertos, 4: `CHOKE-GEOMETRIA`, `NORMA-APENDICE-C` (em curso), `DES-ROTA-NUMEROS` e `CFD-SONDA-MALHA`.

## Onde está cada coisa

- `core/cfd/mistura_compressivel.py` (a equação de estado, a energia, o som, a vazão que cabe), `em_uma_dimensao.py` (o tubo com atrito), `partida_compressivel.py` (de onde a simulação parte e os avisos),
  `numerica_compressivel.py` (o permanente) e `numerica_compressivel_no_tempo.py` (no tempo, com a saída que deixa o som sair).
- `core/cfd/fluido.py` decide se o fluido é o que se comprime e recusa a vazão que não cabe; `caso_escoamento.py` tem as entradas.
- A areia: a densidade de cada célula em `core/cfd/meio_do_grao.py`, e a do lugar do grão em `trajetoria.py`.
- Na tela: o grupo **Fluid** da página **Flow** (`gui/dialogs/cfd_escoamento.py`), as linhas dos resultados e a energia no gráfico dos resíduos.
- As réguas: `tests/unit/test_cfd_mistura_compressivel.py`, `test_cfd_compressivel.py`, `test_execucao_compressivel.py`, `test_cfd_trajetoria_compressivel.py`, `test_janela_cfd_compressivel.py`, e, com o solver de verdade,
  `test_compressivel_de_verdade.py`.
- As medições: `arquivos/261224_iscas_compressivel.py` (as iscas) e `arquivos/261224_areia_que_comprime.py` (o exemplo com a densidade constante e com a que muda) e `arquivos/261224_te_que_comprime.py` (o tê no tempo).

## Próximo: a terceira parte da F5, a sonda na malha (`CFD-SONDA-MALHA`)

A análise de erosão não tem as medidas da sonda: o diâmetro, quanto ela entra no tubo, a forma da ponta. São entradas novas da preparação do CFD. Um cilindro que atravessa um tubo não cabe na malha de um tubo só: a malha tem de abrir em volta dele. Depois, o
choke (`CHOKE-GEOMETRIA`), sempre no tempo (C.4), e a vista 3D de todos os componentes.

## Avisos para quem continua

- **A forma transônica do solver diverge** a Mach 0.35 e acima dele, com qualquer relaxação da pressão que se tentou: não a ligar.
- As relaxações da densidade, 0.05, e da pressão, 0.3, fazem falta as duas num tê cego (BUGS.md §47).
- A versão usada do solver lê a pressão de dois instantes antes, se a acha, e quebra: na partida no tempo grava-se só a de um.
- A saída no tempo tem de descontar a inclinação que o atrito põe na pressão. Sem isso ela trata um tubo em regime como uma onda, e empurra o escoamento.
- O volume do líquido não some: em toda conta com a densidade entra 1/ρ = R·T/P + b, e não a lei do gás ideal.
- Quem mexer nos grãos corra `test_cfd_trajetoria_compressivel.py`: a deriva da turbulência num fluido de densidade variável tem a parte de grad(ln ρ), e sem ela os grãos que seguem o fluido juntam-se onde ele é leve.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md` («O fluido que se comprime no CFD»), `BUGS.md` §46 e §47, `docs/MAPA_DEBITOS.md`.
