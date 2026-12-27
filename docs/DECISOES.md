# As decisões — o que foi decidido não se re-litiga

> Uma decisão entra aqui com a palavra do dono **na letra**. Nenhuma linha se apaga: uma decisão nova que muda
> uma antiga diz «supersede a D-…» e a antiga ganha a anotação «supersedida pela D-…». Toda sessão lê este
> arquivo INTEIRO antes de escrever.

## O modelo de uma entrada

```
## D-AAAA-MM-DD-N — <o título>
- **O contexto**: <o que estava em jogo, com o número e a fonte>
- **A palavra do dono** (na letra): «…»
- **A decisão**: <o que passa a valer>
- **O que ela PROÍBE**: <o que fica vedado daqui em diante>
- **As consequências aceitas**: <o que piora de propósito, se houver>
- **Supersede**: <D-… ou «nada»>
```

## D-2026-12-17-1 — a fundação: o projeto nasce com memória no repositório

- **O contexto**: o projeto começa com o método de desenvolvimento estruturado (a skill de fundação).
- **A palavra do dono** (na letra): «Criar este software em Portugues, inlges e espanhol. Adaptar o skil para esse software em python, criar pasta no drive E: do pc com o nome Erosion Rate.
    Software completamente modular, priorizar quantidade de módulo para não ter poucos módulos com códigos muito grandes.
    Git hub e será feito para o Publico. https://github.com/ptksilva18/Erosion-Rate
    Vamos usar a DNV que será a base para as equações. ok?»
- **A decisão**: a memória mora no repositório (CLAUDE.md, remember.md, este arquivo, BUGS.md, o MAPA de débitos,
  as sessões, os handoffs, os prompts); a hierarquia de oráculos é o dado medido do domínio (os casos de validação medidos da DNV-RP-O501 Apêndice E (ensaios de erosão em escala real e reduzida) e o exemplo de cálculo da seção 4.7 da norma) > a referência externa > a literatura;
  o ciclo é Discovery → aprovação → commit local → validação pela tela → push pelo dono; toda suíte pelo vigia;
  a catraca na versão do modelo; o acervo de UM arquivo; as janelas pela peça única.
- **O que ela PROÍBE**: push sem o RESULTADO do roteiro; push fora do `scripts/push_gate.ps1`; número que muda sem
  PROVA, VERSÃO ou REFERÊNCIA registrada na catraca; calibrar contra o placar; conserto antes do passo #0 contra o oráculo.
- **As consequências aceitas**: cada mudança custa o rito inteiro — de propósito.
- **Supersede**: nada.

## D-2026-12-17-2 — as leituras da DNV-RP-O501 onde a norma é ambígua ou traz erro tipográfico

- **O contexto**: a norma (edição 2015, emendada 2021; a cópia licenciada mora em `arquivos/fontes/`, fora do git)
  é a base das equações (D-2026-12-17-1). Na leitura das páginas renderizadas apareceram pontos em que o texto,
  tal como impresso, não fecha. Cada um foi resolvido pela leitura conservadora e coerente com o resto da norma.
- **A palavra do dono** (na letra): nenhuma específica sobre estes pontos. Vale a da D-2026-12-17-1 («Vamos usar a
  DNV que será a base para as equações») e a preferência permanente «nunca usar simplificações». As leituras abaixo
  são W5 (caminho conservador declarado) e vão ao roteiro de UI para o dono confirmar.
- **A confirmação do dono** (2026-12-17, depois da medição de BUGS.md §4.1): no documento de revisão das 11
  leituras, cada uma com a alternativa e o efeito medido, o dono marcou «Confirmo» nas onze — inclusive a 7, a que
  mais muda número (o fator da carcaça multiplica o GF do arranjo) — e respondeu na conversa, na letra: «feito».
  As leituras deixam de ser W5: são a palavra do dono.
- **A decisão**:
  1. Eq. 4.14: o «P_o» impresso no termo do gás é lido como P0 (a pressão padrão, 1.0 bara), como nas Eq. 4.17/4.18.
  2. Eq. 4.48 (tê cego, anual): o m_p impresso duas vezes entra UMA vez (com dois, a unidade não é mm/ano).
  3. Eq. 4.43: o ramo rotulado «b ≥ 40» é o ramo β ≥ 40 (b só é definido dentro dele).
  4. C_unit = 1000·3600·24·365 = 3.1536·10^10 exato (o «3.15·10^10» impresso é o produto arredondado); idem o
     3.15·10^4 da Eq. 4.63 (= 3.1536·10^4).
  5. Tabela 4-3: R = 8314 em J/(kmol·K) (a tabela imprime «J/kgK»; com MW em kg/kmol só J/(kmol·K) fecha).
  6. Tabela 4-5 (galeria de choke): o raio R em metros é convertido em diâmetros (R/folga) para a Eq. 4.28.
  7. Secção 4.11 (flexível): o fator da carcaça (≥ 2) multiplica o resultado do modelo de curva, que já leva o GF
     do arranjo da Tabela 4-2.
  8. Figura 4-8: cada faixa fecha embaixo e abre em cima ([0, 50), [50, 100), [100, 200), [200, 400] m/s; [0, 0.01),
     [0.01, 0.1), [0.1, ∞) g/s) — na fronteira sai a abertura maior; V_c > 400 m/s é recusado, sem extrapolar.
  9. Tabela 4-2, «fora do plano»: GF ∈ [3, 4], padrão 4 (o extremo conservador).
  10. Eq. 4.22 (tubo reto): vai como impressa (2.5·10^-5); a diferença de 0.9 % para a Eq. 4.21 × carga anual fica
      à vista nos intermediários.
  11. Agente que não é quartzo (Tabela 5-2) com alvo que não é aço: recusado (a norma não tem dado).
- **O que ela PROÍBE**: trocar qualquer uma destas leituras sem decisão nova; usar o 3.15·10^10 arredondado;
  extrapolar a Figura 4-8.
- **As consequências aceitas**: os resultados anuais diferem do produto com 3.15·10^10 em +0.11 %.
- **Supersede**: nada.

## D-2026-12-17-3 — o acervo de casos e a 1.ª referência da catraca (MODEL_VERSION 2)

- **O contexto**: a 1.ª conta do domínio (`core/dnv/`) entrou; a fundação pede o caso canônico no acervo e a
  referência da catraca com os números em repr.
- **A palavra do dono** (na letra): a da D-2026-12-17-1 («Vamos usar a DNV que será a base para as equações») —
  com o oráculo que ela fixa: o Apêndice E e o exemplo da secção 4.7.
- **A decisão**: o acervo é `tests/baselines/fixture/casos_dnv.json`: os 6 casos de validação (secção 4.7, E-1,
  E-2, E-3, E-5 com F(α) e com F = 1), os 12 casos da Tabela E-4 e 13 canônicos (um ou mais por componente, os
  três modos de fluido, as cinco unidades de areia). Só números de entrada e os valores que a norma imprime —
  nenhum texto da norma. A referência da catraca (`scripts/catraca_referencia.py`) imprime todos os casos do
  acervo em repr; a versão do modelo sobe de 1 (sem física) para 2.
  Critérios do oráculo: «arredondado» (secção 4.7, E-1, E-2, E-4 casos 1–4) e «desvio» medido com limite
  (E-3 +2.75 % ≤ 3 %; E-4 casos 5–12 de −7.3 % a +2.4 % ≤ 8 %; E-5 −7.79 % ≤ 8 % com F(α), −4.19 % ≤ 5 % com F = 1).
  Os desvios estão no MAPA de débitos; a causa não é determinável porque o Apêndice E não dá todas as entradas.
- **O que ela PROÍBE**: mexer num limite de desvio para fazer a régua passar; fator de ajuste no modelo.
- **As consequências aceitas**: um número da referência que mude exige VERSÃO 3 (ou PROVA), por desenho.
- **Supersede**: nada.

## D-2026-12-17-4 — a tela em três línguas, inglês por padrão

- **O contexto**: o dono pediu o software «em Portugues, inlges e espanhol» e público no GitHub.
- **A palavra do dono** (na letra): «Criar este software em Portugues, inlges e espanhol.»
- **A decisão**: todo texto da tela mora em `idiomas/` (pt, en, es), uma chave por texto; a língua escolhe-se em
  View → Language e fica gravada nas configurações; o padrão na 1.ª abertura é o inglês (o público do GitHub e
  as réguas da fundação, escritas em inglês). O domínio devolve chaves, nunca texto.
- **O que ela PROÍBE**: texto de tela fora de `idiomas/`; chave usada sem texto nas três línguas (régua
  `tests/unit/test_idiomas.py`).
- **As consequências aceitas**: os nomes internos (docks, saveState) ficam fixos, independentes da língua.
- **Supersede**: nada.

## D-2026-12-17-5 — a catraca guarda uma referência por sistema

- **O contexto**: no roteiro da 1.ª frente, no PC do dono (Windows, Python 3.14.3), a catraca deu DERIVA: 8 números
  da referência (os casos de sonda a 45°) diferem no último bit dos registrados no Linux. A causa medida
  (`arquivos/261217_ulp_sin_windows.py`, BUGS.md §3): o `sin` da biblioteca do C do Windows devolve
  sin(radians(45)) = 0.7071067811865476, 1 ulp acima do valor corretamente arredondado (0.7071067811865475, o do
  Linux); o código e o Python não têm culpa. Pior diferença: 3.0·10^-16 relativo, 2 ulps.
- **A palavra do dono** (na letra): a escolha no cartão «Como a catraca deve tratar a diferença de último bit entre
  Windows e Linux?» — «Uma referência por sistema».
- **A decisão**: cada sistema (`sys.platform`) tem a sua referência, comparada ao byte; o Linux guarda o arquivo
  da fundação (`catraca_referencia.txt`), os outros `catraca_referencia_<sistema>.txt`. O sistema que registra
  PROVA, VERSÃO ou REFERÊNCIA é o canônico do estado; os outros ficam PENDENTES e se registram com
  `python scripts/catraca.py registrar --plataforma`, que só aceita o MESMO texto da canônica e números que difiram
  até 1·10^-12 relativo (a régua `tests/unit/test_catraca_plataforma.py`, com os números do roteiro do dono).
- **O que ela PROÍBE**: registrar outro sistema com diferença acima do limite (é investigação, não plataforma);
  mudar código com a referência do sistema pendente; subir MODEL_VERSION por diferença de plataforma.
- **As consequências aceitas**: o primeiro uso em cada sistema pede um registro; a tela do Windows mostra o último
  algarismo dos casos a 45° diferente do Linux (o mesmo número a 2 ulps).
- **Supersede**: nada (complementa a D-2026-12-17-1 na regra da catraca).

## D-2026-12-18-1 — a janela do cálculo de erosão nasce grande (a regra C′)

- **O contexto**: a janela de erosão nascia no tamanho natural da página (a regra C), estreita para as quatro abas.
  O dono mandou um print (2026-12-18) com a janela redimensionada por ele: 1459 × 1091 px por fora, numa área útil
  de 2560 × 1392 px a 100 % (medido nas bordas do print).
- **A palavra do dono** (na letra): «Abrir esta janela neste tamanho» (escrito no print).
- **A decisão**: uma `JanelaAcessivel` pode declarar `fracao_inicial` (largura, altura) da área útil; ela nasce no
  MAIOR entre o tamanho natural e essa fração, medida por fora (com a moldura), ainda presa à área útil (a regra
  C′). A janela de erosão declara (0,57; 0,784) — o print do dono em fração, para valer em qualquer monitor. As
  regras D e E seguem: depois de nascer, só o usuário muda o tamanho.
- **O que ela PROÍBE**: tamanho fixo em pixels; nascer maior que a área útil; uma fração que corte o conteúdo
  natural (o natural vence quando é maior).
- **As consequências aceitas**: numa tela pequena (1366 × 728 a 125 %) a fração dá menos que o natural e vale o
  natural, como antes.
- **Supersede**: nada (complementa a regra C de `docs/ARQUITETURA.md`).

## D-2026-12-18-2 — o nome da norma fora da tela; a referência e o aviso de independência no GitHub

- **O contexto**: os títulos e notas da tela citavam «DNV-RP-O501» (o título da janela de erosão, o Sobre, a nota
  de precisão), o que faz o programa parecer um produto da DNV.
- **A palavra do dono** (na letra): «Sobre a DNV, acho que não podemos usar o nome dela dento do software, janelas
  etc... melhor deixar sem, mas no git explicar a referencia, pq vai parecer oque é um software da DNV, concorda?»
- **A decisão**: nenhum texto de tela, nas três línguas, leva «DNV» ou «O501»; a tela diz «a referência de
  cálculo» e o Sobre aponta o README. O README (en, pt, es) cita a DNV-RP-O501 como a origem dos métodos e diz que
  o projeto é independente, não afiliado, endossado, patrocinado ou aprovado pela DNV, com «DNV» como marca do
  titular. O código e os docs seguem citando a secção e a equação (a convenção do CLAUDE.md); o pacote interno
  `core/dnv/` mantém o nome (não aparece na tela).
- **O que ela PROÍBE**: «DNV» ou «O501» em `idiomas/` (régua `tests/unit/test_persistencia.py`,
  `test_nenhum_texto_de_tela_com_o_nome_da_norma`); logotipo, cores ou identidade visual da DNV em qualquer lugar.
- **As consequências aceitas**: quem usa a tela não vê a norma citada; a rastreabilidade fica no README, nos
  docstrings e nos docs.
- **Supersede**: nada.

## D-2026-12-18-3 — os valores medidos do Apêndice E no acervo; o «±2» lido como fator 2

- **O contexto**: o acervo guardava só o cálculo que a norma imprime para cada caso do Apêndice E. O gráfico do
  programa contra os ensaios (a fase 2 da janela principal) precisa do MEDIDO. As Tabelas E-1, E-2, E-3 e E-5
  imprimem E' [mm] e M_p [ton] e um E'' = E'/M_p arredondado (0.21, 0.1, 0.93, 0.15); a E-4 imprime a coluna
  «Measured» [mm/ton]. Lidos nas páginas 73–78 renderizadas.
- **A palavra do dono** (na letra): escolheu, no cartão «Posso pôr no acervo os valores medidos dos ensaios do
  Apêndice E?», a opção «Sim, medido = E'/M_p exato» (2026-12-18 11:16 UTC).
- **A decisão**: o acervo ganha, em cada caso das Tabelas E-1, E-2, E-3 e E-5, `medido` = {E' [mm], M_p [ton], o
  E'' impresso}; o medido é E'/M_p EXATO (o E'' impresso fica só para conferência: a régua prova que é E'/M_p
  arredondado). Na E-4, `medido_mm_ton` = a coluna medida impressa, na ordem dos casos. O critério da norma
  («within ±2 of test result») lê-se como o fator 2: 1/2 ≤ programa / medido ≤ 2, fronteiras incluídas — leitura
  minha, coerente com a coluna «RP/measured» da E-4 (0.5 a 1.9). CONFIRMADA pelo dono em 2026-12-18 12:41 UTC,
  na letra: «sim» (resposta à pergunta «Confirma a leitura como fator 2?», com os 4 ensaios fora à vista).
- **O que ela PROÍBE**: usar o medido como portão ou como fator de ajuste (é um RESULTADO mostrado como está);
  arredondar o medido; o nome comercial da areia de ensaio no acervo, no código ou na tela.
- **As consequências aceitas**: com o medido exato, 13 dos 17 ensaios ficam dentro do fator 2 no programa; fora:
  E-2 (2.12), E-3 (2.09) e E-4 casos 7 (0.42) e 8 (0.47). O próprio cálculo impresso da norma também sai do fator 2
  contra o medido exato em E-2 (2.11), E-3 (2.04) e E-4 caso 7 (0.46): a norma diz «dentro de ±2» porque divide pelo
  E'' arredondado (0.17 / 0.1 = 1.7). Medido em `arquivos/261218_medidos_apendice_e.txt`; BUGS.md §7.
- **Supersede**: nada (o acervo continua com o cálculo impresso e os critérios «arredondado» e «desvio»).

## D-2026-12-18-4 — a janela de erosão não nasce esticada: a largura da fração presa à proporção (a regra C″)

- **O contexto**: no PC do dono (2026-12-18, roteiro da fase 2) a janela de erosão nasceu com ~2910 × 1086 px
  físicos. A altura bate com 0,784 × 1392; a largura, 0,57 × ~5120: o Qt entregou uma área útil de ~5120 px de
  largura — dois monitores de 2560 lado a lado vistos como uma tela só (hipótese mais forte; a régua reproduz
  2918 px com uma área útil de 5120 × 1392 e a regra desligada).
- **A palavra do dono** (na letra, escrita no print): «proporção da janela na largura, diminuir».
- **A decisão**: uma `JanelaAcessivel` com `fracao_inicial` pode declarar `proporcao_maxima` (largura, altura) em
  inteiros: a largura que a fração pede, por fora, não passa de altura_da_fração × largura // altura (a regra
  C″). A janela de erosão declara 1459 : 1091, a proporção do mesmo print da D-2026-12-18-1. Na área útil do
  print (2560 × 1392) a janela continua 1459 × 1091; numa de 5120 × 1392 nasce 1459 × 1091 em vez de 2918 × 1091.
- **O que ela PROÍBE**: a proporção encolher a janela abaixo do natural (o natural segue vencendo); proporção em
  número de ponto flutuante (a conta é inteira, sem arredondamento escondido).
