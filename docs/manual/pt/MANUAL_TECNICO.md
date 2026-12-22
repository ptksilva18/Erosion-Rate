# Erosion Rate — Manual técnico

Edição 7 — 2026-12-22

## Sumário

- [Prefácio](#prefácio)
- [Introdução](#introdução)
- [1 Escopo](#1-escopo)
- [2 Referências normativas](#2-referências-normativas)
- [3 Termos, definições e símbolos](#3-termos-definições-e-símbolos)
- [4 Política de precisão](#4-política-de-precisão)
- [5 Caminho de uma conta de erosão](#5-caminho-de-uma-conta-de-erosão)
- [6 Resposta à erosão](#6-resposta-à-erosão)
- [7 Materiais e agentes erosivos](#7-materiais-e-agentes-erosivos)
- [8 Fator de geometria](#8-fator-de-geometria)
- [9 Escoamento](#9-escoamento)
- [10 Areia](#10-areia)
- [11 Faixa de aplicação](#11-faixa-de-aplicação)
- [12 Componentes](#12-componentes)
- [13 Choke: abertura mínima e diagnóstico de falha](#13-choke-abertura-mínima-e-diagnóstico-de-falha)
- [14 Parâmetros de erosão por ensaio](#14-parâmetros-de-erosão-por-ensaio)
- [15 Rota](#15-rota)
- [16 Riser flexível](#16-riser-flexível)
- [17 Cadeia das análises](#17-cadeia-das-análises)
- [18 Gráficos de caso](#18-gráficos-de-caso)
- [19 Desenhos e vista 3D](#19-desenhos-e-vista-3d)
- [20 Validação](#20-validação)
- [21 Leituras da DNV-RP-O501](#21-leituras-da-dnv-rp-o501)
- [22 Limitações](#22-limitações)
- [23 Preparação do CFD](#23-preparação-do-cfd)
- [24 Malha do CFD](#24-malha-do-cfd)
- [Anexo A (informativo) Matriz de rastreio](#anexo-a-informativo-matriz-de-rastreio)
- [Bibliografia](#bibliografia)

## Prefácio

Este documento é o manual técnico do Erosion Rate, o programa que calcula a taxa de erosão por partículas de areia
em componentes de tubulação segundo a DNV-RP-O501. Ele é mantido no mesmo repositório do código e muda no mesmo
commit de documentação que muda uma conta ou um método. O manual do usuário diz o que a tela mostra; este diz como
cada número é calculado.

Esta 7.ª edição cancela e substitui a 6.ª edição (2026-12-22). A organização é a mesma, no estilo das Diretivas
ISO/IEC, Parte 2 (D-2026-12-20-1). As mudanças em relação à edição anterior são:

- a malha do CFD (Seção 24): a altura da primeira célula (ver 24.1), a seção (ver 24.2), os tamanhos ao longo da linha (ver
  24.3), a parede com os cantos e o cordão da solda (ver 24.4), o tê (ver 24.5), a conferência (ver 24.6) e o que se grava no
  disco (ver 24.7);
- na preparação do CFD, o alvo de uma solda, que passa a ser o cordão com um trecho de tubo (ver 23.1), e o comprimento da perna
  cega do tê, que passa a ser uma entrada (ver 23.2);
- as funções e as réguas da malha no Anexo A, e três referências na Bibliografia.

O Erosion Rate é um projeto independente; não é afiliado à DNV nem à API, nem endossado por elas.

## Introdução

### 0.1 Equações e desenhos editáveis

- Toda equação está escrita em LaTeX dentro do próprio Markdown (`$…$` na linha, `$$…$$` em bloco). O GitHub
  desenha a equação; para corrigir ou acrescentar uma, edita-se o texto deste arquivo. Nenhuma equação é imagem.
- Os esquemas (a Figura 1 e a Figura 2) estão em Mermaid, também texto dentro do Markdown.
- Os desenhos dos componentes, da rota e do riser estão em SVG em `docs/manual/figuras/pt/` e são gerados pelo
  próprio programa a partir do projeto de exemplo (`docs/manual/exemplos/projeto_exemplo.json`) pelo script
  `scripts/manual_figuras.py`. Para mudar um desenho, muda-se o código do desenho ou o projeto de exemplo e roda-se o
  script de novo; o SVG também abre num editor vetorial.
- Este manual também sai em Word (`MANUAL_TECNICO.docx`), com cada equação como equação nativa do Word (clique nela
  e o editor de equações do Word a abre), e em PDF (`MANUAL_TECNICO.pdf`). Os dois são gerados deste Markdown por
  `scripts/manual_word.py`: uma correção feita no Word volta para este texto, e o Word e o PDF são refeitos dele.

### 0.2 O que vem da norma e o que não vem

A DNV-RP-O501 e a API RP 17B são documentos licenciados; as cópias do dono moram fora do repositório
(`arquivos/fontes/`). Este manual segue a regra decidida pelo dono para os manuais («Só citar a tabela e o código»,
2026-12-19):

- **As equações e as relações** entram por extenso, reescritas na notação do programa, com os coeficientes que
  fazem parte delas (por exemplo o 2.5 de $C_1$ da curva, o $8.0\cdot10^{-10}$ da Eq. 4.21).
- **Os valores tabelados** (as propriedades dos materiais e dos agentes, as faixas de aplicação, os fatores de
  geometria, os padrões do black oil, as aberturas da tabela do choke, as constantes ao lado da Eq. 3.3 e o $C_1$
  da galeria) **não são copiados**: o manual dá o símbolo, a tabela da norma e o nome no código, onde o valor está.
- Nenhum texto, figura ou tabela da norma é reproduzido.

### 0.3 Numeração e remissões

- **As seções** deste manual são citadas pelo número: «Seção 12» é a seção 12 e «ver 12.4» a subseção 12.4. Uma
  seção da norma é citada sempre com o nome do documento: «DNV-RP-O501, 4.7» é a seção 4.7 da norma.
- **As fórmulas** têm o número deste manual à direita, entre parênteses, pela seção: (12.9) é a 9.ª fórmula da
  Seção 12; no texto, «Eq. (12.9)». Ao lado da fórmula, entre colchetes, o número da equação na norma: [Eq. 4.28];
  no texto, «Eq. 4.28», sem parênteses. Uma fórmula derivada aqui, que não está na norma, não tem colchetes.
- **As figuras e as tabelas** são numeradas em sequência no manual (Figura 1, Tabela 1) e, no anexo, com a letra
  dele (Tabela A.1). A legenda da figura vai embaixo dela; a da tabela, em cima. «Tabela 3-2» e «Figura 4-8», com
  hífen, são tabelas e figuras da norma.

## 1 Escopo

Este manual especifica as equações e os métodos matemáticos que o Erosion Rate usa, na ordem da DNV-RP-O501, cada um
com a seção e o número da equação na norma, o módulo do código que o calcula e a régua que o refaz à mão: a resposta
à erosão, os materiais e os agentes, o fator de geometria, o escoamento, a areia, a faixa de aplicação, os modelos dos
componentes (DNV-RP-O501, 4.5 a 4.12), a areia aceitável e a gestão de areia, a abertura mínima de choke e o
diagnóstico de falha dele e os parâmetros de erosão por ensaio; e os métodos
que não vêm da norma: a rota, o riser flexível, a cadeia das análises, os gráficos de caso, os desenhos, a vista 3D, a
preparação do CFD e a malha dele. A Seção 20 compara o programa com os casos de validação da norma, e a Seção 22 diz o que o programa não
faz.

O manual não descreve o uso da tela (é o manual do usuário). Da erosão por CFD (DNV-RP-O501, Apêndice C), ele descreve o que
já existe, a escolha do ponto e o corte da geometria (Seção 23) e a malha (Seção 24); o resto vem com as próximas etapas.

## 2 Referências normativas

Os documentos a seguir são citados no texto de forma que parte ou todo o seu conteúdo constitui requisito deste
manual. Para as referências datadas, vale só a edição citada.

- DNV-RP-O501, *Managing sand production and erosion*. DNV, edição de agosto de 2015, emendada em setembro de 2021.
  Seções 2, 3, 4 e 5, Apêndices B.10 e E. (Documento licenciado; não distribuído aqui.)
- API RP 17B, *Recommended Practice for Flexible Pipe*. American Petroleum Institute, 5.ª edição, maio de 2014.
  Citadas: API RP 17B, 4.3.4; API RP 17B, Tabelas 1 e 2; API RP 17B, Figura 6. (Documento licenciado; não
  distribuído aqui.)

## 3 Termos, definições e símbolos

### 3.1 Termos e definições

Para os fins deste manual, aplicam-se os termos e as definições a seguir.

**3.1.1 referência de cálculo**: a DNV-RP-O501; a tela diz «a referência de cálculo» e não escreve o nome da norma
(D-2026-12-18-2).

**3.1.2 caso**: o conjunto das entradas de uma conta de erosão, nas unidades da tela (`core/dnv/caso.py`).

**3.1.3 análise**: um cálculo guardado no projeto, com o tipo, o nome, as entradas e as dependências (Seção 17).

**3.1.4 base**: a análise de erosão de que uma rota, um riser, uma vazão de areia pela sonda ou uma gestão de areia
dependem; numa preparação do CFD, a rota, o riser ou a análise de erosão de que ela depende (Seção 23).

**3.1.5 aviso**: a mensagem de um valor fora da faixa de aplicação da norma; a conta segue.

**3.1.6 erro**: a mensagem de uma entrada impossível; a conta para.

**3.1.7 régua**: o teste automático que refaz uma equação à mão ou confere uma regra (`tests/`).

**3.1.8 acervo**: o arquivo dos casos de validação (`tests/baselines/fixture/casos_dnv.json`).

**3.1.9 catraca**: o registro, por sistema operacional, dos números de todos os casos do acervo (ver 4, item 7).

**3.1.10 `repr`**: a forma mais curta do número em ponto flutuante que relê o mesmo valor.

### 3.2 Símbolos

Os símbolos usados nas fórmulas estão na Tabela 1.

Tabela 1 — Símbolos

| símbolo | grandeza | unidade na conta |
|---|---|---|
| $D$ | diâmetro interno do tubo (na redução, $D_1$ a montante) | m |
| $d_p$ | diâmetro médio da partícula (a tela pede µm; a conta usa $d_p = 10^{-6}\cdot d_{p,\mu m}$) | m |
| $\rho_p$, $\rho_t$ | massa específica da partícula e do material do alvo | kg/m³ |
| $\rho_l$, $\rho_g$, $\rho_m$ | massa específica do líquido, do gás e da mistura | kg/m³ |
| $\mu_l$, $\mu_g$, $\mu_m$ | viscosidade dinâmica do líquido, do gás e da mistura | kg/(m·s) |
| $\nu_m$ | viscosidade cinemática da mistura | m²/s |
| $V_{ls}$, $V_{gs}$, $V_m$ | velocidades superficiais do líquido e do gás e a da mistura | m/s |
| $U_p$ | velocidade característica de impacto da partícula | m/s |
| $\alpha$ | ângulo de impacto (a conta usa radianos) | rad |
| $K$, $n$ | constante de erosão e expoente de velocidade do material | (m/s)$^{-n}$, – |
| $F(\alpha)$ | função do ângulo de impacto | – |
| $A_t$ | área exposta ao impacto | m² |
| $m_p$ | vazão mássica de areia | kg/s |
| $M_p$ | massa total de areia (a tela pede toneladas; a conta usa kg) | kg |
| $E_{L,m}$ | perda de espessura por massa de areia | mm/ton |
| $E_{L,y}$ | perda de espessura anual | mm/ano |
| $E$ | perda de espessura acumulada | mm |
| $GF$ | fator de geometria | – |

O ano da norma tem 365 dias: $t_{ano} = 3600\cdot24\cdot365 = 31\,536\,000$ s.

## 4 Política de precisão

1. **O número inteiro do float.** Toda conta é feita em ponto flutuante de dupla precisão (IEEE 754, 53 bits de
   mantissa), com as funções corretamente arredondadas da biblioteca do Python (`math`). Nenhum resultado é
   arredondado no caminho: a tela escolhe as casas só na hora de escrever (ver 19.6), e o arquivo, o Copy e a
   dica guardam o `repr`, a forma mais curta que relê o mesmo float.
2. **Nenhum fator de ajuste.** Nenhum coeficiente é calibrado contra os ensaios; os desvios medidos contra o
   Apêndice E ficam à vista (Seção 20).
3. **O produto definido, não o impresso.** Onde a norma imprime um valor arredondado ao lado de um produto definido,
   usa-se o produto exato: $C_{unit} = 1000\cdot3600\cdot24\cdot365 = 3.1536\cdot10^{10}$ e não o
   $3.15\cdot10^{10}$ impresso (ver 12.1; D-2026-12-17-2, leitura 4).
4. **Somas e distâncias.** Uma soma longa de comprimentos usa a soma compensada de Neumaier [2] ou `math.fsum`
   (a soma exatamente arredondada); uma distância usa `math.dist`/`math.hypot`, que não estouram nem perdem
   algarismos no quadrado intermediário; um ângulo entre direções usa $\operatorname{atan2}(\lVert v_1\times
   v_2\rVert,\, v_1\cdot v_2)$, exato perto de 0° e de 180° (onde $\arccos$ perde precisão).
5. **O zero exato.** Onde o programa testa «reto» ou «direção não muda», o teste é contra o zero EXATO, sem
   tolerância escondida: o usuário vê o ângulo em `repr` e corrige a coordenada (D-2026-12-18-6, leitura 4).
6. **Aviso e erro.** Um valor fora da faixa de aplicação da norma dá um **aviso** e a conta segue (a norma diz
   «should be limited»); uma entrada impossível (diâmetro zero, ângulo fora do domínio da função) dá um **erro** e a
   conta para. O domínio devolve chaves (`core/dnv/avisos.py`); a tela traduz.
7. **A catraca.** Os números de todos os casos do acervo (`tests/baselines/fixture/casos_dnv.json`) são guardados em
   `repr` por sistema operacional (`scripts/catraca.py`, D-2026-12-17-5); um número que muda sem a versão do modelo
   subir é recusado. A versão do modelo hoje é `MODEL_VERSION = 2` (`core/versao_modelo.py`).

## 5 Caminho de uma conta de erosão

A Figura 1 mostra, em mapa mental, as oito etapas de uma conta de erosão, cada uma com a seção da norma, o módulo do
código e as grandezas que ela produz.

```mermaid
mindmap
  root(("`**Conta de erosão**
  core.dnv.executor.calcular`"))
    caso["`**1 · Entradas (caso)**
    core/dnv/caso.py
    nas unidades da tela`"]
    esc["`**2 · Escoamento**
    DNV-RP-O501, 4.4.2
    core/dnv/escoamento/
    V_ls, V_gs, V_m, ρ_m, μ_m, ν_m, Q_m`"]
    mat["`**3 · Material e agente**
    Tabelas 3-2, 5-1 e 5-2
    core/dnv/materiais.py, material_alvo.py, agentes.py
    K, n, ρ_t, ρ_p`"]
    areia["`**4 · Areia**
    DNV-RP-O501, 4.4.3
    core/dnv/areia.py
    m_p`"]
    gf["`**5 · Fator de geometria**
    Tabela 4-2
    core/dnv/fator_geometria.py
    GF`"]
    comp["`**6 · Modelo do componente**
    DNV-RP-O501, 4.5 a 4.12
    core/dnv/componentes/`"]
    lim["`**7 · Faixa de aplicação**
    Tabela 4-1
    core/dnv/limites.py
    avisos`"]
    res["`**8 · Resultado**
    E_L,m · E_L,y · E
    intermediários · avisos`"]
```

Figura 1 — Caminho de uma conta de erosão

O despacho é `core.dnv.executor.calcular`. A ordem é fixa: o escoamento, o material, o agente e o $K$ efetivo, a
massa específica da partícula, $d_p$ em metros, $m_p$, o $GF$ e o modelo do componente. A faixa de aplicação confere
o escoamento e o componente, e o resultado reúne as saídas do componente e todos os avisos. Os avisos do escoamento,
do componente, do material e da concentração de areia saem juntos, cada um uma vez (`executor.sem_repeticao`: a mesma chave com
os mesmos parâmetros em `repr` aparece uma só vez, na ordem em que apareceu). Os valores do escoamento e da areia
entram nos intermediários do resultado, com a equação de onde vieram.

## 6 Resposta à erosão

Referência: DNV-RP-O501, 3.2.1 e 4.4.1.

### 6.1 Perda de material

$$E_{m,m} = K\,U_p^{\,n}\,F(\alpha) \qquad \text{[kg/kg]} \qquad \text{[Eq. 3.1 = Eq. 4.1]} \tag{6.1}$$

$$E_m = E_{m,m}\,m_p \qquad \text{[kg/s]} \qquad \text{[Eq. 3.2 = Eq. 4.2]} \tag{6.2}$$

$$E_{L,m} = \frac{E_{m,m}}{\rho_t\,A_t} \qquad \text{[m/kg]} \qquad \text{[Eq. 4.3]} \tag{6.3}$$

$$E_L = E_{L,m}\,m_p \qquad \text{[m/s]} \qquad \text{[Eq. 4.4]} \tag{6.4}$$

$$E = E_{L,m}\,M_p \qquad \text{[m]} \qquad \text{[Eq. 4.5]} \tag{6.5}$$

Código: `core/dnv/resposta.py`. $K > 0$, $n > 0$; $U_p$, $F(\alpha)$, $m_p$ e $M_p$ não negativos.

### 6.2 Função do ângulo de impacto

Materiais dúcteis (os aços e os materiais alternativos da Tabela 3-2):

$$F(\alpha) = A\,\Big[\sin\alpha + B\,\big(\sin\alpha - \sin^2\alpha\big)\Big]^{k}\,\Big[1 - e^{-C\alpha}\Big],
\qquad \alpha\in\Big[0,\tfrac{\pi}{2}\Big] \qquad \text{[Eq. 3.3]} \tag{6.6}$$

com $A$, $B$, $C$ e $k$ os valores da tabela ao lado da Eq. 3.3 (no código, `DUCTIL_A`, `DUCTIL_B`, `DUCTIL_C`,
`DUCTIL_K` em `core/dnv/constantes.py`).

Materiais frágeis (as cerâmicas e os carbonetos da Tabela 3-2):

$$F(\alpha) = \frac{2\alpha}{\pi}, \qquad \alpha\in\Big[0,\tfrac{\pi}{2}\Big] \qquad \text{[Eq. 3.4]} \tag{6.7}$$

A função de cada material é a da coluna de dependência angular da Tabela 3-2 (`core.dnv.angulo.f_material`). Um
$\alpha$ fora de $[0, \pi/2]$ é recusado. Os graus da tela viram radianos por `math.radians`; o gráfico F(α) usa o
mesmo caminho (ver 18.3).

## 7 Materiais e agentes erosivos

Referência: DNV-RP-O501, Tabelas 3-2, 5-1 e 5-2.

- **O material do alvo** (`core/dnv/materiais.py`, `TABELA_3_2`): para cada linha da Tabela 3-2, $\rho_t$, $K$, $n$
  e a ductilidade. A linha que na norma leva o nome comercial de uma liga de níquel é «liga de níquel» no programa,
  com os mesmos números. O grupo «aço» são as quatro primeiras linhas (`materiais.e_aco`).
- **O material do usuário** (`core/dnv/material_alvo.py`, D-2026-12-21-7): um material que a Tabela 3-2 não tem entra na
  mesma Eq. (6.1) com quatro dados do usuário: $\rho_t$, $K$, $n$ e a função $F(\alpha)$, a dúctil (Eq. (6.6)) ou a
  frágil (Eq. (6.7)). O $K$ e o $n$ são digitados ou os de um ensaio do projeto (Seção 14). Os três números têm de ser
  maiores que zero, e o que falta é recusado com o nome dele: nada é completado. Com os números de uma linha da Tabela
  3-2, a conta é a daquela linha, ao bit. O resultado mostra também o $n$ e o $\rho_t$ usados. O programa avisa:
  - com todo material do usuário, que o $K$ é o do ângulo em que $F(\alpha) = 1$ (Seção 14). Num dúctil, $F(90°) = 0.6$: um
    $K$ medido a 90° dá uma erosão $40\,\%$ mais baixa que a certa. Num frágil, $F(30°) = 1/3$: um $K$ medido a 30° dá um
    terço da certa;
  - com o $K$ e o $n$ de um ensaio, quando $U_p$ está fora das velocidades ensaiadas (com as duas pontas dentro): a
    DNV-RP-O501, B.6, manda escolher as velocidades do ensaio pela aplicação;
  - na face da solda, cujo modelo é de aço, e com o cavaco metálico, que se confira se o material é um aço.
- **As equações sem $K$** (`core/dnv/base_empirica.py`, D-2026-12-22-1 e -2): as do tubo reto (Eq. (12.3) e (12.4)) e a da solda
  a jusante (Eq. (12.8)) não têm $K$, $n$ nem $\rho_t$. A DNV-RP-O501 as dá para tubo de aço (4.5 e 4.6) e para a areia de
  quartzo (4.2). Com outro alvo ou outro agente o número é o mesmo, e o programa avisa:
  - com um material dúctil da Tabela 3-2 que não é aço, que o número é o do aço e para que lado ele erra. Com o mesmo
    impacto e a mesma $F(\alpha)$, a Eq. (6.1) deixa a perda de espessura de dois materiais na razão dos $K\,U_p^n/\rho_t$
    deles. Acima do maior dos quatro aços a erosão esperada é maior que a mostrada; abaixo do menor, é menor; entre os dois,
    é a de um aço. Nos quatro materiais, acima de 1.6 m/s ela é maior: a 15 m/s, a do PRFV/epóxi é 9.75 vezes
    a do aço carbono;
  - com um material frágil, que o número é o do aço, sem o lado: a $F(\alpha)$ dele é outra, a razão com a do aço muda com o
    ângulo, e estas equações não dão o ângulo;
  - com o material do usuário, que se confira se ele é um aço; se não é, o programa não diz o lado;
  - com um agente cujo $K$ para aço (Tabela 5-2) é outro que o do quartzo, de que lado o número erra num tubo de aço: o
    propante triturado erode mais que o quartzo, e a erosão esperada é maior que a mostrada; a calcita e a barita erodem
    menos.

  A norma não diz como levar o $K$ a essas equações. Multiplicar o coeficiente pela razão dos $K$ seria um fator de
  ajuste, e o programa não o faz.
- **O agente** (`core/dnv/agentes.py`, `TABELA_5`): a areia de quartzo é a base dos modelos; os outros agentes têm a
  massa específica da Tabela 5-1 e o $K$ para alvo de aço da Tabela 5-2. O cavaco metálico não tem massa específica
  na tabela: o usuário a informa (a conta recusa sem ela, `erro.rho_p_obrigatoria`), e o $K$ sobre aço é o do quartzo,
  como a DNV-RP-O501, seção 5, admite de forma conservadora.
- **O $K$ efetivo** (`agentes.k_efetivo`): com quartzo, o $K$ do material (Tabela 3-2); com outro agente, o $K$ da Tabela
  5-2, **só com alvo de aço**. A Tabela 5-2 inteira é de aço, o cavaco metálico incluído: um agente que não é quartzo com
  um alvo da Tabela 3-2 que não é aço é recusado, porque a norma não tem dado para isso (D-2026-12-17-2, leitura 11). Com
  o material do usuário, que o programa não sabe se é um aço, o cavaco entra com o $K$ do material e com o aviso; os
  outros agentes são recusados, menos nas equações sem $K$, que não leem esse material. O expoente $n$ e $\rho_t$ são
  sempre os do material.
- **A massa específica da partícula**: a que o usuário der; sem ela, a da Tabela 5-1 do agente.

## 8 Fator de geometria

Referência: DNV-RP-O501, 4.3 e Tabela 4-2.

Os modelos supõem um trecho reto a montante de mais de $10\,D$. Com menos que isso entre componentes, a previsão é
multiplicada pelo $GF$ da Tabela 4-2 (a norma o dá como orientação). O programa (`core.dnv.fator_geometria`) tem
cinco arranjos: isolado, no mesmo plano, fora do plano, desconhecido e informado à mão. Sem informação sobre o
isométrico, a DNV-RP-O501, 4.7, 4.8 e 4.9, manda $GF = 2$, e o arranjo «desconhecido» é isso. Para «fora do plano»
a tabela dá uma faixa: o usuário escolhe dentro dela, e o padrão é o extremo conservador (D-2026-12-17-2, leitura 9).
Um $GF$ informado à mão tem de ser $\ge 1$.

O $GF$ entra na curva (Eq. 4.34 a 4.36), no tê cego (4.47 a 4.49), na redução (4.55 a 4.57), na carcaça flexível (pelo
modelo de curva) e na galeria de choke (pelo modelo de curva). O tubo reto (4.21, 4.22), a solda (4.26, 4.27) e a
sonda (4.61, 4.62) não o têm na norma, e o programa não o aplica a eles.

## 9 Escoamento

Referência: DNV-RP-O501, 4.4.2.

### 9.1 Velocidades e mistura

$$U_p = V_m = V_{ls} + V_{gs} \qquad \text{[Eq. 4.6]} \tag{9.1}$$

$$V_{ls} = \frac{4\,m_l}{\rho_l\,\pi\,D^2} \qquad \text{[Eq. 4.7]} \qquad\qquad
V_{gs} = \frac{4\,m_g}{\rho_g\,\pi\,D^2} \qquad \text{[Eq. 4.8]} \tag{9.2}$$

$$\rho_m = \frac{\rho_l\,V_{ls} + \rho_g\,V_{gs}}{V_{ls} + V_{gs}} \qquad \text{[Eq. 4.9]} \qquad\qquad
\mu_m = \frac{\mu_l\,V_{ls} + \mu_g\,V_{gs}}{V_{ls} + V_{gs}} \qquad \text{[Eq. 4.10]} \tag{9.3}$$

$$\nu_m = \frac{\mu_m}{\rho_m} \qquad \text{[Eq. 4.11]} \tag{9.4}$$

Código: `core/dnv/escoamento/superficial.py`, `mistura.py`, `estado.py`. O programa tem três caminhos de entrada:

- **velocidades superficiais**: $V_{ls}$ e $V_{gs}$ dadas, com as propriedades de cada fase;
- **vazões mássicas**: $m_l$ e $m_g$ [kg/s] dadas; $V_{ls}$ e $V_{gs}$ pela Eq. (9.2);
- **black oil**: ver 9.2.

Em todos: $U_p = V_m$ e a vazão real $Q_m = V_m\,A_{pipe}$, com $A_{pipe} = \frac{\pi}{4}D^2$ (a Eq. 4.16
invertida; é a vazão de que a Eq. 4.20 e a galeria de choke precisam). Uma fase ausente ($V = 0$) não entra nas
médias, e a propriedade dela pode faltar; faltando a de uma fase presente, a conta diz qual
(`erro.falta_propriedade`). Com $V_{ls} + V_{gs} = 0$ não há mistura e a conta é recusada (`erro.sem_escoamento`).

### 9.2 Modelo black oil

Referência: DNV-RP-O501, Tabela 4-3 e Eq. 4.12 a 4.18.

As constantes da condição padrão ($P_0$, $T_0$, $R$) e os padrões das propriedades ($\rho_o$, $\rho_w$, $MW$, $Z$)
são os da Tabela 4-3 (no código: `P0_BARA`, `T0_K`, `R_UNIVERSAL`, `BLACK_OIL_PADRAO` em
`core/dnv/constantes.py`). A temperatura entra em °C na tela e vira kelvin por $T = T_{°C} + 273.15$.

$$WC = \frac{Q_w}{Q_o + Q_w} \qquad \text{[Eq. 4.12]} \qquad\qquad GOR = \frac{Q_g}{Q_o} \qquad \text{[Eq. 4.13]} \tag{9.5}$$

O programa escreve com duas abreviações exatas: a razão água-óleo $r_w = \frac{WC}{1 - WC} = \frac{Q_w}{Q_o}$ e o
volume real de gás por Sm³, $f_g = \frac{P_0\,T\,Z}{P\,T_0}$:

$$Q_m = Q_o\,\frac{1 + r_w + GOR\,f_g}{24\cdot3600} \qquad \text{[Eq. 4.14]} \tag{9.6}$$

$$A_{pipe} = \frac{\pi}{4}D^2 \qquad \text{[Eq. 4.15]} \qquad\qquad V_m = \frac{Q_m}{A_{pipe}} \qquad \text{[Eq. 4.16]} \tag{9.7}$$

$$\rho_m = \frac{\rho_o + r_w\,\rho_w + GOR\,\dfrac{P_0\,MW\cdot10^5}{R\,T_0}}{1 + r_w + GOR\,f_g} \qquad \text{[Eq. 4.17]} \tag{9.8}$$

$$\mu_m = \frac{\mu_o + r_w\,\mu_w + GOR\,f_g\,\mu_g}{1 + r_w + GOR\,f_g} \qquad \text{[Eq. 4.18]} \tag{9.9}$$

Código: `core/dnv/escoamento/black_oil.py`. As leituras da norma:

- na Eq. 4.14 a norma imprime «$P_o$» no termo do gás; nas Eq. 4.17 e 4.18 o mesmo termo leva $P_0$, e «$P_o$» não é
  definido na Tabela 4-3. Usa-se $P_0$ (D-2026-12-17-2, leitura 1);
- a Tabela 4-3 imprime a unidade de $R$ como «J/kgK»; com $MW$ em kg/kmol só J/(kmol·K) fecha a conta, e é a unidade
  usada (leitura 5).

As viscosidades $\mu_o$, $\mu_w$ e $\mu_g$ entram na Eq. 4.18 mas não estão na Tabela 4-3: são entradas obrigatórias,
sem padrão. A formulação é por Sm³ de óleo: exige $Q_o > 0$ e $WC < 1$ (`erro.black_oil_sem_oleo`).

As velocidades superficiais e as massas específicas de fase não são saídas da norma neste modelo; o programa as
separa dos próprios termos das Eq. 4.14 e 4.17, só para conferir a Tabela 4-1:

$$V_{ls} = \frac{Q_o\,(1 + r_w)}{86\,400\,A_{pipe}},\qquad V_{gs} = \frac{Q_o\,GOR\,f_g}{86\,400\,A_{pipe}}, \tag{9.10}$$

$$\rho_l = \frac{\rho_o + r_w\,\rho_w}{1 + r_w},\qquad \rho_g = \frac{P_0\,MW\cdot10^5}{R\,T_0\,f_g},\qquad
\mu_l = \frac{\mu_o + r_w\,\mu_w}{1 + r_w}. \tag{9.11}$$

A régua confere que essas fases, levadas à Eq. (9.3), devolvem o $\rho_m$ e o $\mu_m$ das Eq. (9.8) e (9.9).

## 10 Areia

### 10.1 Carga de areia

Referência: DNV-RP-O501, 4.4.3.

$$m_p = m_m\cdot ppmW\cdot10^{-6} \qquad \text{[Eq. 4.19]} \qquad\qquad
m_p = \rho_p\,\frac{m_m}{\rho_m}\,ppmV\cdot10^{-6} \qquad \text{[Eq. 4.20]} \tag{10.1}$$

com $m_m = \rho_m\,Q_m$ a vazão mássica total da mistura. A seção também admite g/s e ton/ano:

$$m_p = \frac{g/s}{1000}, \qquad m_p = \frac{(ton/ano)\cdot1000}{t_{ano}}. \tag{10.2}$$

Código: `core/dnv/areia.py`. O ppmV muda com a pressão e a temperatura (a norma avisa): ele vale na condição em que a
vazão real foi calculada. A concentração que $m_p$ representa, $ppmV = \frac{m_p}{\rho_p\,Q_m}\cdot10^{6}$ (a Eq. 4.20
invertida, `ppmv_equivalente`), é conferida contra o limite de concentração da Tabela 4-1 em toda conta. A massa
total $M_p$, quando dada (em toneladas), dá a perda acumulada $E$.

### 10.2 Areia aceitável e gestão de areia

Referência: DNV-RP-O501, 2.4, 2.6, 2.7 e 2.8; D-2026-12-21-3 e D-2026-12-21-6.

A análise «gestão de areia» (`core/dnv/gestao_areia.py`) parte de uma análise de erosão, a base, e dá a areia que a
linha aceita por ano, a **menor** de duas.

**Pela erosão** (DNV-RP-O501, 2.6.1): a taxa que gasta a sobre-espessura de erosão $e_{adm}$ [mm] só no fim da vida
restante $t$ [ano]. Com a $E_{L,m}$ do componente da base,

$$E_{adm} = \frac{e_{adm}}{t}\ \text{[mm/ano]},\qquad m_{ero} = \frac{E_{adm}}{E_{L,m}}\ \text{[ton/ano]}. \tag{10.3}$$

Com $E_{L,m} = 0$ a erosão não limita. A $e_{adm}$ e o $t$ são os que **restam** hoje: usar a sobre-espessura original com
a vida restante daria areia demais. Uma $e_{adm}$ menor que o mínimo da DNV-RP-O501, 2.6.1, para tubulação de aço
(`E_ADM_MINIMA_MM`) dá o aviso `aviso.gestao.e_adm_pequena`. Os outros avisos dependem do componente da base:

- a carcaça do flexível: $e_{adm}$ maior que a erosão tolerável dela (DNV-RP-O501, 4.11 d); ver 12.8) dá
  `aviso.gestao.carcaca_acima`; sem a espessura da fita na base, `aviso.gestao.carcaca_sem_fita`;
- a galeria de choke, um item especial da DNV-RP-O501, 2.6.1: o valor é do fabricante (`aviso.gestao.fabricante`);
- a face da solda: a DNV-RP-O501, 4.6, diz que a erosão dela normalmente não limita a linha (`aviso.gestao.solda_face`).

**Pela capacidade de tratar a areia** (DNV-RP-O501, 2.6.2), dada em volume $V$ de areia assentada, saturada de água, por
ano: o volume anual, ou o volume aceito entre duas remoções dividido pelo intervalo entre elas. A massa que entra na
$E_{L,m}$ é a da areia **seca**. Com $\varphi$ a fração sólida do leito, $\rho_{sat} = \varphi\,\rho_p + (1 - \varphi)\,\rho_a$,
logo

$$\rho_{seca} = \varphi\,\rho_p = \rho_p\,\frac{\rho_{sat} - \rho_a}{\rho_p - \rho_a}\ \text{[kg/m³]},\qquad
m_{cap} = \frac{V\,\rho_{seca}}{1000}\ \text{[ton/ano]}, \tag{10.4}$$

com $\rho_a$ a massa específica da água e $\rho_a < \rho_{sat} < \rho_p$ (senão, recusado). O padrão de $\rho_{sat}$ na
tela é o que a DNV-RP-O501, 2.6.2, dá para a areia saturada (`RHO_SATURADA_PADRAO`). A norma não faz esse balanço: usar a
massa saturada no lugar da seca daria uma areia aceitável maior que a que a capacidade permite.

Duas hipóteses: toda a areia da linha assenta no vaso, o que fica do lado seguro; e o $V$ é a parte da capacidade que cabe
a **esta** linha. A norma fala da capacidade da instalação, e um vaso pode receber vários poços: o programa conhece uma
linha só, e a tela pede a parte dela.

A areia aceitável e o uso dela pela areia da base, $m_{base}$ [ton/ano]:

$$m_{aceit} = \min(m_{ero},\, m_{cap}),\qquad u = \frac{m_{base}}{m_{aceit}}. \tag{10.5}$$

Sem capacidade informada, só a erosão limita, e o aviso `aviso.gestao.sem_capacidade` o diz; $u > 1$ dá o aviso
`aviso.gestao.acima`.

**A classe de serviço erosivo** (DNV-RP-O501, 2.7.1, Tabela 2-1, `TABELA_2_1`) sai da velocidade da mistura no tubo. As
leituras: os intervalos da tabela tocam-se nas pontas, e uma velocidade sobre a fronteira é da classe de **cima**, a mais
severa; acima da última classe o programa o diz, sem extrapolar o potencial; na redução, a velocidade é a de jusante,
$V_{m,2} = U_p$ (Eq. 4.52), a maior das duas. A tabela é da tubulação: com a base numa galeria de choke, a classe é a do
tubo, não a da galeria. O potencial relativo é uma ordem de grandeza, dada pela norma para a velocidade média de cada
intervalo; ele só aparece na tela, e nenhuma conta o usa.

**O risco e as salvaguardas** (DNV-RP-O501, 2.7.2, Tabela 2-2, e 2.8; `core/dnv/salvaguardas.py`): o programa **não
calcula** o risco, que depende das consequências e dos critérios da operação. Ele guarda o nível que o usuário dá, sem e
com as salvaguardas marcadas, e confere se as respostas combinam entre si e com a classe de serviço. A medição contínua
da areia é a premissa da areia aceitável (DNV-RP-O501, 2.4): sem ela marcada, e com areia na base, há um aviso.

**O gráfico contra a velocidade**, como o da sonda (ver 12.7), refaz a conta inteira do executor com **todas** as vazões
da base multiplicadas pelo mesmo fator (`core/dnv/escala_escoamento.py`): a mistura fica a mesma ($\rho_m$ e $\mu_m$ não
mudam, porque o fator cancela nas Eq. 4.9 e 4.10), e $V_m$ é proporcional ao fator. O texto abaixo do gráfico diz quantos
pontos estão fora de uma faixa, como na sensibilidade (ver 18.1). Cada ponto confere-se com a areia que ele mostra, a
aceitável aqui e a deduzida na sonda, e não com a da base: a concentração é a dela (D-2026-12-22-2).

## 11 Faixa de aplicação

Referência: DNV-RP-O501, 4.2 e Tabela 4-1.

A Tabela 4-1 limita o diâmetro da partícula, as massas específicas da partícula e do alvo, o diâmetro do tubo, o raio
da curva, as velocidades superficiais, as massas específicas e as viscosidades das fases e a concentração de
partículas. O programa (`core/dnv/limites.py`, `TABELA_4_1`) confere cada parâmetro que a conta usou e, fora da
faixa (fronteiras incluídas na faixa), dá o aviso `aviso.fora_tabela_4_1` com o parâmetro, o valor, a faixa e a
unidade; a conta segue. Uma fase ausente não é conferida. Cada modelo confere os parâmetros que usa (a curva, por
exemplo, confere $D$, $d_p$, $\rho_p$, $\rho_t$ e $R$); o executor confere em toda conta a concentração e a massa
específica da partícula, esta também onde o modelo não a usa (o tubo reto, a solda e a sonda), e, no tubo reto e na solda
a jusante, o diâmetro da partícula. Um mesmo aviso sai uma vez.

## 12 Componentes

Referência: DNV-RP-O501, 4.5 a 4.12.

### 12.1 Saídas comuns e o $C_{unit}$

Quase todos os modelos têm a forma «uma perda de espessura por massa de areia $X$ [m/kg] vezes fatores». Com $X$ já
com todos os fatores do modelo, as três saídas são (`core/dnv/componentes/saidas.py`):

$$E_{L,m} = X\cdot10^{6}\ \ \text{[mm/ton]},\qquad E_{L,y} = X\,m_p\,C_{unit}\ \ \text{[mm/ano]},\qquad
E = X\,M_p\cdot10^{3}\ \ \text{[mm]}, \tag{12.1}$$

$$C_{unit} = 1000\cdot3600\cdot24\cdot365 = 3.1536\cdot10^{10} \qquad \text{[Eq. 4.24, 4.33, 4.46, 4.54, 4.60]} \tag{12.2}$$

(o $10^6$ das Eq. 4.34, 4.47, 4.55 e 4.61 converte m/kg em mm/ton; o $10^3$ das Eq. 4.36, 4.49 e 4.57 converte m em
mm com $M_p$ em kg). A norma imprime «$= 3.15\cdot10^{10}$» ao lado do produto; o programa usa o produto exato
(`core.dnv.constantes.C_UNIT`, D-2026-12-17-2, leitura 4). A consequência aceita: os resultados anuais diferem do
produto com $3.15\cdot10^{10}$ em $+0.11\,\%$.

### 12.2 Tubo reto liso

Referência: DNV-RP-O501, 4.5.

$$E_{L,m} = 8.0\cdot10^{-10}\,U_p^{2.6}\,D^{-2} \qquad \text{[mm/ton]} \qquad \text{[Eq. 4.21]} \tag{12.3}$$

$$E_{L,y} = 2.5\cdot10^{-5}\,U_p^{2.6}\,D^{-2}\,m_p \qquad \text{[mm/ano]} \qquad \text{[Eq. 4.22]} \tag{12.4}$$

Código: `core/dnv/componentes/tubo_reto.py`. Escoamento turbulento; a correlação não depende da massa específica, da
viscosidade nem do tamanho da partícula. Foi estabelecida para tubo vertical e vale, conservadoramente, para
horizontal com a areia dispersa. As duas equações vão **como impressas** (D-2026-12-17-2, leitura 10): como
$8.0\cdot10^{-10}\cdot t_{ano}/1000 = 2.52288\cdot10^{-5}$, que a norma arredonda para $2.5\cdot10^{-5}$, a
$E_{L,y}$ da Eq. (12.4) é $0.9\,\%$ menor que $E_{L,m}\times$ (carga anual); o intermediário `E_Lm_x_carga_anual`
mostra a segunda forma. A perda acumulada não é dada pela DNV-RP-O501, 4.5: é $E = E_{L,m}\,M_p$ [mm, com $M_p$ em
ton] (a Eq. (6.5)). As duas são de um tubo de aço com areia de quartzo: com outro material ou outro agente o número não
muda, e o programa avisa (Seção 7).

### 12.3 Junta soldada

Referência: DNV-RP-O501, 4.6.

**O lado de face para o escoamento** (o procedimento de 5 passos):

1. $\alpha$ = o ângulo entre a solda e o escoamento; desconhecido, $\alpha = 60°$ (o valor conservador da norma), com
   o aviso `aviso.solda_angulo_padrao`;
2. $F(\alpha)$ pela função do material (Eq. (6.6) ou (6.7));
3. $$A_t = \frac{\pi D^2}{4\sin\alpha} = \frac{A_{pipe}}{\sin\alpha} \qquad \text{[Eq. 4.23]} \tag{12.5}$$
   e o $C_{unit}$ da Eq. 4.24;
4. $$C_2 = \begin{cases} x, & x < 1\\ 1, & x \ge 1\end{cases}, \qquad x = \frac{10^6\,d_p}{30\,\rho_m^{1/2}}
   \qquad \text{[Eq. 4.25]} \tag{12.6}$$
5. $$E_{L,y} = K\,F(\alpha)\,U_p^{\,n}\,\frac{\sin\alpha}{\rho_t\,A_{pipe}}\,C_2\,C_{unit}\,m_p
   \qquad \text{[mm/ano]} \qquad \text{[Eq. 4.26]} \tag{12.7}$$

A Eq. 4.26 vem com o $K$ e o $n$ do aço fixos ao lado dela. O programa usa o $K$ efetivo e o $n$ do material
escolhido; com um material que não é aço, dá o aviso `aviso.modelo_so_aco` (o modelo foi estabelecido para aço). Com
um aço da Tabela 3-2 e a areia de quartzo, o $K$ e o $n$ são os da Eq. 4.26 e a conta é a dela ao bit; com outro
agente da Tabela 5-2 sobre aço, entra o $K$ desse agente (Seção 7). A norma lembra que a erosão na face arredonda o
cordão e normalmente não limita a integridade.

**O lado a jusante** (a turbulência do desprendimento de vórtices), com $h$ a altura do cordão [m]:

$$E_{L,y} = 3.3\cdot10^{-2}\,\big(7.5\cdot10^{-4} + h\big)\,U_p^{2.6}\,D^{-2}\,m_p \qquad \text{[mm/ano]} \qquad
\text{[Eq. 4.27]} \tag{12.8}$$

A DNV-RP-O501, 4.6, dá só a forma anual. A forma por tonelada sai da mesma equação dividida pela carga anual
($m_p\,t_{ano}/1000$ ton/ano), a relação das Eq. 4.3 e 4.4; ela é anotada como derivada. A geometria é a inicial da
solda (a mudança dela ao erodir não é considerada). A equação também é de um tubo de aço com areia de quartzo, com os
mesmos avisos do tubo reto (Seção 7). Código: `core/dnv/componentes/solda.py`.

### 12.4 Curva

Referência: DNV-RP-O501, 4.7.

1. O ângulo característico de impacto, com $R$ o raio de curvatura **em número de diâmetros**:
   $$\alpha = \arctan\frac{1}{\sqrt{2R}} \qquad \text{[Eq. 4.28]} \tag{12.9}$$
2. Os grupos adimensionais:
   $$A = \frac{\rho_m^2\,\tan\alpha\,U_p\,D}{\rho_p\,\mu_m} = \frac{Re_D\,\tan\alpha}{\beta},\qquad
   \beta = \frac{\rho_p}{\rho_m} \qquad \text{[Eq. 4.29]} \tag{12.10}$$
3. O diâmetro crítico relativo da partícula:
   $$\gamma_c = \frac{d_{p,c}}{D} = \begin{cases} \dfrac{1}{\beta\,[1.88\ln A - 6.04]}, & 0 < \gamma_c < 0.1\\[2mm]
   0.1, & \gamma_c > 0.1 \ \text{ou}\ \gamma_c \le 0\end{cases} \qquad \text{[Eq. 4.30]} \tag{12.11}$$
   com $\gamma = d_p/D$.
   Quando $1.88\ln A - 6.04 = 0$ o quociente não existe: é o limite em que $\gamma_c\to\pm\infty$, e a própria
   equação manda $0.1$ dos dois lados; o programa usa $0.1$ (`curva.gama_critico`). Nota: com $\gamma_c$
   exatamente $0.1$ a equação não diz o ramo; os dois dão $0.1$.
4. A correção do tamanho da partícula:
   $$G = \begin{cases} \gamma/\gamma_c, & \gamma < \gamma_c\\ 1, & \gamma \ge \gamma_c\end{cases}
   \qquad \text{[Eq. 4.31]} \tag{12.12}$$
5. A área exposta:
   $$A_t = \frac{\pi D^2}{4\sin\alpha} = \frac{A_{pipe}}{\sin\alpha} \qquad \text{[Eq. 4.32]} \tag{12.13}$$
6. $F(\alpha)$ pela função do material, com o $\alpha$ do passo 1;
7. $C_1 = 2.5$ (o fator de modelo e geometria: impactos múltiplos, concentração na parte de fora da curva,
   incerteza do modelo);
8. o $C_{unit}$ da Eq. 4.33;
9. as perdas:
   $$E_{L,m} = \frac{K\,F(\alpha)\,U_p^{\,n}}{\rho_t\,A_t}\,G\,C_1\,GF\cdot10^{6} \qquad \text{[mm/ton]} \qquad
   \text{[Eq. 4.34]} \tag{12.14}$$
   $$E_{L,y} = \frac{K\,F(\alpha)\,U_p^{\,n}}{\rho_t\,A_t}\,G\,C_1\,GF\,m_p\,C_{unit} \qquad \text{[mm/ano]} \qquad
   \text{[Eq. 4.35]} \tag{12.15}$$
   $$E = \frac{K\,F(\alpha)\,U_p^{\,n}}{\rho_t\,A_t}\,G\,C_1\,GF\,M_p\cdot10^{3} \qquad \text{[mm]} \qquad
   \text{[Eq. 4.36]} \tag{12.16}$$

Código: `core/dnv/componentes/curva.py`. O modelo de curva é também a base da carcaça flexível (ver 12.8) e da
galeria de choke (ver 12.9), que trocam $C_1$ e as entradas geométricas; por isso $C_1$ é parâmetro no código. O
modelo depende só de $R$: a deflexão da curva não entra (o desenho a mostra com 90°, e a rota a mostra sem a usar).

### 12.5 Tê cego

Referência: DNV-RP-O501, 4.8.

1. Os grupos:
   $$\gamma = \frac{d_p}{D}\ \ \text{[Eq. 4.37]},\qquad \beta = \frac{\rho_p}{\rho_m}\ \ \text{[Eq. 4.38]},\qquad
   Re_D = \frac{V_m\,D}{\nu_m}\ \ \text{[Eq. 4.39]} \tag{12.17}$$
   Para $\beta < 40$:
   $$\gamma_c = \frac{0.14}{\beta}\ \ \text{[Eq. 4.40]},\qquad
   c = \begin{cases} \dfrac{19}{\ln Re_D}, & \gamma < \gamma_c\\ 0, & \gamma \ge \gamma_c\end{cases}\ \ \text{[Eq. 4.41]}, \tag{12.18}$$
   $$C_1 = \frac{3}{\beta^{0.3}}\ \ \text{[Eq. 4.42]} \tag{12.19}$$
   Para $\beta \ge 40$:
   $$b = \Big[\ln\Big(\frac{Re_D}{10\,000} + 1\Big) + 1\Big]^{-0.6} - 1.2,\qquad
   \gamma_c = 0.0035\Big(\frac{\beta}{40}\Big)^{b}, \tag{12.20}$$
   $$c = \begin{cases} \dfrac{19}{\ln Re_D}, & \gamma < \gamma_c\\ -0.3\,\big(1 - 1.01^{\,40-\beta}\big), &
   \gamma \ge \gamma_c\end{cases},\qquad C_1 = 1.0 \qquad \text{[Eq. 4.43]} \tag{12.21}$$
2. $$G = \Big(\frac{\gamma}{\gamma_c}\Big)^{c} \qquad \text{[Eq. 4.44]} \tag{12.22}$$
3. $$A_t = \frac{\pi D^2}{4} \qquad \text{[Eq. 4.45]} \tag{12.23}$$
4. o $C_{unit}$ da Eq. 4.46;
5. $$E_{L,m} = \frac{K\,U_p^{\,n}}{\rho_t\,A_t}\,G\,C_1\,GF\cdot10^{6}\ \ \text{[Eq. 4.47]}, \tag{12.24}$$
   $$E_{L,y} = \frac{K\,U_p^{\,n}}{\rho_t\,A_t}\,G\,C_1\,GF\,m_p\,C_{unit}\ \ \text{[Eq. 4.48]}, \tag{12.25}$$
   $$E = \frac{K\,U_p^{\,n}}{\rho_t\,A_t}\,G\,C_1\,GF\,M_p\cdot10^{3}\ \ \text{[Eq. 4.49]},\qquad U_p = V_m. \tag{12.26}$$

O tê não tem $F(\alpha)$ (o impacto é frontal na parede cega). As leituras (D-2026-12-17-2):

- o ramo que a norma rotula «$b \ge 40$» é o ramo $\beta \ge 40$: o anterior é «$\beta < 40$» e $b$ só é definido
  dentro dele (leitura 3);
- a Eq. 4.48 imprime $m_p$ duas vezes; com $m_p^2$ a unidade não sai mm/ano e a equação deixaria de ser a 4.47 vezes a
  carga anual, como nas curvas (4.35) e nas reduções (4.56). Usa-se $m_p$ uma vez (leitura 2).

$Re_D \le 1$ deixa $19/\ln Re_D$ sem sentido (o modelo é para escoamento turbulento) e é recusado
(`erro.reynolds_baixo`). Código: `core/dnv/componentes/te_cego.py`.

### 12.6 Redução

Referência: DNV-RP-O501, 4.9.

O ângulo $\alpha$ é o da parede cônica com o eixo; o modelo vale para $\alpha \in [10°, 80°]$ (fora disso, o aviso
`aviso.reducao_angulo`). $D_2 \ge D_1$ é recusado.

1. $F(\alpha)$ pela função do material (a norma diz «dúctil» para os aços; um material frágil usa a Eq. 3.4, pela
   coluna da Tabela 3-2);
2. $$A_t = \frac{\pi}{4\sin\alpha}\,\big(D_1^2 - D_2^2\big) \qquad \text{[Eq. 4.50]} \tag{12.27}$$
3. $$A_{ratio} = 1 - \Big(\frac{D_2}{D_1}\Big)^2 \qquad \text{[Eq. 4.51]} \tag{12.28}$$
4. $$U_p = V_{m,2} = V_{m,1}\,\Big(\frac{D_1}{D_2}\Big)^2 \qquad \text{[Eq. 4.52]} \tag{12.29}$$
5. o $C_2$ da Eq. 4.53 (a mesma forma da Eq. 4.25, a Eq. (12.6));
6. o $C_{unit}$ da Eq. 4.54;
7. $$E_{L,m} = \frac{K\,F(\alpha)\,U_p^{\,n}}{\rho_t\,A_t}\,A_{ratio}\,C_2\,GF\cdot10^{6}\ \ \text{[Eq. 4.55]}, \tag{12.30}$$
   $$E_{L,y} = \frac{K\,F(\alpha)\,U_p^{\,n}}{\rho_t\,A_t}\,A_{ratio}\,C_2\,GF\,m_p\,C_{unit}\ \ \text{[Eq. 4.56]}, \tag{12.31}$$
   $$E = \frac{K\,F(\alpha)\,U_p^{\,n}}{\rho_t\,A_t}\,A_{ratio}\,C_2\,GF\,M_p\cdot10^{3}\ \ \text{[Eq. 4.57]}. \tag{12.32}$$

$\rho_m$ e o $GF$ são os da linha de montante (o caso). Código: `core/dnv/componentes/reducao.py`.

### 12.7 Sonda intrusiva

Referência: DNV-RP-O501, 4.10.

O modelo vale para o ângulo da superfície da sonda entre 10° e 90° (típico $45° \pm 15°$; abaixo de 10°, o aviso
`aviso.sonda_angulo`) e supõe a areia distribuída por igual na seção do tubo.

1. $$A_t = \frac{\pi}{4}D^2\,\frac{1}{\sin\alpha} \qquad \text{[Eq. 4.58]} \tag{12.33}$$
2. $F(\alpha)$ pela curva do material ou, conservadoramente, $F(\alpha) = 1$ (a norma dá as duas; a caixa
   «F(α) = 1» da tela escolhe a segunda);
3. o $C_2$ da Eq. 4.59;
4. o $C_{unit}$ da Eq. 4.60;
5. $$E_{L,m} = \frac{K\,U_p^{\,n}\,F(\alpha)}{A_t\,\rho_t}\,C_2\cdot10^{6}\ \ \text{[Eq. 4.61]}, \tag{12.34}$$
   $$E_{L,y} = \frac{K\,U_p^{\,n}\,F(\alpha)}{A_t\,\rho_t}\,C_2\,m_p\,C_{unit}\ \ \text{[Eq. 4.62]}. \tag{12.35}$$

**A vazão de areia pela erosão medida na sonda** (a inversa):

$$m_p = \frac{E_{L,measured}}{E_{L,m}\,C'_{unit}},\qquad C'_{unit} = \frac{3600\cdot24\cdot365}{1000} = 3.1536\cdot10^{4}
\qquad \text{[Eq. 4.63]} \tag{12.36}$$

com $E_{L,measured}$ em mm/ano e $E_{L,m}$ em mm/ton (o «$3.15\cdot10^4$» impresso é o produto arredondado,
D-2026-12-17-2, leitura 4). A norma avisa que a inversa não deve ser usada com $V_m < 5$ m/s; o programa dá o aviso
`aviso.sonda_inversa_v_baixa`. Código: `core/dnv/componentes/sonda.py` (`vazao_areia_medida`).

A análise «vazão de areia pela sonda» (`core/dnv/sonda_inversa.py`, D-2026-12-21-2) toma de uma análise de erosão da
sonda, a base, tudo menos a areia: dela sai a $E_{L,m}$, e a Eq. (12.36) dá $m_p$. **O fechamento**: o caso da base com a
$m_p$ deduzida volta pelo executor, e a $E_{L,y}$ dele tem de ser a perda medida; os avisos mostrados são os dessa conta
(a concentração conferida é a da areia deduzida, não a da base). O gráfico contra a velocidade guarda a perda medida e
refaz a conta com todas as vazões da base escaladas (ver 10.2), de 5 m/s para cima: abaixo, a inversa não se usa.

O lado seguro **troca** na inversa: $F(\alpha) = 1$ dá mais erosão por tonelada e, com a mesma perda medida, menos areia.
Com ele marcado na base, a $m_p$ sai $F(\alpha)$ vezes a da curva do material (0.6 vez num dúctil a 90°), e o aviso
`aviso.sonda_inversa.f_conservador` dá as duas (D-2026-12-21-6). A conta segue com a escolha da base.

### 12.8 Duto flexível com carcaça intertravada

Referência: DNV-RP-O501, 4.11.

A norma não traz modelo novo: manda usar o modelo de curva (ver 12.4, Eq. (12.9) a (12.16)) com estas regras:

a) $D$ = o **menor** diâmetro interno da carcaça;

b) $R$ = o menor raio de curvatura em operação, considerando o comportamento dinâmico; de forma conservadora, o MBR
   de projeto. Na Eq. 4.28, $R$ entra em diâmetros: $R = \text{MBR}/D$;

c) um fator mínimo de 2 para a borda de ataque da carcaça, aplicado por cima do modelo de curva;

d) a erosão tolerável da carcaça: 10 % da espessura da fita, salvo outra indicação do fabricante.

$$E^{\text{flex}} = GF_{\text{carcaça}}\cdot E^{\text{curva}}\big(D_{\min},\,R = \text{MBR}/D_{\min},\,GF\big),\qquad GF_{\text{carcaça}} \ge 2, \tag{12.37}$$

para as três saídas. A leitura (D-2026-12-17-2, leitura 7, confirmada): o fator da carcaça **multiplica** o resultado
do modelo de curva, que já leva o $GF$ do arranjo da Tabela 4-2. Com a espessura da fita $t_{fita}$ [mm] e a fração
tolerável $f$ (padrão 0.10):

$$e_{tol} = f\,t_{fita}\ \text{[mm]},\qquad t_{vida} = \frac{e_{tol}}{E_{L,y}}\ \text{[ano]}\ \ (E_{L,y} > 0). \tag{12.38}$$

O modelo de curva vale para flexíveis até $R = 50\,D$; acima disso, o aviso `aviso.flexivel_r_maximo` (a conta
segue). Código: `core/dnv/componentes/flexivel.py`.

### 12.9 Galeria de choke

Referência: DNV-RP-O501, 4.12.5 e Tabela 4-5.

O modelo de curva (ver 12.4) com as entradas da Tabela 4-5: $R$ = o raio da galeria [m], $D$ = a folga entre a
gaiola e o corpo [m], $H$ = a altura efetiva da galeria [m], e

$$A_g = 2\,H\,D,\qquad U_p = \frac{3}{4}\,\frac{Q_m}{A_g}, \tag{12.39}$$

com $Q_m$ a vazão real [m³/s] e o $C_1$ da Tabela 4-5 (no código, `C1_GALERIA` em
`core/dnv/componentes/choke_galeria.py`) no lugar do da curva. A leitura (D-2026-12-17-2, leitura 6): a Tabela 4-5 dá
$R$ em metros e a Eq. 4.28 pede $R$ em diâmetros; converte-se $R/D$ com $D$ = a folga. Os outros parâmetros do modelo
de curva ($A_t$ pela Eq. 4.32 com $D$ = a folga, $\gamma = d_p/D$, o $GF$) seguem a DNV-RP-O501, 4.7. A norma valida
o modelo contra CFD e poucos ensaios em escala real e diz que ele não é mais preciso que um fator $\pm3$: o resultado
leva sempre o aviso `aviso.choke_incerteza`.

## 13 Choke: abertura mínima e diagnóstico de falha

### 13.1 Abertura mínima recomendada

Referência: DNV-RP-O501, 4.12.3 e Figura 4-8.

A velocidade de estrangulamento:

$$V_c = \left(\frac{4\,(P_1 - P_2)}{\rho_{1,m} + \rho_{2,m}}\right)^{1/2}\ \text{[m/s]},\qquad P\ \text{em Pa}
\ (P_{Pa} = 10^5\,P_{bara}). \tag{13.1}$$

A abertura mínima recomendada (% do $C_v$ máximo da gaiola) sai da tabela da Figura 4-8 (`TABELA_4_8` em
`core/dnv/choke_abertura.py`), pela linha da carga de areia [g/s] e pela coluna da $V_c$. A carga em outra unidade é
convertida exatamente para g/s, a unidade em que a tabela é lida: $\text{kg/s}\times1000$ ou
$\text{ton/ano}\times10^6/t_{ano}$ (assim, 0.1 g/s $= 3.1536$ ton/ano). A coluna em ton/ano que a figura imprime ao
lado é um equivalente arredondado e não é usada.

A leitura das fronteiras (D-2026-12-17-2, leitura 8): cada faixa fecha embaixo e abre em cima, o que dá a abertura
**maior** sobre a fronteira; a última coluna de velocidade fecha no seu limite de cima, e uma $V_c$ acima dele é
recusada com o aviso `aviso.choke_vc_fora` (sem extrapolar). $P_1 < P_2$ é recusado. A norma diz que a tabela é um
exemplo a ajustar às recomendações do fabricante do choke: o resultado leva sempre o aviso `aviso.choke_exemplo`.

**Os gráficos do choke** (`core/dnv/choke_graficos.py`, D-2026-12-19-9), sem tabela nova:

- **abertura mínima × $V_c$**: os degraus da linha da carga do caso; o valor de cada degrau é o que a função da conta
  devolve no início da faixa (o ponto fechado);
- **$V_c$ × queda de pressão**: a Eq. (13.1) com $\rho_{1,m}$, $\rho_{2,m}$ e $P_1$ do caso fixos, em
  $N = 201$ pontos igualmente espaçados $\Delta P_i = P_1\,i/(N - 1)$, de $\Delta P = 0$ a $\Delta P = P_1$; e as
  quedas em que $V_c$ alcança cada fronteira de coluna, pela inversa exata
  $$P_1 - P_2 = \frac{V_c^2\,(\rho_{1,m} + \rho_{2,m})}{4}. \tag{13.2}$$
  Numa linha real $\rho_{2,m}$ muda com $P_2$: a curva é a equação com os números do caso, não um modelo do escoamento.

### 13.2 Diagnóstico de falha

Referência: DNV-RP-O501, 4.12.4 e Tabela 4-4; D-2026-12-21-4.

A Tabela 4-4 é uma matriz de modos de falha e de sintomas, com uma marca certa ou entre parênteses, e as origens típicas
de cada modo. O programa (`core/dnv/choke_diagnostico.py`) guarda só a matriz, em chaves; os textos da tela são do
programa.

Com o conjunto $S$ dos sintomas marcados e o conjunto $C_j$ dos que a causa $j$ dá, a causa aparece quando
$S \cap C_j \neq \varnothing$. A ordem: o maior número de sintomas explicados, $\lvert S \cap C_j\rvert$; no empate, o
maior número de marcas certas entre eles; no empate, a ordem da tabela. Para cada causa o programa diz também o que ela
não explica, $S \setminus C_j$, e o que ainda se pode conferir, $C_j \setminus S$. A norma não dá frequências: a ordem
**não é** uma probabilidade, e o programa não inventa nenhuma. Uma célula que a tabela da norma deixa vazia nas origens
aparece como não dada. Uma origem pode vir também do título do modo de falha: a limpeza malfeita do poço, no objeto preso
(D-2026-12-21-6).

## 14 Parâmetros de erosão por ensaio

Referência: DNV-RP-O501, Apêndice B.10.

Com $N$ velocidades de ensaio $u_{p,i}$ (em ordem) e a perda medida a $F(\alpha) = 1$, $E_{90}(u_{p,i})$ [kg/kg]:

$$n = \frac{1}{N - 1}\sum_{i=1}^{N-1}\frac{\ln\big[E_{90}(u_{p,i+1})/E_{90}(u_{p,i})\big]}{\ln\big[u_{p,i+1}/u_{p,i}\big]},
\qquad K = \frac{1}{N}\sum_{i=1}^{N}\frac{E(u_{p,i})}{u_{p,i}^{\,n}}. \tag{14.1}$$

Exige $N \ge 2$, velocidades distintas e perdas positivas. Código: `core/dnv/ensaio_material.py` (`ajustar`).

A norma escreve o $n$ com a perda a 90°, $E_{90}$, e o $K$ com a perda $E$ a $F(\alpha) = 1$. O programa recebe **uma**
perda por velocidade e usa a mesma nas duas somas (D-2026-12-21-6). As duas são uma só num frágil, em que
$F(90°) = 1$. Num dúctil, $F(\alpha) = 1$ perto de 35°, e $F(90°) = 0.6$: se a perda digitada for a de 90°, o $n$ não muda,
porque o fator é o mesmo em todas as velocidades e sai da razão, mas o $K$ sai 0.6 vez o certo, do lado **inseguro**. O
ângulo não é uma entrada: a tela pede a perda medida a $F(\alpha) = 1$ e diz o que acontece a 90°.

A análise «ensaio de material» (`core/dnv/ensaio_ajuste.py`, D-2026-12-21-2) põe as velocidades digitadas em ordem
crescente, porque o $n$ é a média das inclinações entre velocidades **vizinhas**, e dá, além de $K$ e $n$:

- em cada velocidade, a perda ajustada $K\,u_{p,i}^{\,n}$ e a razão medida / ajustada, a dispersão do ensaio em volta da
  lei de potência (a norma não dá um critério de aceitação, e o programa não inventa um);
- o expoente local entre cada par de velocidades vizinhas, os termos da soma da Eq. (14.1);
- a razão medida / $K_{ref}\,u_{p,i}^{\,n_{ref}}$, com um material da biblioteca (Tabela 3-2) escolhido só para comparar.

Há aviso com menos de três velocidades (a DNV-RP-O501, B.6, pede no mínimo três), com $n \le 0$ e com uma perda acima de
1 kg/kg. A biblioteca continua a da Tabela 3-2. O $K$ e o $n$ ajustados entram na conta de erosão que os pede: a do
material do usuário (Seção 7) ligado a este ensaio, que leva também os avisos do ensaio.

## 15 Rota

Referência: D-2026-12-18-6 (confirmada).

A rota é uma análise que depende de **uma** análise de erosão (a base). Nenhuma física nova: cada componente da rota é
o executor da Seção 5 com o caso da base e um campo trocado — o componente e, na curva, o $R$ do nó
(`core/dnv/rota.py`).

**A geometria** (`core/geometria/rota.py`): os nós $P_i = (x, y, z)$ [m], $x$ para o leste, $y$ para o norte, $z$
para cima; o escoamento vai do primeiro nó ao último.

- O comprimento verdadeiro de um trecho é a distância euclidiana em 3D, $L = \lVert P_{i+1} - P_i\rVert$
  (`math.dist`); o comprimento total usa `math.fsum`.
- A deflexão num nó interno, com $v_1 = P_i - P_{i-1}$ e $v_2 = P_{i+1} - P_i$:
  $$\delta = \operatorname{atan2}\big(\lVert v_1\times v_2\rVert,\; v_1\cdot v_2\big)\ \ [°],\qquad 0° \le \delta \le 180°. \tag{15.1}$$
  A conferência «a direção muda» é $\delta > 0$ **exato** (leitura 4).
- Entre dois nós, um tubo reto; curva e tê cego só num nó interno onde a direção muda; solda e sonda só onde ela
  não muda; redução só no último nó; uma mudança de direção sem curva nem tê é recusada (leitura 2).
- Os itens da rota, na ordem do escoamento: o componente do nó 1 (se houver), o trecho 1–2, o componente do nó 2, …
  O item de **maior** $E_{L,y}$ é o que governa (o primeiro, no empate).

**Os limites que a conta não esconde**: o modelo de curva usa só $R$ — a deflexão é mostrada e não entra (leitura 3);
a linha usa **um** estado de escoamento, o da base, sem hidráulica ao longo dela (leitura 1); o componente da própria
base não entra; a carcaça flexível e a galeria de choke não servem de base (o $D$ delas não é o diâmetro interno do
tubo).

## 16 Riser flexível

Referência: D-2026-12-19-1 (confirmada).

O riser é uma análise que depende de **uma** análise de erosão de duto flexível (a base). A conta é a de 12.8
(`core/dnv/riser.py`).

### 16.1 Raio por três pontos

Para o perfil por pontos, o raio em cada ponto interno é o do círculo pelos três pontos vizinhos (a curvatura de
Menger [1]). Com $v_1 = P_i - P_{i-1}$ e $v_2 = P_{i+1} - P_i$:

$$R_i = \frac{\lVert v_1\rVert\,\lVert v_2\rVert\,\lVert v_1 + v_2\rVert}{2\,\lVert v_1\times v_2\rVert} \tag{16.1}$$

— o raio do círculo circunscrito ao triângulo, $R = abc/(4\,\text{Área})$, com $\text{Área} = \lVert v_1\times
v_2\rVert/2$. Para pontos sobre um círculo, $R$ sai igual ao raio dele, com qualquer espaçamento: não há suavização
nem parâmetro. O produto vetorial usa as diferenças dos pontos vizinhos (a forma que perde menos algarismos perto do
reto). Três pontos alinhados (o produto vetorial zero **exato**) dão $R = \infty$; as duas pontas não têm raio; dois
pontos seguidos iguais são recusados. Código: `core/geometria/curvatura.py`.

O comprimento ao longo do perfil é a soma das cordas, $s_k = \sum_{j \le k}\lVert P_j - P_{j-1}\rVert$, com a soma
compensada de Neumaier [2]: a cada parcela, o erro de arredondamento da adição é guardado e devolvido no fim, para
que o $s$ do último de milhares de pontos não acumule o erro de cada parcela. É o comprimento da poligonal, não o do
arco. O desenho do perfil usa a coordenada horizontal desenvolvida $u$, a soma das distâncias horizontais com a mesma
compensação.

### 16.2 Catenária estática

O modelo (derivado aqui, não lido de norma): um cabo inextensível, sem rigidez à flexão, com peso submerso $w$ por
metro constante, sem corrente e sem movimento do topo. A tração horizontal $H$ é a mesma em todo ponto, e o
equilíbrio de um trecho $ds$ dá

$$H\,\frac{d^2z}{dx^2} = w\,\frac{ds}{dx} = w\,\sqrt{1 + \Big(\frac{dz}{dx}\Big)^2}. \tag{16.2}$$

Com a origem no ponto de toque (TDP: $x = 0$, $z = 0$, tangente horizontal, fundo plano) e $a = H/w$:

$$z(x) = a\,\big(\cosh(x/a) - 1\big),\qquad s(x) = a\,\sinh(x/a), \tag{16.3}$$

e a curvatura $\kappa = z''/(1 + z'^2)^{3/2} = 1/\big(a\cosh^2(x/a)\big)$, então

$$R = a\cosh^2(x/a) = a + \frac{s^2}{a}. \tag{16.4}$$

O menor raio está no TDP e vale $a$. No topo, à altura $h$ acima do fundo e com a tangente a $\theta$ da **vertical**,
$dz/dx = \cot\theta = \sinh(X/a)$, então $\cosh(X/a) = 1/\sin\theta$ e

$$a = \frac{h\,\sin\theta}{1 - \sin\theta},\qquad S = a\cot\theta\ \ \text{(o comprimento suspenso)},\qquad
X = a\,\operatorname{asinh}(\cot\theta). \tag{16.5}$$

O programa calcula em função do arco desde o TDP, sem $\cosh$ grande nem cancelamento perto do TDP:

$$x(s) = a\,\operatorname{asinh}(s/a),\qquad z(s) = \sqrt{a^2 + s^2} - a = \frac{s^2}{\sqrt{a^2 + s^2} + a},\qquad
R(s) = \frac{a^2 + s^2}{a}, \tag{16.6}$$

e $1 - \sin\theta = 2\sin^2\!\big((90° - \theta)/2\big)$, a forma sem cancelamento quando $\theta \to 90°$. Exige
$h > 0$ e $0° < \theta < 90°$. Os pontos vão do topo ao TDP a cada $\Delta s$ de arco medido do TDP ($s = k\,\Delta s$),
mais o topo exato. O modelo **não tem** rigidez à flexão, corrente, movimento da unidade, dinâmica, fundo inclinado
nem o trecho apoiado depois do TDP: é um perfil de referência. Código: `core/geometria/catenaria.py`.

### 16.3 Raio da conta

- **Padrão**: o MBR de projeto da base. A conta é a da base, ao bit, a mesma no riser inteiro; se o perfil tem raio
  menor que o MBR, o aviso `aviso.riser.r_abaixo_mbr` diz onde.
- **Com a caixa «usar o raio local do perfil»**: cada ponto de raio finito é calculado pelo executor com o caso da
  base e o MBR trocado pelo raio do ponto; governa o ponto de **maior** $E_{L,y}$ (o primeiro no empate; sem
  $E_{L,y}$, a maior $E_{L,m}$). Os avisos: o raio local foi escolhido (`aviso.riser.r_do_perfil`), a catenária é
  estática, o menor raio do perfil passa do MBR (menos conservador) e, numa linha só, quantos pontos passam de
  $50\,D$ e o maior $R/D$ (`aviso.riser.r_acima_50d`). Os pontos sem raio finito não são calculados.
- **O caso que governa** (`ResultadoRiser.caso_governante`, D-2026-12-19-2): o da base ou o do ponto que governa;
  refeito pelo executor, devolve o resultado do riser ao bit. É o caso que a sensibilidade, a vida e o F(α) usam com
  o riser selecionado.

### 16.4 Seção do duto flexível

Referência: D-2026-12-19-6 (confirmada); API RP 17B.

A seção é **só desenho**: nenhuma camada entra na conta da erosão. Os tipos de camada, as famílias II e III e a
conferência da pilha seguem a especificação de dutos flexíveis não aderidos (as camadas: API RP 17B, Tabela 1; as
famílias de produto: API RP 17B, Tabela 2; API RP 17B, 4.3.4; a pilha do furo rugoso: API RP 17B, Figura 6 b)).
Código: `core/geometria/secao_flexivel.py`, que cita a fonte de cada regra.

- **A pilha típica** de cada família: as camadas que a API RP 17B, Tabela 2, dá à família nas linhas das funções que
  não são opcionais, de dentro para fora na ordem da API RP 17B, Figura 6 b), com duas armaduras de tração; as
  opcionais e as não estruturais ficam para o usuário.
- **A conferência** (só com camadas; avisos, nunca erro): com a família, cada tipo da pilha típica tem de aparecer e
  a família II não tem armadura de pressão; com ou sem família, as armaduras de tração em número par e 13 regras de
  ordem da forma «o tipo A fica dentro do tipo B» (todas as camadas A dentro de todas as B, ou dentro da B mais de
  fora quando a especificação admite mais de uma capa externa). Cada aviso diz os números das camadas.
- O diâmetro externo desenhado é $D + 2\sum t_k/1000$ [m] (as espessuras em mm, somadas com `math.fsum`).

## 17 Cadeia das análises

Referência: D-2026-12-18-5.

A Figura 2 mostra os tipos de análise do projeto e de qual base cada um depende.

```mermaid
mindmap
  root(("`**Projeto**
  core/analises.py`"))
    erosao["`**Erosão** (base)
    tipo erosao`"]
      rota["`**Rota**
      tipo rota`"]
        cfdrota["`**Preparação do CFD**
        tipo cfd`"]
      gestao["`**Gestão de areia**
      tipo gestao_areia`"]
    flexivel["`**Erosão de duto flexível** (base)
    tipo erosao`"]
      riser["`**Riser flexível**
      tipo riser`"]
        cfdriser["`**Preparação do CFD**
        tipo cfd`"]
    sonda["`**Erosão de sonda** (base)
    tipo erosao`"]
      inversa["`**Vazão de areia pela sonda**
      tipo sonda_inversa`"]
    choke["`**Abertura mínima de choke**
    tipo choke_abertura`"]
    diagnostico["`**Diagnóstico de falha de choke**
    tipo choke_diagnostico`"]
    ensaio["`**Ensaio de material**
    tipo ensaio_material`"]
      material["`**Erosão com o material do usuário**
      tipo erosao
      K e n do ensaio`"]
```

Figura 2 — Cadeia das análises do projeto

Cada cálculo é uma análise (`core/analises.py`): o identificador, o tipo, o nome, as entradas como o usuário as deixou
e as dependências. Um registro de tipos diz como validar as entradas e como calcular. O resultado não vai ao arquivo:
abrir um projeto não recalcula. A preparação do CFD aceita três tipos de base: uma rota, um riser ou a análise de erosão de um
componente (menos a galeria de choke). Um tipo com base (a rota, o riser, a vazão de areia pela sonda, a gestão de areia e a
preparação do CFD) só
calcula com a base **calculada**; «Recalcular» calcula antes as de cima que faltam. A gestão de areia aceita como base
uma análise de erosão de qualquer componente menos a sonda. Uma análise de erosão só depende de outra num caso: o material
do usuário com o $K$ e o $n$ de uma análise de ensaio (`ensaio_do_material`). O arquivo guarda a ligação, e não os dois
números; o cálculo os toma do ensaio **calculado**, e as análises que têm essa erosão como base recebem o caso já com
eles (`caso_da_base`). O estado de cada análise: não calculada, calculada, desatualizada, erro de
entrada, erro de cálculo, tipo desconhecido. O arquivo (`core/projeto.py`, formato 2) é JSON UTF-8 gravado de forma
atômica; a leitura é estrita (recusa chave repetida, NaN, infinito, formato desconhecido).

## 18 Gráficos de caso

Os três gráficos de caso: a sensibilidade, a vida e o F(α).

### 18.1 Sensibilidade

Nenhuma física nova (`core/dnv/sensibilidade.py`): cada ponto é `executor.calcular` sobre uma cópia do caso com
**um** campo trocado, e o resultado de cada ponto é o mesmo que a conta isolada daria (a régua compara ao bit). A
grade é a progressão aritmética

$$x_i = a + (b - a)\,\frac{i}{N - 1},\qquad i = 0, \dots, N - 1,\qquad x_0 = a,\ x_{N-1} = b\ \text{exatos}, \tag{18.1}$$

com $a < b$ e $2 \le N \le 2001$. Um ponto que a conta recusa volta com a chave do erro (a lacuna na curva), nunca
inventado nem pulado em silêncio. Um ponto calculado fora de uma faixa (a da Seção 11, a do ângulo da redução ou da sonda,
a do raio da carcaça, ou a das velocidades do ensaio do material) fica na curva, e o texto abaixo do gráfico diz quantos
são (D-2026-12-22-1).

### 18.2 Vida

Com $m_p$ constante (`core/dnv/vida.py`), a massa de areia em $t$ anos é $M_p = m_p\,t\,t_{ano}/1000$ [ton], e a perda
acumulada das Eq. 4.36, 4.49 e 4.57 fica

$$E(t) = E_{L,y}\,t\ \text{[mm]},\qquad t_{vida} = \frac{e_{adm}}{E_{L,y}}\ \text{[ano]}\ \ (E_{L,y} > 0), \tag{18.2}$$

com $e_{adm}$ a sobre-espessura de erosão (dado do projeto). Com $E_{L,y} = 0$ a perda não avança e não há vida
finita. A geometria inicial vale o tempo todo (como a norma calcula). No tubo reto entra a $E_{L,y}$ da Eq. (12.4), a
mesma da tabela de resultados.

### 18.3 Função F(α)

A curva de 0° a 90° em 181 pontos da mesma grade, com a função do material (Eq. (6.6) ou (6.7)); o $\alpha$ do caso
é marcado: na curva, na carcaça e na galeria, o da Eq. (12.9); na solda de face, o do passo 1 de 12.3; na redução e
na sonda, o ângulo dado. O tê cego, o tubo reto e a solda a jusante não usam $F(\alpha)$, e a sonda com $F = 1$
também não.

## 19 Desenhos e vista 3D

Toda coordenada nasce em `core/geometria/`, sem Qt; a tela só pinta. Os tamanhos que não são dado (o afastamento das
cotas, os eixos, as setas, as marcas dos componentes) são frações da extensão do desenho e são ditos esquemáticos.
Os desenhos do projeto de exemplo, gerados pelo próprio programa, estão no
[manual do usuário, Seções 11, 13, 14 e 15](MANUAL_USUARIO.md); por exemplo, a curva do exemplo da DNV-RP-O501, 4.7
(Figura 3) e o isométrico da rota (Figura 4).

![Figura 3 — A curva do exemplo da DNV-RP-O501, 4.7](../figuras/pt/componente_curva.svg)

![Figura 4 — O isométrico da rota do exemplo](../figuras/pt/rota_isometrico.svg)

Os textos e as setas das cotas têm o tamanho da tela (não escalam com o desenho). Ao exportar em SVG, a cena é
desenhada numa folha de 1200 unidades no lado maior, e cada traço leva a largura de caneta da tela convertida para a
escala do desenho (um leitor que não conhece o traço de largura fixa da tela o mostrava fino demais, ou invisível no
perfil do riser: BUGS.md §27); em PDF, a 96 pontos por polegada; em PNG, com 2400 px no lado maior; e a área exportada
conta os textos na escala da folha, repetindo a conta até ela não mudar (`VistaModelo.area_exportada`, BUGS.md §25).

### 19.1 Desenho do componente

Os itens cotados estão em escala, com as mesmas entradas que o executor passa ao modelo (`desenho_componente.py`); os
comprimentos retos são esquemáticos. Na curva, o ponto de impacto na parede externa usa o $\alpha$ da Eq. (12.9); a
curva é desenhada com 90° de deflexão, que o modelo não usa.

### 19.2 Isométrico da rota

Código: `core/geometria/isometrico.py`.

$$x' = (x - y)\cos30°,\qquad y' = z + (x + y)\sin30°,\qquad \cos30° = \frac{\sqrt3}{2},\ \sin30° = \frac12. \tag{19.1}$$

As distâncias no papel não são as verdadeiras: toda cota leva o comprimento verdadeiro do trecho em 3D. Um trecho
paralelo a $(1, 1, -1)$ projeta-se num ponto (uma propriedade da projeção). Os textos e as linhas de cota
arrastam-se presos ao seu ponto; o arranjo é guardado fora das entradas (D-2026-12-18-7).

### 19.3 Vista 3D

Código: `core/geometria/cena3d.py`, `malha3d.py`; D-2026-12-19-5.

- **A curva da rota**: o arco de raio $R\,D$ tangente aos dois trechos. Com $w_a$ e $w_b$ as direções unitárias do
  trecho que chega e do que sai, a tangente $T = R\,D\tan(\delta/2)$ recua o fim de cada trecho, e
  $$C = (P - T\,w_a) + R\,D\,\hat n,\qquad \mathbf A(\vartheta) = C - R\,D\cos\vartheta\,\hat n + R\,D\sin\vartheta\,w_a,
  \quad \vartheta\in[0, \delta], \tag{19.2}$$
  com $\hat n$ a parte de $w_b$ perpendicular a $w_a$, normalizada, em $\lceil\delta/5°\rceil$ cordas iguais. Uma
  curva só se desenha assim quando cabe: em cada trecho, $T$ de cima $+$ $T$ de baixo $\le$ o comprimento, com todas
  as curvas no seu $R$ (a regra é simétrica); senão, canto, e a nota diz os nós. A conta usa $R$ como foi dado.
- **O tubo varrido** com raio $r$: nas pontas, o anel no plano perpendicular ao trecho, $P + r\,e_k$,
  $e_k = \cos\varphi_k\,u + \sin\varphi_k\,v$, $\varphi_k = 2\pi k/n$, com $(u, v, w)$ a base ortonormal destra; num
  ponto interno, o anel no plano bissetor de normal $b = (w_a + w_b)/\lVert w_a + w_b\rVert$:
  $$X_k = P + r\,e_k + t_k\,w_a,\qquad t_k = -\frac{r\,(e_k\cdot b)}{w_a\cdot b}. \tag{19.3}$$
  A reflexão no plano bissetor leva um cilindro no outro: $X_k$ está a $r$ do eixo dos dois trechos (a elipse da
  meia-esquadria, de semi-eixos $r$ e $r/\cos(\delta/2)$), sem fresta nem sobreposição. Acima de 90° de deflexão
  (`LIMITE_MITRA_GRAUS`), a junta redonda: uma esfera de raio $r$ no ponto.
- O diâmetro é o verdadeiro, sem exagero: na rota, o $D$ da base; no riser, o externo das camadas ou o $D$ da base. A
  linha de centro, na mesma cor, tem largura fixa na tela para não sumir numa rota longa.

### 19.4 Choke

Referência: D-2026-12-19-9.

O corte e a vista 3D são um **esquema** de choke de gaiola em ângulo, sem escala e sem cota: a análise não tem as
dimensões do choke. A posição do obturador é ilustrativa e não mostra a abertura.

### 19.5 Cores

Cada peça leva o índice do seu item, o mesmo nos desenhos 2D, no 3D, nas barras e na tabela; a cor vai do azul (a
menor $E_{L,y}$ da análise) ao vermelho (a maior).

### 19.6 Números na tela

Código: `idiomas/numeros.py`; D-2026-12-19-4.

Com $N$ casas (0 a 10; 3 por padrão): o ponto decimal fixo, `f"{x:.Nf}"` (o arredondamento do Python sobre o valor
binário exato); um valor diferente de zero com $\lvert x\rvert < 10^{-N}$ vai em notação científica com $N$ casas
na mantissa, `f"{x:.Ne}"`; infinito e NaN como o `repr`; o separador decimal é sempre o ponto. «Todos os dígitos» volta ao
`repr`. Nada disso muda um número do domínio.

**Os números que o usuário digita** (`gui/widgets/caixa_numerica.py`, D-2026-12-21-1): o texto da caixa vira o float mais
próximo do decimal escrito, e a caixa guarda esse float inteiro. Ela o mostra com as casas do campo quando elas o dizem
inteiro (o texto, relido, é o mesmo float) e com o `repr` quando não; por isso o texto da caixa, relido, é sempre o valor
guardado. Um texto que não é um número, ou um número fora da faixa do campo, é recusado: a conta recebe um erro com o
nome do campo, nunca o valor de antes.

## 20 Validação

Referência: DNV-RP-O501, 4.7 (o exemplo de cálculo) e Apêndice E.

Os casos estão no acervo, um arquivo só (`tests/baselines/fixture/casos_dnv.json`, D-2026-12-17-3): os números de
entrada, os valores que a norma imprime e os medidos (D-2026-12-18-3). Os números da Tabela 2 e da Tabela 3 são o
`repr` que o programa calcula com esses casos (as réguas `tests/unit/test_dnv_validacao.py` os refazem a cada corrida
da suíte); o gráfico «Ensaios de validação» da aba Gráficos mostra os mesmos pontos.

### 20.1 Exemplo de cálculo da DNV-RP-O501, 4.7

Uma curva de aço de 4″ ($D = 0.1$ m), $V_{ls} = 5$ m/s, $V_{gs} = 10$ m/s, $\rho_l = 800$, $\mu_l = 10^{-3}$,
$\rho_g = 100$, $\mu_g = 1.5\cdot10^{-5}$, $R = 1.5$, quartzo de 250 µm, 0.1 ton/ano, componente isolado. O programa
dá os valores da Tabela 2.

Tabela 2 — O exemplo de cálculo da DNV-RP-O501, 4.7, pelo programa

| grandeza | valor (`repr`) | equação |
|---|---|---|
| $\alpha$ | 30.000000000000004° | 4.28 |
| $\rho_m$ | 333.3333333333333 kg/m³ | 4.9 |
| $\mu_m$ | 0.00034333333333333335 kg/(m·s) | 4.10 |
| $U_p$ | 15.0 m/s | 4.6 |
| $A$ | 105761.17772295764 | 4.29 |
| $\beta$ | 7.95 | 4.29 |
| $\gamma$ | 0.0025 | 4.30 |
| $\gamma_c$ | 0.00800695906156966 | 4.30 |
| $G$ | 0.31222839791938534 | 4.31 |
| $A_t$ | 0.015707963267948967 m² | 4.32 |
| $F(\alpha)$ | 0.9889530017542579 | 3.3 |
| $m_p$ | 3.1709791983764586e-06 kg/s | 0.1 ton/ano |
| $E_{L,m}$ | **0.014395967310546785 mm/ton** | 4.34 |
| $E_{L,y}$ | **0.0014395967310546786 mm/ano** | 4.35 |

A norma imprime 0.014 mm/ton e 0.0014 mm/ano: o programa arredondado às mesmas casas dá os mesmos números (critério
«arredondado» do acervo). O $\alpha$ sai $30°$ a menos do último bit porque $\arctan(1/\sqrt3)$ e a conversão para graus
passam pelo float.

### 20.2 Ensaios do Apêndice E

O medido é $E'/M_p$ exato nas Tabelas E-1, E-2, E-3 e E-5 e a coluna medida da Tabela E-4 (os números estão no
acervo). O critério da norma, «dentro de ±2 do resultado do ensaio», é lido como o fator 2:
$\tfrac12 \le \text{programa}/\text{medido} \le 2$, fronteiras incluídas (D-2026-12-18-3, confirmada). A Tabela 3 dá o
resultado de cada ensaio.

Tabela 3 — O programa contra os ensaios medidos do Apêndice E

| ensaio | programa $E_{L,m}$ [mm/ton] | programa / medido | impresso / medido | dentro do fator 2 |
|---|---|---|---|---|
| E-1 | 0.25679428777544455 | 1.2326 | 1.2480 | sim |
| E-2 | 0.17061864971320195 | 2.1218 | 2.1141 | **não** |
| E-3 | 1.9523684283550327 | 2.0918 | 2.0357 | **não** |
| E-5, $F(\alpha)$ | 0.14754133273083814 | 0.9836 | 1.0667 | sim |
| E-5, $F = 1$ | 0.15328979125795394 | 1.0219 | 1.0667 | sim |
| E-4, caso 1 | 0.2694417556356064 | 1.4969 | 1.6667 | sim |
| E-4, caso 2 | 0.39917666650534944 | 1.7356 | 1.7391 | sim |
| E-4, caso 3 | 0.41236320035896384 | 0.9818 | 0.9524 | sim |
| E-4, caso 4 | 0.3862528706253584 | 1.5450 | 1.6000 | sim |
| E-4, caso 5 | 3.3655135917110055 | 1.2020 | 1.2857 | sim |
| E-4, caso 6 | 3.341328121462546 | 0.5063 | 0.5455 | sim |
| E-4, caso 7 | 3.0594168770521657 | 0.4249 | 0.4583 | **não** |
| E-4, caso 8 | 3.767212638050403 | 0.4709 | 0.5000 | **não** |
| E-4, caso 9 | 4.11434401812391 | 0.5143 | 0.5500 | sim |
| E-4, caso 10 | 6.142741719475142 | 0.5850 | 0.5714 | sim |
| E-4, caso 11 | 8.51965185219943 | 0.6358 | 0.6791 | sim |
| E-4, caso 12 | 8.999952625993851 | 0.6767 | 0.7293 | sim |

(As razões estão com 4 casas; o exato está na saída do script.) **13 dos 17 ensaios** ficam dentro do fator 2. O
próprio cálculo impresso da norma também sai do fator 2 contra o medido exato em E-2, E-3 e E-4 caso 7: a norma diz
«dentro de ±2» porque divide pelo $E''$ arredondado que imprime.

### 20.3 Programa contra o cálculo impresso da norma

Os critérios do acervo (D-2026-12-17-3): «arredondado» (o programa, arredondado às casas impressas, é igual ao
impresso) no exemplo da DNV-RP-O501, 4.7, em E-1, E-2 e nos casos 1 a 4 da E-4; «desvio» medido, com limite, em E-3
($+2.75\,\%$), nos casos 5 a 12 da E-4 (de $-7.3\,\%$ a $+2.4\,\%$) e em E-5 ($-7.79\,\%$ com $F(\alpha)$,
$-4.19\,\%$ com $F = 1$).

A edição anterior da norma [3], de novembro de 2007, dá a causa mais provável do desvio da Tabela E-4, menos a do caso 10.
Na E-5 ela dá um indício, e a E-3 não precisa dela (D-2026-12-21-8, D-2026-12-22-1 e D-2026-12-22-2). A régua `tests/unit/test_edicao_2007.py` refaz à
mão as equações daquela edição, sem usar a conta do programa, e mostra:

- as equações refeitas dão, nos 4 dígitos impressos, os 72 resultados que a própria edição de 2007 imprime do programa
  dela (o Apêndice B dela: duas janelas e a tabela de 70 números do estudo de parâmetros);
- na curva, só a função $F(\alpha)$ mudou de lá para cá: em 2007 ela era um polinômio de oito termos, e hoje é a Eq.
  (6.6). Trocada uma pela outra, a conta do programa é a de 2007, com diferença relativa menor que $10^{-12}$;
- **E-4**: com a $F(\alpha)$ de 2007, 11 dos 12 calculados impressos estão ao alcance das entradas impressas, contado o
  arredondamento delas; com a de hoje, só os 4 primeiros. A coluna da razão com o medido, impressa ao lado, concorda: os
  dois números juntos saem em 11 casos com a de 2007 e em 3 com a de hoje. A de 2007 é a causa mais provável, e não a
  única que serve: o raio da curva é o mesmo na tabela inteira, e a troca da $F(\alpha)$ é ali um fator só, 1.0799. Com a
  $F(\alpha)$ de hoje, um raio de 4.50 a 4.515 diâmetros, que também se imprime «5», dá os mesmos 11 casos. A de 2007 não
  pede essa coincidência: ela dá os 11 com o raio nominal, 5;
- **E-4, caso 10**: o impresso, 6.0, não sai com a velocidade da mistura em nenhuma das duas edições, e a causa não se
  determina. As entradas da linha fecham entre si como as das outras. Duas causas possíveis dão o que está impresso, a
  razão incluída: a velocidade superficial do gás no lugar da velocidade da mistura (6.08), ou os 6.6 da conta com a
  $F(\alpha)$ de 2007 impressos como 6.0;
- **E-5**: o impresso não sai com a massa específica que a própria tabela dá ao SS-316, nem com $F = 1$, o maior valor
  possível. Sai com $F = 1$ e a massa específica que as Tabelas E-1 e E-3 imprimem para o mesmo SS-316, que é a que a
  edição de 2007 dava a todos os aços. Numa sonda a 45° com o escoamento, como a da tabela, a edição de 2007 manda usar
  $F = 1$, e a de hoje o admite (ver 12.7): o que aponta para a de 2007 é a massa específica;
- **E-3**: o arredondamento do diâmetro impresso cobre o desvio, nas duas edições;
- **E-1 e E-2**: os dois impressos saem nas duas edições.

A norma não diz com que edição o Apêndice E foi calculado: isto é o que os números mostram. O programa segue a edição de
hoje (Seção 2), e nenhuma conta dele muda por causa disso; os limites dos desvios no acervo continuam os mesmos, e nada é
«consertado» com fator de ajuste.

## 21 Leituras da DNV-RP-O501

Referência: D-2026-12-17-2 (confirmada pelo dono em 2026-12-17).

Onde a norma é ambígua ou tem erro tipográfico, o programa segue as leituras da Tabela 4.

Tabela 4 — As leituras da norma

| # | onde | a leitura |
|---|---|---|
| 1 | Eq. 4.14 | o «$P_o$» do termo do gás é $P_0$, a pressão padrão, como nas Eq. 4.17 e 4.18 |
| 2 | Eq. 4.48 | o $m_p$ impresso duas vezes entra uma vez |
| 3 | Eq. 4.43 | o ramo «$b \ge 40$» é o ramo $\beta \ge 40$ |
| 4 | $C_{unit}$, Eq. 4.63 | o produto exato ($3.1536\cdot10^{10}$ e $3.1536\cdot10^{4}$), não o arredondado impresso |
| 5 | Tabela 4-3 | $R$ em J/(kmol·K) |
| 6 | Tabela 4-5 | o raio da galeria em metros dividido pela folga, para a Eq. 4.28 |
| 7 | DNV-RP-O501, 4.11 | o fator da carcaça multiplica o resultado do modelo de curva, que já leva o $GF$ do arranjo |
| 8 | Figura 4-8 | cada faixa fecha embaixo e abre em cima; a última coluna fecha em cima; acima dela, recusado |
| 9 | Tabela 4-2 | «fora do plano»: o $GF$ escolhido dentro da faixa da tabela, padrão o extremo conservador |
| 10 | Eq. 4.22 | como impressa; a diferença de 0.9 % para a Eq. 4.21 × carga anual fica à vista |
| 11 | Tabela 5-2 | agente que não é quartzo com alvo que não é aço: recusado |

As leituras da seção 2 da norma (as fronteiras da Tabela 2-1, a areia seca e a velocidade na redução) estão em 10.2 e as
da Tabela 4-4, em 13.2. A do lado seguro do $F(\alpha)$ na inversa da sonda está em 12.7 e a da perda do ensaio (Apêndice
B.10), na Seção 14.

A leitura 4 tem uma prova independente: os resultados que a edição de 2007 imprime do programa dela saem, nos 4 dígitos,
com o produto exato do $C_{unit}$, e não com o arredondado (ver 20.3).

## 22 Limitações

- Não faz hidráulica ao longo de uma linha: uma rota usa um estado de escoamento só (Seção 15).
- Não calcula o raio de curvatura com a dinâmica do riser: o raio de operação com dinâmica só entra como pontos
  importados de uma análise global (Seção 16).
- Não considera corrosão combinada, erosão por gotas, cavitação nem a corrosão acelerada pelo escoamento (a norma
  trata só a erosão pura, DNV-RP-O501, 4.2).
- Não muda a geometria com a erosão: a vida usa a geometria inicial o tempo todo.
- Não calcula ainda a erosão em detalhe (CFD, DNV-RP-O501, Apêndice C): o programa escolhe o ponto, corta a geometria
  (Seção 23) e faz a malha (Seção 24); o escoamento, a areia e a erosão vêm nas próximas etapas.
- Não faz a malha de um corte com uma sonda, de que não tem as medidas, nem a das ondas da carcaça de um duto flexível (Seção 24).
- Não confere os números de um material do usuário (Seção 7) contra uma medição: não sabe o ângulo nem a areia do ensaio de
  onde vieram, e avisa em vez de corrigir.
- Não calcula o nível de risco (ver 10.2) nem a probabilidade de uma causa de falha de choke (ver 13.2): os dois dependem
  de dados que a norma não dá.

## 23 Preparação do CFD

Referência: DNV-RP-O501, Apêndice C; D-2026-12-22-3 e D-2026-12-22-4 (a segunda, a confirmar pelo dono).

A conta de erosão em detalhe, pela dinâmica dos fluidos computacional (CFD), vem em etapas. Esta seção é a da primeira: da
análise base calculada (uma rota, um riser ou um componente) ao pedaço de geometria que se vai simular. Ela não tem física
nova da erosão, não simula e não usa outro programa. O estado do escoamento é o da base, um só: $U_p$, $\rho_m$ e $\mu_m$ da
mistura no tubo de diâmetro $D$. A galeria de choke não serve de base, porque a análise não tem as medidas da gaiola. Código:
`core/cfd/dominio.py`, que chama os outros módulos de `core/cfd/`.

### 23.1 Pontos quentes

Código: `core/cfd/alvo.py`.

**A ordem** é a da perda anual $E_{L,y}$ da base, da maior para a menor; no empate, ou sem carga de areia, a da relativa
$E_{L,m}$; depois, a do escoamento. Uma rota põe na ordem todos os componentes e todos os trechos retos. Um riser calculado
com o raio do perfil (ver 16.3) põe todos os pontos de raio finito, cada um com o raio dele. Com o MBR de projeto a conta é uma
só para a linha inteira, e a ordem é a do raio do perfil, do menor para o maior. O alvo é o primeiro da ordem, ou o que o
usuário escolher; um alvo escolhido que a base não tem mais é recusado.

**O lugar esperado do impacto** sai da geometria do modelo do componente. Na curva e no flexível, com $R_c$ o raio da linha de
centro em metros, $\delta$ a deflexão e $\alpha$ o ângulo da Eq. (12.9), ele está na parede de fora, a este comprimento da linha
de centro contado do começo da curva:

$$s_{imp} = R_c\,\min(\alpha,\ \delta). \tag{23.1}$$

Com $\delta < \alpha$, a partícula que segue reta passa da curva e bate no tubo depois dela: o lugar fica no fim da curva, com o
aviso `aviso.cfd.alem_da_curva`. No tê cego, é o fundo, na direção do tronco; na redução, o cone, em volta; na solda e na
sonda, o ponto delas; no trecho reto, a parede em volta; num ponto de riser, a parede de fora, no próprio ponto.

**A região do alvo** é a do componente: o arco da curva, a boca do tê, o cone; numa solda, o cordão (ver 24.4) e $1\,D$ de tubo
depois dele, sem entrar no componente seguinte; a sonda é um ponto da linha. O trecho reto não tem um lugar pior que o outro: o alvo são 10 diâmetros no meio dele. Num ponto de riser, é o arco debaixo da maior corda
reta que cabe no furo, o trecho em que uma partícula vinda reta ainda pode bater na parede de fora:

$$L_{alvo} = 2R_c\,\theta,\qquad \cos\theta = \frac{R_c - D/2}{R_c + D/2},\qquad
\theta = \operatorname{atan2}\!\big(\sqrt{2R_c D},\ R_c - D/2\big), \tag{23.2}$$

a corda que toca a parede de dentro e encontra a de fora a $\theta$ de cada lado. A segunda forma do $\theta$ não perde algarismos
com $R_c \gg D$. Exige $R_c > D/2$. O usuário pode dar outro comprimento nos dois últimos casos.

### 23.2 Linha de centro

Código: `core/cfd/linha_centro.py`, `tracado.py`, `biarcos.py`.

A linha de centro é feita de peças exatas pelo comprimento de arco: a reta, o arco de círculo e o trecho de catenária da
Eq. (16.6). Nenhuma é amostrada: só a tela toma pontos delas. O $s$ das emendas é a soma compensada de 16.1.

- **A rota**: cada curva é o arco tangente aos dois trechos, que começa e acaba a $R\,D\tan(\delta/2)$ do nó (ver 19.3). O
  desenho 3D da rota mostra como canto uma curva que não cabe; aqui ela é recusada (`erro.cfd.nao_cabe`): aquela linha não se
  constrói.
- **O tê cego** é um canto da linha: o tronco e o ramal, do mesmo diâmetro, se cruzam no nó. A boca do ramal se abre no tronco à
  distância $b_1$ antes do nó e acaba a $b_2$ depois dele, no começo da perna cega; o ramal volta a ser um tubo inteiro à maior
  das duas:
  $$b_1 = \frac{D}{2}\tan\frac{\delta}{2},\qquad b_2 = \frac{D}{2}\cot\frac{\delta}{2}. \tag{23.3}$$
  Com $\delta = 90°$, as duas valem $D/2$.
- **A redução** é o cone de $D_1$ a $D_2$, com o ângulo $\alpha$ da parede, no prolongamento do último trecho:
  $$L_{cone} = \frac{D_1 - D_2}{2\tan\alpha}. \tag{23.4}$$
  Com $\alpha = 90°$ não há comprimento: recusada (`erro.cfd.reducao_brusca`).
- **O riser pela catenária** é a própria catenária. **O riser por pontos** passa por todos eles com a direção contínua: em cada
  ponto interno, a tangente é a do círculo pelos três pontos vizinhos, o mesmo de que sai o raio da Eq. (16.1). Com
  $v_1 = P_i - P_{i-1}$ e $v_2 = P_{i+1} - P_i$,
  $$t_i \propto \lVert v_2\rVert\,\frac{v_1}{\lVert v_1\rVert} + \lVert v_1\rVert\,\frac{v_2}{\lVert v_2\rVert}. \tag{23.5}$$
  Nas duas pontas, a tangente é a do círculo do vizinho. Entre dois pontos seguidos vão dois arcos de círculo com a tangente comum
  na emenda (o biarco). Com $v = P_2 - P_1$, $t = t_1 + t_2$ e as tangentes dos dois arcos de comprimento igual $d$,
  $$d = \frac{\lVert v\rVert^2}{v\cdot t + \sqrt{(v\cdot t)^2 + \lVert t_1 - t_2\rVert^2\,\lVert v\rVert^2}}, \tag{23.6}$$
  e cada arco, que vira o ângulo $\varepsilon$, tem o raio $d/\tan(\varepsilon/2)$. Pontos sobre um círculo devolvem o círculo, e
  pontos numa reta, a reta, com qualquer espaçamento. Onde o raio muda de um ponto ao outro, o raio dos arcos fica em volta do raio
  da conta, não igual a ele: a análise mostra os dois.

### 23.3 Comprimentos

Código: `core/cfd/comprimentos.py`.

**A montante** do alvo, o mínimo é o maior de dois termos: a distância de reciclagem $L_{rec}$ e a distância $L_p$ em que a areia
alcança o escoamento.

A reciclagem: a entrada da simulação copia o perfil de um plano $L_{rec}$ adiante, com a vazão do caso imposta, até ele não mudar
mais. O valor inicial é $5\,D$. **Nenhuma fonte publicada fixa esse número**: é uma escolha deste programa, à vista e editável.

A areia: seja $w$ a diferença entre a velocidade do escoamento e a da partícula, e $Re_p = \rho_m w\,d_p/\mu_m$. Com o arrasto de
Schiller e Naumann [4] até $Re_p = 1000$,

$$\frac{dw}{dt} = -\frac{w}{\tau}\big(1 + 0.15\,Re_p^{\,0.687}\big),\qquad \tau = \frac{\rho_p\,d_p^2}{18\,\mu_m}. \tag{23.7}$$

O tempo $t$ em que $w$ cai do valor inicial $w_0$ a $w_0\,e^{-N}$ tem forma fechada. Com $m = 0.687$ e $B = 0.15\,Re_{p,0}^{\,m}$,

$$t = \tau\left[N + \frac{1}{m}\ln\frac{1 + B\,e^{-Nm}}{1 + B}\right]. \tag{23.8}$$

Acima de $Re_p = 1000$ o coeficiente de arrasto é 0.44, constante, e

$$\frac{dw}{dt} = -k\,w^2,\qquad k = \frac{3}{4}\,\frac{\rho_m}{\rho_p}\,\frac{0.44}{d_p},\qquad
t = \frac{1}{k}\left(\frac{1}{w_{final}} - \frac{1}{w_0}\right), \tag{23.9}$$

até $Re_p = 1000$, onde a Eq. (23.8) continua com o que falta de $N$. O pior caso é a partícula solta parada, $w_0 = U_p$:

$$L_p = U_p\,t,\qquad L_{montante} = \max(L_{rec},\ L_p). \tag{23.10}$$

$L_p$ é um teto: a partícula, mais lenta que o escoamento o tempo todo, anda menos que isso. O $N$ inicial é 5 ($e^{-5} =
0.67\,\%$). O programa tem um fluido só, a mistura, na conta da erosão e aqui.

**A jusante**, o mínimo são $10\,D$ depois do último componente. É a ordem da distância que o perfil depois de uma curva de 90° leva
para voltar a ser simétrico (os $10\,D$ medidos por Sudo e outros, citados em [6]). É um ponto de partida: quem decide é a
conferência de que não há refluxo na saída, depois da simulação.

**Só para comparar**, o comprimento de entrada de um escoamento turbulento sem reciclagem, de Bhatti e Shah [5]:

$$L_h = 1.359\,D\,Re_D^{1/4}. \tag{23.11}$$

Ele não decide o corte: mede se um componente deixado de fora está perto demais da entrada. Abaixo de $Re_D = 4000$ ele não vale, e
o aviso `aviso.cfd.re_baixo` diz isso. Um comprimento que o usuário dá vale como foi dado; menor que o mínimo, com aviso.

### 23.4 Corte

Código: `core/cfd/recorte.py`.

O corte começa $L_{montante}$ antes do alvo, acaba $L_{jusante}$ depois dele e se alonga até valer tudo isto; ele nunca se
encurta:

1. nenhum componente fica cortado no meio;
2. entre a entrada e o primeiro componente há pelo menos $L_{rec}$ de tubo reto: um componente entre a entrada e o plano que ela copia
   entraria na cópia;
3. entre o fim do último componente e a saída há pelo menos $L_{jusante}$.

Alongar pode trazer mais um componente para dentro, e a conferência recomeça com ele. Onde a linha acaba antes, o corte segue com tubo
reto do mesmo diâmetro, na direção da ponta, com aviso. O riser é curvo o tempo todo: a entrada ganha $L_{rec}$ de tubo reto tangente a
ele, e o comprimento a montante pedido continua inteiro na curva real. O componente a montante mais perto que ficou de fora sai com a
distância dele à entrada; a menos de $L_h$, vai com o aviso `aviso.cfd.fora_perto`, que diz o comprimento que o traz para dentro.

**O que a análise de erosão não tem** é uma entrada da preparação: o comprimento da perna cega do tê, contado da boca do ramal,
$1\,D$ no início; e, do cordão da solda, a altura ou o ângulo que a conta da base não usa (ver 24.4). As medidas da sonda ainda
não se pedem.

## 24 Malha do CFD

Referência: DNV-RP-O501, Apêndice C, C.6 e C.10; D-2026-12-22-4 (a confirmar pelo dono).

A malha é estruturada, só de hexaedros: uma mesma seção, levada pela linha de centro exata de 23.2 em estações. O programa calcula o
lugar de cada ponto. O gerador de blocos do solver só monta as células, a partir de um desenho de referência com as mesmas ligações e
arestas retas; depois o programa põe cada ponto no lugar dele. Assim a parede fica na superfície exata (o cilindro, o toro, o cone,
o arco do cordão), o que as arestas em arco do gerador não dão no meio de uma face curva nos dois sentidos. Código:
`core/cfd/projeto_malha.py`, que chama os outros módulos de `core/cfd/`.

A sonda não tem malha: a análise não tem as medidas dela, e tirá-la do corte seria simular outra geometria. Os valores iniciais
das entradas não são valores da norma, que pede o estudo com malhas diferentes (DNV-RP-O501, C.6): todos se editam.

### 24.1 Altura da primeira célula

Código: `core/cfd/camada_limite.py`.

O $y^+$ pedido é o do centro da primeira célula, a meia altura $h_1$ dela, com o atrito do escoamento desenvolvido num tubo liso:

$$y^+ = \frac{h_1}{2}\,\frac{\rho_m\,u_\tau}{\mu_m},\qquad u_\tau = U\sqrt{\lambda/8}, \tag{24.1}$$

com $U$ a velocidade no diâmetro mais estreito da região do alvo, o meio de um cordão de solda incluído. A mesma altura vale na
malha toda. O fator de atrito $\lambda$, o de Darcy, é o de McKeon, Zagarola e Smits [7] para
$10\cdot10^3 \le Re \le 30\cdot10^6$, resolvido por iteração,

$$\frac{1}{\sqrt\lambda} = 1.920\,\log_{10}\!\big(Re\sqrt\lambda\big) - 0.475 - \frac{7.04}{\big(Re\sqrt\lambda\big)^{0.55}}, \tag{24.2}$$

e o de Blasius [8] para $4000 \le Re < 10\cdot10^3$:

$$\lambda = 0.3164\,Re^{-1/4}. \tag{24.3}$$

Abaixo de $Re = 4000$ o $y^+$ não diz a altura, e ela tem de ser informada. É uma estimativa: numa curva o atrito varia em volta do
tubo, e o $y^+$ de verdade só sai da simulação.

**A faixa do $y^+$.** A lei de parede supõe o centro da célula na região logarítmica: $y^+ \ge 30$ (Pope [9], capítulo 7) e
$y^+ \le 0.12\,R^+$, com $R^+ = \rho_m u_\tau D/(2\mu_m)$ [7]. Fora dela, sai um aviso. O valor inicial é 50.

**O grão.** Uma primeira célula da mesma ordem de grandeza do grão dá resultado não físico (DNV-RP-O501, C.6). A norma não diz
quanto é «a mesma ordem»: aqui é a razão entre os dois menor que 10, para cima ou para baixo. O aviso diz os $y^+$ que tiram a célula
dessa faixa, quando a região logarítmica os comporta.

### 24.2 Seção

Código: `core/cfd/secao_malha.py`, `varredura.py`.

A seção é a malha em «O»: da parede para o eixo, as camadas, a transição e o núcleo. Todas têm o mesmo número de faces em volta,

$$n_{volta} = 8\left\lceil\frac{\pi}{8\,t_{alvo}}\right\rceil, \tag{24.4}$$

com $t_{alvo}$ o tamanho pedido na parede do alvo, em diâmetros. O valor inicial, 0.033, põe três faces no disco de $0.1\,D$ em que se
tira a média da erosão no ponto quente (DNV-RP-O501, C.10).

- **As camadas** são anéis paralelos à parede, e as linhas da malha são perpendiculares a ela. A célula $k$ tem a altura $h_1 g^{k-1}$,
  com $g$ a razão de crescimento. Sem número pedido, elas param quando a célula chega ao tamanho das do núcleo, ou à espessura máxima:
  metade do menor raio, e o que cabe nos cantos da parede (ver 24.4) e num tê (ver 24.5).
- **O núcleo** é um quadrado de lados em arco, com $n_{volta}/4$ células de cada lado. O canto dele fica a 0.6 do raio de dentro das
  camadas, e cada lado é um arco de 30°: os três blocos que se encontram no canto fazem 120° entre si.
- **A transição** leva o último anel ao núcleo, com as células que faltam para a altura não crescer mais que $g$ de uma à outra.

A seção é simétrica em relação a dois diâmetros e às duas diagonais. Ela é orientada pelo plano da curva do alvo ou, com um tê no
corte, pelo do tê: uma malha que não é simétrica pode desviar o escoamento (DNV-RP-O501, C.6). As direções dela andam pela linha sem
girar em volta da tangente (o transporte paralelo), exato em cada peça plana. As curvas que ficam noutro plano dão um aviso, com o
ângulo.

Num duto flexível, a malha é a de um furo liso de diâmetro $D$: as ondas da carcaça não estão nela, com aviso.

### 24.3 Tamanhos ao longo da linha

Código: `core/cfd/estacoes.py`, `projeto_malha.py`.

O alvo, com uma margem dos dois lados, cada componente e o tubo reto têm, cada um, um tamanho de célula $h_i$ numa faixa da linha.
Entre as faixas o tamanho cresce com a distância:

$$h(s) = \min_i\big[h_i + \ln(g)\,d_i(s)\big],\qquad I = \int\frac{ds}{h(s)}, \tag{24.5}$$

com $d_i(s)$ a distância de $s$ à faixa $i$. $I$ conta as células, e as estações ficam a passos iguais dele, no máximo 1. Onde $h$
cresce com a inclinação $\ln g$, um passo $\Delta I$ faz cada célula $g^{\Delta I} \le g$ vezes a anterior. $h$ é linear por partes, e a
integral e a inversa dela são exatas.

Nenhuma célula mede na parede mais que $950\,h_1$: o verificador reprova uma razão de aspecto acima de 1000, e a norma avisa contra
ela (DNV-RP-O501, C.6). Quando o limite encurta o tamanho pedido, sai um aviso. Em volta do tubo o número de faces é um só, e acima do
mesmo limite o aviso manda mudar as entradas.

### 24.4 Parede, cantos e cordão da solda

Código: `core/cfd/parede.py`, `cordao.py`, `malha_tubo.py`.

**O cordão** dá a volta no tubo por dentro. A análise de erosão tem a altura $h$ dele (na conta do lado a jusante) e o ângulo
$\alpha$ (na da face), e nenhum dos dois diz a forma. O perfil é o arco de círculo que sobe da parede com o ângulo $\alpha$ nos
dois pés e tem a altura $h$ no meio. O raio do arco e a largura do cordão ao longo do tubo são

$$\rho_c = \frac{h}{1 - \cos\alpha},\qquad b = 2\rho_c\sin\alpha = \frac{2h}{\tan(\alpha/2)}. \tag{24.6}$$

Ao longo dele vão pelo menos 12 células iguais.

**Num cone e num cordão**, as linhas das camadas seguem a normal da parede, e não a perpendicular ao eixo. Num canto, a linha vai do
canto ao cruzamento das paralelas das duas paredes: entre duas retas que mudam de direção de $\gamma$, à profundidade $e$, ela anda
$e\tan(\gamma/2)$ para cada lado. O desvio se desfaz em 3 vezes ele mesmo ao longo da parede, e as camadas não passam da espessura em
que os desvios de dois cantos seguidos ainda cabem entre eles.

### 24.5 Tê

Código: `core/cfd/esquadria.py`, `pernas.py`, `topologia.py`.

O tronco, o ramal e a perna cega são três tubos da mesma seção, cortados em meia-esquadria pelos três planos em que os cilindros se
encontram. Eles passam todos pelo diâmetro perpendicular ao plano do tê, no cruzamento dos eixos. À distância $x$ desse diâmetro, com
$\delta$ a mudança de direção e $t = \tan(\delta/2)$, o ponto fica no eixo de cada tubo a

$$z_{tronco} = -t\,x,\qquad z_{ramal} = t\,x\ \text{ou}\ x/t,\qquad z_{cega} = x/t, \tag{24.7}$$

do lado do ramal (o ramal tem $t\,x$ a montante e $x/t$ a jusante), e a 0 no tronco e na perna cega do outro lado. Em $x = D/2$ são os
cantos da boca da Eq. (23.3). As estações passam de planas a esse corte numa zona que vai do cruzamento ao canto da boca e mais
$1\,D$, ou menos, se outro componente estiver perto. Nas camadas a linha continua perpendicular à parede e só se inclina junto do
corte.

O fundo da perna cega é um plano, com a primeira célula de altura no máximo $h_1$. A parede do alvo de um tê é a dos três tubos
nessas zonas, com o fundo.

**Os limites**: $45° \le \delta \le 135°$, porque a não ortogonalidade no corte fica perto de $90° - \delta/2$ e, para o outro
lado, de $\delta/2$; e dois tês do mesmo corte com os ramais a um múltiplo de 90° um do outro em volta do tubo, porque a dobra de cada
um tem de ser uma linha da malha. Fora deles não há malha, com o motivo.

### 24.6 Conferência da malha

Código: `core/cfd/qualidade.py`, `referencia.py`, `execucao/gerar_malha.py`.

Antes de aceitar a malha, o programa lê o relatório do verificador do solver e confere:

- o verificador a aprova;
- a não ortogonalidade máxima não passa de 70°, a razão de aspecto não passa de 1000 e a distorção não passa de 4: são os limites do
  próprio verificador, que entre 70° e 90° só conta as faces;
- as células, os pontos, as faces de cada parede e o volume são os que o programa calculou; o volume, com folga relativa de
  $10^{-9}$.

**A razão entre células vizinhas** ao longo do tubo não passa de $g$ onde a parede é lisa. No começo de uma curva, o lado da célula na
parede de dentro passa de uma vez a $1 - D/(2R_c)$ do da linha de centro; num canto da parede, a linha anda para o lado. A razão
no lugar fica então maior que a pedida, e a Tabela 5 dá a maior de cada geometria.

Tabela 5 — A maior razão entre duas células vizinhas ao longo do tubo, com $g = 1.2$ e as entradas iniciais

| geometria (D = 0.0978 m, gás a 29.3 m/s) | maior razão | onde |
|---|---|---|
| tubo reto | 1.20 | nas passagens de tamanho |
| curva de 5 D | 1.20 | nas passagens de tamanho |
| curva de 1.5 D | 1.51 | no começo da curva, por dentro |
| curva de 0.8 D | 2.72 | no começo da curva, por dentro |
| redução a 30° | 1.47 | no canto do cone |
| redução a 60° | 1.81 | no canto do cone |
| cordão de 3 mm a 60° | 1.67 | no pé do cordão |
| tê de 90°, perna cega de 1 D | 1.20 | nas passagens de tamanho |
| tê de 45°, perna cega de 1 D | 1.20 | nas passagens de tamanho |
| tê de 90°, perna cega de 0.2 D | 2.18 | na perna cega |

**A memória** que a tela mostra é uma estimativa: 1 kB (1000 bytes) por célula para gerar a malha e 2 kB para simular o escoamento. As
medidas, com malhas de 0.23, 0.56 e 2.12 milhões de células, foram de 862 a 975 bytes e de 1565 a 1942 bytes. O programa não limita o tamanho da
malha pelo computador; só recusa a malha que passa dos índices de 32 bits, quando o solver instalado é o de 32 bits.

### 24.7 Malha no disco

Código: `execucao/pastas.py`, `estado.py`, `ambiente.py`, `processo.py`, `core/cfd/caso_disco.py`.

A pasta de um caso tem os dicionários do solver, a malha, o que cada utilitário escreveu e o `caso.json`, o registro do programa: a
versão do solver, a qualidade medida e a impressão digital da malha (SHA-256 de tudo o que decide o lugar dos pontos). É a impressão
que diz se a malha no disco é a das entradas de agora. O projeto guarda só o caminho da pasta, relativo ao arquivo dele quando ela está
debaixo da mesma pasta.

A malha nova se faz numa pasta ao lado e só toma o lugar da anterior depois de conferida. O programa só escreve numa pasta nova, vazia
ou dele, e não apaga uma que tenha arquivos de outra origem. O solver é um processo à parte, sem terminal, com um ambiente montado
pelo programa: nenhuma variável de outra instalação passa.

## Anexo A (informativo) Matriz de rastreio

Cada equação da norma que o programa usa → a função que a calcula → a régua que a refaz à mão com as constantes
literais da norma (tolerância relativa $10^{-12}$): a Tabela A.1 para as equações, a Tabela A.2 para as tabelas, as
figuras e os apêndices da norma e a Tabela A.3 para os métodos que não vêm da norma. A régua
`tests/unit/test_manuais.py` confere que cada equação citada no código está aqui, que cada função existe e que cada
régua existe.

### A.1 Equações

Tabela A.1 — As equações da DNV-RP-O501: a função e a régua

| equação | função | régua |
|---|---|---|
| 3.1 | `core.dnv.resposta.perda_massa_relativa` | `tests/unit/test_dnv_equacoes.py::test_resposta_4_1_a_4_5` |
| 3.2 | `core.dnv.resposta.taxa_perda_massa` | `tests/unit/test_dnv_equacoes.py::test_resposta_4_1_a_4_5` |
| 3.3 | `core.dnv.angulo.f_ductil` | `tests/unit/test_dnv_equacoes.py::test_f_alfa_ductil_e_fragil` |
| 3.4 | `core.dnv.angulo.f_fragil` | `tests/unit/test_dnv_equacoes.py::test_f_alfa_ductil_e_fragil` |
| 4.1 | `core.dnv.resposta.perda_massa_relativa` | `tests/unit/test_dnv_equacoes.py::test_resposta_4_1_a_4_5` |
| 4.2 | `core.dnv.resposta.taxa_perda_massa` | `tests/unit/test_dnv_equacoes.py::test_resposta_4_1_a_4_5` |
| 4.3 | `core.dnv.resposta.perda_espessura_relativa` | `tests/unit/test_dnv_equacoes.py::test_resposta_4_1_a_4_5` |
| 4.4 | `core.dnv.resposta.taxa_perda_espessura` | `tests/unit/test_dnv_equacoes.py::test_resposta_4_1_a_4_5` |
| 4.5 | `core.dnv.resposta.perda_espessura` | `tests/unit/test_dnv_equacoes.py::test_resposta_4_1_a_4_5` |
| 4.6 | `core.dnv.escoamento.superficial.velocidade_mistura` | `tests/unit/test_dnv_equacoes.py::test_mistura_e_superficiais` |
| 4.7 | `core.dnv.escoamento.superficial.v_ls_de_vazao_massica` | `tests/unit/test_dnv_equacoes.py::test_mistura_e_superficiais` |
| 4.8 | `core.dnv.escoamento.superficial.v_gs_de_vazao_massica` | `tests/unit/test_dnv_equacoes.py::test_mistura_e_superficiais` |
| 4.9 | `core.dnv.escoamento.mistura.densidade_mistura` | `tests/unit/test_dnv_equacoes.py::test_mistura_e_superficiais` |
| 4.10 | `core.dnv.escoamento.mistura.viscosidade_mistura` | `tests/unit/test_dnv_equacoes.py::test_mistura_e_superficiais` |
| 4.11 | `core.dnv.escoamento.mistura.viscosidade_cinematica` | `tests/unit/test_dnv_equacoes.py::test_mistura_e_superficiais` |
| 4.12 | `core.dnv.escoamento.black_oil.corte_agua` | `tests/unit/test_dnv_equacoes.py::test_black_oil_4_12_a_4_18` |
| 4.13 | `core.dnv.escoamento.black_oil.razao_gas_oleo` | `tests/unit/test_dnv_equacoes.py::test_black_oil_4_12_a_4_18` |
| 4.14 | `core.dnv.escoamento.black_oil.calcular` | `tests/unit/test_dnv_equacoes.py::test_black_oil_4_12_a_4_18` |
| 4.15 | `core.dnv.escoamento.black_oil.area_tubo` | `tests/unit/test_dnv_equacoes.py::test_black_oil_4_12_a_4_18` |
| 4.16 | `core.dnv.escoamento.black_oil.calcular` | `tests/unit/test_dnv_equacoes.py::test_black_oil_4_12_a_4_18` |
| 4.17 | `core.dnv.escoamento.black_oil.densidade_gas_padrao` | `tests/unit/test_dnv_equacoes.py::test_black_oil_4_12_a_4_18` |
| 4.18 | `core.dnv.escoamento.black_oil.calcular` | `tests/unit/test_dnv_equacoes.py::test_black_oil_4_12_a_4_18` |
| 4.19 | `core.dnv.areia.de_ppmw` | `tests/unit/test_dnv_equacoes.py::test_areia_unidades_4_19_4_20` |
| 4.20 | `core.dnv.areia.de_ppmv` | `tests/unit/test_dnv_equacoes.py::test_areia_unidades_4_19_4_20` |
| 4.21 | `core.dnv.componentes.tubo_reto.calcular` | `tests/unit/test_dnv_componentes.py::test_tubo_reto_4_21_4_22` |
| 4.22 | `core.dnv.componentes.tubo_reto.calcular` | `tests/unit/test_dnv_componentes.py::test_tubo_reto_4_21_4_22` |
| 4.23 | `core.dnv.componentes.solda.face` | `tests/unit/test_dnv_componentes.py::test_solda_face_4_23_a_4_26` |
| 4.24 | `core.dnv.constantes.C_UNIT` | `tests/unit/test_dnv_componentes.py::test_solda_face_4_23_a_4_26` |
| 4.25 | `core.dnv.correcao_c2.c2` | `tests/unit/test_dnv_equacoes.py::test_c2` |
| 4.26 | `core.dnv.componentes.solda.face` | `tests/unit/test_dnv_componentes.py::test_solda_face_4_23_a_4_26` |
| 4.27 | `core.dnv.componentes.solda.jusante` | `tests/unit/test_dnv_componentes.py::test_solda_jusante_4_27` |
| 4.28 | `core.dnv.componentes.curva.angulo_impacto` | `tests/unit/test_dnv_componentes.py::test_curva` |
| 4.29 | `core.dnv.componentes.curva.grupo_a` | `tests/unit/test_dnv_componentes.py::test_curva` |
| 4.30 | `core.dnv.componentes.curva.gama_critico` | `tests/unit/test_dnv_componentes.py::test_curva_gama_c_teto_e_denominador_zero` |
| 4.31 | `core.dnv.componentes.curva.funcao_g` | `tests/unit/test_dnv_componentes.py::test_curva` |
| 4.32 | `core.dnv.componentes.curva.area_impacto` | `tests/unit/test_dnv_componentes.py::test_curva` |
| 4.33 | `core.dnv.constantes.C_UNIT` | `tests/unit/test_dnv_componentes.py::test_curva` |
| 4.34 | `core.dnv.componentes.saidas.mm_por_ton` | `tests/unit/test_dnv_componentes.py::test_curva` |
| 4.35 | `core.dnv.componentes.saidas.mm_por_ano` | `tests/unit/test_dnv_componentes.py::test_curva` |
| 4.36 | `core.dnv.componentes.saidas.mm_acumulado` | `tests/unit/test_dnv_componentes.py::test_curva` |
| 4.37 | `core.dnv.componentes.te_cego.calcular` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.38 | `core.dnv.componentes.te_cego.calcular` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.39 | `core.dnv.componentes.te_cego.reynolds` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.40 | `core.dnv.componentes.te_cego.fatores_modelo` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.41 | `core.dnv.componentes.te_cego.fatores_modelo` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.42 | `core.dnv.componentes.te_cego.fatores_modelo` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.43 | `core.dnv.componentes.te_cego.fatores_modelo` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.44 | `core.dnv.componentes.te_cego.calcular` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.45 | `core.dnv.componentes.te_cego.calcular` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.46 | `core.dnv.constantes.C_UNIT` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.47 | `core.dnv.componentes.saidas.mm_por_ton` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.48 | `core.dnv.componentes.saidas.mm_por_ano` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.49 | `core.dnv.componentes.saidas.mm_acumulado` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.50 | `core.dnv.componentes.reducao.calcular` | `tests/unit/test_dnv_componentes.py::test_reducao` |
| 4.51 | `core.dnv.componentes.reducao.calcular` | `tests/unit/test_dnv_componentes.py::test_reducao` |
| 4.52 | `core.dnv.componentes.reducao.calcular` | `tests/unit/test_dnv_componentes.py::test_reducao` |
| 4.53 | `core.dnv.correcao_c2.c2` | `tests/unit/test_dnv_componentes.py::test_reducao` |
| 4.54 | `core.dnv.constantes.C_UNIT` | `tests/unit/test_dnv_componentes.py::test_reducao` |
| 4.55 | `core.dnv.componentes.saidas.mm_por_ton` | `tests/unit/test_dnv_componentes.py::test_reducao` |
| 4.56 | `core.dnv.componentes.saidas.mm_por_ano` | `tests/unit/test_dnv_componentes.py::test_reducao` |
| 4.57 | `core.dnv.componentes.saidas.mm_acumulado` | `tests/unit/test_dnv_componentes.py::test_reducao` |
| 4.58 | `core.dnv.componentes.sonda.calcular` | `tests/unit/test_dnv_componentes.py::test_sonda_4_58_a_4_63` |
| 4.59 | `core.dnv.correcao_c2.c2` | `tests/unit/test_dnv_componentes.py::test_sonda_4_58_a_4_63` |
| 4.60 | `core.dnv.constantes.C_UNIT` | `tests/unit/test_dnv_componentes.py::test_sonda_4_58_a_4_63` |
| 4.61 | `core.dnv.componentes.saidas.mm_por_ton` | `tests/unit/test_dnv_componentes.py::test_sonda_4_58_a_4_63` |
| 4.62 | `core.dnv.componentes.saidas.mm_por_ano` | `tests/unit/test_dnv_componentes.py::test_sonda_4_58_a_4_63` |
| 4.63 | `core.dnv.componentes.sonda.vazao_areia_medida` | `tests/unit/test_dnv_componentes.py::test_sonda_4_58_a_4_63` |

### A.2 Tabelas, figuras e apêndices da norma

Tabela A.2 — As tabelas, as figuras e os apêndices da DNV-RP-O501 que o programa usa

| referência | onde está no código | régua |
|---|---|---|
| DNV-RP-O501, 2.6.1 | `core.dnv.gestao_areia.calcular` | `tests/unit/test_gestao_areia.py::test_a_areia_que_a_erosao_aceita` |
| DNV-RP-O501, 2.6.2 | `core.dnv.gestao_areia.calcular` | `tests/unit/test_gestao_areia.py::test_a_capacidade_em_volume` |
| Tabela 2-1 | `core.dnv.gestao_areia.TABELA_2_1` | `tests/unit/test_gestao_areia.py::test_a_tabela_das_classes` |
| Tabela 2-2 | `core.dnv.salvaguardas.conferir` | `tests/unit/test_gestao_areia.py::test_as_respostas_do_risco` |
| Tabela 3-2 | `core.dnv.materiais.TABELA_3_2` | `tests/unit/test_dnv_equacoes.py::test_tabelas_3_2_5_1_5_2` |
| Tabela 4-1 | `core.dnv.limites.TABELA_4_1` | `tests/unit/test_dnv_equacoes.py::test_tabela_4_1` |
| Tabela 4-2 | `core.dnv.fator_geometria.fator_geometria` | `tests/unit/test_dnv_equacoes.py::test_fator_geometria_tabela_4_2` |
| Tabela 4-3 | `core.dnv.constantes.BLACK_OIL_PADRAO` | `tests/unit/test_dnv_equacoes.py::test_black_oil_4_12_a_4_18` |
| Tabela 4-4 | `core.dnv.choke_diagnostico.CAUSAS` | `tests/unit/test_choke_diagnostico.py::test_a_matriz_e_a_da_tabela` |
| Tabela 4-5 | `core.dnv.componentes.choke_galeria.calcular` | `tests/unit/test_dnv_componentes.py::test_choke_galeria_tabela_4_5` |
| Tabela 5-1 | `core.dnv.agentes.TABELA_5` | `tests/unit/test_dnv_equacoes.py::test_tabelas_3_2_5_1_5_2` |
| Tabela 5-2 | `core.dnv.agentes.k_efetivo` | `tests/unit/test_dnv_equacoes.py::test_tabelas_3_2_5_1_5_2` |
| Figura 4-8 | `core.dnv.choke_abertura.calcular` | `tests/unit/test_dnv_equacoes.py::test_abertura_choke_figura_4_8` |
| DNV-RP-O501, 4.11 | `core.dnv.componentes.flexivel.calcular` | `tests/unit/test_dnv_componentes.py::test_flexivel_4_11` |
| Apêndice B.10 | `core.dnv.ensaio_material.ajustar` | `tests/unit/test_dnv_equacoes.py::test_ensaio_apendice_b10` |
| Apêndice E | `core.dnv.validacao.pontos` | `tests/unit/test_dnv_validacao.py::test_programa_contra_o_medido` |

### A.3 Métodos que não vêm da norma

Tabela A.3 — Os métodos que não vêm da norma: a função e a régua

| método | função | régua |
|---|---|---|
| raio por três pontos (Menger) | `core.geometria.curvatura.raio_tres_pontos` | `tests/unit/test_riser.py::test_raio_de_tres_pontos_a_mao` |
| soma compensada (Neumaier) | `core.geometria.curvatura.comprimento_acumulado` | `tests/unit/test_riser.py::test_comprimento_acumulado_compensado` |
| catenária estática | `core.geometria.catenaria.resolver` | `tests/unit/test_riser.py::test_catenaria_a_mao` |
| catenária no arco | `core.geometria.catenaria.no_arco` | `tests/unit/test_riser.py::test_catenaria_a_mao` |
| deflexão por atan2 | `core.geometria.rota.deflexao_graus` | `tests/unit/test_rota.py::test_deflexao_e_comprimento_a_mao` |
| projeção isométrica | `core.geometria.isometrico.projetar` | `tests/unit/test_rota.py::test_projecao_isometrica_com_as_constantes_literais` |
| grade da sensibilidade | `core.dnv.sensibilidade.grade` | `tests/unit/test_sensibilidade_vida.py::test_grade_extremos_exatos_e_passo` |
| sensibilidade ao bit | `core.dnv.sensibilidade.variar` | `tests/unit/test_sensibilidade_vida.py::test_cada_ponto_e_a_conta_isolada_ao_bit` |
| vida e perda acumulada | `core.dnv.vida.vida_anos` | `tests/unit/test_sensibilidade_vida.py::test_vida_a_mao` |
| curva F(α) | `core.dnv.sensibilidade.curva_f_alfa` | `tests/unit/test_sensibilidade_vida.py::test_curva_f_alfa_a_mao` |
| degraus do choke | `core.dnv.choke_graficos.degraus` | `tests/unit/test_choke_dominio.py::test_degraus_a_mao` |
| V_c × queda de pressão | `core.dnv.choke_graficos.curva_vc` | `tests/unit/test_choke_dominio.py::test_curva_vc_a_mao` |
| queda nas fronteiras | `core.dnv.choke_graficos.quedas_nas_fronteiras` | `tests/unit/test_choke_dominio.py::test_quedas_nas_fronteiras_a_mao` |
| arco tangente da curva 3D | `core.geometria.cena3d.arco` | `tests/unit/test_geometria_3d.py::test_arco_de_90_graus_a_mao` |
| tubo varrido em meia-esquadria | `core.geometria.malha3d.tubo_varrido` | `tests/unit/test_geometria_3d.py::test_tubo_varrido_mitra_sem_fresta` |
| diâmetro externo do riser | `core.geometria.cena3d.diametro_riser` | `tests/unit/test_geometria_3d.py::test_diametro_riser_a_mao` |
| conferência da pilha | `core.geometria.secao_flexivel.conferir` | `tests/unit/test_secao_flexivel.py::test_cada_regra_de_ordem_invertida` |
| casas decimais da tela | `idiomas.numeros.formatar` | `tests/unit/test_casas_decimais.py::test_formatar_a_mao` |
| fechamento da areia pela sonda | `core.dnv.sonda_inversa.calcular` | `tests/unit/test_sonda_inversa.py::test_o_fechamento_volta_a_perda_medida` |
| escoamento escalado | `core.dnv.escala_escoamento.escalar` | `tests/unit/test_sonda_inversa.py::test_escalar_so_muda_a_velocidade` |
| massa específica da areia seca | `core.dnv.gestao_areia.densidade_seca` | `tests/unit/test_gestao_areia.py::test_a_densidade_seca_pelo_balanco_de_volumes` |
| dispersão e expoentes do ensaio | `core.dnv.ensaio_ajuste.calcular` | `tests/unit/test_ensaio_ajuste.py::test_ajuste_refeito_a_mao` |
| ordem das causas de falha | `core.dnv.choke_diagnostico.calcular` | `tests/unit/test_choke_diagnostico.py::test_a_ordem_pela_quantidade_de_sintomas` |
| material do usuário | `core.dnv.material_alvo.do_caso` | `tests/unit/test_material_usuario.py::test_a_conta_refeita_a_mao_com_um_material_que_a_biblioteca_nao_tem` |
| material do usuário com o ensaio | `core.analises.ensaio_do_material` | `tests/unit/test_material_usuario.py::test_as_analises_de_baixo_usam_o_material_do_ensaio` |
| curva contra a edição de 2007 | `core.dnv.executor.calcular` | `tests/unit/test_edicao_2007.py::test_na_curva_so_a_f_alfa_mudou` |
| base das equações sem K | `core.dnv.base_empirica.avisos` | `tests/unit/test_base_empirica.py::test_um_material_que_nao_e_aco_nao_muda_o_numero_e_o_aviso_o_diz` |
| ordem dos pontos quentes | `core.cfd.alvo.registrar` | `tests/unit/test_cfd_dominio.py::test_o_registro_da_rota_tem_todos_os_componentes_em_ordem` |
| lugar esperado do impacto | `core.cfd.alvo.registrar` | `tests/unit/test_cfd_dominio.py::test_o_lugar_do_impacto_na_curva_e_no_te` |
| maior corda reta no furo | `core.cfd.alvo.corda_reta` | `tests/unit/test_cfd_dominio.py::test_a_maior_corda_reta_no_furo` |
| linha de centro da rota | `core.cfd.tracado.da_rota` | `tests/unit/test_cfd_linha_centro.py::test_a_curva_da_rota_e_o_arco_tangente` |
| boca do tê | `core.cfd.tracado.boca_do_te` | `tests/unit/test_cfd_linha_centro.py::test_a_boca_do_te_em_qualquer_angulo` |
| riser na catenária exata | `core.cfd.tracado.do_riser` | `tests/unit/test_cfd_linha_centro.py::test_o_riser_na_catenaria_exata_nos_dois_sentidos` |
| riser por pontos (biarcos) | `core.cfd.biarcos.pelos_pontos` | `tests/unit/test_cfd_linha_centro.py::test_a_linha_passa_pelos_pontos_sem_quebrar` |
| tempo para a areia alcançar o escoamento | `core.cfd.comprimentos.tempo_relaxacao` | `tests/unit/test_cfd_comprimentos.py::test_o_tempo_de_relaxacao_contra_a_integracao` |
| comprimentos a montante e a jusante | `core.cfd.comprimentos.calcular` | `tests/unit/test_cfd_comprimentos.py::test_o_gas_a_mao` |
| corte sem componente pela metade | `core.cfd.recorte.recortar` | `tests/unit/test_cfd_dominio.py::test_o_corte_nunca_passa_no_meio_de_um_componente` |
| fator de atrito do tubo liso | `core.cfd.camada_limite.fator_atrito` | `tests/unit/test_cfd_camada_limite.py::test_o_fator_de_atrito_do_tubo_liso` |
| altura da primeira célula pelo y⁺ | `core.cfd.camada_limite.primeira_celula` | `tests/unit/test_cfd_camada_limite.py::test_a_altura_que_da_o_y_mais_pedido` |
| seção da malha em «O» | `core.cfd.secao_malha.dimensionar` | `tests/unit/test_cfd_secao.py::test_o_tamanho_nao_salta_da_parede_ao_nucleo` |
| seção levada sem torcer | `core.cfd.varredura.orientar` | `tests/unit/test_cfd_varredura.py::test_o_triedro_e_perpendicular_e_nao_torce` |
| estações ao longo da linha | `core.cfd.estacoes.distribuir` | `tests/unit/test_cfd_estacoes.py::test_as_estacoes_contam_a_integral` |
| cordão da solda em arco | `core.cfd.cordao.Cordao` | `tests/unit/test_cfd_parede.py::test_o_cordao_e_um_arco_de_circulo` |
| camadas paralelas à parede | `core.cfd.parede.juntar` | `tests/unit/test_cfd_parede.py::test_a_borda_das_camadas_fica_a_mesma_distancia_da_parede` |
| meia-esquadria do tê | `core.cfd.esquadria.do_te` | `tests/unit/test_cfd_malha.py::test_o_volume_do_te` |
| malha do domínio | `core.cfd.projeto_malha.dimensionar` | `tests/unit/test_cfd_malha.py::test_a_malha_e_fechada_e_boa` |
| razão entre células vizinhas | `core.cfd.projeto_malha.dimensionar` | `tests/unit/test_cfd_malha.py::test_a_razao_com_as_entradas_iniciais` |
| desenho de referência da malha | `core.cfd.referencia.ordem_dos_pontos` | `tests/unit/test_cfd_referencia.py::test_o_desenho_montado_e_a_malha` |
| conferência da malha | `core.cfd.qualidade.conferir` | `tests/unit/test_cfd_arquivos.py::test_uma_malha_aprovada_por_ele_ainda_passa_pelos_limites` |
| malha gerada com o solver | `execucao.gerar_malha.gerar` | `tests/unit/test_execucao_gerar.py::test_as_malhas_com_o_solver_de_verdade` |

## Bibliografia

[1] Menger, K. (1930). Untersuchungen über allgemeine Metrik. *Mathematische Annalen*, 103, 466–501.

[2] Neumaier, A. (1974). Rundungsfehleranalyse einiger Verfahren zur Summation endlicher Summen. *Zeitschrift für
Angewandte Mathematik und Mechanik*, 54(1), 39–51.

[3] DNV RP O501, *Erosive wear in piping systems*. Det Norske Veritas, revisão 4.2, novembro de 2007. (Edição anterior à
da Seção 2; documento licenciado; não distribuído aqui.)

[4] Schiller, L.; Naumann, A. (1933). Über die grundlegenden Berechnungen bei der Schwerkraftaufbereitung. *Zeitschrift
des Vereines Deutscher Ingenieure*, 77, 318–320.

[5] Bhatti, M. S.; Shah, R. K. (1987). Turbulent and transition flow convective heat transfer in ducts. Em: Kakaç, S.;
Shah, R. K.; Aung, W. (ed.), *Handbook of Single-Phase Convective Heat Transfer*, capítulo 4. Wiley.

[6] Bilde, K. G.; Sørensen, K.; Hærvig, J. (2023). Decay of secondary motion downstream bends in turbulent pipe flows.
*Physics of Fluids*, 35(1), 015102.

[7] McKeon, B. J.; Zagarola, M. V.; Smits, A. J. (2005). A new friction factor relationship for fully developed pipe flow.
*Journal of Fluid Mechanics*, 538, 429–443.

[8] Blasius, H. (1913). Das Aehnlichkeitsgesetz bei Reibungsvorgängen in Flüssigkeiten. *Mitteilungen über Forschungsarbeiten auf
dem Gebiete des Ingenieurwesens*, 131. Springer.

[9] Pope, S. B. (2000). *Turbulent Flows*. Cambridge University Press.
