# Handoff — Erosion Rate · 2026-12-22 (a fase CFD: a etapa F1, a preparação do CFD)

## Estado

- O GitHub está em `ef1a165`. Por cima dele, LOCAIS, no ramo `claude/project-thread-k1wonf`: `c5e7096` (as confirmações da
  segunda verificação) e os cinco commits da F1 (o domínio, a tela, os manuais, a legenda que cortava o nome e este registro). O
  pacote sai de `ef1a165` e leva os seis: `erosion-rate-2026-12-22-cfd-f1.bundle`.
- A catraca: PROVA no Linux (90 vigiados, a referência idêntica). O Windows fica PENDENTE até o dono registrar a plataforma.
- A suíte: os números em `docs/sessions/SESSAO_2026-12-22_cfd_f1.md`.
- Débitos abertos, 3: `CHOKE-GEOMETRIA`, `NORMA-APENDICE-C` (em curso) e `DES-ROTA-NUMEROS` (novo).
- Leituras W5 pendentes: as 9 da D-2026-12-22-3, na Parte F do roteiro
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_cfd_f1.md`.

## A F0 (a prova do solver), à parte

- A parte da nuvem está feita; falta o dono rodar o kit no computador dele e mandar o relatório. O kit, o roteiro dela e o
  relatório da nuvem moram FORA do repositório, na pasta de arquivos do projeto (`erosion-rate/cfd/f0/`).
- O que a F0 já ensinou para as etapas seguintes: o registro de impacto do solver guarda a velocidade de ANTES do rebote; a
  decomposição automática do domínio não se repete de uma corrida para a outra (usar a hierárquica); um espaço no caminho da
  pasta do caso exige uma configuração própria do ambiente (a pasta do projeto do dono tem um espaço).

## Próximo

1. O RESULTADO do roteiro da F1 (o dono) e o push dele. Depois, marcar a D-2026-12-22-3 como confirmada.
2. A F2 (a malha), que depende do solver só para a conferência da malha: as superfícies exatas de cada componente, o
   escritor dos arquivos do caso, a malha estruturada em O e as camadas de parede. Ela parte de `core/cfd/recorte.py`
   (`Dominio.pecas()` e `Dominio.linha`) e pede ao usuário o que a análise não tem: o comprimento da perna cega do tê e a forma
   do cordão da solda e da sonda.
3. A região do alvo num riser é longa quando o raio é grande (17 m no exemplo, 114 diâmetros): a malha dela pode pedir um
   comprimento menor, que já se edita na janela.
4. Refazer as figuras, o Word e o PDF: `docs/handoffs/HANDOFF_2026-12-19_manuais.md`, nas duas línguas e com a tela do `xvfb` em
   1920 × 1080 (com outra altura as janelas e o 3D saem de outro tamanho).

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md` («A preparação do CFD»), `BUGS.md` §40,
`docs/MAPA_DEBITOS.md`.
