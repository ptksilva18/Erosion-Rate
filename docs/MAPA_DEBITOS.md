# O mapa dos débitos abertos

> Um débito é um defeito ou uma falta CONHECIDA, com classe e com a DATA da medição. Nasce aqui no mesmo commit
> de docs da sessão que o achou; fecha movendo a linha para `docs/MAPA_DEBITOS_FECHADOS.md` (com o commit e a
> data). ⚠️ O total de abertos NÃO é métrica de progresso. O placar abaixo regenera-se com
> `python scripts/censo_debitos.py` — DEPOIS da última edição das decisões — e a conta fecha contra o censo
> anterior: anterior + nascidos − fechados.

## O placar

2026-12-18 (a fase 2 da janela principal) · `abertos = 16 (A:0 B:0 C:4 D:0 E:4 F:8) | fechados = 4 | sem data de
medição = 0` — a conta fecha contra o censo anterior (14 abertos): 14 + 4 nascidos (`JANELA-FASES-3-A-5`,
`CHOKE-PARAMETROS-PROJETO`, `AVISOS-ARREDONDAM`, `VALIDACAO-FATOR2-LEITURA`) − 2 fechados (`GUI-ABERTURA-CHOKE`,
`JANELA-FASES-2-A-5`) = 16.

## As classes

| classe | o que é |
|---|---|
| **A** | bloqueia o usuário ou mostra número errado na tela |
| **B** | comportamento errado que o usuário contorna |
| **C** | cosmético: texto, alinhamento, ergonomia |
| **D** | dívida interna (código, réguas, documentos) sem efeito na tela |
| **E** | falta um dado ou uma fonte para decidir (o oráculo ausente) |
| **F** | frente de modelo ou funcionalidade nova (escopo, não defeito) |

## Os abertos

A 1.ª célula de cada linha é o ID entre crases (o censo lê só essas linhas); «medido em» é a data da medição que dá
o número da descrição (vazia ⇒ conta como «sem data»).

| ID | classe | aberto em | medido em | o que é (com o número) | onde (arquivo:linha) | a evidência (BUGS.md §) |
|---|---|---|---|---|---|---|
| `E3-DESVIO` | E | 2026-12-17 | 2026-12-17 | Tabela E-3: 1.9524 mm/ton a 40 m/s contra 1.9 impresso (+2.75 %); a tabela dá V = 40–50 m/s e um único resultado; o 1.9 sai com V ≤ 39.5 m/s ou com ρ_t 8000 | `tests/baselines/fixture/casos_dnv.json` (E-3) | §2.4, §4.2 |
| `E4-DESVIO` | E | 2026-12-17 | 2026-12-17 | Tabela E-4: os impressos dos casos 1–9, 11 e 12 seguem um fator comum 1.0722–1.0740 sobre o programa (causa não impressa: ρ_t, K, n e GF faltam na tabela); o caso 10 bate com U = 44.0 m/s no lugar de 45.5 | `tests/baselines/fixture/casos_dnv.json` (tabela_e4) | §2.4, §4.2 |
| `E5-DESVIO` | E | 2026-12-17 | 2026-12-17 | Tabela E-5 (sonda): 0.1475 com F(α) (−7.79 %) e 0.1533 com F = 1 (−4.19 %) contra 0.16; só F = 1 com ρ_t 7800 (o da E-1) dá 0.16 | `tests/baselines/fixture/casos_dnv.json` (E-5) | §2.4, §4.2 |
| `GUI-ENSAIO-B10` | F | 2026-12-17 | 2026-12-17 | o ajuste de K e n por ensaio (Apêndice B.10) existe no domínio e não tem janela | `core/dnv/ensaio_material.py` | §2.1 |
| `GUI-SONDA-INVERSA` | F | 2026-12-17 | 2026-12-17 | a vazão de areia pela erosão medida da sonda (Eq. 4.63) existe no domínio e não tem janela | `core/dnv/componentes/sonda.py` | §2.1 |
| `GRAF-PARAMETROS-PROJETO` | F | 2026-12-18 | 2026-12-18 | os controles da aba Charts (a entrada variada, a faixa, os pontos, a espessura admissível 3.0 mm e o horizonte 25 anos iniciais) não são gravados no arquivo do projeto: voltam aos iniciais ao abrir | `gui/graficos/painel.py:52-54` | §6.2 |
| `DES-ZOOM-REDIMENSIONAR` | C | 2026-12-18 | 2026-12-18 | o zoom e o arraste do desenho da aba Model voltam ao ajuste inteiro quando a janela muda de tamanho | `gui/desenhos/vista_modelo.py:76` | §6.2 |
| `GRAF-ESCOLHA-CORTADA` | C | 2026-12-18 | 2026-12-18 | na aba Charts, com a janela em 1920 × 1040 e a coluna dos controles na largura inicial, a caixa «Gráfico» corta o nome longo em português («Função do ângulo de i…»); a lista aberta mostra o nome inteiro | `gui/graficos/painel.py:70` | §6.6 |
| `JANELA-FASES-3-A-5` | F | 2026-12-18 | 2026-12-18 | as fases 3 a 5 do plano da janela principal (a rota de produção e anular com isométrico; o flexível com seção, pontos e catenária; o 3D) — esperam a escolha do dono | — | §7.2 |
| `CHOKE-PARAMETROS-PROJETO` | F | 2026-12-18 | 2026-12-18 | as entradas da janela da abertura de choke (P1 100, P2 40 bara, ρ1,m 300, ρ2,m 200 kg/m³, 0.05 g/s iniciais) não são gravadas no arquivo do projeto: voltam às iniciais a cada abertura da janela | `gui/dialogs/choke.py:47-53` | §7.2 |
| `AVISOS-ARREDONDAM` | C | 2026-12-18 | 2026-12-18 | os textos de aviso formatam números com `:.4g`, `:.6g` ou `:g` (ex.: «Throttling velocity 6309 m/s» para V_c = 6308.724118235002): 10 chaves em `idiomas/en.py`; as tabelas de resultado mostram o `repr` | `idiomas/en.py` (`aviso.*`, `erro.reynolds_baixo`, `erro.gf_carcaca_minimo`) | §7.4 |
| `VALIDACAO-FATOR2-LEITURA` | E | 2026-12-18 | 2026-12-18 | o «±2 do resultado do ensaio» lido como fator 2 (D-2026-12-18-3, W5): com o medido exato E'/M_p, 13 de 17 ensaios dentro; fora: E-2 2.1218, E-3 2.0918, E-4 casos 7 0.4249 e 8 0.4709 (o cálculo impresso da norma também sai em E-2 2.1141, E-3 2.0357 e E-4 caso 7 0.4583) | `core/dnv/validacao.py` | §7.3 |
| `GUI-CASAS-DECIMAIS` | C | 2026-12-17 | 2026-12-17 | as caixas numéricas têm casas fixas (ex.: D 5 casas = 0.01 mm; μ 9 casas = 1E-09 Pa·s): um valor com mais algarismos não entra; os casos do acervo voltam ao bit | `gui/widgets/campos_erosao.py` | §2.3 |
| `NORMA-TAB-4-4` | F | 2026-12-17 | 2026-12-17 | Tabela 4-4 (respostas anormais de choke e causas) não implementada — é qualitativa | — | §2.1 |
| `NORMA-SECAO-2` | F | 2026-12-17 | 2026-12-17 | a secção 2 (gestão de areia) não implementada — é qualitativa | — | §2.1 |
| `NORMA-APENDICE-C` | F | 2026-12-17 | 2026-12-17 | o Apêndice C (CFD) fora do escopo desta frente | — | §2.1 |
