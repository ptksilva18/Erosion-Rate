# Erosion Rate — o manual técnico

> Todas as equações e os métodos matemáticos que o programa usa, na ordem da referência de cálculo, cada um com a
> secção e o número da equação na DNV-RP-O501 (edição de agosto de 2015, emendada em setembro de 2021), o módulo do
> código que a calcula e a régua que a refaz à mão. O manual do usuário (`MANUAL_USUARIO.md`) diz o que a tela
> mostra; este diz como cada número é calculado.

## 0. Como ler este manual

### 0.1 As equações e os desenhos são texto editável

- Toda equação está escrita em LaTeX dentro do próprio Markdown (`$…$` na linha, `$$…$$` em bloco). O GitHub
  desenha a equação; para corrigir ou acrescentar uma, edita-se o texto deste arquivo. Nenhuma equação é imagem.
- Os esquemas (o fluxo da conta, a cadeia das análises) estão em Mermaid, também texto dentro do Markdown.
- Os desenhos dos componentes, da rota e do riser estão em SVG em `docs/manual/figuras/pt/` e são gerados pelo
  próprio programa a partir do projeto de exemplo (`docs/manual/exemplos/projeto_exemplo.json`) pelo script
  `scripts/manual_figuras.py`. Para mudar um desenho, muda-se o código do desenho ou o projeto de exemplo e roda-se o
  script de novo; o SVG também abre num editor vetorial.
- Este manual também sai em Word (`MANUAL_TECNICO.docx`), com cada equação como equação nativa do Word (clique nela
  e o editor de equações do Word a abre), e em PDF (`MANUAL_TECNICO.pdf`). Os dois são gerados deste Markdown por
  `scripts/manual_word.py`: uma correção feita no Word volta para este texto, e o Word e o PDF são refeitos dele.

### 0.2 O que vem da norma e o que não vem

A DNV-RP-O501 e a especificação de dutos flexíveis (API RP 17B, 5.ª edição, 2014) são documentos licenciados; as
cópias do dono moram fora do repositório (`arquivos/fontes/`). Este manual segue a regra decidida pelo dono para
os manuais («Só citar a tabela e o código», 2026-12-19):

- **As equações e as relações** entram por extenso, reescritas na notação do programa, com os coeficientes que
  fazem parte delas (por exemplo o 2.5 de $C_1$ da curva, o $8.0\cdot10^{-10}$ da Eq. 4.21).
- **Os valores tabelados** (as propriedades dos materiais e dos agentes, as faixas de aplicação, os fatores de
  geometria, os padrões do black oil, as aberturas da tabela do choke, as constantes ao lado da Eq. 3.3 e o $C_1$
  da galeria) **não são copiados**: o manual dá o símbolo, a tabela da norma e o nome no código, onde o valor está.
- Nenhum texto, figura ou tabela da norma é reproduzido.

### 0.3 A notação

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

## 1. A política de precisão

1. **O número inteiro do float.** Toda conta é feita em ponto flutuante de dupla precisão (IEEE 754, 53 bits de
   mantissa), com as funções corretamente arredondadas da biblioteca do Python (`math`). Nenhum resultado é
   arredondado no caminho: a tela escolhe as casas só na hora de escrever (secção 16.6), e o arquivo, o Copy e a
   dica guardam o `repr`, a forma mais curta que relê o mesmo float.
2. **Nenhum fator de ajuste.** Nenhum coeficiente é calibrado contra os ensaios; os desvios medidos contra o
   Apêndice E ficam à vista (secção 17).
3. **O produto definido, não o impresso.** Onde a norma imprime um valor arredondado ao lado de um produto definido,
   usa-se o produto exato: $C_{unit} = 1000\cdot3600\cdot24\cdot365 = 3.1536\cdot10^{10}$ e não o
   $3.15\cdot10^{10}$ impresso (secção 9.1; D-2026-12-17-2, leitura 4).
4. **Somas e distâncias.** Uma soma longa de comprimentos usa a soma compensada de Neumaier (1974) ou `math.fsum`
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

## 2. O caminho de uma conta de erosão

```mermaid
flowchart TD
    caso["Caso<br/>core/dnv/caso.py<br/>(as entradas, nas unidades da tela)"]
    esc["Escoamento — secção 4.4.2<br/>core/dnv/escoamento/<br/>V_ls, V_gs, V_m, ρ_m, μ_m, ν_m, Q_m"]
    mat["Material e agente — Tab. 3-2, 5-1, 5-2<br/>core/dnv/materiais.py, agentes.py<br/>K, n, ρ_t, ρ_p"]
    areia["Areia — secção 4.4.3<br/>core/dnv/areia.py<br/>m_p"]
    gf["Fator de geometria — Tab. 4-2<br/>core/dnv/fator_geometria.py<br/>GF"]
    comp["Modelo do componente — secções 4.5 a 4.12<br/>core/dnv/componentes/"]
    lim["Faixa de aplicação — Tab. 4-1<br/>core/dnv/limites.py (avisos)"]
    res["Resultado<br/>E_L,m · E_L,y · E · intermediários · avisos"]
    caso --> esc
    caso --> mat
    caso --> gf
    esc --> areia
    mat --> areia
    esc --> comp
    mat --> comp
    areia --> comp
    gf --> comp
    esc --> lim
    comp --> lim
    lim --> res
    comp --> res
```

O despacho é `core.dnv.executor.calcular`. A ordem é fixa: o escoamento, o material, o agente e o $K$ efetivo, a
massa específica da partícula, $d_p$ em metros, $m_p$, o $GF$ e o modelo do componente. Os avisos do escoamento, do
componente e da concentração de areia saem juntos, cada um uma vez (`executor.sem_repeticao`: a mesma chave com os
mesmos parâmetros em `repr` aparece uma só vez, na ordem em que apareceu). Os valores do escoamento e da areia
entram nos intermediários do resultado, com a equação de onde vieram.

## 3. A resposta à erosão — secção 3.2.1 e secção 4.4.1

### 3.1 A perda de material (Eq. 3.1, 3.2 e 4.1 a 4.5)

$$E_{m,m} = K\,U_p^{\,n}\,F(\alpha) \qquad \text{[kg/kg]} \qquad \text{(Eq. 3.1 = Eq. 4.1)}$$

$$E_m = E_{m,m}\,m_p \qquad \text{[kg/s]} \qquad \text{(Eq. 3.2 = Eq. 4.2)}$$

$$E_{L,m} = \frac{E_{m,m}}{\rho_t\,A_t} \qquad \text{[m/kg]} \qquad \text{(Eq. 4.3)}$$

$$E_L = E_{L,m}\,m_p \qquad \text{[m/s]} \qquad \text{(Eq. 4.4)}$$

$$E = E_{L,m}\,M_p \qquad \text{[m]} \qquad \text{(Eq. 4.5)}$$

Código: `core/dnv/resposta.py`. $K > 0$, $n > 0$; $U_p$, $F(\alpha)$, $m_p$ e $M_p$ não negativos.

### 3.2 A função do ângulo de impacto (Eq. 3.3 e 3.4)

Materiais dúcteis (os aços e os materiais alternativos da Tabela 3-2):

$$F(\alpha) = A\,\Big[\sin\alpha + B\,\big(\sin\alpha - \sin^2\alpha\big)\Big]^{k}\,\Big[1 - e^{-C\alpha}\Big],
\qquad \alpha\in\Big[0,\tfrac{\pi}{2}\Big] \qquad \text{(Eq. 3.3)}$$

com $A$, $B$, $C$ e $k$ os valores da tabela ao lado da Eq. 3.3 (no código, `DUCTIL_A`, `DUCTIL_B`, `DUCTIL_C`,
`DUCTIL_K` em `core/dnv/constantes.py`).

Materiais frágeis (as cerâmicas e os carbonetos da Tabela 3-2):

$$F(\alpha) = \frac{2\alpha}{\pi}, \qquad \alpha\in\Big[0,\tfrac{\pi}{2}\Big] \qquad \text{(Eq. 3.4)}$$