- **As consequências aceitas**: numa área útil mais «larga» que a do print, a janela nasce um pouco mais estreita
  que a fração da largura: na tela declarada das réguas (1920 × 1040) 1089 px em vez de 1094 (815 × 1459 // 1091).
- **Supersede**: em parte a D-2026-12-18-1 (a fração da largura deixa de valer sozinha; a da altura não muda).

## D-2026-12-18-5 — as análises do projeto como objetos em cadeia; o Properties e o Messages

- **O contexto**: até aqui o projeto guardava UM caso de erosão (`dados["caso_erosao"]`); a abertura de choke não
  ia ao projeto; o dock Properties estava vazio; o Messages tinha duas caixas de texto (os avisos do último
  cálculo e o registro). O dono mandou dois prints marcados (2026-12-18, 21:08 UTC).
- **A palavra do dono** (na letra): na árvore do projeto, «cada análise que realizar fica guardada aqui na árvore
  que tb poderá editar as configurações etc desta forma, toda análise fica em cadeia dentro do tree view… Pensando
  como objeto, cada análise vira um item, se um dia evoluimos para uma análise de CFD, usando os códigos do
  [nome de produto omitido aqui — a regra dos nomes comerciais] por exemplo, ele fica aqui tb, seir interessante no futuro adaptar para uma análise de CFD com malha
  deformavel etc..»; no Properties, «pensa no que add aqui»; no Messages, «log e msg, erros etc... aqui». As fases
  seguem «na ordem» (3, 4, 5). No cartão de decisão escolheu «Estrutura antes da fase 3» (21:08:45 UTC).
- **A decisão**:
  1. Cada cálculo é uma ANÁLISE (`core/analises.py`): id (16 hex), tipo, nome (vazio = o automático), as
     ENTRADAS como o usuário as deixou e as dependências (`depende_de`). Um REGISTRO de tipos (`TIPOS`) diz como
     validar as entradas guardadas e como calcular; hoje `erosao` e `choke_abertura`. Um tipo novo (a rota da
     fase 3, o flexível da fase 4, um CFD futuro) entra como mais uma linha do registro, sem mexer nos outros.
  2. O arquivo do projeto passa ao FORMATO 2 (a lista `analises`; a cadeia conferida ao abrir: ids únicos,
     dependências que existem, sem ciclo). O formato 1 migra ao abrir, em memória: o caso vira a 1.ª análise de
     erosão, com as entradas intactas; o disco só muda no Salvar. Uma análise que a versão não lê (o tipo
     desconhecido, as entradas recusadas) fica intacta no arquivo e o estado diz o motivo.
  3. O RESULTADO não vai ao arquivo: abrir nunca recalcula. Os cálculos valem na sessão e cada análise tem um
     estado — não calculada, calculada, desatualizada (as entradas ou uma análise de cima mudaram depois do
     cálculo), erro de entrada, erro de cálculo, tipo desconhecido.
  4. A árvore mostra uma linha por análise (o nome e o estado), debaixo da análise de que depende. O menu Edit, o
     menu de contexto e o duplo clique: editar as entradas (a janela da análise), recalcular (ela e as de baixo),
     duplicar, renomear, apagar (recusado enquanto outra depender dela). Tools → New … cria a análise no primeiro
     Calcular ou no OK. A janela do choke ganha OK/Cancel e guarda as entradas (fecha `CHOKE-PARAMETROS-PROJETO`).
  5. O Properties resume a análise selecionada — o tipo, o nome, o estado e o motivo; as entradas com os rótulos e
     as unidades da janela dela; os resultados; os avisos do último cálculo; a cadeia (depende de, usada por) —,
     números em `repr`, com os botões Edit inputs… e Recalculate. A edição das entradas fica na janela da análise
     (um lugar só de entrada, com as faixas e a validação).
  6. O Messages é UMA lista: a hora, a gravidade (info, aviso, erro), a análise de origem e o texto; filtra por
     gravidade, copia, exporta (texto UTF-8 com tabulação) e limpa; clicar numa linha seleciona a análise. Os erros
     de arquivo e de cálculo vão também para lá. Os números dos textos de aviso e de erro passam a `repr`
     (fecha `AVISOS-ARREDONDAM`).
  7. O código de CFD que o dono citou é marca registrada: na tela, no código e no GitHub diz-se só «CFD» (a regra
     dos nomes comerciais).
- **O que ela PROÍBE**: gravar resultado no arquivo (um número velho que parece atual); recalcular ao abrir;
  apagar ou reescrever em silêncio uma análise que esta versão não lê; uma segunda fonte de entrada no Properties.
- **As consequências aceitas**: o arquivo salvo por esta versão não abre nas versões de formato 1 (a recusa delas
  é explícita: «formato 2 não suportado»); o nome automático numera pela ordem do tipo na cadeia e muda se uma
  análise de cima sai; as mensagens valem só na sessão (exportam-se, não vão ao projeto).
- **Supersede**: nenhuma.
- **Supersedida em parte** pela D-2026-12-19-4 (itens 5 e 6: os números na TELA saem com as casas escolhidas; o
  `repr` fica na dica, no Copy e no Export).

## D-2026-12-18-6 — a rota (fase 3): as leituras de modelagem da análise de rota — CONFIRMADAS pelo dono

- **O contexto**: a fase 3 do plano da janela principal (a rota de produção e anular, o isométrico colorido pela
  E_L,y, as barras por componente) entra como o primeiro tipo novo de análise do registro (D-2026-12-18-5). O plano
  deixou abertos os pontos abaixo; nenhum é leitura da norma (as equações de cada componente são as mesmas da
  janela de erosão, pelo mesmo executor). BUGS.md §12.
- **A palavra do dono** (na letra): «na ordem» (as fases 3, 4, 5, 2026-12-18 21:08 UTC). Sobre os pontos abaixo,
  nenhuma ainda: são W5 (o caminho conservador declarado) e vão ao roteiro da fase 3 para o dono confirmar.
- **A confirmação do dono** (2026-12-18 23:48 UTC, a Parte E do roteiro da fase 3, marcado por ele): «Confirmo» nas
  sete. As leituras deixam de ser W5: são a palavra do dono. A pergunta do item 7 (a linha anular leva areia?) ficou
  sem resposta; o programa segue com a areia da base. (O RESULTADO publicado em `60ce545` saiu sem as marcas; o
  arquivo marcado que ele mandou na conversa entrou no lugar, BUGS.md §13.)
- **A decisão** (W5):
  1. Uma linha (produção ou anular) usa UM estado de escoamento, o da análise de erosão BASE de que a rota depende
     (exatamente uma): o D, o fluido, a areia, o material, o arranjo e a geometria de solda, sonda e redução. Sem
     hidráulica ao longo da linha; pressão e velocidade que mudam pedem rotas separadas, cada uma com a sua base.
     O componente da própria base não entra. A carcaça flexível e a galeria de choke não servem de base (não são
     componentes de tubulação rígida numa rota).
  2. Entre dois nós, um tubo reto. Curva e tê cego só num nó INTERNO onde a direção muda (a curva com o R em
     diâmetros); solda e sonda só onde a direção NÃO muda; redução só no ÚLTIMO nó (a linha tem um diâmetro só).
     Uma mudança de direção sem curva nem tê é recusada (não se inventa um componente).
  3. O modelo da curva depende só do R: a deflexão do nó é mostrada (graus, `repr`) e NÃO entra no cálculo.
  4. A deflexão é testada contra zero EXATO, sem tolerância: um quase reto (por exemplo 1e-11°, de coordenadas
     digitadas com erro de arredondamento) é recusado com o ângulo na mensagem, e o usuário corrige a coordenada.
  5. Recalcular a rota calcula antes as análises de cima que não estão calculadas (a cadeia inteira de uma vez).
  6. Números da tabela e do CSV só com o ponto decimal, sem separador de milhar, sem nan/inf (a vírgula é
     ambígua entre línguas e é recusada, nunca adivinhada).
  7. A linha anular entra com a areia que a base tiver: com areia zero, toda perda é zero e a tela diz isso. Se a
     linha anular leva areia no uso do dono é a pergunta do plano que segue aberta.
- **O que ela PROÍBE**: tolerância escondida no teste da deflexão; um componente inventado numa esquina; usar a
  deflexão no modelo da curva sem decisão; adivinhar o separador decimal.
- **As consequências aceitas**: coordenadas com erro de arredondamento pedem correção manual; uma linha com
  pressão variável vira várias rotas.
- **Supersede**: nenhuma.

## D-2026-12-18-7 — o desenho da rota: a entrada e a saída marcadas, e os textos e as cotas que se arrastam

- **O contexto**: o roteiro da fase 3 voltou todo OK; no fim, o dono escreveu o que falta no isométrico. Proposta
  na conversa (23:48 UTC): marcar o nó 1 como a entrada e o último como a saída, com um botão que inverte o sentido;
  arrastar os números dos nós, os textos das cotas e os nomes dos eixos, cada um preso ao seu ponto por uma linha
  de chamada; a linha de cota só na perpendicular do tubo, com as pontas presas às do tubo; as posições gravadas no
  projeto, com um botão que volta tudo ao automático; NÃO arrastar os próprios nós (mudaria a coordenada, que é
  física, com a imprecisão do mouse).
- **A palavra do dono** (na letra): «Ficou bom, mas é preciso definir entrada e saída da tubulação, além disso, ser
  possível arrastar com mouse, alterar posição dos textos, dimensões de forma bem dinamica, mas sempre atrelado ao
  ponto para não ficar bagunçado.» (o RESULTADO da fase 3). No cartão de decisão escolheu «Ajustes antes da fase 4»
  (23:49 UTC). Sobre não arrastar os nós: «[ ok]» na Parte E do roteiro do desenho da rota
  (`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_desenho_rota_RESULTADO.md`, linha 149, publicado em `4514532`,
  2026-12-19) — CONFIRMADO.
- **A decisão**:
  1. O sentido do escoamento é a ordem dos nós: o 1.º é a ENTRADA, o último a SAÍDA; o isométrico os marca no texto
     do nó e com uma seta saindo da entrada e outra chegando à saída. «Reverse flow» inverte a ordem dos nós na
     tabela (cada nó com o seu componente e o seu R); a posição dos componentes é conferida de novo no Calcular.
  2. O ARRANJO (`core/geometria/arranjo.py`): o deslocamento de cada texto ao seu ponto e a distância de cada linha
     de cota ao tubo, em metros do papel, pelo nome do texto ou da cota. Mora na análise (`Analise.desenho`, a
     chave "desenho" do arquivo), FORA das entradas: arrastar não desatualiza o cálculo. Vazio, a chave não vai ao
     arquivo (o arquivo sem arranjo fica igual ao de antes); o formato do arquivo continua 2 (uma versão anterior
     guarda a chave intacta como desconhecida). A leitura é estrita: um arranjo errado recusa o arquivo, com o campo.
  3. Os nós NÃO se arrastam (confirmado pelo dono, «[ ok]», 2026-12-19).
- **O que ela PROÍBE**: guardar o arranjo nas entradas (um texto movido desatualizaria o cálculo); um texto solto,
  sem linha de chamada até o seu ponto; mudar coordenada de nó pelo mouse sem decisão.
- **As consequências aceitas**: os desenhos de componente (a erosão) seguem com textos fixos; o arranjo vale pelo
  NÚMERO do nó e pelo par de nós da cota: depois de «Reverse flow», de inserir ou de remover um nó, um texto movido
  segue preso, pela sua linha de chamada, ao ponto que tem aquele número agora (o «Reset layout» volta ao
  automático); o arranjo de um nó removido fica guardado e volta a valer se o nó voltar.
- **Supersede**: nenhuma.

## D-2026-12-19-1 — o riser flexível (fase 4): o MBR de projeto por padrão, o raio do perfil só por escolha

- **O contexto**: a fase 4 do plano da janela principal (o duto flexível: o perfil por pontos ou pela catenária
  estática, a seção, o raio e a perda ao longo do riser). A referência de cálculo, na secção do duto flexível, pede
  o menor diâmetro interno da carcaça e o menor raio de curvatura EM OPERAÇÃO, considerando também o comportamento
  dinâmico, e diz que o MBR de projeto é a escolha conservadora; o modelo de curva vale até R = 50 D. Um perfil
  (importado ou a catenária estática) dá um raio local em cada ponto, mas a catenária estática não tem dinâmica.
- **A palavra do dono** (na letra): no cartão «Qual R do flexível entra no cálculo da erosão ao longo do riser?»
  escolheu «MBR de projeto; perfil por escolha» (2026-12-19 01:03 UTC). Sobre as colunas do arquivo de pontos que o
  programa de análise global dele exporta: «sem resposta po hora» (2026-12-19, na conversa) — o programa lê x, y, z em metros.
- **A decisão**:
  1. Um tipo novo de análise no registro (`core/analises.py`): «riser», com BASE numa análise de erosão de duto
     flexível (o D da carcaça, o MBR de projeto, o escoamento, a areia, o fator da carcaça e a fita vêm dela). Uma
     base de outro componente é recusada (`erro.riser.base_componente`).
  2. O raio da conta: por PADRÃO o MBR de projeto da base — a conta é a da base, ao bit, a mesma no riser inteiro;
     se o perfil tem raio menor que o MBR, um aviso diz onde (`aviso.riser.r_abaixo_mbr`). Só com a caixa «usar o
     raio local do perfil» marcada, cada ponto de raio finito é calculado pelo executor com o caso da base e o MBR
     trocado pelo raio do ponto (`replace(base, mbr=R)`), e governa o ponto de MAIOR perda anual (o primeiro no
     empate; sem a perda anual, a maior por tonelada). Então os avisos: o raio local foi escolhido (a referência pede
     o de operação com dinâmica), a catenária é estática, o menor raio do perfil passa do MBR (menos conservador), e
     os pontos acima de 50 D numa linha só, com quantos e o maior.
  3. O perfil: (a) PONTOS x, y, z [m], z para cima, do topo para o fundo, pelo menos 3, dois seguidos iguais
     recusados; o raio em cada ponto interno é o do círculo pelos três pontos (Menger), infinito no trecho reto, nenhum
     nas pontas; o comprimento ao longo é a soma compensada das cordas. (b) A CATENÁRIA ESTÁTICA pela altura do topo
     acima do fundo h, o ângulo do topo com a vertical θ e o espaçamento Δs: o parâmetro a = h·sen θ/(1 − sen θ), o
     raio R(s) = (a² + s²)/a com s o arco desde o TDP, o menor raio a no TDP — derivados no docstring de
     `core/geometria/catenaria.py` a partir da catenária do cabo sem rigidez, z = a·(cosh(x/a) − 1), fundo plano e
     tangente no TDP; nenhum coeficiente tirado de norma.
  4. A seção: as camadas de dentro para fora com a espessura que o usuário digita; só desenho, não entram na conta.
     Nenhuma espessura é suposta (o projeto não tem cópia licenciada da especificação do duto flexível).
- **As leituras do programa — CONFIRMADAS pelo dono** (as cinco marcadas «[ok ]» ou «[ ok]» na Parte F do roteiro da
  fase 4, `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_fase4_RESULTADO.md`, devolvido 2026-12-19 10:51 UTC; na
  mesma Parte, «[ ok]» na seção só com as espessuras digitadas — a cópia da especificação continua sem resposta):
  1. Os pontos com raio acima de 50 D são CALCULADOS e avisados (o modelo fora da faixa), não tirados da conta.
  2. Os pontos sem raio finito (as pontas dos pontos importados, o trecho reto) não são calculados: ali a tela não
     mostra perda.
  3. No perfil, cada trecho leva a cor da perda do seu ponto de BAIXO.
  4. O arquivo de pontos: o cabeçalho x, y, z em qualquer ordem, o separador «;», a tabulação ou a «,», o ponto
     decimal; outra coluna recusa o arquivo com o cabeçalho esperado (nada convertido por adivinhação).
  5. O desenho do perfil é a vista DESENVOLVIDA: no eixo horizontal, a distância horizontal acumulada desde o topo
     (um perfil que vira em planta aparece desenrolado).
- **O que ela PROÍBE**: usar o raio do perfil sem a caixa marcada; tirar o fator de dinâmica ou o raio de operação
  de memória; espessura de camada ou valor de especificação sem fonte no disco.
- **As consequências aceitas**: o fator de geometria e a erosão tolerável continuam os da base; o raio de operação
  com dinâmica (de uma análise global) só entra como pontos importados; a catenária é um perfil de referência.
- **Supersede**: nenhuma.

## D-2026-12-19-2 — os gráficos de caso com o riser selecionado; as casas decimais vão para a fase 5

- **O contexto**: o roteiro da fase 4 voltou todo OK. Com um riser selecionado, a aba Charts desenhava o raio e a
  perda ao longo do riser, mas a sensibilidade, a vida e o F(α) diziam «nenhuma análise de erosão selecionada».
- **A palavra do dono** (na letra, 2026-12-19 10:51 UTC, com o roteiro marcado): «controle de casas decimais, 3 fica
  bom para tudo, entra na próxima fase junto com a sequencia. nem todos os gráficos para fase 4 estão prontos ainda,
  confirmar e fazer». No cartão «Quais gráficos do riser faltam: são os três que hoje dizem 'nenhuma análise
  selecionada'?» escolheu «Sensibilidade, vida e F(α) no riser» (10:52 UTC).
- **A decisão**:
  1. Com um riser CALCULADO selecionado, a sensibilidade, a vida e o F(α) usam o CASO QUE GOVERNA
     (`ResultadoRiser.caso_governante`, `core/dnv/riser.py`): com o MBR de projeto, o caso da base; com o raio local,
     o caso da base com o MBR trocado pelo raio do ponto que governa. A conta refeita com ele devolve o resultado do
     riser ao bit. A primeira linha do texto abaixo do gráfico diz qual caso é; a sensibilidade ao «MBR» é então a
     perda contra o raio de curvatura. Nenhum número de erosão muda.
  2. O gráfico aberto ao selecionar: vindo de outra análise, ou de um riser ainda sem conta, o raio ao longo do riser
     (a perda, se já estava escolhida), como na fase 4; vindo de um riser calculado (outro, ou o mesmo recalculado),
     o gráfico escolhido fica.
  3. O controle de casas decimais (3 por padrão, «para tudo») entra na FASE 5, junto com o 3D. A forma dele (o que
     cobre, onde se escolhe, o que acontece com o valor exato) é decisão da fase 5; até lá a tela segue em repr.
- **As leituras do programa — CONFIRMADAS pelo dono** (1 e 2 marcadas «[ok ]» na Parte D do roteiro dos gráficos do
  riser, `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_graficos_riser_RESULTADO.md`, devolvido 2026-12-19 11:12
  UTC; o item 3, o que o controle de casas decimais deve cobrir, voltou «[ ok]» sem o texto pedido: a forma fica
  para a proposta da fase 5):
  1. Com o raio local, os três gráficos são os do ponto que governa com o raio dele FIXO: os outros pontos não entram,
     e numa sensibilidade (à velocidade, por exemplo) o ponto que governa não é recalculado ao longo da curva.
  2. Um riser selecionado ainda sem conta: os três gráficos pedem o riser calculado (o texto do riser), não uma
     análise de erosão.
- **O que ela PROÍBE**: um gráfico de caso do riser feito com outro caso que não o que governa sem dizer qual na tela.
- **As consequências aceitas**: as entradas da sensibilidade são as de um flexível (as do escoamento pelo modo, o
  tamanho e a carga da areia, D e MBR — `core/dnv/sensibilidade.py`); a espessura da vida é a que o usuário digita
  (o caso que a janela de erosão abre não traz a espessura da fita).
- **Supersede**: nenhuma.

## D-2026-12-19-3 — a caixa Chart lista só os gráficos que valem para a análise selecionada

- **O contexto**: o roteiro dos gráficos do riser voltou todo OK. A caixa Chart listava os sete gráficos para
  qualquer seleção; com o riser selecionado, «Route: loss per component» ficava em branco com «Select a calculated
  route analysis…» (e, com uma análise de erosão, os dois do riser e o da rota faziam o mesmo).
- **A palavra do dono** (na letra, 2026-12-19 11:12 UTC, com o print da rota em branco e o riser selecionado):
  «único que não fez».
- **A decisão** (a leitura seguida, W5 abaixo): a caixa lista só o que funciona com o que a árvore selecionou
  (`POR_SELECAO`, `gui/graficos/painel.py`): uma análise de erosão, ou nada — a sensibilidade, a vida, o F(α) e a
  validação; uma rota — as barras por componente e a validação; um riser — o raio e a perda ao longo, a
  sensibilidade, a vida, o F(α) e a validação. O gráfico escolhido fica quando está na lista nova; senão, o
  primeiro dela (com o riser, as regras da D-2026-12-19-2 para o raio). Os gráficos e os números não mudam.
- **As leituras do programa — CONFIRMADAS pelo dono** (as três marcadas «[ok ]» na Parte C do roteiro,
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_lista_graficos_RESULTADO.md`, publicado 2026-12-19 11:35 UTC):
  1. Tirar da lista, e não fazer a rota desenhar algo com o riser: um riser não tem componentes de rota; a perda ao
     longo do riser é o gráfico dele.
  2. A validação (os ensaios medidos) fica em todas as listas: ela não depende da análise selecionada.
  3. Com uma rota selecionada, a sensibilidade, a vida e o F(α) saem da lista (cada componente da rota tem o seu
     caso; escolher um deles seria outra decisão).
- **O que ela PROÍBE**: um gráfico na lista que, com aquela seleção, só mostra «selecione outra análise».
- **Supersede**: nenhuma.

## D-2026-12-19-4 — as casas decimais da tela: 3 por padrão, o valor exato na dica e no Copy

- **O contexto**: até aqui a tela mostrava todo número em `repr` (os 17 dígitos que o float guarda: «0.014213562373095
  049»). O dono pediu, no roteiro da fase 4, o controle das casas decimais para a fase 5 (D-2026-12-19-2, item 3).
- **A palavra do dono** (na letra): «controle de casas decimais, 3 fica bom para tudo, entra na próxima fase junto
  com a sequencia» (2026-12-19 10:51 UTC); «VAMOS PARA FASE 5» (11:37 UTC); no cartão «Onde vale o controle de casas
  decimais (padrão 3)?» escolheu «Tela toda; exato na dica e Copy» (11:37 UTC): as tabelas, o Properties, o Messages
  e as cotas do desenho com N casas (o menu View, de 0 a 10); abaixo de 0.001, a notação científica (1.234e-05); a
  dica (passar o mouse) e o Copy dão o valor exato; os arquivos guardam tudo.
- **A decisão**: View → Decimal places, de 0 a 10, 3 por padrão (`idiomas/numeros.py`, `CASAS_PADRAO`). Todo número
  float que a tela ESCREVE (as tabelas das janelas e da aba Results, o Properties, o Messages, a legenda e as cotas do
  desenho, os textos de situação e dos gráficos) sai com N casas fixas; um número diferente de zero com |x| < 10^−N
  sai em notação científica com N casas na mantissa (a regra que o cartão mostrou com N = 3). O valor exato (`repr`)
  fica na dica, no Copy (Ctrl+C e o menu de contexto) e no Copy/Export do Messages. A escolha mora nas configurações
  do usuário (como a língua), não no projeto; o arquivo do projeto e as contas guardam o float inteiro.
- **As leituras do programa — CONFIRMADAS pelo dono** (as seis marcadas «[ok ]» ou «[ ok]» na Parte E do roteiro,
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_fase5_RESULTADO.md`, recebido 2026-12-19 13:47 UTC):
  1. As caixas de ENTRADA das janelas não mudam: elas mostram o que foi digitado, com as casas próprias delas (uma
     caixa de N casas arredondaria o valor que o usuário digitou).
  2. O menu ganha a opção «All digits (exact value)»: a tela inteira volta ao `repr` (o comportamento anterior), para
     quem quiser ler o número inteiro sem passar o mouse.
  3. O separador decimal é sempre o ponto, nas três línguas (como era): o Copy cola o mesmo número em qualquer língua.
  4. Uma contagem (o número de pontos, o nó, o caso) não ganha casas: é inteira.
  5. Uma janela já aberta fica com as casas (e a língua) de quando abriu; a mudança vale na próxima vez que ela abrir.
  6. Os números dos eixos dos gráficos seguem a escala do matplotlib (os marcadores do eixo não são dado); os textos
     dos gráficos seguem as casas escolhidas.
- **O que ela PROÍBE**: arredondar o valor guardado, o arquivo ou a conta pela escolha da tela; um número na tela sem
  o exato na dica e no Copy; formatar número no texto da língua (`:.3f` num texto de `idiomas/`: a regra de
  `AVISOS-ARREDONDAM` continua, o texto leva `{x!r}` e o tradutor escreve com as casas).
- **As consequências aceitas**: a tela não mostra mais, por padrão, a diferença de último bit entre dois números; quem
  confere ao bit usa a dica, o Copy ou «All digits».
- **Supersede**: em parte a D-2026-12-18-5, itens 5 e 6 (os números do Properties e do Messages em `repr` NA TELA): o
  `repr` passa à dica, ao Copy e ao Export.

## D-2026-12-19-5 — a vista 3D da rota e do riser (fase 5)

- **O contexto**: a última fase do plano da janela principal (`JANELA-FASES-3-A-5`): «3D da rota e do riser, tubos
  coloridos pela erosão, girar e aproximar, a mesma geometria do 8 e do 10» (o plano), com pyqtgraph.opengl (a
  biblioteca recomendada no plano para a fase 5).
- **A palavra do dono** (na letra): «VAMOS PARA FASE 5» (2026-12-19 11:37 UTC).
- **A decisão**: a caixa ao lado do título da aba Model oferece, na rota, «Isometric» e «3D view» e, no riser,
  «Profile», «Cross-section» e «3D view» (a escolha é lembrada por tipo de análise). A vista 3D desenha a cena do
  domínio (`core/geometria/cena3d.py`, `malha3d.py`) com os mesmos nós e pontos do isométrico e do perfil, cada peça
  na cor da perda do seu item (a mesma escala dos desenhos 2D); girar, mover e aproximar com o mouse; «Fit view»
  volta à linha inteira vista da direção do isométrico; exporta PNG. Nenhum número de erosão muda (catraca PROVA).
- **As leituras do programa — CONFIRMADAS pelo dono** (as oito marcadas «[ok ]» ou «[ ok]» na Parte E do roteiro,
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_fase5_RESULTADO.md`, recebido 2026-12-19 13:47 UTC):
  1. O nó da rota é o ponto onde as linhas de centro dos trechos se cruzam (o vértice, como no isométrico). A curva é
     desenhada como o arco de raio R·D tangente aos dois trechos (a tangente T = R·D·tan(δ/2) encurta cada trecho),
     em cordas de no máximo 5°.
  2. Uma curva que não cabe no trecho com o próprio R (as tangentes das duas pontas somam mais que o comprimento, com
     TODAS as curvas no seu R: a regra é simétrica, sem escolher qual encolher) é desenhada como canto e uma nota diz
     os nós; a conta usa o R como foi dado. Não vira aviso no Messages (a conta não depende da geometria da curva).
  3. O tubo tem o diâmetro VERDADEIRO na escala dos comprimentos, sem exagero: na rota, o D interno da base; no riser,
     o externo das camadas (D + 2·Σt) ou, sem camadas, o D da base — a legenda diz qual. Para a linha não sumir numa
     rota longa, a linha de centro, na mesma cor, tem largura fixa na tela (3 pixels) e fica por cima do tubo.
  4. A solda e a sonda são um colar (raio 1.25·D/2, comprimento 0.25·D); o tê cego ganha o lado fechado (um toco de
     1 D tampado, na direção do trecho que chega); a redução é um tronco de cone de 1 D, de D a D2. São marcas de
     tamanho esquemático (uma nota diz), como a junta do isométrico.
  5. No riser, dois trechos seguidos emendam em meia-esquadria até 90° de deflexão; acima disso (um ponto que vira
     para trás), a junta redonda (uma esfera de raio D/2). Na catenária, o fundo é a grade no plano do TDP.
  6. Sem a análise de erosão base (sem o D), só a linha de centro; sem OpenGL na tela, um aviso no lugar da imagem
     (o 2D e a legenda mostram os mesmos dados). A vista 3D exporta só PNG (não há forma vetorial).
  7. Os textos do 3D (os números dos nós, o topo, o TDP, os eixos) não se arrastam: o arranjo continua só no 2D.
  8. Enquanto a vista é a do «Fit view» (nenhum giro, movimento, zoom ou tecla depois), mudar o tamanho da janela ou
     dos painéis refaz o ajuste; depois de um gesto do usuário, a câmera dele fica (BUGS.md §18 h).
- **O que ela PROÍBE**: exagerar o diâmetro ou distorcer uma escala sem dizer; uma coordenada calculada na tela (toda
  coordenada nasce em `core/geometria/`); mudar o R da conta por causa do desenho.
- **As consequências aceitas**: numa rota de quilômetros o tubo só aparece de perto (a linha de centro mostra o
  traçado e as cores); a perspectiva não mede (as medidas estão na legenda e no isométrico).
- **Supersede**: nenhuma.

## D-2026-12-19-6 — as camadas da seção do riser pela especificação do duto flexível

- **O contexto**: o débito `FLEX-ESPECIFICACAO` (a seção do riser desenhava só o que o usuário digitava, sem cópia da
  especificação de dutos flexíveis no projeto). O dono pôs no projeto a cópia licenciada dele da especificação de
  dutos flexíveis não aderidos (a 5.ª edição, maio de 2014), copiada para `arquivos/fontes/` (fora do git, como a
  norma de erosão). Lidas nas páginas RENDERIZADAS (a cópia é digitalizada, sem texto): a Tabela 1 (pp. 22–23, as
  camadas), a Tabela 2 (p. 26, as famílias de produto do duto não aderido, com as notas 1 a 7), a 4.3.4 (p. 21) e a
  Figura 6 b) (p. 24, a pilha do furo rugoso).
- **A palavra do dono** (na letra): «é a que eu tenho, pode usar essa mesmo, as revisões não apresentam grandes
  alterações» (2026-12-19 17:19 UTC, com a cópia); «2 e 3» (17:22 UTC: a especificação nas camadas, depois os dois
  débitos do plano); na pergunta «Como a API 17B entra nas camadas da seção do riser?», a escolha «Nomes, família e
  conferência» (17:23 UTC).
- **A decisão**: os tipos de camada passam a ser os da especificação (11: os 10 da Tabela 1 que são camadas, mais a
  camada externa de proteção da Tabela 2, linha 9); a janela do riser ganha a «família do produto» (não informada,
  II ou III), o botão que põe a pilha típica da família na tabela vazia (as espessuras ficam em branco, para o
  usuário) e a conferência da pilha, que dá avisos. A seção continua SÓ DESENHO: nenhum número da erosão muda
  (catraca PROVA). O código é `core/geometria/secao_flexivel.py` (as fontes de cada regra no docstring).
- **As leituras do programa — CONFIRMADAS pelo dono** (as sete marcadas «[ok ]» na Parte F do roteiro,
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_camadas_RESULTADO.md`, publicado pelo dono em `ddbb6f8`,
  2026-12-19 18:49 UTC):
  1. Os nomes na tela são os da Tabela 1 (em inglês, na grafia britânica do programa: «armour»), traduzidos em
     português e espanhol; as sete chaves de antes ficam (os arquivos gravados continuam lidos). A antiga «Anti-wear
     tape» passa a «Antiwear layer» (a Tabela 1: «applied as a tape or an extruded layer»).
  2. Só as famílias de furo RUGOSO, II e III: a conta do riser é a erosão da carcaça, e a família I (furo liso) não
     tem carcaça (a Tabela 2, linha 1).
  3. A pilha típica é a das linhas 1 a 6 da Tabela 2 para a família, na ordem da Figura 6 b), com DUAS armaduras de
     tração (a nota 3: «generally is either two or four»): II = carcaça, barreira de pressão interna, 2 armaduras de
     tração, capa externa; III = a mesma com a armadura de pressão depois da barreira. As opcionais e as não
     estruturais (isolamento, antiflambagem, antidesgaste, camada externa de proteção) não entram: o usuário as
     acrescenta. O botão só age com a tabela VAZIA (nunca apaga nem troca uma camada dada).
  4. A conferência dá AVISOS, nunca erro (a especificação admite variações: as notas 1, 2 e 4), e só com camadas: com
     a família, um aviso por tipo da pilha típica que falta e um pela armadura de pressão na família II (a 4.3.4);
     com ou sem família, um pela quantidade ÍMPAR de armaduras de tração (a Tabela 1: «cross wound for torsional
     balance») e um por regra de ORDEM quebrada (13 regras, cada uma com a fonte no docstring; «A dentro de toda B»,
     ou «A dentro da B mais de fora» quando a especificação admite mais de uma capa externa). Cada aviso diz os
     números das camadas.
  5. Os avisos entram por último na lista do cálculo do riser (o Messages, o resumo da janela, o Properties): saem
     ao Calcular, não ao digitar.
  6. A família é opcional no arquivo: sem ela, a chave nem vai (o arquivo de antes sai igual, byte a byte); a
     família aparece no Properties e, quando dada, na legenda da seção.
  7. Nenhum texto da tela nomeia a especificação nem cita tabela ou secção dela (como a D-2026-12-18-2); o código e
     os documentos citam.
