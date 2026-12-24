# Sessão 2026-12-24 — a fase CFD, etapa F5, segunda parte: o fluido que se comprime (D-2026-12-24-3, BUGS.md §47)

## O ponto de partida

O ramo `claude/project-thread-k1wonf` em `59a1b86`, o fim da primeira parte da F5, entregue ao dono no mesmo dia e ainda à espera do roteiro e do push dele. O GitHub está em `dbb2dde` (a F4).

O programa simulava a mistura com a densidade constante, e avisava quando ela mudaria demais. No próprio projeto de exemplo o aviso sai. O plano que o dono aceitou põe o caminho compressível depois do escoamento no tempo; ele confirmou a ordem: «vamos manter
o plano atual das fases».

## O que se fez

1. A equação de estado e a energia da mistura, com o líquido que não se comprime, e a vazão que cabe num lugar (`core/cfd/mistura_compressivel.py`).
2. A conta em uma dimensão, com o atrito e a área que muda, de onde a simulação parte (`core/cfd/em_uma_dimensao.py`, `partida_compressivel.py`), e os avisos de antes de simular: a velocidade do som, a folga até ela e o peso do fluido.
3. A simulação, no permanente e no tempo, com a pressão pedida na entrada, a vazão que não passa dita por extenso, e uma saída que deixa o som sair (`core/cfd/numerica_compressivel.py`, `numerica_compressivel_no_tempo.py`).
4. A areia com a densidade do lugar de cada grão (`core/cfd/meio_do_grao.py`, `trajetoria.py`).
5. A tela: o grupo **Fluido** da página **Escoamento**, a energia no gráfico dos resíduos, e nos resultados o Mach, as temperaturas, a pressão da saída e o quanto a da entrada ficou longe da pedida.
6. Os manuais nas duas línguas: 25.8 no técnico, e «Um gás que se expande» no do usuário.

## O que entrou, por commit

1. `fix(cfd): say in words which times of the flow in time do not fit` (`3b70b40`): o achado 10 da §47, sozinho.
2. `feat(cfd): let the density follow the pressure and the temperature` (`d1b4f93`): o domínio, a simulação, a areia com a densidade do lugar, os textos nas três línguas, as réguas e a PROVA da catraca.
3. `feat(gui): show the fluid whose density changes, its temperature and its Mach number` (`1f85687`): a página, o gráfico dos resíduos, os resultados e o relatório.
4. `docs(manual): describe a gas that expands` (`5c77b75`): os manuais, as figuras, o projeto de exemplo com as entradas novas e a régua das listas.
5. `docs: record the fluid that compresses of the CFD phase`: este registro.

## As medições

- `arquivos/261224_iscas_compressivel.py`: as iscas, uma de cada vez, numa cópia do repositório.
- `arquivos/261224_areia_que_comprime.py`: a redução do exemplo com a densidade constante e com a que muda, na mesma malha.
- `arquivos/261224_te_que_comprime.py`: o tê de perna cega curta com a densidade que muda, no permanente e no tempo, e a areia nele.
- `arquivos/261224_leituras_roteiro_compressivel.py`: os valores do roteiro, da janela principal e com o solver de verdade.

## Os números, como os portões imprimem

```
$ python scripts/roda_suite.py completo --saida arquivos/vigia/suite_comprime
SUITE: PASS passed=2459 failed=0 errors=0 skipped=2 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 171 vigiados · 0 mudados · 0 novos · 0 retirados · referência 684 linhas de número
$ python scripts/censo_debitos.py
abertos = 4 (A:0 B:0 C:1 D:0 E:0 F:3) | fechados = 28 | sem data de medição = 0
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
```

No Windows, no computador do dono, antes de entregar (uma cópia do repositório em `arquivos\prova_comprime`; o repositório dele não se tocou):

```
CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 171 vigiados · referência 684 linhas de número
SUITE: PASS passed=2449 failed=0 errors=0 skipped=12 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0
```

- As réguas com o solver de verdade rodaram nos dois, com a v2606. A primeira corrida no Windows acusou uma régua que ainda só aceitava a turbulência como campo que pode faltar (`tests/unit/test_execucao_levar_graos.py`); a densidade também pode, e ela passou a
  conferir os três casos.
- A redução do projeto de exemplo (734976 células), da janela principal e com o solver de verdade, com a densidade que muda:

  | | Windows, 10 processos | Linux, 4 processos |
  |---|---:|---:|
  | o escoamento converge na iteração | 350 | 350 |
  | em | 12 min | 9 min |
  | queda de pressão [Pa] | 750424.1 | 750428.3 |
  | maior velocidade [m/s] | 98.836 | 98.837 |
  | a areia | 8 min | 11 min |
  | pico [mm/ton] | 0.0292 ± 4.80 % | 0.0296 ± 4.73 % |

  O computador do dono fazia outras contas ao mesmo tempo. Os valores que o roteiro pede saem daqui.
