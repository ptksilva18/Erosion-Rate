# O mapa dos débitos abertos

> Um débito é um defeito ou uma falta CONHECIDA, com classe e com a DATA da medição. Nasce aqui no mesmo commit
> de docs da sessão que o achou; fecha movendo a linha para `docs/MAPA_DEBITOS_FECHADOS.md` (com o commit e a
> data). ⚠️ O total de abertos NÃO é métrica de progresso. O placar abaixo regenera-se com
> `python scripts/censo_debitos.py` — DEPOIS da última edição das decisões — e a conta fecha contra o censo
> anterior: anterior + nascidos − fechados.

## O placar

2026-12-17 · `abertos = 12 (A:0 B:0 C:1 D:0 E:4 F:7) | fechados = 0 | sem data de medição = 0` — a conta fecha
contra o censo anterior (fundação: 0 abertos): 0 + 12 nascidos − 0 fechados = 12.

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
| `LEITURAS-NORMA-DONO` | E | 2026-12-17 | 2026-12-17 | as 11 leituras W5 da D-2026-12-17-2 esperam a confirmação do dono (P0 na 4.14, m_p único na 4.48, β ≥ 40, C_unit exato, …); o efeito de cada alternativa está medido | `docs/DECISOES.md` (D-2026-12-17-2) | §2.1, §4.1 |
| `GUI-ABERTURA-CHOKE` | F | 2026-12-17 | 2026-12-17 | a abertura mínima de choke (Figura 4-8) existe no domínio e não tem janela | `core/dnv/choke_abertura.py` | §2.1 |
| `GUI-ENSAIO-B10` | F | 2026-12-17 | 2026-12-17 | o ajuste de K e n por ensaio (Apêndice B.10) existe no domínio e não tem janela | `core/dnv/ensaio_material.py` | §2.1 |
| `GUI-SONDA-INVERSA` | F | 2026-12-17 | 2026-12-17 | a vazão de areia pela erosão medida da sonda (Eq. 4.63) existe no domínio e não tem janela | `core/dnv/componentes/sonda.py` | §2.1 |
| `GUI-VISTA-MODELO` | F | 2026-12-17 | 2026-12-17 | a aba Model da janela principal está vazia (sem esquema do componente) | `gui/main.py` | §2.1 |
| `GUI-CASAS-DECIMAIS` | C | 2026-12-17 | 2026-12-17 | as caixas numéricas têm casas fixas (ex.: D 5 casas = 0.01 mm; μ 9 casas = 1E-09 Pa·s): um valor com mais algarismos não entra; os casos do acervo voltam ao bit | `gui/widgets/campos_erosao.py` | §2.3 |
| `NORMA-TAB-4-4` | F | 2026-12-17 | 2026-12-17 | Tabela 4-4 (respostas anormais de choke e causas) não implementada — é qualitativa | — | §2.1 |
| `NORMA-SECAO-2` | F | 2026-12-17 | 2026-12-17 | a secção 2 (gestão de areia) não implementada — é qualitativa | — | §2.1 |
| `NORMA-APENDICE-C` | F | 2026-12-17 | 2026-12-17 | o Apêndice C (CFD) fora do escopo desta frente | — | §2.1 |
