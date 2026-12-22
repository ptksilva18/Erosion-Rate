# Handoff — Erosion Rate · 2026-12-22 (a fase CFD: a etapa F1, a preparação do CFD)

## Estado

- PUBLICADO pelo dono em 2026-12-22 (`push_gate.ps1`): o GitHub está em `736f065`, conferido por fetch. Ele leva o pacote
  `erosion-rate-2026-12-22-cfd-f1.bundle` (`ef1a165..b536ba8`) e o registro da catraca do Windows (`736f065`).
- LOCAIS por cima, no ramo `claude/project-thread-k1wonf`, para o próximo pacote, que sai de `736f065`: o RESULTADO do roteiro
  (`056f2a3`, byte a byte o que o dono mandou) e estas confirmações. ⚠️ No PC do dono há uma cópia do RESULTADO, fora do git, em
  `docs\sessions\`: a parte 0 do próximo roteiro a move para `arquivos\` antes do `merge --ff-only`.
- A catraca OK nos dois sistemas (90 vigiados). A suíte no Windows, em `736f065` (o `status.json` do dono):
  `SUITE: PASS passed=1064 failed=0 errors=0 skipped=2`; no Linux, 1066 passed (`docs/sessions/SESSAO_2026-12-22_cfd_f1.md`).
- Débitos abertos, 3: `CHOKE-GEOMETRIA`, `NORMA-APENDICE-C` (em curso) e `DES-ROTA-NUMEROS` (novo).
- As 9 leituras da D-2026-12-22-3 estão CONFIRMADAS. Nenhuma leitura W5 pendente.

## A F0 (a prova do solver): FECHADA, 2026-12-22

- No computador do dono (Windows 11, 10 núcleos): 12 medidas, 0 falhas, em 29 minutos. O kit, o roteiro e os relatórios moram FORA
  do repositório, na pasta de arquivos do projeto (`erosion-rate/cfd/f0/`; o kit que vale é o `f0-kit-2026-12-22c.zip`).
- O que ela ensinou para as etapas seguintes:
  - o registro de impacto do solver guarda a velocidade de ANTES do rebote, nos dois sistemas (F4);
  - a decomposição automática do domínio não se repete de uma corrida para a outra: usar a hierárquica (F3);
  - o ambiente se monta por sistema (F3). No Windows, um espaço no caminho (`Program Files`, `Erosion Rate`) é aceito sem nada; a
    variável que troca o dicionário de controle derruba a biblioteca do solver ao carregar. No Linux é o contrário: sem ela, um
    espaço no caminho para todo utilitário. As variáveis herdadas de outra versão do solver saem do ambiente;
  - o número de processos não se fixa (F3): na malha de 1.947.680 células, 10 processos levaram 4,64 s por iteração e 20 levaram
    8,68 s; menos de 10 ainda não se mediu nela, e 4 processos numa máquina da nuvem levaram 3,37 s;
  - o caso roda num disco rápido, e só os resultados vão para o lado do projeto (F3, D8): o disco do projeto grava 18 arquivos
    pequenos por segundo, o outro 287;
  - a média da erosão num disco de 0,1·D pede várias faces da parede dentro dele (F2 e F4): na malha média da F0 o raio do disco
    (4,9 mm) era menor que a distância entre as faces do lado de fora da curva (5,5 mm), e a média saiu igual ao pico.

## Próximo

1. A F2 (a malha): as superfícies exatas de cada componente, o escritor dos arquivos do caso, a malha estruturada em O e as
   camadas de parede. Ela parte de `core/cfd/recorte.py` (`Dominio.pecas()` e `Dominio.linha`) e pede ao usuário o que a análise
   não tem: o comprimento da perna cega do tê e a forma do cordão da solda e da sonda.
2. O próximo pacote sai de `736f065` e leva os commits locais acima.
3. A região do alvo num riser é longa quando o raio é grande (17 m no exemplo, 114 diâmetros): a malha dela pode pedir um
   comprimento menor, que já se edita na janela.
4. Refazer as figuras, o Word e o PDF: `docs/handoffs/HANDOFF_2026-12-19_manuais.md`, nas duas línguas e com a tela do `xvfb` em
   1920 × 1080 (com outra altura as janelas e o 3D saem de outro tamanho).

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md` («A preparação do CFD»), `BUGS.md` §40,
`docs/MAPA_DEBITOS.md`.
