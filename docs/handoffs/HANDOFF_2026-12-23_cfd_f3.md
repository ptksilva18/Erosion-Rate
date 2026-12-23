# Handoff — Erosion Rate · 2026-12-23 (a fase CFD: a etapa F3, o escoamento)

## Estado

- PUBLICADO pelo dono em 2026-12-23 (`push_gate.ps1`): o GitHub está em `decd439`, conferido por fetch. Ele leva o pacote
  `erosion-rate-2026-12-23-cfd-f3.bundle` (`5c02e00..eda9d3a`) e o registro da catraca do Windows (`decd439`).
- LOCAIS por cima, para o próximo pacote, que sai de `decd439`: o RESULTADO do roteiro, byte a byte o que o dono mandou, e as
  confirmações. ⚠️ No PC do dono há uma cópia do RESULTADO, fora do git, em `docs\sessions\`: a parte 0 do próximo roteiro a move
  para `arquivos\` antes do `merge --ff-only`.
- As 16 leituras da D-2026-12-23-1 estão CONFIRMADAS, e todos os itens do roteiro vieram ok.
- A suíte: Linux 1782 passed + 2 skipped; Windows 1772 passed + 12 skipped, no `status.json` do dono (`roteiro_cfd_f3`; no RESULTADO a
  linha ficou por colar), igual à medida antes da entrega.
- Débitos abertos, 5: `CHOKE-GEOMETRIA`, `NORMA-APENDICE-C` (em curso), `DES-ROTA-NUMEROS`, `CFD-SONDA-MALHA` e `CFD-ESCOAMENTO-NO-TEMPO`
  (novo).

## Onde está cada coisa

- `core/disco.py`: trocar, ler e apagar um arquivo que o Windows diz em uso, insistindo. Tudo o que mexe na pasta de um caso passa por ele.
- `core/cfd/`: `comprimentos.py` e `recorte.py` (agora com a folga `FOLGA_D`), `caso_escoamento.py` (as entradas), `fluido.py`,
  `contorno.py`, `numerica.py`, `escrita_escoamento.py` (os arquivos e a impressão digital), `decomposicao.py`, `monitores.py` e
  `convergencia.py` (o andamento), `campos.py`, `ordem_celulas.py` e `faces_parede.py` (do arquivo do solver ao lugar de cada célula e de cada face), `resultado_escoamento.py` (os números e os avisos),
  `partida.py` (o escoamento levado à malha com a saída mais longe), `plano_corte.py`, `desenho_campos.py` e `cena_campos.py`.
- `execucao/`: `simular.py` (a corrida inteira), `arvore.py` (os processos que acabam juntos), `medir_processos.py`, `processadores.py`,
  `relogio.py`.
- `gui/tipos/escoamento_cfd.py` e `linhas_escoamento.py`, `gui/dialogs/cfd_escoamento.py`, `gui/graficos/escoamento_cfd.py`,
  `gui/desenhos/cores_campo.py`.

## Próximo: a F4 (a areia e a erosão por impacto)

1. Parte do escoamento gravado (`estado.ler_escoamento`, situação ATUAL, com `fim` = convergiu): os campos ficam na pasta da última
   iteração, num arquivo por campo, em binário. As partículas correm com o escoamento parado, sem mudá-lo.
2. O registro dos impactos do solver traz a velocidade de ANTES do rebote e a face certa, em série e em paralelo (medido na F0). A erosão
   de cada impacto se calcula no programa, com as equações 3.1 a 3.4 (`core/dnv/`), e não com o modelo do solver.
3. O que a norma pede (Apêndice C, C.8 a C.10): a distribuição dos diâmetros, o número de partículas, a restituição, o disco em que a
   erosão se mede. Ler as páginas do Apêndice C de novo, na imagem.
4. A conferência é com os ensaios do Apêndice E: a curva da E-1 deu na F0 entre 0.28 e 0.34 mm/ton contra 0.21 medidos, sem estudo de malha
   nem de partículas. O estudo de malha decide se os tamanhos iniciais (D-2026-12-22-4, leitura 3) bastam.
5. A dispersão turbulenta: com o passo da partícula maior que o tempo da turbulência no lugar, o solver não dispersa (medido na F0).
6. O visualizador do plano (VTK) entra aqui, para as trajetórias.

## Avisos para quem continua

- O plano que a entrada copia precisa de tubo reto depois dele (`FOLGA_D`, 2 D): colado num componente, a conta converge noutro
  escoamento, e só o aviso do atrito o denuncia (BUGS.md §42, achado 13).
- A primeira célula sai do tubo mais largo do corte (BUGS.md §42, achado 16): o y⁺ do lugar mais estreito é maior, e o teto é o dele.
- No Windows a divisão da malha não leva o contador dos passos do solver (achado 15): tudo o que se conta em passos parte de `desde`.
- Uma simulação de cada vez: duas ao mesmo tempo, cada uma com todos os núcleos, andam cerca de 30 vezes mais devagar. As réguas com o
  solver de verdade (`tests/unit/test_escoamento_de_verdade.py`) entram nisso.
- Um tê de perna cega muito curta não tem um escoamento permanente nesta conta (BUGS.md §42): não é a numérica. A simulação no tempo é da
  F5 (`CFD-ESCOAMENTO-NO-TEMPO`).
- Mudar a numérica pede repetir `arquivos/261223_todas_as_geometrias.py` e o tê fino: a malha grossa das réguas converge com relaxações
  que divergem na fina.
- A parede rugosa segue Colebrook, e não a lei do solver (achado 18): `contorno.C_COLEBROOK` e `ESCALA_KS`.
- `core/cfd/escrita_escoamento.VERSAO` sobe quando as mesmas entradas passam a dar outro escoamento.
- As figuras do manual com o escoamento saem de uma simulação de verdade (`scripts/manual_figuras.py figuras`, uns 8 minutos com 4
  núcleos): o caso fica na pasta temporária do sistema (`PASTA_TMP`), e só se simula de novo se ela sumir ou se as entradas mudarem.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md` («O escoamento do CFD»), `BUGS.md` §41 e §42,
`docs/MAPA_DEBITOS.md`.