- **O que ela PROÍBE**: pôr na tela uma espessura ou qualquer valor tirado da especificação; copiar texto, tabela ou
  figura dela no repositório; a conferência parar o cálculo.
- **As consequências aceitas**: uma pilha que a especificação admite por uma variação (uma subcamada, uma capa
  externa entre outras) pode receber um aviso — o usuário lê e decide; a família I não tem pilha típica.
- **Supersede**: nenhuma; fecha `FLEX-ESPECIFICACAO`.

## D-2026-12-19-7 — os parâmetros da aba Charts gravados com cada análise

- **O contexto**: o débito `GRAF-PARAMETROS-PROJETO` (os controles da aba Charts voltavam aos iniciais ao abrir o
  projeto).
- **A palavra do dono** (na letra): «2 e 3» (2026-12-19 17:22 UTC: depois da especificação, os débitos do plano).
- **A decisão**: os controles da sensibilidade e da vida que o usuário muda vão à análise selecionada
  (`Analise.graficos`, a chave "graficos" do arquivo, FORA das entradas, como o arranjo do desenho) e voltam ao
  selecioná-la, depois de um cálculo e ao abrir o projeto (`core/parametros_graficos.py`, `gui/graficos/painel.py`).
- **As leituras do programa — CONFIRMADAS pelo dono** (as sete marcadas «[ok ]» na Parte F do roteiro,
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_camadas_RESULTADO.md`, publicado pelo dono em `ddbb6f8`,
  2026-12-19 18:49 UTC):
  1. POR ANÁLISE, não pelo projeto: cada análise tem o seu caso, e a faixa da entrada variada é a do caso dela.
  2. Guardam-se a entrada variada, a saída, a faixa, os pontos, a espessura admissível e o horizonte. O tipo de
     gráfico não se guarda: ele segue a seleção (D-2026-12-19-3).
  3. Guarda-se no gesto (não precisa do Draw); o que o programa põe nos controles não guarda; o * do título mostra
     que há o que salvar. Trocar um parâmetro não desatualiza o cálculo.
  4. A análise sem nada guardado mostra os valores INICIAIS (a primeira entrada variada com a faixa 0.25× a 2× do
     caso, 101 pontos, 3.0 mm, 25 anos), não os que ficaram da análise vista antes (antes, os pontos, a espessura e o
     horizonte passavam de uma análise para a outra na sessão).
  5. Recalcular não volta aos iniciais (antes, todo cálculo voltava a faixa a 0.25× a 2×).
  6. Um valor guardado que não vale para o caso de agora (o campo que o componente não tem, a faixa fora da caixa
     ou com casas a mais) fica no valor inicial, sem mensagem.
  7. Duplicar a análise copia os parâmetros; sem parâmetros, a chave nem vai ao arquivo (o de antes sai igual).
- **O que ela PROÍBE**: arredondar o valor guardado para caber na caixa (ou entra exato, ou fica o inicial); guardar
  dentro das entradas.
- **As consequências aceitas**: quem quer a mesma espessura admissível em várias análises a digita em cada uma.
- **Supersede**: nenhuma; fecha `GRAF-PARAMETROS-PROJETO`.

## D-2026-12-19-8 — o zoom e o arraste do desenho 2D ficam quando a vista muda de tamanho

- **O contexto**: o débito `DES-ZOOM-REDIMENSIONAR` (o zoom e o arraste do desenho da aba Model voltavam ao ajuste
  inteiro a cada mudança de tamanho da janela ou dos painéis).
- **A palavra do dono** (na letra): «2 e 3» (2026-12-19 17:22 UTC).
- **A decisão**: a mesma regra da vista 3D (D-2026-12-19-5, leitura 8), no desenho 2D (`VistaDesenho`,
  `gui/desenhos/vista_modelo.py`).
- **As leituras do programa — CONFIRMADAS pelo dono** (as cinco marcadas «[ok ]» ou «[ ok]» na Parte F do roteiro,
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_camadas_RESULTADO.md`, publicado pelo dono em `ddbb6f8`,
  2026-12-19 18:49 UTC):
  1. Enquanto a vista é a do ajuste inteiro (o desenho novo ou o «Fit view» foi o último a mexer nela), mudar de
     tamanho refaz o ajuste.
  2. Depois da roda, do arraste do FUNDO ou de uma tecla que rola a vista, mudar de tamanho guarda o zoom e o ponto
     que está no centro da vista.
  3. Arrastar um texto ou uma linha de cota não muda a vista: ela continua ajustada.
  4. «Fit view», trocar de análise ou de desenho voltam ao ajuste inteiro.
  5. O zoom não vai ao arquivo (só o arranjo dos textos e das cotas vai).
- **O que ela PROÍBE**: refazer o ajuste por cima do zoom do usuário sem um gesto dele.
- **As consequências aceitas**: com o zoom do usuário, encolher muito a janela pode deixar parte do desenho fora da
  vista até o «Fit view».
- **Supersede**: nenhuma; fecha `DES-ZOOM-REDIMENSIONAR`.

## D-2026-12-19-9 — a abertura mínima de choke nas abas Model e Charts: o esquema 2D e 3D e os dois gráficos da Figura 4-8

- **O contexto**: com a análise de abertura mínima de choke selecionada, as abas Model e Charts diziam «No erosion
  analysis selected» (BUGS.md §24): a análise não tinha desenho nem gráfico, e o texto parecia dizer que o desenho
  tinha sumido. O plano da fase CFD tinha posto o conserto na F5, junto do CFD do choke.
- **A palavra do dono** (na letra): «estamos com problemas no chocke, quando rodamos a análise de erosão, tudo certo,
  o desenho está ok, quando aplicamos a análise de choque, o desenho some, não consigo plotar gráficos etc.. não
  temos o desenho 2D ou 3D do choke, pode ser por isso. fazemos juntos com o CFD» (2026-12-19 19:13 UTC); e depois
  «lembrando que o problema do choke e agora, om o que temos já registrado no pc e no git» (19:24 UTC): agora, sobre
  o publicado, e não com o CFD.
- **A decisão**: o choke ganha, sem física nova e sem entrada nova, o corte esquemático e a vista 3D na Model e os
  gráficos «abertura mínima × V_c» e «V_c × queda de pressão» na Charts (`core/dnv/choke_graficos.py`,
  `core/geometria/choke_corte.py`, `choke_3d.py`, `gui/graficos/choke.py`); um tipo de análise sem desenho nem
  gráfico diz qual é. Nenhum número muda (a catraca PROVA). As dimensões do choke e o CFD continuam na F5 do plano
  (`CHOKE-GEOMETRIA`).
- **As leituras do programa — CONFIRMADAS pelo dono** (as oito marcadas «[ok ]» ou «[ ok]» na Parte F do roteiro,
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_choke_RESULTADO.md`, publicado pelo dono em `2a2ab46`,
  2026-12-19 20:14 UTC; as 33 marcas do roteiro todas OK, o Windows `SUITE: PASS passed=526 … skipped=2`):
  1. O desenho é um ESQUEMA de choke de gaiola em ângulo (o tipo de choke da orientação da Figura 4-8), sem escala e
     sem cota: a análise não tem as dimensões do choke (só P1, P2, ρ1,m, ρ2,m e a carga). Entrada horizontal com
     P1, saída para baixo com P2, o caminho do escoamento tracejado pelas janelas da gaiola, onde vale a V_c.
  2. A posição do obturador é ilustrativa e NÃO mostra a abertura: o Cv da gaiola contra o curso do obturador
     depende do projeto da guarnição (dito na nota).
  3. A vista 3D é o mesmo esquema, com o corpo e a gaiola cortados (a metade da frente tirada) para mostrar o
     obturador e as janelas; a entrada vem pelo −y (o texto P1 não cobre o tubo); os nomes das peças são textos do
     desenho, e a legenda traz só as grandezas (8 linhas, sem barra de rolagem).
  4. «Abertura mínima × V_c»: os degraus da linha da tabela que vale para a carga do caso, a faixa recomendada (da
     abertura mínima a 100 % do Cv máximo) e o ponto de operação; a ponta de baixo de cada faixa de velocidade
     pertence a ela (círculo cheio) e a de cima não (vazado), e a última fecha em 400 m/s (a D-2026-12-17-2, leitura
     8); acima de 400 m/s nenhuma abertura, e a V_c do caso vai como linha tracejada.
  5. «V_c × queda de pressão»: a equação da Figura 4-8 com ρ1,m, ρ2,m e P1 do caso FIXOS e P2 de P1 a zero (201
     pontos); as quedas em que a V_c chega a 50, 100, 200 e 400 m/s, e a fronteira acima de P1 dita «não alcançada»;
     numa linha real ρ2,m muda com P2 — a curva é a equação com os números do caso, não um modelo do escoamento (dito
     no texto).
  6. A caixa Chart com o choke selecionado: os dois gráficos do choke e a validação (como a D-2026-12-19-3); vindo de
     outra análise abre na «abertura mínima × V_c», e de um choke para outro fica o gráfico escolhido.
  7. Um choke sem conta: o desenho com as entradas e a nota «Calculate the analysis…»; a Charts pede o cálculo.
  8. Uma análise de um tipo que esta versão não lê (de um arquivo mais novo): as abas dizem «This analysis (<tipo>)
     has no drawing.» e «… has no charts of its own …», com o nome do tipo, e a Charts lista só a validação.
- **O que ela PROÍBE**: uma cota, uma escala ou uma posição do obturador que pareça medida no esquema; tirar da
  curva V_c × ΔP uma ρ2,m que muda com P2 sem um modelo dito; dizer «nenhuma análise de erosão selecionada» com uma
  análise de outro tipo selecionada.
- **As consequências aceitas**: o esquema é o mesmo para todo choke (as dimensões só entram com a F5 do plano).
- **Supersede**: nenhuma decisão; muda o que o manual dizia («as abas Model e Charts não desenham a abertura de
  choke»).

## D-2026-12-19-10 — os manuais do usuário e técnico: português e inglês, as equações e os desenhos editáveis, a norma só citada

- **O contexto**: a ordem do dono para depois das camadas (2026-12-19 18:44 UTC): o manual do usuário e o manual
  técnico com todas as equações e os métodos, e depois a fase CFD. O plano (o documento do plano da fase CFD e dos
  manuais, decisões D1 a D10) recomendou: D10a — os manuais primeiro em português, depois nas outras línguas; D10b —
  o menu Help abre o manual; D10c — o que o manual técnico faz com as tabelas da norma licenciada. Antes desta
  sessão havia um manual só (`docs/manual/MANUAL.md`, o do usuário, em português com os nomes da tela em inglês).
- **A palavra do dono** (na letra): «aceita as recomendações» (2026-12-19 18:56 UTC, as D1 a D10 do plano); sobre a
  D10c, «Só citar a tabela e o código» (19:06 UTC); «SIM» (20:15 UTC, começar os manuais); «todas as equações devem
  ser editávies assim como os desenhos» (20:15 UTC); «apenas em portugues e ingles os manuais» (20:23 UTC).
- **A decisão**:
  1. Dois manuais, em `docs/manual/<língua>/`: `MANUAL_USUARIO.md` (o que a tela mostra, com o projeto de exemplo
     passo a passo) e `MANUAL_TECNICO.md` (cada equação, cada método, de onde vem cada número e a matriz de rastreio
     equação → função → régua). `docs/manual/MANUAL.md` passa a ser o índice. Só português e inglês (a tela continua
     em três línguas); o português primeiro (esta sessão), o inglês na etapa 2.
  2. O manual técnico CITA a tabela da norma e o nome no código, e não copia as constantes das tabelas (as
     propriedades dos materiais e dos agentes, os limites da Tabela 4-1, as constantes do black oil, os fatores de
     geometria, as aberturas da Figura 4-8, o C1 da galeria, os A, B, C e k ao lado da Eq. 3.3). As equações e as
     relações vão escritas por inteiro, com os coeficientes que fazem parte delas (o 2.5 do C1 da curva, o
     8.0·10⁻¹⁰ da Eq. 4.21).
  3. A régua `tests/unit/test_manuais.py`: toda equação citada no código está na matriz do manual técnico e toda
     equação da norma (3.1 a 3.4, 4.1 a 4.63) tem a sua linha e aparece no corpo; cada função e cada régua das
     matrizes existe; o apêndice das mensagens e o projeto de exemplo são os que o script gera; nenhuma constante de
     tabela copiada; toda imagem e todo link interno existem.
- **As leituras do programa — CONFIRMADAS pelo dono** (as quatro marcadas «[ok ]» na Parte F do roteiro,
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_manuais-word_RESULTADO.md`, enviado pelo dono em 2026-12-20 11:03
  UTC; a leitura 4 já na forma mudada pela D-2026-12-19-11):
  1. «Editáveis» = texto que se edita sem ferramenta especial: as equações em LaTeX dentro do Markdown (o GitHub as
     mostra formatadas; nenhuma equação em imagem), os diagramas em Mermaid, os desenhos e os gráficos em SVG com o
     texto como texto, gerados do próprio programa por `scripts/manual_figuras.py` a partir do projeto de exemplo
     (`docs/manual/exemplos/projeto_exemplo.json`). As capturas de tela e as vistas 3D ficam PNG (uma foto de tela e
     uma imagem de OpenGL não têm forma vetorial) e também saem do script.
  2. O manual do usuário em português usa os nomes da tela em português, com o nome em inglês entre parênteses na
     primeira vez (a tela abre em inglês).
  3. O projeto de exemplo: a curva do exemplo da secção 4.7, uma rota de seis nós sobre ela, o flexível canônico do
     acervo, um riser pela catenária (h = 1500 m, θ = 8°, Δs = 50 m) com o raio de projeto (o padrão da
     D-2026-12-19-1) e a seção típica da família II com espessuras de exemplo ditas digitadas, e a abertura de choke
     de 100 → 40 bara.
  4. Etapa 2 (D10b): **Help → User manual / Technical manual** abre a página do GitHub na língua da tela e, sem rede,
     o arquivo local; a tela em espanhol abre o manual em inglês.
- **O que ela PROÍBE**: copiar para os manuais um valor de tabela da norma ou da especificação de dutos flexíveis
  (cita-se a tabela e o código); uma equação em imagem; uma figura de manual desenhada à mão fora do programa; um
  manual em espanhol.
- **As consequências aceitas**: quem lê o manual técnico precisa da norma (a cópia licenciada) para os valores das
  tabelas, ou do código (o nome dito em cada linha).
- **Supersede**: a D10a do plano no ponto das línguas (ela previa as três).

## D-2026-12-19-11 — os manuais em Word e em PDF, gerados do Markdown

- **O contexto**: a etapa 1 da D-2026-12-19-10 entregou os manuais em Markdown. O dono perguntou (2026-12-19 22:54
  UTC) «me fala como uma pessoa vai ler o manual em .md?»: o Markdown só se lê bem no site do GitHub (com rede) ou num
  editor com pré-visualização; no Bloco de Notas as equações aparecem como `$$…$$`.
- **A palavra do dono** (na letra): à proposta de gerar do mesmo texto um Word (.docx) editável, com as equações
  nativas do Word, e um PDF para leitura, que o menu Help abre, com o Markdown como fonte no git: «sim, word né... era
  para ter sido assim desde o começo, mas tá bom» (22:55 UTC).
- **A decisão**:
  1. Cada manual sai também em `docs/manual/<língua>/MANUAL_*.docx` e `MANUAL_*.pdf`, gerados do Markdown por
     `scripts/manual_word.py` (o pandoc 3.1.3 lê o Markdown; o mesmo texto vai ao Word e ao PDF). O Markdown continua
     a fonte: uma correção feita no Word volta para o Markdown, e os dois arquivos são refeitos.
  2. No Word cada equação é uma equação nativa (OMML), editável no editor de equações; as figuras vão dentro do
     arquivo (cada SVG com a imagem de reserva em PNG); os diagramas Mermaid vão como PNG desenhado do texto do bloco.
  3. A régua `tests/unit/test_manuais.py` confere que o Word e o PDF são os do Markdown atual (a impressão digital
     do texto e de cada imagem nas palavras-chave dos dois), que o Word tem cada equação como equação do Word e
     nenhum LaTeX em texto, e que cada figura e cada diagrama estão dentro do .docx.
- **As leituras do programa — CONFIRMADAS pelo dono** (as quatro marcadas «[ok ]» ou «[ ok]» na Parte F do roteiro,
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_manuais-word_RESULTADO.md`, 2026-12-20 11:03 UTC; a Parte D, o Word
  e o PDF no PC dele, toda OK):
  1. O PDF é composto pelo XeLaTeX a partir do mesmo texto, e não convertido do .docx: o PDF pelo LibreOffice foi
     medido e recusado (o importador de equações dele mostrou «\(Eq. 4.4\)» e cortou a Eq. 3.3 em «F(α) = A ¿», com o
     OMML do .docx certo). O PDF e o Word têm o mesmo texto, as mesmas equações e as mesmas figuras; a paginação e a
     tipografia diferem.
  2. A página: A4 retrato, margens de 2 cm, corpo de 11 pt, o número da página no rodapé; as tabelas com grade e as
     larguras das colunas pelo texto delas.
  3. Os dois comandos (`diagramas` e `word`) rodam só na nuvem ou no Linux (pandoc, rsvg-convert, XeLaTeX, node), como
     as figuras; no Windows só a régua roda (ela lê os arquivos com a biblioteca padrão).
  4. Para isso, seis blocos de equações do manual técnico que passavam da margem do PDF (as relações do black oil
     ao lado das Eq. 4.14 e 4.17, a Eq. 4.30 com a definição de γ, as Eq. 4.40 a 4.42, 4.47 e 4.48, 4.55 e 4.56,
     4.61 e 4.62) foram partidos em blocos menores, e um subscrito com «ç» virou texto (GF_carcaça); nenhuma equação
     mudou (a ida e volta do Word confere as 450 equações contra o LaTeX).
- **Muda**: a leitura 4 da D-2026-12-19-10 (o menu Help, etapa 2) passa a abrir o PDF local na língua da tela (o
  espanhol abre o inglês); a página do GitHub fica como o lugar do Markdown.

## D-2026-12-20-1 — os manuais organizados num padrão normativo (o estilo das Diretivas ISO/IEC, Parte 2)

- **O contexto**: depois de ler os manuais da D-2026-12-19-11 no Word e no PDF, o dono pediu outra organização.
- **A palavra do dono** (na letra, 2026-12-20 10:56 UTC): «senti falta de uma organização nos documentos, algumas
  imagens sairam com erros na hora do print, as imagens eu ajusto, mas a organização precisa melhorar, referenciar
  tabelas, figuras equações, de forma profissional, seguindo um padrão normativo, cabeça. vamos fazer o push e avançar,
  fazemos isso junto com o próximo passo». À pergunta «Qual padrão normativo usar para organizar os manuais no próximo
  passo?», a escolha (10:56 UTC): «Estilo ISO (Diretivas ISO/IEC 2)» — «Seções numeradas, Figura N, Tabela N e Eq.
  (N.n) com remissão, cabeçalho com título e revisão; o mesmo padrão serve ao pt e ao en.»
- **A decisão**: os dois manuais, em português e em inglês, passam a seguir a organização das Diretivas ISO/IEC,
  Parte 2: as secções numeradas; cada figura, tabela e equação numerada e com legenda, e citada no texto pelo número
  (a remissão); o cabeçalho com o título e a revisão. Entra junto com a etapa 2 (`MANUAIS-EN`), antes da tradução; o
  débito `MANUAIS-ORGANIZACAO` até lá. O push dos manuais como estão vai antes, a pedido do dono.
- **As leituras do programa — CONFIRMADAS pelo dono** (as duas marcadas «[ok ]» na Parte F do roteiro,
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-20_manuais_iso_RESULTADO.md`, 2026-12-20 21:08 UTC; a 1 na forma da
  leitura 4 da D-2026-12-20-2):
  1. «cabeça» lido como o cabeçalho de página (o título do manual e a revisão).
  2. «as imagens eu ajusto»: as figuras e as capturas saem do programa por `scripts/manual_figuras.py`; um ajuste
     feito à mão no arquivo se perde na próxima geração. As imagens com erro que o dono apontar são corrigidas no
     gerador (ou no programa, se o erro for dele).

## D-2026-12-20-2 — os manuais em português na organização ISO, com as imagens corrigidas e os mapas mentais

- **O contexto**: a D-2026-12-20-1 pôs a organização ISO na etapa 2. Antes da tradução, o dono leu o Word e o PDF da
  etapa 1 e apontou as imagens com erro (2026-12-20 17:48 UTC, com 5 imagens e o `log.txt` da corrida do roteiro).
- **A palavra do dono** (na letra): «a do choke saiu sem o azul da %, essa era a intenção mesmo? A da linha está com
  tudo trepado em cima do outro as informações, pode fazer um geral e ter imagens detalhadas menores, ok? As imagens
  das linhas nem aparecem, ex, pg 24 / manual técnico: podemos fazer estilo mapa mental, mandei a imag, ficou um pouco
  bagunçado».
- **A decisão**: os dois manuais em português saem na organização ISO agora, com as imagens corrigidas, para o dono
  revisar antes do inglês (`MANUAIS-EN`, que nasce já nessa organização). As linhas que sumiam eram do programa: o SVG
  exportado (BUGS.md §27), corrigido no programa e não só nas figuras.
