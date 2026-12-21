# O mapa dos débitos abertos

> Um débito é um defeito ou uma falta CONHECIDA, com classe e com a DATA da medição. Nasce aqui no mesmo commit
> de docs da sessão que o achou; fecha movendo a linha para `docs/MAPA_DEBITOS_FECHADOS.md` (com o commit e a
> data). ⚠️ O total de abertos NÃO é métrica de progresso. O placar abaixo regenera-se com
> `python scripts/censo_debitos.py` — DEPOIS da última edição das decisões — e a conta fecha contra o censo
> anterior: anterior + nascidos − fechados.

## O placar

2026-12-21 (a reconferência das 27 leituras, BUGS.md §35, D-2026-12-21-6) ·
`abertos = 6 (A:0 B:0 C:0 D:0 E:3 F:3) | fechados = 22 | sem data de medição = 0` — 6 + 0 nascidos − 0 fechados = 6 (os
seis ajustes nasceram e fecharam na sessão).

Antes: 2026-12-21 (oito débitos numa sessão, BUGS.md §29 a §34, D-2026-12-21-1 a -5) ·
`abertos = 6 (A:0 B:0 C:0 D:0 E:3 F:3) | fechados = 22 | sem data de medição = 0` — 13 + 1 nascido
(`MATERIAL-ENSAIO-NA-CONTA`) − 8 fechados (`GUI-CASAS-DECIMAIS`, `DES-EROSAO-ENTRADA-INVALIDA`, `REGUA-IMAGEM-3D`,
`REGUA-FONTE-WINDOWS`, `GUI-SONDA-INVERSA`, `GUI-ENSAIO-B10`, `NORMA-SECAO-2`, `NORMA-TAB-4-4`) = 6. Dos seis, dois
são da fase CFD (`CHOKE-GEOMETRIA`, `NORMA-APENDICE-C`), três esperam uma fonte (`E3-DESVIO`, `E4-DESVIO`,
`E5-DESVIO`) e um é escolha do dono (`MATERIAL-ENSAIO-NA-CONTA`). O OK que perdia uma tabela (§29), a base trocada em
silêncio no riser (§33) e os achados das réguas do Windows (§32) nasceram e fecharam na sessão.

Antes: 2026-12-20 (os manuais em inglês e o menu Help, BUGS.md §28, D-2026-12-20-3) ·
`abertos = 13 (A:0 B:0 C:2 D:2 E:3 F:6) | fechados = 14 | sem data de medição = 0` — 14 + 0 nascidos − 1 fechado
(`MANUAIS-EN`) = 13 (a régua das equações que só achava o anexo em português, BUGS.md §28, nasceu e fechou na
sessão).

Antes: 2026-12-20 (os manuais em português na organização ISO e as linhas do SVG, BUGS.md §27, D-2026-12-20-2) ·
`abertos = 14 (A:0 B:0 C:2 D:2 E:3 F:7) | fechados = 13 | sem data de medição = 0` — 15 + 0 nascidos − 1 fechado
(`MANUAIS-ORGANIZACAO`) = 14 (as linhas que sumiam no SVG exportado, BUGS.md §27, nasceram e fecharam na sessão).

Antes: 2026-12-20 (a régua do PDF no Windows sem fonte, BUGS.md §26, e a organização dos manuais pedida,
D-2026-12-20-1) · `abertos = 15 (A:0 B:0 C:2 D:3 E:3 F:7) | fechados = 12 | sem data de medição = 0` — 13 + 2 nascidos
(`MANUAIS-ORGANIZACAO`, `REGUA-FONTE-WINDOWS`) − 0 fechados = 15 (a régua do PDF que caía no Windows nasceu e fechou
na sessão).

Antes: 2026-12-19 (os manuais em português e o desenho exportado com os textos, BUGS.md §25, D-2026-12-19-10) · `abertos =
13 (A:0 B:0 C:2 D:1 E:3 F:7) | fechados = 12 | sem data de medição = 0` — 12 + 1 nascido (`MANUAIS-EN`) − 0
fechados = 13 (o SVG e o PDF sem texto, o texto cortado na borda e os comentários escondidos dos marcadores e dos
SVG, BUGS.md §25, nasceram e fecharam na sessão).

Antes: 2026-12-19 (a abertura mínima de choke nas abas Model e Charts, BUGS.md §24, D-2026-12-19-9) · `abertos = 12 (A:0
B:0 C:2 D:1 E:3 F:6) | fechados = 12 | sem data de medição = 0` — 10 + 2 nascidos (`CHOKE-GEOMETRIA`,
`DES-EROSAO-ENTRADA-INVALIDA`) − 0 fechados = 12 (o choke que dizia «nenhuma análise de erosão selecionada» e os sete
achados das capturas, BUGS.md §24 a–g, nasceram e fecharam na sessão).

Antes: 2026-12-19 (as camadas da seção pela especificação do flexível e os dois débitos do plano, BUGS.md §20 a §22,
D-2026-12-19-6 a -8) · `abertos = 10 (A:0 B:0 C:1 D:1 E:3 F:5) | fechados = 12 | sem data de medição = 0` — 13 + 0
nascidos − 3 fechados (`FLEX-ESPECIFICACAO`, `GRAF-PARAMETROS-PROJETO`, `DES-ZOOM-REDIMENSIONAR`) = 10 (os três
achados das capturas e o da régua dos parâmetros, BUGS.md §20 a–c e §21, nasceram e fecharam na sessão).