A função de cada material é a da coluna de dependência angular da Tabela 3-2 (`core.dnv.angulo.f_material`). Um
$\alpha$ fora de $[0, \pi/2]$ é recusado. Os graus da tela viram radianos por `math.radians`; o gráfico F(α) usa o
mesmo caminho (secção 15.3).

## 4. Os materiais e os agentes erosivos — Tabelas 3-2, 5-1 e 5-2

- **O material do alvo** (`core/dnv/materiais.py`, `TABELA_3_2`): para cada linha da Tabela 3-2, $\rho_t$, $K$, $n$
  e a ductilidade. A linha que na norma leva o nome comercial de uma liga de níquel é «liga de níquel» no programa,
  com os mesmos números. O grupo «aço» são as quatro primeiras linhas (`materiais.e_aco`).
- **O agente** (`core/dnv/agentes.py`, `TABELA_5`): a areia de quartzo é a base dos modelos; os outros agentes têm a
  massa específica da Tabela 5-1 e o $K$ para alvo de aço da Tabela 5-2. O cavaco metálico não tem massa específica
  na tabela: o usuário a informa (a conta recusa sem ela, `erro.rho_p_obrigatoria`), e o $K$ é o do quartzo, como a
  secção 5 admite de forma conservadora.
- **O $K$ efetivo** (`agentes.k_efetivo`): com quartzo ou cavaco metálico, o $K$ do material (Tabela 3-2); com outro
  agente, o $K$ da Tabela 5-2, **só com alvo de aço**. Um agente que não é quartzo com um alvo que não é aço é
  recusado: a norma não tem dado para isso (D-2026-12-17-2, leitura 11). O expoente $n$ e $\rho_t$ são sempre os do
  material.
- **A massa específica da partícula**: a que o usuário der; sem ela, a da Tabela 5-1 do agente.

## 5. O fator de geometria — secção 4.3, Tabela 4-2

Os modelos supõem um trecho reto a montante de mais de $10\,D$. Com menos que isso entre componentes, a previsão é
multiplicada pelo $GF$ da Tabela 4-2 (a norma o dá como orientação). O programa (`core.dnv.fator_geometria`) tem
cinco arranjos: isolado, no mesmo plano, fora do plano, desconhecido e informado à mão. Sem informação sobre o
isométrico, as secções 4.7, 4.8 e 4.9 mandam $GF = 2$, e o arranjo «desconhecido» é isso. Para «fora do plano» a
tabela dá uma faixa: o usuário escolhe dentro dela, e o padrão é o extremo conservador (D-2026-12-17-2, leitura 9).
Um $GF$ informado à mão tem de ser $\ge 1$.

O $GF$ entra na curva (Eq. 4.34 a 4.36), no tê cego (4.47 a 4.49), na redução (4.55 a 4.57), na carcaça flexível (pelo
modelo de curva) e na galeria de choke (pelo modelo de curva). O tubo reto (4.21, 4.22), a solda (4.26, 4.27) e a
sonda (4.61, 4.62) não o têm na norma, e o programa não o aplica a eles.

## 6. O escoamento — secção 4.4.2

### 6.1 As velocidades e a mistura (Eq. 4.6 a 4.11)

$$U_p = V_m = V_{ls} + V_{gs} \qquad \text{(Eq. 4.6)}$$

$$V_{ls} = \frac{4\,m_l}{\rho_l\,\pi\,D^2} \qquad \text{(Eq. 4.7)} \qquad\qquad
V_{gs} = \frac{4\,m_g}{\rho_g\,\pi\,D^2} \qquad \text{(Eq. 4.8)}$$

$$\rho_m = \frac{\rho_l\,V_{ls} + \rho_g\,V_{gs}}{V_{ls} + V_{gs}} \qquad \text{(Eq. 4.9)} \qquad\qquad
\mu_m = \frac{\mu_l\,V_{ls} + \mu_g\,V_{gs}}{V_{ls} + V_{gs}} \qquad \text{(Eq. 4.10)}$$

$$\nu_m = \frac{\mu_m}{\rho_m} \qquad \text{(Eq. 4.11)}$$

Código: `core/dnv/escoamento/superficial.py`, `mistura.py`, `estado.py`. O programa tem três caminhos de entrada:

- **velocidades superficiais**: $V_{ls}$ e $V_{gs}$ dadas, com as propriedades de cada fase;
- **vazões mássicas**: $m_l$ e $m_g$ [kg/s] dadas; $V_{ls}$ e $V_{gs}$ pelas Eq. 4.7 e 4.8;
- **black oil**: secção 6.2.

Em todos: $U_p = V_m$ e a vazão real $Q_m = V_m\,A_{pipe}$, com $A_{pipe} = \frac{\pi}{4}D^2$ (a Eq. 4.16
invertida; é a vazão de que a Eq. 4.20 e a galeria de choke precisam). Uma fase ausente ($V = 0$) não entra nas
médias, e a propriedade dela pode faltar; faltando a de uma fase presente, a conta diz qual
(`erro.falta_propriedade`). Com $V_{ls} + V_{gs} = 0$ não há mistura e a conta é recusada (`erro.sem_escoamento`).

### 6.2 O modelo black oil (Tabela 4-3, Eq. 4.12 a 4.18)

As constantes da condição padrão ($P_0$, $T_0$, $R$) e os padrões das propriedades ($\rho_o$, $\rho_w$, $MW$, $Z$)
são os da Tabela 4-3 (no código: `P0_BARA`, `T0_K`, `R_UNIVERSAL`, `BLACK_OIL_PADRAO` em
`core/dnv/constantes.py`). A temperatura entra em °C na tela e vira kelvin por $T = T_{°C} + 273.15$.

$$WC = \frac{Q_w}{Q_o + Q_w} \qquad \text{(Eq. 4.12)} \qquad\qquad GOR = \frac{Q_g}{Q_o} \qquad \text{(Eq. 4.13)}$$

O programa escreve com duas abreviações exatas: a razão água-óleo $r_w = \frac{WC}{1 - WC} = \frac{Q_w}{Q_o}$ e o
volume real de gás por Sm³, $f_g = \frac{P_0\,T\,Z}{P\,T_0}$:

$$Q_m = Q_o\,\frac{1 + r_w + GOR\,f_g}{24\cdot3600} \qquad \text{(Eq. 4.14)}$$

$$A_{pipe} = \frac{\pi}{4}D^2 \qquad \text{(Eq. 4.15)} \qquad\qquad V_m = \frac{Q_m}{A_{pipe}} \qquad \text{(Eq. 4.16)}$$

$$\rho_m = \frac{\rho_o + r_w\,\rho_w + GOR\,\dfrac{P_0\,MW\cdot10^5}{R\,T_0}}{1 + r_w + GOR\,f_g} \qquad \text{(Eq. 4.17)}$$

$$\mu_m = \frac{\mu_o + r_w\,\mu_w + GOR\,f_g\,\mu_g}{1 + r_w + GOR\,f_g} \qquad \text{(Eq. 4.18)}$$

Código: `core/dnv/escoamento/black_oil.py`. As leituras da norma:

- na Eq. 4.14 a norma imprime «$P_o$» no termo do gás; nas Eq. 4.17 e 4.18 o mesmo termo leva $P_0$, e «$P_o$» não é
  definido na Tabela 4-3. Usa-se $P_0$ (D-2026-12-17-2, leitura 1);
- a Tabela 4-3 imprime a unidade de $R$ como «J/kgK»; com $MW$ em kg/kmol só J/(kmol·K) fecha a conta, e é a unidade
  usada (leitura 5).

As viscosidades $\mu_o$, $\mu_w$ e $\mu_g$ entram na Eq. 4.18 mas não estão na Tabela 4-3: são entradas obrigatórias,
sem padrão. A formulação é por Sm³ de óleo: exige $Q_o > 0$ e $WC < 1$ (`erro.black_oil_sem_oleo`).

As velocidades superficiais e as massas específicas de fase não são saídas da norma neste modelo; o programa as
separa dos próprios termos das Eq. 4.14 e 4.17, só para conferir a Tabela 4-1:

$$V_{ls} = \frac{Q_o\,(1 + r_w)}{86\,400\,A_{pipe}},\qquad V_{gs} = \frac{Q_o\,GOR\,f_g}{86\,400\,A_{pipe}},$$

$$\rho_l = \frac{\rho_o + r_w\,\rho_w}{1 + r_w},\qquad \rho_g = \frac{P_0\,MW\cdot10^5}{R\,T_0\,f_g},\qquad
\mu_l = \frac{\mu_o + r_w\,\mu_w}{1 + r_w}.$$

A régua confere que essas fases, levadas às Eq. 4.9 e 4.10, devolvem o $\rho_m$ e o $\mu_m$ das Eq. 4.17 e 4.18.

## 7. A areia — secção 4.4.3

$$m_p = m_m\cdot ppmW\cdot10^{-6} \qquad \text{(Eq. 4.19)} \qquad\qquad
m_p = \rho_p\,\frac{m_m}{\rho_m}\,ppmV\cdot10^{-6} \qquad \text{(Eq. 4.20)}$$

com $m_m = \rho_m\,Q_m$ a vazão mássica total da mistura. A secção também admite g/s e ton/ano:

$$m_p = \frac{g/s}{1000}, \qquad m_p = \frac{(ton/ano)\cdot1000}{t_{ano}}.$$

Código: `core/dnv/areia.py`. O ppmV muda com a pressão e a temperatura (a norma avisa): ele vale na condição em que a
vazão real foi calculada. A concentração que $m_p$ representa, $ppmV = \frac{m_p}{\rho_p\,Q_m}\cdot10^{6}$ (a Eq. 4.20
invertida, `ppmv_equivalente`), é conferida contra o limite de concentração da Tabela 4-1 em toda conta. A massa
total $M_p$, quando dada (em toneladas), dá a perda acumulada $E$.

## 8. A faixa de aplicação — secção 4.2, Tabela 4-1

A Tabela 4-1 limita o diâmetro da partícula, as massas específicas da partícula e do alvo, o diâmetro do tubo, o raio
da curva, as velocidades superficiais, as massas específicas e as viscosidades das fases e a concentração de
partículas. O programa (`core/dnv/limites.py`, `TABELA_4_1`) confere cada parâmetro que a conta usou e, fora da
faixa (fronteiras incluídas na faixa), dá o aviso `aviso.fora_tabela_4_1` com o parâmetro, o valor, a faixa e a
unidade; a conta segue. Uma fase ausente não é conferida. Cada modelo confere os parâmetros que usa (a curva, por
exemplo, confere $D$, $d_p$, $\rho_p$, $\rho_t$ e $R$); o executor confere a concentração em toda conta e, no tubo reto
e na solda a jusante (cujos modelos não usam a partícula), o diâmetro e a massa específica da partícula.

## 9. Os componentes — secções 4.5 a 4.12

### 9.1 As saídas comuns e o $C_{unit}$

Quase todos os modelos têm a forma «uma perda de espessura por massa de areia $X$ [m/kg] vezes fatores». Com $X$ já
com todos os fatores do modelo, as três saídas são (`core/dnv/componentes/saidas.py`):

$$E_{L,m} = X\cdot10^{6}\ \ \text{[mm/ton]},\qquad E_{L,y} = X\,m_p\,C_{unit}\ \ \text{[mm/ano]},\qquad
E = X\,M_p\cdot10^{3}\ \ \text{[mm]},$$

$$C_{unit} = 1000\cdot3600\cdot24\cdot365 = 3.1536\cdot10^{10} \qquad \text{(Eq. 4.24, 4.33, 4.46, 4.54, 4.60)}$$

(o $10^6$ das Eq. 4.34, 4.47, 4.55 e 4.61 converte m/kg em mm/ton; o $10^3$ das Eq. 4.36, 4.49 e 4.57 converte m em
mm com $M_p$ em kg). A norma imprime «$= 3.15\cdot10^{10}$» ao lado do produto; o programa usa o produto exato
(`core.dnv.constantes.C_UNIT`, D-2026-12-17-2, leitura 4). A consequência aceita: os resultados anuais diferem do
produto com $3.15\cdot10^{10}$ em $+0.11\,\%$.

### 9.2 O tubo reto liso — secção 4.5 (Eq. 4.21 e 4.22)

$$E_{L,m} = 8.0\cdot10^{-10}\,U_p^{2.6}\,D^{-2} \qquad \text{[mm/ton]} \qquad \text{(Eq. 4.21)}$$

$$E_{L,y} = 2.5\cdot10^{-5}\,U_p^{2.6}\,D^{-2}\,m_p \qquad \text{[mm/ano]} \qquad \text{(Eq. 4.22)}$$

Código: `core/dnv/componentes/tubo_reto.py`. Escoamento turbulento; a correlação não depende da massa específica, da
viscosidade nem do tamanho da partícula. Foi estabelecida para tubo vertical e vale, conservadoramente, para
horizontal com a areia dispersa. As duas equações vão **como impressas** (D-2026-12-17-2, leitura 10): como
$8.0\cdot10^{-10}\cdot t_{ano}/1000 = 2.52288\cdot10^{-5}$, que a norma arredonda para $2.5\cdot10^{-5}$, a
$E_{L,y}$ da Eq. 4.22 é $0.9\,\%$ menor que $E_{L,m}\times$ (carga anual); o intermediário `E_Lm_x_carga_anual`
mostra a segunda forma. A perda acumulada não é dada pela secção 4.5: é $E = E_{L,m}\,M_p$ [mm, com $M_p$ em ton]
(a Eq. 4.5).

### 9.3 A junta soldada — secção 4.6 (Eq. 4.23 a 4.27)

**O lado de face para o escoamento** (o procedimento de 5 passos):

1. $\alpha$ = o ângulo entre a solda e o escoamento; desconhecido, $\alpha = 60°$ (o valor conservador da norma), com
   o aviso `aviso.solda_angulo_padrao`;
2. $F(\alpha)$ pela função do material (Eq. 3.3 ou 3.4);
3. $$A_t = \frac{\pi D^2}{4\sin\alpha} = \frac{A_{pipe}}{\sin\alpha} \qquad \text{(Eq. 4.23)}$$
   e o $C_{unit}$ da Eq. 4.24;
4. $$C_2 = \begin{cases} x, & x < 1\\ 1, & x \ge 1\end{cases}, \qquad x = \frac{10^6\,d_p}{30\,\rho_m^{1/2}}
   \qquad \text{(Eq. 4.25)}$$
5. $$E_{L,y} = K\,F(\alpha)\,U_p^{\,n}\,\frac{\sin\alpha}{\rho_t\,A_{pipe}}\,C_2\,C_{unit}\,m_p
   \qquad \text{[mm/ano]} \qquad \text{(Eq. 4.26)}$$

A Eq. 4.26 vem com o $K$ e o $n$ do aço fixos ao lado dela. O programa usa o $K$ efetivo e o $n$ do material
escolhido; com um material que não é aço, dá o aviso `aviso.modelo_so_aco` (o modelo foi estabelecido para aço). Com
um aço da Tabela 3-2 e a areia de quartzo, o $K$ e o $n$ são os da Eq. 4.26 e a conta é a dela ao bit; com outro
agente da Tabela 5-2 sobre aço, entra o $K$ desse agente (secção 4). A norma lembra que a erosão na face arredonda o cordão e
normalmente não limita a integridade.

**O lado a jusante** (a turbulência do desprendimento de vórtices), com $h$ a altura do cordão [m]:

$$E_{L,y} = 3.3\cdot10^{-2}\,\big(7.5\cdot10^{-4} + h\big)\,U_p^{2.6}\,D^{-2}\,m_p \qquad \text{[mm/ano]} \qquad
\text{(Eq. 4.27)}$$