- **As leituras do programa — CONFIRMADAS pelo dono** (as seis marcadas «[ok ]» ou «[ok]» na Parte F do roteiro,
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-20_manuais_iso_RESULTADO.md`, 2026-12-20 21:08 UTC; as Partes A e D, o
  SVG no Word e os manuais no Word e no PDF do PC dele, todas OK; a suíte do Windows
  `SUITE: PASS passed=567 failed=0 errors=0 skipped=2` no `def77c3`, mandada às 21:09 UTC):
  1. «sem o azul da %, essa era a intenção mesmo?» lido como «não»: a captura da abertura mínima de choke (Figura 9
     do manual do usuário) é feita DEPOIS do Calcular, com a célula da faixa de operação destacada em azul na tabela
     de orientação; o script clica Calcular em toda janela de entrada antes da captura e recusa a janela sem
     resultado.
  2. «fazer um geral e ter imagens detalhadas menores»: a janela da rota sai inteira numa captura (a Figura 14, a
     janela em 1100 × 880 px, onde as colunas cabem sem rolagem) e mais duas de detalhe, recortadas das tabelas no
     tamanho de todo o conteúdo: a tabela dos nós (Figura 15) e a dos resultados (Figura 16); o texto cita cada uma
     onde fala dela. A janela do riser sai em 1100 × 1300 px, inteira, pela mesma razão.
  3. «estilo mapa mental»: os dois diagramas do manual técnico (a Figura 1, o caminho de uma conta de erosão; a
     Figura 2, a cadeia das análises do projeto) são mapas mentais do Mermaid: o assunto no centro, um ramo por etapa
     com o título, a referência, o módulo do código e as grandezas em linhas separadas, uma cor suave por ramo. O
     arranjo dos ramos do Mermaid não segue a ordem do texto; por isso cada ramo leva o número da etapa («1 ·» …).
  4. A organização ISO, nos dois manuais: o título e, na linha de baixo, a edição e a data («Edição 2 —
     2026-12-20»; a edição 1 é a da etapa 1), que vão também ao cabeçalho de cada página do Word e do PDF (o título à
     esquerda, a edição à direita); depois o Sumário (com link para cada seção), o Prefácio e a Introdução (0.1,
     0.2…); as seções numeradas 1 Escopo, 2 Referências normativas, 3 Termos e definições (no técnico, também os
     símbolos), e as do assunto; os anexos informativos (o técnico: o Anexo A, a matriz de rastreio; o do usuário: o
     Anexo A, os avisos e os erros); no técnico, a Bibliografia por último. A numeração das seções do manual técnico
     andou 3 (a antiga 1 é a 4) e a matriz de rastreio virou o Anexo A.
  5. Os números: Figura N e Tabela N pelo manual inteiro, A.n no anexo; a legenda da figura embaixo dela e a da
     tabela em cima. Cada fórmula em bloco com o número (N.n) pela seção, à direita; quando ela é uma equação da
     norma, o número da norma vai também, entre colchetes, dentro da fórmula («[Eq. 4.28]»). As remissões do texto:
     «Seção N», «ver N.M», «Anexo A», «Figura N», «Tabela N», «Eq. (N.n)»; a norma é citada com o nome na frente
     («DNV-RP-O501, 4.7», «API RP 17B, Tabela 1»), e o outro manual por link. Toda figura e toda tabela são citadas
     no texto.
  6. No Word o número da fórmula vai dentro da própria equação, à direita, depois de um espaço largo: o pandoc
     3.1.3 perde o `\tag` ao escrever a equação do Word (medido); no PDF o número é o do `\tag`, alinhado à margem.
     Nenhuma equação mudou: a ida e volta do Word confere as 450 equações contra o LaTeX
     (`arquivos/261220_ida_volta_omml.txt`), e as 74 fórmulas em bloco do técnico são as mesmas da edição 1 a menos
     do número e do rótulo, e as da linha as mesmas (`arquivos/261220_compara_formulas.txt`).
- **Muda**: a leitura 1 da D-2026-12-20-1 fica na forma da leitura 4 acima (a «revisão» do cabeçalho é a edição com
  a data). O débito `MANUAIS-ORGANIZACAO` fecha com os manuais em português; o `MANUAIS-EN` leva a organização ao
  inglês (a régua da organização já conhece os títulos em inglês).

## D-2026-12-20-3 — os manuais em inglês e o menu Help

- **O contexto**: a etapa 2 dos manuais (D-2026-12-19-10, `MANUAIS-EN`), na organização ISO dos de português
  (D-2026-12-20-1 e -2), com o menu Help da leitura 4 da D-2026-12-19-10 na forma da D-2026-12-19-11 (o PDF local).
- **A palavra do dono** (na letra): «apenas em portugues e ingles os manuais» (2026-12-19 20:23 UTC); depois do push
  dos manuais em português na organização ISO, a etapa seguiu sem palavra nova (2026-12-20 21:09 UTC, «MANDA O PUSH,
  MELHOR»; a ordem dele de 2026-12-19: os manuais, depois o CFD).
- **A decisão**:
  1. `docs/manual/en/MANUAL_USUARIO.md` e `MANUAL_TECNICO.md`, com o Word e o PDF pelo `scripts/manual_word.py`, as
     figuras e as capturas da tela em inglês pelo `scripts/manual_figuras.py` (`figuras/en/`, `capturas/en/`) e o
     Anexo A do manual do usuário gerado dos textos da tela em inglês.
  2. **Help → User manual** e **Help → Technical manual** (`gui/ajuda.py`, `MainWindow.abrir_manual`): o PDF do
     manual na língua da tela, aberto pelo leitor de PDF do sistema; o separador e o **About** embaixo.
  3. A régua nova `test_manual_em_ingles_acompanha_o_portugues` (BUGS.md §28) e a régua do menu
     (`tests/unit/test_menu_ajuda.py`).
- **As leituras do programa — CONFIRMADAS pelo dono** (as cinco marcadas «[ok ]» na Parte F do roteiro,
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-20_manuais_en_RESULTADO.md`, 2026-12-20 22:25 UTC; as Partes 0, 1, A e
  D todas OK; a suíte do Windows `SUITE: PASS passed=600 failed=0 errors=0 skipped=2` no `d4914a2`, o `status.json`
  mandado às 22:26 UTC):
  1. Cada manual em inglês é a **Edição 1** («Edition 1 — 2026-12-20»), dita no Prefácio a versão em inglês da edição
     2 do português: as mesmas seções, subseções, figuras, tabelas e fórmulas, com os mesmos números. As 74 fórmulas
     em bloco e as 376 na linha do técnico são as do português, na mesma ordem, a menos das palavras traduzidas dentro
     delas (`[mm/ano]` → `[mm/year]`, «ou» → «or» etc.), e os números do texto são os mesmos (conferido por
     `arquivos/261220_compara_formulas_pt_en.py`).
  2. Os subscritos de palavra das fórmulas vão em inglês: $t_{year}$, $t_{strip}$, $t_{life}$, $e_{allow}$,
     $GF_{\text{carcass}}$, $E^{\text{bend}}$ (no português, $t_{ano}$, $t_{fita}$, $t_{vida}$, $e_{adm}$,
     $GF_{\text{carcaça}}$, $E^{\text{curva}}$); os nomes do código (as chaves, os módulos, as funções) ficam como
     estão, em português.
  3. Os nomes da tela são os da tela em inglês (os textos de `idiomas/en.py`), na grafia britânica que a tela já usa
     («colour», «metres»); as citações entre «» como na tela em inglês. A norma é citada como no português
     («DNV-RP-O501, 4.7», «Appendix E», «Table 4-1»); as seções deste manual, «Clause N» e «see N.M», como nas
     Diretivas ISO/IEC em inglês.
  4. O menu Help abre o PDF local (`docs/manual/<língua>/MANUAL_*.pdf`, a pasta ao lado do programa), não a página do
     GitHub: o manual aberto é o da versão instalada, e abre sem rede. A tela em português abre o português; em
     inglês e em espanhol, o inglês (não há manual em espanhol).
  5. Sem o PDF, o Messages diz «The manual file {caminho} was not found. …» (o erro); com o PDF mas sem um leitor que o abra (o sistema
     recusa), «The system could not open {caminho}: is a PDF reader installed?»; aberto, a linha de log «Manual
     opened: {caminho}.». Nenhuma janela de aviso aparece.
- **Muda**: fecha o débito `MANUAIS-EN`; a partir daqui, mudar um manual é mudar os dois (a régua nova cai com um só).

## D-2026-12-21-1 — as caixas numéricas guardam o número digitado; o OK não perde uma entrada recusada

- **O contexto**: o débito `GUI-CASAS-DECIMAIS` (as casas fixas) e o que a medição achou por baixo dele (BUGS.md §29):
  a caixa do Qt trocava em silêncio o número digitado, e o OK da rota e do riser jogava fora uma tabela com uma
  célula que não é número.
- **A palavra do dono** (na letra): «ok, conseguimos fechar os debitos de uma vez?» (2026-12-21 20:03 UTC, sobre os 13
  débitos abertos). Vale para as cinco decisões deste dia.
- **A decisão**: `gui/widgets/caixa_numerica.py` (`CaixaNumerica`) é a caixa de TODO campo numérico, por
  `campo_numerico`; `gui/widgets/roda.py` cuida da roda do mouse; a regra I entra nas janelas
  (`gui/widgets/accessible_window.py`).
- **As leituras do programa — CONFIRMADAS pelo dono** (as cinco marcadas na Parte F do roteiro,
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-21_debitos_RESULTADO.md`, 2026-12-21 22:05 UTC, com as Partes 0, 1 e A a
  D todas OK; a linha da suíte do Windows, em branco ali, veio com a D-2026-12-21-6) e reconferidas a pedido
  dele: as cinco se sustentam (D-2026-12-21-6):
  1. O ponto é sempre o separador decimal, com expoente opcional (`2.545e-1`), sem separador de milhar. A vírgula só
     vale num sistema de vírgula decimal, uma só e sem ponto (`0,2545`); num sistema de ponto decimal ela é recusada.
     Nas tabelas (a rota, o riser, o ensaio) vale só o ponto, como já era; a vírgula ali é recusada com o motivo.
  2. O número digitado entra inteiro. A caixa mostra as casas do campo quando elas o dizem inteiro (`0.25450`) e todos
     os dígitos quando não dizem (`0.25451234`).
  3. O texto que não é um número, ou o número fora da faixa do campo, fica escrito, em vermelho, com o motivo na dica;
     a conta recebe o erro com o nome do campo, nunca o valor de antes. Uma caixa recusada que a conta não usa não
     impede o cálculo.
  4. O OK não fecha a janela com uma entrada recusada, e nada do que foi digitado se perde: numa caixa, ele vai até ela
     e o motivo aparece na dica ao lado; numa célula de tabela, o motivo aparece acima dos botões. O Cancel fecha
     sempre.
  5. A roda do mouse só muda a caixa, ou a lista, que está com o foco; sem ele, rola a página. As setas somam o passo
     em decimal, sobre o número escrito.
- **O que PROÍBE**: uma `QDoubleSpinBox` do Qt direto numa janela; trocar um texto recusado pelo valor anterior.
- **Muda**: a leitura 1 da D-2026-12-19-4 e a leitura 6 da D-2026-12-19-7 no que diziam das casas das caixas (um valor
  com mais casas que as do campo entra agora exato). Fecha `GUI-CASAS-DECIMAIS`.

## D-2026-12-21-2 — a vazão de areia pela sonda e o ensaio de material viram análises do projeto

- **O contexto**: `GUI-SONDA-INVERSA` (a Eq. 4.63) e `GUI-ENSAIO-B10` (o Apêndice B.10) existiam no domínio, sem
  janela.
- **A palavra do dono**: a da D-2026-12-21-1.
- **A decisão**: dois tipos novos em `core/analises.py`: `sonda_inversa` (com base) e `ensaio_material` (sem base),
  com janela, Properties, Results e gráfico próprios (`gui/tipos/registro.py`).
- **As leituras do programa — CONFIRMADAS pelo dono** (o mesmo RESULTADO) e reconferidas a pedido dele: a 1 e a 4
  AJUSTADAS pela D-2026-12-21-6; as outras se sustentam:
  1. **A sonda**: a base é uma análise de erosão da sonda; a entrada é a perda medida, em mm/ano. A areia digitada na
     base não entra na conta: só se compara com a deduzida (a razão deduzida / base).
  2. O programa põe a areia deduzida de volta no caso e refaz a conta inteira: o E_L,y tem de voltar à perda medida (o
     fechamento, mostrado na tela). Os avisos são os dessa conta. Abaixo de 5 m/s a norma manda não usar a inversa, e o
     aviso diz.
  3. O gráfico da sonda: a areia que dá a mesma perda medida, de 5 m/s ao dobro da velocidade da base (no mínimo a 10
     m/s), com TODAS as vazões escaladas juntas (`core/dnv/escala_escoamento.py`): a mesma mistura, produzindo mais ou
     menos.
  4. **O ensaio**: as velocidades vão à conta em ordem crescente, seja qual for a ordem digitada (o n é a média das
     inclinações entre velocidades vizinhas). A tela mostra a razão medida / ajustada em cada ponto, o n local e o
     material da biblioteca para comparar.
  5. A norma não dá um critério de aceitação do ajuste, e nenhum foi inventado. Os avisos: menos de 3 velocidades, n
     zero ou negativo, perda acima de 1 kg/kg.
  6. O K e o n ajustados NÃO mudam a biblioteca de materiais nem entram sozinhos numa conta de erosão (o débito novo
     `MATERIAL-ENSAIO-NA-CONTA`).
- **O que PROÍBE**: um critério de aceitação do ajuste sem fonte; a areia da base na conta inversa.
- **Muda**: fecha `GUI-SONDA-INVERSA` e `GUI-ENSAIO-B10`; abre `MATERIAL-ENSAIO-NA-CONTA`.

## D-2026-12-21-3 — a gestão de areia: a areia que a linha aceita por ano

- **O contexto**: `NORMA-SECAO-2`, aberto como «qualitativa». A secção 2 tem, no meio do texto, uma parte que se
  calcula: a areia aceitável pela erosão (2.6.1) e pela capacidade de tratar a areia (2.6.2) e as classes de serviço
  erosivo (2.7.1, Tabela 2-1).
- **A palavra do dono**: a da D-2026-12-21-1.
- **A decisão**: o tipo `gestao_areia` (com base), `core/dnv/gestao_areia.py` e `core/dnv/salvaguardas.py`.
- **As leituras do programa — CONFIRMADAS pelo dono** (o mesmo RESULTADO) e reconferidas a pedido dele: a 1, a 4 e a 6
  AJUSTADAS pela D-2026-12-21-6; as outras se sustentam:
  1. A areia aceitável é a MENOR de duas: a que gasta a sobre-espessura de erosão só no fim da vida restante, e a que a
     instalação consegue tratar. Sem capacidade informada (o valor inicial), só a erosão limita, e um aviso o diz.
  2. A capacidade é dada em volume de areia assentada, saturada de água, e a erosão usa a massa de areia SECA: o
     programa converte pelo balanço de volumes, ρ_seca = ρ_p · (ρ_sat − ρ_a) / (ρ_p − ρ_a). Com os valores iniciais
     (ρ_sat 2000 kg/m³, o da 2.6.2; água 1000 kg/m³) e areia de 2650 kg/m³, 1606.06 kg de areia seca por m³. Usar 2000
     no lugar aceitaria 24.5 % a mais de areia, para o lado inseguro.
  3. Os valores iniciais da janela: sobre-espessura 0.5 mm (a menor que a 2.6.1 dá para tubulação de aço; abaixo dela
     há aviso) e vida de 25 anos (uma escolha do programa, para o usuário trocar).
  4. Os intervalos da Tabela 2-1 tocam-se nas pontas: a fronteira é da classe de CIMA, a mais severa. A última fecha em
     70 m/s; acima dela o programa diz «acima da última classe», sem extrapolar.
  5. Na redução, a velocidade da classe é a de JUSANTE, a maior.
  6. A sonda não serve de base (é um instrumento: não tem sobre-espessura da tubulação). Na carcaça do flexível e na
     galeria de choke, um aviso manda usar a sobre-espessura do fabricante.
  7. O programa NÃO calcula o risco: o usuário dá o nível com e sem as salvaguardas, e o programa só aponta o que as
     respostas têm de incoerente entre si ou com a classe calculada. Os textos das 17 salvaguardas são palavras do
     programa.
  8. O gráfico: a areia aceita contra a velocidade, de 0.25× a 2× a da base, todas as vazões escaladas juntas.
- **O que PROÍBE**: somar a areia saturada como se fosse seca; um número de risco; copiar o texto da secção 2.
- **Muda**: fecha `NORMA-SECAO-2`.

## D-2026-12-21-4 — o diagnóstico de falha de choke: dos sintomas às causas

- **O contexto**: `NORMA-TAB-4-4`, aberto como «qualitativa»: uma matriz de modos de falha, sintomas e origens.
- **A palavra do dono**: a da D-2026-12-21-1.
- **A decisão**: o tipo `choke_diagnostico` (sem base e sem gráfico), `core/dnv/choke_diagnostico.py`.
- **As leituras do programa — CONFIRMADAS pelo dono** (o mesmo RESULTADO) e reconferidas a pedido dele: a 4 AJUSTADA
  pela D-2026-12-21-6; as outras se sustentam:
  1. O usuário marca o que observou (6 sintomas); o programa lista as causas que explicam pelo menos um deles, na
     ordem: mais sintomas observados explicados; no empate, mais marcas certas da tabela; no empate, a ordem da tabela.
  2. A ordem NÃO é uma probabilidade: a tabela não dá frequências, e nenhuma foi inventada; a tela o diz.
  3. Para cada causa, a tela mostra também o que ela não explica, o que ainda se pode conferir no campo e as origens
     típicas; onde a tabela não dá origem, a tela diz que não há.
  4. Os textos são palavras do programa nas três línguas; a tabela só é citada.
- **O que PROÍBE**: uma probabilidade ou uma nota da causa; copiar o texto da Tabela 4-4.
- **Muda**: fecha `NORMA-TAB-4-4`.

## D-2026-12-21-5 — as réguas da imagem 3D e da fonte do Windows; a entrada que não vale e a base que não some

- **O contexto**: `REGUA-IMAGEM-3D`, `REGUA-FONTE-WINDOWS`, `DES-EROSAO-ENTRADA-INVALIDA` e a base trocada em silêncio
  na janela do riser (BUGS.md §30 a §33).
- **A palavra do dono**: a da D-2026-12-21-1.
- **A decisão**: `tests/imagem_3d.py` com `tests/unit/test_imagem_3d.py`; as fontes do sistema em
  `tests/harness_janelas.py`; o erro das entradas nas abas Model e Charts; a base guardada sempre na lista da janela.
- **As leituras do programa — CONFIRMADAS pelo dono** (o mesmo RESULTADO) e reconferidas a pedido dele: as quatro se
  sustentam; a 1 e a 2, no Windows, com a prova da suíte de lá (D-2026-12-21-6):
  1. A régua da imagem 3D abre a aba Model numa janela DE VERDADE (no Windows, ela aparece por um instante durante a
     suíte); no Linux da nuvem, num X virtual com OpenGL por software. Sem OpenGL ela CAI, não pula.
  2. No Windows as réguas de texto medem com a Segoe UI 9, a fonte das janelas; sem fonte, com caixas ou com outra
     fonte, a régua recusa a medida.
  3. Uma análise de erosão que o programa não lê (um arquivo editado à mão) diz o motivo nas abas Model e Charts.
  4. Quando a base de uma análise muda de componente e deixa de servir, a janela continua mostrando essa base e a conta
     diz por que ela não serve; o programa não escolhe outra sozinho.
- **O que PROÍBE**: pular a régua da imagem por falta de OpenGL sem decisão; trocar a base de uma análise sem o usuário.
- **Muda**: fecha `REGUA-IMAGEM-3D`, `REGUA-FONTE-WINDOWS` e `DES-EROSAO-ENTRADA-INVALIDA`.

## D-2026-12-21-6 — a reconferência das 27 leituras: 21 se sustentam, 6 ajustadas

- **O contexto**: o dono confirmou as 27 leituras das D-2026-12-21-1 a -5 e pediu a conferência de novo. Cada uma foi
  relida contra a página renderizada da norma, o código e os números do roteiro (BUGS.md §35).
- **A palavra do dono** (na letra): «dá uma verificada nas decisões, double check por favor» (2026-12-21 22:05 UTC, com o
  RESULTADO anexo).
- **A decisão**: nenhuma conta muda (a referência da catraca é idêntica). As seis que não se sustentavam sozinhas ganham
  um aviso, uma nota na janela ou o nome certo. O programa avisa e mostra os dois números; ele não troca sozinho uma
  entrada do usuário.
- **As leituras do programa — CONFIRMADAS pelo dono** (as seis marcadas «[ok ]» ou «[ ok]» na Parte F do roteiro,
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-21_reconferencia_RESULTADO.md`, 2026-12-21 22:36 UTC; as Partes 0, 1 e A a
  D todas OK; a suíte do Windows `SUITE: PASS passed=792 failed=0 errors=0 skipped=2`, o `status.json` mandado às 22:37
  UTC, que vale também pelas D-2026-12-21-1 a -5):
  1. **A sonda com F(α) = 1 na base** (ajusta a leitura 1 da D-2026-12-21-2). O valor é conservador para a erosão (4.10,
     passo 2), e na inversa troca de lado: a mesma perda medida se explica com MENOS areia (0.6 vez, num aço com a
     sonda a 90°). A conta segue a base; o aviso dá a areia com o F(α) da curva e manda desmarcar. A janela também diz
     que a areia se supõe distribuída por igual na seção.
  2. **O ângulo do ensaio** (ajusta a leitura 4 da D-2026-12-21-2). O Apêndice B.10 escreve o n com a perda a 90° e o K
     com a perda a F(α) = 1; o programa usa UMA perda por velocidade, a de F(α) = 1. Num dúctil ensaiado a 90°, o n não
     muda e o K sai 40 % mais baixo, o lado inseguro: a janela o diz (o ângulo não é uma entrada, e não há aviso).
  3. **O que resta e a parte desta linha** (ajusta a leitura 1 da D-2026-12-21-3). A sobre-espessura e a vida são as que
     RESTAM hoje; a capacidade é só a parte desta linha, se o vaso recebe outros poços. A janela diz as duas.
  4. **O potencial da classe** (ajusta a leitura 4 da D-2026-12-21-3) é uma ordem de grandeza na velocidade média de cada
     intervalo, e o rótulo o diz; a tabela é da tubulação (numa galeria de choke, a classe é a do tubo).
  5. **O aviso por componente** (ajusta a leitura 6 da D-2026-12-21-3). Na carcaça, a sobre-espessura compara-se com a
     erosão tolerável da base (4.11 d): a espessura da fita × a fração dela): acima, o aviso dá as duas; sem a fita, diz
     que nada foi conferido. Na face da solda, que a erosão dela em geral não limita a linha (4.6). Na galeria de
     choke, o do fabricante, como estava.
  6. **Os nomes da Tabela 4-4** (ajusta a leitura 4 da D-2026-12-21-4): entram o bocal (o colapso e o entupimento), a
     vedação de equilíbrio (o dano da areia) e a limpeza malfeita do poço como origem do objeto preso, que a tabela põe
     no título do modo de falha.
- **O que PROÍBE**: trocar sozinho o F(α) ou a sobre-espessura do usuário; calar um caso em que o número cai do lado
  inseguro.
- **Muda**: as seis leituras citadas; nenhum débito nasce nem fecha.

## D-2026-12-21-7 — o material do usuário na conta de erosão, com o K e o n digitados ou os de um ensaio

- **O contexto**: `MATERIAL-ENSAIO-NA-CONTA`: o K e o n de uma análise de ensaio não podiam ser usados numa análise de
  erosão, e a densidade e a curva F(α) de um material fora da biblioteca não tinham entrada (BUGS.md §36).
- **A palavra do dono** (na letra): «add a norma de 2007, vamos avançar nos debitos o que conseguirmos de vez agora»
  (2026-12-21 22:45 UTC, com os 6 débitos abertos na mesa). Vale também para a D-2026-12-21-8.
- **A decisão**: «Material do usuário» é a última opção do material do alvo, com moldura própria: a densidade, a curva F(α)
  (dúctil ou frágil), e o K e o n digitados ou os de uma análise de ensaio do projeto, de que a de erosão passa a
  depender. `core/dnv/material_alvo.py` monta o material; a biblioteca (a Tabela 3-2) não muda.
