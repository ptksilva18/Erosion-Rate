# Handoff — Erosion Rate · 2026-12-22 (a fase CFD: a etapa F2, a malha)

## Estado

- PUBLICADO pelo dono em 2026-12-22 (`push_gate.ps1`): o GitHub está em `5c02e00`, conferido por fetch. Ele leva o pacote
  `erosion-rate-2026-12-22-cfd-f2.bundle` (`736f065..6c6e9a5`) e o registro da catraca do Windows (`5c02e00`).
- LOCAIS por cima, para o próximo pacote, que sai de `5c02e00`: o RESULTADO do roteiro, byte a byte o que o dono mandou, e as
  confirmações. ⚠️ No PC do dono há uma cópia do RESULTADO, fora do git, em `docs\sessions\`: a parte 0 do próximo roteiro a move
  para `arquivos\` antes do `merge --ff-only`.
- As 13 leituras da D-2026-12-22-4 estão CONFIRMADAS. No RESULTADO ficou sem marca o primeiro item da Parte D (os números da malha
  do tê): eles foram medidos no computador do dono antes da entrega, e os itens seguintes, a geração e os desenhos do mesmo tê, vieram
  ok.
- A suíte: Linux 1458 passed; Windows 1451 passed + 7 skipped, no `status.json` do dono (`roteiro_cfd_f2`), igual à medida antes da
  entrega.
- Débitos abertos, 4: `CHOKE-GEOMETRIA`, `NORMA-APENDICE-C` (em curso), `DES-ROTA-NUMEROS` e `CFD-SONDA-MALHA` (novo).

## Onde está cada coisa

- `core/cfd/`: `caso_malha.py` (as entradas), `projeto_malha.py` (as entradas viram a malha), `malha_tubo.py` e `esquadria.py` com
  `pernas.py` (o tê), `cordao.py` (a solda), `malha_bloco.py` (os pontos e a impressão digital), `caso_disco.py` (os arquivos do caso
  e o registro), `qualidade.py` (o relatório do verificador), `desenho_malha*.py` e `cena_malha.py` (os desenhos).
- `execucao/`: `ambiente.py` (achar o solver e o ambiente dele), `processo.py` (rodar e parar), `pastas.py` (de quem é a pasta e a
  troca), `gerar_malha.py` (os cinco passos), `prova.py` (o teste da instalação), `estado.py` (em que pé está a malha do disco).
- `gui/tipos/malha_cfd.py` e `gui/servico_cfd.py` (o trabalho de fundo), `gui/dialogs/cfd_malha.py` e `ambiente_cfd.py`.

## Próximo: a F3 (o escoamento)

1. Parte da malha gravada (`caso_disco`, `estado.ATUAL`) e do mesmo serviço de fundo; `execucao/processo.py` roda um utilitário
   serial, e o paralelo (o `mpiexec` no Windows, o `mpirun` no Linux) entra ali.
2. A entrada copia o escoamento de um plano a 5·D dela (D-2026-12-22-3). Esse plano pode cair numa zona em que as seções da malha
   vão inclinadas (perto de um tê ou de um cordão): amostrar com interpolação, e não face a face.
3. A decomposição é a hierárquica (a automática não se repete de uma corrida para a outra). O número de processos se propõe por uma
   medida curta e se edita; nada fixo.
4. Poucos arquivos no disco: campos binários, o gravador que junta os processos num arquivo e poucas gravações. Medir em cada disco:
   na F0, um gravava 18 arquivos pequenos por segundo e o outro 287.
5. A tela mostra os resíduos e um campo; o visualizador do plano (VTK) entra quando houver campo para ver. ⛔ biblioteca GPL nova
   (D3); a licença do repositório é uma escolha do dono, antes de distribuir.
6. O teste de refluxo na saída decide se os 10·D bastam (D-2026-12-22-3, leitura 4), e o estudo de malha diz se os tamanhos iniciais
   bastam (D-2026-12-22-4, leitura 3): a altura da primeira célula contra o grão é um conflito da própria norma, a tratar ali.

## Avisos para quem continua

- O solver do contêiner: os pacotes da v2606 para Linux, na pasta usual deles (`execucao/ambiente.py` a lista). Sem ele, as réguas com o solver de verdade
  se pulam, e as com o solver imitado rodam.
- Parar a primeira geração de um projeto deixa uma pasta `<projeto>_cfd` vazia.
- O programa não confere se a perna cega de um tê cruza outro trecho da rota.
- As figuras, o Word e o PDF: `docs/handoffs/HANDOFF_2026-12-19_manuais.md`, nas duas línguas, com a tela do `xvfb` em 1920 × 1080.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md` («A malha do CFD»), `BUGS.md` §40 e §41,
`docs/MAPA_DEBITOS.md`.