A secção 4.6 dá só a forma anual. A forma por tonelada sai da mesma equação dividida pela carga anual
($m_p\,t_{ano}/1000$ ton/ano), a relação das Eq. 4.3 e 4.4; ela é anotada como derivada. A geometria é a inicial da
solda (a mudança dela ao erodir não é considerada). Código: `core/dnv/componentes/solda.py`.

### 9.4 A curva — secção 4.7 (Eq. 4.28 a 4.36)

1. O ângulo característico de impacto, com $R$ o raio de curvatura **em número de diâmetros**:
   $$\alpha = \arctan\frac{1}{\sqrt{2R}} \qquad \text{(Eq. 4.28)}$$
2. Os grupos adimensionais:
   $$A = \frac{\rho_m^2\,\tan\alpha\,U_p\,D}{\rho_p\,\mu_m} = \frac{Re_D\,\tan\alpha}{\beta},\qquad
   \beta = \frac{\rho_p}{\rho_m} \qquad \text{(Eq. 4.29)}$$
3. O diâmetro crítico relativo da partícula:
   $$\gamma_c = \frac{d_{p,c}}{D} = \begin{cases} \dfrac{1}{\beta\,[1.88\ln A - 6.04]}, & 0 < \gamma_c < 0.1\\[2mm]
   0.1, & \gamma_c > 0.1 \ \text{ou}\ \gamma_c \le 0\end{cases} \qquad \text{(Eq. 4.30)}$$
   com $\gamma = d_p/D$.
   Quando $1.88\ln A - 6.04 = 0$ o quociente não existe: é o limite em que $\gamma_c\to\pm\infty$, e a própria
   equação manda $0.1$ dos dois lados; o programa usa $0.1$ (`curva.gama_critico`). Nota: com $\gamma_c$
   exatamente $0.1$ a equação não diz o ramo; os dois dão $0.1$.
4. A correção do tamanho da partícula:
   $$G = \begin{cases} \gamma/\gamma_c, & \gamma < \gamma_c\\ 1, & \gamma \ge \gamma_c\end{cases}
   \qquad \text{(Eq. 4.31)}$$
5. A área exposta:
   $$A_t = \frac{\pi D^2}{4\sin\alpha} = \frac{A_{pipe}}{\sin\alpha} \qquad \text{(Eq. 4.32)}$$
6. $F(\alpha)$ pela função do material, com o $\alpha$ do passo 1;
7. $C_1 = 2.5$ (o fator de modelo e geometria: impactos múltiplos, concentração na parte de fora da curva,
   incerteza do modelo);
8. o $C_{unit}$ da Eq. 4.33;
9. as perdas:
   $$E_{L,m} = \frac{K\,F(\alpha)\,U_p^{\,n}}{\rho_t\,A_t}\,G\,C_1\,GF\cdot10^{6} \qquad \text{[mm/ton]} \qquad
   \text{(Eq. 4.34)}$$
   $$E_{L,y} = \frac{K\,F(\alpha)\,U_p^{\,n}}{\rho_t\,A_t}\,G\,C_1\,GF\,m_p\,C_{unit} \qquad \text{[mm/ano]} \qquad
   \text{(Eq. 4.35)}$$
   $$E = \frac{K\,F(\alpha)\,U_p^{\,n}}{\rho_t\,A_t}\,G\,C_1\,GF\,M_p\cdot10^{3} \qquad \text{[mm]} \qquad
   \text{(Eq. 4.36)}$$

Código: `core/dnv/componentes/curva.py`. O modelo de curva é também a base da carcaça flexível (9.8) e da galeria de
choke (9.9), que trocam $C_1$ e as entradas geométricas; por isso $C_1$ é parâmetro no código. O modelo depende só de
$R$: a deflexão da curva não entra (o desenho a mostra com 90°, e a rota a mostra sem a usar).

### 9.5 O tê cego — secção 4.8 (Eq. 4.37 a 4.49)

1. Os grupos:
   $$\gamma = \frac{d_p}{D}\ \ \text{(Eq. 4.37)},\qquad \beta = \frac{\rho_p}{\rho_m}\ \ \text{(Eq. 4.38)},\qquad
   Re_D = \frac{V_m\,D}{\nu_m}\ \ \text{(Eq. 4.39)}$$
   Para $\beta < 40$:
   $$\gamma_c = \frac{0.14}{\beta}\ \ \text{(Eq. 4.40)},\qquad
   c = \begin{cases} \dfrac{19}{\ln Re_D}, & \gamma < \gamma_c\\ 0, & \gamma \ge \gamma_c\end{cases}\ \ \text{(Eq. 4.41)},$$
   $$C_1 = \frac{3}{\beta^{0.3}}\ \ \text{(Eq. 4.42)}$$
   Para $\beta \ge 40$:
   $$b = \Big[\ln\Big(\frac{Re_D}{10\,000} + 1\Big) + 1\Big]^{-0.6} - 1.2,\qquad
   \gamma_c = 0.0035\Big(\frac{\beta}{40}\Big)^{b},$$
   $$c = \begin{cases} \dfrac{19}{\ln Re_D}, & \gamma < \gamma_c\\ -0.3\,\big(1 - 1.01^{\,40-\beta}\big), &
   \gamma \ge \gamma_c\end{cases},\qquad C_1 = 1.0 \qquad \text{(Eq. 4.43)}$$
2. $$G = \Big(\frac{\gamma}{\gamma_c}\Big)^{c} \qquad \text{(Eq. 4.44)}$$
3. $$A_t = \frac{\pi D^2}{4} \qquad \text{(Eq. 4.45)}$$
4. o $C_{unit}$ da Eq. 4.46;
5. $$E_{L,m} = \frac{K\,U_p^{\,n}}{\rho_t\,A_t}\,G\,C_1\,GF\cdot10^{6}\ \ \text{(Eq. 4.47)},$$
   $$E_{L,y} = \frac{K\,U_p^{\,n}}{\rho_t\,A_t}\,G\,C_1\,GF\,m_p\,C_{unit}\ \ \text{(Eq. 4.48)},$$
   $$E = \frac{K\,U_p^{\,n}}{\rho_t\,A_t}\,G\,C_1\,GF\,M_p\cdot10^{3}\ \ \text{(Eq. 4.49)},\qquad U_p = V_m.$$

O tê não tem $F(\alpha)$ (o impacto é frontal na parede cega). As leituras (D-2026-12-17-2):

- o ramo que a norma rotula «$b \ge 40$» é o ramo $\beta \ge 40$: o anterior é «$\beta < 40$» e $b$ só é definido
  dentro dele (leitura 3);
- a Eq. 4.48 imprime $m_p$ duas vezes; com $m_p^2$ a unidade não sai mm/ano e a equação deixaria de ser a 4.47 vezes a
  carga anual, como nas curvas (4.35) e nas reduções (4.56). Usa-se $m_p$ uma vez (leitura 2).

$Re_D \le 1$ deixa $19/\ln Re_D$ sem sentido (o modelo é para escoamento turbulento) e é recusado
(`erro.reynolds_baixo`). Código: `core/dnv/componentes/te_cego.py`.

### 9.6 A redução — secção 4.9 (Eq. 4.50 a 4.57)

O ângulo $\alpha$ é o da parede cônica com o eixo; o modelo vale para $\alpha \in [10°, 80°]$ (fora disso, o aviso
`aviso.reducao_angulo`). $D_2 \ge D_1$ é recusado.

1. $F(\alpha)$ pela função do material (a norma diz «dúctil» para os aços; um material frágil usa a Eq. 3.4, pela
   coluna da Tabela 3-2);