- **As leituras do programa — CONFIRMADAS pelo dono** (as seis marcadas ok na Parte F do roteiro,
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-21_material_RESULTADO.md`, 2026-12-22 01:06 UTC; as Partes 0, 1 e A a D todas
  OK; a suíte do Windows `SUITE: PASS passed=895 failed=0 errors=0 skipped=2`, a linha mandada na conversa às 01:06 UTC, que
  vale também pela D-2026-12-21-8) e verificadas a pedido dele: a 1, a 3 e a 6 se sustentam; a 2, a 4 e a 5 AJUSTADAS na
  D-2026-12-22-1:
  1. **Nada é completado**: o K, o n e a densidade têm de ser informados e maiores que zero; o que falta para a conta com o
     nome dele. Os valores apagados que a janela mostra são os do aço, só como ponto de partida, e só contam com a marca
     «informado».
  2. **O ângulo do K**: com todo material dúctil do usuário, um aviso em toda conta: o K tem de ser o do ângulo em que
     F(α) = 1, e um K de 90° dá uma erosão 40 % mais baixa. O programa não sabe o ângulo e não corrige.
  3. **As velocidades do ensaio**: com o K e o n de um ensaio, a velocidade de impacto fora da faixa ensaiada (as pontas
     dentro) dá um aviso de extrapolação; cada componente de uma rota é conferido com a velocidade dele. Os avisos do
     próprio ensaio vão também à erosão.
  4. **Aço ou não**: o programa não sabe se o material do usuário é um aço. Na dúvida: um agente que não é quartzo nem
     cavaco metálico é recusado (só há K para aço); na face da solda, um modelo de aço, um aviso pede a conferência; na
     gestão de areia, o aviso da sobre-espessura pequena vale também para o material dúctil do usuário.
  5. **O que não usa o material**: o tubo reto e o lado a jusante da solda não o leem: nenhum número dele é pedido nem
     mostrado ali; a rota por cima pede.
  6. **O arquivo**: uma análise com um material da biblioteca grava-se como antes, e uma versão anterior ainda a lê; a do
     material do usuário aparece numa versão anterior com o motivo de não ser lida, intacta. O arquivo guarda a ligação ao
     ensaio, e não os dois números; o ensaio em uso não se apaga.
- **O que PROÍBE**: completar em silêncio um número do material; corrigir sozinho um K pelo ângulo; pôr o material do
  usuário na biblioteca.
- **Muda**: a leitura 6 da D-2026-12-21-2 (o K e o n do ensaio entram na erosão que os pede; a biblioteca continua a
  mesma). Fecha `MATERIAL-ENSAIO-NA-CONTA`.

## D-2026-12-21-8 — os desvios do Apêndice E vêm da edição de 2007: causa achada, nenhuma conta muda

- **O contexto**: `E3-DESVIO`, `E4-DESVIO` e `E5-DESVIO` esperavam uma fonte. A edição de novembro de 2007 (revisão 4.2)
  chegou, e os números do Apêndice E de hoje saem dela (BUGS.md §37).
- **A palavra do dono**: a da D-2026-12-21-7.
- **A decisão**: os três débitos fecham como «causa achada, sem conserto». O programa segue a edição de hoje (2015,
  emendada em 2021); a edição de 2007 mora só na régua `tests/unit/test_edicao_2007.py`, que prova a causa. O PDF dela fica
  em `arquivos/fontes/`, fora do git, como o da edição de hoje.
- **As leituras do programa — CONFIRMADAS pelo dono** (o mesmo RESULTADO) e verificadas a pedido dele: a 3 e a 4 se
  sustentam (na 4, só a frase do README mudou); a 1 e a 2 AJUSTADAS na D-2026-12-22-1:
  1. A norma não diz com que edição o Apêndice E foi calculado: a causa é o que os números mostram, e os manuais o dizem
     assim. O critério: o número impresso está ao alcance das entradas impressas, com o arredondamento delas.
  2. O caso 10 da E-4 só sai com a velocidade superficial do gás no lugar da velocidade da mistura; a E-5, só com a
     densidade única dos aços de 2007. São lidos como erros de entrada das tabelas, não do modelo.
  3. A F(α) de 2007 NÃO é oferecida no programa, e os limites de desvio do acervo ficam como estavam.
  4. A régua leva os números que a edição de 2007 imprime (entradas e resultados), como o acervo já leva os do Apêndice E;
     nada do texto dela entra no repositório.
- **O que PROÍBE**: um fator que leve o programa aos impressos do Apêndice E; misturar as duas edições numa conta.
- **Muda**: fecha `E3-DESVIO`, `E4-DESVIO` e `E5-DESVIO`; dá uma prova independente à leitura 4 da D-2026-12-17-2.

## D-2026-12-22-1 — a verificação das dez respostas: cinco se sustentam, cinco ajustadas

- **O contexto**: o dono confirmou as dez leituras das D-2026-12-21-7 e -8 e pediu que elas fossem verificadas, e refutadas se
  fosse o caso. Cada uma foi relida contra as páginas renderizadas das duas edições da norma, o código e contas novas
  (BUGS.md §38).
- **A palavra do dono** (na letra): «OK, verifica minhas respostas e se achar que estou errado, pode refutar» (2026-12-22
  01:06 UTC, com o RESULTADO anexo).
- **A decisão**: nenhuma conta muda (a referência da catraca é idêntica). O programa passa a dizer onde o número não é o do
  material ou o do agente escolhido, e a recusar uma conta que a norma não apoia.
- **As leituras do programa — CONFIRMADAS pelo dono** (a Parte F de
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_verificacao_RESULTADO.md`) e verificadas de novo a pedido dele: a 2, a 3 e
  a 4 se sustentam; a 1 e a 5 AJUSTADAS na D-2026-12-22-2:
  1. **O tubo reto e o lado a jusante da solda** (ajusta a leitura 5 da D-2026-12-21-7). As Eq. 4.21, 4.22 e 4.27 são de um
     tubo de aço (4.5 e 4.6) com areia de quartzo (4.2), e não têm K. Com outro material ou outro agente o número não muda, e
     antes a tela se calava, com o material escondido. Agora o material fica à vista em todo componente, e um aviso diz que o
     número é o do aço (ou o do quartzo) e para que lado ele erra. O programa não multiplica pela razão dos K.
  2. **O cavaco metálico** (ajusta a leitura 4 da D-2026-12-21-7 e cumpre a leitura 11 da D-2026-12-17-2). A Tabela 5-2
     inteira é de aço, e só sobre aço ela o trata como quartzo. Sobre um material da biblioteca que não é aço a conta é
     recusada; sobre o material do usuário ela sai, com o aviso que pede a conferência.
  3. **O ângulo do K num material frágil** (ajusta a leitura 2 da D-2026-12-21-7). F(30°) = 1/3 na Eq. 3.4: um K medido a 30°
     dá um terço da erosão certa, um erro maior que o do dúctil a 90°. O aviso sai com todo material do usuário.
  4. **As faixas à vista**. A densidade da partícula contra a Tabela 4-1 confere-se em todo componente (a sonda e a face da
     solda não a conferiam: a barita e o cavaco passavam calados). O gráfico de sensibilidade diz quantos pontos estão fora de
     uma faixa.
  5. **A causa por tabela** (ajusta as leituras 1 e 2 da D-2026-12-21-8). A E-4 saiu da F(α) de 2007, e a coluna da razão com
     o medido o confirma (11 de 12 casos com os dois números, contra 3 com a de hoje). O caso 10 fica SEM causa determinada:
     as entradas dele fecham entre si, e tanto a velocidade do gás quanto um 6.6 impresso como 6.0 dão a linha. A E-5 aponta
     para a densidade de 2007, sem o provar; a E-3 sai das duas edições; a E-1 e a E-2 conferem com as duas. O README deixa de
     dizer que o Apêndice E reproduz a edição de 2007, e diz que os números das réguas são entradas E resultados.
- **O que PROÍBE**: um K, um fator ou uma razão de K nas equações que não o têm; calar um número que não é o do material ou o
  do agente escolhido; dar como provada a causa do caso 10 ou a da E-5.
- **Muda**: as cinco leituras citadas; nenhum débito nasce nem fecha. A linha do K continua nos Resultados do tubo reto com um
  material da biblioteca, como antes (tirá-la mudaria a referência da catraca): o aviso diz que a equação não o usa.

## D-2026-12-22-2 — a segunda verificação: três das cinco respostas se sustentam, duas ajustadas

- **O contexto**: o dono confirmou as cinco leituras da D-2026-12-22-1 e pediu que elas fossem verificadas de novo. Cada uma
  foi posta à prova contra a norma, o código e contas novas (BUGS.md §39).
- **A palavra do dono** (na letra): «FEITO, VERIFICAR RESPOSTAS NOVAMNETE» (2026-12-22 01:44 UTC, com o RESULTADO anexo).
- **A decisão**: nenhuma conta muda (a referência da catraca é idêntica). O programa passa a cumprir o que a leitura 1 dizia,
  e a causa da E-4 deixa de ser dita como provada.
- **As leituras do programa — CONFIRMADAS pelo dono** (2026-12-22, a Parte F de
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_segunda_RESULTADO.md`):
  1. **O lado do erro** (ajusta a leitura 1 da D-2026-12-22-1). Ela dizia que o aviso conta para que lado o número erra, e com
     outro MATERIAL ele não contava. Com um material dúctil da biblioteca o lado se sabe: com o mesmo impacto, a perda de
     espessura é proporcional a K·U_p^n/ρ_t (Eq. 3.1), comparada com a dos quatro aços na velocidade da conta. Um PRFV/epóxi a
     15 m/s perde 9.75 vezes o que perde o aço carbono: o número mostrado fica do lado INSEGURO. O aviso diz o lado, sem o
     fator. Com um material frágil, ou com o do usuário, o aviso diz que o lado não se sabe. O do agente vale num tubo de aço.
  2. **As faixas nas outras curvas** (estende a leitura 4 da D-2026-12-22-1). As curvas contra a velocidade da gestão de areia
     e da sonda vão até o dobro da base e também passavam da faixa caladas: agora dizem quantos pontos são. A concentração
     conferida em cada ponto é a da areia que o ponto mostra, não a da base.
  3. **A causa da E-4** (ajusta a leitura 5 da D-2026-12-22-1). A F(α) de 2007 é a causa MAIS PROVÁVEL, e não a provada. O raio
     é um só na tabela, e a troca da F(α) é ali um fator constante, 1.0799. Com a F(α) de hoje, um raio de 4.50 a 4.515
     diâmetros, que também se imprime «5», dá os mesmos 11 casos. A de 2007 os dá com o raio nominal, sem coincidência
     nenhuma; o caso 10 não sai com nenhuma das duas.
- **As que se sustentam**: a 2 (o cavaco metálico só sobre aço: a Tabela 5-2 inteira fala de aço), a 3 (F(90°) = 0.6 num
  dúctil e F(30°) = 1/3 num frágil, refeitas) e a 4 (cada parâmetro da Tabela 4-1 que a conta usa, fora da faixa, em cada um
  dos nove componentes: todos avisam).
- **O que PROÍBE**: um fator de correção no aviso ou na conta destas equações; dizer o lado onde a norma não o dá; escrever que
  a E-4 «saiu» da edição de 2007 como fato provado.
- **Muda**: as leituras 1, 4 e 5 da D-2026-12-22-1. Nenhum débito nasce nem fecha.

## D-2026-12-22-3 — a fase CFD começa: o plano aceito e a primeira etapa no código (a preparação do CFD)

- **O contexto**: o plano da fase CFD (2026-12-19) tem nove etapas, da F0 (a prova prática do solver) à F8 (a estrutura das
  camadas), e dez decisões. Ele esperava o dono dizer quando começar.
- **A palavra do dono** (na letra): «aceita as recomendações» (2026-12-19 18:56 UTC, sobre as decisões do plano); «Vamos para
  fase do CFD» (2026-12-22 09:45 UTC).
- **As decisões do plano, ACEITAS por ele** (a etapa que usa cada uma entre parênteses):
  - D1: o solver é o de código aberto que o plano nomeia, na distribuição que publica executáveis nativos para Windows, com o
    WSL como segunda via. FECHADA pela F0 (2026-12-22, no computador do dono: 12 medidas, 0 falhas): ficam os executáveis
    nativos, sem o WSL (F0).
  - D2: o nome do solver aparece só onde o usuário aponta a instalação e no README, com o aviso de que não há endosso (F3).
    Por isso ele não está escrito aqui.
  - D3: nenhuma biblioteca GPL nova; leitor e escritor próprios, e o solver só como processo externo (F2, F3).
  - D4: a erosão do CFD calculada por impacto, no código do programa, pelo modelo da norma (F4).
  - D5: a geometria real a montante, a entrada reciclada e a saída com teste de refluxo, com 10·D de piso a jusante (F1, F3).
  - D6: a malha deformável é o recuo da parede pela erosão, como opção (F6).
  - D7: a deformação da carcaça pelo passo dado e pela cinemática das folgas (F7); a análise estrutural, à parte (F8).
  - D8: os resultados do CFD numa pasta ao lado do projeto, com o caminho relativo e o resumo das entradas (F3).
  - D9: a linha de centro pelos pontos do riser em arcos de círculo, unidos na tangente (F1).
  - D10: os manuais, já feitos (D-2026-12-19-10 e -11, D-2026-12-20-1 a -3).
- **O que entra agora** (a F1): a análise «Preparação do CFD», com base numa rota, num riser ou num componente. Ela registra os
  pontos quentes em ordem, monta a linha de centro exata, calcula os comprimentos e corta a geometria em volta do ponto
  escolhido. Ela não simula nada e não usa outro programa. Nenhum número que já existia muda.
- **As leituras do programa — CONFIRMADAS pelo dono** (2026-12-22, a Parte F de
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_cfd_f1_RESULTADO.md`):
  1. **A ordem dos pontos quentes**: a da perda anual da análise base; sem areia, a da perda por massa. No riser calculado com
     o MBR de projeto a perda é uma só, e a ordem é a do raio do perfil, do menor para o maior.
  2. **A região do alvo**: o componente inteiro. Num trecho reto, que não tem um lugar pior que outro, 10·D no meio dele; num
     ponto de riser, o arco 2·R·θ da maior corda reta que cabe no furo. Os dois comprimentos se editam.
  3. **O comprimento a montante**: o maior entre a distância de reciclagem, 5·D, e a distância para a areia alcançar o
     escoamento, com 5 constantes de tempo e o grão solto PARADO (o pior caso). Os 5·D não têm fonte publicada: são os que a F0
     usou, ficam à vista e se editam. **Corrigida pela D-2026-12-23-1 (leitura 15)**: aos 5·D somam-se 2·D de folga até o primeiro
     componente.
  4. **O comprimento a jusante**: 10·D para todo componente, contados do último componente do corte. O plano previa um valor por
     tipo de componente; sem fonte que dê um por tipo, vale um só. É um ponto de partida: quem decide é o teste de refluxo.
  5. **O corte**: nunca passa no meio de um componente, e se alonga quando precisa. Onde a linha acaba, segue com tubo reto, com
     aviso; no riser, a entrada ganha 5·D de tubo reto, porque a reciclagem precisa dele. Um componente deixado de fora perto
     demais da entrada sai com um aviso, que diz o comprimento que o traz para dentro.
  6. **A linha pelos pontos do riser**: passa por todos, sem quebra, com a tangente do círculo pelos três pontos. Onde o raio
     muda de um ponto ao outro, os arcos ficam em volta do raio da conta, e não iguais a ele; a tela mostra os dois números.
  7. **O que se recusa**: a rota em que as curvas ou os tês não cabem no trecho (o desenho dela mostra um canto; a simulação não
     pode ser de outra geometria), a curva de raio que não passa de meio diâmetro, a redução de 90°, o perfil que volta sobre si
     mesmo e a galeria de choke como base.
  8. **O que a base não diz**: a deflexão de uma curva calculada sozinha é uma entrada, 90° no começo; o sentido do escoamento
     no riser também, de baixo para cima no começo. O comprimento da perna cega do tê e a forma do cordão da solda e da sonda
     ficam para a etapa da malha.
  9. **O arquivo do projeto**: continua no formato 2 (o plano previa o 3). O arquivo guarda o ponto ESCOLHIDO; a lista e o corte
     se refazem da base a cada cálculo. Um ponto escolhido que a base não tem mais é recusado, e nenhum outro toma o lugar dele.
- **O que PROÍBE**: física nova da erosão nesta análise; um comprimento sem a origem à vista; trocar o alvo em silêncio; o nome
  do solver fora dos dois lugares da D2.
- **Muda**: o débito `NORMA-APENDICE-C` deixa de dizer «fora do escopo» e fecha com a fase; nasce `DES-ROTA-NUMEROS`.

## D-2026-12-22-4 — a malha do CFD: a segunda etapa da fase (F2) no código, com o solver chamado pelo programa

- **O contexto**: a F1 (D-2026-12-22-3) corta a geometria em volta do ponto quente, e a F0 provou o solver no computador do dono.
  A F2 é a malha da geometria cortada. A D2 e a D8 do plano (o nome do solver, a pasta dos resultados) eram para a F3 e entram
  agora, porque gerar a malha já chama o solver.
- **A palavra do dono** (na letra): «Vamos para fase do CFD» (2026-12-22 09:45 UTC); «usa o drive E para simulações, ele tem
  espaço demais quando for salvar» (17:07 UTC); «lembra que o software não é para este pc exclusivo e sim para qualquer, logo,
  não se preocupe com tamnho de malha, solver etc... cada umcom seu pc» (17:37 UTC).
- **O que entra**: a malha estruturada de tubo reto, curva, redução, solda, tê cego, duto flexível e riser, calculada ponto a ponto
  pelo programa; os desenhos dela; a geração em segundo plano com o solver instalado no computador, sem terminal; a conferência; e
  a janela do ambiente de CFD. Nenhum número da erosão muda.
- **As leituras do programa — CONFIRMADAS pelo dono** (2026-12-22, a Parte F de
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_cfd_f2_RESULTADO.md`):
  1. **A primeira célula**: a altura sai do y⁺ pedido no centro dela, 50 no começo, com o atrito de um tubo liso no diâmetro mais
     estreito do alvo. A lei de parede vale de 30 a 0.12·R⁺; fora disso, aviso. A altura também se informa direto. **Corrigida pela
     D-2026-12-23-1 (leitura 16)**: o y⁺ se pede no diâmetro mais largo do corte.
  2. **O grão**: a norma pede cuidado quando a célula e o grão são «da mesma ordem» e não diz quanto; aqui é a razão entre os dois
     menor que 10, com aviso.
  3. **Os tamanhos iniciais**: 0.033·D na parede do alvo e mais 1·D para cada lado, para caberem três faces no disco de 0.1·D em que
     a erosão se mede; 0.066·D nos outros componentes e 0.2·D no tubo reto. São um ponto de partida, editável: o estudo de malha
     decide.
  4. **O limite de aspecto**: nenhuma célula fica mais de 950 vezes mais comprida que a altura da primeira; o programa a encurta, com
     aviso, porque o verificador do solver reprova acima de 1000.
  5. **A parede exata**: o programa calcula cada ponto, e o gerador do solver só monta as células. Por isso o tê e a solda também são
     malhas em blocos, e não a malha recortada que o plano previa para eles.
  6. **O tê**: a perna cega é uma entrada, 1·D além da boca do ramal no começo; o ponto quente é o fundo dela; a parede do alvo é a dos
     três tubos até 1·D depois da boca, ou menos com outro componente perto. Sem malha fora de 45° a 135°, e com dois tês do mesmo corte girados num ângulo que não é
     múltiplo de 90°.
  7. **A solda**: o cordão dá a volta no tubo e tem o perfil de um arco de círculo, com a altura e o ângulo da análise de erosão ou os
     informados. O alvo é o cordão e 1·D de tubo depois dele.
  8. **O duto flexível**: a malha é a de um furo liso; as ondas da carcaça são da F7.
  9. **A sonda**: a análise não tem as medidas dela, e um corte com uma sonda fica sem malha, com o motivo. Ela entra na F5, com as do
     choke.
  10. **A aceitação**: a malha só vale se o verificador do solver a aprova e se as células, os pontos, as paredes e o volume são os que
      o programa calculou. A anterior só sai quando a nova passou.
  11. **A pasta**: ao lado do arquivo do projeto, com o nome dele e o final `_cfd`; ou debaixo de outra pasta, escolhida no ambiente de
      CFD e guardada nas configurações DESTE computador. O programa não apaga nem escreve por cima do que não é dele, e a malha de uma
      análise apagada fica no disco, com aviso.
  12. **Qualquer computador**: o programa procura o solver instalado, ou o usuário o aponta; nada no código é do computador do dono (o
      drive E é uma escolha dele, feita na janela). O tamanho da malha não tem limite pelo computador: a tela mostra a memória
      estimada. O programa foi provado com uma versão do solver e avisa quando a instalada é outra.
  13. **O nome do solver** (a D2): na janela do ambiente de CFD, nos erros que mandam instalar ou apontar o solver, no código que o
      procura e o chama (`execucao/`), no README e no trecho do manual do usuário que descreve aquela janela, sempre com o aviso de que
      não há endosso. O manual técnico diz só «o solver».
- **O que PROÍBE**: aceitar uma malha que não se conferiu; apagar ou escrever por cima de um arquivo que não é do programa; amarrar o
  código a um computador; tirar do corte um componente sem malha para poder gerar o resto; o nome do solver fora dos lugares da
  leitura 13.
- **Muda**: o débito `NORMA-APENDICE-C` diz a F2 feita; nasce `CFD-SONDA-MALHA`.

## D-2026-12-23-1 — o escoamento do CFD: a terceira etapa da fase (F3) no código, com a simulação do fluido na malha

- **O contexto**: a F2 (D-2026-12-22-4) põe a malha do ponto quente no disco. A F3 simula o escoamento nela, o de que a areia e a erosão
  por impacto vão partir. A D3 (nenhuma biblioteca nova de licença GPL, e o solver só como processo externo), a D5 (a entrada reciclada e
  a saída com teste de refluxo) e a D8 (a pasta dos resultados) do plano já estavam aceitas.
- **A palavra do dono** (na letra): «Vamos para fase do CFD» (2026-12-22 09:45 UTC), e as duas da D-2026-12-22-4 sobre o computador, que
  valem para o número de processos: nada no código é de um computador só.
- **O que entra**: o escoamento de um fluido só, incompressível e permanente, na malha da análise; as abas Flow e Simulate; o andamento
  na tela; parar, continuar e recomeçar; a medida do número de processos; a saída que se alonga quando há refluxo; seis desenhos e três
  gráficos do resultado; e as conferências dele. O teste do solver passa a simular também. Nenhum número da erosão muda.
- **As leituras do programa — CONFIRMADAS pelo dono** (2026-12-23, a Parte F de
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-23_cfd_f3_RESULTADO.md`):
  1. **A areia passa para a F4**: o plano punha as partículas na F3. Elas só se conferem com a erosão por impacto e os ensaios do
     Apêndice E, e entram juntas na etapa seguinte. A tela e os manuais dizem que esta versão ainda não calcula a erosão por CFD.
  2. **O fluido**: um só, a mistura da análise de base, com a densidade e a viscosidade dela. Gotas, filme e golfada não estão nele.
  3. **O modelo de turbulência**: k-ω SST. O automático escolhe o laminar quando o Reynolds não passa de 2300 no diâmetro mais estreito
     nem no mais largo; entre 2300 e 4000, aviso.
  4. **A densidade constante**: a pressão absoluta é uma entrada que só serve para avisar. O Mach da mistura acima de 0.3 dá aviso antes
     de simular, e a mudança de densidade pela pressão calculada, acima de 4.5 %, depois. Sem a pressão, o aviso é de que não se sabe.
  5. **A entrada reciclada**: ela copia a velocidade e a turbulência do plano a 5 D adiante (a distância da D-2026-12-22-3). A saída tem
     pressão zero, e tudo o que a tela mostra de pressão é a diferença para ela, sem o peso da coluna.
  6. **A parede**: lisa no começo; a rugosidade se informa em grão de areia equivalente, o das tabelas de tubos comerciais, e o atrito segue
     a fórmula de Colebrook em todo o regime. A lei de rugosidade que o solver traz foi tirada de grãos de areia iguais, e com a constante
     recomendada dava 13 % a menos de atrito com 50 µm e 9 % a mais com 500 µm.
  7. **Quando converge**: com o resíduo de toda equação abaixo de 1·10⁻³ (o da velocidade com o peso de cada componente) e, nas
     últimas 100 iterações, a queda de pressão e a tensão média no alvo variando menos de 0.1 %, com a vazão da saída igual à da entrada a
     menos disso. O programa olha de 50 em 50 iterações. Os valores de início saem das geometrias medidas (a Tabela 6 do manual técnico) e
     se editam: quem decide são os monitores, e um resíduo mais apertado, de 1·10⁻⁴, deixaria um tê cego comum sem nunca convergir.
  8. **A relaxação**: 0.7 na pressão, na velocidade e na turbulência. É um ponto de partida, editável.
  9. **O máximo de iterações**: 3000 por corrida. Uma que chega a ele aparece como «não convergiu», em aviso, mostra o resultado que tem e
     pode ser continuada. Se a pressão ou a tensão ainda andam mais que o limite, um aviso diz que os números são os de uma iteração.
  10. **O refluxo**: o programa alonga a saída 5 D de cada vez, até 2 vezes, refaz a malha e continua; o comprimento novo passa a ser o da
      análise, com a linha no Messages. Com zero vezes, ele só avisa.
  11. **Os processos**: sem escolha, os núcleos físicos do computador. A medida fica com o menor número entre os mais rápidos. A escolha é
      do computador, e não do projeto.
  12. **O disco**: um escoamento por análise. Recomeçar do zero pergunta antes de apagar; uma malha nova apaga o escoamento da anterior;
      a relaxação e os critérios não fazem o resultado ficar velho.
  13. **O escoamento que oscila**: a simulação é permanente, e um tê de perna cega muito curta (0.2 D) não tem um escoamento permanente
      nesta conta: na mesma malha, simulado no tempo, ele oscila também. O programa avisa e não inventa uma média. A simulação no tempo fica
      para a F5, onde o plano já a tem, com o débito `CFD-ESCOAMENTO-NO-TEMPO`.
  14. **As conferências**: o atrito no trecho de entrada a mais de 10 % do de um tubo longo, o y⁺ calculado fora da região logarítmica, a
      densidade e o refluxo saem como avisos do resultado.
  15. **A folga depois da reciclagem, que corrige a leitura 3 da D-2026-12-22-3**: entre o plano copiado e o primeiro componente ficam 2 D
      de tubo reto; sem eles, o plano caía na boca do alvo quando a areia pedia menos que os 5 D, e o escoamento saía errado (a tensão numa
      curva, 19 %; o atrito na entrada, 35 %). O trecho a montante mínimo passa de 5 D a 7 D. Os 2 D saem da conta de como a
      perturbação de um componente cai para montante (0.06 % em 2 D) e da medida com o solver.
  16. **A primeira célula sai do tubo mais largo, que corrige a leitura 1 da D-2026-12-22-4**: o y⁺ pedido vale no diâmetro mais largo do
      corte, onde o fluido corre mais devagar, e não no mais estreito do alvo. A altura é uma só na malha toda, e o y⁺ cai perto de quatro
      vezes quando o diâmetro dobra: pedido no estreito, ele ficava abaixo de 30, fora da lei de parede, no tubo de antes de toda redução
      de mais de 1.3 para 1. No projeto de exemplo (de 100 para 50 mm), a simulação mostrou o atrito da entrada 16.1 % abaixo do de
      um tubo longo; com a altura nova, 8.2 %, e a tensão média na parede do alvo passou de 605 para 517 Pa. O teto da faixa passa a ser
      o do lugar mais estreito, e a tela mostra o y⁺ dos dois.
