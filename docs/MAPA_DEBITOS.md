# O mapa dos débitos abertos

> Um débito é um defeito ou uma falta CONHECIDA, com classe e com a DATA da medição. Nasce aqui no mesmo commit
> de docs da sessão que o achou; fecha movendo a linha para `docs/MAPA_DEBITOS_FECHADOS.md` (com o commit e a
> data). ⚠️ O total de abertos NÃO é métrica de progresso. O placar abaixo regenera-se com
> `python scripts/censo_debitos.py` — DEPOIS da última edição das decisões — e a conta fecha contra o censo
> anterior: anterior + nascidos − fechados.

## O placar

2026-12-27 (o programa que não abria com um driver de vídeo antigo, BUGS.md §57, D-2026-12-27-5) ·
`abertos = 1 (A:0 B:1 C:0 D:0 E:0 F:0) | fechados = 32 | sem data de medição = 0` — 0 + 1 nascido (`ERRO-SEM-AVISO`) − 0 fechados = 1
(os outros achados da §57 nasceram e fecharam na sessão).

Antes: 2026-12-26 (a licença e o instalador do Windows, BUGS.md §54, D-2026-12-26-4) ·
`abertos = 0 (A:0 B:0 C:0 D:0 E:0 F:0) | fechados = 32 | sem data de medição = 0` — 0 + 0 nascidos − 0 fechados = 0
(os achados da §54 nasceram e fecharam na sessão).

Antes: 2026-12-26 (a seção da carcaça e o jato do choke, BUGS.md §52, D-2026-12-26-1) ·
`abertos = 0 (A:0 B:0 C:0 D:0 E:0 F:0) | fechados = 32 | sem data de medição = 0` — 0 + 0 nascidos − 0 fechados = 0
(os achados da §52 nasceram e fecharam na sessão).

Antes: 2026-12-26 (os acabamentos da primeira versão pública, BUGS.md §53, D-2026-12-26-2) ·
`abertos = 0 (A:0 B:0 C:0 D:0 E:0 F:0) | fechados = 32 | sem data de medição = 0` — 1 + 0 nascidos − 1 fechado (`DES-ROTA-NUMEROS`) = 0
(os achados da §53 nasceram e fecharam na sessão).

Antes: 2026-12-25 (as camadas do duto flexível e a carcaça exata no CFD, a etapa F7, BUGS.md §51, D-2026-12-25-5 e -6) ·
`abertos = 1 (A:0 B:0 C:1 D:0 E:0 F:0) | fechados = 31 | sem data de medição = 0` — 1 + 0 nascidos − 0 fechados = 1
(os achados da §51 nasceram e fecharam na sessão).

Antes: 2026-12-25 (a vista 3D, as cores, as equações do usuário e a parede que recua, a etapa F6, BUGS.md §50, D-2026-12-25-1 a -4) ·
`abertos = 1 (A:0 B:0 C:1 D:0 E:0 F:0) | fechados = 31 | sem data de medição = 0` — 2 + 0 nascidos − 1 fechado (`NORMA-APENDICE-C`) = 1
(os achados da §50 nasceram e fecharam na sessão).

Antes: 2026-12-24 (a sonda e o choke no CFD, e a vista 3D dos componentes, o fim da etapa F5, BUGS.md §49, D-2026-12-24-4) ·
`abertos = 2 (A:0 B:0 C:1 D:0 E:0 F:1) | fechados = 30 | sem data de medição = 0` — 4 + 0 nascidos − 2 fechados (`CFD-SONDA-MALHA`, `CHOKE-GEOMETRIA`) = 2
(os achados da §49 nasceram e fecharam na sessão; o `NORMA-APENDICE-C` segue em curso, com a F5 feita).

Antes: 2026-12-24 (o fluido que se comprime, a etapa F5, segunda parte, BUGS.md §47, D-2026-12-24-3) ·
`abertos = 4 (A:0 B:0 C:1 D:0 E:0 F:3) | fechados = 28 | sem data de medição = 0` — 4 + 0 nascidos − 0 fechados = 4
(os achados da §47 nasceram e fecharam na sessão).

Antes: 2026-12-24 (o escoamento que muda no tempo, a etapa F5, primeira parte, BUGS.md §46, D-2026-12-24-2) ·
`abertos = 4 (A:0 B:0 C:1 D:0 E:0 F:3) | fechados = 28 | sem data de medição = 0` — 5 + 0 nascidos − 1 fechado (`CFD-ESCOAMENTO-NO-TEMPO`) = 4
(os achados da §46 nasceram e fecharam na sessão).