2. $$A_t = \frac{\pi}{4\sin\alpha}\,\big(D_1^2 - D_2^2\big) \qquad \text{(Eq. 4.50)}$$
3. $$A_{ratio} = 1 - \Big(\frac{D_2}{D_1}\Big)^2 \qquad \text{(Eq. 4.51)}$$
4. $$U_p = V_{m,2} = V_{m,1}\,\Big(\frac{D_1}{D_2}\Big)^2 \qquad \text{(Eq. 4.52)}$$
5. o $C_2$ da Eq. 4.53 (a mesma forma da Eq. 4.25);
6. o $C_{unit}$ da Eq. 4.54;
7. $$E_{L,m} = \frac{K\,F(\alpha)\,U_p^{\,n}}{\rho_t\,A_t}\,A_{ratio}\,C_2\,GF\cdot10^{6}\ \ \text{(Eq. 4.55)},$$
   $$E_{L,y} = \frac{K\,F(\alpha)\,U_p^{\,n}}{\rho_t\,A_t}\,A_{ratio}\,C_2\,GF\,m_p\,C_{unit}\ \ \text{(Eq. 4.56)},$$
   $$E = \frac{K\,F(\alpha)\,U_p^{\,n}}{\rho_t\,A_t}\,A_{ratio}\,C_2\,GF\,M_p\cdot10^{3}\ \ \text{(Eq. 4.57)}.$$

$\rho_m$ e o $GF$ são os da linha de montante (o caso). Código: `core/dnv/componentes/reducao.py`.

### 9.7 A sonda intrusiva — secção 4.10 (Eq. 4.58 a 4.63)

O modelo vale para o ângulo da superfície da sonda entre 10° e 90° (típico $45° \pm 15°$; abaixo de 10°, o aviso
`aviso.sonda_angulo`) e supõe a areia distribuída por igual na seção do tubo.

1. $$A_t = \frac{\pi}{4}D^2\,\frac{1}{\sin\alpha} \qquad \text{(Eq. 4.58)}$$
2. $F(\alpha)$ pela curva do material ou, conservadoramente, $F(\alpha) = 1$ (a norma dá as duas; a caixa
   «F(α) = 1» da tela escolhe a segunda);
3. o $C_2$ da Eq. 4.59;
4. o $C_{unit}$ da Eq. 4.60;
5. $$E_{L,m} = \frac{K\,U_p^{\,n}\,F(\alpha)}{A_t\,\rho_t}\,C_2\cdot10^{6}\ \ \text{(Eq. 4.61)},$$
   $$E_{L,y} = \frac{K\,U_p^{\,n}\,F(\alpha)}{A_t\,\rho_t}\,C_2\,m_p\,C_{unit}\ \ \text{(Eq. 4.62)}.$$

**A vazão de areia pela erosão medida na sonda** (a inversa):

$$m_p = \frac{E_{L,measured}}{E_{L,m}\,C'_{unit}},\qquad C'_{unit} = \frac{3600\cdot24\cdot365}{1000} = 3.1536\cdot10^{4}
\qquad \text{(Eq. 4.63)}$$

com $E_{L,measured}$ em mm/ano e $E_{L,m}$ em mm/ton (o «$3.15\cdot10^4$» impresso é o produto arredondado,
D-2026-12-17-2, leitura 4). A norma avisa que a inversa não deve ser usada com $V_m < 5$ m/s; o programa dá o aviso
`aviso.sonda_inversa_v_baixa`. A inversa está no código (`core.dnv.componentes.sonda.vazao_areia_medida`, com a
régua), **ainda sem janela**. Código: `core/dnv/componentes/sonda.py`.

### 9.8 O duto flexível com carcaça intertravada — secção 4.11

A norma não traz modelo novo: manda usar o modelo de curva (9.4) com estas regras:

a) $D$ = o **menor** diâmetro interno da carcaça;

b) $R$ = o menor raio de curvatura em operação, considerando o comportamento dinâmico; de forma conservadora, o MBR
   de projeto. Na Eq. 4.28, $R$ entra em diâmetros: $R = \text{MBR}/D$;

c) um fator mínimo de 2 para a borda de ataque da carcaça, aplicado por cima do modelo de curva;

d) a erosão tolerável da carcaça: 10 % da espessura da fita, salvo outra indicação do fabricante.

$$E^{\text{flex}} = GF_{\text{carcaça}}\cdot E^{\text{curva}}\big(D_{\min},\,R = \text{MBR}/D_{\min},\,GF\big),\qquad GF_{\text{carcaça}} \ge 2,$$

para as três saídas. A leitura (D-2026-12-17-2, leitura 7, confirmada): o fator da carcaça **multiplica** o resultado
do modelo de curva, que já leva o $GF$ do arranjo da Tabela 4-2. Com a espessura da fita $t_{fita}$ [mm] e a fração
tolerável $f$ (padrão 0.10):

$$e_{tol} = f\,t_{fita}\ \text{[mm]},\qquad t_{vida} = \frac{e_{tol}}{E_{L,y}}\ \text{[ano]}\ \ (E_{L,y} > 0).$$

O modelo de curva vale para flexíveis até $R = 50\,D$; acima disso, o aviso `aviso.flexivel_r_maximo` (a conta
segue). Código: `core/dnv/componentes/flexivel.py`.

### 9.9 A galeria de choke — secção 4.12.5, Tabela 4-5

O modelo de curva (9.4) com as entradas da Tabela 4-5: $R$ = o raio da galeria [m], $D$ = a folga entre a gaiola e o
corpo [m], $H$ = a altura efetiva da galeria [m], e

$$A_g = 2\,H\,D,\qquad U_p = \frac{3}{4}\,\frac{Q_m}{A_g},$$

com $Q_m$ a vazão real [m³/s] e o $C_1$ da Tabela 4-5 (no código, `C1_GALERIA` em
`core/dnv/componentes/choke_galeria.py`) no lugar do da curva. A leitura (D-2026-12-17-2, leitura 6): a Tabela 4-5 dá
$R$ em metros e a Eq. 4.28 pede $R$ em diâmetros; converte-se $R/D$ com $D$ = a folga. Os outros parâmetros do modelo
de curva ($A_t$ pela Eq. 4.32 com $D$ = a folga, $\gamma = d_p/D$, o $GF$) seguem a secção 4.7. A norma valida o
modelo contra CFD e poucos ensaios em escala real e diz que ele não é mais preciso que um fator $\pm3$: o resultado
leva sempre o aviso `aviso.choke_incerteza`.

## 10. A abertura mínima de choke — secção 4.12.3, Figura 4-8

A velocidade de estrangulamento:

$$V_c = \left(\frac{4\,(P_1 - P_2)}{\rho_{1,m} + \rho_{2,m}}\right)^{1/2}\ \text{[m/s]},\qquad P\ \text{em Pa}
\ (P_{Pa} = 10^5\,P_{bara}).$$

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
- **$V_c$ × queda de pressão**: a mesma equação com $\rho_{1,m}$, $\rho_{2,m}$ e $P_1$ do caso fixos, em
  $N = 201$ pontos igualmente espaçados $\Delta P_i = P_1\,i/(N - 1)$, de $\Delta P = 0$ a $\Delta P = P_1$; e as
  quedas em que $V_c$ alcança cada fronteira de coluna, pela inversa exata
  $$P_1 - P_2 = \frac{V_c^2\,(\rho_{1,m} + \rho_{2,m})}{4}.$$
  Numa linha real $\rho_{2,m}$ muda com $P_2$: a curva é a equação com os números do caso, não um modelo do escoamento.

## 11. Os parâmetros de erosão por ensaio — Apêndice B.10

Com $N$ velocidades de ensaio $u_{p,i}$ (em ordem) e a perda medida a $F(\alpha) = 1$, $E_{90}(u_{p,i})$ [kg/kg]:

$$n = \frac{1}{N - 1}\sum_{i=1}^{N-1}\frac{\ln\big[E_{90}(u_{p,i+1})/E_{90}(u_{p,i})\big]}{\ln\big[u_{p,i+1}/u_{p,i}\big]},
\qquad K = \frac{1}{N}\sum_{i=1}^{N}\frac{E(u_{p,i})}{u_{p,i}^{\,n}}.$$

Exige $N \ge 2$, velocidades distintas e perdas positivas. Código: `core/dnv/ensaio_material.py` (`ajustar`), com a
régua; **ainda sem janela**.

## 12. A rota — D-2026-12-18-6 (confirmada)

A rota é uma análise que depende de **uma** análise de erosão (a base). Nenhuma física nova: cada componente da rota é
o executor da secção 2 com o caso da base e um campo trocado — o componente e, na curva, o $R$ do nó
(`core/dnv/rota.py`).