- **O que PROÍBE**: mostrar como resultado de agora um escoamento de outras entradas; dizer que convergiu sem os dois critérios; amarrar o
  número de processos ao projeto; o nome do solver fora dos lugares da D-2026-12-22-4 (leitura 13).
- **Muda**: a leitura 3 da D-2026-12-22-3 (o trecho a montante mínimo, com a folga da leitura 15), e com ela o corte e a malha de quem
  estava no mínimo; e a leitura 1 da D-2026-12-22-4 (a da primeira célula, pela leitura 16), e com ela a malha de toda redução e de todo
  cordão de solda. A malha gerada antes, nesses casos, aparece como de outras entradas, e se gera de novo. O débito `NORMA-APENDICE-C`
  diz a F3 feita; a areia e a erosão por impacto são da F4. Nasce o `CFD-ESCOAMENTO-NO-TEMPO`.

## D-2026-12-23-2 — a areia e a erosão por impacto no CFD: a quarta etapa da fase (F4) no código

- **O contexto**: a F3 (D-2026-12-23-1) põe o escoamento no disco. A F4 lança nele a areia, guarda cada choque na parede e calcula a erosão
  com as equações da norma (Apêndice C, C.8 a C.10). O critério do plano: o pico do CFD contra o medido no Apêndice E, dentro do fator 2 da
  C.10, com os estudos de malha e de partículas feitos, e sem ajustar coeficiente nenhum para acertar os ensaios.
- **A palavra do dono** (na letra): «Vamos para fase do CFD» (2026-12-22 09:45 UTC); e, sobre o que diferencia um material dúctil de um
  frágil no CFD: «hum... não seria os valores de restituição?» (2026-12-23 10:55 UTC). A resposta medida: na norma, quem separa os dois é a
  F(α); as restituições são as mesmas, mas pesam muito no resultado, e por isso são entradas da tela. Sobre o critério que o E-2 não cumpre (BUGS.md
  §43), à pergunta «No ensaio E-2 o CFD dá de 4 a 5 vezes o medido, fora do fator 2 do plano. Entregar a F4 assim, com aviso?», escolheu
  «Entregar com o limite avisado» (2026-12-23 16:22 UTC), e escreveu: «era de se esperar essa diferença... consegue ver com artigos? seria uma
  comparação válida» (16:23 UTC).
- **O que entra**: as abas Sand e Erosion; as partículas no escoamento parado, em rodadas, até o pico deixar de depender do acaso; a erosão em
  cada face, o mapa em 3D, os pontos de maior erosão com a razão para o modelo empírico da base, as trajetórias, três gráficos; o estudo de
  malha automático, com o índice de Roache; e o relatório em PDF ou HTML. Nenhum número que já existia muda.
- **As leituras do programa — CONFIRMADAS pelo dono** (2026-12-23, a Parte F de
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-23_cfd_f4_RESULTADO.md`):
  1. **Uma via só**: a areia não muda o escoamento, e um grão não vê o outro (C.2). O escoamento tem de estar calculado antes: o botão da
     erosão não o calcula sozinho.
  2. **De onde os grãos partem**: com o fluido, na mesma concentração em toda a seção da entrada e com a velocidade dele no lugar. Cada partícula leva a
     mesma massa de areia. Os diâmetros seguem a normal em volta do d50, com desvio de 0.1·d50 (C.8), cortada a 6 desvios.
  3. **O mínimo de 50 000 partículas** (C.8) é o da tela: menos que isso, ela recusa. Os números que espalham os grãos são os da sequência de
     Halton, e não sorteados: as partidas são sempre as mesmas, e uma rodada nova continua a anterior. O que se sorteia é a dispersão pela
     turbulência, no solver.
  4. **As duas restituições** partem dos valores da C.8: 1.0 ao longo da parede, e contra ela 0.85, o meio da faixa de 0.8 a 0.9. São entradas, com um
     aviso quando saem deles, e nunca se ajustam a um ensaio.
  5. **O grão junto da parede**: o solver faz bater o centro do grão, e não a superfície dele. O programa lhe dá, por isso, o fluido que o centro de
     um grão de verdade encontra, a meio diâmetro da parede, pela lei de parede (Zhang, McLaury e Shirazi, 2009). O lugar do choque continua a ser o
     do centro, e o raio é o do d50 para todos.
  6. **A erosão de cada choque** é a da Eq. 3.1 com a F(α) e o material da análise de base (C.9), calculada pelo programa, sem o fator de geometria,
     que é das fórmulas empíricas. Outro material não pede outra simulação.
  7. **O disco**: a erosão num ponto é a média num disco de 0.1 D em volta dele, os 10 % da C.10. É uma entrada, e menos que isso a tela
     recusa.
  8. **Os pontos de maior erosão**: até cinco, a pelo menos 0.5 D um do outro, e só os que têm um décimo ou mais do primeiro.
  9. **Quando o pico assentou**: um desvio padrão de no máximo 5 % do valor, e o pico com metade das partículas igual ao de todas a menos de
     duas vezes isso. Enquanto não assenta, outra rodada, até quatro; a tela diz quando acabaram sem ele assentar.
  10. **O fim de uma rodada**: quando no máximo uma partícula em mil ainda está dentro do tubo, ou em 30 tempos de travessia. As que ficam saem
      num aviso.
  11. **O estudo de malha**: duas malhas mais grossas, com as células e a primeira célula da parede 1.5 vez maiores em cada uma. Quando os três picos vão
      para um valor, a incerteza é a de Roache, na forma de Celik e outros; quando não vão, o programa dá a diferença entre eles, e avisa se ela passa do que o
      acaso explica. O que já acabou não se refaz.
  12. **A razão CFD / empírico** usa a E_L,m da análise de base, com o fator de geometria dela, e só se dá nos pontos do alvo.
  13. **Os ricochetes**: um aviso sai quando mais de metade do pico vem de grãos que já tinham batido no alvo. As restituições pesam aí tanto
      quanto o material, e o ricochete da C.8, liso e igual em todo choque, junta a areia num lugar: a conta pode dar várias vezes o que um
      ensaio mede (BUGS.md §43). O aviso diz isso, e o relatório também. Um ricochete que muda com o ângulo e tem acaso é o débito
      `CFD-RICOCHETE`.
  14. **A gravidade**: uma rota e um riser já dizem para onde é o chão; um componente sozinho pede a posição, e começa deitado.
  15. **As trajetórias** aparecem na vista 3D que o programa já tem, e não num visualizador novo: as primeiras 200 partículas, na cor da velocidade.
  16. **O relatório** sai em PDF ou numa página HTML de um arquivo só, com o resultado, os avisos, os desenhos, os gráficos, o que a conta
      não inclui e todas as entradas.
  17. **O disco do computador**: a erosão fica dentro da pasta do caso. Um escoamento novo, uma malha nova ou recomeçar do zero apagam-na, depois de
      perguntar.
  18. **A areia demais para o fluido**: acima de 0.1 kg de areia por kg de fluido, um aviso diz que a conta não inclui os choques entre os
      grãos, e que o pico tende a sair maior que o real. Num cotovelo, eles não mudam o pico com 0.013 e o baixam cerca de 23 % com 0.25 (Duarte, 2015).
  19. **Numa quina viva da parede** (a boca de um cone, o pé de um cordão, o canto de um tê), a aceleração do fluido que entra nas forças do grão sai do
      programa, e não do solver: a dele se espalha por células inteiras e joga os grãos contra a parede antes da quina (BUGS.md §43). A virada ali é
      a de um escoamento sem viscosidade que segue a parede, por uma fórmula de ângulos pequenos. A quina é perfeita: o raio de uma peça de verdade
      não está na geometria.
  20. **A malha junto das bocas de um cone** aperta-se ao longo do tubo até a altura da primeira célula, na mesma progressão. As malhas com uma redução
      mudam (13 % mais células no exemplo dos manuais, de 40 a 50 % num corte curto), e uma gerada antes disto aparece como de outras entradas. Os pés de um cordão ficam como estavam, porque ali o
      pico não muda com isso.
  21. **A areia que corre pelo fundo do tubo**: um aviso sai quando mais de metade das partículas lançadas chega ao alvo pelo fundo (as que batem no
      quarto de baixo da seção nos 5 D antes dele, menos as que batem no de cima). O ricochete liso não as levanta de novo, como a aspereza de
      uma parede de verdade faz (Laín, Sommerfeld e Quintero, 2009), e a erosão pode sair várias vezes MENOR que a de um ensaio: 0.30 e 0.27 vez em
      dois com 155 e 173 D de tubo deitado (BUGS.md §43). Ele toma o lugar do aviso da leitura 13, que diz o contrário.
- **O que PROÍBE**: ajustar uma restituição, o K, o n ou qualquer outro número para o CFD acertar um ensaio; mostrar como de agora uma erosão de outras
  entradas; dar o pico sem o erro estatístico dele; esconder que o estudo de malha falta ou não converge.
- **Muda**: a partida do escoamento da F3 (um conserto à parte, BUGS.md §43). O débito `NORMA-APENDICE-C` diz a F4 feita e fica aberto até a F5
  e as seguintes. A sonda no CFD (`CFD-SONDA-MALHA`) e o escoamento no tempo (`CFD-ESCOAMENTO-NO-TEMPO`) continuam abertos. Nasce o
  `CFD-RICOCHETE`.

## D-2026-12-23-3 — a curva com gás leve e devagar: o aviso da correção do tamanho do grão

- **O contexto**: a comparação do CFD com os ensaios publicados, pedida pelo dono, mostrou um limite da fórmula da norma, e não do CFD. A Eq. 4.31 desconta
  da curva a areia que acompanha o fluido e bate menos. Num gás leve e devagar o grupo A fica pequeno, e a Eq. 4.30 leva o diâmetro crítico ao teto de
  0.1 D: o G divide a erosão por 8 a 50 com grãos que o gás não desvia. Cinco ensaios com ar a 11, 15 e 19 m/s num cotovelo de 76.2 mm (Vieira e outros, 2016)
  mediram de 13 a 65 vezes a erosão da fórmula; os sete a 23 m/s ou mais, em que o G é 1, mediram de 0.8 a 2.1 vezes (BUGS.md §44).
- **A palavra do dono** (na letra): «era de se esperar essa diferença... consegue ver com artigos? seria uma comparação válida» e «coloquei ambos na pasta
  Erosion Rate/Arquivos». O aviso em si é uma leitura do projeto.
- **A decisão**: a conta segue a norma, sem mudar número nenhum, e a tela ganha um aviso.
- **A leitura, CONFIRMADA pelo dono** (2026-12-23, a leitura 22 de `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-23_cfd_f4_RESULTADO.md`): o aviso sai na curva, na carcaça de duto flexível e na galeria de choke quando o G é menor que 1 **e** um grão solto na velocidade
  do escoamento, no fluido parado, anda mais de um diâmetro até o arrasto o parar (`core/dnv/parada_grao.py`, com o arrasto de Putnam). Ele diz por quanto a
  fórmula dividiu a erosão, quantos diâmetros o grão anda, e que o número pode estar muito abaixo do real. Nos casos do Apêndice E ele não sai em nenhum: o
  único com G < 1 é o caso 1 da Tabela E-4, em que o grão para em 0.66 diâmetro.
- **O que PROÍBE**: tirar o G da conta, limitá-lo ou trocá-lo por outro sem uma decisão do dono: a fórmula é a da norma, na edição de hoje e na de 2007.
- **Supersede**: nada.

## D-2026-12-24-1 — o ricochete do CFD: medido, com sorteio, e as trajetórias calculadas pelo programa

- **O contexto**: na F4 (D-2026-12-23-2) o ricochete era liso e igual em todo choque, com as duas restituições da norma (C.8). A comparação com 8 ensaios mostrou o que
  isso custa: 4.13 vezes o medido no E-2 e 3.46 no de Solnordal, onde a parede de fora de uma curva junta a areia numa faixa; e 0.30 e 0.27 vez nos de Kesana, onde a
  areia não se levanta do fundo de um tubo deitado (BUGS.md §43). O solver não tem outro ricochete, e um código a compilar no computador de quem usa ficou de
  fora: o programa tem de rodar em qualquer um.
- **A palavra do dono** (na letra): à pergunta «No ensaio E-2 o CFD dá de 4 a 5 vezes o medido, fora do fator 2 do plano. Entregar a F4 assim, com aviso?», escolheu
  «Entregar com o limite avisado» (2026-12-23 16:22 UTC), a opção que deixava o ricochete melhor para a etapa seguinte; e, sobre as fases: «vamos manter o plano atual das fases» (22:55 UTC).
- **O que entra**: a conta das trajetórias é do programa, em numpy, com os grãos divididos por vários processos (`core/cfd/trajetoria.py`, `execucao/levar_graos.py`); três modelos
  de ricochete e a aspereza da parede (`core/cfd/ricochete.py`), nas entradas da aba Sand. O solver continua a fazer a malha e o escoamento. A erosão calculada antes desta
  etapa aparece como de outras entradas, e pede outro cálculo; o escoamento e a malha servem como estão.
- **As leituras do programa — CONFIRMADAS pelo dono** (2026-12-24, a Parte F de
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_ricochete_RESULTADO.md`). As que lhe deixavam uma escolha, a 3 (o modelo de início) e a 5 (a aspereza
  zero de início), ficam como estão:
  1. **Quem leva a areia é o programa.** O solver faz a malha e o escoamento, e a conta dos grãos corre em Python, sem compilar nada no computador de quem usa. Ele serve de conferência: com as
     mesmas restituições, as duas contas dão os mesmos choques.
  2. **O choque é o da superfície do grão na parede lisa**, com o centro a meio diâmetro dela: nem o do centro, nem o da face plana da malha.
  3. **Três modelos de ricochete, e o de início é o de Grant e Tabakoff**, medido com areia de quartzo e com sorteio em cada choque. A norma recomenda duas restituições constantes (C.8), e elas continuam na lista.
     As análises já feitas ficam com as constantes delas. Nos 14 ensaios medidos (manual técnico, Tabela 11) o de Forder ficou um pouco mais perto: 8 dentro do fator 2 e média geométrica de 0.74, contra 7 e 0.61, e com mais erosão em todos. O de início foi escolhido antes da comparação, por trazer o acaso medido de cada choque, e não se trocou por causa dela: seria ajustar a conta aos ensaios.
  4. **Abaixo de 15° a perda ao longo da parede cai com a tangente do ângulo**, a partir da que o ensaio mediu a 15°: os polinômios deles não valem ali, e dariam uma perda a um grão que só roça a parede.
  5. **A aspereza da parede começa em zero** e vai até 10°. Os desvios medidos por Grant e Tabakoff já trazem a da chapa deles, e somar outra é escolha de quem conhece a parede (3.7° em aço sem acabamento, 2.6° em
     polido). Com 3.7° os
     outros dois modelos ficam mais perto um do outro e dos 14 ensaios: as constantes vão de 0.32 a 3.32 vezes o medido, com 10 dentro do fator 2 e média geométrica de 1.06, e o de Forder, de 0.25 a 2.84, com 9 e 0.91. O início não se
     trocou por causa disto.
  6. **A turbulência segue o modelo de Langevin normalizado, com a deriva**, no lugar dos redemoinhos sorteados um a um da F4: 2k/3 em cada direção, e o tempo pela raiz de C_µ. Um grão que segue o fluido espalha-se como o
     próprio fluido e fica espalhado por igual; a areia pesada junta-se perto da parede só pela inércia dela.
  7. **O grão que escorrega encostado na parede não gasta nem freia.** É o que se move a menos do vão entre a face plana da malha e a parede, ou de um centésimo do raio dele. A abrasão da areia que raspa sem saltar não está na
     Eq. 3.1 da norma, nem nesta conta: onde ela é o que gasta, a conta dá menos que o real.
  8. **O acaso é de cada grão**: no mesmo escoamento, a mesma análise dá o mesmo número ao bit, com qualquer número de processos.
  9. **Uma rodada acaba quando todos os grãos saíram.** Um que não sai segue-se por 30 tempos de travessia, e o aviso de antes diz quantos ficaram.
  10. **A erosão do CFD calculada antes desta etapa pede outro cálculo**: ela aparece como de outras entradas. A malha e o escoamento valem como estão.
  11. **Os avisos**: o da areia no fundo do tubo conta por onde cada grão entra no alvo, sai também quando não há erosão nenhuma, e manda comparar com outro modelo e com a aspereza da parede; o do pico feito por ricochetes diz para experimentar outro modelo.
- **O que PROÍBE**: ajustar uma restituição, a aspereza ou qualquer coeficiente do ricochete ou da turbulência para o CFD acertar um ensaio de erosão; pôr um modelo de ricochete cuja fonte
  não se leu.
- **Supersede**: na D-2026-12-23-2, as leituras 4 (as duas restituições passam a ser as do modelo constante), 5 (o choque é agora o da superfície do grão), 10 (o fim de uma
  rodada) e a parte das leituras 13 e 21 que diz que o ricochete é igual em todo choque; o que se sorteia no solver (leitura 3) sorteia-se no programa, com outro modelo da turbulência.

## D-2026-12-24-2 — o escoamento que muda no tempo, e a areia nele

- **O contexto**: na F3 (D-2026-12-23-1) o escoamento é o permanente, e o débito `CFD-ESCOAMENTO-NO-TEMPO` ficou aberto por um caso medido: um tê com a perna cega de 0.2 D não tem escoamento parado neste modelo (BUGS.md §42). A norma
  aceita o permanente quando o que muda no tempo pesa pouco e pede o transiente quando pesa, sempre na saída de um choke (C.4).
- **A palavra do dono** (na letra): «Vamos para fase do CFD» (2026-12-22), e, sobre a ordem, «vamos manter o plano atual das fases» (2026-12-23 22:55 UTC). No plano que ele aceitou, a F5 traz o transiente, o caminho compressível, a
  sonda na malha e o choke; esta é a primeira parte dela.
- **O que entra**: a aba **No tempo** da análise de CFD, com a simulação a continuar do permanente (`core/cfd/caso_tempo.py`, `numerica_no_tempo.py`, `execucao/simular_tempo.py`), o fim decidido pelo erro das médias
  (`media_no_tempo.py`, `assentou_no_tempo.py`), a areia levada pelos instantes gravados (`trajetoria_no_tempo.py`, `execucao/meio_gravado.py`), o erro da janela (`erro_da_janela.py`), o gráfico dos dois monitores, e na Model o corte
  instante a instante, a média e a oscilação.
