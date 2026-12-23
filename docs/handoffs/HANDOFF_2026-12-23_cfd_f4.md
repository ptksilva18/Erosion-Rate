# Handoff — Erosion Rate · 2026-12-23 (a fase CFD: a etapa F4, a areia e a erosão por impacto)

## Estado

- O GitHub está em `decd439` (a F3, publicada pelo dono). O pacote `erosion-rate-2026-12-23-cfd-f4.bundle` (os 18 commits de `decd439` à ponta do ramo
  `claude/project-thread-k1wonf`) espera o roteiro e o push dele. Ele leva também o RESULTADO da F3, byte a byte, e as 16 confirmações.
- ⚠️ No PC do dono há uma cópia solta do RESULTADO da F3 em `docs\sessions\`: a parte 0 do roteiro a move para `arquivos\` antes do
  `merge --ff-only`.
- As 21 leituras da D-2026-12-23-2 e a da D-2026-12-23-3 estão POR CONFIRMAR (a parte F do roteiro).
- A suíte: no Linux, `SUITE: PASS passed=2164 failed=0 errors=0 skipped=2`; no Windows, medida no computador do dono antes de entregar, `SUITE: PASS passed=2154 failed=0 errors=0 skipped=12`.
- Débitos abertos, 6: `CHOKE-GEOMETRIA`, `NORMA-APENDICE-C` (em curso, com a F4 feita), `DES-ROTA-NUMEROS`, `CFD-SONDA-MALHA`,
  `CFD-ESCOAMENTO-NO-TEMPO` e `CFD-RICOCHETE`, o que nasceu aqui.
- O critério do plano (o CFD dentro do fator 2 do medido) NÃO se cumpre em quatro dos oito ensaios comparados: para cima no E-2 e no de Solnordal, para baixo nos dois de
  Kesana. O dono escolheu entregar com o limite avisado, e o ricochete melhor vem a seguir.
- A fórmula da norma para curvas dá dezenas de vezes menos que o medido com gás leve e devagar (D-2026-12-23-3, BUGS.md §44): a análise de erosão avisa, e
  a conta continua a da norma.

## Onde está cada coisa

- `core/cfd/`: `caso_areia.py` (as entradas), `gravidade.py`, `injecao_areia.py` (de onde cada grão parte), `escrita_areia.py` (os
  arquivos do solver e a impressão digital dos choques), `fluido_do_grao.py` (o escoamento que o centro
  do grão encontra junto da parede), `quinas.py` e `aceleracao.py` (a quina viva da parede), `superficie.py` e `impactos.py` (do registro do solver ao choque na face certa),
  `erosao_impacto.py` (o que cada choque tira, com `core/dnv/`), `disco_erosao.py` (a média no disco e o erro), `pontos_erosao.py`,
  `estudo_particulas.py`, `estudo_malha.py`, `areia_no_fundo.py` (a areia que chega pelo fundo do tubo), `resultado_areia.py` (tudo junto e os avisos), `conferencia_erosao.py`, `erosao_disco.py` (o
  registro), `trajetorias.py` e `cena_erosao.py`.
- `execucao/`: `simular_areia.py` (as rodadas) e `estudar_malha.py` (as três malhas).
- `gui/tipos/erosao_cfd.py` e `linhas_areia.py`, `gui/dialogs/cfd_areia.py`, `gui/graficos/erosao_cfd.py`, `gui/relatorio_cfd.py`; os textos em
  `idiomas/{pt,en,es}_areia.py`.
- As medições: `arquivos/261223_valida_ensaios.py` (o CFD contra os ensaios do Apêndice E e dos dois artigos), `261223_iscas_areia.py` (as iscas) e
  `261223_leituras_roteiro_areia.py` (os valores do roteiro). `261223_correcao_grao_curva.py`: a fórmula da curva contra todos os ensaios.
- `core/dnv/parada_grao.py` (a distância de parada de um grão) e `curva.avisos_da_correcao` (o aviso da §44).

## Próximo: o ricochete (`CFD-RICOCHETE`), e depois a F5 do plano

O ricochete que muda com o ângulo e tem acaso, pela literatura (Grant e Tabakoff, 1975; Sommerfeld e Huber, 1999) e nunca por ajuste a um ensaio. Ele tem dois
lados a acertar: o liso junta a areia numa faixa da curva (E-2 e Solnordal, de 3.5 a 4.1 vezes o medido) e a deixa no fundo de um tubo deitado (os de Kesana,
0.3 vez). O
solver não o tem: pede as trajetórias calculadas pelo programa, no escoamento e na malha que ele já tem. Os ensaios publicados num cotovelo igual
(Solnordal, Wong e Boulanger, 2015; Vieira e outros, 2016) já estão no script da validação, e os artigos, na pasta `arquivos\` do dono. A conta de retas sem fluido
(BUGS.md §43) diz em segundos o que um ricochete muda.

Depois, a F5. O choke inteiro: as dimensões da gaiola, o desenho e o CFD dele no tempo; o escoamento no tempo para os outros componentes
(`CFD-ESCOAMENTO-NO-TEMPO`); o caminho compressível quando o Mach pedir; e a sonda dentro da malha (`CFD-SONDA-MALHA`), que pede as medidas
dela. Ler de novo, na imagem da página, a C.3 e a C.4 do Apêndice C.

## Avisos para quem continua

- As restituições pesam mais que todo o resto do modelo na curva da E-1 (BUGS.md §43). ⛔ Ajustá-las para um ensaio.
- A comparação de duas erosões só vale com o mesmo disco e com o pico assentado nas duas: olhe o erro estatístico antes de ler uma diferença.
- O solver faz bater o CENTRO do grão. Os campos que ele lê NÃO são os do escoamento: são os de `fluido_do_grao.py`. Sem isso os grãos param na
  parede de um tubo comprido, e o pico depende da primeira célula (BUGS.md §43, 13).
- Numa malha com quina viva, a aceleração do fluido nas forças do grão é a do programa (`aceleracao.py`), posta num campo com o nome que o solver procura. Outra
  versão do solver pode mudar esse nome: `test_numa_reducao_as_forcas_usam_a_aceleracao_do_programa` cai se isso acontecer.
- Uma parede com a velocidade escrita como VALOR é, para o solver das partículas, uma parede que anda: ele a soma no rebote. Por isso ela vai como
  o gradiente. Quem mexer em `escrever_fluido` corra `tests/unit/test_areia_de_verdade.py` com o solver instalado.
- As partículas de uma rodada são as seguintes da sequência de Halton. Quem mudar `injecao_areia.py`, `fluido_do_grao.py`, `quinas.py` ou `aceleracao.py` sobe `escrita_areia.VERSAO`; quem mudar a
  medida, `resultado_areia.VERSAO`.
- A memória do solver das partículas é constante no Linux por causa de `execucao/processo.NA_MEMORIA`, e a dos choques, porque eles vão para o disco a
  cada 15 passos. Com 2 milhões de células, um processo usa 2.5 GB.
- A segunda vista 3D de um processo precisa de `dividir_opengl()` ANTES da `QApplication`, também num script que abra a janela.
- No Windows, o solver em paralelo é aberto por um serviço do MPI: a prioridade do programa não passa para ele.
- As figuras dos manuais com a erosão saem de uma conta de verdade (`scripts/manual_figuras.py figuras`): o caso e as duas malhas do estudo ficam
  na pasta temporária do sistema (`PASTA_TMP`), e só se refazem se ela sumir ou se as entradas mudarem.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md` («A areia e a erosão do CFD»), `BUGS.md` §41 a §44,
`docs/MAPA_DEBITOS.md`.