Antes: 2026-12-24 (o ricochete medido e as trajetórias do programa, BUGS.md §45, D-2026-12-24-1) ·
`abertos = 5 (A:0 B:0 C:1 D:0 E:0 F:4) | fechados = 27 | sem data de medição = 0` — 6 + 0 nascidos − 1 fechado (`CFD-RICOCHETE`) = 5
(os achados da §45 nasceram e fecharam na sessão).

Antes: 2026-12-23 (a areia e a erosão por impacto no CFD, a etapa F4, BUGS.md §43, D-2026-12-23-2) ·
`abertos = 6 (A:0 B:0 C:1 D:0 E:0 F:5) | fechados = 26 | sem data de medição = 0` — 5 + 1 nascido (`CFD-RICOCHETE`) − 0 fechados = 6 (os
achados da §43 nasceram e fecharam na sessão; o `NORMA-APENDICE-C` segue em curso, com a F4 feita).

Antes: 2026-12-23 (o escoamento do CFD, a etapa F3, BUGS.md §42, D-2026-12-23-1) ·
`abertos = 5 (A:0 B:0 C:1 D:0 E:0 F:4) | fechados = 26 | sem data de medição = 0` — 4 + 1 nascido
(`CFD-ESCOAMENTO-NO-TEMPO`) − 0 fechados = 5 (os achados da §42 nasceram e fecharam na sessão; o `NORMA-APENDICE-C` segue em
curso).

Antes: 2026-12-22 (a malha do CFD, a etapa F2, BUGS.md §41, D-2026-12-22-4) ·
`abertos = 4 (A:0 B:0 C:1 D:0 E:0 F:3) | fechados = 26 | sem data de medição = 0` — 3 + 1 nascido (`CFD-SONDA-MALHA`) − 0
fechados = 4 (os achados da §41 nasceram e fecharam na sessão; o `NORMA-APENDICE-C` segue em curso).

Antes: 2026-12-22 (a preparação do CFD, a etapa F1, BUGS.md §40, D-2026-12-22-3) ·
`abertos = 3 (A:0 B:0 C:1 D:0 E:0 F:2) | fechados = 26 | sem data de medição = 0` — 2 + 1 nascido (`DES-ROTA-NUMEROS`) − 0
fechados = 3 (os seis achados da §40 nasceram e fecharam na sessão; o `NORMA-APENDICE-C` está em curso e fecha com a fase).

Antes: 2026-12-22 (a segunda verificação, BUGS.md §39, D-2026-12-22-2) ·
`abertos = 2 (A:0 B:0 C:0 D:0 E:0 F:2) | fechados = 26 | sem data de medição = 0` — 2 + 0 nascidos − 0 fechados = 2 (os
três defeitos da §39 nasceram e fecharam na sessão).

Antes: 2026-12-22 (a verificação das dez respostas, BUGS.md §38, D-2026-12-22-1) ·
`abertos = 2 (A:0 B:0 C:0 D:0 E:0 F:2) | fechados = 26 | sem data de medição = 0` — 2 + 0 nascidos − 0 fechados = 2 (os cinco
defeitos da §38 nasceram e fecharam na sessão; o caso 10 da E-4 fica sem causa determinada, e a norma não dá mais nada).

Antes: 2026-12-21 (a edição de 2007 e o material do usuário, BUGS.md §36 e §37, D-2026-12-21-7 e -8) ·
`abertos = 2 (A:0 B:0 C:0 D:0 E:0 F:2) | fechados = 26 | sem data de medição = 0` — 6 + 0 nascidos − 4 fechados
(`E3-DESVIO`, `E4-DESVIO`, `E5-DESVIO`, `MATERIAL-ENSAIO-NA-CONTA`) = 2. Os dois que ficam são da fase CFD, que só começa
quando o dono a iniciar (o campo escondido que parava o tubo reto, §36, nasceu e fechou na sessão).

Antes: 2026-12-21 (a reconferência das 27 leituras, BUGS.md §35, D-2026-12-21-6) ·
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
| `ERRO-SEM-AVISO` | B | 2026-12-27 | 2026-12-27 | um erro que o programa não previu, dentro do que um botão ou um menu chama, escreve-se no terminal; o programa instalado não tem terminal (`console=False`), e o erro perde-se sem aviso: o botão parece não fazer nada. Lido no código, não medido num Windows | `gui/main.py` (`main`), `instalador/erosion_rate.spec` | §57 |