- **As leituras do programa — CONFIRMADAS pelo dono** (2026-12-24, a Parte F de
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_cfd_tempo_RESULTADO.md`):
  1. **O escoamento no tempo é uma escolha de cada análise**, na aba nova **No tempo**, e começa desligado: as análises já feitas ficam no permanente. A norma pede o transiente quando o que muda no tempo pesa (C.4).
  2. **Ele parte da última iteração do permanente**, convergido ou não, na mesma malha e com o mesmo modelo de turbulência: o que se simula no tempo são as oscilações grandes, e as pequenas continuam no modelo.
  3. **O tempo mede-se em D/U**, o que o fluido leva para andar um diâmetro do tubo da análise de base.
  4. **O começo nunca conta**: 50 D/U de início. Uma oscilação que nasce sozinha demora a nascer, e nenhuma conta sobre os monitores distingue isso de um escoamento parado. No tê de perna cega de 0.2 D ela tardou perto de 45 D/U. Um aviso sai quando esse começo é menor do que o fluido leva para atravessar a geometria.
  5. **A simulação acaba quando as médias se sabem**: a queda de pressão e a tensão na parede do alvo com erro de até 3 %, contando que valores seguidos se parecem, e uma janela inteira depois do começo. Um escoamento que ficou parado acaba assim que essa janela passa.
  6. **O número de Courant começa em 10**, com três voltas em cada passo. Com o Courant em 1 as médias mudam 1.6 % e 0.4 %, menos que o erro delas, e a conta leva três vezes mais tempo.
  7. **A janela em que a areia anda começa em 100 D/U**, com um instante gravado a cada 0.2 D/U. Entre dois instantes o escoamento varia em linha reta. O disco guarda só a janela. Um aviso sai quando a média só dela se afasta da média inteira mais que o erro pedido.
  8. **Os grãos partem espalhados pela janela inteira**, e o que chega ao fim dela sem ter saído volta ao começo dela. É a conta certa quando a janela junta muitas oscilações, e o aviso da leitura 9 diz quando não.
  9. **O erro da janela** é o do pico medido em dez pedaços dela, e um aviso sai quando a parte dele que o acaso dos grãos não explica passa do erro pedido para o pico. Lançar mais grãos não a tira; uma janela maior, sim.
  10. **O estudo de malha** simula o escoamento no tempo em cada malha, com as mesmas entradas. Demora na mesma proporção, e a tela diz isso antes.
  11. **O disco**: antes de começar, o programa compara o que vai ocupar com o espaço livre, e não começa se não couber.
- **O que PROÍBE**: tirar a média de iterações do permanente em lugar da média no tempo; dizer que um escoamento assentou só porque os monitores ficaram parados dentro do começo que nunca conta.
- **Fecha** o débito `CFD-ESCOAMENTO-NO-TEMPO`. O escoamento continua incompressível: o caminho compressível é a parte seguinte.

## D-2026-12-24-3 — o fluido que se comprime no CFD

- **O contexto**: até aqui a simulação trata a densidade como constante, e um aviso diz quando ela mudaria demais (D-2026-12-23-1). No projeto de exemplo ela mudaria 9.8 % entre o começo e o fim do cone. A norma admite a mistura como um fluido só, e pede
  então as funções da pressão e da temperatura (C.7).
- **A palavra do dono** (na letra): «Vamos para fase do CFD» (2026-12-22), e, sobre a ordem, «vamos manter o plano atual das fases» (2026-12-23 22:55 UTC). No plano que ele aceitou, o caminho compressível é a segunda parte da F5.
- **O que entra**: a opção **Muda com a pressão e a temperatura** na página **Escoamento** (`core/cfd/caso_escoamento.py`), com a equação de estado e a energia da mistura (`mistura_compressivel.py`), a conta em uma dimensão de onde a simulação parte
  (`em_uma_dimensao.py`, `partida_compressivel.py`), a numérica dela, no permanente e no tempo (`numerica_compressivel.py`, `numerica_compressivel_no_tempo.py`), e a densidade de cada lugar nos grãos (`meio_do_grao.py`, `trajetoria.py`).
- **As leituras do programa — CONFIRMADAS pelo dono** (2026-12-24, a Parte E de
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_cfd_compressivel_RESULTADO.md`):
  1. **A densidade que muda é uma escolha de cada análise**, e começa desligada: as análises já feitas ficam como estão. O aviso da densidade manda para ela.
  2. **Gás e líquido são um fluido só**, com a mesma velocidade e a mesma temperatura em cada lugar, e nada evapora nem condensa. O gás é ideal com o fator de compressibilidade da entrada, o que está na densidade do gás da análise de base, e o líquido não se comprime.
  3. **A pressão e a temperatura são as da entrada do corte**. Sem a marca «informado», valem as da análise de base, que só o black oil tem; sem elas, a análise diz qual falta e não simula. A densidade do gás continua a ser a da análise de base: a tela mostra a massa molar sobre o fator Z que as três dão, e fora de 10 a 100 kg/kmol sai um aviso.
  4. **Os calores específicos do começo** são o do metano a 27 °C e a baixa pressão, 2230 J/(kg·K), e o da água, 4180. Os dois são entradas.
  5. **A parede não troca calor**, e a viscosidade é a da análise em todo lugar.
  6. **A pressão que se cumpre é a da entrada**: a da saída sai da conta.
  7. **A vazão que não cabe** no lugar mais estreito à velocidade do som não se simula, e a mensagem diz quanto falta. Um aviso sai quando só o atrito da parede já deixa menos de 10 % de folga, e a simulação para sozinha quando a pressão da entrada passa da pedida e não para de subir.
  8. **Acima da velocidade do som num lugar** (numa quina isso acontece com o tubo inteiro ainda abaixo dela) a simulação vale, e sai um aviso: o choque fica espalhado por algumas células.
  9. **A areia sente a densidade de cada lugar**, e a fórmula de cada choque não muda.
  10. **O peso do fluido** fica fora, como no de densidade constante. Quando a coluna de fluido do corte mudaria a densidade mais de 4.5 %, sai um aviso.
- **O que PROÍBE**: simular uma vazão que não cabe no lugar mais estreito; ajustar a densidade ou a pressão da entrada para a conta convergir.

## D-2026-12-24-4 — a sonda e o choke no CFD, e a vista 3D de cada componente

- **O contexto**: a análise de erosão de uma sonda tem o ângulo dela e mais nada, e a da galeria de um choke tem a linha de entrada, a gaiola por fora, a folga e a altura. Com isso não se faz uma malha: um corte com uma sonda ficava sem ela (`CFD-SONDA-MALHA`), e o choke
  da tela era um esquema (`CHOKE-GEOMETRIA`). A norma manda simular um choke no tempo (C.4) e avisa que os grãos se quebram nele (C.3). E a aba Modelo só tinha a vista 3D da rota, do riser, do choke e do corte do CFD.
- **A palavra do dono** (na letra): «Vamos para fase do CFD» (2026-12-22); «vamos manter o plano atual das fases» (2026-12-23 22:55 UTC); e «quando terminar a F5, espere por favor, engatilhamos uma atras da outra. tenho tres roteiros agora e não sei por qual começar»
  (2026-12-24 14:35 UTC). No plano que ele aceitou, a sonda na malha, o choke e a vista 3D de cada componente são o que falta da F5. Entram num pacote só, com um roteiro só, e a F6 não começa sem ele dizer.
- **O que entra**: a haste da sonda (`core/cfd/haste.py`, `core/cfd/sonda/`), as medidas do choke (`caso_choke.py`, `guarnicao.py`) e a malha dele (`core/cfd/choke/`), o que as duas malhas têm em comum (`core/cfd/avulsas/`, `core/cfd/livre/`), a perda média na ponta de uma sonda
  (`erosao_na_ponta.py`) e em cada parte de um choke (`erosao_por_parte.py`), a aba **Choke** e o gráfico das partes, e a vista 3D dos componentes (`core/geometria/componente_3d.py`).
- **As leituras do programa — CONFIRMADAS pelo dono** (2026-12-25, a Parte G de
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_cfd_sonda_choke_RESULTADO.md`):
  1. **A sonda é uma haste** que entra pela parede do tubo, com a ponta cortada por um plano que olha contra o escoamento, no ângulo da análise de erosão. A norma desenha também uma cunha no eixo do tubo, sem dizer o que a segura: essa não entra.
  2. **O diâmetro da haste, quanto ela entra e de que lado são entradas.** O diâmetro não tem valor de início, e sem ele o corte fica sem malha. A distância da parede ao meio da ponta começa em 0.5 D, a ponta no eixo.
  3. **O que se compara com a fórmula da norma é a média na face da ponta**, que é o que uma sonda mede, e não o pico. A captura diz quantos grãos chegam à face, contra os que chegariam em linha reta.
  4. **A malha serve para hastes de 2 % a 30 % do diâmetro do tubo**, num trecho reto, uma por corte. Fora disso, o programa diz o limite do caso.
  5. **O choke é o de gaiola**: janelas redondas e iguais em fileiras, um obturador cilíndrico que as tapa de cima para baixo, e a saída por dentro da gaiola, a 90° da entrada. As outras guarnições não entram nesta conta.
  6. **As medidas que a análise de erosão não tem são do fabricante**, e nenhuma tem valor sugerido. O que falta sai com o nome, e nada se simula. A abertura é a posição do obturador em milímetros: uma curva de Cv não entra nesta conta.
  7. **Num choke o escoamento é sempre no tempo**, e a tela não deixa desligar. O permanente corre antes, só como partida.
  8. **A erosão sai por parte**: a boca da entrada, o corpo, a gaiola por fora, as janelas, o obturador e o furo, cada uma com o ponto que mais perde, a média e os choques. A fórmula da norma, a da galeria, só se compara com o corpo e a gaiola por fora.
  9. **Um material só**, o da análise de base, em todas as partes: para uma guarnição de outro material corre-se outra análise. **Os grãos não se quebram**, e um aviso lembra disso em todo choke.
  10. **Com o fluido que se comprime**, o lugar mais apertado de um choke são as janelas, com o jato apertado depois da quina (61 % da abertura, o de uma fenda de cantos vivos). Se a vazão não cabe nem com as janelas cheias, a simulação não começa; se só cabe com elas cheias, sai um aviso.
  11. **Com esse fluido, no tempo, um aviso sai com o maior número de Courant acima de 20**, em qualquer corte: com 40 um choke divergiu, e com 20 não. Se o solver cortar a pressão em algum lugar para continuar, outro aviso diz em que parte do tempo.
  12. **Uma galeria estreita pode não ter malha que preste**: o verificador recusa-a, e o programa diz o que mudar. Em 54 chokes sorteados com a folga de pelo menos 0.2 D, 3 passaram do limite.
  13. **O alvo é a peça inteira**: a haste, com o lado e a ponta, ou o corpo do choke com a guarnição.
  14. **A vista 3D de um componente** é a segunda escolha na caixa da aba Modelo; o desenho cotado continua a primeira. As medidas são as mesmas do cotado, o tubo aparece aberto do lado de quem olha, a parede em que a conta dá a perda está em vermelho, e uma nota diz o que é
     esquemático.
  15. **Uma janela da areia mais curta do que o fluido leva para atravessar o corte dá um aviso**, em qualquer simulação no tempo. As oscilações mais lentas do escoamento podem durar tanto quanto isso, e a erosão seria a de um momento, e não a média: com 12 D/U, o choke do exemplo deu o pico no obturador num computador e no furo no outro (BUGS.md §49, o achado 16). O valor de início, 100 D/U, continua.
- **O que PROÍBE**: sugerir uma medida de uma guarnição ou o diâmetro de uma haste; comparar a fórmula da galeria com as janelas, o obturador ou o furo; ajustar a malha, o modelo ou os coeficientes para o CFD acertar o ensaio da sonda.
- **Fecha** os débitos `CFD-SONDA-MALHA` e `CHOKE-GEOMETRIA`.

## D-2026-12-25-1 — o mouse, o giro e as vistas padrão da vista 3D

- **O contexto**: a vista 3D usava os gestos da biblioteca que a desenha. O arraste mudava dois ângulos, a elevação parava nos polos, e não havia vistas padrão: em volta de uma peça deitada, alguns giros não se completavam.
- **A palavra do dono** (na letra, 2026-12-25 11:44 UTC): «vamos a F6, detalhes importantes quando visualizo 3D, tenta colocar o mecanismo de mouse o mesmo utilizado pela [dois programas de engenharia que ele nomeia], me parece que alguns
  movimentos não estão girando completamente, além das posições padrão, isométrico, fronta etc..». Os nomes não entram no repositório.
- **O que entra**: a câmera do programa (`core/geometria/camera3d.py`), sem polo e com qualquer centro de giro, e os gestos, as teclas e as vistas (`gui/vista3d/navegador.py`, `comandos.py`, `triade.py`). Os gestos foram conferidos na documentação publicada dos dois
  programas, e não de memória.
- **As leituras do programa — CONFIRMADAS pelo dono** (2026-12-26, a Parte F de
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-25_f6_RESULTADO.md`):
  1. **O botão do meio gira em volta do ponto do modelo que está debaixo do cursor**; fora do modelo, em volta do centro dele. O esquerdo também gira, em volta do centro de giro: um clique no modelo marca-o, e um clique fora desfaz.
  2. **Ctrl com o arraste move e Shift com o arraste aproxima**, como no primeiro dos dois programas. O outro faz o contrário, e o menu **Exibir → Vista 3D** tem os dois esquemas; a escolha é do programa, e não do projeto.
  3. **O botão direito marca a região a aproximar**, e um clique dele abre o menu das vistas. A roda aproxima no ponto debaixo do cursor.
  4. **O giro é completo em qualquer direção**: arrastar de um lado ao outro da vista dá meia volta. O lugar do cursor escolher o eixo de giro (livre no meio, de lado, de cima e em roda) é uma opção, desligada no começo.
  5. **Sete vistas padrão**: isométrica, frente, trás, esquerda, direita, cima e baixo, nos botões, no menu e no teclado numérico, e um clique numa ponta dos eixos do canto põe esse eixo de frente. O Z é o alto; de frente, X vai para a direita.
  6. **Ajustar à vista mostra a cena inteira sem mudar a direção** de que se olha; a vista em que ela abriu é a tecla H. Isto muda a leitura da fase 5 em que os dois eram um botão só.
  7. **A projeção continua em perspectiva**; a ortográfica é uma opção. Os eixos do canto saem também na imagem exportada.

## D-2026-12-25-2 — os valores suaves, a paleta e a faixa das cores

- **O contexto**: cada célula da malha tinha uma cor só, a do valor calculado nela, e o desenho mostrava mais a malha do que o campo.
- **A palavra do dono** (na letra, 2026-12-25 11:44 UTC): «Outro ponto, a visualização do pos-processamento, lembro que temos dus opções, valores suaves e o que temos hj, atualmente está marcando muito as cédulas da malha, estudo isso, verifique [o programa de CFD que ele
  nomeia], add tb a paleta de cores para pos processamento, prefiro de azul pra vermelho com a do [mesmo].»
- **O que entra**: os valores suaves (`core/geometria/suave.py`), a faixa das cores (`faixa.py`), as paletas (`gui/desenhos/cores_campo.py`) e o botão **Cores** da aba Modelo (`comandos_cores.py`).
- **As leituras do programa — CONFIRMADAS pelo dono** (2026-12-26, a Parte F de
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-25_f6_RESULTADO.md`):
  1. **Os valores suaves são o que se vê no começo**; «uma cor por célula» continua no botão **Cores**.
  2. **O valor num canto é a média das células que se encontram nele, cada uma com o peso do inverso da área dela**: a pequena, que está mais perto, pesa mais. No meio da célula fica o valor calculado, e por isso o desenho nunca mostra um pico menor que o da conta.
  3. **Na parede a velocidade é zero** nos valores suaves, porque é zero ali.
  4. **A paleta do começo vai do azul ao vermelho, por ciano, verde e amarelo**. Há mais três: a de antes, azul-branco-vermelho e cinza; e a escala contínua ou em 10, 20 ou mais cores.
  5. **A faixa de valores e a escala logarítmica são de cada desenho e guardam-se com a análise**. A paleta, os valores suaves, o número de cores e as linhas da malha são do programa, e valem em todos.
  6. **O relatório usa as cores que estão na aba Modelo.** Nada disto muda um número: a legenda, as tabelas e os gráficos saem dos valores calculados.

## D-2026-12-25-3 — as equações do usuário sobre os resultados do CFD

- **A palavra do dono** (na letra, 2026-12-25 11:44 UTC): «podemos add uma campo para o usuário editar equações para usar em pos-processamento igual ao [mesmo programa], ele monta a equação e o sistema gera o pos, variáveis do processo já devem ficar disponíveis para o usuário, como tempo,
  iterações etc...»
- **O que entra**: a linguagem (`core/equacoes/`), as variáveis de uma simulação (`core/cfd/variaveis/`), a janela **Equações do CFD** (`gui/dialogs/equacoes.py`) e os desenhos, os gráficos e os números delas.
- **As leituras do programa — CONFIRMADAS pelo dono** (2026-12-26, a Parte F de
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-25_f6_RESULTADO.md`):
  1. **Uma equação é uma expressão de uma linha**, com + − * / ^, comparações, funções e os nomes das variáveis em inglês, os mesmos nas três línguas. Não é um programa: não lê arquivos nem executa nada.
  2. **As unidades conferem-se antes da conta**: somar pascal com metro é recusado, com o lugar do erro. Um número pode levar a dele, como `10 [m/s]`, e o resultado mostra-se na que se pedir.
  3. **Onde ela aparece sai das variáveis que usa**: um valor em cada ponto vira desenho no corte, na seção e na parede; um que muda ao longo da conta vira gráfico, contra a iteração ou o tempo; um só vira uma linha em Resultados. A janela diz em quais, antes de guardar.
  4. **Há 15 exemplos prontos**, do coeficiente de pressão ao número de Stokes da areia, e cada um só aparece na análise em que serve.
  5. **As derivadas (grad, div e curl) são do escoamento permanente**, por mínimos quadrados nas células vizinhas. Num instante do escoamento no tempo não há derivadas nem médias de região.
  6. **As médias no tempo contam de onde o programa conta as dele**, depois do começo. Nas iterações, cada uma vale o mesmo.
  7. **Onde ela não tem valor** (uma divisão por zero, a raiz de um negativo) o desenho fica em branco, e em 3D a face fica cinzenta; uma nota o diz.
  8. **Uma equação com erro também se guarda**, com o motivo à vista, para se acabar depois. As equações vão no projeto e não desatualizam conta nenhuma.

## D-2026-12-25-4 — a parede que recua com a erosão (a etapa F6 do plano)

- **O contexto**: a erosão do CFD é a da parede de projeto, e a vida que sai dela supõe que a taxa não muda. A norma diz, em C.3, que se pode mudar a geometria com a perda acumulada, que isso é muito caro e que a forma parada serve na maioria dos casos.
- **A palavra do dono** (na letra): «aceita as recomendações» (2026-12-19 18:56 UTC, a D6 do plano: «"Malha deformável" é o recuo da parede pela erosão? Sim, como opção (F6)»); e «Não vou estar aqui, consegue fazer a F6 e F7, depois testamos tudo, mas fazer uma por vez, ok? Não fazer a F8 ainda.»
  (2026-12-25 11:44 UTC).
- **O que entra**: as etapas e o metal que resta (`core/cfd/recuo.py`), a parede e a malha que se movem (`deformacao.py`, `molas.py`, `profundidade.py`, `solido.py`), a areia numa malha gasta (`meio_gasto.py`), a corrida (`execucao/recuar.py`), a página **Parede que recua**, dois gráficos, três desenhos e a seção do relatório.
- **As leituras do programa — CONFIRMADAS pelo dono** (2026-12-26, a Parte F de
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-25_f6_RESULTADO.md`):
  1. **Desligada no começo**, e com um botão próprio: a erosão da página Erosão continua a ser a da parede de projeto, e é a primeira etapa.
  2. **A taxa é a do mapa**, a média no disco vezes a vazão de areia, e fica parada dentro de cada etapa. O programa diz quanto a profundidade mudaria com etapas mais curtas, e avisa acima de 10 %.
  3. **O começo do corte não recua**, até ao plano de onde o escoamento se copia para a entrada, e no diâmetro seguinte o recuo entra aos poucos. É o trecho que imita um tubo comprido.
  4. **A profundidade é a distância até à parede de projeto**, e não o caminho que cada ponto andou. O que uma malha grossa não mostra da cova conta na profundidade e no furo, e sai um aviso quando passa de 10 %.
  5. **A espessura é a do tubo e do corpo de um choke.** Uma haste, a gaiola e o obturador, que o escoamento cerca, acabam quando os dois lados se encontram. A conta acaba também quando a parede fura.
  6. **Os pontos de dentro da malha acompanham a parede por molas do próprio programa**, e não pelo movimento de malha do solver que o plano previa: a mesma parede dá a mesma malha, e a conta continua de onde parou.
  7. **Quando a malha já não acompanha a cova, a conta acaba ali e diz por quê.** O plano previa refazer a malha sobre a superfície gasta; em vez disso, o programa pede células menores ou etapas mais curtas, e o que já acabou fica.
  8. **O comprimento da saída não muda** de uma etapa para a outra, e uma análise no tempo repete em cada etapa o permanente, o tempo e a areia.
  9. **A conta não vê a resistência do tubo**: sob pressão, uma parede fina pode romper antes de furar. A página o diz.
  10. **Mudar a erosão desta análise tira o valor da conta**, e o programa pergunta antes. As etapas ficam em pastas ao lado da dela.
- **O que PROÍBE**: ajustar a malha, as etapas ou os coeficientes para a vida dar um número esperado; usar a vida desta conta como a da resistência à pressão.
- **Fecha** a etapa F6. A F7 vem a seguir, e a F8 só com a palavra dele.

## D-2026-12-25-5 — os dados de cada camada do duto flexível (a etapa F7 do plano, primeira parte)

- **O contexto**: até aqui uma camada do riser era um tipo e uma espessura, e os desenhos mostravam anéis. O plano pede cada camada como ela é: a tira da carcaça, as fitas, os fios, o ângulo e o sentido deles.
- **A palavra do dono** (na letra): «aceita as recomendações» (2026-12-19 18:56 UTC, a D7 do plano: «Como a curvatura deforma a carcaça?»); e «Não vou estar aqui, consegue fazer a F6 e F7, depois testamos tudo, mas fazer uma por vez, ok? Não fazer a F8 ainda.»
  (2026-12-25 11:44 UTC).
- **O que entra**: os dados e as contas (`core/geometria/camadas/`), a janela **Dados da camada** (`gui/dialogs/camada.py`), a coluna deles na tabela do riser, a seção transversal com as peças, o corte ao longo do duto (`core/geometria/corte_camadas.py`), o duto descascado em 3D (`camadas_3d.py`), a legenda e as Propriedades.
- **As leituras do programa — CONFIRMADAS pelo dono** (2026-12-26, a Parte E de
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-25_f7_RESULTADO.md`):
  1. **Nenhum valor é sugerido.** As medidas de um duto são do fabricante; um campo em branco é um dado que falta, e o programa diz qual falta e só faz as contas que já pode.
  2. **Os dados não mudam a erosão da norma.** O que entra na fórmula continua a ser o D da base e a espessura da tira da análise de erosão; se a tira da camada tem outra, sai um aviso.
  3. **O ângulo conta-se do eixo do duto**, no diâmetro do meio da camada; o de cada ply, no meio da parte dele, com as partes iguais.
  4. **Dois dados do mesmo ângulo têm de bater a 0.1°** (o ângulo com o avanço, ou com a largura e a sobreposição da fita). Fora disso a camada é recusada, com os dois números; dentro, vale o avanço.
  5. **A carcaça é um S deitado com cantos em arco**: o gancho, a face de dentro, a alma e o fundo. A folga mede-se na face do furo, do prolongamento da alma ao gancho, e a menor não pode ser menor que a do gancho encostado na alma.
  6. **O que o fluido não molha só se desenha.** O trecho de fora deixa do lado da capa a mesma folga do lado do furo, e os braços dos ganchos saem da largura da tira. As cristas que muitas tiras têm nas pontas ficam ditas em milímetros, sem desenho.
  7. **De um perfil em C ou em T desenha-se o lugar que ele ocupa**, e não a forma, que não se tem; uma nota o diz. Os cantos dos perfis em Z e das fitas saem vivos.
  8. **As fitas sobem umas por cima das outras em degraus**, e a espessura da camada tem de ficar entre a de uma fita em cada ply e a das voltas empilhadas; fora disso, um aviso.
  9. **Duas armaduras de tração seguidas para o mesmo lado dão um aviso**, porque elas vão cruzadas.
  10. **O comprimento à vista nos desenhos é do desenho**, não um dado: quatro passos da carcaça no corte, e 0.3 do diâmetro para cada camada em 3D.
  11. **Trocar o tipo de uma camada não apaga os dados dela** enquanto a janela está aberta; só se guardam os que servem ao tipo à vista.
  12. **O desenho 2D ajusta-se à janela contando os textos do tamanho que eles têm.** Muda um pouco o enquadramento de todos os desenhos, também nos arquivos exportados.
- **O que PROÍBE**: sugerir uma medida de fabricante; usar um destes dados numa conta de erosão sem o dizer.

## D-2026-12-25-6 — a carcaça exata na malha do CFD (a etapa F7 do plano, segunda parte)