Antes: 2026-12-19 (a fase 5: as casas decimais e a vista 3D, BUGS.md §17 e §18, D-2026-12-19-4 e -5) · `abertos = 13 (A:0 B:0 C:2 D:1 E:4 F:6) | fechados = 9 | sem data de medição = 0` — 13 + 1
nascido (`REGUA-IMAGEM-3D`) − 1 fechado (`JANELA-FASES-3-A-5`: as fases 3, 4 e 5 entregues) = 13 (os oito achados
das capturas do 3D, BUGS.md §18 a–h, nasceram e fecharam na sessão).

Antes: 2026-12-19 (a caixa Chart por seleção, BUGS.md §16, D-2026-12-19-3) · `abertos = 13 (A:0 B:0 C:2 D:0 E:4 F:7) |
fechados = 8 | sem data de medição = 0` — 13 + 0 − 0 = 13 (a rota em branco com o riser nasceu e fechou na sessão).

Antes: 2026-12-19 (os gráficos de caso no riser, BUGS.md §15, D-2026-12-19-2) · `abertos = 13 (A:0 B:0 C:2 D:0 E:4 F:7) |
fechados = 8 | sem data de medição = 0` — 13 + 0 nascidos − 0 fechados = 13 (os três gráficos vazios com o riser
selecionado nasceram e fecharam na sessão; o controle de casas decimais entra no `JANELA-FASES-3-A-5`, fase 5).

Antes: 2026-12-19 (a fase 4, o riser flexível, BUGS.md §14, D-2026-12-19-1) · `abertos = 13 (A:0 B:0 C:2 D:0 E:4 F:7) |
fechados = 8 | sem data de medição = 0` — 12 + 1 nascido (`FLEX-ESPECIFICACAO`) − 0 fechados = 13 (o
`JANELA-FASES-3-A-5` segue aberto pela fase 5; os textos sobrepostos da seção e do TDP e a janela estreita com a
barra horizontal nasceram e fecharam na sessão).

Antes: 2026-12-18 (o desenho da rota, BUGS.md §13, D-2026-12-18-7) · `abertos = 12 (A:0 B:0 C:2 D:0 E:3 F:7) | fechados = 8
| sem data de medição = 0` — 12 + 0 − 0 = 12 (o arraste do fundo que não fazia nada nasceu e fechou na sessão).

Antes: 2026-12-18 (a fase 3, a rota, BUGS.md §12) · `abertos = 12 (A:0 B:0 C:2 D:0 E:3 F:7) | fechados = 8 | sem data de
medição = 0` — 12 + 0 nascidos − 0 fechados = 12 (o `JANELA-FASES-3-A-5` segue aberto pelas fases 4 e 5; o corte do
Properties nasceu e fechou na mesma sessão).

Antes: 2026-12-18 (a estrutura das análises, D-2026-12-18-5) · `abertos = 12 (A:0 B:0 C:2 D:0 E:3 F:7) | fechados = 8 |
sem data de medição = 0` — a conta fecha contra o censo anterior (14 abertos, depois dos ajustes da §8): 14 + 0
nascidos − 2 fechados (`CHOKE-PARAMETROS-PROJETO`, `AVISOS-ARREDONDAM`) = 12.

Antes: 2026-12-18 (a fase 2 da janela principal, com a confirmação do dono) · `abertos = 15 (A:0 B:0 C:4 D:0 E:3
F:8) | fechados = 5` — 14 + 4 nascidos − 3 fechados = 15; os ajustes da §8 fecharam `GRAF-ESCOLHA-CORTADA` (14).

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
| `E4-DESVIO` | E | 2026-12-17 | 2026-12-21 | Tabela E-4: os impressos dos casos 1–9, 11 e 12 seguem um fator comum 1.0722–1.0740 sobre o programa (causa não impressa: ρ_t, K, n e GF faltam na tabela); o caso 10 bate com U = 44.0 m/s no lugar de 45.5. Hipótese (não prova): a tabela impressa com a F(α) da edição anterior da norma (novembro de 2007) e ρ_t 7850, que dá 1.0730 e 11 dos 12 impressos; falta essa edição em `arquivos/fontes/` para confirmar | `tests/baselines/fixture/casos_dnv.json` (tabela_e4) | §2.4, §4.2, §34 |
| `E5-DESVIO` | E | 2026-12-17 | 2026-12-17 | Tabela E-5 (sonda): 0.1475 com F(α) (−7.79 %) e 0.1533 com F = 1 (−4.19 %) contra 0.16; só F = 1 com ρ_t 7800 (o da E-1) dá 0.16 | `tests/baselines/fixture/casos_dnv.json` (E-5) | §2.4, §4.2 |
| `MATERIAL-ENSAIO-NA-CONTA` | F | 2026-12-21 | 2026-12-21 | o K e o n ajustados na análise de ensaio de material não podem ser usados direto numa análise de erosão: o campo do material só oferece os da biblioteca (a tabela da norma), e a densidade e a curva F(α) de um material do usuário não têm entrada | `core/dnv/ensaio_ajuste.py`, `core/dnv/materiais.py` | §33 |
| `CHOKE-GEOMETRIA` | F | 2026-12-19 | 2026-12-19 | o corte e a vista 3D do choke são um ESQUEMA de choke de gaiola, sem escala e sem cota (D-2026-12-19-9, leituras 1 a 3): a análise não pede o diâmetro da gaiola, as janelas, o curso do obturador nem o corpo; essas entradas entram com o CFD do choke (a F5 do plano da fase CFD) | `core/geometria/choke_corte.py`, `core/geometria/choke_3d.py` | §24 |
| `NORMA-APENDICE-C` | F | 2026-12-17 | 2026-12-17 | o Apêndice C (CFD) fora do escopo desta frente | — | §2.1 |
