# O mapa dos débitos abertos

> Um débito é um defeito ou uma falta CONHECIDA, com classe e com a DATA da medição. Nasce aqui no mesmo commit
> de docs da sessão que o achou; fecha movendo a linha para `docs/MAPA_DEBITOS_FECHADOS.md` (com o commit e a
> data). ⚠️ O total de abertos NÃO é métrica de progresso. O placar abaixo regenera-se com
> `python scripts/censo_debitos.py` — DEPOIS da última edição das decisões — e a conta fecha contra o censo
> anterior: anterior + nascidos − fechados.

## O placar

2026-12-23 (a areia e a erosão por impacto no CFD, a etapa F4, BUGS.md §43, D-2026-12-23-2) ·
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
| `CFD-ESCOAMENTO-NO-TEMPO` | F | 2026-12-23 | 2026-12-23 | a simulação do CFD é permanente, e nem todo escoamento é: um tê cego de perna muito curta (0.2 D) oscila, e a conta não assenta. O programa mostra a última iteração e avisa (`aviso.cfd.nao_assentou`); a média no tempo pede a simulação no tempo, que é da F5 do plano | `execucao/simular.py`, `core/cfd/numerica.py` | §42 |
| `CFD-RICOCHETE` | F | 2026-12-23 | 2026-12-23 | o ricochete do CFD é liso e igual em todo choque, com as duas restituições que a norma recomenda (C.8). Em gás a baixa pressão, onde o grão quase não desvia, ele junta a areia num lugar: no ensaio E-2 o pico dá 4.81 vezes o medido com o tubo deitado e 4.13 com ele em pé, fora do fator 2 da C.10, e uma conta de retas sem o solver nem o fluido dá o mesmo pico no mesmo lugar (5.10 vezes, a 1.28 D). Solnordal, Wong e Boulanger (2015) mediram o mesmo num cotovelo igual, e chegaram perto do ensaio com um ricochete de parede rugosa. O solver não tem esse modelo, nem restituição que muda com o ângulo: pede uma conta própria das trajetórias. O mesmo ricochete liso não levanta a areia do fundo de um tubo deitado: nos ensaios de Kesana, com 155 e 173 D de tubo, o CFD dá 0.30 e 0.27 vez o medido, e um aviso o diz. ⛔ calibrar as restituições para acertar o ensaio | `core/cfd/injecao_areia.py`, `execucao/simular_areia.py` | §43 |
| `CFD-SONDA-MALHA` | F | 2026-12-22 | 2026-12-22 | um corte do CFD com uma sonda intrusiva fica sem malha, com o motivo na tela (`erro.cfd.malha_peca`): a análise só tem o ângulo dela, e faltam a haste, a ponta e a profundidade; o corte e os comprimentos valem. As medidas entram com as do choke (a F5 do plano) | `core/cfd/projeto_malha.py:224` | §41 |
| `CHOKE-GEOMETRIA` | F | 2026-12-19 | 2026-12-19 | o corte e a vista 3D do choke são um ESQUEMA de choke de gaiola, sem escala e sem cota (D-2026-12-19-9, leituras 1 a 3): a análise não pede o diâmetro da gaiola, as janelas, o curso do obturador nem o corpo; essas entradas entram com o CFD do choke (a F5 do plano da fase CFD) | `core/geometria/choke_corte.py`, `core/geometria/choke_3d.py` | §24 |
| `DES-ROTA-NUMEROS` | C | 2026-12-22 | 2026-12-22 | no isométrico da rota exportado, os números dos nós 2 a 6 do exemplo ficam em parte por baixo da marca do componente que está neles (o do nó 1, sem componente, não); na tela o usuário pode arrastá-los. O desenho dos pontos quentes já os põe do outro lado da marca | `core/geometria/isometrico.py:82` | §40 |
| `NORMA-APENDICE-C` | F | 2026-12-17 | 2026-12-23 | o Apêndice C (CFD), em curso na fase CFD: a F1 (os pontos quentes, a linha de centro, os comprimentos e o corte), a F2 (a malha, gerada com o solver), a F3 (o escoamento) e a F4 (a areia, a erosão por impacto e os estudos de malha e de partículas) estão no código (D-2026-12-22-3, -4, D-2026-12-23-1 e -2); falta o que a F5 traz: o choke e a sonda no CFD, o escoamento no tempo e o gás compressível | `core/cfd/`, `execucao/` | §2.1, §40, §41, §42, §43 |
