# Sessão 2026-12-23 — a fase CFD: a etapa F4, a areia e a erosão por impacto (D-2026-12-23-2, BUGS.md §43 e §44)

## O ponto de partida

GitHub `decd439` (a F3, publicada pelo dono) e dois commits locais de documentos por cima: `1db94fd`, o RESULTADO do roteiro da F3, byte a
byte, e `f2b4436`, as 16 leituras confirmadas. A suíte de partida, no Linux: `SUITE: PASS passed=1782 skipped=2`.

O dono perguntou o que é primordial na erosão por CFD e se o que separa um material dúctil de um frágil não seriam as restituições
(2026-12-23 10:52 e 10:55 UTC). A resposta medida foi publicada na conversa: as restituições pesam muito e ficaram editáveis, com os valores da
norma no começo; quem separa os dois materiais na norma é a F(α).

## O que se fez

1. Um erro da F3 consertado, num commit só dele: o escoamento de partida não se resolvia num corte comprido.
2. O domínio (`core/cfd/`): de onde cada grão parte, o choque levado à face certa, a erosão dele com `core/dnv/`, a média num disco com o
   erro estatístico, os pontos de maior erosão, quando o pico assentou, as malhas do estudo e a conta de Roache, as trajetórias e o registro.
3. O que roda fora do programa (`execucao/`): as rodadas de partículas em paralelo, com o andamento lido enquanto o solver roda; parar,
   continuar, medir de novo sem simular; e o estudo de malha, que faz a cadeia inteira em duas malhas mais grossas.
4. A tela: as abas **Sand** e **Erosion**, o mapa e as trajetórias em 3D, três gráficos, a seção da Results e o relatório em PDF ou HTML.
5. Os manuais, nas duas línguas: a Seção 25 do manual do usuário e a 26 do técnico, com as figuras, as capturas, o Word e o PDF.
6. A validação contra os ensaios do Apêndice E, com os estudos de malha e de partículas de cada um. Ela mostrou o defeito mais grave da etapa: o
   grão que encosta na parede parava ali. O programa agora lhe dá o fluido que o centro de um grão de verdade encontra
   (`core/cfd/fluido_do_grao.py`), e o pico deixou de depender da primeira célula. Os achados da sessão: BUGS.md §43.
7. A comparação com ensaios publicados, pedida pelo dono («era de se esperar essa diferença... consegue ver com artigos? seria uma comparação válida»), com os
   dois artigos que ele pôs na pasta: o de Solnordal e outros (2015) e o de Vieira e outros (2016). Ela mostrou também um limite da fórmula da
   norma para curvas com gás leve e devagar, que a análise de erosão agora avisa (D-2026-12-23-3, BUGS.md §44), num commit só dele.
8. A quina viva: ao conferir a captura do exemplo, o maior desgaste da redução era uma faixa da largura de uma célula, que mudava com a malha. As duas
   causas estavam na conta do solver junto da quina, e o programa faz agora a dele (`core/cfd/quinas.py` e `aceleracao.py`), num commit só dele, com a malha
   apertada junto das bocas do cone (BUGS.md §43, 21 e 22). Os ensaios comparados são de curvas, que não têm quina: nada mudou neles.
9. A areia que corre pelo fundo de um tubo deitado: os ensaios de Kesana mostraram que a conta dá ali 0.3 vez o medido, e o único aviso que saía dizia o contrário.
   O programa mede agora quanto da areia chega assim, e avisa (`core/cfd/areia_no_fundo.py`; BUGS.md §43, 24).
10. A suíte no computador do dono, antes de entregar, mostrou que parar o solver no Windows voltava cedo demais (BUGS.md §43, 23): consertado num
   commit só dele. O vigia da suíte também podia encerrar lá um processo alheio (BUGS.md §43, 25).
11. O gráfico ao longo do tubo, visto na página do manual: a linha da fórmula, 17 vezes acima no exemplo, achatava as curvas do CFD (BUGS.md §43, 26). Consertado num
   commit só dele.
12. A barra de estado, vista no computador do dono ao ler os valores do roteiro: ela ficava vazia antes da primeira iteração do solver, e no começo de uma rodada ainda dizia
    a de antes (BUGS.md §43, 27). Consertado num commit só dele. A última suíte no Linux mostrou também uma régua do vigia que lia a linha de comando de um processo
    antes de ele a ter: a régua agora espera por ele.

## O que entrou, por commit

1. `docs: record the owner's CFD flow UI run` e `docs: record the confirmed CFD flow readings` (`1db94fd`, `f2b4436`): o RESULTADO da F3 e as 16 leituras
   confirmadas.
