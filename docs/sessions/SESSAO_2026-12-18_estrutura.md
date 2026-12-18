# Sessão — 2026-12-18 · a estrutura das análises: a árvore do projeto, o Properties e o Messages

`[MODELO] Claude Opus 5.5` — um modelo só na sessão inteira.

## O pedido (a palavra do dono)

Dois prints marcados (21:08 UTC): na árvore, «cada análise que realizar fica guardada aqui na árvore que tb poderá
editar as configurações etc desta forma, toda análise fica em cadeia dentro do tree view… Pensando como objeto,
cada análise vira um item…» (a citação inteira na D-2026-12-18-5, com o nome do produto de CFD omitido pela regra
dos nomes comerciais); no Properties, «pensa no que add aqui»; no Messages, «log e msg, erros etc... aqui». As fases
«na ordem». No cartão: «Estrutura antes da fase 3». Commits só locais; o push é dele, depois do roteiro.

## Os números (cada um com o comando e a saída)

As saídas inteiras ficam em `arquivos/vigia/` (fora do git).

```
$ python scripts/varredura.py --repositorio
VARREDURA: LIMPA arquivos=160 achados=0 nomes_proibidos=0 (lista ausente) controle_positivo=OK
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 52 vigiados · 0 mudados · 0 novos · 0 retirados · sistema linux (canônico linux) · referência 684 linhas de número (tests/baselines/gates/catraca_referencia.txt)
$ python scripts/censo_debitos.py
abertos = 12 (A:0 B:0 C:2 D:0 E:3 F:7) | fechados = 8 | sem data de medição = 0
$ python scripts/roda_suite.py coleta --saida arquivos/vigia/estrutura_coleta
COLETA: 284 nós → arquivos/vigia/estrutura_coleta/coleta.txt
$ python scripts/roda_suite.py completo --saida arquivos/vigia/estrutura5
SUITE: PASS passed=284 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=8.5s
```

- A base: 236 nós (o `main` publicado, `f3c9e7a`). Agora 284: `test_analises.py` (novo), `test_arvore_projeto.py`
  (novo), os casos novos de `test_projeto.py` (a migração e 16 arquivos recusados), `test_persistencia.py` (as
  análises ilegíveis, o formato 1 pela tela), `test_janela_choke.py` (as entradas guardadas) e `test_idiomas.py`
  (nenhum número arredondado).
- A catraca: `registrar --prova` (o `core/projeto.py` mudado; o `core/analises.py` novo na vigia), a referência
  igual; com `CATRACA_PLATAFORMA=win32`, `PLATAFORMA PENDENTE` — o dono registra no PC dele (o roteiro, §1).
- O censo fecha contra o anterior: 14 + 0 nascidos − 2 fechados = 12 (`docs/MAPA_DEBITOS.md`).
- O commit intermediário (`feat(core)`, só com os textos dos erros novos em `idiomas/`) numa worktree limpa:
  `SUITE: PASS passed=271`, catraca OK.
- `MODEL_VERSION` continua 2: nenhum número de erosão mudou.

## O que entrou

- `core/analises.py` — o registro de tipos (`TIPOS`: `erosao` → `executor.calcular`, `choke_abertura` →
  `choke_abertura.calcular`), a `Analise` (id, tipo, nome, entradas, dependências, os campos desconhecidos), a
  cadeia (`conferir_cadeia`, `dependentes`), a cópia, o `Calculo` da sessão e o `estado`.
- `core/projeto.py` — o formato 2 (`analises`) e a migração do 1 ao abrir; os erros da cadeia como `ErroProjeto`.
- `gui/main.py` — a árvore (uma linha por análise, em cadeia), o menu Edit e o de contexto, as janelas ligadas a uma
  análise, os cálculos da sessão, o Properties e o Messages ligados; `ultimo_resultado` virou a do selecionado.
- `gui/widgets/propriedades.py` (novo) e `gui/widgets/mensagens.py` (reescrito).
- `gui/dialogs/choke.py` — OK/Cancel, as entradas guardadas; `gui/dialogs/erosao.py` — o `erro` e o `id_analise`.
- `idiomas/` — as chaves novas nas três línguas; as 10 chaves de aviso em `repr`.
- As decisões: D-2026-12-18-5. BUGS.md §10. Fechados: `CHOKE-PARAMETROS-PROJETO`, `AVISOS-ARREDONDAM`.

## O que ficou de fora, de propósito

- Editar as entradas no próprio Properties (um segundo lugar de entrada); se o dono quiser, é uma frente.
- Gravar os resultados no arquivo (a D-2026-12-18-5 proíbe: abrir nunca recalcula).
- Os controles da aba Charts no projeto (`GRAF-PARAMETROS-PROJETO`, aberto): cabem agora como campo da análise.
