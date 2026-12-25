# Sessão 2026-12-24 — a fase CFD, o fim da etapa F5: a sonda e o choke no CFD, e a vista 3D dos componentes (D-2026-12-24-4, BUGS.md §49)

## O ponto de partida

O ramo `claude/project-thread-k1wonf` em `b4bf8bb`: o ricochete, o escoamento no tempo, o fluido que se comprime e o conserto do parar no Windows, com os três roteiros feitos pelo dono e as 32 leituras confirmadas. Os quatro publicados por ele no meio desta sessão: o GitHub está em `b4bf8bb`.

Do plano que o dono aceitou faltavam três partes da F5: a sonda na malha (`CFD-SONDA-MALHA`), o choke (`CHOKE-GEOMETRIA`, sempre no tempo) e a vista 3D de cada componente. Ele pediu que não se encadeasse outra etapa: «quando terminar a F5, espere por favor, engatilhamos uma atras da outra.
tenho tres roteiros agora e não sei por qual começar». As três partes entram por isso num pacote só, com um roteiro só, e a F6 espera a palavra dele.

## O que se fez

1. **A sonda**: a haste como um cilindro cortado (`core/cfd/haste.py`), as células em volta dela numa malha que se abre para a deixar passar (`core/cfd/sonda/`), a parede exata que o grão encontra, e a perda média na face da ponta com a captura (`erosao_na_ponta.py`).
2. **O choke**: as medidas do fabricante, sem valor sugerido (`caso_choke.py`, `guarnicao.py`), a malha do corpo, da gaiola, das janelas e do obturador numa peça só (`core/cfd/choke/`), a passagem mais estreita nas janelas, também com o fluido que se comprime, e a erosão de cada parte (`erosao_por_parte.py`).
3. **O que as duas têm em comum**: as células que não são de tubo nenhum (`core/cfd/avulsas/`) e a malha qualquer dada pelas faces, em tetraedros, com as medidas de qualidade e o gradiente do solver (`core/cfd/livre/`).
4. **A tela**: os campos da haste no grupo do ponto quente, a página **Choke**, o gráfico da erosão por parte, os desenhos do corte com a haste e com a guarnição, e a vista 3D de cada componente de uma análise de erosão (`core/geometria/componente_3d.py`).
5. **Três avisos** na simulação no tempo: num fluido que se comprime, o Courant acima de 20 e a pressão que o solver cortou; em qualquer um, a janela da areia mais curta do que a passagem do fluido pela geometria.
6. **Os manuais** nas duas línguas, e o projeto de exemplo com três análises a mais: a sonda no CFD, a galeria de um choke e o choke no CFD.
7. **Um conserto fora do CFD**: o espaçamento minúsculo de uma catenária, que enchia a memória antes de ser recusado (`core/geometria/catenaria.py`, publicado desde a fase 4). Nenhum perfil muda.

## O que entrou, por commit

1. `fix(cfd): warn when the pressure of a gas is cut in the flow in time` (`89e4278`): a pressão que o solver corta para continuar, num fluido que se comprime, e o Courant alto, dois avisos que faltavam no programa publicado.
2. `fix(gui): open a window wide enough for the titles of all its pages` (`c63524a`).
3. `fix(gui): leave out of a report what the flow in time measures by itself` (`6bde97e`).
4. `fix(geometry): refuse too small a catenary spacing before building the points` (`fb27e1d`): publicado desde a fase 4.
5. `feat(cfd): mesh an intrusive probe and a cage choke, and carry the sand in them` (`d2a7f55`): o domínio, a simulação, a areia, os textos nas três línguas, as réguas e a PROVA da catraca.
6. `feat(gui): add the probe and choke inputs, their drawings and the erosion by part` (`9b03f18`).
7. `feat(gui): show each component of an erosion analysis in 3D` (`9b962fe`).
8. `docs(manual): explain the probe, the choke and the 3D views, and run an example of each` (`2e2cc57`): os manuais, as figuras, o projeto de exemplo e as réguas deles.
9. `docs: record the probe and the choke of the CFD phase`: este registro.

