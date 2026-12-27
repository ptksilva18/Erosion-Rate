# Erosion Rate — Manual técnico

Edição 16 — 2026-12-26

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
- [25 Escoamento do CFD](#25-escoamento-do-cfd)
- [26 Areia e erosão por impacto do CFD](#26-areia-e-erosão-por-impacto-do-cfd)
- [27 Equações do usuário](#27-equações-do-usuário)
- [28 Parede que recua com a erosão](#28-parede-que-recua-com-a-erosão)
- [29 Camadas do duto flexível](#29-camadas-do-duto-flexível)
- [30 Carcaça exata na malha do CFD](#30-carcaça-exata-na-malha-do-cfd)
- [Anexo A (informativo) Matriz de rastreio](#anexo-a-informativo-matriz-de-rastreio)
- [Bibliografia](#bibliografia)

## Prefácio

Este documento é o manual técnico do Erosion Rate, o programa que calcula a taxa de erosão por partículas de areia
em componentes de tubulação segundo a DNV-RP-O501. Ele é mantido no mesmo repositório do código e muda no mesmo
commit de documentação que muda uma conta ou um método. O manual do usuário diz o que a tela mostra; este diz como
cada número é calculado.

Esta 16.ª edição cancela e substitui a 15.ª edição (2026-12-25). A organização é a mesma, no estilo das Diretivas
ISO/IEC, Parte 2 (D-2026-12-20-1). As mudanças em relação à edição anterior são:

- de que lado de um ponto se escreve o texto dele, em 2D e em 3D (Seção 19);
- as cores suaves nas células finas e nas que o plano corta, e a parede e o metal da carcaça na seção (19.5 e 30.2);
- a energia do fluido contra a com que ele entrou (25.6), o maior número de Courant que serve com qualquer fluido (25.7) e as camadas do
  obturador de um choke onde o jato as atravessa (24.9), com a erosão de cada parte medida de novo (26.14).

Nenhuma equação da norma mudou.

O Erosion Rate é um projeto independente; não é afiliado à DNV nem à API, nem endossado por elas.

## Introdução

### 0.1 Equações e desenhos editáveis

- Toda equação está escrita em LaTeX dentro do próprio Markdown: na linha, entre cifrões e crases; sozinha na linha,
  num bloco de código `math`. O GitHub desenha a equação sem mexer no LaTeX; para corrigir ou acrescentar uma,
  edita-se o texto deste arquivo. Nenhuma equação é imagem.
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
  fazem parte delas (por exemplo o 2.5 de $`C_1`$ da curva, o $`8.0\cdot10^{-10}`$ da Eq. 4.21).
- **Os valores tabelados** (as propriedades dos materiais e dos agentes, as faixas de aplicação, os fatores de
  geometria, os padrões do black oil, as aberturas da tabela do choke, as constantes ao lado da Eq. 3.3 e o $`C_1`$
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
preparação do CFD, a malha, o escoamento e a erosão por impacto dele, as equações do usuário, a parede que recua, as camadas do duto flexível e a carcaça exata na malha. A Seção 20 compara o programa com os casos de validação da norma, e a Seção 22 diz o que o programa não
faz.

O manual não descreve o uso da tela (é o manual do usuário). A erosão por CFD (DNV-RP-O501, Apêndice C) está em sete seções: a escolha do
ponto e o corte da geometria (Seção 23), a malha (Seção 24), o escoamento (Seção 25), a areia (Seção 26), as equações do usuário (Seção 27), a parede que recua (Seção 28) e a carcaça de um duto flexível (Seção 30).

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
| $`D`$ | diâmetro interno do tubo (na redução, $`D_1`$ a montante) | m |
| $`d_p`$ | diâmetro médio da partícula (a tela pede µm; a conta usa $`d_p = 10^{-6}\cdot d_{p,\mu m}`$) | m |
| $`\rho_p`$, $`\rho_t`$ | massa específica da partícula e do material do alvo | kg/m³ |
| $`\rho_l`$, $`\rho_g`$, $`\rho_m`$ | massa específica do líquido, do gás e da mistura | kg/m³ |
| $`\mu_l`$, $`\mu_g`$, $`\mu_m`$ | viscosidade dinâmica do líquido, do gás e da mistura | kg/(m·s) |
| $`\nu_m`$ | viscosidade cinemática da mistura | m²/s |
| $`V_{ls}`$, $`V_{gs}`$, $`V_m`$ | velocidades superficiais do líquido e do gás e a da mistura | m/s |
| $`U_p`$ | velocidade característica de impacto da partícula | m/s |
| $`\alpha`$ | ângulo de impacto (a conta usa radianos) | rad |
| $`K`$, $`n`$ | constante de erosão e expoente de velocidade do material | $`(\text{m/s})^{-n}`$, – |
| $`F(\alpha)`$ | função do ângulo de impacto | – |
| $`A_t`$ | área exposta ao impacto | m² |
| $`m_p`$ | vazão mássica de areia | kg/s |
| $`M_p`$ | massa total de areia (a tela pede toneladas; a conta usa kg) | kg |
| $`E_{L,m}`$ | perda de espessura por massa de areia | mm/ton |
| $`E_{L,y}`$ | perda de espessura anual | mm/ano |
| $`E`$ | perda de espessura acumulada | mm |
| $`GF`$ | fator de geometria | – |

O ano da norma tem 365 dias: $`t_{ano} = 3600\cdot24\cdot365 = 31\,536\,000`$ s.

## 4 Política de precisão

1. **O número inteiro do float.** Toda conta é feita em ponto flutuante de dupla precisão (IEEE 754, 53 bits de
   mantissa), com as funções corretamente arredondadas da biblioteca do Python (`math`). Nenhum resultado é
   arredondado no caminho: a tela escolhe as casas só na hora de escrever (ver 19.6), e o arquivo, o Copy e a
   dica guardam o `repr`, a forma mais curta que relê o mesmo float.
2. **Nenhum fator de ajuste.** Nenhum coeficiente é calibrado contra os ensaios; os desvios medidos contra o
   Apêndice E ficam à vista (Seção 20).
3. **O produto definido, não o impresso.** Onde a norma imprime um valor arredondado ao lado de um produto definido,
   usa-se o produto exato: $`C_{unit} = 1000\cdot3600\cdot24\cdot365 = 3.1536\cdot10^{10}`$ e não o
   $`3.15\cdot10^{10}`$ impresso (ver 12.1; D-2026-12-17-2, leitura 4).
4. **Somas e distâncias.** Uma soma longa de comprimentos usa a soma compensada de Neumaier [2] ou `math.fsum`
   (a soma exatamente arredondada); uma distância usa `math.dist`/`math.hypot`, que não estouram nem perdem
   algarismos no quadrado intermediário; um ângulo entre direções usa $`\mathop{\mathrm{atan2}}(\lVert v_1\times
   v_2\rVert,\, v_1\cdot v_2)`$, exato perto de 0° e de 180° (onde $`\arccos`$ perde precisão).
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

O despacho é `core.dnv.executor.calcular`. A ordem é fixa: o escoamento, o material, o agente e o $`K`$ efetivo, a
massa específica da partícula, $`d_p`$ em metros, $`m_p`$, o $`GF`$ e o modelo do componente. A faixa de aplicação confere
o escoamento e o componente, e o resultado reúne as saídas do componente e todos os avisos. Os avisos do escoamento,
do componente, do material e da concentração de areia saem juntos, cada um uma vez (`executor.sem_repeticao`: a mesma chave com
os mesmos parâmetros em `repr` aparece uma só vez, na ordem em que apareceu). Os valores do escoamento e da areia
entram nos intermediários do resultado, com a equação de onde vieram.

## 6 Resposta à erosão

Referência: DNV-RP-O501, 3.2.1 e 4.4.1.

### 6.1 Perda de material

```math
E_{m,m} = K\,U_p^{\,n}\,F(\alpha) \qquad \text{[kg/kg]} \qquad \text{[Eq. 3.1 = Eq. 4.1]} \tag{6.1}
```

```math
E_m = E_{m,m}\,m_p \qquad \text{[kg/s]} \qquad \text{[Eq. 3.2 = Eq. 4.2]} \tag{6.2}
```

```math
E_{L,m} = \frac{E_{m,m}}{\rho_t\,A_t} \qquad \text{[m/kg]} \qquad \text{[Eq. 4.3]} \tag{6.3}
```

```math
E_L = E_{L,m}\,m_p \qquad \text{[m/s]} \qquad \text{[Eq. 4.4]} \tag{6.4}
```

```math
E = E_{L,m}\,M_p \qquad \text{[m]} \qquad \text{[Eq. 4.5]} \tag{6.5}
```

Código: `core/dnv/resposta.py`. $`K > 0`$, $`n > 0`$; $`U_p`$, $`F(\alpha)`$, $`m_p`$ e $`M_p`$ não negativos.

### 6.2 Função do ângulo de impacto

Materiais dúcteis (os aços e os materiais alternativos da Tabela 3-2):

```math
F(\alpha) = A\,\Big[\sin\alpha + B\,\big(\sin\alpha - \sin^2\alpha\big)\Big]^{k}\,\Big[1 - e^{-C\alpha}\Big],
\qquad \alpha\in\Big[0,\tfrac{\pi}{2}\Big] \qquad \text{[Eq. 3.3]} \tag{6.6}
```

com $`A`$, $`B`$, $`C`$ e $`k`$ os valores da tabela ao lado da Eq. 3.3 (no código, `DUCTIL_A`, `DUCTIL_B`, `DUCTIL_C`,
`DUCTIL_K` em `core/dnv/constantes.py`).

Materiais frágeis (as cerâmicas e os carbonetos da Tabela 3-2):

```math
F(\alpha) = \frac{2\alpha}{\pi}, \qquad \alpha\in\Big[0,\tfrac{\pi}{2}\Big] \qquad \text{[Eq. 3.4]} \tag{6.7}
```

A função de cada material é a da coluna de dependência angular da Tabela 3-2 (`core.dnv.angulo.f_material`). Um
$`\alpha`$ fora de $`[0, \pi/2]`$ é recusado. Os graus da tela viram radianos por `math.radians`; o gráfico F(α) usa o
mesmo caminho (ver 18.3).

## 7 Materiais e agentes erosivos

Referência: DNV-RP-O501, Tabelas 3-2, 5-1 e 5-2.

- **O material do alvo** (`core/dnv/materiais.py`, `TABELA_3_2`): para cada linha da Tabela 3-2, $`\rho_t`$, $`K`$, $`n`$
  e a ductilidade. A linha que na norma leva o nome comercial de uma liga de níquel é «liga de níquel» no programa,
  com os mesmos números. O grupo «aço» são as quatro primeiras linhas (`materiais.e_aco`).
- **O material do usuário** (`core/dnv/material_alvo.py`, D-2026-12-21-7): um material que a Tabela 3-2 não tem entra na
  mesma Eq. (6.1) com quatro dados do usuário: $`\rho_t`$, $`K`$, $`n`$ e a função $`F(\alpha)`$, a dúctil (Eq. (6.6)) ou a
  frágil (Eq. (6.7)). O $`K`$ e o $`n`$ são digitados ou os de um ensaio do projeto (Seção 14). Os três números têm de ser
  maiores que zero, e o que falta é recusado com o nome dele: nada é completado. Com os números de uma linha da Tabela
  3-2, a conta é a daquela linha, ao bit. O resultado mostra também o $`n`$ e o $`\rho_t`$ usados. O programa avisa:
  - com todo material do usuário, que o $`K`$ é o do ângulo em que $`F(\alpha) = 1`$ (Seção 14). Num dúctil, $`F(90°) = 0.6`$: um
    $`K`$ medido a 90° dá uma erosão $`40\,\%`$ mais baixa que a certa. Num frágil, $`F(30°) = 1/3`$: um $`K`$ medido a 30° dá um
    terço da certa;
  - com o $`K`$ e o $`n`$ de um ensaio, quando $`U_p`$ está fora das velocidades ensaiadas (com as duas pontas dentro): a
    DNV-RP-O501, B.6, manda escolher as velocidades do ensaio pela aplicação;
  - na face da solda, cujo modelo é de aço, e com o cavaco metálico, que se confira se o material é um aço.
- **As equações sem $`K`$** (`core/dnv/base_empirica.py`, D-2026-12-22-1 e -2): as do tubo reto (Eq. (12.3) e (12.4)) e a da solda
  a jusante (Eq. (12.8)) não têm $`K`$, $`n`$ nem $`\rho_t`$. A DNV-RP-O501 as dá para tubo de aço (4.5 e 4.6) e para a areia de
  quartzo (4.2). Com outro alvo ou outro agente o número é o mesmo, e o programa avisa:
  - com um material dúctil da Tabela 3-2 que não é aço, que o número é o do aço e para que lado ele erra. Com o mesmo
    impacto e a mesma $`F(\alpha)`$, a Eq. (6.1) deixa a perda de espessura de dois materiais na razão dos $`K\,U_p^n/\rho_t`$
    deles. Acima do maior dos quatro aços a erosão esperada é maior que a mostrada; abaixo do menor, é menor; entre os dois,
    é a de um aço. Nos quatro materiais, acima de 1.6 m/s ela é maior: a 15 m/s, a do PRFV/epóxi é 9.75 vezes
    a do aço carbono;
  - com um material frágil, que o número é o do aço, sem o lado: a $`F(\alpha)`$ dele é outra, a razão com a do aço muda com o
    ângulo, e estas equações não dão o ângulo;
  - com o material do usuário, que se confira se ele é um aço; se não é, o programa não diz o lado;
  - com um agente cujo $`K`$ para aço (Tabela 5-2) é outro que o do quartzo, de que lado o número erra num tubo de aço: o
    propante triturado erode mais que o quartzo, e a erosão esperada é maior que a mostrada; a calcita e a barita erodem
    menos.

  A norma não diz como levar o $`K`$ a essas equações. Multiplicar o coeficiente pela razão dos $`K`$ seria um fator de
  ajuste, e o programa não o faz.
- **O agente** (`core/dnv/agentes.py`, `TABELA_5`): a areia de quartzo é a base dos modelos; os outros agentes têm a
  massa específica da Tabela 5-1 e o $`K`$ para alvo de aço da Tabela 5-2. O cavaco metálico não tem massa específica
  na tabela: o usuário a informa (a conta recusa sem ela, `erro.rho_p_obrigatoria`), e o $`K`$ sobre aço é o do quartzo,
  como a DNV-RP-O501, seção 5, admite de forma conservadora.
- **O $`K`$ efetivo** (`agentes.k_efetivo`): com quartzo, o $`K`$ do material (Tabela 3-2); com outro agente, o $`K`$ da Tabela
  5-2, **só com alvo de aço**. A Tabela 5-2 inteira é de aço, o cavaco metálico incluído: um agente que não é quartzo com
  um alvo da Tabela 3-2 que não é aço é recusado, porque a norma não tem dado para isso (D-2026-12-17-2, leitura 11). Com
  o material do usuário, que o programa não sabe se é um aço, o cavaco entra com o $`K`$ do material e com o aviso; os
  outros agentes são recusados, menos nas equações sem $`K`$, que não leem esse material. O expoente $`n`$ e $`\rho_t`$ são
  sempre os do material.
- **A massa específica da partícula**: a que o usuário der; sem ela, a da Tabela 5-1 do agente.

## 8 Fator de geometria

Referência: DNV-RP-O501, 4.3 e Tabela 4-2.

Os modelos supõem um trecho reto a montante de mais de $`10\,D`$. Com menos que isso entre componentes, a previsão é
multiplicada pelo $`GF`$ da Tabela 4-2 (a norma o dá como orientação). O programa (`core.dnv.fator_geometria`) tem
cinco arranjos: isolado, no mesmo plano, fora do plano, desconhecido e informado à mão. Sem informação sobre o
isométrico, a DNV-RP-O501, 4.7, 4.8 e 4.9, manda $`GF = 2`$, e o arranjo «desconhecido» é isso. Para «fora do plano»
a tabela dá uma faixa: o usuário escolhe dentro dela, e o padrão é o extremo conservador (D-2026-12-17-2, leitura 9).
Um $`GF`$ informado à mão tem de ser $`\ge 1`$.

O $`GF`$ entra na curva (Eq. 4.34 a 4.36), no tê cego (4.47 a 4.49), na redução (4.55 a 4.57), na carcaça flexível (pelo
modelo de curva) e na galeria de choke (pelo modelo de curva). O tubo reto (4.21, 4.22), a solda (4.26, 4.27) e a
sonda (4.61, 4.62) não o têm na norma, e o programa não o aplica a eles.

## 9 Escoamento

Referência: DNV-RP-O501, 4.4.2.

### 9.1 Velocidades e mistura

```math
U_p = V_m = V_{ls} + V_{gs} \qquad \text{[Eq. 4.6]} \tag{9.1}
```

```math
V_{ls} = \frac{4\,m_l}{\rho_l\,\pi\,D^2} \qquad \text{[Eq. 4.7]} \qquad\qquad
V_{gs} = \frac{4\,m_g}{\rho_g\,\pi\,D^2} \qquad \text{[Eq. 4.8]} \tag{9.2}
```

```math
\rho_m = \frac{\rho_l\,V_{ls} + \rho_g\,V_{gs}}{V_{ls} + V_{gs}} \qquad \text{[Eq. 4.9]} \qquad\qquad
\mu_m = \frac{\mu_l\,V_{ls} + \mu_g\,V_{gs}}{V_{ls} + V_{gs}} \qquad \text{[Eq. 4.10]} \tag{9.3}
```

```math
\nu_m = \frac{\mu_m}{\rho_m} \qquad \text{[Eq. 4.11]} \tag{9.4}
```

Código: `core/dnv/escoamento/superficial.py`, `mistura.py`, `estado.py`. O programa tem três caminhos de entrada:

- **velocidades superficiais**: $`V_{ls}`$ e $`V_{gs}`$ dadas, com as propriedades de cada fase;
- **vazões mássicas**: $`m_l`$ e $`m_g`$ [kg/s] dadas; $`V_{ls}`$ e $`V_{gs}`$ pela Eq. (9.2);
- **black oil**: ver 9.2.

Em todos: $`U_p = V_m`$ e a vazão real $`Q_m = V_m\,A_{pipe}`$, com $`A_{pipe} = \frac{\pi}{4}D^2`$ (a Eq. 4.16
invertida; é a vazão de que a Eq. 4.20 e a galeria de choke precisam). Uma fase ausente ($`V = 0`$) não entra nas
médias, e a propriedade dela pode faltar; faltando a de uma fase presente, a conta diz qual
(`erro.falta_propriedade`). Com $`V_{ls} + V_{gs} = 0`$ não há mistura e a conta é recusada (`erro.sem_escoamento`).

### 9.2 Modelo black oil

Referência: DNV-RP-O501, Tabela 4-3 e Eq. 4.12 a 4.18.

As constantes da condição padrão ($`P_0`$, $`T_0`$, $`R`$) e os padrões das propriedades ($`\rho_o`$, $`\rho_w`$, $`MW`$, $`Z`$)
são os da Tabela 4-3 (no código: `P0_BARA`, `T0_K`, `R_UNIVERSAL`, `BLACK_OIL_PADRAO` em
`core/dnv/constantes.py`). A temperatura entra em °C na tela e vira kelvin por $`T = T_{°C} + 273.15`$.

```math
WC = \frac{Q_w}{Q_o + Q_w} \qquad \text{[Eq. 4.12]} \qquad\qquad GOR = \frac{Q_g}{Q_o} \qquad \text{[Eq. 4.13]} \tag{9.5}
```

O programa escreve com duas abreviações exatas: a razão água-óleo $`r_w = \frac{WC}{1 - WC} = \frac{Q_w}{Q_o}`$ e o
volume real de gás por Sm³, $`f_g = \frac{P_0\,T\,Z}{P\,T_0}`$:

```math
Q_m = Q_o\,\frac{1 + r_w + GOR\,f_g}{24\cdot3600} \qquad \text{[Eq. 4.14]} \tag{9.6}
```

```math
A_{pipe} = \frac{\pi}{4}D^2 \qquad \text{[Eq. 4.15]} \qquad\qquad V_m = \frac{Q_m}{A_{pipe}} \qquad \text{[Eq. 4.16]} \tag{9.7}
```

```math
\rho_m = \frac{\rho_o + r_w\,\rho_w + GOR\,\dfrac{P_0\,MW\cdot10^5}{R\,T_0}}{1 + r_w + GOR\,f_g} \qquad \text{[Eq. 4.17]} \tag{9.8}
```

```math
\mu_m = \frac{\mu_o + r_w\,\mu_w + GOR\,f_g\,\mu_g}{1 + r_w + GOR\,f_g} \qquad \text{[Eq. 4.18]} \tag{9.9}
```

Código: `core/dnv/escoamento/black_oil.py`. As leituras da norma:

- na Eq. 4.14 a norma imprime $`P_o`$ no termo do gás; nas Eq. 4.17 e 4.18 o mesmo termo leva $`P_0`$, e $`P_o`$ não é
  definido na Tabela 4-3. Usa-se $`P_0`$ (D-2026-12-17-2, leitura 1);
- a Tabela 4-3 imprime a unidade de $`R`$ como «J/kgK»; com $`MW`$ em kg/kmol só J/(kmol·K) fecha a conta, e é a unidade
  usada (leitura 5).

As viscosidades $`\mu_o`$, $`\mu_w`$ e $`\mu_g`$ entram na Eq. 4.18 mas não estão na Tabela 4-3: são entradas obrigatórias,
sem padrão. A formulação é por Sm³ de óleo: exige $`Q_o > 0`$ e $`WC < 1`$ (`erro.black_oil_sem_oleo`).

As velocidades superficiais e as massas específicas de fase não são saídas da norma neste modelo; o programa as
separa dos próprios termos das Eq. 4.14 e 4.17, só para conferir a Tabela 4-1:

```math
V_{ls} = \frac{Q_o\,(1 + r_w)}{86\,400\,A_{pipe}},\qquad V_{gs} = \frac{Q_o\,GOR\,f_g}{86\,400\,A_{pipe}}, \tag{9.10}
```

```math
\rho_l = \frac{\rho_o + r_w\,\rho_w}{1 + r_w},\qquad \rho_g = \frac{P_0\,MW\cdot10^5}{R\,T_0\,f_g},\qquad
\mu_l = \frac{\mu_o + r_w\,\mu_w}{1 + r_w}. \tag{9.11}
```

A régua confere que essas fases, levadas à Eq. (9.3), devolvem o $`\rho_m`$ e o $`\mu_m`$ das Eq. (9.8) e (9.9).

## 10 Areia

### 10.1 Carga de areia

Referência: DNV-RP-O501, 4.4.3.

```math
m_p = m_m\cdot ppmW\cdot10^{-6} \qquad \text{[Eq. 4.19]} \qquad\qquad
m_p = \rho_p\,\frac{m_m}{\rho_m}\,ppmV\cdot10^{-6} \qquad \text{[Eq. 4.20]} \tag{10.1}
```

com $`m_m = \rho_m\,Q_m`$ a vazão mássica total da mistura. A seção também admite g/s e ton/ano:

```math
m_p = \frac{g/s}{1000}, \qquad m_p = \frac{(ton/ano)\cdot1000}{t_{ano}}. \tag{10.2}
```

Código: `core/dnv/areia.py`. O ppmV muda com a pressão e a temperatura (a norma avisa): ele vale na condição em que a
vazão real foi calculada. A concentração que $`m_p`$ representa, $`ppmV = \frac{m_p}{\rho_p\,Q_m}\cdot10^{6}`$ (a Eq. 4.20
invertida, `ppmv_equivalente`), é conferida contra o limite de concentração da Tabela 4-1 em toda conta. A massa
total $`M_p`$, quando dada (em toneladas), dá a perda acumulada $`E`$.

### 10.2 Areia aceitável e gestão de areia

Referência: DNV-RP-O501, 2.4, 2.6, 2.7 e 2.8; D-2026-12-21-3 e D-2026-12-21-6.

A análise «gestão de areia» (`core/dnv/gestao_areia.py`) parte de uma análise de erosão, a base, e dá a areia que a
linha aceita por ano, a **menor** de duas.

**Pela erosão** (DNV-RP-O501, 2.6.1): a taxa que gasta a sobre-espessura de erosão $`e_{adm}`$ [mm] só no fim da vida
restante $`t`$ [ano]. Com a $`E_{L,m}`$ do componente da base,

```math
E_{adm} = \frac{e_{adm}}{t}\ \text{[mm/ano]},\qquad m_{ero} = \frac{E_{adm}}{E_{L,m}}\ \text{[ton/ano]}. \tag{10.3}
```

Com $`E_{L,m} = 0`$ a erosão não limita. A $`e_{adm}`$ e o $`t`$ são os que **restam** hoje: usar a sobre-espessura original com
a vida restante daria areia demais. Uma $`e_{adm}`$ menor que o mínimo da DNV-RP-O501, 2.6.1, para tubulação de aço
(`E_ADM_MINIMA_MM`) dá o aviso `aviso.gestao.e_adm_pequena`. Os outros avisos dependem do componente da base:

- a carcaça do flexível: $`e_{adm}`$ maior que a erosão tolerável dela (DNV-RP-O501, 4.11 d); ver 12.8) dá
  `aviso.gestao.carcaca_acima`; sem a espessura da fita na base, `aviso.gestao.carcaca_sem_fita`;
- a galeria de choke, um item especial da DNV-RP-O501, 2.6.1: o valor é do fabricante (`aviso.gestao.fabricante`);
- a face da solda: a DNV-RP-O501, 4.6, diz que a erosão dela normalmente não limita a linha (`aviso.gestao.solda_face`).

**Pela capacidade de tratar a areia** (DNV-RP-O501, 2.6.2), dada em volume $`V`$ de areia assentada, saturada de água, por
ano: o volume anual, ou o volume aceito entre duas remoções dividido pelo intervalo entre elas. A massa que entra na
$`E_{L,m}`$ é a da areia **seca**. Com $`\varphi`$ a fração sólida do leito, $`\rho_{sat} = \varphi\,\rho_p + (1 - \varphi)\,\rho_a`$,
logo

```math
\rho_{seca} = \varphi\,\rho_p = \rho_p\,\frac{\rho_{sat} - \rho_a}{\rho_p - \rho_a}\ \text{[kg/m³]},\qquad
m_{cap} = \frac{V\,\rho_{seca}}{1000}\ \text{[ton/ano]}, \tag{10.4}
```

com $`\rho_a`$ a massa específica da água e $`\rho_a < \rho_{sat} < \rho_p`$ (senão, recusado). O padrão de $`\rho_{sat}`$ na
tela é o que a DNV-RP-O501, 2.6.2, dá para a areia saturada (`RHO_SATURADA_PADRAO`). A norma não faz esse balanço: usar a
massa saturada no lugar da seca daria uma areia aceitável maior que a que a capacidade permite.

Duas hipóteses: toda a areia da linha assenta no vaso, o que fica do lado seguro; e o $`V`$ é a parte da capacidade que cabe
a **esta** linha. A norma fala da capacidade da instalação, e um vaso pode receber vários poços: o programa conhece uma
linha só, e a tela pede a parte dela.

A areia aceitável e o uso dela pela areia da base, $`m_{base}`$ [ton/ano]:

```math
m_{aceit} = \min(m_{ero},\, m_{cap}),\qquad u = \frac{m_{base}}{m_{aceit}}. \tag{10.5}
```

Sem capacidade informada, só a erosão limita, e o aviso `aviso.gestao.sem_capacidade` o diz; $`u > 1`$ dá o aviso
`aviso.gestao.acima`.

**A classe de serviço erosivo** (DNV-RP-O501, 2.7.1, Tabela 2-1, `TABELA_2_1`) sai da velocidade da mistura no tubo. As
leituras: os intervalos da tabela tocam-se nas pontas, e uma velocidade sobre a fronteira é da classe de **cima**, a mais
severa; acima da última classe o programa o diz, sem extrapolar o potencial; na redução, a velocidade é a de jusante,
$`V_{m,2} = U_p`$ (Eq. 4.52), a maior das duas. A tabela é da tubulação: com a base numa galeria de choke, a classe é a do
tubo, não a da galeria. O potencial relativo é uma ordem de grandeza, dada pela norma para a velocidade média de cada
intervalo; ele só aparece na tela, e nenhuma conta o usa.

**O risco e as salvaguardas** (DNV-RP-O501, 2.7.2, Tabela 2-2, e 2.8; `core/dnv/salvaguardas.py`): o programa **não
calcula** o risco, que depende das consequências e dos critérios da operação. Ele guarda o nível que o usuário dá, sem e
com as salvaguardas marcadas, e confere se as respostas combinam entre si e com a classe de serviço. A medição contínua
da areia é a premissa da areia aceitável (DNV-RP-O501, 2.4): sem ela marcada, e com areia na base, há um aviso.

**O gráfico contra a velocidade**, como o da sonda (ver 12.7), refaz a conta inteira do executor com **todas** as vazões
da base multiplicadas pelo mesmo fator (`core/dnv/escala_escoamento.py`): a mistura fica a mesma ($`\rho_m`$ e $`\mu_m`$ não
mudam, porque o fator cancela nas Eq. 4.9 e 4.10), e $`V_m`$ é proporcional ao fator. O texto abaixo do gráfico diz quantos
pontos estão fora de uma faixa, como na sensibilidade (ver 18.1). Cada ponto confere-se com a areia que ele mostra, a
aceitável aqui e a deduzida na sonda, e não com a da base: a concentração é a dela (D-2026-12-22-2).

## 11 Faixa de aplicação

Referência: DNV-RP-O501, 4.2 e Tabela 4-1.

A Tabela 4-1 limita o diâmetro da partícula, as massas específicas da partícula e do alvo, o diâmetro do tubo, o raio
da curva, as velocidades superficiais, as massas específicas e as viscosidades das fases e a concentração de
partículas. O programa (`core/dnv/limites.py`, `TABELA_4_1`) confere cada parâmetro que a conta usou e, fora da
faixa (fronteiras incluídas na faixa), dá o aviso `aviso.fora_tabela_4_1` com o parâmetro, o valor, a faixa e a
unidade; a conta segue. Uma fase ausente não é conferida. Cada modelo confere os parâmetros que usa (a curva, por
exemplo, confere $`D`$, $`d_p`$, $`\rho_p`$, $`\rho_t`$ e $`R`$); o executor confere em toda conta a concentração e a massa
específica da partícula, esta também onde o modelo não a usa (o tubo reto, a solda e a sonda), e, no tubo reto e na solda
a jusante, o diâmetro da partícula. Um mesmo aviso sai uma vez.

## 12 Componentes

Referência: DNV-RP-O501, 4.5 a 4.12.

### 12.1 Saídas comuns e o $`C_{unit}`$

Quase todos os modelos têm a forma «uma perda de espessura por massa de areia $`X`$ [m/kg] vezes fatores». Com $`X`$ já
com todos os fatores do modelo, as três saídas são (`core/dnv/componentes/saidas.py`):

```math
E_{L,m} = X\cdot10^{6}\ \ \text{[mm/ton]},\qquad E_{L,y} = X\,m_p\,C_{unit}\ \ \text{[mm/ano]},\qquad
E = X\,M_p\cdot10^{3}\ \ \text{[mm]}, \tag{12.1}
```

```math
C_{unit} = 1000\cdot3600\cdot24\cdot365 = 3.1536\cdot10^{10} \qquad \text{[Eq. 4.24, 4.33, 4.46, 4.54, 4.60]} \tag{12.2}
```

(o $`10^6`$ das Eq. 4.34, 4.47, 4.55 e 4.61 converte m/kg em mm/ton; o $`10^3`$ das Eq. 4.36, 4.49 e 4.57 converte m em
mm com $`M_p`$ em kg). A norma imprime $`3.15\cdot10^{10}`$ ao lado do produto; o programa usa o produto exato
(`core.dnv.constantes.C_UNIT`, D-2026-12-17-2, leitura 4). A consequência aceita: os resultados anuais diferem do
produto com $`3.15\cdot10^{10}`$ em $`+0.11\,\%`$.

### 12.2 Tubo reto liso

Referência: DNV-RP-O501, 4.5.

```math
E_{L,m} = 8.0\cdot10^{-10}\,U_p^{2.6}\,D^{-2} \qquad \text{[mm/ton]} \qquad \text{[Eq. 4.21]} \tag{12.3}
```

```math
E_{L,y} = 2.5\cdot10^{-5}\,U_p^{2.6}\,D^{-2}\,m_p \qquad \text{[mm/ano]} \qquad \text{[Eq. 4.22]} \tag{12.4}
```

Código: `core/dnv/componentes/tubo_reto.py`. Escoamento turbulento; a correlação não depende da massa específica, da
viscosidade nem do tamanho da partícula. Foi estabelecida para tubo vertical e vale, conservadoramente, para
horizontal com a areia dispersa. As duas equações vão **como impressas** (D-2026-12-17-2, leitura 10): como
$`8.0\cdot10^{-10}\cdot t_{ano}/1000 = 2.52288\cdot10^{-5}`$, que a norma arredonda para $`2.5\cdot10^{-5}`$, a
$`E_{L,y}`$ da Eq. (12.4) é $`0.9\,\%`$ menor que $`E_{L,m}\times`$ (carga anual); o intermediário `E_Lm_x_carga_anual`
mostra a segunda forma. A perda acumulada não é dada pela DNV-RP-O501, 4.5: é $`E = E_{L,m}\,M_p`$ [mm, com $`M_p`$ em
ton] (a Eq. (6.5)). As duas são de um tubo de aço com areia de quartzo: com outro material ou outro agente o número não
muda, e o programa avisa (Seção 7).

### 12.3 Junta soldada

Referência: DNV-RP-O501, 4.6.

**O lado de face para o escoamento** (o procedimento de 5 passos):

1. $`\alpha`$ = o ângulo entre a solda e o escoamento; desconhecido, $`\alpha = 60°`$ (o valor conservador da norma), com
   o aviso `aviso.solda_angulo_padrao`;
2. $`F(\alpha)`$ pela função do material (Eq. (6.6) ou (6.7));
3. ```math
   A_t = \frac{\pi D^2}{4\sin\alpha} = \frac{A_{pipe}}{\sin\alpha} \qquad \text{[Eq. 4.23]} \tag{12.5}
   ```
   e o $`C_{unit}`$ da Eq. 4.24;
4. ```math
   C_2 = \begin{cases} x, & x < 1\\ 1, & x \ge 1\end{cases}, \qquad x = \frac{10^6\,d_p}{30\,\rho_m^{1/2}}
   \qquad \text{[Eq. 4.25]} \tag{12.6}
   ```
5. ```math
   E_{L,y} = K\,F(\alpha)\,U_p^{\,n}\,\frac{\sin\alpha}{\rho_t\,A_{pipe}}\,C_2\,C_{unit}\,m_p
   \qquad \text{[mm/ano]} \qquad \text{[Eq. 4.26]} \tag{12.7}
   ```

A Eq. 4.26 vem com o $`K`$ e o $`n`$ do aço fixos ao lado dela. O programa usa o $`K`$ efetivo e o $`n`$ do material
escolhido; com um material que não é aço, dá o aviso `aviso.modelo_so_aco` (o modelo foi estabelecido para aço). Com
um aço da Tabela 3-2 e a areia de quartzo, o $`K`$ e o $`n`$ são os da Eq. 4.26 e a conta é a dela ao bit; com outro
agente da Tabela 5-2 sobre aço, entra o $`K`$ desse agente (Seção 7). A norma lembra que a erosão na face arredonda o
cordão e normalmente não limita a integridade.

**O lado a jusante** (a turbulência do desprendimento de vórtices), com $`h`$ a altura do cordão [m]:

```math
E_{L,y} = 3.3\cdot10^{-2}\,\big(7.5\cdot10^{-4} + h\big)\,U_p^{2.6}\,D^{-2}\,m_p \qquad \text{[mm/ano]} \qquad
\text{[Eq. 4.27]} \tag{12.8}
```

A DNV-RP-O501, 4.6, dá só a forma anual. A forma por tonelada sai da mesma equação dividida pela carga anual
($`m_p\,t_{ano}/1000`$ ton/ano), a relação das Eq. 4.3 e 4.4; ela é anotada como derivada. A geometria é a inicial da
solda (a mudança dela ao erodir não é considerada). A equação também é de um tubo de aço com areia de quartzo, com os
mesmos avisos do tubo reto (Seção 7). Código: `core/dnv/componentes/solda.py`.

### 12.4 Curva

Referência: DNV-RP-O501, 4.7.

1. O ângulo característico de impacto, com $`R`$ o raio de curvatura **em número de diâmetros**:
   ```math
   \alpha = \arctan\frac{1}{\sqrt{2R}} \qquad \text{[Eq. 4.28]} \tag{12.9}
   ```
2. Os grupos adimensionais:
   ```math
   A = \frac{\rho_m^2\,\tan\alpha\,U_p\,D}{\rho_p\,\mu_m} = \frac{Re_D\,\tan\alpha}{\beta},\qquad
   \beta = \frac{\rho_p}{\rho_m} \qquad \text{[Eq. 4.29]} \tag{12.10}
   ```
3. O diâmetro crítico relativo da partícula:
   ```math
   \gamma_c = \frac{d_{p,c}}{D} = \begin{cases} \dfrac{1}{\beta\,[1.88\ln A - 6.04]}, & 0 < \gamma_c < 0.1\\[2mm]
   0.1, & \gamma_c > 0.1 \ \text{ou}\ \gamma_c \le 0\end{cases} \qquad \text{[Eq. 4.30]} \tag{12.11}
   ```
   com $`\gamma = d_p/D`$.
   Quando $`1.88\ln A - 6.04 = 0`$ o quociente não existe: é o limite em que $`\gamma_c\to\pm\infty`$, e a própria
   equação manda $`0.1`$ dos dois lados; o programa usa $`0.1`$ (`curva.gama_critico`). Nota: com $`\gamma_c`$
   exatamente $`0.1`$ a equação não diz o ramo; os dois dão $`0.1`$.
4. A correção do tamanho da partícula:
   ```math
   G = \begin{cases} \gamma/\gamma_c, & \gamma < \gamma_c\\ 1, & \gamma \ge \gamma_c\end{cases}
   \qquad \text{[Eq. 4.31]} \tag{12.12}
   ```
   O $`G`$ desconta a areia que acompanha o fluido e bate menos na curva. Num gás leve e devagar o $`A`$ fica pequeno, e a Eq. (12.11) leva $`\gamma_c`$
   a $`0.1`$ quando $`A`$ cai abaixo de 25: o $`G`$ divide a erosão por dezenas, embora o grão atravesse o tubo sem que o gás o desvie. Cinco ensaios
   publicados com ar a 11, 15 e 19 m/s num cotovelo de 76.2 mm mediram de 13 a 65 vezes a erosão desta fórmula; os sete a 23 m/s ou mais, em que
   $`G = 1`$, mediram de 0.8 a 2.1 vezes [30]. O programa segue a norma e avisa quando $`G < 1`$ e o grão, solto a $`U_p`$ no fluido parado, anda mais
   de um diâmetro até parar (`core/dnv/parada_grao.py`, com o arrasto da Eq. (26.3));
5. A área exposta:
   ```math
   A_t = \frac{\pi D^2}{4\sin\alpha} = \frac{A_{pipe}}{\sin\alpha} \qquad \text{[Eq. 4.32]} \tag{12.13}
   ```
6. $`F(\alpha)`$ pela função do material, com o $`\alpha`$ do passo 1;
7. $`C_1 = 2.5`$ (o fator de modelo e geometria: impactos múltiplos, concentração na parte de fora da curva,
   incerteza do modelo);
8. o $`C_{unit}`$ da Eq. 4.33;
9. as perdas:
   ```math
   E_{L,m} = \frac{K\,F(\alpha)\,U_p^{\,n}}{\rho_t\,A_t}\,G\,C_1\,GF\cdot10^{6} \qquad \text{[mm/ton]} \qquad
   \text{[Eq. 4.34]} \tag{12.14}
   ```
   ```math
   E_{L,y} = \frac{K\,F(\alpha)\,U_p^{\,n}}{\rho_t\,A_t}\,G\,C_1\,GF\,m_p\,C_{unit} \qquad \text{[mm/ano]} \qquad
   \text{[Eq. 4.35]} \tag{12.15}
   ```
   ```math
   E = \frac{K\,F(\alpha)\,U_p^{\,n}}{\rho_t\,A_t}\,G\,C_1\,GF\,M_p\cdot10^{3} \qquad \text{[mm]} \qquad
   \text{[Eq. 4.36]} \tag{12.16}
   ```

Código: `core/dnv/componentes/curva.py`. O modelo de curva é também a base da carcaça flexível (ver 12.8) e da
galeria de choke (ver 12.9), que trocam $`C_1`$ e as entradas geométricas; por isso $`C_1`$ é parâmetro no código. O
modelo depende só de $`R`$: a deflexão da curva não entra (o desenho a mostra com 90°, e a rota a mostra sem a usar).

### 12.5 Tê cego

Referência: DNV-RP-O501, 4.8.

1. Os grupos:
   ```math
   \gamma = \frac{d_p}{D}\ \ \text{[Eq. 4.37]},\qquad \beta = \frac{\rho_p}{\rho_m}\ \ \text{[Eq. 4.38]},\qquad
   Re_D = \frac{V_m\,D}{\nu_m}\ \ \text{[Eq. 4.39]} \tag{12.17}
   ```
   Para $`\beta < 40`$:
   ```math
   \gamma_c = \frac{0.14}{\beta}\ \ \text{[Eq. 4.40]},\qquad
   c = \begin{cases} \dfrac{19}{\ln Re_D}, & \gamma < \gamma_c\\ 0, & \gamma \ge \gamma_c\end{cases}\ \ \text{[Eq. 4.41]}, \tag{12.18}
   ```
   ```math
   C_1 = \frac{3}{\beta^{0.3}}\ \ \text{[Eq. 4.42]} \tag{12.19}
   ```
   Para $`\beta \ge 40`$:
   ```math
   b = \Big[\ln\Big(\frac{Re_D}{10\,000} + 1\Big) + 1\Big]^{-0.6} - 1.2,\qquad
   \gamma_c = 0.0035\Big(\frac{\beta}{40}\Big)^{b}, \tag{12.20}
   ```
   ```math
   c = \begin{cases} \dfrac{19}{\ln Re_D}, & \gamma < \gamma_c\\ -0.3\,\big(1 - 1.01^{\,40-\beta}\big), &
   \gamma \ge \gamma_c\end{cases},\qquad C_1 = 1.0 \qquad \text{[Eq. 4.43]} \tag{12.21}
   ```
2. ```math
   G = \Big(\frac{\gamma}{\gamma_c}\Big)^{c} \qquad \text{[Eq. 4.44]} \tag{12.22}
   ```
3. ```math
   A_t = \frac{\pi D^2}{4} \qquad \text{[Eq. 4.45]} \tag{12.23}
   ```
4. o $`C_{unit}`$ da Eq. 4.46;
5. ```math
   E_{L,m} = \frac{K\,U_p^{\,n}}{\rho_t\,A_t}\,G\,C_1\,GF\cdot10^{6}\ \ \text{[Eq. 4.47]}, \tag{12.24}
   ```
   ```math
   E_{L,y} = \frac{K\,U_p^{\,n}}{\rho_t\,A_t}\,G\,C_1\,GF\,m_p\,C_{unit}\ \ \text{[Eq. 4.48]}, \tag{12.25}
   ```
   ```math
   E = \frac{K\,U_p^{\,n}}{\rho_t\,A_t}\,G\,C_1\,GF\,M_p\cdot10^{3}\ \ \text{[Eq. 4.49]},\qquad U_p = V_m. \tag{12.26}
   ```

O tê não tem $`F(\alpha)`$ (o impacto é frontal na parede cega). As leituras (D-2026-12-17-2):

- o ramo que a norma rotula $`b \ge 40`$ é o ramo $`\beta \ge 40`$: o anterior é $`\beta < 40`$ e $`b`$ só é definido
  dentro dele (leitura 3);
- a Eq. 4.48 imprime $`m_p`$ duas vezes; com $`m_p^2`$ a unidade não sai mm/ano e a equação deixaria de ser a 4.47 vezes a
  carga anual, como nas curvas (4.35) e nas reduções (4.56). Usa-se $`m_p`$ uma vez (leitura 2).

$`Re_D \le 1`$ deixa $`19/\ln Re_D`$ sem sentido (o modelo é para escoamento turbulento) e é recusado
(`erro.reynolds_baixo`). Código: `core/dnv/componentes/te_cego.py`.

### 12.6 Redução

Referência: DNV-RP-O501, 4.9.

O ângulo $`\alpha`$ é o da parede cônica com o eixo; o modelo vale para $`\alpha \in [10°, 80°]`$ (fora disso, o aviso
`aviso.reducao_angulo`). $`D_2 \ge D_1`$ é recusado.

1. $`F(\alpha)`$ pela função do material (a norma diz «dúctil» para os aços; um material frágil usa a Eq. 3.4, pela
   coluna da Tabela 3-2);
2. ```math
   A_t = \frac{\pi}{4\sin\alpha}\,\big(D_1^2 - D_2^2\big) \qquad \text{[Eq. 4.50]} \tag{12.27}
   ```
3. ```math
   A_{ratio} = 1 - \Big(\frac{D_2}{D_1}\Big)^2 \qquad \text{[Eq. 4.51]} \tag{12.28}
   ```
4. ```math
   U_p = V_{m,2} = V_{m,1}\,\Big(\frac{D_1}{D_2}\Big)^2 \qquad \text{[Eq. 4.52]} \tag{12.29}
   ```
5. o $`C_2`$ da Eq. 4.53 (a mesma forma da Eq. 4.25, a Eq. (12.6));
6. o $`C_{unit}`$ da Eq. 4.54;
7. ```math
   E_{L,m} = \frac{K\,F(\alpha)\,U_p^{\,n}}{\rho_t\,A_t}\,A_{ratio}\,C_2\,GF\cdot10^{6}\ \ \text{[Eq. 4.55]}, \tag{12.30}
   ```
   ```math
   E_{L,y} = \frac{K\,F(\alpha)\,U_p^{\,n}}{\rho_t\,A_t}\,A_{ratio}\,C_2\,GF\,m_p\,C_{unit}\ \ \text{[Eq. 4.56]}, \tag{12.31}
   ```
   ```math
   E = \frac{K\,F(\alpha)\,U_p^{\,n}}{\rho_t\,A_t}\,A_{ratio}\,C_2\,GF\,M_p\cdot10^{3}\ \ \text{[Eq. 4.57]}. \tag{12.32}
   ```

$`\rho_m`$ e o $`GF`$ são os da linha de montante (o caso). Código: `core/dnv/componentes/reducao.py`.

### 12.7 Sonda intrusiva

Referência: DNV-RP-O501, 4.10.

O modelo vale para o ângulo da superfície da sonda entre 10° e 90° (típico $`45° \pm 15°`$; abaixo de 10°, o aviso
`aviso.sonda_angulo`) e supõe a areia distribuída por igual na seção do tubo.

1. ```math
   A_t = \frac{\pi}{4}D^2\,\frac{1}{\sin\alpha} \qquad \text{[Eq. 4.58]} \tag{12.33}
   ```
2. $`F(\alpha)`$ pela curva do material ou, conservadoramente, $`F(\alpha) = 1`$ (a norma dá as duas; a caixa
   «F(α) = 1» da tela escolhe a segunda);
3. o $`C_2`$ da Eq. 4.59;
4. o $`C_{unit}`$ da Eq. 4.60;
5. ```math
   E_{L,m} = \frac{K\,U_p^{\,n}\,F(\alpha)}{A_t\,\rho_t}\,C_2\cdot10^{6}\ \ \text{[Eq. 4.61]}, \tag{12.34}
   ```
   ```math
   E_{L,y} = \frac{K\,U_p^{\,n}\,F(\alpha)}{A_t\,\rho_t}\,C_2\,m_p\,C_{unit}\ \ \text{[Eq. 4.62]}. \tag{12.35}
   ```

**A vazão de areia pela erosão medida na sonda** (a inversa):

```math
m_p = \frac{E_{L,measured}}{E_{L,m}\,C'_{unit}},\qquad C'_{unit} = \frac{3600\cdot24\cdot365}{1000} = 3.1536\cdot10^{4}
\qquad \text{[Eq. 4.63]} \tag{12.36}
```

com $`E_{L,measured}`$ em mm/ano e $`E_{L,m}`$ em mm/ton (o $`3.15\cdot10^4`$ impresso é o produto arredondado,
D-2026-12-17-2, leitura 4). A norma avisa que a inversa não deve ser usada com $`V_m < 5`$ m/s; o programa dá o aviso
`aviso.sonda_inversa_v_baixa`. Código: `core/dnv/componentes/sonda.py` (`vazao_areia_medida`).

A análise «vazão de areia pela sonda» (`core/dnv/sonda_inversa.py`, D-2026-12-21-2) toma de uma análise de erosão da
sonda, a base, tudo menos a areia: dela sai a $`E_{L,m}`$, e a Eq. (12.36) dá $`m_p`$. **O fechamento**: o caso da base com a
$`m_p`$ deduzida volta pelo executor, e a $`E_{L,y}`$ dele tem de ser a perda medida; os avisos mostrados são os dessa conta
(a concentração conferida é a da areia deduzida, não a da base). O gráfico contra a velocidade guarda a perda medida e
refaz a conta com todas as vazões da base escaladas (ver 10.2), de 5 m/s para cima: abaixo, a inversa não se usa.

O lado seguro **troca** na inversa: $`F(\alpha) = 1`$ dá mais erosão por tonelada e, com a mesma perda medida, menos areia.
Com ele marcado na base, a $`m_p`$ sai $`F(\alpha)`$ vezes a da curva do material (0.6 vez num dúctil a 90°), e o aviso
`aviso.sonda_inversa.f_conservador` dá as duas (D-2026-12-21-6). A conta segue com a escolha da base.

### 12.8 Duto flexível com carcaça intertravada

Referência: DNV-RP-O501, 4.11.

A norma não traz modelo novo: manda usar o modelo de curva (ver 12.4, Eq. (12.9) a (12.16)) com estas regras:

a) $`D`$ = o **menor** diâmetro interno da carcaça;

b) $`R`$ = o menor raio de curvatura em operação, considerando o comportamento dinâmico; de forma conservadora, o MBR
   de projeto. Na Eq. 4.28, $`R`$ entra em diâmetros: $`R = \text{MBR}/D`$;

c) um fator mínimo de 2 para a borda de ataque da carcaça, aplicado por cima do modelo de curva;

d) a erosão tolerável da carcaça: 10 % da espessura da fita, salvo outra indicação do fabricante.

```math
E^{\text{flex}} = GF_{\text{carcaça}}\cdot E^{\text{curva}}\big(D_{\min},\,R = \text{MBR}/D_{\min},\,GF\big),\qquad GF_{\text{carcaça}} \ge 2, \tag{12.37}
```

para as três saídas. A leitura (D-2026-12-17-2, leitura 7, confirmada): o fator da carcaça **multiplica** o resultado
do modelo de curva, que já leva o $`GF`$ do arranjo da Tabela 4-2. Com a espessura da fita $`t_{fita}`$ [mm] e a fração
tolerável $`f`$ (padrão 0.10):

```math
e_{tol} = f\,t_{fita}\ \text{[mm]},\qquad t_{vida} = \frac{e_{tol}}{E_{L,y}}\ \text{[ano]}\ \ (E_{L,y} > 0). \tag{12.38}
```

O modelo de curva vale para flexíveis até $`R = 50\,D`$; acima disso, o aviso `aviso.flexivel_r_maximo` (a conta
segue). Código: `core/dnv/componentes/flexivel.py`.

### 12.9 Galeria de choke

Referência: DNV-RP-O501, 4.12.5 e Tabela 4-5.

O modelo de curva (ver 12.4) com as entradas da Tabela 4-5: $`R`$ = o raio da galeria [m], $`D`$ = a folga entre a
gaiola e o corpo [m], $`H`$ = a altura efetiva da galeria [m], e

```math
A_g = 2\,H\,D,\qquad U_p = \frac{3}{4}\,\frac{Q_m}{A_g}, \tag{12.39}
```

com $`Q_m`$ a vazão real [m³/s] e o $`C_1`$ da Tabela 4-5 (no código, `C1_GALERIA` em
`core/dnv/componentes/choke_galeria.py`) no lugar do da curva. A leitura (D-2026-12-17-2, leitura 6): a Tabela 4-5 dá
$`R`$ em metros e a Eq. 4.28 pede $`R`$ em diâmetros; converte-se $`R/D`$ com $`D`$ = a folga. Os outros parâmetros do modelo
de curva ($`A_t`$ pela Eq. 4.32 com $`D`$ = a folga, $`\gamma = d_p/D`$, o $`GF`$) seguem a DNV-RP-O501, 4.7. A norma valida
o modelo contra CFD e poucos ensaios em escala real e diz que ele não é mais preciso que um fator $`\pm3`$: o resultado
leva sempre o aviso `aviso.choke_incerteza`.

## 13 Choke: abertura mínima e diagnóstico de falha

### 13.1 Abertura mínima recomendada

Referência: DNV-RP-O501, 4.12.3 e Figura 4-8.

A velocidade de estrangulamento:

```math
V_c = \left(\frac{4\,(P_1 - P_2)}{\rho_{1,m} + \rho_{2,m}}\right)^{1/2}\ \text{[m/s]},\qquad P\ \text{em Pa}
\ (P_{Pa} = 10^5\,P_{bara}). \tag{13.1}
```

A abertura mínima recomendada (% do $`C_v`$ máximo da gaiola) sai da tabela da Figura 4-8 (`TABELA_4_8` em
`core/dnv/choke_abertura.py`), pela linha da carga de areia [g/s] e pela coluna da $`V_c`$. A carga em outra unidade é
convertida exatamente para g/s, a unidade em que a tabela é lida: $`\text{kg/s}\times1000`$ ou
$`\text{ton/ano}\times10^6/t_{ano}`$ (assim, 0.1 g/s $`= 3.1536`$ ton/ano). A coluna em ton/ano que a figura imprime ao
lado é um equivalente arredondado e não é usada.

A leitura das fronteiras (D-2026-12-17-2, leitura 8): cada faixa fecha embaixo e abre em cima, o que dá a abertura
**maior** sobre a fronteira; a última coluna de velocidade fecha no seu limite de cima, e uma $`V_c`$ acima dele é
recusada com o aviso `aviso.choke_vc_fora` (sem extrapolar). $`P_1 < P_2`$ é recusado. A norma diz que a tabela é um
exemplo a ajustar às recomendações do fabricante do choke: o resultado leva sempre o aviso `aviso.choke_exemplo`.

**Os gráficos do choke** (`core/dnv/choke_graficos.py`, D-2026-12-19-9), sem tabela nova:

- **abertura mínima × $`V_c`$**: os degraus da linha da carga do caso; o valor de cada degrau é o que a função da conta
  devolve no início da faixa (o ponto fechado);
- **$`V_c`$ × queda de pressão**: a Eq. (13.1) com $`\rho_{1,m}`$, $`\rho_{2,m}`$ e $`P_1`$ do caso fixos, em
  $`N = 201`$ pontos igualmente espaçados $`\Delta P_i = P_1\,i/(N - 1)`$, de $`\Delta P = 0`$ a $`\Delta P = P_1`$; e as
  quedas em que $`V_c`$ alcança cada fronteira de coluna, pela inversa exata
  ```math
  P_1 - P_2 = \frac{V_c^2\,(\rho_{1,m} + \rho_{2,m})}{4}. \tag{13.2}
  ```
  Numa linha real $`\rho_{2,m}`$ muda com $`P_2`$: a curva é a equação com os números do caso, não um modelo do escoamento.

### 13.2 Diagnóstico de falha

Referência: DNV-RP-O501, 4.12.4 e Tabela 4-4; D-2026-12-21-4.

A Tabela 4-4 é uma matriz de modos de falha e de sintomas, com uma marca certa ou entre parênteses, e as origens típicas
de cada modo. O programa (`core/dnv/choke_diagnostico.py`) guarda só a matriz, em chaves; os textos da tela são do
programa.

Com o conjunto $`S`$ dos sintomas marcados e o conjunto $`C_j`$ dos que a causa $`j`$ dá, a causa aparece quando
$`S \cap C_j \neq \varnothing`$. A ordem: o maior número de sintomas explicados, $`\lvert S \cap C_j\rvert`$; no empate, o
maior número de marcas certas entre eles; no empate, a ordem da tabela. Para cada causa o programa diz também o que ela
não explica, $`S \setminus C_j`$, e o que ainda se pode conferir, $`C_j \setminus S`$. A norma não dá frequências: a ordem
**não é** uma probabilidade, e o programa não inventa nenhuma. Uma célula que a tabela da norma deixa vazia nas origens
aparece como não dada. Uma origem pode vir também do título do modo de falha: a limpeza malfeita do poço, no objeto preso
(D-2026-12-21-6).

## 14 Parâmetros de erosão por ensaio

Referência: DNV-RP-O501, Apêndice B.10.

Com $`N`$ velocidades de ensaio $`u_{p,i}`$ (em ordem) e a perda medida a $`F(\alpha) = 1`$, $`E_{90}(u_{p,i})`$ [kg/kg]:

```math
n = \frac{1}{N - 1}\sum_{i=1}^{N-1}\frac{\ln\big[E_{90}(u_{p,i+1})/E_{90}(u_{p,i})\big]}{\ln\big[u_{p,i+1}/u_{p,i}\big]},
\qquad K = \frac{1}{N}\sum_{i=1}^{N}\frac{E(u_{p,i})}{u_{p,i}^{\,n}}. \tag{14.1}
```

Exige $`N \ge 2`$, velocidades distintas e perdas positivas. Código: `core/dnv/ensaio_material.py` (`ajustar`).

A norma escreve o $`n`$ com a perda a 90°, $`E_{90}`$, e o $`K`$ com a perda $`E`$ a $`F(\alpha) = 1`$. O programa recebe **uma**
perda por velocidade e usa a mesma nas duas somas (D-2026-12-21-6). As duas são uma só num frágil, em que
$`F(90°) = 1`$. Num dúctil, $`F(\alpha) = 1`$ perto de 35°, e $`F(90°) = 0.6`$: se a perda digitada for a de 90°, o $`n`$ não muda,
porque o fator é o mesmo em todas as velocidades e sai da razão, mas o $`K`$ sai 0.6 vez o certo, do lado **inseguro**. O
ângulo não é uma entrada: a tela pede a perda medida a $`F(\alpha) = 1`$ e diz o que acontece a 90°.

A análise «ensaio de material» (`core/dnv/ensaio_ajuste.py`, D-2026-12-21-2) põe as velocidades digitadas em ordem
crescente, porque o $`n`$ é a média das inclinações entre velocidades **vizinhas**, e dá, além de $`K`$ e $`n`$:

- em cada velocidade, a perda ajustada $`K\,u_{p,i}^{\,n}`$ e a razão medida / ajustada, a dispersão do ensaio em volta da
  lei de potência (a norma não dá um critério de aceitação, e o programa não inventa um);
- o expoente local entre cada par de velocidades vizinhas, os termos da soma da Eq. (14.1);
- a razão medida / $`K_{ref}\,u_{p,i}^{\,n_{ref}}`$, com um material da biblioteca (Tabela 3-2) escolhido só para comparar.

Há aviso com menos de três velocidades (a DNV-RP-O501, B.6, pede no mínimo três), com $`n \le 0`$ e com uma perda acima de
1 kg/kg. A biblioteca continua a da Tabela 3-2. O $`K`$ e o $`n`$ ajustados entram na conta de erosão que os pede: a do
material do usuário (Seção 7) ligado a este ensaio, que leva também os avisos do ensaio.

## 15 Rota

Referência: D-2026-12-18-6 (confirmada).

A rota é uma análise que depende de **uma** análise de erosão (a base). Nenhuma física nova: cada componente da rota é
o executor da Seção 5 com o caso da base e um campo trocado — o componente e, na curva, o $`R`$ do nó
(`core/dnv/rota.py`).

**A geometria** (`core/geometria/rota.py`): os nós $`P_i = (x, y, z)`$ [m], $`x`$ para o leste, $`y`$ para o norte, $`z`$
para cima; o escoamento vai do primeiro nó ao último.

- O comprimento verdadeiro de um trecho é a distância euclidiana em 3D, $`L = \lVert P_{i+1} - P_i\rVert`$
  (`math.dist`); o comprimento total usa `math.fsum`.
- A deflexão num nó interno, com $`v_1 = P_i - P_{i-1}`$ e $`v_2 = P_{i+1} - P_i`$:
  ```math
  \delta = \mathop{\mathrm{atan2}}\big(\lVert v_1\times v_2\rVert,\; v_1\cdot v_2\big)\ \ [°],\qquad 0° \le \delta \le 180°. \tag{15.1}
  ```
  A conferência «a direção muda» é $`\delta > 0`$ **exato** (leitura 4).
- Entre dois nós, um tubo reto; curva e tê cego só num nó interno onde a direção muda; solda e sonda só onde ela
  não muda; redução só no último nó; uma mudança de direção sem curva nem tê é recusada (leitura 2).
- Os itens da rota, na ordem do escoamento: o componente do nó 1 (se houver), o trecho 1–2, o componente do nó 2, …
  O item de **maior** $`E_{L,y}`$ é o que governa (o primeiro, no empate).

**Os limites que a conta não esconde**: o modelo de curva usa só $`R`$ — a deflexão é mostrada e não entra (leitura 3);
a linha usa **um** estado de escoamento, o da base, sem hidráulica ao longo dela (leitura 1); o componente da própria
base não entra; a carcaça flexível e a galeria de choke não servem de base (o $`D`$ delas não é o diâmetro interno do
tubo).

## 16 Riser flexível

Referência: D-2026-12-19-1 (confirmada).

O riser é uma análise que depende de **uma** análise de erosão de duto flexível (a base). A conta é a de 12.8
(`core/dnv/riser.py`).

### 16.1 Raio por três pontos

Para o perfil por pontos, o raio em cada ponto interno é o do círculo pelos três pontos vizinhos (a curvatura de
Menger [1]). Com $`v_1 = P_i - P_{i-1}`$ e $`v_2 = P_{i+1} - P_i`$:

```math
R_i = \frac{\lVert v_1\rVert\,\lVert v_2\rVert\,\lVert v_1 + v_2\rVert}{2\,\lVert v_1\times v_2\rVert} \tag{16.1}
```

— o raio do círculo circunscrito ao triângulo, $`R = abc/(4\,\text{Área})`$, com $`\text{Área} = \lVert v_1\times
v_2\rVert/2`$. Para pontos sobre um círculo, $`R`$ sai igual ao raio dele, com qualquer espaçamento: não há suavização
nem parâmetro. O produto vetorial usa as diferenças dos pontos vizinhos (a forma que perde menos algarismos perto do
reto). Três pontos alinhados (o produto vetorial zero **exato**) dão $`R = \infty`$; as duas pontas não têm raio; dois
pontos seguidos iguais são recusados. Código: `core/geometria/curvatura.py`.

O comprimento ao longo do perfil é a soma das cordas, $`s_k = \sum_{j \le k}\lVert P_j - P_{j-1}\rVert`$, com a soma
compensada de Neumaier [2]: a cada parcela, o erro de arredondamento da adição é guardado e devolvido no fim, para
que o $`s`$ do último de milhares de pontos não acumule o erro de cada parcela. É o comprimento da poligonal, não o do
arco. O desenho do perfil usa a coordenada horizontal desenvolvida $`u`$, a soma das distâncias horizontais com a mesma
compensação.

### 16.2 Catenária estática

O modelo (derivado aqui, não lido de norma): um cabo inextensível, sem rigidez à flexão, com peso submerso $`w`$ por
metro constante, sem corrente e sem movimento do topo. A tração horizontal $`H`$ é a mesma em todo ponto, e o
equilíbrio de um trecho $`ds`$ dá

```math
H\,\frac{d^2z}{dx^2} = w\,\frac{ds}{dx} = w\,\sqrt{1 + \Big(\frac{dz}{dx}\Big)^2}. \tag{16.2}
```

Com a origem no ponto de toque (TDP: $`x = 0`$, $`z = 0`$, tangente horizontal, fundo plano) e $`a = H/w`$:

```math
z(x) = a\,\big(\cosh(x/a) - 1\big),\qquad s(x) = a\,\sinh(x/a), \tag{16.3}
```

e a curvatura $`\kappa = z''/(1 + z'^2)^{3/2} = 1/\big(a\cosh^2(x/a)\big)`$, então

```math
R = a\cosh^2(x/a) = a + \frac{s^2}{a}. \tag{16.4}
```

O menor raio está no TDP e vale $`a`$. No topo, à altura $`h`$ acima do fundo e com a tangente a $`\theta`$ da **vertical**,
$`dz/dx = \cot\theta = \sinh(X/a)`$, então $`\cosh(X/a) = 1/\sin\theta`$ e

```math
a = \frac{h\,\sin\theta}{1 - \sin\theta},\qquad S = a\cot\theta\ \ \text{(o comprimento suspenso)},\qquad
X = a\,\mathop{\mathrm{asinh}}(\cot\theta). \tag{16.5}
```

O programa calcula em função do arco desde o TDP, sem $`\cosh`$ grande nem cancelamento perto do TDP:

```math
x(s) = a\,\mathop{\mathrm{asinh}}(s/a),\qquad z(s) = \sqrt{a^2 + s^2} - a = \frac{s^2}{\sqrt{a^2 + s^2} + a},\qquad
R(s) = \frac{a^2 + s^2}{a}, \tag{16.6}
```

e $`1 - \sin\theta = 2\sin^2\!\big((90° - \theta)/2\big)`$, a forma sem cancelamento quando $`\theta \to 90°`$. Exige
$`h > 0`$ e $`0° < \theta < 90°`$. Os pontos vão do topo ao TDP a cada $`\Delta s`$ de arco medido do TDP ($`s = k\,\Delta s`$),
mais o topo exato. O modelo **não tem** rigidez à flexão, corrente, movimento da unidade, dinâmica, fundo inclinado
nem o trecho apoiado depois do TDP: é um perfil de referência. Código: `core/geometria/catenaria.py`.

### 16.3 Raio da conta

- **Padrão**: o MBR de projeto da base. A conta é a da base, ao bit, a mesma no riser inteiro; se o perfil tem raio
  menor que o MBR, o aviso `aviso.riser.r_abaixo_mbr` diz onde.
- **Com a caixa «usar o raio local do perfil»**: cada ponto de raio finito é calculado pelo executor com o caso da
  base e o MBR trocado pelo raio do ponto; governa o ponto de **maior** $`E_{L,y}`$ (o primeiro no empate; sem
  $`E_{L,y}`$, a maior $`E_{L,m}`$). Os avisos: o raio local foi escolhido (`aviso.riser.r_do_perfil`), a catenária é
  estática, o menor raio do perfil passa do MBR (menos conservador) e, numa linha só, quantos pontos passam de
  $`50\,D`$ e o maior $`R/D`$ (`aviso.riser.r_acima_50d`). Os pontos sem raio finito não são calculados.
- **O caso que governa** (`ResultadoRiser.caso_governante`, D-2026-12-19-2): o da base ou o do ponto que governa;
  refeito pelo executor, devolve o resultado do riser ao bit. É o caso que a sensibilidade, a vida e o F(α) usam com
  o riser selecionado.

### 16.4 Seção do duto flexível

Referência: D-2026-12-19-6 (confirmada); API RP 17B.

A seção **não entra na conta da erosão**. Os dados de cada camada, com o ângulo dela e os desenhos, estão na Seção 29. Os tipos de camada, as famílias II e III e a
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
- O diâmetro externo desenhado é $`D + 2\sum t_k/1000`$ [m] (as espessuras em mm, somadas com `math.fsum`).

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
componente. Um tipo com base (a rota, o riser, a vazão de areia pela sonda, a gestão de areia e a
preparação do CFD) só
calcula com a base **calculada**; «Recalcular» calcula antes as de cima que faltam. A gestão de areia aceita como base
uma análise de erosão de qualquer componente menos a sonda. Uma análise de erosão só depende de outra num caso: o material
do usuário com o $`K`$ e o $`n`$ de uma análise de ensaio (`ensaio_do_material`). O arquivo guarda a ligação, e não os dois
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

```math
x_i = a + (b - a)\,\frac{i}{N - 1},\qquad i = 0, \dots, N - 1,\qquad x_0 = a,\ x_{N-1} = b\ \text{exatos}, \tag{18.1}
```

com $`a < b`$ e $`2 \le N \le 2001`$. Um ponto que a conta recusa volta com a chave do erro (a lacuna na curva), nunca
inventado nem pulado em silêncio. Um ponto calculado fora de uma faixa (a da Seção 11, a do ângulo da redução ou da sonda,
a do raio da carcaça, ou a das velocidades do ensaio do material) fica na curva, e o texto abaixo do gráfico diz quantos
são (D-2026-12-22-1).

### 18.2 Vida

Com $`m_p`$ constante (`core/dnv/vida.py`), a massa de areia em $`t`$ anos é $`M_p = m_p\,t\,t_{ano}/1000`$ [ton], e a perda
acumulada das Eq. 4.36, 4.49 e 4.57 fica

```math
E(t) = E_{L,y}\,t\ \text{[mm]},\qquad t_{vida} = \frac{e_{adm}}{E_{L,y}}\ \text{[ano]}\ \ (E_{L,y} > 0), \tag{18.2}
```

com $`e_{adm}`$ a sobre-espessura de erosão (dado do projeto). Com $`E_{L,y} = 0`$ a perda não avança e não há vida
finita. A geometria inicial vale o tempo todo (como a norma calcula). No tubo reto entra a $`E_{L,y}`$ da Eq. (12.4), a
mesma da tabela de resultados.

### 18.3 Função F(α)

A curva de 0° a 90° em 181 pontos da mesma grade, com a função do material (Eq. (6.6) ou (6.7)); o $`\alpha`$ do caso
é marcado: na curva, na carcaça e na galeria, o da Eq. (12.9); na solda de face, o do passo 1 de 12.3; na redução e
na sonda, o ângulo dado. O tê cego, o tubo reto e a solda a jusante não usam $`F(\alpha)`$, e a sonda com $`F = 1`$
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
perfil do riser: BUGS.md §27); em PDF, a 96 pontos por polegada; em PNG, a mesma folha do SVG com 2 px por unidade, 2400 px no lado maior; e
a área exportada conta os textos na escala da folha, repetindo a conta até ela não mudar (`VistaModelo.area_exportada`, BUGS.md §25).

De que lado de um ponto fica o texto dele decide-o `core/geometria/lado_livre.py` (BUGS.md §53). Das 16 direções igualmente espaçadas,
escolhe-se a de maior ângulo à linha mais próxima das que saem do ponto (os trechos, as chamadas das cotas, um eixo); num empate, a
primeira a partir da direita, no sentido contrário ao dos ponteiros do relógio. O texto prende-se pelo lado que o faz crescer para longe do
ponto, e o de uma cota nasce do lado de fora dela. Na vista 3D, onde os pontos mudam de lugar na tela, cada texto tem vários
lugares em volta do ponto e fica no primeiro que não cobre um texto já posto; quando todos cobrem, no que cobre menos.

### 19.1 Desenho do componente

Os itens cotados estão em escala, com as mesmas entradas que o executor passa ao modelo (`desenho_componente.py`); os
comprimentos retos são esquemáticos. Na curva, o ponto de impacto na parede externa usa o $`\alpha`$ da Eq. (12.9); a
curva é desenhada com 90° de deflexão, que o modelo não usa.

### 19.2 Isométrico da rota

Código: `core/geometria/isometrico.py`.

```math
x' = (x - y)\cos30°,\qquad y' = z + (x + y)\sin30°,\qquad \cos30° = \frac{\sqrt3}{2},\ \sin30° = \frac12. \tag{19.1}
```

As distâncias no papel não são as verdadeiras: toda cota leva o comprimento verdadeiro do trecho em 3D. Um trecho
paralelo a $`(1, 1, -1)`$ projeta-se num ponto (uma propriedade da projeção). Os textos e as linhas de cota
arrastam-se presos ao seu ponto; o arranjo é guardado fora das entradas (D-2026-12-18-7).

### 19.3 Vista 3D

Código: `core/geometria/cena3d.py`, `malha3d.py`; D-2026-12-19-5.

- **A curva da rota**: o arco de raio $`R\,D`$ tangente aos dois trechos. Com $`w_a`$ e $`w_b`$ as direções unitárias do
  trecho que chega e do que sai, a tangente $`T = R\,D\tan(\delta/2)`$ recua o fim de cada trecho, e
  ```math
  C = (P - T\,w_a) + R\,D\,\hat n,\qquad \mathbf A(\vartheta) = C - R\,D\cos\vartheta\,\hat n + R\,D\sin\vartheta\,w_a,
  \quad \vartheta\in[0, \delta], \tag{19.2}
  ```
  com $`\hat n`$ a parte de $`w_b`$ perpendicular a $`w_a`$, normalizada, em $`\lceil\delta/5°\rceil`$ cordas iguais. Uma
  curva só se desenha assim quando cabe: em cada trecho, $`T`$ de cima $`+`$ $`T`$ de baixo $`\le`$ o comprimento, com todas
  as curvas no seu $`R`$ (a regra é simétrica); senão, canto, e a nota diz os nós. A conta usa $`R`$ como foi dado.
- **O tubo varrido** com raio $`r`$: nas pontas, o anel no plano perpendicular ao trecho, $`P + r\,e_k`$,
  $`e_k = \cos\varphi_k\,u + \sin\varphi_k\,v`$, $`\varphi_k = 2\pi k/n`$, com $`(u, v, w)`$ a base ortonormal destra; num
  ponto interno, o anel no plano bissetor de normal $`b = (w_a + w_b)/\lVert w_a + w_b\rVert`$:
  ```math
  X_k = P + r\,e_k + t_k\,w_a,\qquad t_k = -\frac{r\,(e_k\cdot b)}{w_a\cdot b}. \tag{19.3}
  ```
  A reflexão no plano bissetor leva um cilindro no outro: $`X_k`$ está a $`r`$ do eixo dos dois trechos (a elipse da
  meia-esquadria, de semi-eixos $`r`$ e $`r/\cos(\delta/2)`$), sem fresta nem sobreposição. Acima de 90° de deflexão
  (`LIMITE_MITRA_GRAUS`), a junta redonda: uma esfera de raio $`r`$ no ponto.
- O diâmetro é o verdadeiro, sem exagero: na rota, o $`D`$ da base; no riser, o externo das camadas ou o $`D`$ da base. A
  linha de centro, na mesma cor, tem largura fixa na tela para não sumir numa rota longa.

### 19.4 Choke

Referência: D-2026-12-19-9.

O corte e a vista 3D são um **esquema** de choke de gaiola em ângulo, sem escala e sem cota: a análise não tem as
dimensões do choke. A posição do obturador é ilustrativa e não mostra a abertura.

### 19.5 Cores

Cada peça leva o índice do seu item, o mesmo nos desenhos 2D, no 3D, nas barras e na tabela; a cor vai do azul (a
menor $`E_{L,y}`$ da análise) ao vermelho (a maior).

**Os campos do CFD** (`core/geometria/suave.py`, `faixa.py`, `gui/desenhos/cores_campo.py`; D-2026-12-25-2). O solver dá um valor por célula. Com **uma cor por célula**, cada face desenhada tem a cor do valor da célula dela. Com os
**valores suaves**, um canto que várias células têm em comum leva a média delas com o peso do inverso da área $`A_i`$ de cada uma no desenho,

```math
v_{\text{nó}} = \frac{\sum_i v_i/A_i}{\sum_i 1/A_i}, \tag{19.4}
```

e cada quadrilátero sai em quatro triângulos, dos lados dele ao meio, com o valor da célula no meio e a cor linear em cada triângulo.

- Numa malha de linhas perpendiculares, a Eq. (19.4) é a interpolação linear nas duas direções: um campo que varia a direito sai exato, com células de qualquer tamanho. Com a média simples, o canto entre uma célula fina e uma larga ficaria
  deslocado para a larga.
- O valor calculado continua no meio de cada célula: onde o plano passa entre as células, o maior e o menor do desenho são os da conta, e alisar não baixa um pico.
- Numa célula fina e comprida, o lado que ela tem em comum com a vizinha é muito maior que a distância entre os meios das duas, e a cor que passa de um ao outro pelas pontas dele sai em dentes. Onde os meios estão mais perto um do outro que essas
  pontas, o campo vai direito de um meio ao outro, também numa superfície em 3D, que não sai do lugar (`core/geometria/suave.py`).
- **Onde o plano corta as células**, na seção da carcaça exata e nas duas do corpo de um choke, o centro de uma célula está fora dele. O campo é então o do espaço, com a mesma regra: um nó da malha leva a média de todas as células que se encontram nele, também as
  que o plano não corta, pela Eq. (19.4) com o volume $`V_i`$ no lugar da área $`A_i`$; o centro de cada célula tem o valor calculado; e o valor é linear em cada um dos 24 tetraedros que vão do centro da célula ao meio e aos lados de cada face dela. O desenho é o corte
  desse campo pelo plano (`core/cfd/no_corte.py`). Numa malha de linhas perpendiculares um campo que varia a direito sai exato, e o desenho fica sempre entre o menor e o maior valor das células em volta. O pico de uma célula só está nele quando o
  plano passa pelo centro dela; as tabelas de resultados dão sempre o calculado.
- Na parede a velocidade é zero, a condição do solver ali, e não a média das células.
- Numa superfície em 3D, a luz usa em cada canto a normal média das faces em volta, menos onde duas delas fazem uma quina.

A cor sai do lugar do valor na faixa, $`(v-a)/(b-a)`$ na escala linear e $`\ln(v/a)/\ln(b/a)`$ na logarítmica, com $`a`$ e $`b`$ o menor e o maior valor do desenho ou os que o usuário pediu. Eles são os calculados, menos onde o plano
corta as células e os valores são suaves. Os gráficos e as tabelas de resultados não passam por nada disto.

### 19.6 Números na tela

Código: `idiomas/numeros.py`; D-2026-12-19-4.

Com $`N`$ casas (0 a 10; 3 por padrão): o ponto decimal fixo, `f"{x:.Nf}"` (o arredondamento do Python sobre o valor
binário exato); um valor diferente de zero com $`\lvert x\rvert < 10^{-N}`$ vai em notação científica com $`N`$ casas
na mantissa, `f"{x:.Ne}"`; infinito e NaN como o `repr`; o separador decimal é sempre o ponto. «Todos os dígitos» volta ao
`repr`. Nada disso muda um número do domínio.

**Os números que o usuário digita** (`gui/widgets/caixa_numerica.py`, D-2026-12-21-1): o texto da caixa vira o float mais
próximo do decimal escrito, e a caixa guarda esse float inteiro. Ela o mostra com as casas do campo quando elas o dizem
inteiro (o texto, relido, é o mesmo float) e com o `repr` quando não; por isso o texto da caixa, relido, é sempre o valor
guardado. Um texto que não é um número, ou um número fora da faixa do campo, é recusado: a conta recebe um erro com o
nome do campo, nunca o valor de antes.

### 19.7 Vista 3D de um componente

Código: `core/geometria/componente_3d.py`.

Cada componente de uma análise de erosão tem uma vista 3D com as mesmas medidas do desenho cotado dele. Todo vértice está na superfície exata da peça: o cilindro do
tubo, o toro da curva, o cone da redução, os dois cilindros de um tê cortados na linha em que se encontram, o cordão da solda girado em volta do eixo e a parede do corpo de
um choke com a boca da linha aberta nela. Os anéis têm 72 lados, e uma curva se parte em passos de 2.5° no máximo. A tela só desenha as faces que ficam para lá do escoamento, vistas do lado de quem olha, e
por isso o tubo aparece aberto. A cor da parede em que a conta dá a perda é outra.

O que a análise não tem é do desenho, como no cotado: os trechos retos antes e depois, a perna cega de um tê, a altura de um cordão que não se deu, o tamanho do elemento de uma sonda e a
deflexão de 90° de uma curva. Nenhum número sai desta vista.

### 19.8 Câmera da vista 3D

Código: `core/geometria/camera3d.py`, `gui/vista3d/navegador.py`; D-2026-12-25-1.

A câmera olha para o ponto $`C`$, que aparece no meio da vista, à distância $`d`$ dele. O giro dela é um quatérnio unitário, e não um azimute e uma elevação: não tem polo, e a vista dá a volta inteira em torno de qualquer
eixo. Com $`R`$ a matriz dele, de linhas a direita da tela, o alto dela e a direção de quem olha, um ponto $`\mathbf p`$ aparece em

```math
\mathbf q = R\,(\mathbf p-C),\qquad x = \frac{L}{2}+f\,\frac{q_x}{d-q_z},\quad y = \frac{H}{2}-f\,\frac{q_y}{d-q_z},\qquad f = \frac{L/2}{\tan(\beta/2)}, \tag{19.5}
```

em pixels, com $`L`$ e $`H`$ os lados da vista e $`\beta`$ o ângulo horizontal dela. A projeção ortográfica é a mesma conta com $`d`$ no lugar de $`d-q_z`$: o plano de $`C`$ tem o mesmo tamanho nas duas.

- **Girar em volta de um ponto** $`P`$ do modelo, com a rotação nova $`R'`$, deixa-o parado na tela: $`R'(P-C') = R(P-C)`$, e daí sai o centro novo, $`C' = P-R'^{\mathsf T}R\,(P-C)`$.
- **O ângulo**: um arraste de $`\ell`$ pixels gira o modelo de $`\pi\,\ell/\min(L, H)`$, em volta do eixo da tela perpendicular a ele.
- **O ponto debaixo do cursor** é o primeiro em que a reta do olho toca um triângulo do modelo [57]. Só contam as faces que se veem; num tubo mais fino que um pixel, vale a linha de centro.
- **A roda** e o arraste de aproximar multiplicam $`d`$ por um fator e movem $`C`$ para o ponto debaixo do cursor não sair do lugar. **Ajustar à vista** acha o $`d`$ em que a esfera em volta da cena cabe, com 10 % de folga.
- De uma vista padrão para outra, a câmera segue o giro mais curto entre os dois quatérnios.

## 20 Validação

Referência: DNV-RP-O501, 4.7 (o exemplo de cálculo) e Apêndice E.

Os casos estão no acervo, um arquivo só (`tests/baselines/fixture/casos_dnv.json`, D-2026-12-17-3): os números de
entrada, os valores que a norma imprime e os medidos (D-2026-12-18-3). Os números da Tabela 2 e da Tabela 3 são o
`repr` que o programa calcula com esses casos (as réguas `tests/unit/test_dnv_validacao.py` os refazem a cada corrida
da suíte); o gráfico «Ensaios de validação» da aba Gráficos mostra os mesmos pontos.

### 20.1 Exemplo de cálculo da DNV-RP-O501, 4.7

Uma curva de aço de 4″ ($`D = 0.1`$ m), $`V_{ls} = 5`$ m/s, $`V_{gs} = 10`$ m/s, $`\rho_l = 800`$, $`\mu_l = 10^{-3}`$,
$`\rho_g = 100`$, $`\mu_g = 1.5\cdot10^{-5}`$, $`R = 1.5`$, quartzo de 250 µm, 0.1 ton/ano, componente isolado. O programa
dá os valores da Tabela 2.

Tabela 2 — O exemplo de cálculo da DNV-RP-O501, 4.7, pelo programa

| grandeza | valor (`repr`) | equação |
|---|---|---|
| $`\alpha`$ | 30.000000000000004° | 4.28 |
| $`\rho_m`$ | 333.3333333333333 kg/m³ | 4.9 |
| $`\mu_m`$ | 0.00034333333333333335 kg/(m·s) | 4.10 |
| $`U_p`$ | 15.0 m/s | 4.6 |
| $`A`$ | 105761.17772295764 | 4.29 |
| $`\beta`$ | 7.95 | 4.29 |
| $`\gamma`$ | 0.0025 | 4.30 |
| $`\gamma_c`$ | 0.00800695906156966 | 4.30 |
| $`G`$ | 0.31222839791938534 | 4.31 |
| $`A_t`$ | 0.015707963267948967 m² | 4.32 |
| $`F(\alpha)`$ | 0.9889530017542579 | 3.3 |
| $`m_p`$ | 3.1709791983764586e-06 kg/s | 0.1 ton/ano |
| $`E_{L,m}`$ | **0.014395967310546785 mm/ton** | 4.34 |
| $`E_{L,y}`$ | **0.0014395967310546786 mm/ano** | 4.35 |

A norma imprime 0.014 mm/ton e 0.0014 mm/ano: o programa arredondado às mesmas casas dá os mesmos números (critério
«arredondado» do acervo). O $`\alpha`$ sai $`30°`$ a menos do último bit porque $`\arctan(1/\sqrt3)`$ e a conversão para graus
passam pelo float.

### 20.2 Ensaios do Apêndice E

O medido é $`E'/M_p`$ exato nas Tabelas E-1, E-2, E-3 e E-5 e a coluna medida da Tabela E-4 (os números estão no
acervo). O critério da norma, «dentro de ±2 do resultado do ensaio», é lido como o fator 2:
$`\tfrac12 \le \text{programa}/\text{medido} \le 2`$, fronteiras incluídas (D-2026-12-18-3, confirmada). A Tabela 3 dá o
resultado de cada ensaio.

Tabela 3 — O programa contra os ensaios medidos do Apêndice E

| ensaio | programa $`E_{L,m}`$ [mm/ton] | programa / medido | impresso / medido | dentro do fator 2 |
|---|---|---|---|---|
| E-1 | 0.25679428777544455 | 1.2326 | 1.2480 | sim |
| E-2 | 0.17061864971320195 | 2.1218 | 2.1141 | **não** |
| E-3 | 1.9523684283550327 | 2.0918 | 2.0357 | **não** |
| E-5, $`F(\alpha)`$ | 0.14754133273083814 | 0.9836 | 1.0667 | sim |
| E-5, $`F = 1`$ | 0.15328979125795394 | 1.0219 | 1.0667 | sim |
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
«dentro de ±2» porque divide pelo $`E''`$ arredondado que imprime.

### 20.3 Programa contra o cálculo impresso da norma

Os critérios do acervo (D-2026-12-17-3): «arredondado» (o programa, arredondado às casas impressas, é igual ao
impresso) no exemplo da DNV-RP-O501, 4.7, em E-1, E-2 e nos casos 1 a 4 da E-4; «desvio» medido, com limite, em E-3
($`+2.75\,\%`$), nos casos 5 a 12 da E-4 (de $`-7.3\,\%`$ a $`+2.4\,\%`$) e em E-5 ($`-7.79\,\%`$ com $`F(\alpha)`$,
$`-4.19\,\%`$ com $`F = 1`$).

A edição anterior da norma [3], de novembro de 2007, dá a causa mais provável do desvio da Tabela E-4, menos a do caso 10.
Na E-5 ela dá um indício, e a E-3 não precisa dela (D-2026-12-21-8, D-2026-12-22-1 e D-2026-12-22-2). A régua `tests/unit/test_edicao_2007.py` refaz à
mão as equações daquela edição, sem usar a conta do programa, e mostra:

- as equações refeitas dão, nos 4 dígitos impressos, os 72 resultados que a própria edição de 2007 imprime do programa
  dela (o Apêndice B dela: duas janelas e a tabela de 70 números do estudo de parâmetros);
- na curva, só a função $`F(\alpha)`$ mudou de lá para cá: em 2007 ela era um polinômio de oito termos, e hoje é a Eq.
  (6.6). Trocada uma pela outra, a conta do programa é a de 2007, com diferença relativa menor que $`10^{-12}`$;
- **E-4**: com a $`F(\alpha)`$ de 2007, 11 dos 12 calculados impressos estão ao alcance das entradas impressas, contado o
  arredondamento delas; com a de hoje, só os 4 primeiros. A coluna da razão com o medido, impressa ao lado, concorda: os
  dois números juntos saem em 11 casos com a de 2007 e em 3 com a de hoje. A de 2007 é a causa mais provável, e não a
  única que serve: o raio da curva é o mesmo na tabela inteira, e a troca da $`F(\alpha)`$ é ali um fator só, 1.0799. Com a
  $`F(\alpha)`$ de hoje, um raio de 4.50 a 4.515 diâmetros, que também se imprime «5», dá os mesmos 11 casos. A de 2007 não
  pede essa coincidência: ela dá os 11 com o raio nominal, 5;
- **E-4, caso 10**: o impresso, 6.0, não sai com a velocidade da mistura em nenhuma das duas edições, e a causa não se
  determina. As entradas da linha fecham entre si como as das outras. Duas causas possíveis dão o que está impresso, a
  razão incluída: a velocidade superficial do gás no lugar da velocidade da mistura (6.08), ou os 6.6 da conta com a
  $`F(\alpha)`$ de 2007 impressos como 6.0;
- **E-5**: o impresso não sai com a massa específica que a própria tabela dá ao SS-316, nem com $`F = 1`$, o maior valor
  possível. Sai com $`F = 1`$ e a massa específica que as Tabelas E-1 e E-3 imprimem para o mesmo SS-316, que é a que a
  edição de 2007 dava a todos os aços. Numa sonda a 45° com o escoamento, como a da tabela, a edição de 2007 manda usar
  $`F = 1`$, e a de hoje o admite (ver 12.7): o que aponta para a de 2007 é a massa específica;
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
| 1 | Eq. 4.14 | o $`P_o`$ do termo do gás é $`P_0`$, a pressão padrão, como nas Eq. 4.17 e 4.18 |
| 2 | Eq. 4.48 | o $`m_p`$ impresso duas vezes entra uma vez |
| 3 | Eq. 4.43 | o ramo impresso como $`b \ge 40`$ é o ramo $`\beta \ge 40`$ |
| 4 | $`C_{unit}`$, Eq. 4.63 | o produto exato ($`3.1536\cdot10^{10}`$ e $`3.1536\cdot10^{4}`$), não o arredondado impresso |
| 5 | Tabela 4-3 | $`R`$ em J/(kmol·K) |
| 6 | Tabela 4-5 | o raio da galeria em metros dividido pela folga, para a Eq. 4.28 |
| 7 | DNV-RP-O501, 4.11 | o fator da carcaça multiplica o resultado do modelo de curva, que já leva o $`GF`$ do arranjo |
| 8 | Figura 4-8 | cada faixa fecha embaixo e abre em cima; a última coluna fecha em cima; acima dela, recusado |
| 9 | Tabela 4-2 | «fora do plano»: o $`GF`$ escolhido dentro da faixa da tabela, padrão o extremo conservador |
| 10 | Eq. 4.22 | como impressa; a diferença de 0.9 % para a Eq. 4.21 × carga anual fica à vista |
| 11 | Tabela 5-2 | agente que não é quartzo com alvo que não é aço: recusado |

As leituras da seção 2 da norma (as fronteiras da Tabela 2-1, a areia seca e a velocidade na redução) estão em 10.2 e as
da Tabela 4-4, em 13.2. A do lado seguro do $`F(\alpha)`$ na inversa da sonda está em 12.7 e a da perda do ensaio (Apêndice
B.10), na Seção 14.

A leitura 4 tem uma prova independente: os resultados que a edição de 2007 imprime do programa dela saem, nos 4 dígitos,
com o produto exato do $`C_{unit}`$, e não com o arredondado (ver 20.3).

## 22 Limitações

- Não faz hidráulica ao longo de uma linha: uma rota usa um estado de escoamento só (Seção 15).
- Não calcula o raio de curvatura com a dinâmica do riser: o raio de operação com dinâmica só entra como pontos
  importados de uma análise global (Seção 16).
- Não considera corrosão combinada, erosão por gotas, cavitação nem a corrosão acelerada pelo escoamento (a norma
  trata só a erosão pura, DNV-RP-O501, 4.2).
- Não muda a geometria com a erosão nas contas pelas fórmulas da norma: a vida delas usa a geometria inicial o tempo todo. No CFD, a parede só recua a pedido (Seção 28).
- Não confere se uma parede gasta aguenta a pressão (ver 28.6).
- Não simula, no CFD, o gás e o líquido como duas fases: o escoamento é o da mistura, com a densidade constante ou a que muda com a pressão e a temperatura
  (ver 25.1 e 25.8). O que a erosão por impacto deixa de fora está em 26.11.
- No CFD, um escoamento que muda no tempo só tem as oscilações grandes, com a turbulência no modelo, e um pedaço dele repete-se para a areia (ver 25.7 e
  26.12).
- Não calcula a deformação das camadas de um duto flexível nem a força entre elas: a folga da carcaça numa curva é a da geometria (ver 30.1).
- Não faz a malha de um choke que não seja o de gaiola com janelas redondas e um obturador cilíndrico (ver 23.6).
- No CFD de um choke, a parede é de um material só, o da análise de base, e os grãos não se quebram ao passar (ver 26.14).
- Não confere os números de um material do usuário (Seção 7) contra uma medição: não sabe o ângulo nem a areia do ensaio de
  onde vieram, e avisa em vez de corrigir.
- Não calcula o nível de risco (ver 10.2) nem a probabilidade de uma causa de falha de choke (ver 13.2): os dois dependem
  de dados que a norma não dá.

## 23 Preparação do CFD

Referência: DNV-RP-O501, Apêndice C; D-2026-12-22-3; D-2026-12-22-4; D-2026-12-24-4.

A conta de erosão em detalhe, pela dinâmica dos fluidos computacional (CFD), vem em etapas. Esta seção é a da primeira: da
análise base calculada (uma rota, um riser ou um componente) ao pedaço de geometria que se vai simular. Ela não tem física
nova da erosão, não simula e não usa outro programa. O estado do escoamento é o da base, um só: $`U_p`$, $`\rho_m`$ e $`\mu_m`$ da
mistura no tubo de diâmetro $`D`$. Código: `core/cfd/dominio.py`, que chama os outros módulos de `core/cfd/`.

### 23.1 Pontos quentes

Código: `core/cfd/alvo.py`.

**A ordem** é a da perda anual $`E_{L,y}`$ da base, da maior para a menor; no empate, ou sem carga de areia, a da relativa
$`E_{L,m}`$; depois, a do escoamento. Uma rota põe na ordem todos os componentes e todos os trechos retos. Um riser calculado
com o raio do perfil (ver 16.3) põe todos os pontos de raio finito, cada um com o raio dele. Com o MBR de projeto a conta é uma
só para a linha inteira, e a ordem é a do raio do perfil, do menor para o maior. O alvo é o primeiro da ordem, ou o que o
usuário escolher; um alvo escolhido que a base não tem mais é recusado.

**O lugar esperado do impacto** sai da geometria do modelo do componente. Na curva e no flexível, com $`R_c`$ o raio da linha de
centro em metros, $`\delta`$ a deflexão e $`\alpha`$ o ângulo da Eq. (12.9), ele está na parede de fora, a este comprimento da linha
de centro contado do começo da curva:

```math
s_{imp} = R_c\,\min(\alpha,\ \delta). \tag{23.1}
```

Com $`\delta < \alpha`$, a partícula que segue reta passa da curva e bate no tubo depois dela: o lugar fica no fim da curva, com o
aviso `aviso.cfd.alem_da_curva`. No tê cego, é o fundo, na direção do tronco; na redução, o cone, em volta; na solda e na
sonda, o ponto delas; no trecho reto, a parede em volta; num ponto de riser, a parede de fora, no próprio ponto.

**A região do alvo** é a do componente: o arco da curva, a boca do tê, o cone; numa solda, o cordão (ver 24.4) e $`1\,D`$ de tubo
depois dele, sem entrar no componente seguinte; numa sonda, a haste (ver 23.5), ou um ponto da linha quando a entrada não tem o diâmetro dela; num choke, o corpo inteiro (ver 23.6). O trecho reto não tem um lugar pior que o outro: o alvo são 10 diâmetros no meio dele. Num ponto de riser, é o arco debaixo da maior corda
reta que cabe no furo, o trecho em que uma partícula vinda reta ainda pode bater na parede de fora:

```math
L_{alvo} = 2R_c\,\theta,\qquad \cos\theta = \frac{R_c - D/2}{R_c + D/2},\qquad
\theta = \mathop{\mathrm{atan2}}\!\big(\sqrt{2R_c D},\ R_c - D/2\big), \tag{23.2}
```

a corda que toca a parede de dentro e encontra a de fora a $`\theta`$ de cada lado. A segunda forma do $`\theta`$ não perde algarismos
com $`R_c \gg D`$. Exige $`R_c > D/2`$. O usuário pode dar outro comprimento nos dois últimos casos.

### 23.2 Linha de centro

Código: `core/cfd/linha_centro.py`, `tracado.py`, `biarcos.py`.

A linha de centro é feita de peças exatas pelo comprimento de arco: a reta, o arco de círculo e o trecho de catenária da
Eq. (16.6). Nenhuma é amostrada: só a tela toma pontos delas. O $`s`$ das emendas é a soma compensada de 16.1.

- **A rota**: cada curva é o arco tangente aos dois trechos, que começa e acaba a $`R\,D\tan(\delta/2)`$ do nó (ver 19.3). O
  desenho 3D da rota mostra como canto uma curva que não cabe; aqui ela é recusada (`erro.cfd.nao_cabe`): aquela linha não se
  constrói.
- **O tê cego** é um canto da linha: o tronco e o ramal, do mesmo diâmetro, se cruzam no nó. A boca do ramal se abre no tronco à
  distância $`b_1`$ antes do nó e acaba a $`b_2`$ depois dele, no começo da perna cega; o ramal volta a ser um tubo inteiro à maior
  das duas:
  ```math
  b_1 = \frac{D}{2}\tan\frac{\delta}{2},\qquad b_2 = \frac{D}{2}\cot\frac{\delta}{2}. \tag{23.3}
  ```
  Com $`\delta = 90°`$, as duas valem $`D/2`$.
- **A redução** é o cone de $`D_1`$ a $`D_2`$, com o ângulo $`\alpha`$ da parede, no prolongamento do último trecho:
  ```math
  L_{cone} = \frac{D_1 - D_2}{2\tan\alpha}. \tag{23.4}
  ```
  Com $`\alpha = 90°`$ não há comprimento: recusada (`erro.cfd.reducao_brusca`).
- **O riser pela catenária** é a própria catenária. **O riser por pontos** passa por todos eles com a direção contínua: em cada
  ponto interno, a tangente é a do círculo pelos três pontos vizinhos, o mesmo de que sai o raio da Eq. (16.1). Com
  $`v_1 = P_i - P_{i-1}`$ e $`v_2 = P_{i+1} - P_i`$,
  ```math
  t_i \propto \lVert v_2\rVert\,\frac{v_1}{\lVert v_1\rVert} + \lVert v_1\rVert\,\frac{v_2}{\lVert v_2\rVert}. \tag{23.5}
  ```
  Nas duas pontas, a tangente é a do círculo do vizinho. Entre dois pontos seguidos vão dois arcos de círculo com a tangente comum
  na emenda (o biarco). Com $`v = P_2 - P_1`$, $`t = t_1 + t_2`$ e as tangentes dos dois arcos de comprimento igual $`d`$,
  ```math
  d = \frac{\lVert v\rVert^2}{v\cdot t + \sqrt{(v\cdot t)^2 + \lVert t_1 - t_2\rVert^2\,\lVert v\rVert^2}}, \tag{23.6}
  ```
  e cada arco, que vira o ângulo $`\varepsilon`$, tem o raio $`d/\tan(\varepsilon/2)`$. Pontos sobre um círculo devolvem o círculo, e
  pontos numa reta, a reta, com qualquer espaçamento. Onde o raio muda de um ponto ao outro, o raio dos arcos fica em volta do raio
  da conta, não igual a ele: a análise mostra os dois.

### 23.3 Comprimentos

Código: `core/cfd/comprimentos.py`.

**A montante** do alvo, o mínimo é o maior de dois termos: a distância de reciclagem $`L_{rec}`$ com uma folga $`L_f`$, e a distância $`L_p`$
em que a areia alcança o escoamento.

A reciclagem: a entrada da simulação copia o perfil de um plano $`L_{rec}`$ adiante, com a vazão do caso imposta, até ele não mudar
mais. O valor inicial é $`5\,D`$. **Nenhuma fonte publicada fixa esse número**: é uma escolha deste programa, à vista e editável.

A folga é o tubo reto entre o plano copiado e o primeiro componente. Um componente mexe no escoamento antes dele. Um plano copiado ali
devolveria essa distorção à entrada, ela voltaria ao plano com o escoamento, e a conta convergiria num escoamento que não é o de um tubo
longo. A perturbação da pressão num tubo (a equação de Laplace, com a derivada normal zero na parede) é uma soma de modos que caem para
montante, à distância $`x`$, como $`e^{-2jx/D}`$, com $`j`$ os zeros da derivada das funções de Bessel. O que mais demora a cair, o que uma
curva provoca, tem $`j = 1.8412`$: sobram 2.5 % dele em $`1\,D`$ e 0.06 % em $`2\,D`$. A folga é $`L_f = 2\,D`$, e a Tabela 8 traz a medida dela com
o solver.

A areia: seja $`w`$ a diferença entre a velocidade do escoamento e a da partícula, e $`Re_p = \rho_m w\,d_p/\mu_m`$. Com o arrasto de
Schiller e Naumann [4] até $`Re_p = 1000`$,

```math
\frac{dw}{dt} = -\frac{w}{\tau}\big(1 + 0.15\,Re_p^{\,0.687}\big),\qquad \tau = \frac{\rho_p\,d_p^2}{18\,\mu_m}. \tag{23.7}
```

O tempo $`t`$ em que $`w`$ cai do valor inicial $`w_0`$ a $`w_0\,e^{-N}`$ tem forma fechada. Com $`m = 0.687`$ e $`B = 0.15\,Re_{p,0}^{\,m}`$,

```math
t = \tau\left[N + \frac{1}{m}\ln\frac{1 + B\,e^{-Nm}}{1 + B}\right]. \tag{23.8}
```

Acima de $`Re_p = 1000`$ o coeficiente de arrasto é 0.44, constante, e

```math
\frac{dw}{dt} = -k\,w^2,\qquad k = \frac{3}{4}\,\frac{\rho_m}{\rho_p}\,\frac{0.44}{d_p},\qquad
t = \frac{1}{k}\left(\frac{1}{w_{final}} - \frac{1}{w_0}\right), \tag{23.9}
```

até $`Re_p = 1000`$, onde a Eq. (23.8) continua com o que falta de $`N`$. O pior caso é a partícula solta parada, $`w_0 = U_p`$:

```math
L_p = U_p\,t,\qquad L_{montante} = \max(L_{rec} + L_f,\ L_p). \tag{23.10}
```

$`L_p`$ é um teto: a partícula, mais lenta que o escoamento o tempo todo, anda menos que isso. O $`N`$ inicial é 5 ($`e^{-5} =
0.67\,\%`$). O programa tem um fluido só, a mistura, na conta da erosão e aqui.

**A jusante**, o mínimo são $`10\,D`$ depois do último componente. É a ordem da distância que o perfil depois de uma curva de 90° leva
para voltar a ser simétrico (os $`10\,D`$ medidos por Sudo e outros, citados em [6]). É um ponto de partida: quem decide é a
conferência de que não há refluxo na saída, depois da simulação.

**Só para comparar**, o comprimento de entrada de um escoamento turbulento sem reciclagem, de Bhatti e Shah [5]:

```math
L_h = 1.359\,D\,Re_D^{1/4}. \tag{23.11}
```

Ele não decide o corte: mede se um componente deixado de fora está perto demais da entrada. Abaixo de $`Re_D = 4000`$ ele não vale, e
o aviso `aviso.cfd.re_baixo` diz isso. Um comprimento que o usuário dá vale como foi dado; menor que o mínimo, com aviso.

### 23.4 Corte

Código: `core/cfd/recorte.py`.

O corte começa $`L_{montante}`$ antes do alvo, acaba $`L_{jusante}`$ depois dele e se alonga até valer tudo isto; ele nunca se
encurta:

1. nenhum componente fica cortado no meio;
2. entre a entrada e o primeiro componente há pelo menos $`L_{rec} + L_f`$ de tubo reto: um componente entre a entrada e o plano que ela
   copia entraria na cópia, e um logo depois do plano já mexe nele;
3. entre o fim do último componente e a saída há pelo menos $`L_{jusante}`$.

Alongar pode trazer mais um componente para dentro, e a conferência recomeça com ele. Onde a linha acaba antes, o corte segue com tubo
reto do mesmo diâmetro, na direção da ponta, com aviso. O riser é curvo o tempo todo: a entrada ganha $`L_{rec} + L_f`$ de tubo reto
tangente a ele, e o comprimento a montante pedido continua inteiro na curva real. O componente a montante mais perto que ficou de fora sai com a
distância dele à entrada; a menos de $`L_h`$, vai com o aviso `aviso.cfd.fora_perto`, que diz o comprimento que o traz para dentro.

**O que a análise de erosão não tem** é uma entrada da preparação: o comprimento da perna cega do tê, contado da boca do ramal,
$`1\,D`$ no início; do cordão da solda, a altura ou o ângulo que a conta da base não usa (ver 24.4); da sonda, as medidas de 23.5; e do choke, as de 23.6.

### 23.5 Haste da sonda

Código: `core/cfd/haste.py`.

A sonda da norma é uma área exposta a um ângulo $`\alpha`$ (ver 12.7). No CFD ela é uma **haste**: um cilindro reto de raio $`r`$ que entra pela parede na direção do eixo do tubo, com a ponta
cortada por um plano que olha para montante e faz $`\alpha`$ com o escoamento. No referencial com a origem no eixo do tubo, na estação da haste, $`x`$ no sentido do escoamento, $`y`$ para o lado por onde ela entra e
$`z`$ de lado, a haste é o sólido

```math
x^2 + z^2 \le r^2,\qquad y \ge y_t - x\tan\alpha,\qquad y_t = D\,\big(\tfrac12 - i\big), \tag{23.12}
```

com $`i`$ a inserção, a distância da parede ao meio da ponta em diâmetros do tubo. A face da ponta é uma elipse de semieixos $`r`$ e $`r/\cos\alpha`$, e a projeção dela na seção do tubo é a que a areia vê:

```math
A_h = \frac{\pi r^2}{\cos\alpha},\qquad A_h\sin\alpha = \pi r^2\tan\alpha. \tag{23.13}
```

O ângulo é o da análise de base. O diâmetro da haste, a inserção e o lado por onde ela entra são entradas: a conta da norma não depende deles, e nenhum é sugerido como certo. O sólido é convexo, e de um ponto do fluido sai uma só distância a
ele: ao lado do cilindro, ao plano da ponta ou à borda da elipse. A malha e os grãos usam essa superfície exata.

### 23.6 Choke

Código: `core/cfd/caso_choke.py` (as entradas) e `guarnicao.py` (a geometria).

A análise de erosão de uma galeria tem quatro medidas (ver 12.9): o diâmetro $`D`$ da linha de entrada, o raio $`R_o`$ da gaiola por fora, a folga até o corpo e a altura da galeria. As outras são entradas da preparação, do fabricante; a que falta
sai com o nome dela, e nada se simula. O choke é o de gaiola: um corpo cilíndrico de raio $`R_c = R_o`$ + folga, com a linha de entrada de lado, a gaiola no meio e a saída por dentro dela, para baixo. No referencial do eixo da gaiola, com $`Z`$ para longe da
saída e $`H`$ a altura da galeria:

- **a galeria** é $`R_o \le R \le R_c`$, $`\lvert Z\rvert \le H/2`$;
- **o furo** é $`R \le R_i`$, do fim dele, $`L_f`$ abaixo do piso da galeria, à face do obturador, em $`Z_o`$. Se a linha de saída tem outro diâmetro, um cone os liga;
- **as janelas** são furos redondos de diâmetro $`d_j`$ na parede da gaiola, apontados para o eixo dela, em $`M`$ fileiras de $`N`$, com os meios das fileiras em $`Z_k`$;
- **o obturador** é um cilindro que corre justo por dentro da gaiola e tapa o que fica acima de $`Z_o`$. A abertura conta-se da borda de baixo da primeira fileira.

A área aberta soma, de cada janela, o segmento de círculo que a borda do obturador deixa abaixo dela:

```math
A_j = N\,\frac{\pi d_j^2}{4}\sum_{k=1}^{M}\Big[1 - \frac{\arccos x_k - x_k\sqrt{1-x_k^2}}{\pi}\Big],\qquad x_k = \min\!\Big(1,\ \max\!\Big(-1,\ \frac{Z_o - Z_k}{d_j/2}\Big)\Big). \tag{23.14}
```

**O que é recusado**, com a medida que serviria: a gaiola sem espessura; a linha de entrada mais larga que o corpo, ou a menos de $`0.05\,D`$ do piso ou do teto; janelas a menos de $`0.2\,d_j`$ uma da outra ou a menos de $`0.05\,D`$ do piso ou do teto; um obturador
que passaria do teto; e a borda dele muito perto da de uma janela, menos de 0.2 do raio dela acima da borda de baixo ou de 0.9 a 1.02 do raio acima do meio. Ali sobra uma fresta, ou um bico entre as duas paredes, em que as células não cabem.

**A região do alvo** é o corpo inteiro. A linha de centro vem pela linha de entrada até o eixo da gaiola e sai por ele. Na passagem do fluido pela geometria, a Eq. (25.8), o corpo entra pelo volume $`\mathcal V`$ dele, com $`4\,\mathcal V/(\pi D^3)`$, porque ali a velocidade média não segue a linha.

## 24 Malha do CFD

Referência: DNV-RP-O501, Apêndice C, C.6 e C.10; D-2026-12-22-4; D-2026-12-24-4.

A malha é estruturada, só de hexaedros: uma mesma seção, levada pela linha de centro exata de 23.2 em estações. O programa calcula o
lugar de cada ponto. O gerador de blocos do solver só monta as células, a partir de um desenho de referência com as mesmas ligações e
arestas retas; depois o programa põe cada ponto no lugar dele. Assim a parede fica na superfície exata (o cilindro, o toro, o cone,
o arco do cordão), o que as arestas em arco do gerador não dão no meio de uma face curva nos dois sentidos. Código:
`core/cfd/projeto_malha.py`, que chama os outros módulos de `core/cfd/`.

Em volta da haste de uma sonda e no corpo de um choke, as células não são de tubo nenhum: o programa faz ele mesmo a malha inteira ali, ponto por ponto e célula por célula (ver 24.8 e 24.9). Os valores iniciais
das entradas não são valores da norma, que pede o estudo com malhas diferentes (DNV-RP-O501, C.6): todos se editam.

### 24.1 Altura da primeira célula

Código: `core/cfd/camada_limite.py`.

O $`y^+`$ pedido é o do centro da primeira célula, a meia altura $`h_1`$ dela, com o atrito do escoamento desenvolvido num tubo liso:

```math
y^+ = \frac{h_1}{2}\,\frac{\rho_m\,u_\tau}{\mu_m},\qquad u_\tau = U\sqrt{\lambda/8}, \tag{24.1}
```

com $`U`$ a velocidade no diâmetro mais largo do domínio, onde se escoa mais devagar. A mesma altura vale na malha toda, e o $`y^+`$ é
maior onde o tubo é mais estreito: perto de quatro vezes quando o diâmetro cai à metade. Pedido no lugar mais largo, ele não fica
abaixo do valor pedido em nenhum trecho reto; a tela mostra também o do lugar mais estreito. O fator de atrito $`\lambda`$, o de Darcy, é o de McKeon, Zagarola e Smits [7] para
$`10\cdot10^3 \le Re \le 30\cdot10^6`$, resolvido por iteração,

```math
\frac{1}{\sqrt\lambda} = 1.920\,\log_{10}\!\big(Re\sqrt\lambda\big) - 0.475 - \frac{7.04}{\big(Re\sqrt\lambda\big)^{0.55}}, \tag{24.2}
```

e o de Blasius [8] para $`4000 \le Re < 10\cdot10^3`$:

```math
\lambda = 0.3164\,Re^{-1/4}. \tag{24.3}
```

Abaixo de $`Re = 4000`$ o $`y^+`$ não diz a altura, e ela tem de ser informada. É uma estimativa: numa curva o atrito varia em volta do
tubo, e o $`y^+`$ de verdade só sai da simulação.

**A faixa do $`y^+`$.** A lei de parede supõe o centro da célula na região logarítmica: $`y^+ \ge 30`$ (Pope [9], capítulo 7) e
$`y^+ \le 0.12\,R^+`$, com $`R^+ = \rho_m u_\tau D/(2\mu_m)`$ [7]. O limite de cima é o do lugar mais estreito, o meio de um cordão de
solda incluído: ali o centro da célula não pode ficar a mais de 0.12 raio da parede. Fora da faixa, sai um aviso. O valor inicial é 50.

**O grão.** Uma primeira célula da mesma ordem de grandeza do grão dá resultado não físico (DNV-RP-O501, C.6). A norma não diz
quanto é «a mesma ordem»: aqui é a razão entre os dois menor que 10, para cima ou para baixo. O aviso diz os $`y^+`$ que tiram a célula
dessa faixa, quando a região logarítmica os comporta.

### 24.2 Seção

Código: `core/cfd/secao_malha.py`, `varredura.py`.

A seção é a malha em «O»: da parede para o eixo, as camadas, a transição e o núcleo. Todas têm o mesmo número de faces em volta,

```math
n_{volta} = 8\left\lceil\frac{\pi}{8\,t_{alvo}}\right\rceil, \tag{24.4}
```

com $`t_{alvo}`$ o tamanho pedido na parede do alvo, em diâmetros. O valor inicial, 0.033, põe três faces no disco de $`0.1\,D`$ em que se
tira a média da erosão no ponto quente (DNV-RP-O501, C.10).

- **As camadas** são anéis paralelos à parede, e as linhas da malha são perpendiculares a ela. A célula $`k`$ tem a altura $`h_1 g^{k-1}`$,
  com $`g`$ a razão de crescimento. Sem número pedido, elas param quando a célula chega ao tamanho das do núcleo, ou à espessura máxima:
  metade do menor raio, e o que cabe nos cantos da parede (ver 24.4) e num tê (ver 24.5).
- **O núcleo** é um quadrado de lados em arco, com $`n_{volta}/4`$ células de cada lado. O canto dele fica a 0.6 do raio de dentro das
  camadas, e cada lado é um arco de 30°: os três blocos que se encontram no canto fazem 120° entre si.
- **A transição** leva o último anel ao núcleo, com as células que faltam para a altura não crescer mais que $`g`$ de uma à outra.

A seção é simétrica em relação a dois diâmetros e às duas diagonais. Ela é orientada pelo plano da curva do alvo ou, com um tê no
corte, pelo do tê: uma malha que não é simétrica pode desviar o escoamento (DNV-RP-O501, C.6). As direções dela andam pela linha sem
girar em volta da tangente (o transporte paralelo), exato em cada peça plana. As curvas que ficam noutro plano dão um aviso, com o
ângulo.

Num duto flexível, a malha é a de um furo liso de diâmetro $`D`$, com aviso, enquanto não se pede a carcaça exata (Seção 30).

### 24.3 Tamanhos ao longo da linha

Código: `core/cfd/estacoes.py`, `projeto_malha.py`.

O alvo, com uma margem dos dois lados, cada componente e o tubo reto têm, cada um, um tamanho de célula $`h_i`$ numa faixa da linha.
Entre as faixas o tamanho cresce com a distância:

```math
h(s) = \min_i\big[h_i + \ln(g)\,d_i(s)\big],\qquad I = \int\frac{ds}{h(s)}, \tag{24.5}
```

com $`d_i(s)`$ a distância de $`s`$ à faixa $`i`$. $`I`$ conta as células, e as estações ficam a passos iguais dele, no máximo 1. Onde $`h`$
cresce com a inclinação $`\ln g`$, um passo $`\Delta I`$ faz cada célula $`g^{\Delta I} \le g`$ vezes a anterior. $`h`$ é linear por partes, e a
integral e a inversa dela são exatas.

Nenhuma célula mede na parede mais que $`950\,h_1`$: o verificador reprova uma razão de aspecto acima de 1000, e a norma avisa contra
ela (DNV-RP-O501, C.6). Quando o limite encurta o tamanho pedido, sai um aviso. Em volta do tubo o número de faces é um só, e acima do
mesmo limite o aviso manda mudar as entradas.

**Junto das duas bocas de um cone** a parede tem uma quina, e o fluido vira ali numa distância da ordem da que ele está dela (ver 26.3). A célula
encostada na quina mede ao longo do tubo a altura $`h_1`$ da primeira célula, e as seguintes crescem a partir dela pela Eq. (24.5). Assim o estudo de malha
(ver 26.7) refina também a quina. Nos pés de um cordão de solda não é preciso: com células dez vezes mais curtas ali, o pico da erosão foi o mesmo
(ver 26.3).

### 24.4 Parede, cantos e cordão da solda

Código: `core/cfd/parede.py`, `cordao.py`, `malha_tubo.py`.

**O cordão** dá a volta no tubo por dentro. A análise de erosão tem a altura $`h`$ dele (na conta do lado a jusante) e o ângulo
$`\alpha`$ (na da face), e nenhum dos dois diz a forma. O perfil é o arco de círculo que sobe da parede com o ângulo $`\alpha`$ nos
dois pés e tem a altura $`h`$ no meio. O raio do arco e a largura do cordão ao longo do tubo são

```math
\rho_c = \frac{h}{1 - \cos\alpha},\qquad b = 2\rho_c\sin\alpha = \frac{2h}{\tan(\alpha/2)}. \tag{24.6}
```

Ao longo dele vão pelo menos 12 células iguais.

**Num cone e num cordão**, as linhas das camadas seguem a normal da parede, e não a perpendicular ao eixo. Num canto, a linha vai do
canto ao cruzamento das paralelas das duas paredes: entre duas retas que mudam de direção de $`\gamma`$, à profundidade $`e`$, ela anda
$`e\tan(\gamma/2)`$ para cada lado. O desvio se desfaz em 3 vezes ele mesmo ao longo da parede, e as camadas não passam da espessura em
que os desvios de dois cantos seguidos ainda cabem entre eles.

### 24.5 Tê

Código: `core/cfd/esquadria.py`, `pernas.py`, `topologia.py`.

O tronco, o ramal e a perna cega são três tubos da mesma seção, cortados em meia-esquadria pelos três planos em que os cilindros se
encontram. Eles passam todos pelo diâmetro perpendicular ao plano do tê, no cruzamento dos eixos. À distância $`x`$ desse diâmetro, com
$`\delta`$ a mudança de direção e $`t = \tan(\delta/2)`$, o ponto fica no eixo de cada tubo a

```math
z_{tronco} = -t\,x,\qquad z_{ramal} = t\,x\ \text{ou}\ x/t,\qquad z_{cega} = x/t, \tag{24.7}
```

do lado do ramal (o ramal tem $`t\,x`$ a montante e $`x/t`$ a jusante), e a 0 no tronco e na perna cega do outro lado. Em $`x = D/2`$ são os
cantos da boca da Eq. (23.3). As estações passam de planas a esse corte numa zona que vai do cruzamento ao canto da boca e mais
$`1\,D`$, ou menos, se outro componente estiver perto. Nas camadas a linha continua perpendicular à parede e só se inclina junto do
corte.

O fundo da perna cega é um plano, com a primeira célula de altura no máximo $`h_1`$. A parede do alvo de um tê é a dos três tubos
nessas zonas, com o fundo.

**Os limites**: $`45° \le \delta \le 135°`$, porque a não ortogonalidade no corte fica perto de $`90° - \delta/2`$ e, para o outro
lado, de $`\delta/2`$; e dois tês do mesmo corte com os ramais a um múltiplo de 90° um do outro em volta do tubo, porque a dobra de cada
um tem de ser uma linha da malha. Fora deles não há malha, com o motivo.

### 24.6 Conferência da malha

Código: `core/cfd/qualidade.py`, `referencia.py`, `execucao/gerar_malha.py`.

Antes de aceitar a malha, o programa lê o relatório do verificador do solver e confere:

- o verificador a aprova;
- a não ortogonalidade máxima não passa de 70°, a razão de aspecto não passa de 1000 e a distorção não passa de 4: são os limites do
  próprio verificador, que entre 70° e 90° só conta as faces;
- as células, os pontos, as faces de cada parede e o volume são os que o programa calculou; o volume, com folga relativa de
  $`10^{-9}`$.

**A razão entre células vizinhas** ao longo do tubo não passa de $`g`$ onde a parede é lisa. No começo de uma curva, o lado da célula na
parede de dentro passa de uma vez a $`1 - D/(2R_c)`$ do da linha de centro; num canto da parede, a linha anda para o lado. A razão
no lugar fica então maior que a pedida, e a Tabela 5 dá a maior de cada geometria.

Tabela 5 — A maior razão entre duas células vizinhas ao longo do tubo, com $`g = 1.2`$ e as entradas iniciais

| geometria (D = 0.0978 m, gás a 29.3 m/s) | maior razão | onde |
|---|---|---|
| tubo reto | 1.20 | nas passagens de tamanho |
| curva de 5 D | 1.20 | nas passagens de tamanho |
| curva de 1.5 D | 1.51 | no começo da curva, por dentro |
| curva de 0.8 D | 2.72 | no começo da curva, por dentro |
| redução a 30° | 1.77 | no canto do cone |
| redução a 60° | 1.97 | no canto do cone |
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
debaixo da mesma pasta. O escoamento (Seção 25) fica na mesma pasta, com o registro dele no mesmo arquivo, e a
erosão por impacto (Seção 26), numa pasta dentro dela; uma malha nova apaga os dois.

Uma pasta calculada num computador abre noutro como a das mesmas entradas, também do Windows para o Linux e ao contrário. As bibliotecas de
matemática dos dois diferem no último bit de um seno, e o SHA-256 dos mesmos pontos já é outro. Por isso cada impressão digital leva também
uma assinatura dos mesmos números: três somas com pesos de cada matriz, comparadas com a tolerância de $`10^{-9}`$ do que se soma, e o que é
inteiro ou texto igual por igual. O que se gravou antes da versão 1.0.0 não tem a assinatura e só se reconhece onde foi calculado.
Código: `core/cfd/digital.py`.

A malha nova se faz numa pasta ao lado e só toma o lugar da anterior depois de conferida. O programa só escreve numa pasta nova, vazia
ou dele, e não apaga uma que tenha arquivos de outra origem. O solver é um processo à parte, sem terminal, com um ambiente montado
pelo programa: nenhuma variável de outra instalação passa.

### 24.8 Em volta de uma haste

Código: `core/cfd/sonda/`.

A malha do tubo abre-se numa caixa de parede a parede em volta da haste (ver 23.5). Saem dela as células das colunas do meio da seção, e entram outras (Figura 5): uma **casca**, em camadas do contorno da caixa ao cilindro
da haste, em progressão a partir de $`h_1`$; e, abaixo da ponta, onde não há haste, a continuação da casca para dentro e um **miolo** quadrado. Os pontos do contorno da caixa são os da malha do tubo, e nada muda fora dela além do lugar deles: numa
distância de até $`1.8\,D`$ de cada lado, o núcleo da seção alarga-se, sobe ou desce com a ponta e aperta as fileiras na altura dela. A primeira célula mede $`h_1`$ na parede do tubo e no lado da haste, e de $`h_1`$ a $`1.14\,h_1`$ na face da ponta.

![Figura 5 — A malha em volta da haste da Preparação de CFD 3, cortada pelo eixo do tubo](../figuras/pt/cfd_sonda_malha_corte.svg)

- **O que serve**: um diâmetro de haste de 2 % a 30 % de $`D`$; $`\alpha \le 60°`$ e $`r\tan\alpha \le 0.16\,D`$; e $`\lvert y_t\rvert + r\tan\alpha \le 0.25\,D`$. Fora disso as células se torcem demais, e a mensagem diz o limite do caso. A haste precisa de tubo reto na
  caixa e de mais $`1\,D`$ de parede sem mudança de cada lado, e um corte só tem uma.
- **A forma**. Quanto a caixa passa da haste, e onde fica o núcleo, muda com $`r`$, $`\alpha`$ e $`y_t`$ por uma regra só, tirada de uma procura em 18 hastes da menor não ortogonalidade. Nos cantos desses limites, com a primeira célula de $`5\cdot10^{-5}`$ a $`10^{-3}\,D`$, a
  maior foi de 68.5°.
- **As células finas não se torcem.** Os níveis perto da ponta andam com ela por inteiro, e os outros cada vez menos até as paredes: com $`u`$ a parte da distância à parede, um nível anda $`2u-u^2`$ do que a ponta anda. Com $`u`$, em proporção, a altura das células encostadas nela mudaria de um lado
  ao outro delas, e com células de $`5\cdot10^{-5}\,D`$ a não ortogonalidade passava de 80°.

O verificador do solver confere esta malha como as outras (ver 24.6). O que falta dela ao volume do tubo é o da haste, com o erro das cordas entre os pontos, que cai com o quadrado do número de faces em volta.

### 24.9 Num choke

Código: `core/cfd/choke/`.

O corpo de um choke (ver 23.6) é feito de blocos de hexaedros que se encostam pelos mesmos pontos, sem emenda (Figura 6): a galeria, uma grade em volta da gaiola; um bloco em cada janela, que vai da galeria ao furo; outro na boca da linha de entrada; e o furo, com a seção de um tubo.

![Figura 6 — A malha do choke da Preparação de CFD 4, cortada no meio da parte aberta das janelas](../figuras/pt/cfd_choke_malha_secao.svg)

- **As camadas de um furo redondo.** O contorno de um bloco tem quatro cantos, e um círculo, nenhum. O bloco é forrado: os pontos das faces de fora ficam onde estão, o miolo encolhe, e entre os dois entram as camadas da parede, uma pilha em cima de cada face. É a dilatação de uma camada dual da malha,
  de Mitchell e Tautges [54].
- **O obturador.** Uma folha de camadas acompanha a face dele. Onde ele corta uma janela, ela sai pela borda dele e sobe no meio da parede da gaiola até o alto da janela. A borda é uma linha da malha, e o recanto acima dela, até a janela tapada, também tem células. Na subida não há parede, e o jato da janela
  atravessa a folha: ela toma ali 0.45 da célula que corta, em camadas iguais, porque células muito mais finas que a vizinha deixam a conta no tempo achar pressões que não existem (ver 25.7).
- **Os tamanhos** são os do alvo. A primeira célula das janelas, em que se escoa muito mais depressa, é menor na razão que dá ali o mesmo $`y^+`$, com a velocidade $`Q_m/A_j`$ num tubo do diâmetro delas, até um quarto da das outras paredes.
- **A forma dos blocos** muda até onde cada um entra na galeria e quanto encolhe, sem mudar a geometria nem o número de células. O programa experimenta três, sempre na mesma ordem, e fica com a primeira de não ortogonalidade até 67°, ou com a menor delas. As mesmas entradas dão sempre a mesma malha.
- **O que não cabe.** Em 54 chokes sorteados, com a folga da galeria de pelo menos $`0.2\,D`$, 48 ficaram abaixo de 70° e 6 passaram, até 73.3°. O verificador recusa esses, e o programa diz por quê. Em galerias mais estreitas isso é mais comum. Mudar o tamanho das células do alvo ou a posição do obturador
  costuma resolver; quando não resolve, o choke fica sem malha.

## 25 Escoamento do CFD

Referência: DNV-RP-O501, Apêndice C, C.1 a C.7; D-2026-12-23-1; D-2026-12-24-2; D-2026-12-24-3; D-2026-12-24-4.

O escoamento é o de um fluido só, na malha da Seção 24, resolvido pelo solver instalado no computador. A densidade dele é constante ou, a pedido, muda com a
pressão e a temperatura (ver 25.8). Ele é calculado em regime permanente e, onde esse não assenta, também no tempo (ver 25.7). O programa escreve o caso inteiro, acompanha o solver enquanto ele anda, decide quando a conta convergiu e confere o
resultado. Código: `core/cfd/caso_escoamento.py` (as entradas), `escrita_escoamento.py` (os arquivos) e `execucao/simular.py` (a corrida).

A areia não está nele: ela corre depois, no escoamento já calculado (Seção 26).

### 25.1 Fluido e modelo de turbulência

Código: `core/cfd/fluido.py`.

O fluido é a mistura da análise de erosão de baixo, com a $`\rho_m`$ e a $`\mu_m`$ dela (ver 9.1), como a norma admite para uma
simulação de um fluido só (DNV-RP-O501, C.3 e C.7). A vazão é a dela, e a velocidade média na entrada é $`V_m`$.

A equação do escoamento é a de Navier-Stokes em média de Reynolds, com o modelo k-ω SST de Menter [10], na forma de 2003 [11]. O
modelo «automático» olha o número de Reynolds no diâmetro mais estreito e no mais largo do domínio: é laminar quando nenhum passa de
2300, e turbulento nos outros casos. Entre 2300 e 4000 nenhum dos dois descreve o escoamento, e sai um aviso.

**Quando a densidade constante não serve.** Numa mistura homogênea com a fração de gás
$`\alpha_g = V_{gs}/V_m`$, a velocidade $`c`$ do som é a de Wood [12]:

```math
\frac{1}{\rho_m c^2} = \frac{\alpha_g}{K_g} + \frac{1-\alpha_g}{K_l},\qquad Ma = \frac{U}{c} \approx U\sqrt{\frac{\alpha_g\,\rho_m}{P}}, \tag{25.1}
```

com $`K_g`$ e $`K_l`$ os módulos de compressão do gás e do líquido, $`P`$ a pressão absoluta e $`U`$ a velocidade média no diâmetro mais
estreito. A segunda forma usa $`K_g = P`$, o de um gás ideal a temperatura constante, e deixa o líquido de fora, porque ele é milhares de
vezes menos compressível. Sem gotas que segurem a temperatura, $`K_g = \gamma P`$, e o $`Ma`$ de verdade é $`\sqrt\gamma`$ vezes menor: a conta
erra do lado de quem avisa cedo. Acima de $`Ma = 0.3`$, a densidade muda mais de $`Ma^2/2 = 4.5\,\%`$ entre o fluido que corre e o que para na
parede, e sai um aviso. Sem a pressão, a conta não se faz, e um aviso o diz. O que resolve é a densidade que muda (ver 25.8).

### 25.2 Condições de contorno

Código: `core/cfd/contorno.py`.

- **Entrada.** A cada iteração ela copia a velocidade, o $`k`$ e o $`\omega`$ do plano que fica à distância de reciclagem adiante (ver
  23.3), e a velocidade é multiplicada para a média dela na seção ser $`V_m`$. O escoamento chega ao alvo desenvolvido sem nenhuma
  correlação. O ponto copiado de cada face é o do mesmo lugar da seção: entre os dois planos só há tubo reto.
- **Saída.** Pressão zero: a do solver é $`p/\rho_m`$, contada da saída e sem o peso da coluna de fluido, que não muda o escoamento de um
  fluido de densidade constante. O fluido que tenta voltar pela saída entra parado, e o programa o conta (ver 25.5).
- **Parede.** Velocidade zero. Com o k-ω SST, a lei de parede sobre a primeira célula, lisa ou com a rugosidade $`k_s`$, em grão de areia
  equivalente. A rugosidade abaixa a velocidade perto da parede de $`\Delta U^+ = \frac{1}{\kappa}\ln(1 + C\,k_s^+)`$, com
  $`k_s^+ = \rho_m u_\tau k_s/\mu_m`$ e $`C = \sqrt8/(3.7 \cdot 2.51) = 0.3046`$: é a fórmula de Colebrook, Eq. (25.6), escrita na escala da parede. A lei
  de rugosidade do solver tem essa forma só acima de 90; abaixo, ela segue os ensaios com grãos de areia iguais, e com a constante que ela
  recomenda, 0.5, o atrito saía 13 % abaixo do de Colebrook com $`k_s`$ = 0.05 mm e 9 % acima com 0.5 mm. Como na primeira forma só entra o
  produto da constante pela altura do grão, o programa escreve uma altura $`10^6`$ vezes maior e uma constante $`10^6`$ vezes menor.

A turbulência de partida é a da região logarítmica de um tubo liso desenvolvido (Pope [9], capítulo 7), a $`0.1\,D`$ da parede:

```math
k = \frac{u_\tau^2}{\sqrt{C_\mu}},\qquad \omega = \frac{u_\tau}{\sqrt{C_\mu}\,\kappa\,(0.1\,D)},\qquad C_\mu = 0.09,\ \kappa = 0.41, \tag{25.2}
```

com o $`u_\tau`$ da Eq. (24.1). Ela só decide por onde a conta começa.

### 25.3 Numérica

Código: `core/cfd/numerica.py`.

- **A convecção** é de segunda ordem, porque a norma pede cuidado com a difusão numérica (DNV-RP-O501, C.4 e C.5): cada face toma o
  valor da célula de onde o fluido vem, levado até ela com o gradiente [13]. Esse gradiente é limitado, para o valor levado não passar
  dos das células vizinhas [14].
- **Os outros gradientes** são os de Gauss, sem limite. Com o da pressão também limitado, a queda de pressão de um tê cego ficou de 5 a
  7 % maior e mudou 2 % com a relaxação, e o resíduo da pressão parou em $`4\cdot10^{-4}`$.
- **A pressão e a velocidade** se acoplam pelo SIMPLEC [15], com a pressão, a velocidade e a turbulência relaxadas, 0.7 no começo. O
  SIMPLEC dispensa a relaxação da pressão numa malha de faces perpendiculares à reta entre os centros das células. Numa face inclinada,
  parte do gradiente da pressão vem da iteração anterior: num tê cego de 330 048 células, com faces a até 48.6° dessa posição, a conta
  sem essa relaxação divergiu em 136 iterações. No resultado convergido, a pressão de antes é a de agora, e a relaxação não o muda.
- **O começo** é o escoamento potencial na mesma malha. A equação dele tem a matriz da pressão e se resolve como ela, por gradiente conjugado com
  um ciclo de multigrade. Sem o multigrade, num corte de 84 $`D`$ de comprimento com 2.1 milhões de células, ela não convergia em 1000 iterações, e a
  conta partia de um escoamento errado.
- **Em paralelo**, cada processo leva uma fatia do tubo com o mesmo número de estações; a divisão é uma conta, e não uma busca, e se
  repete igual em qualquer computador (`core/cfd/decomposicao.py`).

### 25.4 Convergência

Código: `core/cfd/convergencia.py`, `monitores.py`.

A conta convergiu quando os resíduos estão embaixo do limite **e** os monitores pararam. O programa olha a cada 50 iterações, contadas
de onde a corrida parte: são as em que o solver grava os campos. O resultado é o da primeira em que isso aconteceu.

**Os resíduos.** O solver divide o resíduo $`r`$ de cada equação pelo tamanho dos termos dela. O de uma componente da velocidade que quase
não existe, como as transversais num tubo reto, fica dividido por quase nada. Por isso cada componente pesa pelo tamanho dela:

```math
R_i = r_i\,\frac{\max|U_i|}{\max_j \max|U_j|}, \tag{25.3}
```

com os máximos tomados no domínio. Vale o maior das últimas 10 iterações.

**Os monitores.** Na janela pedida, a queda de pressão da entrada à saída e a tensão média na parede do alvo variam menos que a fração
pedida,

```math
\frac{\max M - \min M}{\max|M|} \le v, \tag{25.4}
```

e a vazão da saída é a da entrada a menos da mesma fração $`v`$.

**Os valores de início** saem de simular geometrias diferentes muito além da parada e de olhar onde cada critério pararia. A Tabela 6 dá,
para $`10^{-3}`$ nos resíduos e $`v = 0.1\,\%`$ em 100 iterações, a iteração em que a conta para e quanto a queda de pressão e a tensão no
alvo diferem ali da média das últimas 100 iterações da corrida. Nas geometrias que não param, as duas últimas colunas dizem quanto a pressão e a
tensão ainda andam em torno da média nessas 100 iterações (±).

Tabela 6 — Onde a conta para com os critérios de início, e a diferença para a corrida continuada

| geometria | células | para na iteração | queda de pressão | tensão no alvo |
|---|---:|---:|---:|---:|
| tubo reto | 138368 | 450 | 0.00 % | +0.01 % |
| curva de 1.75 D | 85376 | 450 | −0.03 % | +0.01 % |
| a mesma curva, $`y^+ = 50`$ | 111360 | 700 | 0.00 % | 0.00 % |
| curva de 0.8 D | 74336 | não para | ±0.08 % | ±0.01 % |
| duas curvas de 1.5 D seguidas | 107456 | 500 | −0.02 % | −0.01 % |
| redução a 30° | 106176 | 400 | −0.01 % | +0.01 % |
| redução a 60° | 89984 | 350 | −0.01 % | +0.03 % |
| cordão de 3 mm a 60° | 81280 | 450 | −0.03 % | 0.00 % |
| cordão de 3 mm a 5° | 81664 | 450 | −0.02 % | +0.01 % |
| cordão de 3 mm a 90° | 83200 | 500 | 0.00 % | 0.00 % |
| cordão de 20 mm a 60° | 81920 | não para | ±0.08 % | ±0.02 % |
| cordão de 3 mm, alvo a jusante dele | 81280 | 450 | −0.03 % | 0.00 % |
| dois cordões seguidos | 92160 | 450 | −0.03 % | 0.00 % |
| tê de 90°, perna cega de 1 D | 95680 | 700 | −0.03 % | 0.00 % |
| o mesmo tê, $`y^+ = 50`$ | 131520 | 900 | +0.04 % | −0.01 % |
| tê de 45°, perna cega de 1 D | 96096 | 600 | +0.14 % | −0.22 % |
| tê de 120°, perna cega de 1 D | 100096 | não para | ±5.05 % | ±1.65 % |
| tê de 90°, perna cega de 0.2 D | 81984 | não para | ±9.18 % | ±5.77 % |
| dois tês de 90° seguidos | 135424 | não para | ±1.24 % | ±0.02 % |
| tê e curva, alvo no tê | 107456 | 750 | +0.26 % | +0.01 % |
| tê e curva, alvo na curva | 106720 | 850 | +0.10 % | +0.01 % |
| tê e redução, alvo no tê | 149952 | 700 | +0.01 % | +0.03 % |
| cordão, tê e cordão, alvo no tê | 145824 | não para | ±0.23 % | ±0.02 % |
| duto flexível, furo liso | 143936 | 400 | 0.00 % | 0.00 % |
| riser, no ponto de toque | 156000 | 400 | 0.00 % | 0.00 % |
| riser que muda de plano | 167232 | 400 | 0.00 % | 0.00 % |

O gás é o da Tabela 5, com o $`y^+`$ quatro vezes maior que o das duas linhas que o dizem; o duto flexível e o riser têm o fluido e o
tamanho deles.

Quem decide são os monitores. Na curva com $`y^+ = 50`$, os resíduos já estão todos abaixo de $`10^{-3}`$ na iteração 350, com a queda de
pressão ainda a andar 3.3 %. Com os monitores a 0.5 % em vez de 0.1 %, a curva de 0.8 D pararia na iteração 400, com a queda de pressão
1.3 % abaixo da do fim. E apertar os resíduos não melhora nada. A $`5\cdot10^{-4}`$, todas as que param continuam a parar na mesma iteração. A
$`10^{-4}`$, os tubos, as curvas, as reduções e os cordões que param continuam a parar onde paravam, e cinco dos cortes com um tê não param
nunca: o resíduo da pressão deles fica entre $`1.5\cdot10^{-4}`$ e $`2.8\cdot10^{-3}`$ por mais que a conta ande.

As que não param são de duas espécies. A curva de 0.8 D, o cordão de 20 mm e o tê entre dois cordões ainda andam pouco, e uma variação
aceita de 0.2 % em vez de 0.1 % já os faria parar, entre as iterações 700 e 800. Nas outras três, nem o resíduo da pressão desce a
$`10^{-3}`$: o escoamento não assenta. Nos dois casos o programa vai até o máximo de iterações, diz que a conta não convergiu e avisa quanto a
pressão e a tensão ainda andam.

**Um escoamento que não assenta.** A simulação procura um escoamento que não muda com o tempo, e nem todo escoamento é assim. O caso
medido é um tê cego de 90° com a perna cega de 0.2 D além da boca do ramal (gás a 29.3 m/s num tubo de 97.8 mm, 81 984 células). Com
17 numéricas diferentes (a relaxação, o limite do gradiente, a ordem da convecção, as correções da pressão), a pressão na entrada
continuou andando, de 13 % a mais de 100 % da média dela, do menor ao maior valor. A mesma malha, simulada no tempo com o mesmo modelo de
turbulência, mostra que não é a iteração: o escoamento fica quase simétrico até perto de 45 $`D/V_m`$, com a pressão a ±3 % da média, e depois a
assimetria cresce sozinha e o escoamento passa a balançar de um lado para o outro. Entre 55 e 90 $`D/V_m`$, a pressão na entrada foi de −23 % a +57 % da média no
tempo, e a tensão no alvo, de −16 % a +17 %. A média das últimas quinhentas iterações da conta permanente ficou 14 % acima dessa média no tempo:
uma média de iterações não é uma média no tempo, e o programa não a faz. Ele mostra a última iteração, diz que a conta não convergiu e
avisa quanto a pressão e a tensão ainda andam (Anexo A do manual do usuário, `aviso.cfd.nao_assentou`). A média de verdade é a do escoamento
no tempo (ver 25.7). Com a perna cega de 1 D, a do começo, o mesmo tê converge.

### 25.5 Corrida

Código: `execucao/simular.py`, `core/cfd/partida.py`, `execucao/medir_processos.py`.

- **Parar e continuar.** Parar manda o solver gravar a iteração em que está. Os campos dos processos se juntam num só, e a conta
  continua deles, também com outro número de processos ou outro critério. Depois de uma queda do programa ou do computador, ou
  de uma falha do disco, ela continua da última gravação inteira.
- **De quem é o resultado.** Uma impressão digital (SHA-256) da malha, do fluido, da velocidade, do modelo, da rugosidade e da distância de
  reciclagem diz se o escoamento no disco é o das entradas de agora. A relaxação e os critérios ficam de fora: eles só mudam por onde a
  conta passa e onde ela para.
- **O refluxo.** Se a conta acaba com o fluido voltando pela saída, ela está perto demais do que perturba o escoamento. O programa a
  alonga, refaz a malha, leva os campos para ela (cada célula nova toma os da célula de antes no mesmo lugar do tubo) e continua, até
  não haver refluxo ou até o número pedido de vezes. O refluxo é a parte da vazão que volta: $`(\sum|q| - \sum q)/2`$ nas faces da saída,
  sobre a vazão da entrada.
- **O número de processos.** Sem escolha, são os núcleos físicos à disposição do programa. A medida faz as primeiras iterações com todos,
  três quartos, metade e um quarto deles, numa cópia da malha, e fica com o menor número entre os que empatam a menos de 5 %.

### 25.6 Conferência do escoamento

Código: `core/cfd/resultado_escoamento.py`.

**O atrito** no trecho de entrada, entre a entrada e o plano de onde ela copia, contra o do tubo desenvolvido:

```math
\lambda = \frac{8\,\bar\tau}{\rho_m V_m^2}, \tag{25.5}
```

com $`\bar\tau`$ a tensão média na parede desse trecho. A referência é $`64/Re`$ no laminar; a Eq. (24.2) ou a Eq. (24.3) no turbulento liso;
e, com a parede rugosa, a de Colebrook [16], resolvida por iteração:

```math
\frac{1}{\sqrt\lambda} = -2\log_{10}\!\Big(\frac{k_s}{3.7\,D} + \frac{2.51}{Re\sqrt\lambda}\Big). \tag{25.6}
```

Acima de 10 % de diferença sai um aviso. É a prova de que a entrada reciclada chegou ao escoamento desenvolvido e de que a malha da
parede serve ao modelo. A Tabela 7 traz a conferência em tubos retos.

Tabela 7 — O fator de atrito no trecho de entrada contra o do tubo desenvolvido

| $`Re`$ | modelo | $`k_s`$ [µm] | volta × camadas | $`y^+`$ | λ calculado | λ de referência | diferença |
|---:|---|---:|---:|---:|---:|---:|---:|
| 500 | laminar | 0 | 32 × 4 | – | 0.128260 | 0.128000 | +0.20 % |
| 500 | laminar | 0 | 64 × 5 | – | 0.128081 | 0.128000 | +0.06 % |
| 2000 | laminar | 0 | 32 × 4 | – | 0.032068 | 0.032000 | +0.21 % |
| 50000 | k-ω SST | 0 | 32 × 1 | 47.3 | 0.019632 | 0.021094 | −6.93 % |
| 500000 | k-ω SST | 0 | 32 × 4 | 195.4 | 0.012660 | 0.013362 | −5.26 % |
| 500000 | k-ω SST | 0 | 32 × 8 | 97.6 | 0.012558 | 0.013362 | −6.02 % |
| 500000 | k-ω SST | 0 | 32 × 11 | 48.2 | 0.012378 | 0.013362 | −7.36 % |
| 500000 | k-ω SST | 0 | 32 × 14 | 28.1 | 0.012087 | 0.013362 | −9.54 % |
| 500000 | k-ω SST | 0 | 64 × 5 | 97.9 | 0.012554 | 0.013362 | −6.05 % |
| 500000 | k-ω SST | 0 | 64 × 14 | 48.3 | 0.012375 | 0.013362 | −7.39 % |
| 5000000 | k-ω SST | 0 | 32 × 15 | 196.4 | 0.008627 | 0.009198 | −6.21 % |
| 500000 | k-ω SST | 50 | 32 × 8 | 112.4 | 0.016681 | 0.017663 | −5.56 % |
| 500000 | k-ω SST | 200 | 32 × 4 | 259.6 | 0.022424 | 0.023789 | −5.74 % |
| 500000 | k-ω SST | 500 | 32 × 1 | 580.5 | 0.028683 | 0.030562 | −6.15 % |
| 500000 | k-ω SST | 500 | 32 × 4 | 292.8 | 0.028586 | 0.030562 | −6.46 % |
| 500000 | k-ω SST | 500 | 32 × 11 | 72.8 | 0.028242 | 0.030562 | −7.59 % |

No laminar, a diferença é o erro da malha, e diminui com ela. No turbulento, liso ou rugoso, o solver fica abaixo da referência: de 5 a 8 %
com o $`y^+`$ de 47 para cima, e 9.5 % em 28, abaixo da região logarítmica. A malha não é a causa: com quatro a cinco vezes mais células e o
mesmo $`y^+`$, a diferença muda 0.03 %. Ela é do modelo de turbulência com a lei de parede, e cresce quando a primeira célula se aproxima da
parede. Por isso o aviso só sai acima de 10 %.

**A folga** depois do plano que a entrada copia (ver 23.3): a Tabela 8 repete cinco geometrias da Tabela 6 com o plano a 0, 1, 2 e 3 $`D`$ do
componente. A tensão no alvo é comparada com a da maior folga, e a velocidade transversal, a maior fora do eixo do tubo no plano copiado, é
uma fração da média $`V_m`$.

Tabela 8 — O escoamento com o plano copiado cada vez mais longe do componente

| geometria | folga | atrito na entrada | tensão no alvo | velocidade transversal no plano |
|---|---:|---:|---:|---:|
| curva de 1.75 D | 0 D | +35.16 % | +18.84 % | 11.50 % |
| curva de 1.75 D | 1 D | −5.95 % | −0.91 % | 0.27 % |
| curva de 1.75 D | 2 D | −6.24 % | −0.06 % | 0.02 % |
| curva de 1.75 D | 3 D | −6.24 % | referência | 0.00 % |
| curva de 0.8 D | 0 D | +85.94 % | +32.24 % | 30.64 % |
| curva de 0.8 D | 1 D | −5.01 % | −1.13 % | 0.58 % |
| curva de 0.8 D | 2 D | −6.24 % | −0.12 % | 0.03 % |
| curva de 0.8 D | 3 D | −6.24 % | referência | 0.00 % |
| redução a 30° | 0 D | −23.57 % | +6.27 % | 16.60 % |
| redução a 30° | 1 D | −6.28 % | 0.00 % | 0.02 % |
| redução a 30° | 2 D | −6.26 % | 0.00 % | 0.00 % |
| redução a 30° | 3 D | −6.26 % | referência | 0.00 % |
| cordão de 3 mm a 60° | 0 D | −24.49 % | +4.01 % | 19.61 % |
| cordão de 3 mm a 60° | 1 D | −6.27 % | +0.01 % | 0.00 % |
| cordão de 3 mm a 60° | 2 D | −6.27 % | +0.02 % | 0.00 % |
| cordão de 3 mm a 60° | 3 D | −6.27 % | referência | 0.00 % |
| tê de 90°, perna cega de 1 D | 0 D | +94.69 % | +12.41 % | 11.77 % |
| tê de 90°, perna cega de 1 D | 1 D | −4.79 % | −2.15 % | 0.93 % |
| tê de 90°, perna cega de 1 D | 2 D | −6.24 % | −0.14 % | 0.04 % |
| tê de 90°, perna cega de 1 D | 3 D | −6.24 % | referência | 0.00 % |

Sem a folga, o atrito na entrada sai de 24 % abaixo a 95 % acima do de um tubo longo, e a tensão no alvo, de 4 a 32 % acima da medida
com $`3\,D`$. A conta converge assim mesmo, sem outro sinal além do aviso do atrito. Com $`1\,D`$, a diferença na tensão já não passa de 2.2 %; com
$`2\,D`$, os do programa, não passa de 0.14 %, e o atrito não muda mais.

**O $`y^+`$** médio calculado na parede do alvo, contra os limites de 24.1. O de cima é o da malha, $`y \le 0.12\,R`$ com o raio do lugar mais
estreito, posto na escala do $`y^+`$ calculado: $`y^+_{teto} = y^+ \cdot 0.12\,R/y`$, com $`y = h_1/2`$.

**A densidade.** Com a pressão calculada, a densidade da mistura muda no domínio

```math
\frac{\Delta\rho}{\rho} = \alpha_g\,\frac{p_{max} - p_{min}}{P}. \tag{25.7}
```

Acima de 4.5 %, o mesmo limite do $`Ma`$, sai um aviso.

**A energia.** Sem uma bomba, o fluido não tem em lugar nenhum mais energia mecânica por quilograma do que a com que entrou: o atrito só a gasta. Contada da pressão $`p_s`$ da saída, pelo caminho sem atrito
nem troca de calor que parte da entrada, ela é $`e = \int_{p_s}^{p} v\,dp + \tfrac12 u^2`$, com $`v`$ o volume de um quilograma do fluido; com a densidade constante, $`e = (p-p_s)/\rho_m + \tfrac12 u^2`$. O programa divide a maior $`e`$
da malha pela maior das células encostadas na entrada, no permanente e em cada instante gravado de um escoamento no tempo (`core/cfd/energia.py`). A razão pode passar um pouco de 1: a pressão média de um escoamento turbulento leva
também a parte normal das tensões, um escoamento que muda no tempo passa energia de um pedaço dele a outro, e a malha tem o erro dela. Nos exemplos do programa ela vai de 1.00 a 1.67 no permanente e chega a 2.42 no tempo.
Acima de 3 sai um aviso: naquele lugar a simulação está errada, também quando os monitores assentam.

**As médias ao longo do tubo**, no gráfico, pesam cada face pelo tamanho dela em volta do tubo. Pela área, numa curva o lado de fora, com
faces mais compridas, contaria mais, e a média daria um salto em cada ponta que o escoamento não tem.

### 25.7 Escoamento no tempo

Código: `core/cfd/caso_tempo.py`, `numerica_no_tempo.py`, `media_no_tempo.py`, `assentou_no_tempo.py`, `tempo_disco.py`, `execucao/simular_tempo.py`.

Onde o permanente não assenta (ver 25.4), a simulação pode continuar no tempo, como a norma pede para um escoamento que muda (DNV-RP-O501, C.4). Ela parte da última iteração do permanente, convergido
ou não, na mesma malha, com o mesmo fluido, o mesmo modelo de turbulência e as mesmas condições de contorno. O tempo mede-se em $`D/V_m`$, o que o fluido leva para andar um diâmetro do tubo da análise de base.

- **No tempo**, a derivada é a de três níveis para trás, implícita e de segunda ordem, a que a norma recomenda para não somar uma difusão que o escoamento não tem. O passo muda para o maior número de
  Courant do domínio, $`Co = \tfrac12\sum_f\lvert q_f\rvert\,\Delta t/V`$ com as vazões $`q_f`$ das faces de uma célula de volume $`V`$, não passar do pedido.
- **A convecção** é a do permanente, inteira. **A pressão e a velocidade** se acoplam por voltas do PISO [45] dentro das do PIMPLE, sem relaxação. Com uma volta só, o Courant tem de ficar perto de 1.
- **O maior Courant que serve.** As voltas de um passo grande demais não chegam a acertar a pressão nas células finas. No choke do projeto de exemplo, com o maior número de Courant em 40 e a folha do obturador a tomar só 0.15 da célula
  que atravessa (ver 24.9), a pressão caía a −13 MPa em duas células dentro de uma janela, e delas saía um jato de mais de 300 m/s, com 37 vezes a energia da entrada (ver 25.6). A queda de pressão e a tensão média do alvo assentaram na mesma: os
  monitores não o mostram. Com 40 e a folha de agora ele não nasceu nessa malha, mas nasceu numa mais fina; com 20 e a folha de agora, em nenhuma das duas. Por isso acima de 20 sai um aviso antes de simular, com qualquer fluido, e o de início é 10.

**O começo que não conta.** Uma oscilação que nasce sozinha demora a nascer: ela cresce de um desvio pequeno, e até lá os monitores ficam quase parados. Nenhuma conta sobre eles distingue isso de um escoamento
assentado. Por isso o programa deixa de lado um começo fixo, uma entrada em $`D/V_m`$, e só depois dele procura as médias e a janela. Quem conhece o seu escoamento pode mudá-lo. Ele não deve ser menor do que o fluido leva para
atravessar a geometria cortada, e um aviso o diz: com a mesma vazão em todo lugar, a passagem é, em $`D/V_m`$,

```math
t_P = \frac{1}{D}\int\Big(\frac{d(s)}{D}\Big)^2\,ds, \tag{25.8}
```

com $`d(s)`$ o diâmetro ao longo da linha de centro, sem a perna cega de um tê (`core/cfd/passagem.py`).

**Quando ela acaba.** O que assenta num escoamento que muda são as médias. O programa olha dois monitores, a queda de pressão da entrada à saída e a tensão média na parede do alvo, com um valor por quadro, a média dele no
quadro. Do que vem depois do começo fixo, tira ainda o que se lembra do permanente: com $`N`$ valores $`x_1 \dots x_N`$, o corte $`i`$ é o que dá à média do resto o menor erro padrão (White [46]),

```math
i = \arg\min_{i\le N/2}\ \frac{\sum_{j>i}(x_j-\bar x_i)^2}{(N-i)^2}, \tag{25.9}
```

e um mínimo no fim da primeira metade diz que o começo ainda não passou. Um escoamento que já parou e ainda desliza um nada também põe o mínimo ali: o corte é então o primeiro lugar da primeira metade depois do qual
nenhum quadro se afasta da média deles mais que o erro pedido, se houver. Valores seguidos se parecem, e o erro da média do resto, com $`n`$ valores, conta isso:

```math
s_{\bar x}^2 = \frac{\gamma_0}{n}\Big(1+2\sum_{k\ge1}\frac{\gamma_k}{\gamma_0}\Big), \tag{25.10}
```

com $`\gamma_k`$ a covariância entre dois valores a $`k`$ quadros um do outro. A soma para no primeiro par $`\gamma_{2m}+\gamma_{2m+1}`$ que não é positivo, com cada par limitado pelo de antes (Geyer [47]). A simulação acaba
no primeiro quadro em que o começo dos dois monitores já passou, os dois erros são menores que o pedido e, depois do começo, já passou a janela inteira em que a areia vai andar. A janela são os
últimos quadros gravados.

**A janela representa o escoamento?** A areia só anda na janela, e as médias contam tudo depois do começo. O programa tira também a média de cada monitor só na janela, e avisa
quando ela fica mais longe da outra do que o erro pedido e do que o erro da própria média: a areia andaria num pedaço mais agitado, ou mais quieto, que o escoamento inteiro. Isso só se vê depois de simular; antes, um aviso sai quando a janela é mais curta que a passagem da Eq. (25.8), porque as oscilações mais lentas podem durar tanto quanto isso (ver 25.9). Todas estas médias, e o desvio padrão que diz quanto o
monitor oscila, pesam cada passo do solver pela duração dele.

**Parar e continuar** valem como no permanente (ver 25.5): a conta segue do último quadro inteiro, também com outra janela, outro erro pedido ou outro número de processos. O disco guarda os quadros da janela e mais uns poucos.

**Contra uma solução exata.** Um tubo laminar em que o fluido parte com a mesma velocidade em toda a seção tem solução exata: a tensão na parede desce, numa série de Bessel, até a do escoamento desenvolvido. A simulação, em
11 520 células e com tudo o que o programa usa (a malha, a entrada que copia o escoamento, os monitores), segue essa queda com até 0.3 % de diferença entre 0.5 e 8 $`D/V_m`$, enquanto a tensão vai de 1.84 a 1.01 vezes a
final (`tests/unit/test_tempo_de_verdade.py`).

**O tê de perna cega curta.** Com $`L_B = 0.2\,D`$ o permanente não assenta (ver 25.4). No tempo, em 81 984 células e a partir da iteração 800 dele:

- a oscilação leva perto de 45 $`D/V_m`$ para nascer, e depois não para: vem e vai em trechos de 20 a 30 $`D/V_m`$. De 50 a 170 $`D/V_m`$ a queda de pressão oscila 15.6 % em volta da média dela, que se sabe com erro de 2.1 %, e a tensão no
  alvo oscila 7.1 %, com erro de 1.0 %;
- com as entradas de início a simulação acaba em 150 $`D/V_m`$, com a queda de pressão a 0.3 % daquela média. Com uma janela de 20 $`D/V_m`$ ela acabaria num trecho quieto, 8 % abaixo;
- com o Courant em 1 e uma volta por passo, a queda de pressão média muda 1.6 % e a tensão 0.4 %, menos que o erro delas, e a conta leva três vezes mais tempo: por isso o Courant começa em 10, com três voltas.

### 25.8 Fluido que se comprime

Código: `core/cfd/mistura_compressivel.py` (a equação de estado e a energia), `em_uma_dimensao.py` (a conta em uma dimensão), `partida_compressivel.py` (de onde a simulação parte), `numerica_compressivel.py` (o permanente)
e `numerica_compressivel_no_tempo.py` (no tempo).

Numa mistura com gás, a densidade segue a pressão, e o fluido acelera quando ela cai. Com a densidade constante isso não aparece, e um aviso o diz (ver 25.1). A pedido, a simulação leva a densidade em conta, no permanente e no
tempo. Gás e líquido continuam a ser um fluido só, que é o que a norma admite, e o que ela pede para isso são as funções da pressão e da temperatura (DNV-RP-O501, C.7).

**O estado.** A pressão $`P_0`$ e a temperatura $`T_0`$ da entrada, com a densidade do gás $`\rho_g`$, a do líquido $`\rho_l`$ e as velocidades da análise de base, dizem tudo. Gás e líquido andam à mesma velocidade e à mesma temperatura, e nada evapora
nem condensa: a parte da massa que é gás, $`x = \rho_g V_{gs}/(\rho_m V_m)`$, não muda. O volume de um quilo da mistura é o do gás, ideal com o fator de compressibilidade da entrada, mais o do líquido, que não se comprime:

```math
\frac{1}{\rho} = \frac{R\,T}{P} + b,\qquad R = \frac{x\,P_0}{\rho_g T_0},\qquad b = \frac{1-x}{\rho_l}. \tag{25.11}
```

Na entrada ela dá a $`\rho_m`$ da análise, exata. A pressão, a temperatura e a densidade do gás têm de ser do mesmo gás: a massa molar dele sobre o fator de compressibilidade, $`M/Z = \rho_g R_u T_0/P_0`$ com $`R_u`$ = 8314.46 J/(kmol·K),
vai para a tela, e fora de 10 a 100 kg/kmol sai um aviso. Num gás natural ela fica entre a do metano a 1000 bar, com $`Z`$ perto de 1.5, e a do etano perto do ponto crítico, com 0.28. A energia, com o calor específico $`c_p = x\,c_{p,g} + (1-x)\,c_l`$ constante, e a velocidade do som saem dela sem mais hipóteses:

```math
h = c_p T + b\,P,\qquad c^2 = \gamma R\,T\left(1+\frac{b\,P}{R\,T}\right)^2,\qquad \gamma = \frac{c_p}{c_p-R}. \tag{25.12}
```

O líquido segura a temperatura do gás. Com muito líquido $`\gamma`$ fica perto de 1, e $`c`$ é a de Wood a temperatura constante, a da Eq. (25.1); num gás sem líquido, é a de um gás ideal que não troca calor. A parede não deixa passar calor.

**O peso do fluido** fica fora, como no de densidade constante. Ali ele não muda o escoamento; aqui muda, porque embaixo a pressão é maior. Entre o ponto mais baixo e o mais alto do corte, a uma altura $`H`$ um do outro, a densidade mudaria de
$`\rho_m g H (1-b\rho_m)/P_0`$, e acima de 4.5 % sai um aviso. Numa mistura de 250 kg/m³ a 50 bar são menos de 0.5 % em 10 m.

**O que o solver resolve.** A Eq. (25.11) é a de Noble e Abel. O solver não a traz com esse nome, mas a de Peng e Robinson [49] cai nela quando o fator acêntrico anula o termo que depende da temperatura e a temperatura crítica tende a zero, e
o programa a escreve assim: a densidade gravada é a da Eq. (25.11) com erro de até $`2.2\cdot10^{-6}`$. Entra mais uma equação, a da entalpia, com o resíduo dela na convergência (ver 25.4). O trabalho da tensão viscosa dentro do fluido fica de
fora: ele leva energia de um lado para o outro da seção, e não a tira nem a põe. A temperatura junto da parede sai por isso até $`V^2/(2 c_p)`$ abaixo da que teria, 2 K a 100 m/s com $`c_p`$ = 2260 J/(kg·K). A viscosidade é a da análise em todo lugar.

**As condições de contorno.** Na entrada, a velocidade é a do plano de reciclagem, como em 25.2, e a temperatura também se copia dele, com a média levada a $`T_0`$. A pressão da entrada tem de ser $`P_0`$, e a que o escoamento gasta não se sabe antes:
a pressão da saída anda, em cada iteração,

```math
P_s \leftarrow \max\big[P_s + 0.1\,(P_0 - \bar P_e),\ P_c\big], \tag{25.13}
```

com $`\bar P_e`$ a média da entrada, até ela ser $`P_0`$. $`P_c`$ é a pressão em que o fluido sairia à velocidade do som: abaixo dela a saída não manda no escoamento.

**A vazão que não passa.** Um gás só passa por um lugar até à velocidade do som. O programa confere isso três vezes:

- **antes de tudo**, no lugar mais estreito, sem atrito: a vazão por área que ele pede contra a que cabe, com a energia e a entropia da entrada. Se não cabe, a simulação não se faz, e a mensagem diz os dois números;
- **antes de simular**, com o atrito da parede, na conta em uma dimensão da Eq. (25.14), ao longo do corte. Se ela chega a $`Ma = 1`$, ou se a folga que sobra é menor que 10 %, sai um aviso: as curvas, os tês e as quinas gastam parte dela, e a
  conta não os tem;
- **durante a simulação**: com a saída presa em $`P_c`$ e a pressão da entrada acima de $`P_0`$ e a subir por 100 iterações seguidas, o programa para e diz que a vazão não passa.

A conta em uma dimensão é a do tubo com atrito e com a área que muda, a de Fanno quando o fluido é um gás ideal e a área é uma só [50]:

```math
\frac{dP}{ds} = -\,\frac{\rho V^2}{1-Ma^2}\left[\Big(1+\frac{\beta V^2}{c_p}\Big)\frac{\lambda}{2D} - \frac{1}{A}\frac{dA}{ds}\right],\qquad \beta = \frac{R\,\rho}{P}, \tag{25.14}
```

e os campos da simulação começam na pressão e na temperatura dela.

**A numérica** é a de 25.3, com o SIMPLE [51] no lugar do SIMPLEC, a pressão relaxada em 0.3 e a densidade em 0.05. As duas fazem falta: num tê cego a Mach 0.2, com a da pressão em 0.7, ou sem a da densidade, a conta diverge. O resultado convergido não
depende delas: nesse tê, com a da densidade em 0.3, a queda de pressão muda 0.004 %.

**No tempo** (ver 25.7), a saída tem de deixar o som sair. Uma pressão fixa o devolveria, e entre ela e a entrada ele ficaria a ir e vir, com uma nota que é do corte e não da tubulação. A pressão da saída segue então a equação de uma onda que
só sai [52], com uma correção que segura a média da entrada:

```math
\frac{\partial P}{\partial t} + (V_n + c)\Big(\frac{\partial P}{\partial n} - G\Big) = \frac{P_0-\bar P_e}{T_p}, \tag{25.15}
```

com $`V_n`$ a velocidade que sai e $`G`$ a inclinação da pressão que o atrito põe ali, medida no permanente quando ele convergiu e tirada da Eq. (25.14) quando não. $`T_p`$ é o maior entre quatro vezes o tempo que o som leva da saída à entrada e 10 $`D/V_m`$.

O solver corta a pressão que sai de $`0.05\,P_0`$ a $`3\,P_0`$ em alguma célula, e segue. No permanente isso só acontece enquanto a conta se acha. No tempo, um instante com a pressão cortada não cumpre as equações e fica no resultado: o programa mede em cada passo a menor e a maior pressão da
malha, e um aviso diz em que parte do tempo que conta uma delas está no limite. A causa é um passo grande demais. Num choke com o jato a $`Ma = 0.5`$, com o maior número de Courant em 40 a simulação divergiu em 0.9 $`D/V_m`$ (ver 25.9); com 20 a pressão não foi cortada nenhuma vez, e acima de 20 sai um
aviso antes de simular.

**Os grãos** (ver 26.2) sentem a densidade do lugar em que estão, no arrasto, no empuxo e no gradiente de pressão, e a lei de parede usa a viscosidade cinemática de lá.

**A conferência do resultado** é a de 25.6, mais duas: a pressão da entrada, que tem de ter ficado a menos de 1 % da queda de $`P_0`$, e o maior número de Mach. Acima de 1 há um lugar em que o gás passa da velocidade do som e volta com um choque, que a malha
espalha por algumas células. Isso acontece na volta de um canto com o tubo inteiro ainda subsônico.

**Contra soluções exatas.**

- **Um bocal sem atrito**, com a mistura (60 % da massa em gás, 50 bar, 320 K), até Mach 0.97 na garganta: a entalpia total $`h + V^2/2`$ fica constante a menos de $`5\cdot10^{-5}`$ da maior $`V^2/2`$.
- **A conta em uma dimensão** num gás ideal, contra a solução de Fanno: de Mach 0.5 à velocidade do som, $`\lambda L/D`$ = 1.06906 e $`P/P^*`$ = 2.1381.
- **Um tubo com atrito** a Mach 0.58, com o solver: a queda de pressão, seção a seção, é a do atrito, pela tensão calculada na parede, mais a do fluido que acelera porque se expande, a menos de 0.2 %, e a segunda é 38 % dela. A entalpia total muda
  $`1.4\cdot10^{-4}`$ de $`V^2/2`$ (`tests/unit/test_compressivel_de_verdade.py`).
- **O som que sai**: um pulso de 5000 Pa no meio de um tubo parte-se em dois, e a entrada, onde a velocidade está dada, devolve o que chega a ela (com 4758 Pa de altura). Depois de os dois chegarem à saída sobram 218 Pa, que são a correção da
  média da entrada. Com uma pressão fixa na saída sobram 3996 Pa, e o tubo fica a soar.

### 25.9 Escoamento num choke

Código: `core/cfd/caso_tempo.py` e `em_uma_dimensao.py`.

A norma manda simular um choke no tempo (DNV-RP-O501, C.4), e aqui ele o é sempre: os jatos das janelas batem uns nos outros dentro do furo e não param quietos. O permanente (ver 25.3) corre antes, como partida, sem precisar de convergir, e daí em diante vale tudo o que está em 25.7. O fluido, as condições de contorno e a parede
são os dos outros cortes.

**Um fluido que se comprime** (ver 25.8) tem nas janelas o lugar mais apertado do corte. Na conta em uma dimensão, a da Eq. (25.14), o escoamento chega a elas sem atrito, com a energia e a entropia de antes. O jato aperta depois da quina e enche só uma parte da abertura: numa fenda de cantos vivos, com um líquido,

```math
C = \frac{\pi}{\pi+2} = 0.611, \tag{25.16}
```

da teoria das linhas de corrente livres (Kirchhoff [55]). Se a vazão por área $`\rho_m V_m \pi D^2/(4\,C A_j)`$ não cabe, com o jato apertado, a conta é a das janelas cheias; se nem assim ela cabe, o gás chega ali à velocidade do som, a vazão não passa, e a simulação não começa. Entre os dois casos sai um aviso com o que falta. Depois das janelas os
jatos entram de lado e não trazem força nenhuma ao longo do furo: entre a face do obturador, com a pressão $`P_j`$ dos jatos, e o lugar em que o furo corre cheio, à pressão $`P`$, a quantidade de movimento dá

```math
P_j = P + \frac{G^2}{\rho(P)},\qquad G = \rho_m V_m\,\frac{D^2}{(2R_i)^2}, \tag{25.17}
```

com a energia da entrada, no lado subsônico. É só de onde a simulação parte, e o aviso de antes dela: a perda de carga do choke sai da simulação.

**Uma conferência com o solver.** No choke do projeto de exemplo, com um gás de 45 kg/m³ que entra a 50 m/s e a 50 bar, a conta em uma dimensão dá ao jato apertado o número de Mach 0.50. A simulação, com 127488 células, o maior número de Courant em 20 e um começo e uma janela curtos, de 12 D/U cada um, assentou em 24.3 D/U. O maior Mach
de cada um dos 41 instantes gravados é, em média, 0.54, e o maior de todos, 0.63. A pressão cai 468 kPa, com erro de 1.6 %. Na conta de partida ela caía 759 kPa: por isso a perda de carga de um choke se tira da simulação, e não dela. Em nenhum passo o solver cortou a pressão. Com o Courant em 40 a conta
divergiu a 0.9 D/U: daí o aviso acima de 20.

**O que muda devagar.** Dentro do furo o fluido gira em volta do eixo dele, e o giro aparece e some sozinho. No mesmo choke, com o fluido do projeto de exemplo (333 kg/m³ a 15 m/s) e a janela de início, de 100 D/U, o momento angular por massa, em partes do raio
do furo vezes $`V_m`$ e em médias de 5 em 5 D/U, vai de 0.41 num sentido a 0.39 no outro. Troca de sentido várias vezes, e uma vez fica 25 D/U seguidos no mesmo. Ele guarda memória de uns 10 D/U, e o fluido leva 22.4 D/U para atravessar este corte. Uma janela da areia que não chega a várias
dessas durações apanha um momento do escoamento, e não a média; o que muda na erosão está em 26.14.

## 26 Areia e erosão por impacto do CFD

Referência: DNV-RP-O501, Apêndice C, C.2, C.3, C.4, C.6, C.8, C.9 e C.10; D-2026-12-23-2; D-2026-12-24-1; D-2026-12-24-2; D-2026-12-24-3; D-2026-12-24-4.

No escoamento da Seção 25, parado ou a mudar no tempo (ver 26.12), o programa leva uma amostra de grãos de areia, um a um, da entrada à saída, e registra cada choque com a
parede. Com a Eq. 3.1 da norma ele calcula o que cada choque tira, e mede a perda na parede. O solver só faz a malha e o escoamento: a conta dos
grãos é do programa. A areia não muda o escoamento, e um grão não vê o outro: a norma admite isso para as concentrações de uma produção de óleo e gás
(DNV-RP-O501, C.2). Nenhum coeficiente é ajustado contra um ensaio.

### 26.1 De onde os grãos partem

Código: `core/cfd/injecao_areia.py`.

A areia entra com o fluido, na mesma concentração em toda a seção. A chance de um grão partir de uma face da entrada é a parte da vazão que
passa por ela; dentro da face, o lugar é uniforme na área; e a velocidade de partida é a do fluido ali. O comprimento a montante (ver 23.3)
dá ao grão o caminho para chegar à velocidade dele.

Os diâmetros seguem a distribuição normal em volta do $`d_{50}`$ (DNV-RP-O501, C.8), com o desvio padrão $`\sigma`$ das entradas:

```math
d = d_{50} + \sigma\,\Phi^{-1}(u),\qquad 0 < u < 1, \tag{26.1}
```

com $`\Phi`$ a normal acumulada. A normal vai de menos a mais infinito, e um grão não: $`u`$ fica entre $`\Phi(-6)`$ e $`\Phi(6)`$, o que tira dois
grãos em um bilhão. Todos levam a mesma **massa** de areia, e não o mesmo número de grãos: metade da massa está de cada lado do $`d_{50}`$, que é o que
ele quer dizer numa análise granulométrica. O programa lança pelo menos 50 000 (DNV-RP-O501, C.8).

Os quatro números com que cada grão parte (a face, dois para o lugar nela, o diâmetro) não são sorteados. São os da sequência de Halton [17] nas bases 2,
3, 5 e 7, que cobre a entrada por igual, sem os montes e os buracos do acaso. Qualquer começo dela já está bem espalhado: por isso uma
rodada nova continua a sequência de onde a anterior parou, e a primeira metade dos grãos serve de estudo do número deles (ver 26.6).

### 26.2 Movimento

Código: `core/cfd/trajetoria.py`, `flutuacao.py`, `gravidade.py`, `sorteio.py`.

Cada grão é uma esfera de massa $`m_p`$ e densidade $`\rho_p`$, com a velocidade $`\mathbf u_p`$, no fluido de velocidade $`\mathbf u`$ [18]:

```math
\begin{aligned}
m_p\frac{d\mathbf u_p}{dt} &= \frac{\pi d^2}{8}\,\rho_m C_D\,\lvert\mathbf u-\mathbf u_p\rvert(\mathbf u-\mathbf u_p)
+ m_p\Big(1-\frac{\rho_m}{\rho_p}\Big)\mathbf g \\
&\quad + m_p\frac{\rho_m}{\rho_p}\frac{D\mathbf u}{Dt}
+ C_{vm}\,m_p\frac{\rho_m}{\rho_p}\Big(\frac{D\mathbf u}{Dt}-\frac{d\mathbf u_p}{dt}\Big),
\end{aligned} \tag{26.2}
```

o arrasto, o peso com o empuxo, o gradiente de pressão do escoamento e a massa virtual, com $`C_{vm} = 1/2`$, a da esfera. O coeficiente de arrasto é
o de uma esfera lisa, com o Reynolds do grão, $`Re_p = \rho_m\,\lvert\mathbf u-\mathbf u_p\rvert\,d/\mu_m`$ [19, 20]:

```math
C_D = \frac{24}{Re_p}\Big(1+\frac{Re_p^{2/3}}{6}\Big)\ \ (Re_p \le 1000),\qquad C_D = 0.424\ \ (Re_p > 1000). \tag{26.3}
```

- **A gravidade** é a normal, 9.80665 m/s². Uma rota e um riser têm o $`z`$ para cima; um componente sozinho não tem posição, e as entradas a
  dizem.
- **O passo** leva o grão por meio caminho em linha reta, calcula ali a velocidade nova, com a solução exata da Eq. (26.2) para o fluido e o arrasto
  daquele ponto, e faz com ela a outra metade. O erro cai com o quadrado do passo. Em cada um, o grão anda no máximo a fração das entradas do tamanho
  da célula em que está, contando com a velocidade que vai ganhar.
- **O caminho na malha** é contínuo: cada célula divide-se em doze tetraedros, e o grão passa de um ao outro pela face que os separa [35]. Ele não se perde.
- **A forma do grão** só entra aqui pelo arrasto da esfera.
- **Num fluido que se comprime** (ver 25.8), a $`\rho_m`$ das Eqs. (26.2) e (26.3) é a do lugar do grão, a da Eq. (25.11) com a pressão e a temperatura dali. A deriva da Eq. (26.4) ganha
  $`\sigma\,\nabla(\ln\rho_m)/(1+\tau_p/T)`$: os grãos que seguem o fluido ficam espalhados como a massa dele, mais onde ele é mais denso [53].

**A turbulência** desvia os grãos. A velocidade do fluido que um grão encontra é a média mais $`\mathbf u' = \sigma\,\mathbf s`$, com $`\sigma = \sqrt{2k/3}`$ em cada direção e
$`\mathbf s`$ sorteado pela equação de Langevin normalizada [38, 39]:

```math
\begin{aligned}
d\mathbf s &= -\frac{\mathbf s}{T}\,dt + \sqrt{\frac{2}{T}}\;d\mathbf W + \frac{\nabla\sigma}{1+\tau_p/T}\,dt, \\
T_\parallel &= \frac{T_L}{\sqrt{1+\zeta^2}},\qquad T_\perp = \frac{T_L}{\sqrt{1+4\,\zeta^2}},\qquad
T_L = \frac{\sqrt{1.5\,C_\mu}}{2}\,\frac{k}{\varepsilon},\qquad \zeta = \frac{\lvert\mathbf w\rvert}{\sigma}.
\end{aligned} \tag{26.4}
```

- **O tempo** $`T`$ é aquele em que o fluido em volta do grão se esquece do que era. Quem anda com o fluido tem o tempo $`T_L`$ dele. Quem tem uma velocidade média $`\mathbf w`$ em relação ao fluido
  atravessa os redemoinhos, e $`T`$ é mais curto: $`T_\parallel`$ na direção de $`\mathbf w`$ e $`T_\perp`$ de lado [40].
- **O espalhamento.** Um grão que segue o fluido espalha-se com o coeficiente $`\sigma^2 T_L`$, e a viscosidade turbulenta dividida por ele, o número de Schmidt, é
  $`3\,C_\mu^{1/2}/\sqrt{1.5} = 0.73`$; na região logarítmica de um tubo, a simulação direta da turbulência dá 0.84 [36].
- **A deriva**, a última parte da Eq. (26.4), com $`\tau_p`$ o tempo em que o arrasto leva o grão à velocidade do fluido, faz com que os grãos que seguem o fluido fiquem espalhados por igual, como o fluido
  [41]. Os redemoinhos sorteados um a um [21], que a versão anterior usava, não a têm, e juntam os grãos finos perto da parede sem motivo físico [42].
- **O passo** usa a solução exata da Eq. (26.4) com os valores do lugar [43]: o grão sente a média de $`\mathbf u'`$ no passo. Quem segue o fluido anda em passos de no máximo um décimo de $`T + \tau_p`$. No choque
  a parte de $`\mathbf s`$ contra a parede volta com o grão [44].

A areia pesada junta-se de verdade perto da parede: ela vem de onde a turbulência a agita e fica onde a agita menos. Onde $`\sigma`$ é igual e o caminho de parada é curto, a Eq. (26.4) dá a concentração
proporcional a $`1+\tau_p/T`$, e a conta do programa a repete.

**Cada sorteio é de um grão só**: sai do número dele na sequência e do número da vez [34], e não de uma fila. O caminho de um grão é o mesmo ao bit com
qualquer número de processos, e a conta repetida dá o mesmo resultado.

**Conferência contra o solver.** Ele também sabe levar partículas, com restituições constantes. Sem turbulência e com o mesmo ricochete, todos os grãos bateram na mesma face
da parede de uma curva nas duas contas, e 99 % deles a menos de $`2.3\times10^{-4}\,D`$ um do outro. Com o passo menor, a do solver, de primeira ordem, vai para a do programa.

### 26.3 Fluido junto da parede

Código: `core/cfd/meio_do_grao.py`, `tetraedros.py`.

O centro de um grão para a um raio da parede, $`r = d/2`$, onde o fluido já passa depressa. É esse fluido que ele tem de encontrar: uma conta que faz o centro
bater na própria parede o encontra parado ali, e num tubo deitado o grão que o peso leva ao fundo quase não sai mais do lugar. Zhang, McLaury e Shirazi [22] acharam isso
num programa comercial de CFD: sem o choque a um raio da parede e sem o perfil da velocidade junto dela, aparecem choques que não existem.

Longe da parede, cada campo varia em linha reta entre o valor do centro da célula, que é o do solver, e os dos cantos dela, as médias das células em volta. Abaixo
do centro da primeira célula, à altura $`y_c`$, vale a lei de parede de que o solver tirou a tensão ali. Com $`\nu_w`$ a viscosidade
turbulenta que ele pôs na face, que traz a rugosidade (ver 25.2),

```math
\frac{U(y)}{U(y_c)} = \min\Big[\Big(1+\frac{\nu_w}{\nu}\Big)\frac{y}{y_c},\ 1+\frac{\ln(y/y_c)}{\Lambda}\Big],\qquad
\Lambda = \frac{\kappa\,y_c^+}{1+\nu_w/\nu},\qquad y_c^+ = \frac{C_\mu^{1/4}\sqrt{k}\,y_c}{\nu}: \tag{26.5}
```

a subcamada viscosa com a tensão da face, e a região logarítmica. A parte da velocidade perpendicular à parede cai com $`y`$, e na célula do canto entre a parede de uma perna cega
e o fundo dela vale o produto das duas leis. Um grão com o raio maior que as camadas da parede e a transição (ver 24.2) não se calcula, e o programa diz isso.

**Numa quina viva**, a boca de um cone, o pé de um cordão ou o canto da boca de um tê, o fluido junto da parede vira numa distância da ordem da altura
$`\eta`$ em que o centro do grão está, muito menor que uma célula. A conta por células erra ali duas vezes, e o programa a corrige
(`core/cfd/quinas.py`, `aceleracao.py`):

- num canto da malha que está na quina, a média das células dos dois lados dá uma velocidade que aponta para dentro de uma das paredes. Cada lado fica com a média
  das células dele;
- a aceleração do fluido, $`D\mathbf u/Dt`$, de que saem as forças do gradiente de pressão e da massa virtual da Eq. (26.2), espalha-se por células
  inteiras, e o grão que passa rente é jogado contra a parede antes da quina. Num gás essas forças quase não contam. Num líquido contam.

O programa calcula a aceleração com a regra do solver e multiplica, nas duas camadas de células de cada lado da quina, a parte perpendicular à parede
que a quina lhe dá por $`\sqrt{(4\ln 2/\pi)\,\eta/L}`$, no máximo 1. O número sai do escoamento sem viscosidade que segue uma parede que vira um ângulo pequeno: à distância $`x`$
da quina, o grão ganha contra a parede a velocidade $`V\,(2/\pi)\arctan(\eta/\lvert x\rvert)`$, e o desgaste, que vai com o quadrado dela, soma
$`(4\ln 2/\pi)\,\eta V^2`$ ao longo da parede. A conta por células soma $`LV^2`$, com $`L`$ perto do comprimento de uma célula, e o fator iguala as duas. A aceleração que vem da
curvatura da própria parede não muda. Num tubo, numa curva, num duto flexível ou num riser não há quina, e a conta é a do solver.

Com isso e com a malha apertada junto das bocas (ver 24.3), o pico do exemplo é 0.0366, 0.0355 e 0.0311 mm/ton nas três malhas, da mais grossa à mais fina, com 4 a 5 % de erro
estatístico. O fluido também passa mais depressa junto de uma quina perfeita, e cada refino mostra mais um pouco disso: com células três vezes mais curtas ao longo do tubo só ali, os dois
mais grossos sobem para 0.0486 e 0.0411, com 5 e 4 % de erro estatístico. Junto de uma quina perfeita, o pico ainda depende da malha. Uma peça de verdade tem um raio na quina, que a análise não dá.

Num cordão de solda, o pico não muda com isso além do erro estatístico. Em gás, num cordão de 3 mm a 60°, ele fica no começo do cordão, do lado de onde vem o fluido, onde o grão bate a cerca de 41°: 0.0879 mm/ton com as 12
células iguais de 24.4, e 0.0878 com células dez vezes mais curtas no pé, com 4 % de erro estatístico em cada um. Em água, com grãos de 250 µm a 5 m/s, dá 0.000145 e
0.000133, com 4.3 e 4.5 %: a diferença, de 8 %, é de 1.3 vezes o erro dela.

### 26.4 Choque e perda

Código: `core/cfd/trajetoria.py`, `ricochete.py`, `impactos.py`, `erosao_impacto.py`.

O grão bate quando a superfície dele encosta na parede: o centro está a $`r`$ dela. A parede é a lisa, e não a de faces planas da malha. Num tetraedro de cantos $`\mathbf x_i`$, com as
alturas $`y_i`$ e as normais $`\mathbf n_i`$ da parede embaixo deles, a altura do ponto $`\sum\lambda_i\mathbf x_i`$ é

```math
Y = \sum_i \lambda_i\,y_i + \frac{1}{2}\sum_{i < j} \lambda_i\lambda_j\,(\mathbf n_j-\mathbf n_i)\cdot(\mathbf x_j-\mathbf x_i), \tag{26.6}
```

a altura em cima da face plana, mais o quanto a parede curva passa dela. Numa reta ela é um polinômio do segundo grau, e o instante do choque sai exato. Com $`U_n`$ e $`U_t`$ as partes da
velocidade contra a parede e ao longo dela, o grão volta com

```math
U_n' = -e_\perp U_n,\qquad U_t' = e_\parallel U_t. \tag{26.7}
```

As duas restituições vêm do **modelo do ricochete**, uma das entradas, com $`\beta = \arcsin(U_n/U)`$ o ângulo do choque, em radianos:

- **Grant e Tabakoff** [26]: em cada choque, $`e_\perp`$ e $`e_\parallel`$ são sorteados de duas normais. As médias e os desvios padrão mudam com o ângulo, com os coeficientes de
  Tabakoff e Hamed [32], os da Eq. (26.8).
  Eles mediram areia de quartzo de cerca de 0.2 mm numa liga de alumínio, a uns 76 m/s. Abaixo de 15°, onde não mediram, a perda ao longo da parede, $`1-\bar e_\parallel`$, vai com $`\tan\beta`$ a
  partir da de 15°: é a lei do atrito, e sem ela um grão que só roça a parede perderia velocidade em cada toque. Muitas publicações trocam as duas direções; de frente, a areia volta com um quinto
  da velocidade, e não com toda.
- **Forder, Thew e Harrison** [33], areia em aço AISI 4130, sem sorteio, com as da Eq. (26.9).
- **Restituições constantes**: as duas são as das entradas, em todo choque. Os valores iniciais, $`e_\perp = 0.85`$ e $`e_\parallel = 1`$, são os que a norma recomenda (DNV-RP-O501,
  C.8: a perpendicular de 0.8 a 0.9).

As médias e os desvios padrão de Grant e Tabakoff:

```math
\begin{aligned}
\bar e_\perp &= 0.993-1.76\beta+1.56\beta^2-0.49\beta^3, & s_\perp &= 2.15\beta-5.02\beta^2+4.05\beta^3-1.085\beta^4,\\
\bar e_\parallel &= 0.988-1.66\beta+2.11\beta^2-0.67\beta^3, & s_\parallel &= -0.0005+0.62\beta-0.535\beta^2+0.089\beta^3.
\end{aligned} \tag{26.8}
```

As restituições de Forder, Thew e Harrison:

```math
\begin{aligned}
e_\perp &= 0.988-0.78\beta+0.19\beta^2-0.024\beta^3+0.027\beta^4,\\
e_\parallel &= 1-0.78\beta+0.84\beta^2-0.21\beta^3+0.028\beta^4-0.022\beta^5.
\end{aligned} \tag{26.9}
```

Um sorteio que daria mais velocidade do que o grão trazia, ou que o poria através da parede, se refaz.

**A aspereza da parede** [28], zero no começo, inclina a faceta em que o grão bate: a inclinação dela em cada direção é uma normal de desvio padrão $`\tan\Delta\gamma`$, e as facetas viradas para o grão
recebem mais choques, na razão da área que ele vê. O ricochete é o do modelo, com o ângulo na faceta. Sommerfeld e Huber mediram $`\Delta\gamma = 3.7°`$ com quartzo de 100 µm em aço sem
acabamento, e 2.6° em aço polido. Os desvios da Eq. (26.8) já trazem a aspereza da chapa em que foram medidos.

**Quem escorrega.** O grão que o peso ou uma curva apertam contra a parede dá saltos cada vez menores, infinitos num tempo que acaba, e daí em diante anda encostado nela. Se cada contato dessa conta
fosse um choque, a perda dependeria do tamanho do passo. Por isso o contato depois de um salto que não afasta o grão da parede mais que o vão entre ela e a face plana da malha, ou mais que um centésimo do raio
dele, só lhe tira a velocidade contra a parede: não gasta, e não freia. O mesmo vale para um contato com menos de 0.1°. Numa volta de 96 faces o vão é de 0.00027 do diâmetro do tubo, e cai com o quadrado do número
delas. O grão volta a bater quando a parede vira mais de 1° entre um contato e o outro, como na boca de um cone. Numa parede áspera ninguém escorrega: cada contato o joga para cima.

O choque do grão $`p`$, com a velocidade $`U`$ e o ângulo $`\alpha`$ de antes dele em relação à parede média, tira o volume de parede

```math
w = \frac{K\,U^n F(\alpha)}{\rho_t\,N}, \tag{26.10}
```

por quilo de areia lançada, com $`N`$ os grãos lançados: é a Eq. 3.1 da norma, como ela recomenda para o CFD (DNV-RP-O501, C.9), com o $`K`$, o $`n`$, a $`\rho_t`$ e a $`F(\alpha)`$ da análise de
base (ver 6.1 e 6.2). O fator de geometria da base não entra: a geometria está na conta. Outro material não pede outra simulação, porque os
choques são os mesmos.

### 26.5 Medida num disco

Código: `core/cfd/disco_erosao.py`, `pontos_erosao.py`.

A erosão numa face é a dos choques que caem nela. Com faces menores ela é de menos choques, e o maior valor da parede cresce sem parar com o
refino, por acaso. A norma pede para olhar um ponto quente numa extensão de pelo menos 10 % da medida que governa a geometria (DNV-RP-O501, C.10). Aqui, a erosão num
ponto $`x`$ da parede é a média no disco de raio $`r`$ em volta dele, de diâmetro $`0.1\,D`$ no começo:

```math
\bar E(x) = \frac{1}{A(x)}\sum_{\lvert x_i-x\rvert\le r} w_i,\qquad A(x) = \int_{\lvert y-x\rvert\le r} dA(y), \tag{26.11}
```

com $`x_i`$ o lugar exato de cada choque e $`A`$ a área da parede dentro do disco, que numa parede curva ou perto de uma quina não é $`\pi r^2`$. A
conta não depende de como as faces cortam a parede.

O **erro estatístico** sai de cada grão, com todos os choques dele no disco: com $`X_p`$ a soma dos $`w_i/A`$ do grão $`p`$, o desvio padrão da
soma de $`N`$ grãos independentes é

```math
s = \sqrt{\sum_p X_p^2 - \frac{1}{N}\Big(\sum_p X_p\Big)^2}. \tag{26.12}
```

A sequência de Halton espalha a partida dos grãos melhor que o acaso, mas daí em diante a turbulência e o ricochete de cada um são sorteados, e a conta de grãos independentes confere. No ensaio E-1, a dispersão entre
20 blocos seguidos e iguais de uma rodada de 50 000 grãos foi 0.99 do erro calculado, na média quadrática de 60 lugares onde a erosão é pelo menos metade do pico.

Um **ponto quente** é uma face cuja erosão no disco é a maior de todas a até meio diâmetro dela. Ficam os cinco maiores, e só os que têm pelo menos
um décimo do primeiro. De cada um, o programa dá o que a norma manda perguntar (DNV-RP-O501, C.10): se vem de choques isolados (a parte da erosão que um
grão só tirou), se é impacto direto ou areia que raspa (o ângulo e a velocidade médios, pesados por $`w`$) e quanto vem de grãos que ainda
não tinham batido no alvo.

A razão para o modelo empírico usa a $`E_{L,m}`$ da análise de base, com o fator de geometria dela, e só se dá nos pontos do alvo.

### 26.6 Número de grãos

Código: `core/cfd/estudo_particulas.py`, `execucao/simular_areia.py`.

O pico com as primeiras $`N/32`$, $`N/16`$, …, $`N/2`$ e $`N`$ partículas é o estudo que a norma pede (DNV-RP-O501, C.8), e não custa outra simulação. O
pico **assentou** quando o erro estatístico dele não passa do limite das entradas, 5 % no começo, e o pico com a metade dos grãos difere do
de todos em até duas vezes isso. Enquanto ele não assenta, o programa lança outra rodada, até o máximo das entradas.

Uma rodada acaba quando todos os grãos dela saíram. Um que não sai, preso num canto sem escoamento, segue-se por 30 tempos de travessia, e um aviso diz
quantos ficaram.

### 26.7 Estudo de malha

Código: `core/cfd/estudo_malha.py`, `execucao/estudar_malha.py`.

A norma diz que ele é indispensável, com alturas diferentes da primeira célula (DNV-RP-O501, C.3): há casos em que a erosão depende muito da
malha perto da parede, sobretudo quando a primeira célula e o grão são da mesma ordem (DNV-RP-O501, C.6). O programa repete a conta inteira em duas
malhas mais grossas que a da análise. Em cada uma, os tamanhos das células e a altura da primeira são os da anterior vezes as razões das
entradas, 1.5 e 1.5 no começo, e o crescimento das camadas passa de $`g`$ a $`g^{1.5}`$: as três são a mesma malha com outro passo.

Com $`\varphi_1`$, $`\varphi_2`$ e $`\varphi_3`$ os picos da mais fina para a mais grossa, $`N_i`$ as células, $`r_{21} = (N_1/N_2)^{1/3}`$ e $`r_{32} = (N_2/N_3)^{1/3}`$, a conta é a de Roache [23], na
forma de Celik e outros [24]:

```math
\begin{aligned}
q &= \frac{1}{\ln r_{21}}\left\lvert \ln\frac{\varphi_3-\varphi_2}{\varphi_2-\varphi_1} + \ln\frac{r_{21}^q-1}{r_{32}^q-1}\right\rvert, \\
\varphi_{ext} &= \frac{r_{21}^q\varphi_1-\varphi_2}{r_{21}^q-1},\qquad
I = \frac{5}{4}\,\frac{1}{r_{21}^q-1}\left\lvert\frac{\varphi_2-\varphi_1}{\varphi_1}\right\rvert,
\end{aligned} \tag{26.13}
```

a ordem aparente, o valor para onde o pico vai e a incerteza da malha da análise. Ela só vale quando os três vão para o mesmo lado e cada vez
menos, $`0 < (\varphi_2-\varphi_1)/(\varphi_3-\varphi_2) < 1`$. Nos outros casos, e quando a primeira célula muda de outro jeito que os tamanhos, o programa dá a dispersão,
o maior pico menos o menor, sobre o da análise. Uma diferença entre as duas malhas mais finas menor que duas vezes o erro estatístico das duas
juntas não se distingue do acaso, e ele diz isso. Quando nenhuma das três se distingue, nenhum aviso sai: ao pico faltam partículas, e não células.

### 26.8 Corrida e registro

Código: `execucao/simular_areia.py`, `levar_graos.py`, `core/cfd/lancamento.py`, `erosao_disco.py`, `trajetorias.py`.

- **Vários processos** levam os grãos, cada um com uma parte da sequência. Todos leem o escoamento dos mesmos arquivos: a memória não cresce com o número deles.
- **O que fica no disco**, na pasta `erosao` do caso: os choques de cada rodada, o mapa, as trajetórias e o registro com os números. Duas
  impressões digitais (SHA-256) dizem de quem ele é: uma dos choques, com o escoamento, a areia, o ricochete, a aspereza, a dispersão, o passo e a gravidade; outra da
  medida, com o material e o disco. Quando só a segunda muda, basta medir de novo.
- **As trajetórias** são as dos primeiros duzentos grãos da sequência, numa corrida à parte. Para o desenho, saem os pontos a menos de $`0.002\,D`$ da
  reta entre os que ficam [25]. Nenhuma conta as usa.
- **A erosão só vale com o escoamento em que os grãos andaram**: simular o escoamento de novo a apaga.

### 26.9 Quanto as entradas pesam

A Tabela 9 muda uma entrada de cada vez no ensaio E-1 da norma (Tabela 3). Para as dezenove contas caberem no tempo, o corte tem $`8\,D`$ de tubo antes da
curva, e não os $`72\,D`$ que o grão pede (ver 23.3), e cada linha é uma malha só: os números valem uns contra os outros, e não contra o ensaio. As seis linhas
que começam por «constantes» partem da terceira, a do modelo de restituições constantes.

Tabela 9 — O pico do ensaio E-1 com uma entrada mudada de cada vez

| o que muda | pico [mm/ton] | erro estatístico | diferença | do primeiro choque |
|---|---:|---:|---:|---:|
| as entradas de início | 0.219 | 2.1 % | — | 36 % |
| ricochete de Forder | 0.268 | 2.0 % | +22 % | 34 % |
| restituições constantes, 0.85 e 1 | 0.349 | 1.8 % | +59 % | 27 % |
| constantes, 0.9 ao longo da parede | 0.264 | 2.1 % | +20 % | 35 % |
| constantes, 0.8 ao longo da parede | 0.213 | 2.5 % | −3 % | 48 % |
| constantes, 0.6 ao longo da parede | 0.170 | 2.2 % | −22 % | 50 % |
| constantes, 0.9 perpendicular | 0.340 | 1.9 % | +55 % | 27 % |
| constantes, 0.8 perpendicular | 0.359 | 1.8 % | +64 % | 26 % |
| constantes, 0.5 perpendicular | 0.401 | 2.2 % | +83 % | 20 % |
| aspereza de 2.6° | 0.220 | 2.1 % | 0 % | 37 % |
| aspereza de 3.7° | 0.204 | 2.2 % | −7 % | 40 % |
| primeira célula de $`1.09\,d_{50}`$ | 0.216 | 2.2 % | −2 % | 41 % |
| primeira célula de $`3.63\,d_{50}`$ | 0.213 | 2.1 % | −3 % | 34 % |
| primeira célula de $`9.99\,d_{50}`$ | 0.217 | 2.1 % | −1 % | 39 % |
| disco da média de 0.2 $`D`$ | 0.176 | 1.2 % | −20 % | 44 % |
| disco da média de 0.3 $`D`$ | 0.149 | 0.9 % | −32 % | 51 % |
| sem a dispersão pela turbulência | 0.220 | 2.1 % | 0 % | 40 % |
| todos os grãos com o $`d_{50}`$ | 0.220 | 2.1 % | 0 % | 37 % |
| passo de 0.1 da célula | 0.218 | 2.1 % | −1 % | 35 % |

- **O modelo de ricochete é a entrada que mais pesa.** Com o de Forder o pico sobe 22 %, e com as restituições constantes, 59 %. Quase dois terços do pico vêm de
  grãos que já tinham batido na curva, e cada choque leva a eles a velocidade que o anterior deixou.
- **No modelo constante, a restituição ao longo da parede pesa mais que a perpendicular.** De 1 para 0.9, 0.8 e 0.6, o pico cai 24 %, 39 % e 51 %. A perpendicular
  muda-o em 3 % dentro da faixa da norma, de 0.8 a 0.9, e com 0.5 sobe-o 15 %.
- **A aspereza da parede pesa pouco neste caso:** a de 2.6° não muda o pico, e a de 3.7° baixa-o 7 %, pouco mais que o erro estatístico da diferença, de 3 %.
- **A altura da primeira célula não muda o pico**, de um quinto do grão a dez grãos: a diferença cabe no erro estatístico.
- **O disco da média** é parte da definição do resultado: maior, ele junta ao pico a parede em volta, que perde menos.
- A turbulência, o espalhamento dos diâmetros e o passo não mudam o pico além do erro estatístico neste caso. Num grão menor ou num líquido, a turbulência
  pode pesar mais.

### 26.10 Validação

Cada ensaio medido passou pela cadeia inteira do programa: a malha, o escoamento, 50 000 partículas e o estudo de malha, com as entradas de
início e sem ajustar nenhuma. A posição é a do ensaio: no E-1 o tubo desce de um choke; no E-2 há mais de $`30\,D`$ de tubo em pé, sem dizer o
sentido, e aqui o fluido sobe; os outros da norma não dizem a posição, e ficam deitados. Ao lado dos da norma entram dois conjuntos publicados, os dois com ar num
cotovelo de raio $`1.5\,D`$: o de Solnordal e outros [27], em alumínio, e o de Vieira e outros [30], em aço 316, com os ensaios de Kesana que eles
citam. A Tabela 10 traz todos.

Tabela 10 — O CFD contra os ensaios medidos, os picos em mm/ton

| ensaio | medido | fórmula / medido | CFD | CFD / medido | malhas mais grossas | incerteza | célula / $`d_{50}`$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| E-1 | 0.208 | 1.23 | 0.192 ± 3.1 % | 0.92 | 0.187 · 0.179 | 3 % | 0.182 |
| E-2 | 0.0804 | 2.12 | 0.168 ± 3.3 % | **2.08** | 0.163 · 0.162 | (3 %) | 3.90 |
| E-4, caso 5 | 2.80 | 1.20 | 3.71 ± 3.7 % | 1.32 | 3.76 · 3.40 | (10 %) | 0.306 |
| E-4, caso 8 | 8.00 | 0.47 | 3.85 ± 4.3 % | **0.48** | 3.78 · 3.56 | 1 % | 0.320 |
| Solnordal [27], 80 m/s, 184 µm | 5.25 | 2.92 | 9.92 ± 2.9 % | 1.89 | 9.83 · 9.21 | < 1 % | 2.55 |
| Vieira [30], 11 m/s, 150 µm | 0.0705 | 0.02 | 0.0283 ± 3.5 % | **0.40** | 0.0271 · 0.0261 | (8 %) | 17.9 |
| Vieira [30], 15 m/s, 150 µm | 0.153 | 0.02 | 0.0666 ± 3.3 % | **0.44** | 0.0668 · 0.0614 | (8 %) | 13.6 |
| Vieira [30], 23 m/s, 150 µm | 0.386 | 1.22 | 0.241 ± 3.3 % | 0.62 | 0.215 · 0.209 | (13 %) | 9.27 |
| Vieira [30], 27 m/s, 150 µm | 0.719 | 0.99 | 0.365 ± 3.2 % | 0.51 | 0.349 · 0.327 | 6 % | 8.02 |
| Vieira [30], 27 m/s, 300 µm | 1.39 | 0.51 | 0.375 ± 3.1 % | **0.27** | 0.346 · 0.332 | (11 %) | 4.01 |
| Kesana [30], 19 m/s, 150 µm | 0.476 | 0.08 | 0.0946 ± 1.7 % | **0.20** | 0.0984 · 0.123 | < 1 % | 11.0 |
| Kesana [30], 29 m/s, 150 µm | 0.683 | 1.26 | 0.442 ± 1.8 % | 0.65 | 0.414 · 0.454 | (9 %) | 7.52 |
| Kesana [30], 33 m/s, 150 µm | 1.20 | 1.00 | 0.665 ± 1.8 % | 0.55 | 0.677 · 0.686 | (3 %) | 6.70 |
| Kesana [30], 34 m/s, 150 µm | 1.76 | 0.74 | 0.732 ± 1.9 % | **0.42** | 0.712 · 0.759 | (6 %) | 6.52 |

«Fórmula» é a da análise de base, «CFD» é o pico na malha mais fina, com o erro estatístico, e «célula» é a altura da primeira. As razões em negrito saem do fator 2. A incerteza é a da malha; quando
as três malhas não vão para um valor, vem no lugar dela a dispersão das três, entre parênteses (ver 26.7). Em quatro dos ensaios (o de Solnordal, os de Vieira a 11 e a 15 m/s e o de Kesana a 19 m/s) o resíduo da
pressão parou entre 0.003 e 0.007, acima do limite de 25.4, com a queda de pressão e a tensão no alvo paradas a menos de 0.11 %.

A Tabela 11 repete a conta com cada modelo de ricochete da Eq. (26.7), na malha mais fina e com 20 000 partículas; as colunas com «3.7°» têm a aspereza de um aço sem acabamento.

Tabela 11 — O CFD dividido pelo medido, com cada modelo de ricochete

| ensaio | Grant e Tabakoff | Forder | constantes | Forder, 3.7° | constantes, 3.7° |
|---|---:|---:|---:|---:|---:|
| E-1 | 0.92 | 1.01 | 1.38 | 1.43 | 1.60 |
| E-2 | **2.08** | **2.67** | **4.10** | **2.84** | **3.32** |
| E-4, caso 5 | 1.32 | 1.62 | 1.89 | **2.14** | **2.17** |
| E-4, caso 8 | **0.48** | 0.64 | 0.82 | 0.86 | 0.91 |
| Solnordal [27], 80 m/s, 184 µm | 1.89 | **2.34** | **3.37** | **2.12** | **2.74** |
| Vieira [30], 11 m/s, 150 µm | **0.40** | **0.496** | 0.69 | 0.72 | 0.79 |
| Vieira [30], 15 m/s, 150 µm | **0.44** | 0.58 | 0.81 | 0.80 | 0.90 |
| Vieira [30], 23 m/s, 150 µm | 0.62 | 0.80 | 1.11 | 0.92 | 1.11 |
| Vieira [30], 27 m/s, 150 µm | 0.51 | 0.64 | 0.92 | 0.81 | 0.90 |
| Vieira [30], 27 m/s, 300 µm | **0.27** | **0.34** | **0.496** | **0.25** | **0.32** |
| Kesana [30], 19 m/s, 150 µm | **0.20** | **0.25** | **0.015** | **0.46** | 0.57 |
| Kesana [30], 29 m/s, 150 µm | 0.65 | 0.71 | **0.16** | 0.88 | 1.13 |
| Kesana [30], 33 m/s, 150 µm | 0.55 | 0.60 | **0.20** | 0.71 | 0.90 |
| Kesana [30], 34 m/s, 150 µm | **0.42** | **0.45** | **0.16** | 0.56 | 0.63 |
| média geométrica | 0.61 | 0.74 | 0.59 | 0.91 | 1.06 |
| dentro do fator 2 | 7/14 | 8/14 | 7/14 | 9/14 | 10/14 |

- **7 dos 14 ensaios saem dentro do fator 2, e o CFD vai de 0.20 a 2.08 vezes o medido, com média geométrica de 0.61; as fórmulas da norma, nos mesmos ensaios, vão de 0.019 a
  2.92 vezes, com média de 0.51 e 8 dentro.** O critério é o fator 2, o que a norma admite como possível de alcançar num CFD de erosão (C.10). O que separa as duas é o espalhamento: em volta da
  média geométrica de cada uma, o CFD erra por um fator de 1.9, e as fórmulas, de 4.8.
- **Em 11 dos 14 o CFD dá menos que o medido, e a causa mais provável é a equação da erosão.** Vieira e outros fizeram estas contas com outro programa e, entre outras, com a equação da norma e o
  ricochete de Grant e Tabakoff [30]. Nos nove ensaios deles que estão na tabela, o CFD deles dá de 0.28 a 0.62 vezes o medido, e este, de 0.20 a 0.65: a razão entre as duas contas vai de 0.72 a 1.28,
  com média geométrica de 1.06. O escoamento, as trajetórias e o ricochete das duas concordam. O que falta às duas é um K e um n para a areia e o aço deles: com uma equação tirada de ensaios diretos
  com esse par, o mesmo CFD deles passa do medido, em média, em 50 %. Quem tem um ensaio da sua areia com o seu material pode pô-lo na análise de base (ver 14).
- **A areia mais afiada gasta mais, e a equação não o sabe.** A 27 m/s, a areia de 300 µm de Vieira e outros gastou 1.9 vezes o que a de 150 µm, e eles põem a diferença na forma dos grãos, mais afiados
  [30]. Na conta, as duas gastam quase o mesmo, 0.375 e 0.365 mm/ton: a Eq. 3.1 não tem a forma nem o tamanho do grão. O próprio ensaio também se espalha: três repetições com 300 µm a 15 m/s foram de 0.276 a
  0.394 mm/ton.
- **Num tubo comprido e deitado, a areia chega pelo fundo.** Nos ensaios de Kesana a conta tem mais de $`110\,D`$ de tubo antes do cotovelo, e mais de 99 % da areia chega pelo fundo dele, a 0.47 vez a velocidade do ar no
  ensaio mais lento e a 0.60 a 0.64 vez nos outros. O CFD dá 0.20 vez o medido no mais lento e de 0.42 a 0.65 nos outros, e o programa avisa (ver 26.11).
- **Os três que passam do medido** são o E-2, o de Solnordal e o caso 5 da Tabela E-4, com 43 %, 47 % e 61 % do pico vindo de grãos que já tinham batido na curva. No E-2 a areia pesa no fluido, 0.21 kg por kg
  de ar: os choques entre os grãos, que a conta não tem, baixam o pico (ver 26.11).
- **A velocidade de partida conta num tubo curto.** No ensaio de Solnordal a areia vem de um tubo de 0.2 m, em que o ar anda a 21 m/s, e tem $`25.8\,D`$ para
  acelerar antes do cotovelo, pouco para um grão de 184 µm. O programa solta os grãos com a velocidade do fluido, e eles batem a 69 m/s; numa conta à
  parte, com eles soltos a 21 m/s, batem a 62 m/s, e o pico cai de 1.89 para 1.32 vezes o medido.
- **Com gás leve e devagar, o CFD não tem o desconto do tamanho do grão** da fórmula das curvas (ver 12.4): nos ensaios de 11 e 15 m/s com 150 µm, a fórmula dá
  cerca de 50 vezes menos que o medido, e o CFD, 0.40 e 0.44 vez ele.
- **Entre os três modelos de ricochete, o de Forder ficou um pouco mais perto destes ensaios.** Com as restituições constantes, o CFD vai de 0.015 a 4.10 vezes o medido, com 7 dentro do
  fator 2: elas carregam demais a parede onde a curva junta a areia, e não a levantam do fundo de um tubo deitado. Com o ricochete de Forder, vai de 0.25 a 2.67, com 8 dentro e média
  geométrica de 0.74, contra 7 e 0.61 com o de Grant e Tabakoff, e dá mais erosão que este em todos os 14. O programa começa com o de Grant e Tabakoff porque é o que traz o acaso medido de cada
  choque, uma escolha feita antes desta comparação; trocá-lo por causa dela seria ajustar a conta aos ensaios. Quem quer o lado da segurança corre os dois e fica com o maior.
- **Com a aspereza de um aço sem acabamento, os outros dois modelos ficam mais perto um do outro e dos ensaios.** Com 3.7° [28], o CFD com as restituições constantes vai de 0.32 a 3.32 vezes o medido, com 10 dentro
  do fator 2 e média geométrica de 1.06; com o ricochete de Forder, de 0.25 a 2.84, com 9 dentro e 0.91. A maior diferença entre os dois cai de 17 vezes, com a parede lisa, para 1.3. Ela pesa mais num tubo comprido
  e deitado: cada choque sai para um lado, e a areia não fica no fundo. Nos ensaios de Kesana, a parte dela que chega ao cotovelo por ali cai de mais de 99 % para 7 a 18 %, e as constantes passam de 0.015 a 0.20
  vezes o medido para 0.57 a 1.13. A tabela não tem o modelo de Grant e Tabakoff com ela, porque os desvios que eles mediram já trazem a da chapa deles: somar outra contava-a duas vezes. Num tubo de aço sem acabamento,
  corra também com um dos outros dois e esta aspereza, e fique com o maior.
- **Um acerto aqui não prova cada parte da conta.** Um ricochete que carregue demais a parede e uma equação que tire de menos escondem-se um ao outro.

Nenhuma entrada mudou por causa destes ensaios.

**Uma sonda.** O ensaio 0 da Tabela E-5 é o de uma sonda com a ponta a 45°, num tubo de 97.8 mm que desce, com gás a 29.3 m/s e areia de 280 µm: 0.15 mm/ton medido, e 0.151 pela fórmula. Ele não diz o diâmetro da
haste, até onde ela entrava nem quanto tubo reto havia antes dela. A conta supõe uma haste de 12.7 mm com a ponta no eixo do tubo, e dois comprimentos antes dela. A Tabela 12 traz a perda média na face da ponta (ver 26.13).

Tabela 12 — A média na face da ponta de uma sonda contra o ensaio medido, em mm/ton

| tubo antes da ponta | células | CFD | CFD / medido | captura |
|---:|---:|---:|---:|---:|
| $`8\,D`$ | 174548 | 0.228 ± 3.1 % | 1.52 | 1.21 |
| $`71\,D`$ | 501176 | 0.115 ± 4.4 % | 0.77 | 0.62 |
| $`71\,D`$ | 839784 | 0.0980 ± 4.7 % | 0.65 | 0.53 |
| $`71\,D`$ | 2262420 | 0.108 ± 4.5 % | 0.72 | 0.58 |

- **O tubo antes da ponta pesa mais que a malha.** De $`8\,D`$ para $`71\,D`$ a perda cai à metade: no tubo comprido chega menos areia ao eixo, onde a ponta está, e a captura diz quanto. O ensaio não dá este comprimento,
  e por isso não se sabe qual dos dois está mais perto dele.
- **As três malhas do tubo comprido diferem em até 15 %**, um pouco mais do que o acaso dos grãos explica.
- **O escoamento no tempo não muda a perda aqui**: com $`8\,D`$ antes da ponta e menos tubo depois dela do que na tabela (163712 células), 0.224 ± 3.1 %, contra 0.231 ± 3.1 % no permanente da mesma malha.
- **De 0.65 a 1.52 vezes o medido, dentro do fator 2.** É um ensaio só, com duas medidas supostas: mostra a ordem de grandeza, e não uma margem de erro.

### 26.11 O que a conta não inclui

- A parede não muda de forma enquanto se gasta. Uma perda grande muda o escoamento e os choques, e a taxa deixa de valer. A conta que segue a parede gasta é a da Seção 28.
- Os grãos não se quebram nem ficam mais redondos no caminho. Num choke, em que eles batem depressa e muitas vezes, a norma avisa que isso acontece (DNV-RP-O501, C.3), e o programa repete-o.
- **O ricochete é o que mais falta saber.** Os dois modelos medidos vêm de poucos pares de areia e metal, com a parede nova e seca [32, 33]; a sua areia e a sua parede podem dar outros. O que
  ele pesa está em 26.9 e 26.10, e o programa avisa quando mais de metade do pico vem de grãos que já tinham batido no alvo.
- **Num líquido, o filme entre o grão e a parede amortece o choque**, e a conta não o inclui. Com $`St = \rho_p\,U\,d/(9\mu_m)`$, uma esfera não volta da parede com $`St`$ abaixo de uns 10, e só acima de uns quinhentos volta
  perto do que voltaria no ar [37]. Um grão de 250 µm a 5 m/s em água tem $`St`$ perto de 370.
- **A areia que escorrega encostada na parede não gasta nada nesta conta.** A Eq. 3.1 da norma é a de choques: um ângulo zero não tira nada. A abrasão de quem raspa fica de fora, e onde quase toda a areia corre pelo
  fundo de um tubo deitado a conta dá menos que um ensaio (ver 26.10). O programa conta os grãos que entram no alvo pelo quarto de baixo da seção, menos os que entram pelo de cima, e avisa quando eles passam de metade
  dos lançados (`core/cfd/areia_no_fundo.py`). Quanto o ricochete os levanta do fundo muda com o modelo e com a aspereza [31].
- **A turbulência tem a mesma força nas três direções**, a da energia $`k`$ do modelo do escoamento. Junto de uma parede a de verdade é mais fraca na direção dela, e a areia fina bate um pouco menos do que na conta [42]. A
  parte dessa turbulência nas forças de pressão e da massa virtual, que num líquido pesa mais do que num gás, também fica de fora; a das oscilações que o escoamento no tempo mostra entra (ver 26.12).
- Os grãos não batem uns nos outros nem mudam o escoamento. Num cotovelo, isso não muda o pico com 0.013 kg de areia por kg de fluido, e o pico cai cerca de 23 %
  com 0.25 [29]. O programa avisa quando a areia passa de 0.1 kg por kg de fluido.
- Um fluido só: com gás e líquido separados no tubo, a areia vai por outro caminho. Também ficam de fora a sustentação que o fluido faz num grão que passa rente à
  parede e a rotação dele.

### 26.12 Grãos num escoamento que muda

Código: `core/cfd/trajetoria_no_tempo.py`, `erro_da_janela.py`, `execucao/meio_gravado.py`.

Com o escoamento no tempo (ver 25.7), o movimento, o choque e a medida são os mesmos, com os campos do instante em que cada grão está. Entre dois quadros gravados, a um tempo $`\Delta`$ um do outro, todo campo varia em
linha reta, também a turbulência e a lei de parede. A aceleração do fluido (ver 26.2) ganha a parte que muda no tempo:

```math
\frac{D\mathbf u}{Dt} = \frac{\partial\mathbf u}{\partial t}+\mathbf u\cdot\nabla\mathbf u,\qquad \Big(\frac{\partial\mathbf u}{\partial t}\Big)_k = \frac{\mathbf u_{k+1}-\mathbf u_{k-1}}{2\,\Delta}, \tag{26.14}
```

e, nas pontas da janela, a diferença para o quadro vizinho.

A areia entra o tempo todo: os instantes de partida cobrem a janela por igual, pela sequência de Weyl [48] de passo $`\sqrt2-1`$. Um grão que chega ao fim da janela sem ter saído do domínio volta ao começo dela, porque a janela é um pedaço
de um escoamento que se repete em média.

**O erro da janela.** Os grãos que partem juntos encontram os mesmos redemoinhos, e lançar mais deles na mesma janela não tira esse erro. O programa corta a janela em dez pedaços iguais e mede o pico que cada
um dá, o dos grãos que partiram nele, $`x_1 \dots x_B`$ com $`B = 10`$. O erro da média deles, em partes dela, é

```math
s_J = \frac{1}{\bar x}\sqrt{\frac{\sum_j(x_j-\bar x)^2}{B\,(B-1)}}, \tag{26.15}
```

e já traz o acaso dos grãos. O que é do escoamento é o que sobra depois de tirar dele o erro estatístico do pico, $`s`$ (ver 26.5):

```math
s_E = \sqrt{\max(s_J^2-s^2,\ 0)}. \tag{26.16}
```

Quando $`s_E`$ passa do erro pedido para o pico e de $`s`$, um aviso manda aumentar a janela. O segundo limite existe porque $`s_J`$, com dez pedaços, também tem um acaso, de um quarto dele para mais ou para menos: num escoamento que não
mudasse, o aviso sairia uma vez em cada trinta. Um redemoinho que dure mais que um pedaço faz dois seguidos se parecerem, e o erro de verdade é então maior que este. Num choke foi de duas a três vezes e meia maior
(ver 26.14), e a janela sozinha não o mostra: ali o programa avisa pelo tamanho dela.

**Contra o que se sabe.** Num fluido que acelera por igual em toda parte, a trajetória de um grão entre os quadros segue a solução exata; num escoamento gravado que não muda, os choques são os do permanente
(`tests/unit/test_cfd_trajetoria_no_tempo.py`, `test_execucao_areia_no_tempo.py`).

**No tê de perna cega curta** (ver 25.7), com 20 000 grãos de quartzo de 0.28 mm em gás a 29.3 m/s:

- no permanente que não assentou, o pico é de 0.699 mm/ton, com erro de 4 %, e 99 % dele vêm de grãos que já tinham ricocheteado; 89 dos grãos não chegam a sair do domínio;
- no escoamento no tempo, o pico é de 0.183 mm/ton, com erro de 8 %, noutro lugar da parede, e 89 % dele vêm do primeiro choque; todos os grãos saem. A média na parede do alvo cai de 0.030 para 0.018 mm/ton;
- com os quadros a 0.4 e a 0.8 $`D/V_m`$ em vez de 0.2, o pico é de 0.179 e 0.187 mm/ton, no mesmo lugar: a diferença cabe no erro.

As iterações de um permanente que não assenta não são instantes do escoamento, e a erosão numa delas pode sair muito longe da do escoamento que muda: aqui, quase quatro vezes acima.

### 26.13 Perda na ponta de uma sonda

Código: `core/cfd/erosao_na_ponta.py`.

Uma sonda mede a perda do elemento inteiro, a face da ponta (ver 23.5), e é também a face inteira que a fórmula da norma usa (ver 12.7). O número que se compara com os dois é a média nela, e não o pico num disco:

```math
\bar E_h = \frac{1}{A_h}\sum_{x_i \in \text{ponta}} w_i, \tag{26.17}
```

com $`w_i`$ o de cada choque (ver 26.4), $`A_h`$ a da Eq. (23.13) e o erro estatístico da Eq. (26.12). A **captura** diz quantos grãos chegam à face, contra os $`n_0`$ que a veriam com a areia espalhada por igual na seção e a correr em linha reta, que é a hipótese da norma:

```math
C_h = \frac{n}{n_0},\qquad n_0 = N\,\frac{\pi r^2\tan\alpha}{\pi D^2/4}, \tag{26.18}
```

com $`n`$ os grãos, dos $`N`$ lançados, que bateram nela ao menos uma vez. Abaixo de 1, o fluido desvia os grãos em volta da haste, ou a areia corre mais junto da parede; acima, ela vem mais no meio do tubo. O mapa, os pontos de maior erosão e o estudo de malha continuam a valer, na haste inteira.

**A parede da haste é exata para o grão**: a distância e a normal são as do sólido da Eq. (23.12), e não as das faces planas da malha.

### 26.14 Erosão em cada parte de um choke

Código: `core/cfd/erosao_por_parte.py` e `core/cfd/choke/superficies.py`.

A parede do alvo de um choke tem partes que se trocam em separado: o pedaço da linha de entrada, o corpo (com o piso e o teto da galeria), a gaiola por fora, as janelas, o obturador e o furo. De cada uma o programa dá a maior das médias num disco com o meio nela (ver 26.5), a média nela inteira, $`\sum w_i`$ sobre a área dela, e o número de choques. Perto de
uma quina, o disco também apanha a parte vizinha.

- A fórmula da galeria (ver 12.9) é para o corpo e a gaiola por fora: só essas duas partes se comparam com ela. Para as outras a norma não tem fórmula.
- Uma guarnição costuma ser de um material mais duro que o do corpo. A conta usa em todas as partes o material da análise de base; com outro, corra outra análise.

**Quanto tempo a areia precisa de andar.** O choke do projeto de exemplo simulou-se em dois computadores, com o mesmo programa e a mesma malha: num, em 4 processos, com a janela de início, de 100 D/U; no outro, em 10 processos, com uma de 300 D/U e o dobro dos grãos. As duas vieram depois de um
começo de uns 50 D/U. Em média o escoamento é o mesmo: a queda de pressão é de 302 e de 309 kPa, com erros de 2.5 % e de 2.0 %. A Tabela 13 traz o maior valor de três partes, com a areia na janela toda e só em cada pedaço dela.

Tabela 13 — O maior valor em três partes do choke do projeto de exemplo, em mm/ton, em janelas de vários tamanhos

| a janela | obturador | furo | janelas |
|---|---:|---:|---:|
| 300 D/U | 0.157 | 0.099 | 0.040 |
| cada terço dela, 100 D/U | 0.188, 0.153 e 0.134 | 0.083, 0.122 e 0.117 | 0.039, 0.045 e 0.060 |
| a do outro computador, 100 D/U | 0.129 | 0.097 | 0.044 |
| cada sexto da de 300 D/U, 50 D/U | 0.119 a 0.194 | 0.056 a 0.215 | 0.033 a 0.100 |
| cada pedaço dela de 25 D/U | 0.106 a 0.233 | 0.064 a 0.253 | 0.031 a 0.110 |
| cada pedaço dela de 12.5 D/U | 0.122 a 0.236 | 0.053 a 0.441 | 0.031 a 0.172 |

- **Cem D/U não chegam para o pico.** As quatro janelas desse tamanho dão ao obturador de 0.129 a 0.188 mm/ton, com um desvio padrão de 18 % da média. O erro que o programa mede entre os pedaços de uma janela (ver 26.12) não o diz: era de 8.4 % na de um computador e de 5.0 % na primeira do
  outro, simulada sozinha. Cada janela é uma amostra do acaso, e com quatro delas esse desvio só se sabe a uns 40 % dele.
- **O pico lembra-se do que passou por muito tempo.** No lugar dele, o desvio padrão de um pedaço para outro é de 28 % com 12.5 D/U, 23 % com 25, 20 % com 50 e 18 % com 100. Se cada pedaço não dependesse do anterior, ele cairia à metade de cada vez que o pedaço fica quatro vezes maior.
- **Com 300 D/U sobram uns 10 %**: os 18 % divididos por $`\sqrt3`$, como se os três terços não dependessem uns dos outros. O programa mede 6.5 % nessa janela. Abaixo dos 300 D/U um aviso di-lo ao preparar a análise.
- **Num pedaço curto, o pico cai numa peça ou noutra.** Em 13 dos 24 pedaços de 12.5 D/U, e em 4 dos 6 de 50, o furo perde mais que o obturador; em nenhum dos quatro de 100.
- **Só o obturador perde no mesmo lugar.** Em todos os pedaços de 50 D/U ou mais o maior valor dele está na borda do meio da janela de trás, num trecho de 13 mm. No furo ele anda pela parede toda, de um pedaço para outro.
- **Um pedaço tem menos grãos, e o maior de vários valores incertos tende a sair maior.** Por isso as linhas de baixo passam da de cima. O erro estatístico, que só conta os grãos, é de 2.5 % no pico da janela de 300 D/U e de 3.5 % no da de 100.

**Os grãos nestas células.** As trajetórias correm em tetraedros, como em 26.2. Uma célula fina e torcida, encostada numa parede curva, pode ter o centro do lado de fora de uma das faces, e um tetraedro sairia do avesso. Ali o vértice comum deles deixa de ser o centro: anda para dentro até ver todas as
faces pelo lado certo, pelo método da relaxação de Agmon [56], e o campo nele é o do centro mais o gradiente vezes o desvio. Se nem assim serve, a malha é recusada.

## 27 Equações do usuário

Referência: D-2026-12-25-3.

O usuário escreve uma expressão com as variáveis de uma simulação, e o programa calcula-a em cada ponto. Código: `core/equacoes/` (a linguagem, que não sabe o que é um tubo nem uma malha) e `core/cfd/variaveis/` (as variáveis, lidas do que
o solver gravou).

### 27.1 Leitura e conferência

Um leitor próprio transforma o texto numa árvore. Ele só entende números, nomes da lista, as quatro operações, a potência, as comparações, `and`, `or`, `not` e as funções da lista: um projeto recebido de outra pessoa traz equações, e nada do
que elas digam se executa como programa. A ordem das contas é a de sempre; $`-a^2`$ é $`-(a^2)`$, e $`a^{b^c}`$ é $`a^{(b^c)}`$.

Antes de qualquer dado, cada pedaço da árvore tem três coisas conferidas:

- **A dimensão**, os expoentes de quilograma, metro, segundo e kelvin, em frações exatas. Só se somam e se comparam valores da mesma, e um logaritmo ou um seno pedem um número sem dimensão. Uma velocidade elevada a 2.6 tem o expoente 13/5, sem
  arredondamento. O expoente de um valor com dimensão tem de ser um número exato, senão não se sabe a do resultado. A constante $`K`$ do material tem a dimensão $`(\text{m/s})^{-n}`$, com o $`n`$ dele.
- **Se é um número, um vetor ou um sim ou não.**
- **Os lugares em que tem valor**: as células, a parede, as bocas, a curva das iterações, a do tempo e os instantes gravados. Uma expressão vale na interseção dos lugares das variáveis dela, e é daí que sai se ela é um desenho, uma curva ou um
  número. Vazia, a equação é recusada: um resíduo e a tensão na parede não se encontram em lugar nenhum.

A conta faz-se no SI, em precisão dupla. Uma divisão por zero, a raiz de um negativo ou o logaritmo de zero dão um ponto sem valor, que segue sem valor até ao fim, também dentro de um `if`; uma média de uma região com um ponto desses não tem valor.

### 27.2 De onde vêm os valores

- **Numa célula**, o que o solver gravou nela. A pressão `p` conta-se da média na saída, sem o peso da coluna de fluido, como nos desenhos.
- **Num ponto da parede**, o que o solver gravou na face; onde ele não grava nenhum, o da célula encostada, a condição de gradiente zero dele. A velocidade na parede é zero. A tensão `tau_w` é a que o fluido faz na parede, a do solver com o sinal trocado.
- **Numa curva**, o que o solver mede a cada iteração ou a cada passo.
- **O escoamento no tempo**: um desenho de um instante sai do quadro dele. Os outros valores são os do permanente de que ele partiu, e a tela diz isso.

### 27.3 Gradiente

`grad`, `div` e `curl` só se calculam no escoamento permanente. O gradiente numa célula $`c`$ é o de mínimos quadrados sobre as vizinhas e, na borda, sobre os centros das faces, com o peso do inverso do quadrado da distância:

```math
\mathbf g_c = \Big(\sum_j\mathbf e_j\mathbf e_j^{\mathsf T}\Big)^{-1}\sum_j\mathbf e_j\,\frac{\varphi_j-\varphi_c}{\lvert\mathbf d_j\rvert},\qquad \mathbf e_j = \frac{\mathbf d_j}{\lvert\mathbf d_j\rvert}, \tag{27.1}
```

com $`\mathbf d_j`$ do centro da célula ao da vizinha. Um campo que varia a direito sai exato em qualquer malha. O de Gauss, que o solver usa na conta dele, erra o de um campo assim nas células tortas: nas malhas do projeto de exemplo, de 15 a 33 % na
pior de cada cem. Numa face da parede, com $`\mathbf d`$ do centro da célula ao da face e $`\mathbf n`$ a normal, o gradiente fica com a parte que corre ao longo dela e troca a que a atravessa:

```math
\mathbf g = \mathbf g_c+\mathbf n\,\frac{\varphi_f-\varphi_c-\mathbf g_c\cdot\mathbf d}{\mathbf n\cdot\mathbf d}. \tag{27.2}
```

### 27.4 Regiões e sequências

`average` é $`\sum w f/\sum w`$ e `integral`, $`\sum w f`$, com $`w`$ o volume de cada célula ou a área de cada face. As funções no tempo são a média e o desvio com o peso de cada linha,

```math
\bar f = \frac{\sum_i w_i f_i}{\sum_i w_i},\qquad s_f = \sqrt{\frac{\sum_i w_i\,(f_i-\bar f)^2}{\sum_i w_i}}. \tag{27.3}
```

- **Nas iterações**, cada uma pesa 1.
- **No tempo**, numa curva, o peso é a duração que a linha representa, metade do passo antes dela e metade do de depois, e as contas começam onde as do programa começam, depois do começo que não conta (ver 25.7).
- **Num desenho dos instantes**, todos os quadros da janela valem o mesmo, porque saem a intervalos iguais. Eles não cabem juntos na memória: a média e o desvio somam-se um quadro de cada vez, pela conta de Welford [58], e uma função dentro de outra pede
  mais uma passagem pelos quadros. O desvio é o de cada célula, no tempo; num corte, o valor de cada quadrilátero é a média das duas células que se encostam nele.

## 28 Parede que recua com a erosão

Referência: DNV-RP-O501, Apêndice C, C.3; D6 do plano do CFD; D-2026-12-25-4.

A norma diz que se pode mudar a geometria com a perda acumulada, que isso custa muito e que a forma parada serve na maioria dos casos (C.3). O programa faz isso a pedido, em etapas. Em cada uma, a geometria é uma só; no fim dela a parede recua o que a areia lhe
tirou, e a etapa seguinte refaz o escoamento e a areia na forma nova. É a maneira de costume de juntar a erosão com uma malha que se deforma [59, 60, 61]. Código: `core/cfd/recuo.py`, `execucao/recuar.py`.

### 28.1 Etapas

A velocidade com que um lugar da parede recua é a perda dele por quilo de areia, a média no disco em volta (ver 26.5), vezes a vazão de areia da análise de base, que é sempre a mesma: $`r = E_{L,m}\,\dot m_p`$. Ela fica parada durante a etapa, e a parede anda
$`r\,\Delta t`$. É o método de Euler explícito, e o erro dele cai na proporção do tamanho das etapas.

- **O tamanho de cada uma** sai do número delas, $`\Delta t = T/N`$, ou do maior recuo que se deixa numa, em alturas $`h_1`$ da primeira célula: o que falta até $`T`$ divide-se então em partes iguais, as menos que caibam em $`\Delta t\cdot\max r\le\lambda\,h_1`$.
- **O erro das etapas.** Com $`r_k`$ a taxa do lugar mais fundo na etapa $`k`$, o programa compara o que somou, $`\sum r_k\Delta t_k`$, com a regra do trapézio, em que a taxa varia em linha reta de uma etapa para a outra; a do fim da última não se calculou, e vale a reta das
  duas últimas. A diferença, em partes da profundidade, vai para os resultados, e um aviso sai acima de 10 %.
- **O começo do corte não recua.** O trecho de que a entrada copia o escoamento (ver 23.3) tem de ter a mesma seção nas duas pontas. A parede fica no lugar até ao plano copiado, e o recuo cresce de zero ao inteiro no diâmetro seguinte.
- **A vida sem o recuo** é a de sempre, a espessura dividida pela maior taxa da parede de projeto (ver 18.2).

### 28.2 Movimento da parede

Código: `core/cfd/deformacao.py`.

Cada face perde $`\delta_f`$ na normal dela. Um ponto da parede é de várias faces, e o que se pede a ele é que o plano de cada uma ande o que ela gastou, $`\mathbf n_f\cdot\mathbf x = \delta_f`$. A solução é a de mínimos quadrados, com o ângulo $`w_f`$ do canto de cada
face por peso, escrita nos autovetores $`\mathbf e_i`$ de $`A`$, de autovalor $`\lambda_i`$:

```math
A = \sum_f w_f\,\mathbf n_f\mathbf n_f^{\mathsf T},\quad\mathbf b = \sum_f w_f\,\delta_f\,\mathbf n_f,\qquad\mathbf x = \sum_i\frac{\mathbf e_i\cdot\mathbf b}{\lambda_i}\,\mathbf e_i,\quad\text{com }\lambda_i>\lambda_1\tan^2\!\frac{45°}{2}. \tag{28.1}
```

Numa parede lisa só sobra o primeiro autovetor, a normal, e o ponto anda por ela a média das profundidades. Numa quina, dois planos do mesmo peso com o ângulo $`\theta`$ entre as normais têm $`\lambda_2/\lambda_1 = \tan^2(\theta/2)`$: acima de 45° cada parede recua o que
ela gastou, e a quina continua uma quina. É a maneira de Jiao [62] mover uma superfície pelos planos das faces dela, que ali pesam pela área; com o ângulo, uma face grande não esconde o plano de uma pequena ao lado.

**O fundo de uma cova.** As médias nos pontos alisam o que se pede, e uma face no fundo de uma cova de poucas faces andaria menos do que gastou. O programa mede quanto cada face andou, soma a falta ao que pede e repete, duas vezes, sem nunca pedir menos que
zero (a iteração de van Cittert [63]). O que mesmo assim a malha não mostra não se perde: soma-se à profundidade (ver 28.4).

### 28.3 Pontos de dentro

Código: `core/cfd/molas.py`.

Os pontos de dentro da malha acompanham a parede por uma rede de molas, uma em cada aresta, com a rigidez do inverso do quadrado do comprimento dela. O deslocamento $`\mathbf u`$ de cada ponto solto é o do equilíbrio,

```math
\sum_b\frac{\mathbf u_b-\mathbf u_a}{\ell_{ab}^2} = 0, \tag{28.2}
```

e acha-se pelos gradientes conjugados. As arestas curtas são duras: as células finas junto da parede andam inteiras com ela, e quem cede são as compridas, no meio do tubo. Batina [64] usa $`1/\ell`$; numa cova funda e estreita, com $`1/\ell`$ as arestas ao longo da
parede puxam as camadas finas para fora dela, e as células cruzam-se. Um ponto da boca de saída só anda no plano dela, e um ponto da parede ainda escorrega ao longo dela.

As células são sempre as mesmas, com os mesmos números, e o recuo conta-se sempre da malha de projeto. Por isso cada campo passa de uma etapa para a outra célula por célula, e o escoamento da etapa parte do da anterior. A malha nova é conferida duas vezes antes de se
simular nela: o corte em tetraedros das trajetórias (ver 26.14) e o verificador do solver. Uma que não passa acaba a conta ali, com o motivo.

### 28.4 Profundidade e furo

Código: `core/cfd/profundidade.py`, `solido.py`.

A profundidade de um lugar é a distância da parede gasta à de projeto, pelo ponto mais perto dos triângulos dela [65], mais a parte que a malha não mostrou. Somar o que cada face perdeu daria outro número onde a parede gasta ficou inclinada. Quando a malha mostra menos
de 90 % da maior profundidade, um aviso diz que o escoamento foi refeito numa cova mais rasa que a da conta.

A parede fura quando a profundidade chega à espessura $`t`$ dada: a do tubo, a do fundo de uma perna cega e a do corpo de um choke. O instante acha-se dentro da etapa. Uma peça que o escoamento cerca, como a haste de uma sonda, gasta-se dos dois lados: de cada face o
programa segue o metal que há em frente a ela, $`L = (\mathbf y-\mathbf x)\cdot\mathbf n`$, com $`\mathbf y`$ o lugar da outra parede que a normal encontra, e ela acaba quando o primeiro $`L`$ chega a zero.

### 28.5 Conferência

- **Uma parede que recua por igual** fica onde devia, no pior ponto, a menos de $`4\times10^{-16}`$ do recuo num tubo reto, $`5.3\times10^{-4}`$ numa redução e $`2.3\times10^{-3}`$ numa curva. Num tê o pior ponto erra 1.3 %, e só 6 faces passam de 1 %; na haste de uma sonda, 12 %, em 32 faces do pé e da beira da ponta.
- **Uma cova de 0.2 D**, com as células do alvo de início: a malha mostra 95 % dela, e a profundidade, com o que falta somado, sai a $`10^{-7}`$ da pedida.
- **A mesma conta parada e continuada** dá os mesmos números, porque os deslocamentos de cada etapa se guardam.
- **No exemplo do manual do usuário**, uma curva de 522 240 células em quatro etapas, a malha mostrou de 97 % a 99 % da maior profundidade e continuou boa: o maior ângulo de não ortogonalidade foi de 24.1° na primeira etapa a 24.7° na última. O erro estatístico do pico ficou entre
  3.1 % e 4.1 % em todas.
- O que 26.9 e 26.10 dizem da erosão calculada vale em cada etapa: o recuo segue a taxa do CFD, com os erros dela.

### 28.6 O que a conta não inclui

- **A resistência do tubo.** Uma parede fina pode romper pela pressão antes de furar. A espessura mínima que aguenta a pressão é de outra conta.
- Uma cova mais estreita que umas poucas células do alvo, ou uma parede que se dobra sobre si mesma, acabam a conta. O programa não refaz a malha sobre a superfície gasta.
- A aspereza da parede gasta é a da entrada, a mesma em todas as etapas, e a vazão de areia também.
- A saída fica onde a análise a pôs: se a forma nova traz refluxo, um aviso diz, e o comprimento a jusante aumenta-se na análise.

## 29 Camadas do duto flexível

Referência: API RP 17B, Tabela 1 (o que cada camada é); D7 do plano do CFD; D-2026-12-25-5.

Cada camada da seção (ver 16.4) pode ter os dados do fabricante, por forma: a tira intertravada, a capa extrudada, os fios, os perfis e as fitas. Nenhum entra na conta da erosão da norma. Servem às contas e aos desenhos, e os da carcaça, à malha exata
(ver 30). Um dado que falta não é um erro: só não se calcula o que depende dele. Código: `core/geometria/camadas/`.

### 29.1 Hélices

Código: `core/geometria/camadas/helice.py`, `medidas.py`.

Desenrolado, o cilindro do diâmetro médio $`D_m`$ de uma camada é uma faixa de largura $`\pi D_m`$, e $`n`$ peças iguais lado a lado são $`n`$ retas paralelas nela, com o ângulo $`\varphi`$ do eixo do duto. Com $`L`$ o avanço de uma volta de uma mesma peça e $`b`$
a largura dela,

```math
\tan\varphi = \frac{\pi D_m}{L},\qquad v = \frac{\pi D_m\cos\varphi}{n} = \frac{L\mathop{\mathrm{sen}}\varphi}{n},\qquad F = \frac{b}{v}, \tag{29.1}
```

com $`v`$ o vão, a distância na perpendicular entre o meio de uma e o da vizinha, e $`F`$ a parte da volta que elas ocupam. $`D_m`$ é o do meio da espessura da camada; o de cada ply, o do meio da parte dele, com as partes iguais.

- **Dois dados do mesmo ângulo** têm de bater a 0.1°: o ângulo e o avanço ou, numa fita, a largura com a sobreposição, que dão o vão. Fora disso a camada é recusada; dentro, vale o avanço, que se mede com mais algarismos.
- **Fios** que não cabem na volta ($`b>v`$) são recusados. **Perfis** que se intertravam são mais largos que o vão; a diferença, com a folga, é o trespasse das abas, que não passa da metade do perfil.
- **Fitas**: a sobreposição é o que sobra da largura além do vão. A espessura média de um ply é a da fita vezes $`b/v`$; a maior, a da fita vezes o menor inteiro que não é menor que $`b/v`$. A espessura da camada fica entre a de uma fita em cada ply e a
  maior; fora disso, um aviso.
- **Fibras**: as de uma fita unidirecional fazem com o eixo do duto o ângulo do ply mais o delas com o eixo da fita, entre −90° e 90°; as de um tecido plano, esse e o que está a 90° dele.

### 29.2 Tira da carcaça

Código: `core/geometria/camadas/tira.py`.

No corte normal à tira, em milímetros, $`x`$ anda ao longo do duto e $`y`$ do furo para fora, com $`y=0`$ no menor diâmetro interno. Cada tira é um S deitado: um trecho reto na face de dentro, a alma que sobe, um trecho reto por fora e, em cada ponta, um
gancho que volta por dentro da vizinha. É a forma das carcaças de uma tira só, com as dobras em arco de círculo, como a descrevem uma patente do processo [66], a análise por elementos finitos de Gomes [67] e os ensaios de Belfroid e outros [68]. Com a
altura $`H`$ da camada, a espessura $`t`$ da tira, os raios por dentro das dobras $`r_g`$, $`r_a`$ e $`r_f`$ e o ângulo $`\alpha`$ da alma com o eixo,

```math
\begin{aligned}
d &= H-t,\quad R_g = r_g+t,\quad R_a = r_a+t,\\
\ell &= \frac{d-(R_a+r_f)(1-\cos\alpha)}{\mathop{\mathrm{sen}}\alpha},\quad a_c = p-g-R_g-R_a\tan\frac{\alpha}{2},
\end{aligned} \tag{29.2}
```

em que $`d`$ é a profundidade do vão, $`\ell`$ o pedaço reto da alma, $`a_c`$ o da face de dentro, $`g`$ a folga e $`p = P\mathop{\mathrm{sen}}\varphi_h`$ o passo $`P`$ no corte normal, com $`\varphi_h`$ o ângulo da hélice.

- **A folga** $`g`$ é a abertura do vão na face de dentro, do ponto em que a alma, prolongada, a corta até ao gancho da tira seguinte. Com a alma radial, é a largura do vão. Não pode ser menor que a do gancho encostado na alma,
  $`g_c = (R_g+(d-R_g)\cos\alpha)/\mathop{\mathrm{sen}}\alpha-R_g`$.
- **O gancho encosta por cima no fundo do vão**: é o que prende uma tira na outra. Entre os dois fica um bico sem altura.
- **O que o fluido não molha só se desenha.** O trecho de fora tem o comprimento que deixa, do lado da capa, a mesma folga do lado do furo, e os braços dos ganchos saem da largura da tira, que dobrar não muda na linha do meio da espessura.

### 29.3 Desenhos

Código: `core/geometria/camadas/secoes.py`, `corte_camadas.py`, `camadas_3d.py`.

A forma de uma peça é a do corte normal a ela. Desenrolada a camada, com $`s`$ em volta do duto e $`z`$ ao longo dele, a peça que gira para o lado $`\sigma`$ ($`+1`$ à direita) tem $`x = z\mathop{\mathrm{sen}}\varphi-\sigma s\cos\varphi`$. Um corte por um plano com o
eixo do duto mostra-a em $`z = x/\mathop{\mathrm{sen}}\varphi`$, e um corte transversal, em $`s = \sigma(z\mathop{\mathrm{sen}}\varphi-x)/\cos\varphi`$: por isso um fio de armadura aparece mais largo na seção do que é. Em 3D, a forma anda pela hélice, a cada poucos
graus de volta, e cada camada acaba antes da que está por dentro dela. Os cantos dos perfis e das fitas saem vivos. De um perfil em C ou em T, de que a camada não tem as medidas da forma, desenha-se o vão que ele ocupa.

## 30 Carcaça exata na malha do CFD

Referência: DNV-RP-O501, 4.11 (o fator de geometria da carcaça); D7 do plano do CFD; D-2026-12-25-6.

Sem ela, a parede da malha de um flexível é um furo liso com o menor diâmetro interno, e a borda da tira, onde a areia tira mais, não existe. Com ela, as tiras entram na malha com a forma de 29.2, em hélice, pela linha de centro do duto (Figura 7). Código:
`core/cfd/carcaca/`, `core/cfd/caso_carcaca.py`.

![Figura 7 — As células entre duas tiras da Preparação de CFD 6, cortadas pelo eixo](../capturas/pt/cfd_carcaca_malha_corte.png)

### 30.1 Tiras numa linha de centro qualquer

Código: `core/cfd/carcaca/lugar.py`, `passo.py`.

Cada tira é rígida e acompanha a linha de centro. No ângulo $`\psi`$ em volta do duto, o corte dela está no plano que passa pelo eixo, com a origem no lugar $`s_t`$ da linha de centro $`\mathbf C`$:

```math
\mathbf P(x,y) = \mathbf C(s_t)+\frac{x-x_t}{\mathop{\mathrm{sen}}\varphi_h}\,\mathbf t(s_t)+\Big(\frac D2+y\Big)\,\mathbf e_r(s_t,\psi),\qquad s_t = s_0+q\,P\pm\frac{E\,P\,\psi}{2\pi}, \tag{30.1}
```

com $`x_t`$ o meio da tira, $`q`$ o número dela, $`E`$ quantas vão lado a lado e o sinal pelo sentido da hélice. Num duto reto os vãos são todos iguais. Numa curva de raio $`R_c`$, a distância de uma tira à seguinte é a da linha de centro vezes
$`1+(D/2)\cos\psi/R_c`$: o vão abre no extradorso e fecha no intradorso.

**A folga é conferida em toda a volta e em todo o corte.** Fora de $`[g_{\min}, g_{\max}]`$, que são dados da tira, esse raio ou esse passo não são os de uma carcaça inteira, e a malha é recusada, com o lugar e a folga. A conta é de geometria. Quanto cada vão
abre num duto de verdade depende da rigidez de todas as camadas e do atrito entre elas, e isso o programa não calcula: quem tem o resultado de uma análise dessas dá-o na tabela do passo.

**O passo ao longo do duto** é $`P(s)`$, linear entre os lugares dados e constante fora deles. Quantas tiras há de um lugar a outro é a integral de $`1/P`$, e em cada pedaço, com $`P = P_i+b\,x`$,

```math
N-N_i = \frac{\ln(1+b\,x/P_i)}{b},\qquad x = \frac{P_i\,(e^{b(N-N_i)}-1)}{b}. \tag{30.2}
```

### 30.2 Células

Código: `core/cfd/carcaca/linha.py`, `vao.py`, `molde.py`, `enrolado.py`, `projeto.py`.

A malha é do programa: um corte de um passo, em quadriláteros, enrolado em hélice no lugar dos anéis de fora da malha do tubo (ver 24.2). Cada ponto da parede está na superfície exata, e as dobras da tira são arcos. Um gerador que corta cubos por uma
superfície de triângulos arredonda justamente a borda que se quer ver.

- **O tamanho das faces** nas tiras é dado em graus do arco de fora do gancho.
- **As camadas junto da parede** são as da malha do tubo até um quinto do que for menor, a abertura ou a profundidade do vão. Se nem duas cabem, a primeira célula encolhe.
- **A boca do vão** fica onde o maior círculo que cabe entre as duas tiras as toca com 60° entre as tangentes: ali a camada da parede passa da face de dentro para o vão, e três quadriláteros se encontram com os cantos iguais.
- **O bico** entre o gancho e o fundo não tem altura. A malha acaba nele onde a abertura é a maior de duas: a que o gancho deixa a 30° do ponto em que encosta e a de 1.5 vez o maior grão. Um grão que mesmo assim não passe é recusado.
- **Em volta do duto** o número de faces é um múltiplo de 8 e das colunas de uma volta da hélice, para as linhas da malha se encontrarem depois de cada volta. O encontro com o miolo do tubo, que continua em discos planos, salta de uma estação a cada poucos
  passos, e as faces do salto cortam-se pela diagonal, em dois triângulos.
- **Nas duas pontas do corte** a parede é um furo liso, e ao longo de um passo ela passa à carcaça. O vão entre as tiras começa e acaba ali, numa parede sem espessura.

**A parede e o metal nos desenhos** (`core/cfd/carcaca/tiras_no_plano.py`; D-2026-12-26-1, a confirmar pelo dono). Em volta do duto a malha segue a hélice por cordas, tantas quantas as faces de uma volta. A seção desenha a parede exata: cada ponto $`(x, y)`$ do
perfil anda pela hélice da Eq. (30.1), e está no plano da seção, de centro $`\mathbf C`$ e normal $`\mathbf t`$, no ângulo $`\psi`$ em que $`(\mathbf P(x,y;\psi)-\mathbf C)\cdot\mathbf t = 0`$, que se acha pelo método de Newton. Uma volta na seção é por isso $`E`$ passos no perfil. O metal é o
polígono inteiro da tira (ver 29.2), levado ao plano da mesma maneira, e no corte pelo eixo é o próprio perfil, no lugar de cada tira. Nada disto entra na malha nem numa conta. Numa curva tão fechada que um ponto do perfil passe mais de uma vez no plano, a parede
que se desenha é a da malha, sem o metal.

### 30.3 Escoamento

As condições de contorno e a numérica são as de 25. O plano que a entrada copia fica dentro da carcaça, e o escoamento que chega ao alvo já é o de um duto com ela.

**O fator de atrito** não sai da tensão na parede: o escoamento também empurra as tiras, e no fundo do vão volta para trás. Sai da queda da pressão média entre duas estações do trecho antes do alvo, separadas por um número inteiro de tiras a um
comprimento $`L`$ uma da outra, com $`G=\rho U`$ e o que a aceleração do fluido leva:

```math
\lambda = \Big[(p_1-p_2)-G^2\Big(\frac1{\rho_2}-\frac1{\rho_1}\Big)\Big]\frac{2D\rho}{G^2L}. \tag{30.3}
```

O programa mostra-o ao lado do de Colebrook com a rugosidade equivalente da regra prática, $`\varepsilon = D/250`$ (API RP 17B), que é a mesma para qualquer forma de tira. A diferença diz-se sem aviso. Na Preparação de CFD 6 do projeto de exemplo são 0.0347 e 0.0284.

O $`y^+`$ das conferências é o da face de dentro das tiras. Dentro do vão a velocidade junto da parede é pequena, e o fluido volta para trás: a lei de parede não é a de lá, e a tensão que ela dá também não.
As faces que fecham o vão nas duas pontas do corte não são parede do duto: o desenho do $`y^+`$ deixa-as sem cor, e uma equação do usuário (ver 27) não as conta como parede.

### 30.4 Grão junto da tira

Código: `core/cfd/carcaca/paredes.py`.

As trajetórias são as de 26. O que muda é a parede: o grão encontra a tira exata, e não as faces planas da malha. No plano que passa pelo ponto e pelo eixo, as cotas dele no corte da tira dão a distância $`d`$ à linha molhada e a normal dela,
$`(n_x,n_y)`$. A superfície é essa linha levada pela hélice. Ao dar a volta, o pé anda ao longo de

```math
\mathbf T = A\,\big[(1-\rho\,\mathbf k\cdot\mathbf e_r)\,\mathbf t+z\,\mathbf k\big]+\rho\,\mathbf e_\psi, \tag{30.4}
```

com $`A`$ o avanço da hélice por radiano, $`\rho`$ o raio do pé, $`z`$ a distância dele ao lugar da tira e $`\mathbf k`$ a curvatura da linha de centro. A distância não muda quando se anda por $`\mathbf T`$, e daí saem a normal e a distância da superfície:

```math
\mathbf m = n_x\mathop{\mathrm{sen}}\varphi_h\,\mathbf t+n_y\,\mathbf e_r,\qquad\mathbf g = \mathbf m-\frac{\mathbf m\cdot\mathbf T}{\mathbf T\cdot\mathbf e_\psi}\,\mathbf e_\psi,\qquad
\mathbf n = \frac{\mathbf g}{\lVert\mathbf g\rVert},\qquad h = \frac d{\lVert\mathbf g\rVert}. \tag{30.5}
```

Contra a superfície procurada ponto a ponto, a distância sai a menos de $`10^{-3}`$ do raio do grão, e a normal, a menos de 0.2°.

**Entre dois passos em volta a face da malha é uma corda**, e a parede exata passa dela $`\frac D2(1-\cos\frac\pi n)`$, com $`n`$ faces em volta. Onde a corda passa para dentro do fluido, o choque é nela. Numa dobra de raio pequeno isso muda o ângulo de impacto:
com 16 faces em volta, 95 % dos choques nas dobras têm o ângulo a menos de 12° do exato; com 24, a menos de 6°. As faces planas ficam a menos de 2°. A malha de início tem muito mais faces em volta que isso.

### 30.5 Disco, partes e fator de geometria

Código: `core/cfd/disco_erosao.py`, `core/cfd/carcaca/disco_do_duto.py`, `parede_carcaca.py`, `fator.py`.

- **O disco** em que a erosão se mede (ver 26.5) tem $`4R\mathop{\mathrm{sen}}(\theta/4)`$ de diâmetro, com $`R`$ o raio de fora e $`\theta`$ o giro da dobra que olha para o escoamento: com o centro no meio do arco dela, ele acaba nas duas pontas. Um maior apanha a
  parede ao lado, e um aviso diz quanto.
- **As partes** da tira são o gancho, a face de dentro, a dobra para a alma, a alma e o fundo do vão. De cada uma sai a maior erosão num disco e a média, no alvo. Um ponto de maior erosão numa tira fora dele também diz a parte, com um aviso: a malha das tiras é a mesma no corte inteiro, mas o modelo de curva só calcula o alvo.
- **O fator de geometria** da análise de erosão é $`GF\ge2`$, sobre o modelo de curva (ver 12.8). O do CFD é $`GF_\text{CFD} = E_\text{CFD}/(E_\text{modelo}/GF)`$, com $`E_\text{CFD}`$ a maior erosão nas tiras do alvo. **Ele depende do disco**: a perda junta-se numa faixa estreita da
  borda, e um disco maior mistura-a com a parede ao lado. Saem por isso dois. O do disco de $`0.1\,D`$, o de sempre (ver 26.5), compara-se com o modelo de curva, que é o de uma parede lisa, e com um CFD de furo liso. O do disco da tira mostra quanto a borda perde. Os dois levam a diferença entre o CFD e o modelo de curva num
  furo liso; a mesma análise sem a carcaça exata separa as duas.

### 30.6 Conferência

- **As células** passaram no verificador do solver em 13 variantes: as duas mãos da hélice, a alma ou o gancho de frente para o escoamento, uma e duas tiras lado a lado, um passo que muda ao longo do duto, uma curva, uma primeira célula fina e um canto quase vivo. A maior não
  ortogonalidade fica entre 50.7° e 56.0°, e a distorção, abaixo de 1.4 (os limites do solver são 70° e 4). O volume da malha é o do furo mais o dos vãos.
- **A parede** confere-se contra uma hélice escrita à parte, sem nada em comum com a da malha: os pontos dela, a distância e a normal que o grão usa e a área de cada parte da tira.
- **A queda de pressão** da (30.3) confere-se contra um campo escrito por extenso, também com um gás que se expande.

**A Preparação de CFD 6 do projeto de exemplo**, numa curva de 45° de um duto de 50.8 mm com raio de 10 diâmetros, tem 2 070 601 células. O mesmo corte sem a carcaça exata, com um furo liso, tem 151 392. A Tabela 14 traz a perda em cada parte da tira, e a Tabela 15, a maior erosão no alvo em discos de tamanhos diferentes, com os mesmos choques.

Tabela 14 — A erosão em cada parte da tira na Preparação de CFD 6, no disco da tira

| parte | a maior, em mm/ton | a média, em mm/ton | choques |
|---|---:|---:|---:|
| gancho | 0.756 | 0.0216 | 183632 |
| face de dentro | 0.452 | 0.0095 | 169801 |
| dobra para a alma | 0.046 | $`4.4\times10^{-5}`$ | 420 |
| alma | $`6.9\times10^{-5}`$ | $`1.3\times10^{-7}`$ | 105 |
| fundo do vão | $`1.5\times10^{-5}`$ | $`3.5\times10^{-8}`$ | 58 |

Tabela 15 — A maior erosão no alvo da Preparação de CFD 6, com o disco cada vez maior

| disco | em diâmetros do duto | a maior, em mm/ton | erro | fator de geometria |
|---|---:|---:|---:|---:|
| 0.918 mm | 0.018 D | 1.221 | 7.0 % | 9.91 |
| 1.837 mm (o da tira) | 0.036 D | 0.756 | 4.3 % | 6.14 |
| 3.048 mm | 0.060 D | 0.481 | 3.3 % | 3.90 |
| 5.080 mm (o de sempre) | 0.100 D | 0.315 | 2.3 % | 2.56 |
| 10.160 mm | 0.200 D | 0.153 | 1.5 % | 1.24 |

- **No furo liso o CFD e o modelo de curva concordam**: a maior erosão do CFD é de 0.129 mm/ton, com erro de 3.5 %, contra 0.123 do modelo sem o fator da carcaça. O que se vê com a carcaça é dela.
- **Com um disco de um décimo do diâmetro o fator de geometria é de 2.56**, onde a análise de erosão usa 2, o menor que a referência admite. Contra o CFD do furo liso, no mesmo disco, são 2.44 vezes. A Tabela 15 mostra por que ele se diz sempre com o disco: os mesmos choques dão um fator de 9.91 num disco de 0.918 mm e de 1.24 num de 10.160 mm.
- **O pico está na volta do gancho**, do lado da tira que recebe o escoamento, no extradorso, 0.7 mm depois do fim da curva: são 0.772 mm/ton no disco da tira, contra 0.756 no alvo. É onde o acha outro CFD publicado de uma curva de duto flexível, com outra tira, outra areia e outro gás [69]: na borda de cada tira que olha para o escoamento. Os valores não se comparam.
- **Quase todo o pico vem de ricochetes**: 98 % da erosão dele é de grãos que já tinham batido no alvo, e o programa avisa. Com o modelo de ricochete de Forder no lugar do de Grant e Tabakoff, no mesmo escoamento e com 100 000 grãos, o pico passa a 1.001 mm/ton (erro de 4.8 %), e o fator no disco de um décimo do diâmetro, a 3.16. O lugar é o mesmo. Em 26.9 está o que o ricochete pesa noutros casos.
- **O que isto não prova.** A erosão numa carcaça não foi comparada com ensaio nenhum, e o exemplo é uma tira só, com medidas de exemplo. O fator pelo CFD serve para comparar tiras, passos e condições; o da análise de erosão continua a ser o que o usuário põe lá.

### 30.7 O que a conta não inclui

- **A deformação das tiras e o atrito entre as camadas.** A abertura dos vãos é a da geometria, ou a que o usuário dá.
- **A folga entre o gancho e o fundo.** Numa carcaça de verdade os dois encostam em alguns lugares e deixam frestas noutros; aqui encostam em todos, e o fluido não passa da carcaça para trás.
- **As cristas** que muitas tiras têm nas pontas, que ficam do lado de fora.
- **A parede que recua** (ver 28): a tira tem décimos de milímetro de raio, e o recuo muda a forma dela inteira.

## Anexo A (informativo) Matriz de rastreio

Cada equação da norma que o programa usa → a função que a calcula → a régua que a refaz à mão com as constantes
literais da norma (tolerância relativa $`10^{-12}`$): a Tabela A.1 para as equações, a Tabela A.2 para as tabelas, as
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
| areia que não acompanha o fluido na curva | `core.dnv.componentes.curva.avisos_da_correcao` | `tests/unit/test_parada_grao.py::test_o_aviso_onde_a_formula_desconta_uma_areia_que_bate` |
| distância de parada do grão | `core.dnv.parada_grao.distancia` | `tests/unit/test_parada_grao.py::test_a_distancia_e_a_da_integral` |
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
| fluido e modelo de turbulência | `core.cfd.fluido.do_caso` | `tests/unit/test_cfd_escoamento.py::test_o_modelo_pelo_reynolds` |
| número de Mach da mistura | `core.cfd.fluido.mach` | `tests/unit/test_cfd_escoamento.py::test_o_mach_da_mistura` |
| turbulência de partida | `core.cfd.contorno.partida` | `tests/unit/test_cfd_escoamento.py::test_a_turbulencia_de_partida` |
| condições de contorno | `core.cfd.contorno.campos` | `tests/unit/test_cfd_escoamento.py::test_os_campos_de_cada_modelo` |
| parede rugosa | `core.cfd.contorno.campos` | `tests/unit/test_escoamento_de_verdade.py::test_a_parede_rugosa_segue_colebrook` |
| esquemas da numérica | `core.cfd.numerica.esquemas` | `tests/unit/test_cfd_escoamento.py::test_so_o_gradiente_da_conveccao_e_limitado` |
| divisão entre os processos | `core.cfd.decomposicao.processos` | `tests/unit/test_cfd_escoamento.py::test_cada_processo_leva_uma_fatia_do_tubo` |
| resíduo com o peso da velocidade | `core.cfd.convergencia.pesados` | `tests/unit/test_cfd_convergencia.py::test_o_residuo_de_cada_componente_pesa_pela_velocidade_dela` |
| quando a conta convergiu | `core.cfd.convergencia.quando` | `tests/unit/test_cfd_convergencia.py::test_quando_e_a_primeira_multipla_do_passo` |
| números e atrito do escoamento | `core.cfd.resultado_escoamento.medir` | `tests/unit/test_cfd_campos.py::test_os_numeros` |
| atrito do tubo desenvolvido | `core.cfd.resultado_escoamento.atrito_desenvolvido` | `tests/unit/test_cfd_campos.py::test_o_atrito_do_tubo_desenvolvido` |
| mudança de densidade no domínio | `core.cfd.resultado_escoamento.medir` | `tests/unit/test_cfd_campos.py::test_a_densidade_e_o_laminar` |
| energia do fluido contra a da entrada | `core.cfd.energia.medir` | `tests/unit/test_cfd_energia.py::test_a_maior_do_dominio_em_partes_da_maior_da_entrada` |
| energia num fluido que se comprime | `core.cfd.energia.por_quilo` | `tests/unit/test_cfd_energia.py::test_num_fluido_que_se_comprime` |
| energia em cada instante gravado | `core.cfd.energia.nos_quadros` | `tests/unit/test_cfd_energia.py::test_o_pior_dos_instantes_com_a_entrada_no_lugar_dela` |
| médias ao longo do tubo | `core.cfd.resultado_escoamento.ao_longo` | `tests/unit/test_cfd_campos.py::test_ao_longo_do_tubo` |
| impressão digital do escoamento | `core.cfd.escrita_escoamento.impressao` | `tests/unit/test_cfd_escoamento.py::test_a_impressao_digital_do_escoamento` |
| escoamento levado a outra malha | `core.cfd.partida.transportar` | `tests/unit/test_cfd_campos.py::test_levar_o_escoamento_a_malha_com_a_saida_mais_longe` |
| saída alongada com refluxo | `execucao.simular.simular` | `tests/unit/test_execucao_simular.py::test_com_refluxo_a_saida_se_alonga` |
| melhor número de processos | `execucao.medir_processos.melhor` | `tests/unit/test_execucao_medir.py::test_o_melhor` |
| escoamento laminar contra 64/Re | `execucao.simular.simular` | `tests/unit/test_escoamento_de_verdade.py::test_o_laminar_tem_o_atrito_exato` |
| o mesmo escoamento em paralelo | `execucao.simular.simular` | `tests/unit/test_escoamento_de_verdade.py::test_em_paralelo_da_o_mesmo` |
| de onde cada partícula parte | `core.cfd.injecao_areia.partir` | `tests/unit/test_cfd_areia.py::test_a_areia_entra_como_o_fluido` |
| sequência de Halton | `core.cfd.injecao_areia.sequencia` | `tests/unit/test_cfd_areia.py::test_a_sequencia` |
| diâmetros da distribuição normal | `core.cfd.injecao_areia.diametros` | `tests/unit/test_cfd_areia.py::test_os_diametros_da_normal` |
| gravidade em cada posição | `core.cfd.gravidade.vetor` | `tests/unit/test_cfd_areia.py::test_a_gravidade_em_cada_posicao` |
| arrasto de uma esfera | `core.cfd.trajetoria.arrasto` | `tests/unit/test_cfd_trajetoria.py::test_o_arrasto_de_uma_esfera` |
| equação do movimento do grão | `core.cfd.trajetoria.Caminhada` | `tests/unit/test_cfd_trajetoria.py::test_a_equacao_do_movimento_com_o_passo_a_segunda_ordem` |
| passo da equação de Langevin | `core.cfd.flutuacao.passo` | `tests/unit/test_cfd_flutuacao.py::test_o_passo_tem_a_media_e_as_covariancias_da_solucao_exata` |
| dispersão pela turbulência | `core.cfd.trajetoria.Caminhada` | `tests/unit/test_cfd_trajetoria.py::test_quem_segue_o_fluido_fica_espalhado_por_igual` |
| números sorteados (Philox) | `core.cfd.sorteio.philox` | `tests/unit/test_cfd_sorteio.py::test_os_valores_publicados` |
| células cortadas em tetraedros | `core.cfd.tetraedros.da_malha` | `tests/unit/test_cfd_tetraedros.py::test_do_outro_lado_de_cada_face_esta_o_que_tem_os_mesmos_pontos` |
| altura em cima da parede lisa | `core.cfd.meio_do_grao.montar` | `tests/unit/test_cfd_meio_do_grao.py::test_a_distancia_ate_a_parede_e_a_da_superficie_exata` |
| lei de parede abaixo da primeira célula | `core.cfd.meio_do_grao.lei` | `tests/unit/test_cfd_meio_do_grao.py::test_abaixo_do_centro_da_primeira_celula_vale_a_lei_logaritmica` |
| ricochete de Grant e Tabakoff | `core.cfd.ricochete.medias` | `tests/unit/test_cfd_ricochete.py::test_os_polinomios_de_grant_e_tabakoff` |
| ricochete de Forder | `core.cfd.ricochete.medias` | `tests/unit/test_cfd_ricochete.py::test_os_polinomios_de_forder` |
| sorteio do ricochete | `core.cfd.ricochete.restituicoes` | `tests/unit/test_cfd_ricochete.py::test_o_que_se_sorteia_tem_a_media_e_o_desvio_do_ensaio` |
| aspereza da parede | `core.cfd.ricochete.voltar` | `tests/unit/test_cfd_ricochete.py::test_as_facetas_em_que_o_grao_bate` |
| lugar e ângulo de cada choque | `core.cfd.trajetoria.Caminhada` | `tests/unit/test_cfd_trajetoria.py::test_sem_fluido_o_grao_vai_em_linha_reta_de_um_choque_ao_outro` |
| grão que escorrega pela parede | `core.cfd.trajetoria.Caminhada` | `tests/unit/test_cfd_trajetoria.py::test_o_desgaste_de_quem_escorrega_numa_curva_nao_depende_do_passo` |
| rebote num escoamento do solver | `execucao.simular_areia.erodir` | `tests/unit/test_areia_de_verdade.py::test_o_rebote` |
| lugar do primeiro choque | `execucao.simular_areia.erodir` | `tests/unit/test_areia_de_verdade.py::test_o_primeiro_choque_e_onde_a_reta_encontra_a_curva` |
| os mesmos choques em vários processos | `execucao.levar_graos.levar` | `tests/unit/test_execucao_levar_graos.py::test_os_choques_nao_dependem_de_quantos_processos_sao` |
| volume que um choque tira | `core.cfd.erosao_impacto.calcular` | `tests/unit/test_cfd_choques.py::test_um_choque_a_mao` |
| resposta do material no CFD | `core.cfd.erosao_impacto.resposta` | `tests/unit/test_cfd_choques.py::test_a_resposta_e_a_da_analise_de_baixo` |
| área da parede dentro do disco | `core.cfd.disco_erosao.areas` | `tests/unit/test_cfd_mapa_erosao.py::test_a_area_num_tubo` |
| erosão média no disco | `core.cfd.disco_erosao.medir` | `tests/unit/test_cfd_mapa_erosao.py::test_a_erosao_num_disco_nao_depende_das_faces` |
| erro estatístico da erosão | `core.cfd.disco_erosao.desvio` | `tests/unit/test_cfd_mapa_erosao.py::test_o_erro_estatistico_e_o_de_repetir_a_conta` |
| pontos de maior erosão | `core.cfd.pontos_erosao.achar` | `tests/unit/test_cfd_mapa_erosao.py::test_os_pontos_quentes_sao_os_maiores_em_volta` |
| estudo do número de partículas | `core.cfd.estudo_particulas.assentou` | `tests/unit/test_cfd_mapa_erosao.py::test_quando_o_pico_assentou` |
| rodadas de partículas | `execucao.simular_areia.erodir` | `tests/unit/test_execucao_areia.py::test_as_rodadas_continuam_a_sequencia` |
| malhas mais grossas do estudo | `core.cfd.estudo_malha.entradas` | `tests/unit/test_cfd_estudo_malha.py::test_as_malhas_mais_grossas` |
| ordem e incerteza da malha (Roache) | `core.cfd.estudo_malha.roache` | `tests/unit/test_cfd_estudo_malha.py::test_o_exemplo_publicado` |
| estudo de malha automático | `execucao.estudar_malha.estudar` | `tests/unit/test_execucao_areia.py::test_as_tres_malhas` |
| impressão digital dos choques | `core.cfd.lancamento.impressao` | `tests/unit/test_cfd_areia.py::test_a_impressao_diz_o_que_muda_os_choques` |
| trajetórias enxugadas (Douglas-Peucker) | `core.cfd.trajetorias.enxugar` | `tests/unit/test_cfd_estudo_malha.py::test_enxugar_uma_linha` |
| erosão ao longo do tubo | `core.cfd.resultado_areia.ao_longo` | `tests/unit/test_cfd_desenho_erosao.py::test_a_erosao_ao_longo_do_tubo` |
| passo no tempo e esquema de segunda ordem | `core.cfd.numerica_no_tempo.controle` | `tests/unit/test_cfd_escoamento_no_tempo.py::test_a_corrida_grava_os_quadros_e_guarda_os_ultimos` |
| passagem pela geometria cortada | `core.cfd.passagem.em_du` | `tests/unit/test_cfd_escoamento_no_tempo.py::test_a_passagem_e_o_volume_pela_vazao` |
| começo que não conta (White) | `core.cfd.media_no_tempo.corte` | `tests/unit/test_cfd_media_no_tempo.py::test_o_corte_e_o_da_definicao` |
| erro da média de um sinal (Geyer) | `core.cfd.media_no_tempo.memoria` | `tests/unit/test_cfd_media_no_tempo.py::test_a_memoria_e_a_da_teoria` |
| quando as médias no tempo assentam | `core.cfd.assentou_no_tempo.avaliar` | `tests/unit/test_cfd_escoamento_no_tempo.py::test_acaba_quando_as_duas_medias_se_sabem_e_a_janela_coube_depois_do_comeco` |
| médias, oscilação e desvio da janela | `execucao.simular_tempo.medir` | `tests/unit/test_execucao_simular_tempo.py::test_os_numeros_pesam_cada_passo_pela_duracao_dele` |
| partida de um tubo laminar | `execucao.simular_tempo.simular` | `tests/unit/test_tempo_de_verdade.py::test_a_partida_de_um_tubo_laminar_segue_a_solucao_exata` |
| grãos num escoamento que muda | `core.cfd.trajetoria_no_tempo.CaminhadaNoTempo` | `tests/unit/test_cfd_trajetoria_no_tempo.py::test_num_fluido_que_acelera` |
| instantes de partida dos grãos (Weyl) | `core.cfd.trajetoria_no_tempo.partidas` | `tests/unit/test_cfd_trajetoria_no_tempo.py::test_os_instantes_de_partida_cobrem_a_janela` |
| erro do pico pela janela | `core.cfd.erro_da_janela.medir` | `tests/unit/test_execucao_areia_no_tempo.py::test_o_erro_da_janela_e_o_dos_dez_pedacos` |
| densidade, energia e som da mistura | `core.cfd.mistura_compressivel.Mistura.som` | `tests/unit/test_cfd_mistura_compressivel.py::test_a_energia_e_o_som_saem_da_equacao_de_estado` |
| a mistura na equação de Peng e Robinson | `core.cfd.numerica_compressivel.propriedades` | `tests/unit/test_cfd_compressivel.py::test_a_equacao_do_solver_da_a_densidade_da_mistura` |
| massa molar do gás sobre o fator de compressibilidade | `core.cfd.fluido.do_caso` | `tests/unit/test_cfd_mistura_compressivel.py::test_a_pressao_e_a_densidade_do_gas_tem_de_ser_do_mesmo_gas` |
| vazão que cabe no lugar mais estreito | `core.cfd.mistura_compressivel.Mistura.vazao_maxima` | `tests/unit/test_cfd_mistura_compressivel.py::test_a_garganta_e_a_do_gas_ideal` |
| escoamento em uma dimensão com atrito (Fanno) | `core.cfd.em_uma_dimensao.seguir` | `tests/unit/test_cfd_mistura_compressivel.py::test_um_tubo_com_atrito_e_o_de_fanno` |
| folga até a velocidade do som | `core.cfd.partida_compressivel.avisos` | `tests/unit/test_cfd_mistura_compressivel.py::test_o_aviso_de_que_falta_pouco_para_o_som` |
| peso da coluna de fluido | `core.cfd.partida_compressivel.pelo_peso` | `tests/unit/test_cfd_mistura_compressivel.py::test_o_aviso_do_peso_do_fluido` |
| saída que deixa o som sair | `core.cfd.numerica_compressivel_no_tempo.saida` | `tests/unit/test_compressivel_de_verdade.py::test_o_som_sai_do_corte` |
| balanço de um tubo com gás que se expande | `execucao.simular.simular` | `tests/unit/test_compressivel_de_verdade.py::test_o_balanco_de_um_tubo_perto_da_velocidade_do_som` |
| densidade que o grão sente | `execucao.simular_areia.erodir` | `tests/unit/test_execucao_compressivel.py::test_a_areia_sente_a_densidade_do_lugar` |
| haste de uma sonda: distância e normal | `core.cfd.haste.Haste.distancia` | `tests/unit/test_cfd_haste.py::test_a_distancia_e_a_normal` |
| malha em volta da haste | `core.cfd.sonda.desenho.Desenho` | `tests/unit/test_cfd_sonda.py::test_a_qualidade` |
| células finas junto da ponta da haste | `core.cfd.sonda.desenho.Desenho` | `tests/unit/test_cfd_sonda.py::test_uma_haste_grossa_com_celulas_finas` |
| grão que encosta na haste | `core.cfd.sonda.paredes.exatas` | `tests/unit/test_cfd_grao_na_sonda.py::test_sem_fluido_a_esfera_encosta_na_haste_exata` |
| perda na ponta de uma sonda e captura | `core.cfd.erosao_na_ponta.medir` | `tests/unit/test_cfd_grao_na_sonda.py::test_a_media_na_ponta_a_mao` |
| área aberta das janelas de um choke | `core.cfd.guarnicao.Medidas.area_aberta` | `tests/unit/test_cfd_choke.py::test_a_abertura_da_maior_para_a_menor` |
| volume do corpo de um choke | `core.cfd.guarnicao.Medidas.volume` | `tests/unit/test_cfd_choke.py::test_o_volume_contra_uma_soma_fina` |
| malha de um choke | `core.cfd.choke.corpo.montar` | `tests/unit/test_cfd_choke.py::test_a_qualidade` |
| peças de um choke que não cabem | `core.cfd.guarnicao.conferir` | `tests/unit/test_cfd_choke.py::test_as_pecas_que_nao_cabem` |
| jato das janelas (Kirchhoff) e o furo depois dele | `core.cfd.em_uma_dimensao.seguir` | `tests/unit/test_cfd_choke_compressivel.py::test_depois_do_jato_as_tres_leis` |
| erosão em cada parte de um choke | `core.cfd.erosao_por_parte.medir` | `tests/unit/test_cfd_grao_no_choke.py::test_a_erosao_de_cada_parte_a_mao` |
| tetraedros de uma célula torcida (Agmon) | `core.cfd.livre.tetraedros.cortar` | `tests/unit/test_cfd_livre.py::test_os_tetraedros_enchem_as_celulas` |
| pressão cortada pelo solver | `core.cfd.numerica_compressivel.cortada` | `tests/unit/test_execucao_compressivel.py::test_a_pressao_que_o_solver_cortou_diz_se` |
| vista 3D de um componente | `core.geometria.componente_3d.cena_componente` | `tests/unit/test_componente_3d.py::test_a_casca_so_abre_na_entrada_e_na_saida` |
| o ponto do modelo na tela e a reta do olho | `core.geometria.camera3d.projetados` | `tests/unit/test_camera3d.py::test_a_projecao_e_o_raio_dizem_o_mesmo_ponto` |
| giro da câmera em volta de um ponto | `core.geometria.camera3d.girada` | `tests/unit/test_camera3d.py::test_o_que_cada_gesto_deixa_no_lugar` |
| ponto debaixo do cursor (Möller e Trumbore) | `core.geometria.camera3d.primeiro_toque` | `tests/unit/test_camera3d.py::test_o_primeiro_toque_e_o_da_face_que_se_ve` |
| valores suaves nos cantos das células | `core.geometria.suave.nos_valores` | `tests/unit/test_suave.py::test_um_campo_que_varia_a_direito_sai_exato` |
| cores suaves de uma célula à seguinte | `core.geometria.suave.triangulos` | `tests/unit/test_suave.py::test_as_cores_nao_saem_em_dentes` |
| cores suaves onde o plano corta as células | `core.cfd.no_corte.montar` | `tests/unit/test_cfd_no_corte.py::test_contra_as_celulas_da_malha` |
| lugar de um valor na faixa de cores | `core.geometria.faixa.Faixa` | `tests/unit/test_suave.py::test_a_faixa_linear_e_a_logaritmica` |
| leitura de uma equação do usuário | `core.equacoes.sintaxe.ler` | `tests/unit/test_equacoes.py::test_a_ordem_das_contas_e_a_de_sempre` |
| dimensão e lugares de uma equação | `core.equacoes.tipos.conferir` | `tests/unit/test_equacoes.py::test_a_dimensao_e_onde_tem_valor` |
| valor de uma equação em cada ponto | `core.equacoes.avaliar.avaliar` | `tests/unit/test_equacoes.py::test_o_valor_em_cada_ponto` |
| gradiente numa célula por mínimos quadrados | `core.cfd.variaveis.malha_lida.MalhaLida.gradiente` | `tests/unit/test_equacoes_cfd.py::test_o_gradiente_de_um_campo_que_varia_a_direito_sai_exato` |
| gradiente numa face da parede | `core.cfd.variaveis.malha_lida.MalhaLida.gradiente` | `tests/unit/test_equacoes_cfd.py::test_o_gradiente_na_parede_leva_a_parte_que_a_atravessa` |
| média e integral numa região | `core.cfd.variaveis.no_permanente.NoPermanente` | `tests/unit/test_equacoes_cfd.py::test_as_regioes_contra_as_somas_face_a_face` |
| média e desvio no tempo, um quadro de cada vez (Welford) | `core.equacoes.avaliar.Seguidos` | `tests/unit/test_equacoes.py::test_instante_a_instante_e_o_mesmo_que_todos_juntos` |
| recuo dos pontos da parede (Jiao) | `core.cfd.deformacao.recuar` | `tests/unit/test_cfd_parede_gasta.py::test_um_recuo_igual_anda_igual_em_toda_a_parede` |
| fundo de uma cova (van Cittert) | `core.cfd.deformacao.recuar` | `tests/unit/test_cfd_parede_gasta.py::test_as_passadas_aproximam_o_fundo_sem_ondas` |
| molas dos pontos de dentro da malha | `core.cfd.molas.equilibrar` | `tests/unit/test_cfd_parede_gasta.py::test_as_molas_de_uma_fila_andam_na_conta_exata` |
| fluido que o grão encontra na malha gasta | `core.cfd.meio_gasto.medir` | `tests/unit/test_cfd_parede_gasta.py::test_o_grao_anda_na_malha_gasta` |
| profundidade até a parede de projeto | `core.cfd.profundidade.medir` | `tests/unit/test_cfd_parede_gasta.py::test_a_profundidade_e_a_distancia_a_parede_de_projeto` |
| metal entre os dois lados de uma peça | `core.cfd.solido.procurar` | `tests/unit/test_cfd_parede_gasta.py::test_o_metal_de_uma_haste_e_o_diametro_dela` |
| tamanho das etapas do recuo | `core.cfd.recuo.duracao` | `tests/unit/test_cfd_recuo.py::test_as_etapas_pelo_passo_nao_passam_dele` |
| instante em que a parede fura | `core.cfd.recuo.avancar` | `tests/unit/test_cfd_recuo.py::test_a_parede_fura_quando_a_espessura_acaba` |
| erro das etapas do recuo | `core.cfd.recuo.erro_das_etapas` | `tests/unit/test_cfd_recuo.py::test_o_erro_das_etapas_e_o_da_regra_do_trapezio` |
| etapas da parede que recua | `execucao.recuar.recuar` | `tests/unit/test_execucao_recuar.py::test_cada_etapa_tem_a_malha_da_parede_gasta` |
| ângulo e vão de peças enroladas (29.1) | `core.geometria.camadas.helice.vao` | `tests/unit/test_camadas_do_flexivel.py::test_a_helice_no_cilindro_desenrolado` |
| medidas de uma camada do flexível | `core.geometria.camadas.medidas.medir` | `tests/unit/test_camadas_do_flexivel.py::test_as_fitas_de_cada_ply` |
| ângulo das fibras com o eixo do duto | `core.geometria.camadas.medidas.fibras` | `tests/unit/test_camadas_do_flexivel.py::test_as_fibras_com_o_eixo_do_duto` |
| perfil da tira da carcaça (29.2) | `core.geometria.camadas.tira.perfil` | `tests/unit/test_camadas_do_flexivel.py::test_a_linha_molhada_da_carcaca` |
| largura da tira depois de dobrada | `core.geometria.camadas.tira.largura_desenvolvida` | `tests/unit/test_camadas_do_flexivel.py::test_a_tira_dobra_a_largura_dada_e_nao_entra_na_vizinha` |
| uma peça enrolada nos dois cortes | `core.geometria.camadas.secoes.no_corte_transversal` | `tests/unit/test_camadas_desenhos.py::test_os_dois_cortes_mostram_a_mesma_peca` |
| tiras ao longo da linha de centro (30.1) | `core.cfd.carcaca.lugar.Tiras.pontos` | `tests/unit/test_cfd_carcaca.py::test_os_pontos_da_parede_estao_na_helice_exata` |
| folga em toda a volta | `core.cfd.carcaca.lugar.Lugar.folgas` | `tests/unit/test_cfd_carcaca.py::test_a_folga_abre_no_extradorso_e_fecha_no_intradorso` |
| passo que muda ao longo do duto (30.2) | `core.cfd.carcaca.passo.Passo.s` | `tests/unit/test_cfd_carcaca.py::test_o_passo_que_muda` |
| boca do vão entre duas tiras | `core.cfd.carcaca.vao.tocar` | `tests/unit/test_cfd_carcaca.py::test_a_boca_e_o_canto_do_bico` |
| células de um passo da carcaça | `core.cfd.carcaca.molde.desenhar` | `tests/unit/test_cfd_carcaca.py::test_o_molde_enche_o_vao` |
| malha da carcaça em hélice | `core.cfd.carcaca.projeto.projetar` | `tests/unit/test_cfd_carcaca.py::test_a_malha_fecha_e_tem_qualidade` |
| parede exata e metal da tira na seção | `core.cfd.carcaca.tiras_no_plano.na_secao` | `tests/unit/test_cfd_tiras_no_plano.py::test_a_secao_na_tira_exata` |
| metal das tiras no corte pelo eixo | `core.cfd.carcaca.tiras_no_plano.no_corte` | `tests/unit/test_cfd_tiras_no_plano.py::test_o_corte_na_tira_exata` |
| atrito pela queda de pressão (30.3) | `core.cfd.resultado_escoamento.medir` | `tests/unit/test_cfd_carcaca_desenhos.py::test_a_perda_de_um_gas_que_se_expande` |
| distância e normal exatas da tira (30.5) | `core.cfd.carcaca.paredes.exatas` | `tests/unit/test_cfd_grao_na_carcaca.py::test_a_altura_e_a_normal_sao_as_da_superficie_exata` |
| partes da tira | `core.cfd.carcaca.linha.Molhada.parte` | `tests/unit/test_cfd_carcaca.py::test_a_parte_de_cada_ponto` |
| disco da erosão na tira | `core.cfd.carcaca.malha_carcaca.MalhaComCarcaca.disco_da_tira` | `tests/unit/test_cfd_carcaca_desenhos.py::test_o_disco_da_erosao_na_tira` |
| maior erosão num disco do tamanho do duto | `core.cfd.carcaca.disco_do_duto.medir` | `tests/unit/test_cfd_carcaca_desenhos.py::test_a_maior_erosao_num_disco_do_tamanho_do_duto` |
| fator de geometria do CFD | `core.cfd.carcaca.fator.do_cfd` | `tests/unit/test_janela_cfd_carcaca.py::test_da_malha_a_erosao_na_tira` |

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

[10] Menter, F. R. (1994). Two-equation eddy-viscosity turbulence models for engineering applications. *AIAA Journal*, 32(8),
1598–1605.

[11] Menter, F. R.; Kuntz, M.; Langtry, R. (2003). Ten years of industrial experience with the SST turbulence model. Em: Hanjalić,
K.; Nagano, Y.; Tummers, M. (ed.), *Turbulence, Heat and Mass Transfer 4*, 625–632. Begell House.

[12] Wood, A. B. (1930). *A Textbook of Sound*. G. Bell and Sons.

[13] Warming, R. F.; Beam, R. M. (1976). Upwind second-order difference schemes and applications in aerodynamic flows. *AIAA
Journal*, 14(9), 1241–1249.

[14] Barth, T. J.; Jespersen, D. C. (1989). The design and application of upwind schemes on unstructured meshes. AIAA Paper 89-0366.

[15] Van Doormaal, J. P.; Raithby, G. D. (1984). Enhancements of the SIMPLE method for predicting incompressible fluid flows.
*Numerical Heat Transfer*, 7(2), 147–163.

[16] Colebrook, C. F. (1939). Turbulent flow in pipes, with particular reference to the transition region between the smooth and rough
pipe laws. *Journal of the Institution of Civil Engineers*, 11(4), 133–156.

[17] Halton, J. H. (1960). On the efficiency of certain quasi-random sequences of points in evaluating multi-dimensional integrals.
*Numerische Mathematik*, 2, 84–90.

[18] Maxey, M. R.; Riley, J. J. (1983). Equation of motion for a small rigid sphere in a nonuniform flow. *Physics of Fluids*, 26(4),
883–889.

[19] Putnam, A. (1961). Integratable form of droplet drag coefficient. *ARS Journal*, 31(10), 1467–1468.

[20] Amsden, A. A.; O'Rourke, P. J.; Butler, T. D. (1989). *KIVA-II: A computer program for chemically reactive flows with sprays*.
Relatório LA-11560-MS, Los Alamos National Laboratory.

[21] Gosman, A. D.; Ioannides, E. (1983). Aspects of computer simulation of liquid-fueled combustors. *Journal of Energy*, 7(6), 482–490.

[22] Zhang, Y.; McLaury, B. S.; Shirazi, S. A. (2009). Improvements of particle near-wall velocity and erosion predictions using a
commercial CFD code. *Journal of Fluids Engineering*, 131(3), 031303.

[23] Roache, P. J. (1994). Perspective: a method for uniform reporting of grid refinement studies. *Journal of Fluids Engineering*, 116(3),
405–413.

[24] Celik, I. B.; Ghia, U.; Roache, P. J.; Freitas, C. J.; Coleman, H.; Raad, P. E. (2008). Procedure for estimation and reporting of
uncertainty due to discretization in CFD applications. *Journal of Fluids Engineering*, 130(7), 078001.

[25] Douglas, D. H.; Peucker, T. K. (1973). Algorithms for the reduction of the number of points required to represent a digitized line or its
caricature. *Cartographica*, 10(2), 112–122.

[26] Grant, G.; Tabakoff, W. (1975). Erosion prediction in turbomachinery resulting from environmental solid particles. *Journal of Aircraft*,
12(5), 471–478.

[27] Solnordal, C. B.; Wong, C. Y.; Boulanger, J. (2015). An experimental and numerical analysis of erosion caused by sand pneumatically
conveyed through a standard pipe elbow. *Wear*, 336–337, 43–57.

[28] Sommerfeld, M.; Huber, N. (1999). Experimental analysis and modelling of particle-wall collisions. *International Journal of Multiphase
Flow*, 25(6–7), 1457–1489.

[29] Duarte, C. A. R. (2015). *Numerical investigation of the erosion reduction in elbows promoted by a vortex chamber*. Dissertação de
mestrado, Universidade Federal de Uberlândia.

[30] Vieira, R. E.; Mansouri, A.; McLaury, B. S.; Shirazi, S. A. (2016). Experimental and computational study of erosion in elbows due to
sand particles in air flow. *Powder Technology*, 288, 339–353.

[31] Laín, S.; Sommerfeld, M.; Quintero, B. (2009). Numerical simulation of secondary flow in pneumatic conveying of solid particles in a
horizontal circular pipe. *Brazilian Journal of Chemical Engineering*, 26(3), 583–594.

[32] Tabakoff, W.; Hamed, A. (1977). *Aerodynamic effects on erosion in turbomachinery*. Relatório ARO 13653.1-E (AD-A046 639), University of Cincinnati.

[33] Forder, A.; Thew, M.; Harrison, D. (1998). A numerical investigation of solid particle erosion experienced within oilfield control
valves. *Wear*, 216(2), 184–193.

[34] Salmon, J. K.; Moraes, M. A.; Dror, R. O.; Shaw, D. E. (2011). Parallel random numbers: as easy as 1, 2, 3. Em: *Proceedings of 2011
International Conference for High Performance Computing, Networking, Storage and Analysis (SC '11)*, artigo 16. ACM.

[35] Macpherson, G. B.; Nordin, N.; Weller, H. G. (2009). Particle tracking in unstructured, arbitrary polyhedral meshes for use in CFD and
molecular dynamics. *Communications in Numerical Methods in Engineering*, 25(3), 263–273.

[36] Pirozzoli, S. (2023). Prandtl number effects on passive scalars in turbulent pipe flow. *Journal of Fluid Mechanics*, 965, A7.

[37] Joseph, G. G.; Zenit, R.; Hunt, M. L.; Rosenwinkel, A. M. (2001). Particle–wall collisions in a viscous fluid. *Journal of Fluid
Mechanics*, 433, 329–346.

[38] Bocksell, T. L.; Loth, E. (2006). Stochastic modeling of particle diffusion in a turbulent boundary layer. *International Journal of
Multiphase Flow*, 32(10–11), 1234–1253.

[39] Dehbi, A. (2008). Turbulent particle dispersion in arbitrary wall-bounded geometries: a coupled CFD-Langevin-equation based approach.
*International Journal of Multiphase Flow*, 34(9), 819–828.

[40] Minier, J.-P.; Peirano, E. (2001). The pdf approach to turbulent polydispersed two-phase flows. *Physics Reports*, 352(1–3), 1–214.

[41] Thomson, D. J. (1987). Criteria for the selection of stochastic models of particle trajectories in turbulent flows. *Journal of Fluid
Mechanics*, 180, 529–556.

[42] Mofakham, A. A.; Ahmadi, G. (2020). On random walk models for simulation of particle-laden turbulent flows. *International Journal of
Multiphase Flow*, 122, 103157.

[43] Gillespie, D. T. (1996). Exact numerical simulation of the Ornstein-Uhlenbeck process and its integral. *Physical Review E*, 54(2),
2084–2091.

[44] Wilson, J. D.; Flesch, T. K. (1993). Flow boundaries in random-flight dispersion models: enforcing the well-mixed condition. *Journal of
Applied Meteorology*, 32(11), 1695–1707.

[45] Issa, R. I. (1986). Solution of the implicitly discretised fluid flow equations by operator-splitting. *Journal of Computational Physics*,
62(1), 40–65.

[46] White, K. P. (1997). An effective truncation heuristic for bias reduction in simulation output. *Simulation*, 69(6), 323–334.

[47] Geyer, C. J. (1992). Practical Markov chain Monte Carlo. *Statistical Science*, 7(4), 473–483.

[48] Weyl, H. (1916). Über die Gleichverteilung von Zahlen mod. Eins. *Mathematische Annalen*, 77(3), 313–352.

[49] Peng, D.-Y.; Robinson, D. B. (1976). A new two-constant equation of state. *Industrial & Engineering Chemistry Fundamentals*, 15(1), 59–64.

[50] Shapiro, A. H. (1953). *The Dynamics and Thermodynamics of Compressible Fluid Flow*, vol. 1. New York: Ronald Press.

[51] Patankar, S. V.; Spalding, D. B. (1972). A calculation procedure for heat, mass and momentum transfer in three-dimensional parabolic flows.
*International Journal of Heat and Mass Transfer*, 15(10), 1787–1806.

[52] Poinsot, T. J.; Lele, S. K. (1992). Boundary conditions for direct simulations of compressible viscous flows. *Journal of Computational
Physics*, 101(1), 104–129.

[53] Stohl, A.; Thomson, D. J. (1999). A density correction for Lagrangian particle dispersion models. *Boundary-Layer Meteorology*, 90(1), 155–167.

[54] Mitchell, S. A.; Tautges, T. J. (1995). Pillowing doublets: refining a mesh to ensure that faces share at most one edge. Em: *Proceedings of the 4th International
Meshing Roundtable*, 231–240. Sandia National Laboratories.

[55] Kirchhoff, G. (1869). Zur Theorie freier Flüssigkeitsstrahlen. *Journal für die reine und angewandte Mathematik*, 70, 289–298.

[56] Agmon, S. (1954). The relaxation method for linear inequalities. *Canadian Journal of Mathematics*, 6, 382–392.

[57] Möller, T.; Trumbore, B. (1997). Fast, minimum storage ray-triangle intersection. *Journal of Graphics Tools*, 2(1), 21–28.

[58] Welford, B. P. (1962). Note on a method for calculating corrected sums of squares and products. *Technometrics*, 4(3), 419–420.

[59] Nguyen, V. B.; Nguyen, Q. B.; Liu, Z. G.; Wan, S.; Lim, C. Y. H.; Zhang, Y. W. (2014). A combined numerical–experimental study on the effect of surface evolution on
the water–sand multiphase flow characteristics and the material erosion behavior. *Wear*, 319(1–2), 96–109.

[60] Agrawal, M.; Khanna, S.; Kopliku, A.; Lockett, T. (2019). Prediction of sand erosion in CFD with dynamically deforming pipe geometry and implementing proper treatment of
turbulence dispersion in particle tracking. *Wear*, 426–427, 596–604.

[61] Duarte, C. A. R.; de Souza, F. J. (2021). Dynamic mesh approaches for eroded shape predictions. *Wear*, 484–485, 203438.

[62] Jiao, X. (2007). Face offsetting: a unified approach for explicit moving interfaces. *Journal of Computational Physics*, 220(2), 612–625.

[63] van Cittert, P. H. (1931). Zum Einfluß der Spaltbreite auf die Intensitätsverteilung in Spektrallinien. II. *Zeitschrift für Physik*, 69(5–6), 298–308.

[64] Batina, J. T. (1990). Unsteady Euler airfoil solutions using unstructured dynamic meshes. *AIAA Journal*, 28(8), 1381–1388.

[65] Ericson, C. (2005). *Real-Time Collision Detection*. San Francisco: Morgan Kaufmann. (Seção 5.1.5.)

[66] Jung, P. J. L.; Secher, P. (2012). *Flexible pipe for transporting hydrocarbons, which includes a tubular pipe carcass made of interlocked metal strip*. Patente US 8,100,150 B2,
24 de janeiro de 2012.

[67] Gomes, C. A. P. M. (2017). *Finite element analysis of flexible pipes: bending combined with tensile load*. Dissertação de mestrado, Universidade Federal do Rio de Janeiro.

[68] Belfroid, S. P. C.; Shatto, D. P.; Peters, R. M. C. A. M. (2007). Flow induced pulsations caused by corrugated tubes. *ASME Pressure Vessels and Piping Conference*, San Antonio,
PVP2007-26503.

[69] Wong, C. Y.; Solnordal, C. B.; Morand, H. (2015). Flexible pipe erosion modelling. *11th International Conference on CFD in the Minerals and Process Industries*, CSIRO, Melbourne,
7–9 de dezembro de 2015.