**A geometria** (`core/geometria/rota.py`): os nós $P_i = (x, y, z)$ [m], $x$ para o leste, $y$ para o norte, $z$
para cima; o escoamento vai do primeiro nó ao último.

- O comprimento verdadeiro de um trecho é a distância euclidiana em 3D, $L = \lVert P_{i+1} - P_i\rVert$
  (`math.dist`); o comprimento total usa `math.fsum`.
- A deflexão num nó interno, com $v_1 = P_i - P_{i-1}$ e $v_2 = P_{i+1} - P_i$:
  $$\delta = \operatorname{atan2}\big(\lVert v_1\times v_2\rVert,\; v_1\cdot v_2\big)\ \ [°],\qquad 0° \le \delta \le 180°.$$
  A conferência «a direção muda» é $\delta > 0$ **exato** (leitura 4).
- Entre dois nós, um tubo reto; curva e tê cego só num nó interno onde a direção muda; solda e sonda só onde ela
  não muda; redução só no último nó; uma mudança de direção sem curva nem tê é recusada (leitura 2).
- Os itens da rota, na ordem do escoamento: o componente do nó 1 (se houver), o trecho 1–2, o componente do nó 2, …
  O item de **maior** $E_{L,y}$ é o que governa (o primeiro, no empate).

**Os limites que a conta não esconde**: o modelo de curva usa só $R$ — a deflexão é mostrada e não entra (leitura 3);
a linha usa **um** estado de escoamento, o da base, sem hidráulica ao longo dela (leitura 1); o componente da própria
base não entra; a carcaça flexível e a galeria de choke não servem de base (o $D$ delas não é o diâmetro interno do
tubo).

## 13. O riser flexível — D-2026-12-19-1 (confirmada)

O riser é uma análise que depende de **uma** análise de erosão de duto flexível (a base). A conta é a da secção 9.8
(`core/dnv/riser.py`).

### 13.1 O raio por três pontos (Menger)

Para o perfil por pontos, o raio em cada ponto interno é o do círculo pelos três pontos vizinhos (a curvatura de
Menger, 1930). Com $v_1 = P_i - P_{i-1}$ e $v_2 = P_{i+1} - P_i$:

$$R_i = \frac{\lVert v_1\rVert\,\lVert v_2\rVert\,\lVert v_1 + v_2\rVert}{2\,\lVert v_1\times v_2\rVert}$$

— o raio do círculo circunscrito ao triângulo, $R = abc/(4\,\text{Área})$, com $\text{Área} = \lVert v_1\times
v_2\rVert/2$. Para pontos sobre um círculo, $R$ sai igual ao raio dele, com qualquer espaçamento: não há suavização
nem parâmetro. O produto vetorial usa as diferenças dos pontos vizinhos (a forma que perde menos algarismos perto do
reto). Três pontos alinhados (o produto vetorial zero **exato**) dão $R = \infty$; as duas pontas não têm raio; dois
pontos seguidos iguais são recusados. Código: `core/geometria/curvatura.py`.

O comprimento ao longo do perfil é a soma das cordas, $s_k = \sum_{j \le k}\lVert P_j - P_{j-1}\rVert$, com a soma
compensada de Neumaier (1974): a cada parcela, o erro de arredondamento da adição é guardado e devolvido no fim, para
que o $s$ do último de milhares de pontos não acumule o erro de cada parcela. É o comprimento da poligonal, não o do
arco. O desenho do perfil usa a coordenada horizontal desenvolvida $u$, a soma das distâncias horizontais com a mesma
compensação.

### 13.2 A catenária estática

O modelo (derivado aqui, não lido de norma): um cabo inextensível, sem rigidez à flexão, com peso submerso $w$ por
metro constante, sem corrente e sem movimento do topo. A tração horizontal $H$ é a mesma em todo ponto, e o
equilíbrio de um trecho $ds$ dá

$$H\,\frac{d^2z}{dx^2} = w\,\frac{ds}{dx} = w\,\sqrt{1 + \Big(\frac{dz}{dx}\Big)^2}.$$

Com a origem no ponto de toque (TDP: $x = 0$, $z = 0$, tangente horizontal, fundo plano) e $a = H/w$:

$$z(x) = a\,\big(\cosh(x/a) - 1\big),\qquad s(x) = a\,\sinh(x/a),$$

e a curvatura $\kappa = z''/(1 + z'^2)^{3/2} = 1/\big(a\cosh^2(x/a)\big)$, então

$$R = a\cosh^2(x/a) = a + \frac{s^2}{a}.$$

O menor raio está no TDP e vale $a$. No topo, à altura $h$ acima do fundo e com a tangente a $\theta$ da **vertical**,
$dz/dx = \cot\theta = \sinh(X/a)$, então $\cosh(X/a) = 1/\sin\theta$ e

$$a = \frac{h\,\sin\theta}{1 - \sin\theta},\qquad S = a\cot\theta\ \ \text{(o comprimento suspenso)},\qquad
X = a\,\operatorname{asinh}(\cot\theta).$$

O programa calcula em função do arco desde o TDP, sem $\cosh$ grande nem cancelamento perto do TDP:

$$x(s) = a\,\operatorname{asinh}(s/a),\qquad z(s) = \sqrt{a^2 + s^2} - a = \frac{s^2}{\sqrt{a^2 + s^2} + a},\qquad
R(s) = \frac{a^2 + s^2}{a},$$

e $1 - \sin\theta = 2\sin^2\!\big((90° - \theta)/2\big)$, a forma sem cancelamento quando $\theta \to 90°$. Exige
$h > 0$ e $0° < \theta < 90°$. Os pontos vão do topo ao TDP a cada $\Delta s$ de arco medido do TDP ($s = k\,\Delta s$),
mais o topo exato. O modelo **não tem** rigidez à flexão, corrente, movimento da unidade, dinâmica, fundo inclinado
nem o trecho apoiado depois do TDP: é um perfil de referência. Código: `core/geometria/catenaria.py`.

### 13.3 O raio da conta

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

### 13.4 A seção do duto flexível — D-2026-12-19-6 (confirmada)

A seção é **só desenho**: nenhuma camada entra na conta da erosão. Os tipos de camada, as famílias II e III e a
conferência da pilha seguem a especificação de dutos flexíveis não aderidos (API RP 17B, 5.ª edição, 2014: a
Tabela 1, as camadas; a Tabela 2, as famílias de produto; a secção 4.3.4; a Figura 6 b), a pilha do furo rugoso).
Código: `core/geometria/secao_flexivel.py`, que cita a fonte de cada regra.

- **A pilha típica** de cada família: as camadas que a Tabela 2 dá à família nas linhas das funções que não são
  opcionais, de dentro para fora na ordem da Figura 6 b), com duas armaduras de tração; as opcionais e as não
  estruturais ficam para o usuário.
- **A conferência** (só com camadas; avisos, nunca erro): com a família, cada tipo da pilha típica tem de aparecer e
  a família II não tem armadura de pressão; com ou sem família, as armaduras de tração em número par e 13 regras de
  ordem da forma «o tipo A fica dentro do tipo B» (todas as camadas A dentro de todas as B, ou dentro da B mais de
  fora quando a especificação admite mais de uma capa externa). Cada aviso diz os números das camadas.
- O diâmetro externo desenhado é $D + 2\sum t_k/1000$ [m] (as espessuras em mm, somadas com `math.fsum`).

## 14. A cadeia das análises — D-2026-12-18-5

```mermaid
flowchart LR
    E1["Erosão (base)<br/>tipo erosao"] --> R1["Rota<br/>tipo rota"]
    E2["Erosão de duto flexível (base)<br/>tipo erosao"] --> S1["Riser<br/>tipo riser"]
    C1["Abertura mínima de choke<br/>tipo choke_abertura"]
```