Cada commit do código passou sozinho pelas réguas do que muda, numa cópia limpa dele. Só o apêndice das mensagens e o projeto de exemplo dos manuais ficam atrasados até ao commit 8, que os traz.

## As medições

- `arquivos/261224_iscas_sonda_choke.py`: as 55 iscas, uma de cada vez, numa cópia do repositório.
- `arquivos/261224_leituras_roteiro_sonda_choke.py`: os valores do roteiro, da janela principal e com o solver de verdade.
- `arquivos/261224_sonda_e5.py`: a sonda contra o ensaio 0 da Tabela E-5, em três malhas e com dois comprimentos antes dela.
- `arquivos/261224_sorteio_extremos.py` e `261224_sorteio_linhas_choke.py`: chokes e sondas sorteados, com medidas absurdas e com medidas de choke, para ver o que tem malha, o que é recusado e se algo derruba a conta.
- `arquivos/261224_choke_longo.py`: o choke do exemplo com a janela de 100 D/U, a queda de pressão de 2 em 2 D/U e o que a areia tira em cada pedaço da janela.
- `arquivos/261225_giro_no_furo.py`: a vazão de cada janela e o giro do fluido no furo da gaiola, instante a instante, e quanto tempo eles guardam memória.
- `arquivos/261225_leituras_choke_simulado.py`: o que a janela mostra do choke já simulado, lido do projeto que o roteiro abre.
- `arquivos/261224_identico.py`: as malhas, o caso do solver e uma rodada de grãos com o código de antes e com o novo.

## Os números, como os portões imprimem

```
$ python scripts/roda_suite.py completo --saida arquivos/vigia/suite_sonda_choke
SUITE: PASS passed=2679 failed=0 errors=0 skipped=4 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 222 vigiados · 0 mudados · 0 novos · 0 retirados · sistema linux (canônico linux) · referência 684 linhas de número (tests/baselines/gates/catraca_referencia.txt)
$ python scripts/censo_debitos.py
abertos = 2 (A:0 B:0 C:1 D:0 E:0 F:1) | fechados = 30 | sem data de medição = 0
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
```

No Windows, no computador do dono, antes de entregar (uma cópia do repositório em `arquivos\prova_f5c_final`; o repositório dele não se tocou):

```
CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 222 vigiados · referência 684 linhas de número
SUITE: PASS passed=2671 failed=0 errors=0 skipped=12 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0
```

- As duas análises novas do projeto de exemplo, da janela principal e com o solver de verdade:

  | a sonda (147360 células) | Windows, 10 processos | Linux, 4 processos |
  |---|---:|---:|
  | o escoamento converge na iteração | 600 | 600 |
  | queda de pressão [Pa] | 9828.48 | 9828.45 |
  | perda média na face da ponta [mm/ton] | 0.01936 ± 2.83 % | 0.01936 ± 2.83 % |
  | choques na face da ponta | 1311 | 1310 |
  | CFD / modelo empírico [-] | 1.671 | 1.671 |
  | captura [-] | 0.784 | 0.784 |

  | o choke (150976 células) | Windows, 10 processos | Linux, 4 processos |
  |---|---:|---:|
  | as médias assentam em [D/U] | 154.2 | 150.3 |
  | queda de pressão, média no tempo [Pa] | 403134.7 ± 1.44 % | 398641 ± 1.88 % |
  | tensão média no alvo [Pa] | 283.66 ± 1.42 % | 281.08 ± 1.08 % |
  | pico, no obturador [mm/ton] | 0.498 ± 3.68 % | 0.540 ± 3.67 % |
  | o erro dele entre os pedaços da janela | 5.8 % | 7.0 % |
  | furo [mm/ton] | 0.313 | 0.259 |
  | janelas [mm/ton] | 0.225 | 0.201 |
  | gaiola por fora [mm/ton] | 0.022 | 0.018 |
  | corpo [mm/ton] | 0.019 | 0.015 |
