# Erosion Rate — manual do usuário

> Este manual descreve o que a TELA mostra, com os nomes da tela em português (**Exibir → Idioma → Português**); na
> primeira abertura a tela está em inglês, e o nome em inglês vem entre parênteses na primeira vez que aparece. As
> equações, os métodos e de onde vem cada número estão no [manual técnico](MANUAL_TECNICO.md). Os desenhos e os
> gráficos deste manual são SVG (texto editável) e as capturas de tela são PNG; todos saem do próprio programa pelo
> `scripts/manual_figuras.py`, com o projeto de exemplo [`projeto_exemplo.json`](../exemplos/projeto_exemplo.json).
> Cada frente que muda a tela atualiza o capítulo dela no mesmo commit de documentação. Este manual também sai em
> Word (`MANUAL_USUARIO.docx`) e em PDF (`MANUAL_USUARIO.pdf`), gerados deste texto por `scripts/manual_word.py`.

## Sumário

1. [Instalar e abrir o programa](#1-instalar-e-abrir-o-programa)
2. [O projeto de exemplo, passo a passo](#2-o-projeto-de-exemplo-passo-a-passo)
3. [A janela principal](#3-a-janela-principal)
4. [As janelas de diálogo](#4-as-janelas-de-diálogo)
5. [O arquivo do projeto](#5-o-arquivo-do-projeto)
6. [A língua e as casas decimais](#6-a-língua-e-as-casas-decimais)
7. [A análise de erosão](#7-a-análise-de-erosão-ferramentas--nova-análise-de-erosão)
8. [A aba Modelo: o desenho do componente](#8-a-aba-modelo-o-desenho-do-componente)
9. [A aba Gráficos](#9-a-aba-gráficos)
10. [A abertura mínima de choke](#10-a-abertura-mínima-de-choke-ferramentas--nova-análise-de-abertura-mínima-de-choke)
11. [A rota](#11-a-rota-ferramentas--nova-análise-de-rota)
12. [O riser flexível](#12-o-riser-flexível-ferramentas--nova-análise-de-riser-flexível)
13. [Os arquivos CSV](#13-os-arquivos-csv)
14. [Exportar desenhos, gráficos e mensagens](#14-exportar-desenhos-gráficos-e-mensagens)
- [Apêndice A — os avisos e os erros](#apêndice-a--os-avisos-e-os-erros)

## 1. Instalar e abrir o programa

O programa é Python (3.13 ou mais novo) com a interface em PyQt6. No Windows, na pasta do programa (o exemplo usa
`E:\Erosion Rate`; a pasta tem espaço, por isso as aspas), no PowerShell:

```powershell
Set-Location 'E:\Erosion Rate'
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m gui.main
```

No Linux e no macOS, `.venv/bin/python` no lugar de `.venv\Scripts\python.exe`. Um projeto passado na linha de
comando abre direto: `.venv\Scripts\python.exe -m gui.main docs\manual\exemplos\projeto_exemplo.json`.

A vista 3D (capítulos 10 a 12) precisa de OpenGL; num computador sem ele, a vista diz isso no lugar da imagem e o
resto do programa funciona igual.

## 2. O projeto de exemplo, passo a passo

O arquivo [`docs/manual/exemplos/projeto_exemplo.json`](../exemplos/projeto_exemplo.json) tem uma análise de cada
tipo. Abra-o em **Arquivo → Abrir…** (*File → Open…*); as análises chegam **Não calculadas**: selecione cada uma na
árvore e aperte **Recalcular** (F5) — ou selecione a rota e o riser, que calculam antes a base deles.

![A janela principal com o projeto de exemplo](../capturas/pt/janela_principal.png)

| Análise na árvore | O que é | O resultado (3 casas na tela; o exato entre parênteses) |
|---|---|---|
| **Erosão 1 — Curva** | o exemplo de cálculo da referência: curva de 1.5 D num tubo de 0.1 m, v_ls = 5 m/s, v_gs = 10 m/s, areia de 250 μm, 0.1 ton/ano | E_L,m = 0.014 mm/ton (0.014395967310546785); E_L,y = 0.001 mm/ano (0.0014395967310546786) |
| **Rota 1 — Linha de produção** | seis nós com a base Erosão 1: curva no nó 2, tê cego no 3, solda (face) no 4, sonda no 5, redução no 6 | o item de maior perda é a redução do nó 6: 0.031 mm/ano (0.03094309860424217) |
| **Erosão 2 — Duto flexível (carcaça intertravada)** | D = 0.15 m, MBR = 2.0 m, fita de 1.0 mm, o resto como o padrão da janela | E_L,m = 0.004 mm/ton (0.004133653121347108); E_L,y = 4.134e-04 mm/ano (0.00041336531213471083) |
| **Riser flexível 1** | catenária estática com h = 1500 m, θ = 8°, Δs = 50 m, sobre a Erosão 2, seção da família II | o raio da conta é o MBR de projeto (o padrão): E_L,y = 4.134e-04 mm/ano, igual à base; menor raio do perfil 242.511 m no TDP |
| **Abertura mínima de choke 1** | P1 = 100 bara, P2 = 40 bara, ρ1,m = 300 kg/m³, ρ2,m = 200 kg/m³, 0.05 g/s | V_c = 219.089 m/s (219.08902300206645); abertura mínima de 20 % do Cv máximo da gaiola |

O exemplo da curva bate com o que a referência de cálculo imprime (0.014 mm/ton e 0.0014 mm/ano): com 3 casas a perda
anual aparece como 0.001; em **Exibir → Casas decimais → 4** ela aparece como 0.0014. A tabela completa dos
intermediários (α, A, β, γ, G, F(α), U_p…) e a conferência estão no
[manual técnico, secção 17](MANUAL_TECNICO.md#17-a-validação--o-exemplo-da-secção-47-e-o-apêndice-e).

As espessuras da seção do riser (carcaça 7.0 mm, barreira de pressão interna 8.0 mm, cada armadura de tração 5.0 mm,
capa externa 10.0 mm) são números de exemplo, digitados como o usuário digitaria: nenhuma espessura vem da
especificação de dutos flexíveis, e a seção é só desenho.

## 3. A janela principal

- **Menus**: **Arquivo** (*File*: **Novo**, **Abrir…**, **Salvar**, **Salvar como…**, **Sair**) · **Editar**
  (*Edit*: as ações sobre a análise selecionada — abaixo) · **Exibir** (*View*: mostra e esconde os painéis;
  **Idioma** e **Casas decimais**, capítulo 6) · **Ferramentas** (*Tools*: **Nova análise de erosão…**, **Nova
  análise de abertura mínima de choke…**, **Nova análise de rota…**, **Nova análise de riser flexível…** e a
  **Janela de exemplo…**, a janela-modelo da forma das janelas do programa, para quem o desenvolve) · **Ajuda** (*Help*: **Sobre**). A barra de
  ferramentas repete Novo, Abrir, Salvar e Salvar como, com ícones (passe o mouse para ver o nome). O título da
  janela mostra o nome do projeto; um **\*** depois do nome quer dizer que há alterações não salvas.
- **Painel Projeto** (*Project*, à esquerda): o projeto e as suas **análises**, uma por linha, com o nome e o
  estado. Cada cálculo que você faz vira uma análise guardada no projeto; uma análise que depende de outra aparece
  debaixo dela. O nome automático é o tipo e a ordem (ex.: «Erosão 1 — Curva»); **Renomear…** dá outro. Os estados:
  **Não calculada** (nunca calculada nesta sessão — abrir um projeto não recalcula), **Calculada**,
  **Desatualizada** (as entradas, ou uma análise de cima, mudaram depois do cálculo), **Erro de entrada** (as
  entradas guardadas não puderam ser lidas), **Erro de cálculo** (a conta recusou as entradas) e **Tipo
  desconhecido** (um tipo de análise que esta versão não conhece; ela fica intacta no arquivo). Passe o mouse sobre
  o estado para ver o motivo.
- **Editar** (também no botão direito sobre a análise): **Editar entradas…** (abre a janela da análise com as
  entradas dela; também com duplo clique), **Recalcular** (F5: refaz a conta dela e das que dependem dela),
  **Duplicar** (uma cópia logo abaixo, sem cálculo), **Renomear…** (F2; vazio volta ao nome automático) e **Apagar**
  (Del, com confirmação; recusado enquanto outra análise depender dela). F2 e Del valem com o cursor na árvore.
- **Painel Propriedades** (*Properties*, à direita): o resumo da análise selecionada — o tipo, o nome, o estado e o
  motivo; as entradas, com os nomes e as unidades da janela dela; os resultados e os avisos do último cálculo; a
  cadeia (de quais ela depende e quais dependem dela) —, os números com as casas decimais escolhidas (capítulo 6), e
  os botões **Editar entradas…** e **Recalcular**. Selecionada a raiz, mostra o projeto (nome, arquivo, unidades,
  número de análises). Numa configuração nova o painel abre estreito: arraste a borda dele para ver os valores
  inteiros (a largura que você deixar volta na próxima abertura).
- **Centro**, sempre da análise selecionada: a aba **Modelo** (*Model*: o desenho — capítulos 8, 10, 11 e 12), a aba
  **Resultados** (*Results*: escolha a variável em **Variável**; a tabela mostra os valores, selecionáveis para
  copiar) e a aba **Gráficos** (*Charts*: capítulo 9).

![A aba Resultados com a análise Erosão 1 selecionada](../capturas/pt/janela_principal_resultados.png)

- **Painel Mensagens** (*Messages*, embaixo): uma lista só com tudo o que o programa diz — o registro (aberto,
  salvo, calculado…), os avisos de cada cálculo (cada um uma vez) e os erros (de entrada, de cálculo, de arquivo) —,
  cada linha com a **Hora**, a **Gravidade** (**Info**, **Aviso**, **Erro**), a análise de **Origem** e a
  **Mensagem**. **Mostrar** filtra pela gravidade; **Copiar** copia as linhas mostradas; **Exportar…** grava-as num
  arquivo de texto; **Limpar** limpa. Clicar numa linha que tem origem seleciona a análise na árvore. As mensagens
  valem na sessão (não vão ao projeto). As colunas Hora, Gravidade e Origem ficam na largura do texto mais largo;
  arraste a divisa no cabeçalho para mudar a largura de uma delas (ela fica como você deixou), e dê duplo clique na
  divisa para voltar à largura do texto. Ao trocar a língua, as linhas já escritas também mudam de língua (só a
  mensagem de erro que vem do sistema operacional fica como veio). Cada aviso e cada erro possível está no
  [apêndice A](#apêndice-a--os-avisos-e-os-erros).
- **Barra de estado**: o projeto aberto e o sistema de unidades.
- A janela, os painéis e a posição deles voltam como ficaram na última vez.

## 4. As janelas de diálogo

Toda janela de diálogo abre inteira na tela, com **OK** e **Cancel** fixos no pé (os botões do sistema; eles
aparecem em inglês em todas as línguas); se a tela for pequena, o conteúdo rola por dentro. Cada aba rola sozinha.
A janela não muda de tamanho sozinha: só você a aumenta, diminui ou maximiza. A janela **Cálculo de erosão** abre
grande, com cerca de 57 % da largura e 78 % da altura da tela (ou maior, se o conteúdo pedir), sem passar da
proporção 1459 : 1091 (largura : altura): numa área de tela muito larga — dois monitores que o sistema entrega como
uma tela só — ela não nasce esticada. As caixas de escolha mostram sempre o item mais longo da lista inteiro, em
qualquer língua.

## 5. O arquivo do projeto

O projeto salva-se em JSON (UTF-8), com a extensão `.json` (digitado só o nome no **Salvar como…**, a extensão entra
sozinha). A gravação é segura: o programa escreve primeiro numa cópia temporária na mesma pasta e só então troca o
arquivo; se algo falhar (disco cheio, pasta sem permissão), aparece a mensagem de erro e o arquivo anterior fica
como estava. **Novo**, **Abrir…** e fechar o programa perguntam antes de perder alterações não salvas: **Save**
(salva e segue; se você desistir do Salvar como, nada muda), **Discard** (segue sem salvar) ou **Cancel** (volta)
— os botões do sistema, em inglês.

Ao abrir, um arquivo que não é um projeto que esta versão lê é recusado com o motivo (formato mais novo, JSON
inválido com linha e coluna, chave repetida, NaN ou infinito, texto que não é UTF-8) — nada é lido pela metade e o
projeto aberto continua o mesmo; o erro aparece também no painel Mensagens. As análises vão no arquivo com as
entradas, o nome, as dependências, o arranjo do desenho e os controles da aba Gráficos — os resultados não: ao
abrir, cada análise volta **Não calculada** e **Recalcular** refaz a conta. Uma análise cujas entradas não podem ser
lidas, ou de um tipo que esta versão não conhece, aparece na árvore com o motivo, o painel Mensagens avisa, e ela
fica intacta no arquivo. O arquivo de uma versão anterior (formato 1, com um caso de erosão só) abre normalmente: o
caso vira a primeira análise, o Mensagens avisa, e o arquivo no disco só muda (para o formato 2) quando você salvar
— e então não abre mais nas versões anteriores. **Abrir…** e **Salvar como…** começam na pasta do último projeto.

O projeto de exemplo mostra o formato: cada análise tem `id` (16 caracteres no programa; o exemplo usa nomes
legíveis, até 64 caracteres), `tipo` (`erosao`, `rota`, `riser`, `choke_abertura`), `nome` (vazio = o automático),
`entradas` e `depende_de`.

## 6. A língua e as casas decimais

**Exibir → Idioma** (*View → Language*): English, Português ou Español. A tela inteira troca na hora (menus,
painéis, a janela aberta depois) e a escolha volta na próxima abertura. Na primeira abertura, a tela está em inglês.
Os manuais existem em português e em inglês.

**Exibir → Casas decimais** (*View → Decimal places*): de 0 a 10 casas (3 na primeira abertura) ou **Todos os
dígitos (valor exato)**. Vale para todo número que a tela escreve — as tabelas das janelas e da aba Resultados, o
Propriedades, o Mensagens, a legenda e as cotas dos desenhos, os textos abaixo das tabelas e dos gráficos. Um número
menor que a última casa (com 3 casas, abaixo de 0.001) sai em notação científica, por exemplo 4.134e-04. O valor
EXATO não se perde: passe o mouse sobre o número (a dica), ou selecione e copie (Ctrl+C, ou o botão direito →
**Copiar o valor exato**); o **Copiar** e o **Exportar…** do Mensagens também levam o exato. As contas e o arquivo do
projeto guardam o número inteiro; as caixas onde você digita as entradas ficam como estão. O ponto decimal é sempre
o ponto, nas três línguas (50.000 é cinquenta, com três casas; nunca cinquenta mil). Uma janela já aberta fica com
as casas de quando abriu. A escolha volta na próxima abertura.

## 7. A análise de erosão (Ferramentas → Nova análise de erosão…)

As contas seguem a referência de cálculo citada no README (a recomendação prática de erosão por areia, edição de
2015 emendada em 2021); o método de cada componente está no [manual técnico, secção 9](MANUAL_TECNICO.md#9-os-componentes--secções-45-a-412). A
janela **Cálculo de erosão** tem quatro abas:

![A janela Cálculo de erosão com a análise Erosão 1](../capturas/pt/janela_erosao.png)

- **Componente**: o componente (**Tubo reto e liso**, **Junta soldada — face para o escoamento**, **Junta soldada —
  lado a jusante**, **Curva**, **Tê cego**, **Redução**, **Sonda intrusiva de erosão**, **Duto flexível (carcaça
  intertravada)**, **Galeria de choke**), o **Material do alvo**, o **Agente erosivo**, o **Arranjo da tubulação**
  (o fator de geometria) e a geometria do componente escolhido — só os campos que ele usa aparecem.
- **Fluido**: o modo — **Velocidades superficiais**, **Vazões mássicas** ou **Modelo black oil** — e as
  propriedades. As propriedades de uma fase ausente podem ficar desmarcadas (a marca **informado**); faltando a de
  uma fase presente, o cálculo diz qual falta.
- **Areia**: o tamanho e a densidade da partícula (desmarcada, vale a do agente) e a carga de areia (kg/s, g/s,
  ton/ano, ppmW ou ppmV); a massa total de areia, se marcada, dá a perda acumulada.
- **Resultados**: o botão **Calcular**. A tabela mostra a perda por tonelada de areia E_L,m [mm/ton], a perda anual
  E_L,y [mm/ano] e a acumulada E [mm], e depois todos os valores intermediários com a unidade — cada número com as
  casas decimais escolhidas (capítulo 6) e o valor exato do cálculo na dica e no Copiar. Os avisos (parâmetro fora da
  faixa de aplicação do modelo, ângulo fora da faixa de validade, precisão do modelo da galeria de choke) aparecem no
  painel Mensagens como **Aviso**; a janela diz quantos são. Um dado que impede a conta (ex.: diâmetro de saída da
  redução maior que o de entrada) aparece na própria janela e no Mensagens como **Erro**, e a tabela fica vazia.
- **Calcular** guarda as entradas na análise (numa análise nova, é aí que ela entra no projeto); **OK** guarda o
  caso sem calcular; **Cancel** fecha sem guardar o que não foi calculado.
- Os resultados também ficam na aba Resultados e no Propriedades, enquanto a análise estiver **Calculada**.
  Guardar com OK um caso diferente do calculado deixa a análise **Desatualizada** e limpa os resultados e os
  gráficos: eles só valem para o caso que os calculou.

**No exemplo**: a análise Erosão 1 é o exemplo da referência (a tabela do capítulo 2). Mude a carga de areia para
0.2 ton/ano e aperte Calcular: a perda anual E_L,y dobra exatamente (0.0028791934621093572 mm/ano) e a perda por
tonelada E_L,m não muda (ela é por tonelada de areia; o
[manual técnico, secção 9.1](MANUAL_TECNICO.md#9-os-componentes--secções-45-a-412), mostra as duas saídas); a análise Rota 1, que depende dela, fica **Desatualizada** até o Recalcular.

## 8. A aba Modelo: o desenho do componente

- Mostra o componente da análise de erosão selecionada, cotado com as entradas do caso (diâmetros, raio da curva,
  ângulos, altura do cordão de solda, dimensões da galeria de choke), sem precisar calcular. Sem caso, a aba diz
  como criar um.
- Os itens cotados estão em escala; os sem cota (comprimentos retos, por exemplo) são esquemáticos — a nota no pé da
  aba diz isso e o que cada desenho supõe (ex.: a curva é desenhada com 90° de deflexão, que o modelo da curva não
  usa; a galeria de choke é vista de cima).
- O ponto vermelho e as linhas vermelhas marcam onde a erosão é calculada (o ponto de impacto na parede externa da
  curva e do flexível, a extremidade cega do tê, as paredes do cone da redução, o flanco do cordão de solda ou a zona
  a jusante dele, a face da sonda, a parede do corpo em volta da galeria).
- A tabela abaixo do desenho lista cada grandeza do caso com o valor e a unidade.
- **Ajustar à vista** (*Fit view*) ajusta o desenho à aba; a roda do mouse aproxima e afasta, e arrastar o fundo
  move o desenho. Enquanto você não aproxima nem move, o desenho se reajusta quando a janela ou os painéis mudam de
  tamanho; depois da roda, do arraste do fundo ou de uma tecla que rola a vista, o seu zoom e o ponto do meio da
  vista ficam até o Ajustar à vista (ou até trocar de análise ou de desenho). Arrastar um texto ou uma linha de cota
  não conta. O zoom não vai ao arquivo.
- **Exportar…** grava o desenho (capítulo 14).

Os nove desenhos, com os casos de exemplo do acervo de validação do programa:

| | |
|---|---|
| ![Tubo reto e liso](../figuras/pt/componente_tubo_reto.svg) Tubo reto e liso | ![Junta soldada — face](../figuras/pt/componente_solda_face.svg) Junta soldada — face para o escoamento |
| ![Junta soldada — jusante](../figuras/pt/componente_solda_jusante.svg) Junta soldada — lado a jusante | ![Curva](../figuras/pt/componente_curva.svg) Curva (a Erosão 1) |
| ![Tê cego](../figuras/pt/componente_te_cego.svg) Tê cego | ![Redução](../figuras/pt/componente_reducao.svg) Redução |
| ![Sonda intrusiva](../figuras/pt/componente_sonda.svg) Sonda intrusiva de erosão | ![Duto flexível](../figuras/pt/componente_flexivel.svg) Duto flexível (a Erosão 2) |
| ![Galeria de choke](../figuras/pt/componente_choke_galeria.svg) Galeria de choke | |

## 9. A aba Gráficos

Escolha o gráfico em **Gráfico** e aperte **Desenhar**: o programa calcula o caso da análise e desenha. Cada ponto
de uma curva é o mesmo cálculo da janela de erosão, com todos os algarismos — nada é interpolado. A caixa Gráfico
lista só os gráficos que funcionam com a análise selecionada na árvore: com uma análise de erosão (ou nenhuma), os
quatro abaixo; com uma rota, as barras por componente e os ensaios de validação (capítulo 11); com um riser, os seus
dois, os três de caso e os ensaios de validação (capítulo 12); com uma abertura de choke, os seus dois e os ensaios
de validação (capítulo 10).

![A aba Gráficos com a sensibilidade da Erosão 1](../capturas/pt/janela_principal_graficos.png)

- **Sensibilidade a uma entrada**: escolha a entrada em **Entrada variada** (as do escoamento no modo escolhido —
  velocidades superficiais, vazões mássicas ou as do black oil —, o tamanho da partícula, a carga de areia e a
  geometria do componente; só as que o caso usa), a saída em **Resultado no gráfico** (perda por tonelada, anual ou
  acumulada), a faixa em **De** e **Até** (de início, de 0.25× a 2× o valor do caso) e o **Número de pontos**. O
  ponto de operação (o valor do caso) aparece marcado. Um valor que o cálculo recusa fica como lacuna na curva, e o
  gráfico diz quantos foram recusados e por quê.

  ![Sensibilidade da Erosão 1 à velocidade superficial do líquido](../figuras/pt/grafico_sensibilidade.svg)

- **Perda acumulada e vida**: a perda acumulada E(t) = E_L,y·t até o **Período**, a linha da **Sobre-espessura de
  erosão** e o tempo de vida até consumi-la (vida = espessura admissível / E_L,y). A espessura admissível e o
  período são dados do seu projeto (de início, 3.0 mm e 25 anos). Se a vida passa do período, o gráfico diz.

  ![Perda acumulada e vida da Erosão 1](../figuras/pt/grafico_vida.svg)

- **Função do ângulo de impacto F(α)**: a função do ângulo de impacto do material do alvo (dúctil ou frágil), de 0°
  a 90°, com o α do caso marcado. Os componentes cujo modelo não usa F(α) (tubo reto, tê cego, solda a jusante)
  dizem isso no lugar do gráfico.

  ![F(α) do aço carbono, com o α = 30° da Erosão 1](../figuras/pt/grafico_f_alfa.svg)

- **Ensaios de validação**: o programa contra os ensaios medidos que validam a referência de cálculo (17 ensaios:
  curvas com gás, com ar e com gás e líquido, e a sonda intrusiva). Não usa o caso do projeto: desenha mesmo sem
  caso. Eixo horizontal: a taxa medida (a profundidade de erosão dividida pela massa de areia do ensaio, exata); eixo
  vertical: a taxa calculada pelo programa (círculos) e o cálculo que a referência imprime (quadrados vazados), em
  mm/ton, escala log-log, com a reta da igualdade e as do fator 2. O texto embaixo diz quantos ensaios ficam dentro
  do fator 2 e, para cada um, o programa, o medido e a razão (o exato na dica); os ensaios fora do fator 2 vêm
  marcados. Hoje: 13 dos 17 dentro do fator 2 ([manual técnico, secção 17.2](MANUAL_TECNICO.md#17-a-validação--o-exemplo-da-secção-47-e-o-apêndice-e)).

  ![Os ensaios de validação](../figuras/pt/grafico_validacao.svg)

- A barra do gráfico volta a vista, aproxima, move e **exporta** (capítulo 14).
- Os controles que você muda (a entrada variada, a saída, a faixa, o número de pontos, a espessura admissível e o
  período) ficam guardados com a análise selecionada e vão ao arquivo do projeto (o \* do título mostra que há o que
  salvar): voltam ao selecionar a análise, depois de recalcular e ao abrir o projeto. Cada análise tem os seus; uma
  análise sem nada guardado abre com os valores iniciais. Um valor guardado que não vale mais para o caso (a entrada
  que o componente não tem, a faixa fora da caixa) volta ao inicial. O gráfico escolhido em Gráfico não se guarda:
  ele segue a seleção.

## 10. A abertura mínima de choke (Ferramentas → Nova análise de abertura mínima de choke…)

Uma orientação de exemplo para chokes de gaiola: a abertura mínima recomendada, em % do Cv máximo da gaiola, pela
carga de areia e pela velocidade de estrangulamento. Cada cálculo é uma análise do projeto, como a de erosão. O
método está no [manual técnico, secção 10](MANUAL_TECNICO.md#10-a-abertura-mínima-de-choke--secção-4123-figura-4-8).

![A janela Abertura mínima de choke com o exemplo](../capturas/pt/janela_choke.png)

- **Pressões e densidades da mistura**: a **Pressão a montante P1** e a **Pressão a jusante P2** [bara] e as
  densidades da mistura a montante **ρ1,m** e a jusante **ρ2,m** [kg/m³]. P1 menor que P2 é recusado na própria
  janela.
- **Carga de areia**: a **Unidade da carga** (g/s, kg/s ou ton/ano) e a carga. A tabela é lida em g/s: a carga em
  outra unidade é convertida exatamente (0.1 g/s = 3.1536 ton/ano).
- **Calcular** mostra a velocidade de estrangulamento V_c = (4·(P1 − P2)/(ρ1,m + ρ2,m))^0.5 [m/s], com as pressões
  em Pa, a carga em g/s e a abertura mínima (o exato na dica e no Copiar), e a faixa de operação recomendada («de
  X % a 100 % do Cv máximo da gaiola»). A **Tabela de orientação**, embaixo, destaca a célula usada. Cada faixa da
  tabela inclui o limite inferior e exclui o superior; um valor sobre o limite recebe a abertura maior. Acima de
  400 m/s a tabela não dá abertura.
- O aviso de que a orientação é um exemplo (ajuste-a às recomendações do fabricante do choke) vai ao painel
  Mensagens. **Calcular** e **OK** guardam as entradas na análise (e no arquivo, ao salvar); **Editar entradas…**
  reabre a janela com elas; **Cancel** fecha sem guardar o que não foi calculado. O resultado aparece também na aba
  Resultados e no Propriedades.
- **No exemplo**: V_c = (4·(100 − 40)·10⁵ / (300 + 200))^0.5 = 219.089 m/s; a carga de 0.05 g/s cai na linha
  «0.01 ≤ areia < 0.1 g/s» da tabela e a V_c na coluna «200 ≤ V_c ≤ 400 m/s»: abertura mínima de 20 %, faixa
  recomendada de 20 % a 100 %.
- A aba **Modelo**, com a análise selecionada: na caixa ao lado do título, **Corte esquemático** ou **Vista 3D** (o
  mesmo choke, com o corpo e a gaiola cortados). É um ESQUEMA, sem escala e sem cota: a análise não tem as dimensões
  do choke; a posição do obturador é ilustrativa e não mostra a abertura. A legenda traz as entradas e, depois do
  Calcular, a V_c, a carga em g/s e a abertura mínima.

  ![O corte esquemático do choke de gaiola](../figuras/pt/choke_corte.svg)

  ![A vista 3D do choke de gaiola](../capturas/pt/choke_3d.png)

- A aba **Gráficos**: **Choke: abertura mínima contra a V_c** (os degraus da linha da tabela que vale para a carga
  do caso, a faixa recomendada e o ponto de operação; o círculo cheio diz que a ponta pertence à faixa, o vazado que
  não; acima de 400 m/s, a V_c do caso tracejada) e **Choke: V_c contra a queda de pressão** (a equação com ρ1,m,
  ρ2,m e P1 do caso fixos e P2 de P1 a zero; o texto diz a queda em que a V_c chega a 50, 100, 200 e 400 m/s). Numa
  linha real ρ2,m muda com P2: a curva é a equação com os números do caso, não um modelo do escoamento. Os ensaios de
  validação também aparecem na lista.

  ![Abertura mínima contra a V_c](../figuras/pt/grafico_choke_abertura.svg)

  ![V_c contra a queda de pressão](../figuras/pt/grafico_choke_vc.svg)

## 11. A rota (Ferramentas → Nova análise de rota…)

A linha de produção ou a anular, nó a nó, com a perda anual de cada componente no caminho. Cada rota é uma análise
do projeto e depende de UMA análise de erosão (a **base**): a rota aparece na árvore debaixo dela.

![A janela da rota com a Rota 1](../capturas/pt/janela_rota.png)

- **Linha**: a linha de produção ou a anular (o nome da análise diz qual). **Análise de erosão base**: a análise de
  erosão de onde vêm, iguais para todo componente da linha, o diâmetro interno, o escoamento, a areia, o material, o
  arranjo do impacto e a geometria da solda, da sonda e da redução. O componente da própria base não entra. A
  carcaça flexível e a galeria de choke não servem de base. Sem análise de erosão no projeto, a janela diz como criar
  uma.
- **Nós (escoamento do primeiro ao último)**: x para o leste, y para o norte, z para cima, em metros; o escoamento vai
  do primeiro nó ao último. Entre dois nós há um tubo reto. Em cada nó, o **Componente no nó**: curva ou tê cego num
  nó interno onde a direção muda (a curva pede o **R** em diâmetros do tubo); solda (face ou jusante) ou sonda num nó
  onde a direção não muda; redução só no último nó; ou nenhum. Uma mudança de direção sem curva nem tê é recusada,
  com o ângulo na mensagem (mesmo um quase reto: corrija a coordenada). Os números só com ponto decimal, sem
  separador de milhar. **Adicionar nó**, **Inserir nó** (acima do selecionado), **Remover nó**. **Inverter o
  sentido** inverte a ordem dos nós: a entrada vira a saída; as coordenadas, o componente e o R de cada nó vão
  juntos, como digitados.
- **Importar CSV…**: capítulo 13.
- **Calcular** calcula cada componente pelo mesmo cálculo da janela de erosão, com todos os algarismos: o tubo reto
  de cada trecho e o componente de cada nó. A tabela mostra a perda por tonelada e a anual de cada item; o texto
  embaixo diz o item de maior perda anual (ou que tudo é zero, se a base não tem areia). Os avisos vão ao Mensagens.
  **OK** guarda; **Editar entradas…** reabre; **Recalcular** calcula antes a base, se ela não estiver calculada.
- O modelo da curva usa só o raio R: a deflexão de cada nó aparece (em graus), mas não entra no cálculo. Uma linha
  usa um estado de escoamento só (o da base): sem hidráulica ao longo da rota; para pressão e velocidade que mudam,
  divida a linha em rotas, cada uma com a sua base.
- **No exemplo** (perda anual de cada item, mm/ano, o exato):

  | Item | E_L,y [mm/ano] |
  |---|---|
  | cada um dos cinco tubos retos | 9.056714454886218e-06 |
  | nó 2 — Curva (R = 1.5 D, igual à base) | 0.0014395967310546786 |
  | nó 3 — Tê cego | 0.00044014883179668547 |
  | nó 4 — Junta soldada — face para o escoamento | 0.0012168279540126972 |
  | nó 5 — Sonda intrusiva de erosão | 0.0011586376529026281 |
  | nó 6 — Redução (D2 = 0.05 m, cone de 30°, os padrões da base) | 0.03094309860424217 |

  A solda do nó 4 usa o ângulo padrão de 60° do cordão (a base não deu outro), e o Mensagens avisa.
- **Modelo**: na caixa ao lado do título, **Isométrico** ou **Vista 3D**. O isométrico (os eixos horizontais a
  30°: o tamanho no papel não é o verdadeiro; cada cota L é o comprimento 3D verdadeiro do tubo) traz os nós
  numerados (o primeiro como «1 (entrada)», o último como «N (saída)»), uma seta do escoamento no começo do primeiro
  tubo e outra no fim do último, os eixos de referência e cada componente na cor da sua perda anual, do azul (a
  menor) ao vermelho (a maior) desta rota. A legenda traz o comprimento total, a deflexão de cada nó interno e a
  perda anual de cada item (com mais de 8 linhas, ela rola).

  ![O isométrico da Rota 1](../figuras/pt/rota_isometrico.svg)

- **A vista 3D da rota**: a rota em escala verdadeira, com o tubo no diâmetro interno D da base, cada componente na
  cor da sua perda (as mesmas cores do isométrico). Arraste com o botão esquerdo para girar; Ctrl + arrastar, ou
  arrastar com o botão do meio, para mover; a roda aproxima e afasta. **Ajustar à vista** volta à rota inteira, vista
  da mesma direção do isométrico; enquanto você não gira, move nem aproxima, a vista se reajusta sozinha quando a
  janela ou os painéis mudam de tamanho. Cada curva é o arco de raio R·D tangente aos dois tubos (o nó é onde as
  linhas de centro deles se cruzam); uma curva que não cabe com o seu R entre os vizinhos é desenhada como canto e a
  nota diz os nós (a conta usa o R como foi dado). A solda e a sonda são um colar em volta do tubo, o tê cego ganha o
  lado fechado e a redução é um cone até D2, todos de tamanho esquemático. Numa rota longa o tubo é fino demais para
  se ver de longe: a linha de centro, na mesma cor, fica sempre à vista. A escolha (isométrico ou 3D) fica para as
  próximas rotas que você selecionar.

  ![A vista 3D da Rota 1](../capturas/pt/rota_3d.png)

- O arranjo do desenho da rota: arraste com o mouse o número de um nó, o nome de um eixo ou o texto de uma cota; ele
  fica preso ao seu ponto por uma linha tracejada. A linha de uma cota arrasta-se só na perpendicular ao tubo, e as
  linhas de chamada seguem presas às pontas do tubo. Os nós não se arrastam (as coordenadas mudam-se na tabela). Um
  clique sem arrastar não muda nada. O arranjo vai com o projeto ao salvar (o título ganha o `*`), sem mudar entrada
  nem cálculo: a análise segue **Calculada**. Ele fica igual ao trocar de língua. **Restaurar arranjo** volta ao
  desenho automático. Arrastar o fundo move a vista.
- **Resultados**: uma linha por item, na ordem do escoamento. **Gráficos**: **Rota: perda por componente**, as
  barras da perda anual com as mesmas cores, o item de maior perda com a borda grossa e os números exatos embaixo.

  ![A perda por componente da Rota 1](../figuras/pt/grafico_rota.svg)

- **Propriedades**: a linha, a base, o número de nós e cada nó (as coordenadas, o componente, o R); o resumo e a
  perda anual de cada nó e de cada tubo.

## 12. O riser flexível (Ferramentas → Nova análise de riser flexível…)

O riser de duto flexível ao longo do comprimento: o perfil, o raio de curvatura de cada ponto e, por escolha, a
perda anual de cada ponto. Cada riser é uma análise do projeto e depende de UMA análise de erosão de **duto
flexível** (a **base**), debaixo da qual aparece na árvore. Da base vêm o menor diâmetro interno da carcaça D, o
menor raio de curvatura em operação de projeto (MBR), o escoamento, a areia, o fator da carcaça e a espessura da
fita. Uma análise de erosão de outro componente não serve de base; sem nenhuma de flexível, a janela diz como criar.

![A janela do riser com o Riser flexível 1](../capturas/pt/janela_riser.png)

- **Origem do perfil**: **Pontos (tabela ou arquivo CSV)** ou **Catenária estática**.
  - **Pontos**: x e y horizontais, z para cima, em metros, do topo para o fundo, pelo menos 3, dois seguidos nunca
    iguais. O raio em cada ponto interno é o do círculo que passa por ele e pelos dois vizinhos; o primeiro e o
    último não têm raio; num trecho reto o raio é infinito (∞). **Importar CSV…**: capítulo 13.
  - **Catenária estática**: a **Altura do topo acima do fundo h**, o **Ângulo do topo com a vertical θ** (entre 0° e
    90°) e o **Espaçamento dos pontos ao longo do riser Δs**. O riser chega ao fundo plano tangente a ele no ponto de
    toque (TDP); o parâmetro a = h·sen θ/(1 − sen θ) é o menor raio, no TDP, e o raio em cada ponto é o exato da
    catenária. Ela não tem rigidez à flexão, corrente, movimento da unidade nem dinâmica: é um perfil de referência.
  - Os números só com ponto decimal, sem separador de milhar.
- **Usar o raio local do perfil no cálculo (no lugar do MBR de projeto)**: desmarcada (o padrão), a conta usa o
  **MBR de projeto da base**, o valor conservador, a mesma no riser inteiro — o resultado é o da base, e um aviso diz
  se o perfil tem raio menor que o MBR (e onde). Marcada, cada ponto de raio finito é calculado com o seu raio, e vale
  o ponto de maior perda anual; os avisos dizem que o raio local foi escolhido (a referência pede o raio em operação,
  com a dinâmica), que a catenária é estática, se o menor raio do perfil passa do MBR (menos conservador) e quantos
  pontos passam de 50 diâmetros (fora da faixa do modelo; eles são calculados e avisados). Pontos sem raio finito
  não têm perda.
- **Seção transversal (só desenho)**: as camadas de dentro para fora, cada uma com a espessura em mm que você
  digitar (**Adicionar camada**, **Inserir camada**, **Remover camada**). Os tipos são os da especificação de dutos
  flexíveis não aderidos: **Carcaça**, **Barreira de pressão interna**, **Armadura de pressão**, **Capa
  anticolapso**, **Capa intermediária**, **Camada antidesgaste**, **Armadura de tração**, **Camada antiflambagem**,
  **Isolamento**, **Capa externa** e **Camada externa de proteção**. Só desenho: não entram na conta e nenhuma
  espessura é suposta. A carcaça só pode ser a primeira.
  - **Família do produto**: **Não informada** (o padrão), **II — Duto de furo rugoso** ou **III — Duto de furo
    rugoso reforçado** (as duas famílias de furo rugoso, as que têm carcaça). Com a tabela de camadas VAZIA,
    **Preencher camadas típicas** põe a pilha típica da família, sem espessura (você digita): a II tem carcaça,
    barreira de pressão interna, duas armaduras de tração e capa externa; a III, a mesma com a armadura de pressão
    depois da barreira. As opcionais e as não estruturais (isolamento, antiflambagem, antidesgaste, camada externa de
    proteção) você acrescenta.
  - Ao **Calcular**, a pilha é conferida e os avisos vão ao Mensagens (nunca param a conta): com a família, o tipo da
    pilha típica que falta e a armadura de pressão na família II; com ou sem família, um número ímpar de armaduras de
    tração e uma camada fora da ordem de costume (ex.: a barreira por fora de uma armadura). Cada aviso diz os números
    das camadas. A família aparece no Propriedades e, quando dada, na legenda da seção.
- **Calcular**: a tabela traz cada ponto (s ao longo desde o topo, R, e E_L,y quando o raio local é o da conta); o
  texto embaixo diz a perda que vale e onde. Os avisos vão ao Mensagens.
- **No exemplo**: com h = 1500 m e θ = 8°, a catenária tem a = 242.511 m (o menor raio, no TDP), 1725.553 m de
  comprimento do topo ao TDP e alcance horizontal X = 645.152 m; com Δs = 50 m são 36 pontos, e o raio no topo é
  12520.455 m. Com a caixa do raio local desmarcada, a perda que vale é a da base com o MBR de 2.0 m: 4.134e-04
  mm/ano. Como o menor raio do perfil (242.511 m) é maior que o MBR, nenhum aviso de raio abaixo do MBR aparece.
- **Modelo**: a caixa ao lado do título escolhe **Perfil**, **Seção transversal** ou **Vista 3D**. O perfil é a vista
  desenvolvida (a distância horizontal acumulada desde o topo × a altura z, na mesma escala), com o topo, o TDP (ou o
  fundo) e o menor raio marcados; na catenária, o fundo e as cotas h e X. Com o raio local, cada trecho na cor da
  perda do seu ponto de baixo. A seção desenha o furo D e as camadas em escala, com os nomes fora do círculo ligados
  à camada. Os textos e as linhas de cota arrastam-se como na rota; **Restaurar arranjo** volta ao automático. A
  Vista 3D mostra os pontos do perfil no espaço (x, y, z), em escala verdadeira, com o tubo no diâmetro externo das
  camadas (ou no D da base, sem camadas), as cores da perda como no perfil, o topo, o TDP e o menor raio; na
  catenária, a grade do fundo no plano do TDP. Girar, mover, aproximar, Ajustar à vista e Exportar… como na rota.

  ![O perfil do Riser flexível 1](../figuras/pt/riser_perfil.svg)

  ![A seção transversal do Riser flexível 1 (espessuras de exemplo)](../figuras/pt/riser_secao.svg)

  ![A vista 3D do Riser flexível 1](../capturas/pt/riser_3d.png)

- **Gráficos**: **Riser: raio de curvatura ao longo do riser** (R em escala logarítmica, a linha do MBR de projeto e
  o menor raio marcado) e **Riser: perda anual ao longo do riser** (com o MBR, uma perda só; com o raio local, a de
  cada ponto e o que governa marcado). Troque o gráfico e aperte Desenhar. Com o riser calculado selecionado, a
  sensibilidade, a vida e o F(α) também funcionam: usam o caso que governa — o da base com o MBR de projeto, ou o do
  ponto que governa com o raio local dele no lugar do MBR —, dito na primeira linha do texto abaixo do gráfico. A
  sensibilidade ao MBR mostra então a perda contra o raio de curvatura. Com o raio local, os outros pontos não entram
  nesses três gráficos.

  ![O raio de curvatura ao longo do Riser flexível 1](../figuras/pt/grafico_riser_raio.svg)

  ![A perda anual ao longo do Riser flexível 1](../figuras/pt/grafico_riser_perda.svg)

- **Resultados**: as saídas e os intermediários da conta que vale (a da base, ou a do ponto que governa) e, com o
  raio local, a perda anual de cada ponto. **Propriedades**: a base, a origem do perfil e os números dela, o raio da
  conta, as camadas, o resumo, o menor raio do perfil e as saídas.

## 13. Os arquivos CSV

Dois lugares leem CSV; nos dois, o separador é `;`, tabulação ou `,`, o ponto é o decimal, sem separador de milhar, e
a linha errada é dita pelo número dela no arquivo.

- **Rota** (**Importar CSV…** na janela da rota): o cabeçalho `x, y, z, component, r` em qualquer ordem
  (`component` ou `componente`), e o componente pela chave: `curva`, `te_cego`, `solda_face`, `solda_jusante`,
  `sonda`, `reducao` (vazio = nenhum). O `r` só na curva, em diâmetros. Os nós da Rota 1 do exemplo:

  ```csv
  x;y;z;component;r
  0;0;0;;
  10;0;0;curva;1.5
  10;0;6;te_cego;
  10;8;6;solda_face;
  10;15;6;sonda;
  10;20;6;reducao;
  ```

- **Riser por pontos** (**Importar CSV…** na janela do riser): o cabeçalho `x, y, z` em qualquer ordem; outra
  coluna recusa o arquivo. Os pontos vão do topo para o fundo, em metros, z para cima.

## 14. Exportar desenhos, gráficos e mensagens

- **Desenho 2D** (aba Modelo, **Exportar…**): PNG (2400 px no lado maior), SVG ou PDF (A4 paisagem). Os textos e as
  setas das cotas saem no tamanho que têm na tela, em proporção ao desenho, e nenhum texto fica cortado na borda; no
  SVG os textos continuam texto (editáveis num editor de SVG).
- **Vista 3D** (aba Modelo, **Exportar…** com a Vista 3D escolhida): PNG, a imagem da vista como está.
- **Gráfico** (a barra do gráfico, o ícone de gravar): PNG, SVG ou PDF.
- **Mensagens** (**Exportar…** do painel): um arquivo de texto com as linhas mostradas (o filtro Mostrar vale), com
  os valores exatos.

## Apêndice A — os avisos e os erros

Todo aviso (**Aviso**: a conta segue) e todo erro (**Erro**: a conta para, ou o arquivo não abre) que o programa pode
escrever, pela chave interna, na ordem das chaves. Os campos entre chaves (`{valor}`, `{nome}`…) são trocados pelos
números e nomes do caso. A tabela é gerada do próprio programa (`scripts/manual_figuras.py mensagens --lingua pt`) e
a régua `tests/unit/test_manuais.py` confere que ela é a dos textos da tela.

*Tabela gerada por `python scripts/manual_figuras.py mensagens --lingua pt`: não editar à mão.*

| Chave | Texto na tela |
|---|---|
| `aviso.choke_exemplo` | A orientação de abertura do choke é um exemplo; ajuste-a às recomendações do fabricante do choke. |
| `aviso.choke_incerteza` | O modelo da galeria de choke não é mais preciso que um fator ±{fator!r} na taxa de erosão prevista. |
| `aviso.choke_vc_fora` | Velocidade de estrangulamento {valor!r} m/s acima da tabela de orientação ({maximo!r} m/s). |
| `aviso.flexivel_r_maximo` | Raio de curvatura de {valor!r} diâmetros acima de {maximo!r}: o modelo de curva não se aplica ao duto flexível. |
| `aviso.fora_tabela_4_1` | O parâmetro {param} ({valor!r} {unidade}) está fora da faixa de aplicação do modelo [{minimo!r}, {maximo!r}] {unidade}. |
| `aviso.modelo_so_aco` | Este modelo foi estabelecido para aço; o material «{material}» está fora da base dele. |
| `aviso.reducao_angulo` | O ângulo da redução {valor!r}° está fora da faixa de validade do modelo [{minimo!r}, {maximo!r}]°. |
| `aviso.riser.catenaria_estatica` | Catenária estática: sem rigidez à flexão, sem corrente, sem movimento da unidade, sem dinâmica, fundo plano. É um perfil de referência, não uma análise global. |
| `aviso.riser.r_abaixo_mbr` | O perfil tem raio de curvatura de {r!r} m no ponto {ponto} (s = {s!r} m), menor que o MBR de projeto de {mbr!r} m usado no cálculo. |
| `aviso.riser.r_acima_50d` | {n} pontos têm raio de curvatura acima de {maximo!r} diâmetros (até {maior!r}): ali o modelo de curva não se aplica ao duto flexível. |
| `aviso.riser.r_acima_mbr` | O menor raio do perfil ({r!r} m) é maior que o MBR de projeto ({mbr!r} m): a perda sai menor que com o MBR de projeto (menos conservadora). |
| `aviso.riser.r_do_perfil` | O raio local do perfil foi escolhido para o cálculo. A referência de cálculo pede o menor raio de curvatura em operação, considerando também o comportamento dinâmico; o MBR de projeto é o valor conservador. |
| `aviso.secao.falta.armadura_pressao` | Seção transversal: a família {familia} tem armadura de pressão, e as camadas não têm. |
| `aviso.secao.falta.armadura_tracao` | Seção transversal: a família {familia} tem armaduras de tração, e as camadas não têm. |
| `aviso.secao.falta.barreira_pressao` | Seção transversal: a família {familia} tem barreira de pressão interna, e as camadas não têm. |
| `aviso.secao.falta.capa_externa` | Seção transversal: a família {familia} tem capa externa, e as camadas não têm. |
| `aviso.secao.falta.carcaca` | Seção transversal: a família {familia} tem carcaça, e as camadas não têm. |
| `aviso.secao.ordem.anticolapso_capa_externa` | Seção transversal: a camada {dentro} (capa anticolapso) está fora da capa externa mais de fora (camada {fora}); a capa anticolapso vai por baixo da capa externa. |
| `aviso.secao.ordem.antiflambagem_capa_externa` | Seção transversal: a camada {dentro} (camada antiflambagem) está fora da capa externa mais de fora (camada {fora}); a camada antiflambagem vai por baixo da capa externa. |
| `aviso.secao.ordem.barreira_anticolapso` | Seção transversal: a camada {dentro} (barreira de pressão interna) está fora da camada {fora} (capa anticolapso); a capa anticolapso tira a pressão do mar de cima da barreira de pressão interna, por fora. |
| `aviso.secao.ordem.barreira_armadura_pressao` | Seção transversal: a camada {dentro} (barreira de pressão interna) está fora da camada {fora} (armadura de pressão); a armadura de pressão apoia a barreira de pressão interna por fora. |
| `aviso.secao.ordem.barreira_intermediaria` | Seção transversal: a camada {dentro} (barreira de pressão interna) está fora da camada {fora} (capa intermediária); a capa intermediária vai entre a barreira de pressão interna e a capa externa. |
| `aviso.secao.ordem.barreira_tracao` | Seção transversal: a camada {dentro} (barreira de pressão interna) está fora da camada {fora} (armadura de tração); as armaduras vão por fora da barreira de pressão interna. |
| `aviso.secao.ordem.capa_externa_camada_externa` | Seção transversal: a camada {dentro} (capa externa) está fora da camada {fora} (camada externa de proteção); a camada de proteção vai sobre a capa externa. |
| `aviso.secao.ordem.intermediaria_capa_externa` | Seção transversal: a camada {dentro} (capa intermediária) está fora da capa externa mais de fora (camada {fora}); a capa intermediária vai entre a barreira de pressão interna e a capa externa. |
| `aviso.secao.ordem.isolamento_capa_externa` | Seção transversal: a camada {dentro} (isolamento) está fora da capa externa mais de fora (camada {fora}); o isolamento vai entre as armaduras de tração e a capa externa. |
| `aviso.secao.ordem.pressao_tracao` | Seção transversal: a camada {dentro} (armadura de pressão) está fora da camada {fora} (armadura de tração); a armadura de pressão vai por dentro das armaduras de tração. |
| `aviso.secao.ordem.tracao_antiflambagem` | Seção transversal: a camada {dentro} (armadura de tração) está fora da camada {fora} (camada antiflambagem); a camada antiflambagem segura as armaduras de tração por fora. |
| `aviso.secao.ordem.tracao_capa_externa` | Seção transversal: a camada {dentro} (armadura de tração) está fora da camada {fora} (capa externa); a capa externa vai sobre as armaduras de tração. |
| `aviso.secao.ordem.tracao_isolamento` | Seção transversal: a camada {dentro} (armadura de tração) está fora da camada {fora} (isolamento); o isolamento vai entre as armaduras de tração e a capa externa. |
| `aviso.secao.pressao_na_ii` | Seção transversal: a camada {camada} é uma armadura de pressão, e a família II não tem (nela, as armaduras de tração levam o esforço circunferencial). |
| `aviso.secao.tracao_impar` | Seção transversal: número ímpar de camadas de armadura de tração ({n}); as armaduras de tração são enroladas cruzadas, aos pares (em geral duas ou quatro). |
| `aviso.solda_angulo_padrao` | Ângulo de impacto na solda desconhecido: usado o valor conservador {valor!r}°. |
| `aviso.sonda_angulo` | O ângulo da sonda {valor!r}° está fora da faixa do modelo [{minimo!r}, {maximo!r}]°. |
| `aviso.sonda_inversa_v_baixa` | Velocidade de escoamento {valor!r} m/s abaixo de {minimo!r} m/s: a vazão de areia pela leitura da sonda não deve ser usada. |
| `erro.agente_desconhecido` | Agente erosivo desconhecido: {chave}. |
| `erro.agente_sem_dado_para_material` | Não há orientação para {agente} sobre {material}: a prática recomendada só a dá para aço. |
| `erro.analise.campo_faltando` | Falta a entrada "{campo}". |
| `erro.analise.entradas` | As entradas guardadas têm o tipo errado ({tipo}). |
| `erro.base.nao_calculada` | A análise de erosão base não está calculada: recalcule-a (ou corrija as entradas dela). |
| `erro.base.sem_base` | Escolha a análise de erosão base. |
| `erro.base.tipo` | A base tem de ser uma análise de erosão do projeto. |
| `erro.base.uma_so` | A análise tem de depender de exatamente uma análise base (depende de {n}). |
| `erro.black_oil_sem_oleo` | O modelo black oil precisa de óleo (corte de água abaixo de 1). |
| `erro.caso_chave_desconhecida` | Campo(s) desconhecido(s) no caso: {chaves}. |
| `erro.catenaria.altura` | A altura do topo acima do fundo tem de ser maior que zero (veio {valor!r} m). |
| `erro.catenaria.angulo` | O ângulo do topo com a vertical tem de estar entre 0° e 90°, sem os dois (veio {valor!r}°). |
| `erro.catenaria.passo` | O espaçamento dos pontos tem de ser maior que zero (veio {valor!r} m). |
| `erro.catenaria.pontos_demais` | Este espaçamento dá {n} pontos, mais que {maximo}: use um espaçamento maior. |
| `erro.choke_unidade_desconhecida` | Unidade de carga de areia desconhecida: {chave}. |
| `erro.componente_desconhecido` | Componente desconhecido: {chave}. |
| `erro.csv.cabecalho` | Linha {linha}: o cabeçalho tem de ter as colunas {esperado}. |
| `erro.csv.colunas` | Linha {linha}: {n} colunas em vez de {esperado}. |
| `erro.csv.componente` | Linha {linha}: componente desconhecido "{texto}". |
| `erro.csv.numero` | Linha {linha}: {coluna} "{texto}" não é um número (use ponto decimal, sem separador de milhar). |
| `erro.csv.vazio` | O arquivo está vazio. |
| `erro.ensaio_poucos` | Dados de ensaio: são precisas pelo menos 2 velocidades (recebidas {n}). |
| `erro.ensaio_tamanhos` | Dados de ensaio: {n_u} velocidades para {n_e} perdas. |
| `erro.ensaio_velocidades_repetidas` | Dados de ensaio: as velocidades têm de ser distintas. |
| `erro.falta_propriedade` | A propriedade {nome} é obrigatória para uma fase que escoa. |
| `erro.fora_do_dominio` | {nome} = {valor} está fora de [{minimo}, {maximo}]. |
| `erro.gf_carcaca_minimo` | O fator da carcaça tem de ser pelo menos {minimo!r} (recebido {valor}). |
| `erro.gf_menor_que_um` | O fator de geometria tem de ser pelo menos 1 (recebido {valor}). |
| `erro.gf_sem_valor` | O fator de geometria informado precisa de um valor. |
| `erro.material_desconhecido` | Material desconhecido: {chave}. |
| `erro.modo_fluido_desconhecido` | Entrada de escoamento desconhecida: {chave}. |
| `erro.nao_finito` | {nome} tem de ser um número finito (recebido {valor}). |
| `erro.nao_positivo` | {nome} tem de ser maior que zero (recebido {valor}). |
| `erro.negativo` | {nome} não pode ser negativo (recebido {valor}). |
| `erro.projeto.analise` | uma análise do arquivo tem o campo "{detalhe}" inválido |
| `erro.projeto.campo` | o campo "{campo}" do projeto tem o tipo errado |
| `erro.projeto.chave_repetida` | a chave "{chave}" aparece duas vezes no mesmo objeto, e o arquivo fica ambíguo |
| `erro.projeto.ciclo` | as análises dependem umas das outras em ciclo (em "{detalhe}") |
| `erro.projeto.codificacao` | o arquivo não é texto UTF-8 (byte inválido na posição {posicao}) |
| `erro.projeto.dependencia` | a análise "{detalhe}" depende de si mesma ou de uma análise que não está no arquivo |
| `erro.projeto.formato` | o formato de projeto {formato} não é suportado (esta versão lê o formato {esperado}) |
| `erro.projeto.id_repetido` | duas análises do arquivo têm o mesmo identificador "{detalhe}" |
| `erro.projeto.json` | o arquivo não é JSON válido (linha {linha}, coluna {coluna}) |
| `erro.projeto.nao_finito` | o arquivo contém {valor}, que não é um número JSON válido |
| `erro.projeto.raiz` | o conteúdo não é um projeto (o arquivo tem de conter um objeto JSON) |
| `erro.reducao_d2_maior` | O diâmetro a jusante D2 ({d2}) tem de ser menor que D1 ({d1}). |
| `erro.reynolds_baixo` | Número de Reynolds {re!r} baixo demais para o modelo (exige escoamento turbulento). |
| `erro.rho_p_obrigatoria` | A densidade da partícula tem de ser informada para {agente}. |
| `erro.riser.base_componente` | A análise base é um(a) {componente}: o riser precisa de uma análise de erosão de duto flexível como base. |
| `erro.riser.camada_campos` | Camada {camada}: campos errados ({chaves}). |
| `erro.riser.camada_espessura` | Camada {camada}: a espessura tem de ser maior que zero (veio {valor!r} mm). |
| `erro.riser.camada_tipo` | Camada {camada}: tipo de camada desconhecido "{chave}". |
| `erro.riser.camadas_lista` | As camadas têm de ser uma lista (veio {tipo}). |
| `erro.riser.campo_texto` | {campo} "{texto}" não é um número (use ponto decimal, sem separador de milhar). |
| `erro.riser.carcaca_dentro` | Camada {camada}: a carcaça só pode ser a camada de dentro. |
| `erro.riser.catenaria_campo` | A catenária precisa de {campo}. |
| `erro.riser.celula_camada` | Camada {camada}: a espessura "{texto}" não é um número (use ponto decimal, sem separador de milhar). |
| `erro.riser.celula_ponto` | Ponto {ponto}: {campo} "{texto}" não é um número (use ponto decimal, sem separador de milhar). |
| `erro.riser.familia` | Família do produto desconhecida "{chave}" (II ou III). |
| `erro.riser.fonte` | Fonte de perfil desconhecida "{chave}". |
| `erro.riser.numero` | {campo} tem de ser um número finito (veio {valor!r}). |
| `erro.riser.ponto` | Ponto {ponto}: {erro} |
| `erro.riser.ponto_campos` | Ponto {ponto}: campos errados ({chaves}). |
| `erro.riser.pontos_iguais` | Os pontos {de} e {ate} estão na mesma posição. |
| `erro.riser.pontos_lista` | Os pontos têm de ser uma lista (veio {tipo}). |
| `erro.riser.poucos_pontos` | O perfil precisa de pelo menos {minimo} pontos para ter raio de curvatura (há {n}). |
| `erro.riser.sem_raio` | Nenhum ponto do perfil tem raio de curvatura finito (o perfil é reto): o raio local não pode ser usado. |
| `erro.rota.base_componente` | A análise base é um(a) {componente}: o diâmetro dela não é o diâmetro interno do tubo. Escolha uma base com um componente de tubo. |
| `erro.rota.celula` | Nó {no}: {campo} "{texto}" não é um número (use ponto decimal, sem separador de milhar). |
| `erro.rota.componente` | Nó {no}: componente desconhecido "{chave}". |
| `erro.rota.componente_na_ponta` | Nó {no}: uma curva ou um tê cego precisa de tubo dos dois lados (não no primeiro nem no último nó). |
| `erro.rota.deflexao_sem_componente` | Nó {no}: a direção muda {delta}° sem curva nem tê cego (confira as coordenadas se a linha devia ser reta). |
| `erro.rota.item_no` | Nó {no}: {erro} |
| `erro.rota.item_trecho` | Tubo reto {de}–{ate}: {erro} |
| `erro.rota.linha` | Tipo de linha desconhecido "{chave}". |
| `erro.rota.no_campos` | Nó {no}: campos errados ({chaves}). |
| `erro.rota.nos_iguais` | Os nós {de} e {ate} estão no mesmo ponto. |
| `erro.rota.numero` | Nó {no}: {campo} tem de ser um número finito (veio {valor}). |
| `erro.rota.poucos_nos` | Uma rota precisa de pelo menos 2 nós (há {n}). |
| `erro.rota.r_obrigatorio` | Nó {no}: a curva precisa do raio R em diâmetros do tubo. |
| `erro.rota.r_positivo` | Nó {no}: o raio R da curva tem de ser maior que zero (veio {valor}). |
| `erro.rota.r_sem_curva` | Nó {no}: R é só para a curva. |
| `erro.rota.reducao_no_fim` | Nó {no}: a redução só cabe no último nó (a jusante dela o diâmetro é outro: comece outra rota). |
| `erro.rota.sem_deflexao` | Nó {no}: a direção não muda aqui, então não cabe curva nem tê cego. |
| `erro.sem_escoamento` | Não há escoamento: líquido e gás são ambos zero. |
| `erro.sensibilidade_campo` | A entrada {campo} não pode ser variada para este componente. |
| `erro.sensibilidade_campo_vazio` | A entrada {campo} não tem valor neste caso. |
| `erro.sensibilidade_faixa` | O início da faixa ({inicio}) tem de ser menor que o fim ({fim}). |
| `erro.sensibilidade_pontos` | O número de pontos tem de estar entre {minimo} e {maximo} (recebido {n}). |
