# Handoff — Erosion Rate · 2026-12-26 (a seção da carcaça e o jato do choke)

## Estado

- Os consertos estão inteiros no código, em cima dos acabamentos (`a84fedf`). Têm um roteiro (`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-26_secao_choke.md`) e esperam o RESULTADO: as 9 leituras da D-2026-12-26-1 são W5.
- As 26 leituras da F7 (D-2026-12-25-5 e -6) estão confirmadas, com o RESULTADO completo do dono em `docs/sessions/`.
- A suíte no Linux: 3532 passaram, 4 saltadas, nenhuma falha. No computador do dono, numa cópia à parte com o código final e ainda com os manuais de antes: 3522 passaram, 12 saltadas e 2 caíram, as que conferem o apêndice das mensagens dos dois manuais do usuário, que nessa cópia não tinha a mensagem nova. Este pacote traz o apêndice, e no Linux as 56 réguas dos manuais passam com ele. A suíte inteira do Windows com os manuais novos corre no pacote do instalador e no `push_gate`. 294 módulos vigiados, e a referência da catraca idêntica: nenhum número das fórmulas da norma mudou.
- ⚠️ **A malha de um choke mudou, e os números do choke publicados com a F5 não valem** (BUGS.md §52): o escoamento no tempo tinha um jato que nenhum fluido faz. O exemplo foi simulado de novo, e os manuais trazem os números novos.
- Débitos abertos: nenhum.
- ⛔ **A F8 não**: «o F8 vamos em uma nova revisão daqui a um tempo».

## Onde está cada coisa

- As cores suaves: `core/geometria/suave.py` (as células finas) e `core/cfd/no_corte.py` (as que o plano corta fora do centro), com `faces_no_papel.py` e `papel_campo.py`.
- A parede exata e o metal da tira: `core/cfd/carcaca/tiras_no_plano.py`; nos desenhos, `core/cfd/desenho_malha.py`.
- A energia do fluido: `core/cfd/energia.py`; os avisos, `aviso.cfd.energia` e `aviso.cfd.tempo_energia`. O limite do Courant: `COURANT_MAXIMO` em `core/cfd/caso_tempo.py`.
- As camadas do obturador onde o jato as atravessa: `Formato.na_subida` (`core/cfd/choke/corpo.py`) e `obturador.py`.
- As medições: `arquivos/261226_*.py` (a lista está na sessão).

## Próximo

1. Por cima deste pacote entra o instalador com as licenças (§54, D-2026-12-26-4), que refaz o Word e o PDF dos manuais no fim. O push é um só, depois do último.
2. Conferir o RESULTADO do dono e marcar as 9 leituras confirmadas (um commit de docs, que segue no pacote seguinte).

## Avisos para quem continua

- **O choke do exemplo leva horas** (umas 6 h com 4 processos, com o Courant em 20). `scripts/manual_figuras.py` usa o que estiver simulado em `/tmp/manual_figuras/projeto_exemplo_cfd/`: guarde essa pasta, e não rode as figuras sem ela.
- **Os monitores não chegam para julgar um escoamento no tempo**: com o jato de 300 m/s, a queda de pressão e a tensão média assentavam. Olhe também a energia (`numeros.energia`) e o menor e o maior de cada campo (`postProcessing/velocityRange`).
- **Um processo ao lado do solver, mesmo com pouca prioridade, faz a conta em paralelo parar quase toda** numa máquina com tantos processos quanto núcleos: cada passo passou de 1 s a 44 s.
- **Uma cor suave onde o plano corta as células nunca se tira do valor do centro**: o centro está fora do plano. `no_corte.py` dá o campo do espaço.
- **Um erro dentro de um gesto derruba agora a régua** em que acontece (`tests/conftest.py`): se uma régua de tela cair sem razão à vista, leia o rasto que ela mostra.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §52 e §53, `docs/MAPA_DEBITOS.md`.
