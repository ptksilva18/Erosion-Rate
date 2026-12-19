# O mapa dos débitos abertos

> Um débito é um defeito ou uma falta CONHECIDA, com classe e com a DATA da medição. Nasce aqui no mesmo commit
> de docs da sessão que o achou; fecha movendo a linha para `docs/MAPA_DEBITOS_FECHADOS.md` (com o commit e a
> data). ⚠️ O total de abertos NÃO é métrica de progresso. O placar abaixo regenera-se com
> `python scripts/censo_debitos.py` — DEPOIS da última edição das decisões — e a conta fecha contra o censo
> anterior: anterior + nascidos − fechados.

## O placar

2026-12-19 (a fase 5: as casas decimais e a vista 3D, BUGS.md §17 e §18, D-2026-12-19-4 e -5) · `abertos = 13 (A:0 B:0 C:2 D:1 E:4 F:6) | fechados = 9 | sem data de medição = 0` — 13 + 1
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
| `E4-DESVIO` | E | 2026-12-17 | 2026-12-17 | Tabela E-4: os impressos dos casos 1–9, 11 e 12 seguem um fator comum 1.0722–1.0740 sobre o programa (causa não impressa: ρ_t, K, n e GF faltam na tabela); o caso 10 bate com U = 44.0 m/s no lugar de 45.5 | `tests/baselines/fixture/casos_dnv.json` (tabela_e4) | §2.4, §4.2 |
| `E5-DESVIO` | E | 2026-12-17 | 2026-12-17 | Tabela E-5 (sonda): 0.1475 com F(α) (−7.79 %) e 0.1533 com F = 1 (−4.19 %) contra 0.16; só F = 1 com ρ_t 7800 (o da E-1) dá 0.16 | `tests/baselines/fixture/casos_dnv.json` (E-5) | §2.4, §4.2 |
| `GUI-ENSAIO-B10` | F | 2026-12-17 | 2026-12-17 | o ajuste de K e n por ensaio (Apêndice B.10) existe no domínio e não tem janela | `core/dnv/ensaio_material.py` | §2.1 |
| `GUI-SONDA-INVERSA` | F | 2026-12-17 | 2026-12-17 | a vazão de areia pela erosão medida da sonda (Eq. 4.63) existe no domínio e não tem janela | `core/dnv/componentes/sonda.py` | §2.1 |
| `GRAF-PARAMETROS-PROJETO` | F | 2026-12-18 | 2026-12-18 | os controles da aba Charts (a entrada variada, a faixa, os pontos, a espessura admissível 3.0 mm e o horizonte 25 anos iniciais) não são gravados no arquivo do projeto: voltam aos iniciais ao abrir | `gui/graficos/painel.py:52-54` | §6.2 |
| `DES-ZOOM-REDIMENSIONAR` | C | 2026-12-18 | 2026-12-18 | o zoom e o arraste do desenho da aba Model voltam ao ajuste inteiro quando a janela muda de tamanho | `gui/desenhos/vista_modelo.py:76` | §6.2 |
| `REGUA-IMAGEM-3D` | D | 2026-12-19 | 2026-12-19 | a régua roda na plataforma «offscreen», que não cria contexto OpenGL: ela confere a cena 3D e os dados que iriam ao OpenGL (`gui/vista3d/vista3d.py`, `dados`), não a imagem; a imagem é conferida pelas capturas (Xvfb com OpenGL por software, 8 achados consertados na fase 5, BUGS.md §18 a–h) e pelo roteiro no Windows | `tests/unit/test_vista3d.py` | §18 |
| `FLEX-ESPECIFICACAO` | E | 2026-12-19 | 2026-12-19 | o projeto não tem cópia licenciada da especificação do duto flexível: a seção do riser só desenha as espessuras que o usuário digita (nenhum valor suposto) e o raio de operação com dinâmica só entra por pontos importados; a cópia foi pedida ao dono para `arquivos/fontes/` | `core/geometria/desenho_riser.py`, `core/dnv/riser.py` | §14 |
| `GUI-CASAS-DECIMAIS` | C | 2026-12-17 | 2026-12-17 | as caixas numéricas têm casas fixas (ex.: D 5 casas = 0.01 mm; μ 9 casas = 1E-09 Pa·s): um valor com mais algarismos não entra; os casos do acervo voltam ao bit | `gui/widgets/campos_erosao.py` | §2.3 |
| `NORMA-TAB-4-4` | F | 2026-12-17 | 2026-12-17 | Tabela 4-4 (respostas anormais de choke e causas) não implementada — é qualitativa | — | §2.1 |
| `NORMA-SECAO-2` | F | 2026-12-17 | 2026-12-17 | a secção 2 (gestão de areia) não implementada — é qualitativa | — | §2.1 |
| `NORMA-APENDICE-C` | F | 2026-12-17 | 2026-12-17 | o Apêndice C (CFD) fora do escopo desta frente | — | §2.1 |
