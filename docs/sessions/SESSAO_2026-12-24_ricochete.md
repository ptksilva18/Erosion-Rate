# Sessão 2026-12-24 — a fase CFD: o ricochete medido e as trajetórias do programa (D-2026-12-24-1, BUGS.md §45)

## O ponto de partida

GitHub `dbb2dde` (a F4, publicada pelo dono em 2026-12-23 22:55 UTC) e um commit local de documentos por cima, `2b60e52`, as 22 leituras confirmadas. A suíte de partida, no Linux: 2164 passed + 2
skipped.

O débito `CFD-RICOCHETE` nasceu da escolha do dono na F4, «Entregar com o limite avisado»: o ricochete liso e igual em todo choque dava até 4.13 vezes o medido onde a curva junta a areia, e 0.27 vez onde ela
não se levanta do fundo do tubo. Ele confirmou a ordem das fases: «vamos manter o plano atual das fases».

## O que se fez

1. A literatura do ricochete, lida nas fontes: Grant e Tabakoff no relatório de Tabakoff e Hamed (1977), Forder, Thew e Harrison (1998), Sommerfeld e Huber (1999). Muitas publicações trocam as duas direções.
2. As trajetórias passaram do solver para o programa (`core/cfd/trajetoria.py`), porque o solver só tem restituições constantes e nada se compila no computador de quem usa. Cada célula da malha corta-se em doze tetraedros, e o
   grão passa de um ao outro; perto da parede vale a lei de parede do solver, e o choque é o da superfície do grão na parede lisa. A turbulência segue a equação de Langevin normalizada (`core/cfd/flutuacao.py`), e não os
   redemoinhos sorteados um a um, que juntavam os grãos finos perto da parede sem motivo físico.
3. Os três modelos de ricochete e a aspereza da parede (`core/cfd/ricochete.py`), com um sorteio que é de cada grão (`core/cfd/sorteio.py`).
4. A execução (`execucao/levar_graos.py`): os grãos divididos por vários processos do Python, com a memória do escoamento partilhada e o mesmo resultado ao bit com qualquer número deles.
5. A tela: na aba **Sand**, o modelo do ricochete e a aspereza; as duas restituições só aparecem no modelo constante. Um projeto gravado antes fica com o modelo que era o dele.
6. A comparação de novo com os ensaios, nas três malhas e com os três modelos, sem ajustar nada (manual técnico, Tabelas 10 e 11).
7. Três defeitos da F4 que apareceram no caminho, e os da conta nova (BUGS.md §45).
8. Os manuais, nas duas línguas: as Seções 25 do usuário e 26 do técnico, com as figuras, as capturas, o Word e o PDF.

## O que entrou, por commit

1. `docs: record the confirmed CFD erosion readings` (`2b60e52`): as 22 leituras da F4 confirmadas.
2. `feat(cfd): add the measured rebounds, the turbulence and the mesh for grain paths` (`301caa9`): os modelos de ricochete, a turbulência, os tetraedros e o meio que o grão encontra, cada um com as
   suas réguas, ainda sem uso no programa.
3. `feat(cfd): carry the sand grains in the program, with the measured rebounds` (`3f7286c`): o movimento e o choque, os processos que levam os grãos, a tela, os textos e a PROVA da catraca. Saem os
   arquivos que mandavam o solver levar a areia. No Windows, a suíte neste commit dá 2245 passed e 7 failed: 6 dos manuais e do registro da catraca, que entram adiante, e uma régua de tempo que
   falhou com o computador carregado (o commit seguinte a conserta).
4. `test: shorten the wait only for the processes that refuse to stop` (`96666af`): essa régua.
5. `feat(i18n): point the sand-on-the-bottom warning to the wall roughness` (`068c24e`): o aviso, nas três línguas.
6. `docs(manual): describe the measured rebounds and compare them with 14 tests` (`46b5c9b`): com ele a suíte do Linux passa inteira. No Windows
   caía uma régua, a do botão Stop, que contava cada processo duas vezes.
7. `test: tell the grain processes apart by their part` (`33b2760`): essa régua, que agora conta as partes.
8. `docs: record the measured rebounds of the CFD phase`: este registro.

## As medições

- `arquivos/261224_valida_ricochete.py`: os ensaios, com o escoamento já no disco, nas três malhas e com cada modelo.
- `arquivos/261224_sensibilidade_areia.py`: o que cada entrada muda no pico do E-1 (Tabela 9).
- `arquivos/261224_iscas_ricochete.py`: as iscas, uma de cada vez, numa cópia do repositório.

## Os números, como os portões imprimem

```
$ python scripts/roda_suite.py completo --saida arquivos/vigia/suite_final
SUITE: PASS passed=2262 failed=0 errors=0 skipped=2 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 156 vigiados · 0 mudados · 0 novos · 0 retirados · referência 684 linhas de número
$ python scripts/censo_debitos.py
abertos = 5 (A:0 B:0 C:1 D:0 E:0 F:4) | fechados = 27 | sem data de medição = 0
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
```

No Windows, no computador do dono, antes de entregar (uma cópia do repositório em `arquivos\prova_ric`, no commit `33b2760`; o repositório dele não se tocou):

```
CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 156 vigiados · referência 684 linhas de número
SUITE: PASS passed=2252 failed=0 errors=0 skipped=12 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0
```

- As réguas com o solver de verdade rodaram nos dois, com a v2606.
- O exemplo dos manuais, da janela principal e com o solver de verdade, no computador do dono, com 10 processos: a malha de 734976 células em 9 s; o escoamento em 631 s, convergido na iteração 350; a erosão em 554 s, em 2 rodadas,
  com 0.03049 mm/ton ± 4.596 %; o estudo de malha em 620 s: 0.030, 0.035 e 0.037 mm/ton. No Linux o mesmo pico deu 0.0311 ± 4.6 %. Os valores que o roteiro pede saem daqui.
- Contra a F4, no mesmo exemplo e no mesmo escoamento: o pico sobe de 0.0184 para 0.0305 mm/ton, com a conta nova inteira: o ricochete medido, o choque na superfície do grão e a turbulência nas três direções.