2. `fix(cfd): solve the starting flow with the solver of the pressure` (`69da077`): o erro da F3.
3. `feat(dnv): warn when the bend formula discounts sand that does hit the bend` (`6a8e95c`): o aviso da D-2026-12-23-3.
4. `feat(cfd): sand grains on the computed flow and the erosion of each impact` (`e0ac7eb`): `core/`, os textos nas três línguas e a PROVA da catraca.
5. `feat(execution): run the sand rounds and the mesh study without a terminal` (`d6cbf07`): `execucao/`, com as réguas do solver de verdade.
6. `feat(gui): compute the sand erosion from the CFD setup analysis` (`b019e04`): a janela, os desenhos, os gráficos e o relatório. No Windows, a suíte neste
   commit dá 2073 passed e 4 failed: 3 dos manuais, que entram adiante, e a da parada (o commit `505f616` a conserta).
7. `fix(cfd): do not throw the sand onto the wall before a sharp edge` (`8e06139`) e `fix(cfd): refine the mesh along the pipe next to the mouths of a cone` (`826691f`):
   a quina viva. As malhas das reduções da F2 mudam aqui.
8. `fix(cfd): keep the average around the pipe below the highest value` (`15d0c98`) e `fix(execution): wait for the last solver process to end after a stop on Windows`
   (`505f616`).
9. `feat(cfd): warn when the sand reaches the target along the bottom of the pipe` (`9f391b2`): o aviso da areia no fundo. No Windows, a suíte neste commit dá 2144 passed e
   3 failed, as dos manuais.
10. `fix(scripts): never kill a process that took the number of a finished one` (`7546095`) e `fix(gui): keep the CFD erosion curves readable under a much higher empirical
    value` (`e8b39eb`).
11. `docs(manual): add the CFD erosion to both manuals` (`a917505`): com ele a suíte passa inteira.
12. `fix(gui): say the step in the status bar until the solver reports progress` (`f491dab`) e `test: wait for the sleeping process to start before reading its command
    line` (`31e16b1`).
13. `docs: record the fourth step of the CFD phase`: este registro.

## As medições

- `arquivos/261223_valida_ensaios.py`: o CFD contra os ensaios do Apêndice E, de Solnordal, de Vieira e de Kesana, com o estudo de malha de cada um. Os últimos rodaram no
  computador do dono (`arquivos\valida_f4\`).
- `arquivos/261223_correcao_grao_curva.py`: a fórmula da norma para curvas contra os mesmos ensaios.
- `arquivos/261223_iscas_areia.py`: as 180 iscas, 172 da §43 e 8 da §44, uma de cada vez, numa cópia do repositório.
- `arquivos/261223_leituras_roteiro_areia.py`: os valores do roteiro, lidos da janela principal com o solver de verdade, no computador do dono.

## Os números

```
$ python scripts/roda_suite.py completo --saida arquivos/vigia/f4_final2
SUITE: PASS passed=2164 failed=0 errors=0 skipped=2 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 150 vigiados · 0 mudados · 0 novos · 0 retirados · referência 684 linhas de número
$ python scripts/censo_debitos.py
abertos = 6 (A:0 B:0 C:1 D:0 E:0 F:5) | fechados = 26 | sem data de medição = 0
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
```

No Windows, no computador do dono, antes de entregar (uma cópia do repositório em `arquivos\prova_f4e`, no commit `31e16b1`; o repositório dele não se tocou):

```
CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 150 vigiados · referência 684 linhas de número
SUITE: PASS passed=2154 failed=0 errors=0 skipped=12 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0
```

- Os 2 pulados no Linux são só do Windows. Os 12 do Windows: 7 do ambiente e dos arquivos do solver do Linux, 2 de permissões POSIX, 2 de
  encerrar à força (lá, terminar já é à força) e 1 que não vale numa continuação.
- As réguas com o solver de verdade rodaram nos dois, com a v2606.
- O exemplo dos manuais, da janela principal e com o solver de verdade, no computador do dono (o código do commit `9f391b2`): a malha de 734976 células em 12 s; o escoamento em 861 s,
  com 10 processos, convergido na iteração 350; a erosão em 755 s, em 3 rodadas, com 0.01843 mm/ton ± 4.891 %; o estudo de malha em 922 s: 0.018, 0.019 e 0.021 mm/ton e incerteza de
  1.718 %. No Linux o mesmo pico deu 0.0179 ± 5.0 %. Os valores que o roteiro pede saem daqui.

## O que ficou

- Abertos, 6: `CHOKE-GEOMETRIA`, `NORMA-APENDICE-C` (em curso), `DES-ROTA-NUMEROS`, `CFD-SONDA-MALHA`, `CFD-ESCOAMENTO-NO-TEMPO` e `CFD-RICOCHETE` (novo: o ricochete igual em
  todo choque, a causa mais provável dos quatro ensaios fora do fator 2).
- A W5: as 21 leituras da D-2026-12-23-2 e a da D-2026-12-23-3, na Parte F do roteiro `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-23_cfd_f4.md`.
- Os ensaios que ainda rodam no computador do dono (o E-3, os da E-4 e os outros de Vieira e de Kesana) servem à etapa seguinte.
- A etapa seguinte: o ricochete, escolhida pelo dono ao aceitar o limite; depois, a F5.
