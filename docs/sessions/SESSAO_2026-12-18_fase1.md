# Sessão — 2026-12-18 · a fase 1 da janela principal: o desenho do componente e os gráficos

`[MODELO] Claude Opus 5.5` — um modelo só na sessão inteira.

## O pedido (a palavra do dono)

«tem uma janela de software bacana, mas não está populada, temos opções de gráficos, desenhos 2D e 3D (isométricos
de trechos de tubulação, quando for flowlines de produção e anular, API 17B, opções para inserir os pontos da
catenária, etc... pode explorar bastante» — e, sobre o plano de 5 fases apresentado, a escolha no cartão:
«Fase 1: componente e gráficos». Junto: nenhum texto novo da tela com o nome da norma (a outra conversa tira «DNV»
dos títulos); commits só locais.

## Os números (cada um com o comando e a saída)

As saídas inteiras ficam em `arquivos/vigia/` e `arquivos/261218_*.txt` (fora do git).

```
$ python scripts/varredura.py --repositorio
VARREDURA: LIMPA arquivos=135 achados=0 nomes_proibidos=0 (lista ausente) controle_positivo=OK
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 50 vigiados · 0 mudados · 0 novos · 0 retirados · sistema linux (canônico linux) · referência 684 linhas de número (tests/baselines/gates/catraca_referencia.txt)
$ python scripts/censo_debitos.py
abertos = 14 (A:0 B:0 C:3 D:0 E:3 F:8) | fechados = 2 | sem data de medição = 0
$ python scripts/roda_suite.py coleta --saida arquivos/vigia/fase1_coleta
COLETA: 178 nós → arquivos/vigia/fase1_coleta/coleta.txt
$ python scripts/roda_suite.py completo --saida arquivos/vigia/fase1_final
SUITE: PASS passed=178 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=5.5s
```

- A base antes de mexer: `SUITE: PASS passed=114` (`arquivos/vigia/base_fase1`), depois de instalar as
  bibliotecas do Qt no contêiner novo (BUGS.md §6.1).
- A coleta foi de 114 nós para 178 (64 novos, 0 retirados).
- O rebase sobre a persistência (f7dab5c, 147 nós): `SUITE: PASS passed=211 failed=0`
  (`arquivos/vigia/rebase_completo`); a catraca do commit do domínio registrada de novo como PROVA sobre o registro
  dela (BUGS.md §6). O roteiro único das duas entregas: `ROTEIRO_VALIDACAO_UI_2026-12-18_combinado.md`.
- A catraca: `registrar --prova` (15 vigiados novos em `core/`, nenhum mudado, a referência igual); o sistema win32
  ficou PENDENTE e se registra no PC do dono (o roteiro, §1).
- O censo fecha contra o anterior: 11 + 4 nascidos − 1 fechado = 14 (o 4.º, `GRAF-ESCOLHA-CORTADA`, saiu da
  captura em português refeita depois da suíte final: só documentação mudou, nenhum código).
- `MODEL_VERSION` continua 2: nenhum número de erosão mudou.

## O que entrou

- `core/geometria/` — as primitivas do desenho e um módulo por componente (os 9), sem Qt.
- `core/dnv/sensibilidade.py` e `core/dnv/vida.py` — a varredura de uma entrada (a conta do executor em cada
  ponto, ao bit), a curva F(α) e a perda acumulada com a vida.
- `gui/desenhos/` (a aba Model) e `gui/graficos/` (a aba Charts); `gui/main.py` liga as duas abas ao caso do
  projeto e limpa o resultado de outro caso (BUGS.md §6.3).
- `idiomas/` — os textos novos nas três línguas; `requirements.txt` com o matplotlib.
- As réguas: `tests/unit/test_geometria.py`, `test_sensibilidade_vida.py`, `test_janela_graficos.py`; três iscas
  caíram e foram desfeitas por cópia (BUGS.md §6.4).

## A conferência pela tela

`arquivos/261218_confere_roteiro_fase1.py` faz os gestos do roteiro na janela principal real (offscreen) e imprime
os textos (`arquivos/261218_confere_roteiro_fase1.txt`): as cotas, a legenda, as notas, os três gráficos, a troca
de caso e as três línguas batem com o roteiro. Ela mostrou que a curva de E_L,m contra a velocidade do líquido no
exemplo da norma não é monótona (um mínimo de 0.011744066367582167 em 1.8625 m/s): é a mesma conta do executor,
ponto a ponto; o roteiro diz isso. As capturas visuais das 9 vistas e dos 3 gráficos, nas três línguas, estão em
`arquivos/capturas_fase1/`.

## Os deslizes de método (BUGS.md §6.5)

- Uma troca de chave nos três `idiomas/*.py` foi feita por script, não pela ferramenta de edição.
- Um `registrar --plataforma` rodou por engano no repositório de trabalho; desfeito antes de qualquer commit.

## O que fica aberto

- A referência do Windows (o dono, roteiro §1) e o RESULTADO do roteiro antes do push.
- Os débitos novos `GRAF-PARAMETROS-PROJETO`, `DES-ZOOM-REDIMENSIONAR`, `GRAF-ESCOLHA-CORTADA`,
  `JANELA-FASES-2-A-5`.
- As fases 2 a 5 do plano esperam a escolha do dono; a cópia licenciada da API 17B foi pedida (a fase 4 cita
  dela, e nada dela é citado de memória).