- **O contexto**: até aqui a parede da malha de um duto flexível era a de um furo liso com o menor diâmetro interno da carcaça, e um aviso o dizia. O plano pede o perfil real da tira intertravada, em hélice pela linha de centro curva, e a comparação do CFD com o fator de geometria da carcaça.
- **A palavra do dono** (na letra): «aceita as recomendações» (2026-12-19 18:56 UTC, a D7 do plano: o passo dado pelo usuário e a cinemática com as folgas, os dois na F7; a análise estrutural completa só na F8); e «Não vou estar aqui, consegue fazer a F6 e F7, depois testamos tudo, mas fazer uma por vez, ok? Não fazer a F8 ainda.» (2026-12-25 11:44 UTC).
- **O que entra**: a malha (`core/cfd/carcaca/`), as entradas (`core/cfd/caso_carcaca.py`), a página **Carcaça** da janela da análise de CFD (`gui/dialogs/cfd_carcaca.py`), a tabela do passo ao longo do duto, a parte da tira em que está cada ponto de maior erosão, o fator de atrito e o fator de geometria que o CFD dá, os cortes e a vista 3D da malha com as tiras e, no relatório, o mapa da erosão em volta do pico.
- **As leituras do programa — CONFIRMADAS pelo dono** (2026-12-26, a Parte E de
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-25_f7_RESULTADO.md`):
  1. **A carcaça exata fica desligada no começo.** Sem ela a parede é o furo liso de sempre, com o aviso de sempre: a malha exata tem milhões de células e precisa das medidas do fabricante, e nenhuma delas tem valor sugerido.
  2. **A malha é do programa, e não a do gerador automático que o plano previa.** Cada ponto da parede é calculado na superfície exata, em hélice, e a malha é de hexaedros, com poucas células de outra forma. O plano pedia uma superfície em triângulos e um gerador que corta cubos: ele arredonda os cantos da tira, e a borda que a areia bate primeiro é um canto.
  3. **A carcaça vai pelo corte inteiro**, também antes do alvo e na parte em que a entrada copia o escoamento. Só um trecho curto em cada ponta do corte é de furo liso, e ali a tira nasce do liso ao longo de um passo.
  4. **Cada tira é rígida e acompanha a linha de centro do duto.** Numa curva o vão abre no extradorso e fecha no intradorso. É a compatibilidade geométrica do plano, e não uma análise das forças: essa fica para a F8.
  5. **Uma folga fora do que o intertravamento deixa recusa a malha**, com o lugar e a folga dele. O programa não corrige o passo nem o raio.
  6. **O passo ao longo do duto é do usuário**, digitado ou de um CSV: do fabricante, ou de uma análise estrutural feita fora. Entre dois lugares ele muda em linha reta. Com a tabela vazia vale o passo da tira em todo o corte.
  7. **O bico em que o gancho encosta no fundo do vão fecha-se onde nenhum grão entra**: no que for maior, a abertura que o gancho deixa a 30° do ponto em que encosta ou 1.5 vez o maior grão. Um grão que não passa pelo vão é recusado.
  8. **O número de camadas junto da parede sai da folga do vão**, e não do que se pede na página da malha; um aviso o diz quando os dois diferem. O y⁺ das conferências é o da face de dentro das tiras: dentro do vão o fluido quase não anda, e ele não diz nada. No desenho dele, as paredes que fecham o vão nas duas pontas do corte, que o duto não tem, saem sem cor.
  9. **O choque do grão é com a tira exata**, com a normal dela no lugar em que ele bate, e não com a face plana da malha.
  10. **O disco em que a erosão se mede passa a ter o tamanho da borda da tira**, e não 10 % do diâmetro do duto, que é largo como uma tira inteira e mistura a borda com a parede ao lado. O disco cobre só a volta da tira que olha para o escoamento; quem quiser outro tamanho o informa. Com um disco menor são precisos mais grãos para o mesmo erro.
  11. **A parede que recua não se calcula com a carcaça exata.** A tira tem frações de milímetro de raio, e o recuo muda a forma dela inteira.
  12. **O fator de geometria do CFD** é a maior erosão do CFD nas tiras do alvo dividida pelo modelo empírico da curva sem o fator da carcaça. O pico pode cair numa tira logo depois do alvo; um aviso o diz, e os fatores contam só o alvo. Ele depende do disco em que a erosão se mede, e saem dois: um com o disco de 10 % do diâmetro (o da página Areia), que é o que se compara com o modelo da curva e com o fator da análise de erosão; e outro com o disco pequeno da tira, que mostra a borda. Ele leva também a diferença entre o CFD e o modelo de curva num furo liso; para separar as duas, faz-se a mesma análise sem a carcaça exata. O modelo de ricochete também o muda: no exemplo são 2.56 com o de Grant e Tabakoff e 3.16 com o de Forder.
  13. **O fator de atrito** mede-se pela queda de pressão no trecho antes do alvo e mostra-se ao lado do de um tubo com a rugosidade da regra prática, o diâmetro interno dividido por 250. É uma comparação, e não uma conferência que passa ou falha.
  14. **Na seção, as tiras aparecem cortadas pela hélice**: cada pedaço ali é de uma célula só. A vista 3D da carcaça abre-se por dentro, com metade da parede retirada.
- **O que PROÍBE**: sugerir uma medida de fabricante; ajustar a forma da tira ou um coeficiente aos ensaios; chamar de análise estrutural a cinemática da leitura 4.

## D-2026-12-26-1 — a seção da carcaça (as cores onde o plano corta as células, a parede exata e o metal da tira) e o jato sem física do choke

- **O contexto**: a seção de um duto com a carcaça exata atravessa a hélice da tira, e o desenho dela lia-se mal: as cores saíam serrilhadas junto da parede, a parede em trechos retos, e sem o metal não se via por que o contorno abre de um lado e tem um degrau do outro.
  Ao conferir os desenhos do choke achou-se que o escoamento no tempo do exemplo tinha, em duas células, um jato de 300 m/s que nenhum fluido faz (BUGS.md §52).
- **A palavra do dono** (na letra): «Pq ficou distorcido assim?» (2026-12-26 11:48 UTC, com o print da velocidade na seção).
- **O que entra**: as cores suaves direitas de um meio de célula ao outro nas células finas; o campo do espaço cortado pelo plano, na seção da carcaça e nos dois desenhos do corpo de um choke; a parede exata na seção; e o metal da tira na seção e no corte pelo eixo; as camadas do obturador que não apertam o jato; o aviso do Courant com qualquer fluido; e a energia do fluido conferida contra a da entrada. A conta está no manual técnico, 19.5, 24.9, 25.6, 25.7 e 30.2.
- **As leituras do programa — CONFIRMADAS pelo dono** (2026-12-27, a Parte C de
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-26_secao_choke_RESULTADO.md`):
  1. **Nas células cortadas pelo plano, a cor suave é a do lugar em que o plano passa**, e não a do centro da célula, que está fora dele. O desenho fica entre o menor e o maior valor das células em volta. Com uma cor por célula, cada pedaço continua com o valor da célula dele.
  2. **A legenda desses desenhos diz o menor e o maior do que se desenha.** No choke do exemplo o maior da seção baixa um pouco (de 57.17 para 53.49 m/s), porque a célula de antes tem o centro fora do plano. As tabelas de resultados, os gráficos e a erosão continuam com os valores calculados.
  3. **A parede da seção é a exata**, como o círculo de um tubo liso já era. A malha segue-a por cordas, e no desenho da malha a diferença vê-se: até 0.06 mm no exemplo.
  4. **O metal da tira aparece em cinzento, só para ler o desenho.** Ele não está na malha e não entra em conta nenhuma. Sem a largura da tira, os braços dos ganchos não aparecem, e uma nota o diz: o programa não os inventa.
  5. **Perto das duas pontas do corte e numa curva fechada demais a parede é a da malha, sem o metal**: nas pontas ela ainda passa do furo liso à carcaça, e numa curva de quatro diâmetros o plano passa mais de uma vez no mesmo ponto da tira.
  6. **As camadas do obturador, onde o jato de uma janela as atravessa, tomam 0.45 da célula que cortam**, e não 0.15: ali não há parede. A malha de um choke com uma janela cortada muda, e o programa pede que qualquer choke já simulado se simule de novo. O preço são mais algumas galerias sem malha que preste: em 54 chokes sorteados, 6 passam do limite do verificador, e não 3. As outras malhas são as de antes, ao bit.
  7. **O aviso do maior número de Courant acima de 20 sai com qualquer fluido.** Isto muda a leitura 11 da D-2026-12-24-4, que o dava só com o fluido que se comprime. É um aviso, e não uma recusa: o valor de início é 10.
  8. **Um lugar da malha em que o fluido tem mais de 3 vezes a energia com que entrou dá um aviso**, no permanente e no tempo. Nas contas boas que se mediram a razão não passa de 2.5, em chokes (2.42 na janela mais longa, BUGS.md §55); o 3 deixa margem para os dois lados, e não se ajustou a ensaio nenhum.
  9. **O choke do projeto de exemplo corre com o Courant em 20**, e não 40, e leva por isso mais tempo. Os números dele nos manuais são os da simulação nova.
- **O que PROÍBE**: apagar ou cortar o jato no resultado, em vez de o impedir na conta ou de o dizer; usar o valor de um canto numa tabela, num gráfico ou numa conta; desenhar o metal com uma medida que o usuário não deu.

## D-2026-12-26-2 — os acabamentos da primeira versão pública

- **O contexto**: antes de publicar o primeiro instalador, a revisão das telas e dos débitos abertos.
- **A palavra do dono** (na letra, 2026-12-26 11:48 UTC): «Também, vamos focar nos acabamentos internos do software, questão de ícones e se ainda tem algo que precisar fechar, o F8 vamos em uma nova revisão daqui a um tempo, antes, vamos focar na liberação deste primeiro pack pra o mundo.» E, no print, junto do botão **Colours**: «Do mesmo tamanho dos outros».
- **O que entra**: `gui/icones/`, o About (`gui/dialogs/sobre.py`, `gui/versao.py`), o projeto de exemplo no menu File, os textos dos desenhos (`core/geometria/lado_livre.py`, `gui/desenhos/cena.py`, `gui/vista3d/vista3d.py`) e o ícone do Windows (`scripts/gerar_icone.py`, `instalador/erosion_rate.ico`), e a impressão digital do CFD que outro computador reconhece (`core/cfd/digital.py`).
- **As leituras do programa — CONFIRMADAS pelo dono** (2026-12-27, as 8 leituras de
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-26_acabamentos_RESULTADO.md`):
  1. **Um conjunto só de ícones, desenhado pelo programa**, igual em qualquer computador, em vez dos do sistema. Cada tipo de análise tem o mesmo ícone na barra, no menu e na árvore, e cada gravidade tem o dela no Messages. Seguem o tema claro ou escuro.
  2. **A barra de ferramentas ganha as ações da análise selecionada e uma análise nova de cada tipo**, além dos quatro botões do arquivo.
  3. **Todos os botões por cima do desenho têm a largura do mais comprido deles** na língua da tela, e não só o Colours.
  4. **A janela-modelo sai do menu Tools**, porque só servia a quem desenvolve o programa. No menu File, **Open example project** abre o projeto dos manuais como um projeto novo, sem arquivo: o Save pergunta onde, e o do programa nunca se altera.
  5. **A primeira versão pública é a 1.0.0** (`gui/versao.py`), outra coisa que a do modelo de cálculo, que continua a 2. O About mostra as duas, a licença e os avisos de terceiros, lidos dos arquivos que vêm com o programa.
  6. **O texto de uma cota nasce do lado de fora dela e o número de um nó do lado livre.** Um texto que o usuário já tinha arrastado, num projeto gravado, pode aparecer deslocado até a largura dele; **Reset layout** ou outro arraste acerta.
  7. **A legenda toma no máximo 30 % da altura da aba**, com um mínimo de 90 px; o resto vê-se rolando.
  8. **Uma simulação feita noutro computador vale neste** quando as entradas são as mesmas até uma parte em mil milhões (10⁻⁹), muito abaixo do que uma simulação resolve. O que se simulou antes deste pacote continua a valer no computador onde se fez, e só nele.
- **O que PROÍBE**: um ícone de imagem de terceiros; escrever a versão do programa noutro lugar que `gui/versao.py`.
- **Fecha** `DES-ROTA-NUMEROS`. A F8 fica para outra revisão, com a palavra dele.

## D-2026-12-26-4 — o primeiro lançamento público: a licença, o instalador do Windows e o que vai nele

- **O contexto**: até aqui o programa rodava só do código-fonte, sem licença escolhida, e o solver do CFD instalava-se à parte.
- **A palavra do dono** (na letra): «vamos preparar toda documentação, verificar questões de licença, e preparar o pack para fazer o executável, com install e uninstall tb. Podemos deixar tudo no mesmo pack? openFOAM,Erosion Rate etc...?» e «Não tenho interesse em vendas, ele sempre será um open source»
  (2026-12-26 11:48 UTC); e a licença, escolhida no cartão: «GPLv3 ou posterior» (2026-12-26 12:06 UTC).
- **O que entra**: `LICENSE` e `THIRD_PARTY_NOTICES.txt` na raiz; a versão do programa (`gui/versao.py`); a pasta `instalador/`, que monta o programa empacotado, o instalador e o desinstalador num comando (`montar.py`) e os prova (`prova.py`, `ensaio.py`).
- **O que as licenças pedem** (lidas nas fontes delas):
  1. O PyQt6 só se usa de graça sob a GPL versão 3. Por isso o programa empacotado, inteiro, é da versão 3, seja qual for a licença do código. As outras bibliotecas são compatíveis com ela.
  2. O OpenFOAM também é GPL versão 3 ou posterior, e pode ir no mesmo instalador. Quem o entrega tem de dar o código-fonte dele: o lançamento leva junto o arquivo da fonte da mesma versão.
  3. O Microsoft MPI não vai. Os termos dele deixam redistribuir o instalador, mas quem o faz aceita indenizar a Microsoft e obrigar os usuários a termos iguais. O nosso instalador baixa-o do site dela, e quem instala aceita ali a licença.
- **As leituras do programa — CONFIRMADAS pelo dono** (2026-12-27, a Parte 4 de
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-26_instalador_RESULTADO.md`):
  1. **Do solver vai só o que o programa usa**, sem mudar um byte: 514 arquivos, 199 MB em vez de 1.2 GB, cada um conferido pelo sha256 (`instalador/solver.json`). Ficam de fora o terminal que vem com ele, os outros solvers e os tutoriais. É uma escolha do instalador, marcada no começo.
  2. **O programa instalado usa primeiro o solver que veio com ele**, mesmo que haja no computador um mais novo: é com aquela versão que ele foi provado. Outro escolhe-se em **Ambiente de CFD…**.
  3. **Instala-se só para o usuário, sem administrador**, e quem quiser instala para todos.
  4. **O desinstalador não toca nos projetos nem nas simulações**, e deixa o Microsoft MPI, que outros programas podem usar. As configurações só saem com um sim.
  5. **O arquivo sai sem assinatura digital**, que é paga. O Windows avisa na primeira vez que não conhece quem o publicou; a página do lançamento dá o sha256 para conferir.
  6. **O nome do solver aparece em mais lugares** que os da D-2026-12-22-4 (leitura 13): o instalador, o `THIRD_PARTY_NOTICES.txt` e os textos de licença, sempre com o aviso de que não há endosso.
- **O que PROÍBE**: pôr no pacote uma norma, ou o Microsoft MPI; mudar um arquivo do solver sem publicar a mudança; tirar do ar o código-fonte de um lançamento que ainda se baixa.

## D-2026-12-27-1 — a janela da areia num choke

- **O contexto**: a mesma simulação do choke do projeto de exemplo deu, em dois computadores, picos de 0.129 e de 0.179 mm/ton, com erros declarados de 8.4 % e de 5.0 %. Com o triplo da janela, no computador do dono, deu 0.157 (BUGS.md §55).
- **O que entra**: um aviso, ao calcular a preparação, quando a janela em que a areia anda num choke é menor que 300 D/U; e nos manuais, o que se mediu.
- **As leituras do programa — CONFIRMADAS pelo dono** (2026-12-27, a Parte C de
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-26_secao_choke_RESULTADO.md`, leituras 10 e 11):
  1. **É um aviso, e não uma recusa, e o valor de início continua a ser 100 D/U.** Os 300 vêm de um choke só, o do exemplo, e triplicar a janela mais que dobra o tempo da simulação: quem simula escolhe.
  2. **O exemplo fica com 100 D/U, e os manuais dizem os dois números**, o dele (0.129 mm/ton, no Linux) e os da janela longa (0.157 mm/ton, com cada terço de 0.134 a 0.188). Um número só, sem essa conta ao lado, daria uma precisão que ele não tem.
- **O que PROÍBE**: aumentar o erro declarado por um fator tirado deste choke.

## D-2026-12-27-2 — a página do projeto para o público

- **A palavra do dono** (na letra, 2026-12-27 14:40 UTC): «atualizar o github, a árvore me parece não estar completa, add o instalador lá, não subir a pasta arquivos, preparar tudo para o publico»; «add tb roadmap com o que falta para próxima revisão»; «Vamos colocar os artigos que utilizamos os agradecimentos. tudo certo como manda a regra da ética, sempre.» Sobre o fasim (14:42 UTC): «pode citar, diga que ainda em construção.»
- **O que entra**: o `README.md` refeito, com imagens e a árvore inteira; o `ROADMAP.md`; o `REFERENCES.md`, com as 69 referências do manual técnico, o uso de cada uma e os agradecimentos; o `CONTRIBUTING.md`; e o `CITATION.cff`.
- **As leituras — W5, a confirmar pelo dono no pull request**:
  1. **A pasta `arquivos/` não vai ao git nem com o LEIA-ME dela**, que era o único arquivo versionado ali. O que ele dizia está em `docs/ARQUITETURA.md`.
  2. **O instalador vai na página do lançamento**, e não dentro do repositório: são 97 MB, e o git guardaria para sempre cada versão dele. O README aponta para lá.
  3. **O roadmap não tem datas** e traz três itens: a retomada das simulações CFD em todos os casos, o poço inteiro que vem do fasim, e a estrutura do duto flexível (a F8).
  4. **O nome do solver aparece também no `REFERENCES.md`**, nos agradecimentos, com o aviso de que não há endosso.
- **Decidido pelo dono, sobre a página** (2026-12-27):
  1. **O agradecimento à Anthropic, pelo nome** (15:20 UTC): «e o agradecimento a Anthropic? rs sem vcs eu não teria conseguido». O `REFERENCES.md` agradece à Anthropic pelo Claude, o assistente que ajudou a escrever o código e os documentos, diz que o programa foi concebido e dirigido pelo dono, e avisa que não há vínculo nem endosso. É a exceção à regra dos nomes comerciais, só ali, e sem logotipo.
  2. **O repositório abre ao público com o histórico inteiro**, com o diário do projeto (escolhido no cartão, 15:20 UTC).
- **O que PROÍBE**: citar um artigo que o programa não usa, ou usar um sem citá-lo; dizer num texto público que um autor, uma editora ou uma instituição endossa o programa.

## D-2026-12-27-3 — só o dono altera, e os erros chegam por um formulário

- **A palavra do dono** (na letra, 2026-12-27 19:43 UTC): «o conbtrole das alterações, gostaria que fosse só comigo e ter um campos onde as pessoas descrevessem algum bug, ai consertamos em revisões futuras. pq senão, vira bagunça»
- **O que entra**: o formulário de erros nas três línguas (`.github/ISSUE_TEMPLATE/`), com a versão, o sistema, o lugar do problema, o que aconteceu, o que se esperava e o texto do painel Mensagens; o `CONTRIBUTING.md` e o `README.md` dizem que o que se confirma é corrigido numa revisão futura, e que não se aceitam pull requests de fora.
- **As leituras — W5, a confirmar pelo dono no pull request**:
  1. **Só o formulário**: quem é de fora não abre um relato em branco. Uma sugestão ou um caso medido vão pelo mesmo formulário, em «Outra coisa».
  2. **Os pull requests ficam só para colaboradores**, na configuração do GitHub (Settings → Features → Pull requests → Collaborators only), que é um passo do dono. Ninguém de fora altera o repositório, com essa opção ou sem ela.
  3. **A licença continua a dar a cada um o direito de mudar a cópia dele** e de a distribuir (GPL versão 3 ou posterior): o controle é sobre este repositório.
- **O que PROÍBE**: prometer num texto público uma data para um conserto.

## D-2026-12-27-4 — as equações do manual técnico na página do GitHub

- **A palavra do dono** (na letra, 2026-12-27 20:02 UTC): «manual técnico ficou com as equações embarçadas, olha e vamos corrigir», «no git»
- **O contexto**: o Word e o PDF estavam certos. Na página do GitHub as fórmulas numeradas saíam empilhadas na vertical, as 182 últimas equações não se desenhavam, e 207 chegavam com o LaTeX alterado (BUGS.md §56).
- **A decisão**: o Markdown do manual técnico escreve-se na forma que o GitHub desenha certo, com as mesmas equações, nas duas línguas:
  1. **Na linha**, entre cifrões e crases; **sozinha na margem**, num bloco de código `math`; **sozinha dentro de uma lista**, na linha, com `\displaystyle`, entre duas mudanças de linha.
  2. **O número é texto** no fim da equação, `\qquad (12.5)`, e não um `\tag`.
  3. **Os vetores em negrito e as letras de imprensa e cursivas** são as letras do Unicode (𝐮, 𝖳, 𝒱), que o navegador mostra como são.
  4. **Dois arquivos por língua**: `MANUAL_TECNICO.md` (as seções 1 a 22) e `MANUAL_TECNICO_2.md` (as seções 23 a 30, o Anexo A e a Bibliografia), porque o GitHub desenha só um tanto de equações por página. O Word e o PDF continuam um manual só: `scripts/manual_word.py` junta os dois e `scripts/manual_equacoes.py` devolve ao pandoc o LaTeX de sempre.
- **As leituras — W5, a confirmar pelo dono no pull request**:
  1. **O manual técnico fica em duas páginas no GitHub**, cada uma com o link para a outra. Numa só, as equações do fim não se desenhariam.
  2. **As edições não mudam** (16 em português, 15 em inglês): nenhuma equação, conta ou método muda, só a escrita. Em seis lugares o número ou a unidade ao lado de uma equação passou para dentro dela (os três múltiplos do d50, a constante do C_unit e, duas vezes, a unidade do K); o que se lê é o mesmo.
- **O que PROÍBE**: uma equação em `$…$` ou `$$…$$`, um `\tag`, um `\mathbf` ou um bloco `math` dentro de uma lista nos manuais; dar uma mudança nas equações por pronta sem a ver na página do GitHub aberta num navegador.

## D-2026-12-27-5 — o programa abre mesmo com um driver de vídeo com defeito

- **A palavra do dono** (na letra, 2026-12-27): «após instalar, baixando direto do git, não consigo abrir o software do meu outro pc» (22:52 UTC), «aqui funionou bem», «nada, W10» (o que aparece ao abrir, e o Windows). Depois de escolher a placa NVIDIA para o programa, nesse computador: «abriu», «precisou mexer na NVIDEA» (23:01 UTC).
- **O contexto**: a versão 1.0.0 instalada fechava ao abrir, sem mensagem nenhuma, num Windows 10 com duas placas: uma Intel com um driver de 2017 e uma NVIDIA (BUGS.md §57). O programa liga o OpenGL da vista 3D logo ao abrir, o que carrega o driver da placa dentro dele, e o Windows fechou-o por uma proteção, o Control Flow Guard, que o executável do PyInstaller traz ligada e o Python oficial não.
- **A decisão**, para a versão 1.0.1:
  1. **Os executáveis do pacote saem sem o Control Flow Guard**, como o `python.exe` oficial (`instalador/sem_cfg.py`).
  2. **No Windows, a placa testa-se num processo à parte** antes de o programa a usar (`gui/vista3d/escolha_gl.py` e `prova_gl.py`): uma vista 3D pequena, aberta fora da tela, tem de sair com a malha dela. Se o driver derrubar o teste, o programa abre na mesma.
  3. **Sem a placa, desenha o processador**, com o OpenGL por software que vem com o Qt; se nem esse servir, a vista 3D fica desligada e o resto funciona. O painel Mensagens diz qual dos dois foi, com o código da falha.
- **As leituras — W5, a confirmar pelo dono no pull request**:
  1. **O teste faz-se só quando é preciso**: na primeira vez, quando a placa, o driver, a placa escolhida para o programa ou a versão dele mudam, e quando da última vez a janela não chegou a abrir. Nas outras vezes vale a resposta guardada nas configurações.
  2. **Quem escolhe é o programa, sem uma opção na tela** para forçar a placa ou o processador. Quem tem duas placas escolhe a do programa nas configurações do Windows ou do fabricante dela, e o programa testa de novo quando a escolha é a do Windows.
  3. **Tirar o Control Flow Guard tira também uma defesa** contra quem explorasse um erro de memória do programa. O Python oficial, com que o programa roda a partir do código-fonte, também não a tem.
  4. **As contas não mudam**: nenhum número, e nada do que já se calculou pede outro cálculo.
- **O que PROÍBE**: usar o OpenGL no processo do programa antes da escolha; publicar um instalador que não abriu num Windows; tomar por desenhada uma vista 3D em que só se confere que a imagem não está vazia.
