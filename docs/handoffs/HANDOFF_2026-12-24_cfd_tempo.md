# Handoff — Erosion Rate · 2026-12-24 (a fase CFD, etapa F5, primeira parte: o escoamento que muda no tempo e a areia nele)

## Estado

- O GitHub está em `dbb2dde` (a F4, publicada pelo dono em 2026-12-23). O pacote desta etapa sai dele e traz também o do ricochete, que ainda não se publicou: `erosion-rate-2026-12-24-cfd-tempo.bundle`. O dono pode fazer os dois roteiros de uma vez, com uma suíte e um push.
- O roteiro voltou todo ok (`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_cfd_tempo_RESULTADO.md`), e as 11 leituras da D-2026-12-24-2 estão CONFIRMADAS. À espera do dono: o push pelo `push_gate.ps1`, com os outros dois, no pacote do que se comprime.
- A suíte: no Linux, 2403 passed + 2 skipped; no Windows, no computador do dono, 2393 passed + 12 skipped, com os mesmos arquivos.
- Débitos abertos, 4: `CHOKE-GEOMETRIA`, `NORMA-APENDICE-C` (em curso), `DES-ROTA-NUMEROS` e `CFD-SONDA-MALHA`. Fechou `CFD-ESCOAMENTO-NO-TEMPO`.

## Onde está cada coisa

- `core/cfd/caso_tempo.py` (as entradas), `numerica_no_tempo.py` (os esquemas e o passo), `escrita_tempo.py` (os arquivos e os quadros), `media_no_tempo.py` (o corte do começo e o erro de uma média),
  `assentou_no_tempo.py` (quando a corrida acaba), `tempo_disco.py` (o registro dela e os avisos), `trajetoria_no_tempo.py` (os grãos de quadro em quadro), `erro_da_janela.py` (os dez pedaços),
  `instantes_corte.py` (o corte pelo eixo em cada instante).
- `execucao/simular_tempo.py`: a corrida, os quadros que se apagam, parar e continuar; `corrida_solver.py`: o que ela tem em comum com a do permanente; `meio_gravado.py`: os quadros prontos para os grãos.
- Na tela: `gui/dialogs/cfd_tempo.py` (a página **No tempo**), `gui/tipos/tempo_cfd.py` e `linhas_tempo.py` (as linhas dos resultados), `gui/graficos/tempo_cfd.py` (os dois monitores), `gui/leitor_instantes.py`,
  `gui/desenhos/vista_instantes.py` e `barra_instantes.py` (a velocidade em cada instante, a média e a oscilação).
- No disco, um caso guarda o escoamento no tempo em `no_tempo/`, ao lado do permanente, com a malha partilhada por ligações: o permanente não se toca.
- As réguas usam um solver imitado (`tests/solver_no_tempo.py`); as de `tests/unit/test_tempo_de_verdade.py`, o de verdade, onde há um.
- As medições: `arquivos/261224_*.py` e as iscas, `arquivos/261224_iscas_tempo.py`.

## Próximo: a segunda parte da F5, o caminho compressível

O Mach já sai com aviso desde a F3 (`core/cfd/fluido.py`). A mistura homogênea com gás ideal e líquido incompressível é a equação de Noble e Abel, 1/ρ = x·R·T/p + (1 − x)/ρ_l, e o solver da versão usada escreve-a com a
equação de estado que ele tem, com os coeficientes certos. Provas a fazer: um bocal com a solução exata, em gás ideal e na mistura. Depois, a sonda na malha (`CFD-SONDA-MALHA`), que pede as medidas dela, e o choke
(`CHOKE-GEOMETRIA`), sempre no tempo (C.4).

## Avisos para quem continua

- **Um escoamento quieto pode ainda não ter acordado.** Nenhuma conta sobre os monitores o diz: por isso há um começo que nunca conta. Quem mudar os valores de início mede antes no tê de perna curta (BUGS.md §46).
- Uma parada decidida por «o erro já é pequeno» tende a acabar nos trechos quietos. A janela longa é o que protege dela; encurtá-la traz o defeito de volta.
- Um escoamento que já parou ainda desliza um nada, e a regra do corte, sozinha, nunca o daria por assentado (`media_no_tempo.parado`). As réguas com o solver imitado não o viam: quem mexer no fim da corrida corre também as de
  `test_tempo_de_verdade.py`.
- Os quadros da janela têm de estar todos no disco para a areia: quem mexer em `simular_tempo.py` corra as réguas de parar, continuar e aumentar a janela.
- O resultado da areia é o mesmo ao bit com qualquer número de processos, também no tempo: o instante de partida é do grão, pelo número dele.
- Uma conta em paralelo do solver fica dezenas de vezes mais lenta com outra a ocupar os núcleos.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md` («O escoamento no tempo»), `BUGS.md` §42 a §46, `docs/MAPA_DEBITOS.md`.