Cada cálculo é uma análise (`core/analises.py`): o identificador, o tipo, o nome, as entradas como o usuário as deixou
e as dependências. Um registro de tipos diz como validar as entradas e como calcular. O resultado não vai ao arquivo:
abrir um projeto não recalcula. Um tipo com base (a rota, o riser) só calcula com a base **calculada**; «Recalcular»
calcula antes as de cima que faltam. O estado de cada análise: não calculada, calculada, desatualizada, erro de
entrada, erro de cálculo, tipo desconhecido. O arquivo (`core/projeto.py`, formato 2) é JSON UTF-8 gravado de forma
atômica; a leitura é estrita (recusa chave repetida, NaN, infinito, formato desconhecido).

## 15. A sensibilidade, a vida e o F(α) — os gráficos de caso

### 15.1 A sensibilidade (`core/dnv/sensibilidade.py`)

Nenhuma física nova: cada ponto é `executor.calcular` sobre uma cópia do caso com **um** campo trocado, e o resultado
de cada ponto é o mesmo que a conta isolada daria (a régua compara ao bit). A grade é a progressão aritmética

$$x_i = a + (b - a)\,\frac{i}{N - 1},\qquad i = 0, \dots, N - 1,\qquad x_0 = a,\ x_{N-1} = b\ \text{exatos},$$

com $a < b$ e $2 \le N \le 2001$. Um ponto que a conta recusa volta com a chave do erro (a lacuna na curva), nunca
inventado nem pulado em silêncio.

### 15.2 A vida (`core/dnv/vida.py`)

Com $m_p$ constante, a massa de areia em $t$ anos é $M_p = m_p\,t\,t_{ano}/1000$ [ton], e a perda acumulada das
Eq. 4.36, 4.49 e 4.57 fica

$$E(t) = E_{L,y}\,t\ \text{[mm]},\qquad t_{vida} = \frac{e_{adm}}{E_{L,y}}\ \text{[ano]}\ \ (E_{L,y} > 0),$$

com $e_{adm}$ a sobre-espessura de erosão (dado do projeto). Com $E_{L,y} = 0$ a perda não avança e não há vida
finita. A geometria inicial vale o tempo todo (como a norma calcula). No tubo reto entra a $E_{L,y}$ da Eq. 4.22, a
mesma da tabela de resultados.

### 15.3 O F(α)

A curva de 0° a 90° em 181 pontos da mesma grade, com a função do material (Eq. 3.3 ou 3.4); o $\alpha$ do caso é
marcado: na curva, na carcaça e na galeria, o da Eq. 4.28; na solda de face, o do passo 1; na redução e na sonda, o
ângulo dado. O tê cego, o tubo reto e a solda a jusante não usam $F(\alpha)$, e a sonda com $F = 1$ também não.

## 16. Os desenhos e a vista 3D

Toda coordenada nasce em `core/geometria/`, sem Qt; a tela só pinta. Os tamanhos que não são dado (o afastamento das
cotas, os eixos, as setas, as marcas dos componentes) são frações da extensão do desenho e são ditos esquemáticos.
Os desenhos do projeto de exemplo, gerados pelo próprio programa, estão no manual do usuário (capítulos 8, 10, 11 e
12); por exemplo, a curva da secção 4.7 e o isométrico da rota:

![A curva do exemplo da secção 4.7](../figuras/pt/componente_curva.svg)

![O isométrico da rota do exemplo](../figuras/pt/rota_isometrico.svg)

Os textos e as setas das cotas têm o tamanho da tela (não escalam com o desenho). Ao exportar em SVG, a cena é
desenhada numa folha de 1200 unidades no lado maior; em PDF, a 96 pontos por polegada; em PNG, com 2400 px no lado
maior; e a área exportada conta os textos na escala da folha, repetindo a conta até ela não mudar
(`VistaModelo.area_exportada`, BUGS.md §25).

### 16.1 O desenho do componente

Os itens cotados estão em escala, com as mesmas entradas que o executor passa ao modelo (`desenho_componente.py`); os
comprimentos retos são esquemáticos. Na curva, o ponto de impacto na parede externa usa o $\alpha$ da Eq. 4.28; a
curva é desenhada com 90° de deflexão, que o modelo não usa.

### 16.2 O isométrico da rota (`core/geometria/isometrico.py`)

$$x' = (x - y)\cos30°,\qquad y' = z + (x + y)\sin30°,\qquad \cos30° = \frac{\sqrt3}{2},\ \sin30° = \frac12.$$

As distâncias no papel não são as verdadeiras: toda cota leva o comprimento verdadeiro do trecho em 3D. Um trecho
paralelo a $(1, 1, -1)$ projeta-se num ponto (uma propriedade da projeção). Os textos e as linhas de cota
arrastam-se presos ao seu ponto; o arranjo é guardado fora das entradas (D-2026-12-18-7).

### 16.3 A vista 3D (`core/geometria/cena3d.py`, `malha3d.py`; D-2026-12-19-5)

- **A curva da rota**: o arco de raio $R\,D$ tangente aos dois trechos. Com $w_a$ e $w_b$ as direções unitárias do
  trecho que chega e do que sai, a tangente $T = R\,D\tan(\delta/2)$ recua o fim de cada trecho, e
  $$C = (P - T\,w_a) + R\,D\,\hat n,\qquad \mathbf A(\vartheta) = C - R\,D\cos\vartheta\,\hat n + R\,D\sin\vartheta\,w_a,
  \quad \vartheta\in[0, \delta],$$
  com $\hat n$ a parte de $w_b$ perpendicular a $w_a$, normalizada, em $\lceil\delta/5°\rceil$ cordas iguais. Uma
  curva só se desenha assim quando cabe: em cada trecho, $T$ de cima $+$ $T$ de baixo $\le$ o comprimento, com todas
  as curvas no seu $R$ (a regra é simétrica); senão, canto, e a nota diz os nós. A conta usa $R$ como foi dado.
- **O tubo varrido** com raio $r$: nas pontas, o anel no plano perpendicular ao trecho, $P + r\,e_k$,
  $e_k = \cos\varphi_k\,u + \sin\varphi_k\,v$, $\varphi_k = 2\pi k/n$, com $(u, v, w)$ a base ortonormal destra; num
  ponto interno, o anel no plano bissetor de normal $b = (w_a + w_b)/\lVert w_a + w_b\rVert$:
  $$X_k = P + r\,e_k + t_k\,w_a,\qquad t_k = -\frac{r\,(e_k\cdot b)}{w_a\cdot b}.$$
  A reflexão no plano bissetor leva um cilindro no outro: $X_k$ está a $r$ do eixo dos dois trechos (a elipse da
  meia-esquadria, de semi-eixos $r$ e $r/\cos(\delta/2)$), sem fresta nem sobreposição. Acima de 90° de deflexão
  (`LIMITE_MITRA_GRAUS`), a junta redonda: uma esfera de raio $r$ no ponto.
- O diâmetro é o verdadeiro, sem exagero: na rota, o $D$ da base; no riser, o externo das camadas ou o $D$ da base. A
  linha de centro, na mesma cor, tem largura fixa na tela para não sumir numa rota longa.

### 16.4 O choke (D-2026-12-19-9)

O corte e a vista 3D são um **esquema** de choke de gaiola em ângulo, sem escala e sem cota: a análise não tem as
dimensões do choke. A posição do obturador é ilustrativa e não mostra a abertura.

### 16.5 As cores

Cada peça leva o índice do seu item, o mesmo nos desenhos 2D, no 3D, nas barras e na tabela; a cor vai do azul (a
menor $E_{L,y}$ da análise) ao vermelho (a maior).

### 16.6 Os números na tela (`idiomas/numeros.py`; D-2026-12-19-4)

Com $N$ casas (0 a 10; 3 por padrão): o ponto decimal fixo, `f"{x:.Nf}"` (o arredondamento do Python sobre o valor
binário exato); um valor diferente de zero com $\lvert x\rvert < 10^{-N}$ vai em notação científica com $N$ casas
na mantissa, `f"{x:.Ne}"`; infinito e NaN como o `repr`; o separador decimal é sempre o ponto. «Todos os dígitos» volta ao
`repr`. Nada disso muda um número do domínio.

## 17. A validação — o exemplo da secção 4.7 e o Apêndice E

Os casos estão no acervo, um arquivo só (`tests/baselines/fixture/casos_dnv.json`, D-2026-12-17-3): os números de
entrada, os valores que a norma imprime e os medidos (D-2026-12-18-3). Os números abaixo são o `repr` que o
programa calcula com esses casos (as réguas `tests/unit/test_dnv_validacao.py` os refazem a cada corrida da suíte); o
gráfico «Ensaios de validação» da aba Gráficos mostra os mesmos pontos.

### 17.1 O exemplo da secção 4.7

Uma curva de aço de 4″ ($D = 0.1$ m), $V_{ls} = 5$ m/s, $V_{gs} = 10$ m/s, $\rho_l = 800$, $\mu_l = 10^{-3}$,
$\rho_g = 100$, $\mu_g = 1.5\cdot10^{-5}$, $R = 1.5$, quartzo de 250 µm, 0.1 ton/ano, componente isolado. O programa:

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

### 17.2 Os ensaios do Apêndice E

O medido é $E'/M_p$ exato nas Tabelas E-1, E-2, E-3 e E-5 e a coluna medida da Tabela E-4 (os números estão no
acervo). O critério da norma, «dentro de ±2 do resultado do ensaio», é lido como o fator 2:
$\tfrac12 \le \text{programa}/\text{medido} \le 2$, fronteiras incluídas (D-2026-12-18-3, confirmada).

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

### 17.3 O programa contra o cálculo impresso da norma

Os critérios do acervo (D-2026-12-17-3): «arredondado» (o programa, arredondado às casas impressas, é igual ao
impresso) no exemplo da secção 4.7, em E-1, E-2 e nos casos 1 a 4 da E-4; «desvio» medido, com limite, em E-3
($+2.75\,\%$), nos casos 5 a 12 da E-4 (de $-7.3\,\%$ a $+2.4\,\%$) e em E-5 ($-7.79\,\%$ com $F(\alpha)$,
$-4.19\,\%$ com $F = 1$). A causa desses desvios não é determinável pelo Apêndice E, que não dá todas as entradas; eles
estão no mapa de débitos e **não** são «consertados» com fator de ajuste.

## 18. As leituras da norma — D-2026-12-17-2 (confirmadas pelo dono em 2026-12-17)

| # | onde | a leitura |
|---|---|---|
| 1 | Eq. 4.14 | o «$P_o$» do termo do gás é $P_0$, a pressão padrão, como nas Eq. 4.17 e 4.18 |
| 2 | Eq. 4.48 | o $m_p$ impresso duas vezes entra uma vez |
| 3 | Eq. 4.43 | o ramo «$b \ge 40$» é o ramo $\beta \ge 40$ |
| 4 | $C_{unit}$, Eq. 4.63 | o produto exato ($3.1536\cdot10^{10}$ e $3.1536\cdot10^{4}$), não o arredondado impresso |
| 5 | Tabela 4-3 | $R$ em J/(kmol·K) |
| 6 | Tabela 4-5 | o raio da galeria em metros dividido pela folga, para a Eq. 4.28 |
| 7 | secção 4.11 | o fator da carcaça multiplica o resultado do modelo de curva, que já leva o $GF$ do arranjo |
| 8 | Figura 4-8 | cada faixa fecha embaixo e abre em cima; a última coluna fecha em cima; acima dela, recusado |
| 9 | Tabela 4-2 | «fora do plano»: o $GF$ escolhido dentro da faixa da tabela, padrão o extremo conservador |
| 10 | Eq. 4.22 | como impressa; a diferença de 0.9 % para a Eq. 4.21 × carga anual fica à vista |
| 11 | Tabela 5-2 | agente que não é quartzo com alvo que não é aço: recusado |

## 19. A matriz de rastreio

Cada equação da norma que o programa usa → a função que a calcula → a régua que a refaz à mão com as constantes
literais da norma (tolerância relativa $10^{-12}$). A régua `tests/unit/test_manuais.py` confere que cada equação
citada no código está aqui, que cada função existe e que cada régua existe.

### 19.1 As equações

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

### 19.2 As tabelas, as figuras e os apêndices da norma que o programa usa

| referência | onde está no código | régua |
|---|---|---|
| Tabela 3-2 | `core.dnv.materiais.TABELA_3_2` | `tests/unit/test_dnv_equacoes.py::test_tabelas_3_2_5_1_5_2` |
| Tabela 4-1 | `core.dnv.limites.TABELA_4_1` | `tests/unit/test_dnv_equacoes.py::test_tabela_4_1` |
| Tabela 4-2 | `core.dnv.fator_geometria.fator_geometria` | `tests/unit/test_dnv_equacoes.py::test_fator_geometria_tabela_4_2` |
| Tabela 4-3 | `core.dnv.constantes.BLACK_OIL_PADRAO` | `tests/unit/test_dnv_equacoes.py::test_black_oil_4_12_a_4_18` |
| Tabela 4-5 | `core.dnv.componentes.choke_galeria.calcular` | `tests/unit/test_dnv_componentes.py::test_choke_galeria_tabela_4_5` |
| Tabela 5-1 | `core.dnv.agentes.TABELA_5` | `tests/unit/test_dnv_equacoes.py::test_tabelas_3_2_5_1_5_2` |
| Tabela 5-2 | `core.dnv.agentes.k_efetivo` | `tests/unit/test_dnv_equacoes.py::test_tabelas_3_2_5_1_5_2` |
| Figura 4-8 | `core.dnv.choke_abertura.calcular` | `tests/unit/test_dnv_equacoes.py::test_abertura_choke_figura_4_8` |
| Secção 4.11 | `core.dnv.componentes.flexivel.calcular` | `tests/unit/test_dnv_componentes.py::test_flexivel_4_11` |
| Apêndice B.10 | `core.dnv.ensaio_material.ajustar` | `tests/unit/test_dnv_equacoes.py::test_ensaio_apendice_b10` |
| Apêndice E | `core.dnv.validacao.pontos` | `tests/unit/test_dnv_validacao.py::test_programa_contra_o_medido` |

### 19.3 Os métodos que não vêm da norma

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

## 20. O que o programa não faz

- Não faz hidráulica ao longo de uma linha: uma rota usa um estado de escoamento só (secção 12).
- Não calcula o raio de curvatura com a dinâmica do riser: o raio de operação com dinâmica só entra como pontos
  importados de uma análise global (secção 13).
- Não considera corrosão combinada, erosão por gotas, cavitação nem a corrosão acelerada pelo escoamento (a norma
  trata só a erosão pura, secção 4.2).
- Não muda a geometria com a erosão: a vida usa a geometria inicial o tempo todo.
- Não calcula a erosão em detalhe (CFD, Apêndice C): esse capítulo vem com a fase CFD.
- Ainda sem janela: o ajuste de $K$ e $n$ por ensaio (secção 11) e a vazão de areia pela sonda (Eq. 4.63); os dois
  estão no código e nas réguas.

## 21. Referências

- DNV. *DNV-RP-O501 Managing sand production and erosion*. Edição de agosto de 2015, emendada em setembro de 2021.
  Secções 3, 4 e 5, Apêndices B.10 e E. (Documento licenciado; não distribuído aqui.)
- American Petroleum Institute. *API RP 17B Recommended Practice for Flexible Pipe*. 5.ª edição, maio de 2014.
  Tabelas 1 e 2, secção 4.3.4, Figura 6. (Documento licenciado; não distribuído aqui.)
- Menger, K. (1930). Untersuchungen über allgemeine Metrik. *Mathematische Annalen*, 103, 466–501.
- Neumaier, A. (1974). Rundungsfehleranalyse einiger Verfahren zur Summation endlicher Summen. *Zeitschrift für
  Angewandte Mathematik und Mechanik*, 54(1), 39–51.

O Erosion Rate é um projeto independente; não é afiliado à DNV nem à API, nem endossado por elas (o README).
