# Erosion Rate — Manual do usuário

Edição 17 — 2026-12-27

## Sumário

- [Prefácio](#prefácio)
- [Introdução](#introdução)
- [1 Escopo](#1-escopo)
- [2 Referências normativas](#2-referências-normativas)
- [3 Termos e definições](#3-termos-e-definições)
- [4 Instalação e abertura](#4-instalação-e-abertura)
- [5 Projeto de exemplo](#5-projeto-de-exemplo)
- [6 Janela principal](#6-janela-principal)
- [7 Janelas de diálogo](#7-janelas-de-diálogo)
- [8 Arquivo do projeto](#8-arquivo-do-projeto)
- [9 Língua e casas decimais](#9-língua-e-casas-decimais)
- [10 Análise de erosão](#10-análise-de-erosão)
- [11 Aba Modelo: desenho do componente](#11-aba-modelo-desenho-do-componente)
- [12 Aba Gráficos](#12-aba-gráficos)
- [13 Abertura mínima de choke](#13-abertura-mínima-de-choke)
- [14 Rota](#14-rota)
- [15 Riser flexível](#15-riser-flexível)
- [16 Vazão de areia pela sonda](#16-vazão-de-areia-pela-sonda)
- [17 Gestão de areia](#17-gestão-de-areia)
- [18 Ensaio de material](#18-ensaio-de-material)
- [19 Diagnóstico de falha de choke](#19-diagnóstico-de-falha-de-choke)
- [20 Arquivos CSV](#20-arquivos-csv)
- [21 Exportação de desenhos, gráficos e mensagens](#21-exportação-de-desenhos-gráficos-e-mensagens)
- [22 Preparação do CFD](#22-preparação-do-cfd)
- [23 Malha do CFD](#23-malha-do-cfd)
- [24 Escoamento do CFD](#24-escoamento-do-cfd)
- [25 Erosão do CFD](#25-erosão-do-cfd)
- [26 Equações do CFD](#26-equações-do-cfd)
- [27 Parede que recua com a erosão](#27-parede-que-recua-com-a-erosão)
- [28 Dados das camadas do duto flexível](#28-dados-das-camadas-do-duto-flexível)
- [29 Carcaça exata no CFD](#29-carcaça-exata-no-cfd)
- [Anexo A (informativo) Avisos e erros](#anexo-a-informativo-avisos-e-erros)

## Prefácio

Este documento é o manual do usuário do Erosion Rate, o programa que calcula a taxa de erosão por partículas de areia
em componentes de tubulação. Ele é mantido no mesmo repositório do código, e cada mudança da tela atualiza a seção
dela no mesmo commit de documentação.

Esta 17.ª edição cancela e substitui a 16.ª edição (2026-12-26). A organização é a mesma, no estilo das Diretivas
ISO/IEC, Parte 2 (D-2026-12-20-1). A mudança em relação à edição anterior é o teste da placa de vídeo que o
programa faz ao abrir no Windows, e o que acontece quando ela não o passa (4.4).

O Erosion Rate é um projeto independente; não é afiliado à DNV nem à API, nem endossado por elas.

## Introdução

### 0.1 Como ler este manual

Este manual descreve o que a TELA mostra, com os nomes da tela em português (**Exibir → Idioma → Português**); na
primeira abertura a tela está em inglês, e o nome em inglês vem entre parênteses na primeira vez que aparece. As
equações, os métodos e de onde vem cada número estão no [manual técnico](MANUAL_TECNICO.md). Os desenhos e os
gráficos deste manual são SVG (texto editável) e as capturas de tela são PNG; todos saem do próprio programa pelo
`scripts/manual_figuras.py`, com o projeto de exemplo [`projeto_exemplo.json`](../exemplos/projeto_exemplo.json).
Este manual também sai em Word (`MANUAL_USUARIO.docx`) e em PDF (`MANUAL_USUARIO.pdf`), gerados deste texto por
`scripts/manual_word.py`.

### 0.2 Numeração e remissões

As seções deste manual são citadas pelo número: «Seção 12» é a seção 12 deste manual. As figuras e as tabelas são
numeradas em sequência (Figura 1, Tabela 1) e, no anexo, com a letra dele (Tabela A.1); a legenda da figura vai
embaixo dela, a da tabela em cima. Uma seção do manual técnico é citada com o nome dele, como em
[manual técnico, Seção 20](MANUAL_TECNICO.md#20-validação).

## 1 Escopo

Este manual descreve o uso do Erosion Rate pela tela: a instalação, a janela principal, as janelas de cada tipo de
análise (a erosão de um componente, a abertura mínima de choke, a rota, o riser flexível, a vazão de areia pela
sonda, a gestão de areia, o ensaio de material, o diagnóstico de falha de choke e a preparação do CFD, com a malha, o
escoamento, a erosão por impacto, as equações do usuário, a parede que recua e a carcaça exata), as abas Modelo, Resultados e Gráficos, o arquivo do projeto, os arquivos CSV, a exportação e cada aviso e cada erro que a tela pode escrever
(Anexo A). Ele segue o projeto de exemplo, que tem uma análise de cada tipo (Seção 5).

O manual não descreve as equações nem os métodos de cálculo, que estão no manual técnico.

## 2 Referências normativas

O documento a seguir é citado no texto de forma que parte ou todo o seu conteúdo constitui requisito deste manual.

- Erosion Rate — Manual técnico, 17.ª edição, 2026-12-27 ([`MANUAL_TECNICO.md`](MANUAL_TECNICO.md)).

## 3 Termos e definições

Para os fins deste manual, aplicam-se os termos e as definições a seguir.

**3.1 análise**: um cálculo guardado no projeto, com o tipo, o nome, as entradas e as dependências; aparece como uma
linha na árvore do painel Projeto.

**3.2 base**: a análise de erosão de que uma rota, um riser, uma vazão de areia pela sonda ou uma gestão de areia
dependem; a análise que depende aparece na árvore debaixo da base. A base de uma preparação do CFD pode ser também uma rota
ou um riser (Seção 22). Também aparece assim a análise de erosão que tira o K e o n de um ensaio de material (Seção 18).

**3.3 caso**: as entradas de uma análise de erosão (o componente, o escoamento, a areia, o material).

**3.4 aviso**: a mensagem de um valor fora da faixa de aplicação; o cálculo segue.

**3.5 erro**: a mensagem de um dado que impede o cálculo, ou de um arquivo que não abre; o cálculo para.

**3.6 referência de cálculo**: a recomendação prática de erosão por areia citada no README, de que vêm as contas; a
tela diz «a referência de cálculo».

**3.7 ponto quente**: um lugar da linha em que a conta da base diz que a erosão é alta; a preparação do CFD os põe em ordem
e corta a geometria em volta de um deles, o alvo (Seção 22).

**3.8 malha**: a geometria cortada dividida em células, em que a simulação calcula o escoamento (Seção 23).

**3.9 solver**: o programa de CFD, separado do Erosion Rate, que monta e verifica a malha (Seção 23) e calcula o escoamento
(Seção 24) a pedido dele. Os grãos de areia, quem os segue é o próprio Erosion Rate (Seção 25).

**3.10 monitor**: um número do escoamento que o programa acompanha enquanto a simulação anda, para saber quando ela parou de mudar
(Seção 24).

**3.11 refluxo**: o fluido que volta para dentro pela saída da geometria cortada (Seção 24).

**3.12 partícula**: um grão de areia da simulação; as partículas são uma amostra da areia, e cada uma vale por muitos grãos (Seção 25).

**3.13 choque**: uma batida de uma partícula na parede, com o lugar, a velocidade e o ângulo dela (Seção 25).

**3.14 ricochete**: a volta de uma partícula depois de um choque. As **restituições** são as partes da velocidade com que ela volta, contra a parede e
ao longo dela (Seção 25).

**3.15 pico**: a maior erosão calculada na parede, na média do disco (Seção 25).

**3.16 haste**: o cilindro de uma sonda, que entra pela parede do tubo e tem na ponta a face que perde material (Seção 22).

**3.17 gaiola, janelas e obturador**: a peça furada de um choke, os furos dela, por onde o fluido passa, e o cilindro que corre dentro dela e os
tapa (Seção 22).

**3.18 equação**: uma conta que você escreve com as variáveis de uma simulação e que o programa mostra num desenho, num gráfico ou num número
(Seção 26).

**3.19 cova**: o lugar da parede que a areia gastou; a **profundidade** dela é a distância até à parede de projeto (Seção 27).

**3.20 etapa**: um pedaço do tempo em que a conta da parede que recua usa uma forma só da parede (Seção 27).

**3.21 tira**: a chapa de aço dobrada de que a carcaça é feita, enrolada em hélice e presa na volta seguinte. As partes dela que o fluido molha são o **gancho**, a
**face de dentro**, a **alma** e o fundo do **vão** entre uma volta e a outra (Seção 28).

**3.22 folga**: a abertura do vão entre duas voltas da tira, na face de dentro (Seção 28).

**3.23 ply**: uma volta inteira de fitas numa camada que tem várias, cada uma com o ângulo e o sentido dela (Seção 28).

## 4 Instalação e abertura

### 4.1 Pelo instalador do Windows

Precisa do Windows 10 (versão 1809) ou mais novo, de 64 bits. O instalador é o arquivo `ErosionRate-<versão>-windows-x64-setup.exe`, na página de
lançamentos do projeto (`https://github.com/ptksilva18/Erosion-Rate/releases`). Ele não é assinado por um certificado pago: o Windows pode avisar que
não conhece quem o publicou. Confira antes que o arquivo é o publicado: o resumo SHA-256 que o comando abaixo mostra é o da página do lançamento.

```powershell
Get-FileHash .\ErosionRate-1.0.1-windows-x64-setup.exe -Algorithm SHA256
```

O instalador fala português, inglês e espanhol, e pergunta:

- **para quem instalar**: só para você, que não pede administrador, ou para todos os usuários do computador;
- **o que instalar**: **Tudo, com o solver do CFD**; **Sem o solver do CFD**, que ocupa menos; ou **Escolher as partes**. Sem o solver, só não se geram a
  malha, o escoamento e a erosão do CFD (Seções 23 a 25);
- **o Microsoft MPI**, quando o solver foi escolhido e o computador não o tem: o solver não abre sem ele. Ele não vem no pacote: o instalador baixa-o da
  Microsoft, confere-o e abre o instalador dele, que pede um administrador e mostra a licença dela. Recusado, o resto funciona, e ele pode ser instalado depois.

O programa fica no menu Iniciar como **Erosion Rate**. Depois da primeira instalação, **Testar o solver** (Seção 23) confirma que o CFD funciona no computador.
Uma versão nova instala-se por cima da anterior. O texto das licenças está na pasta da instalação, em `LICENSE.txt`, `THIRD_PARTY_NOTICES.txt` e `licenses`.

### 4.2 Desinstalação

Em **Configurações → Aplicativos** do Windows, escolha **Erosion Rate** e **Desinstalar**. Sai o que o instalador pôs. Ficam os seus projetos e as simulações,
que são seus, e o Microsoft MPI, que outros programas podem usar e que se desinstala na mesma lista. O desinstalador pergunta se quer tirar também as
configurações (a língua, as pastas, a posição das janelas).

### 4.3 Pelo código-fonte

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

### 4.4 O que algumas partes precisam

A vista 3D (Seções 11, 13 a 15 e 22 a 25) precisa de OpenGL; num computador sem ele, a vista diz isso no lugar da imagem e o
resto do programa funciona igual.

No Windows, o driver da placa de vídeo roda dentro do programa, e um driver com defeito pode fechá-lo. Por isso o programa testa a placa à parte antes de a usar:
na primeira vez que abre, quando a placa, o driver ou a versão do programa mudam, e quando da última vez não chegou a abrir. O teste demora alguns segundos.
Se a placa não o passar, quem desenha a vista 3D é o processador, mais devagar; se nem ele a desenhar, a vista fica desligada. Nos dois casos o painel
**Mensagens** diz qual deles foi, com o código da falha, e as contas são as mesmas. Um driver mais novo da placa pode resolver.

Só a malha, o escoamento e a erosão do CFD (Seções 23 a 25) precisam de outro programa, o solver: o instalador do Windows traz a parte dele que é usada, e
quem roda o programa pelo código-fonte instala-o à parte. Sem ele, tudo o mais funciona igual, os desenhos e os números da malha prevista também.

## 5 Projeto de exemplo

O arquivo [`docs/manual/exemplos/projeto_exemplo.json`](../exemplos/projeto_exemplo.json) tem uma análise de cada
tipo e as bases delas. Abra-o em **Arquivo → Abrir projeto de exemplo** (*File → Open example project*): ele abre como um projeto novo, sem
arquivo, e o **Salvar** pergunta onde gravar o seu, sem mudar o que vem com o programa. As análises chegam **Não calculadas**:
selecione cada uma na árvore e aperte **Recalcular** (F5) — uma análise com base calcula antes a base dela. A Figura 1
mostra a janela principal com o exemplo aberto, e a Tabela 1 dá as análises e os resultados.

![Figura 1 — A janela principal com o projeto de exemplo](../capturas/pt/janela_principal.png)

Tabela 1 — As análises do projeto de exemplo

| Análise na árvore | O que é | O resultado (3 casas na tela; o exato entre parênteses) |
|---|---|---|
| **Erosão 1 — Curva** | o exemplo de cálculo da referência: curva de 1.5 D num tubo de 0.1 m, v_ls = 5 m/s, v_gs = 10 m/s, areia de 250 μm, 0.1 ton/ano | E_L,m = 0.014 mm/ton (0.014395967310546785); E_L,y = 0.001 mm/ano (0.0014395967310546786) |
| **Rota 1 — Linha de produção** | seis nós com a base Erosão 1: curva no nó 2, tê cego no 3, solda (face) no 4, sonda no 5, redução no 6 | o item de maior perda é a redução do nó 6: 0.031 mm/ano (0.03094309860424217) |
| **Erosão 2 — Duto flexível (carcaça intertravada)** | D = 0.15 m, MBR = 2.0 m, fita de 1.0 mm, o resto como o padrão da janela | E_L,m = 0.004 mm/ton (0.004133653121347108); E_L,y = 4.134e-04 mm/ano (0.00041336531213471083) |
| **Riser flexível 1** | catenária estática com h = 1500 m, θ = 8°, Δs = 50 m, sobre a Erosão 2, seção da família III com nove camadas (Seção 28) | o raio da conta é o MBR de projeto (o padrão): E_L,y = 4.134e-04 mm/ano, igual à base; menor raio do perfil 242.511 m no TDP |
| **Abertura mínima de choke 1** | P1 = 100 bara, P2 = 40 bara, ρ1,m = 300 kg/m³, ρ2,m = 200 kg/m³, 0.05 g/s | V_c = 219.089 m/s (219.08902300206645); abertura mínima de 20 % do Cv máximo da gaiola |
| **Erosão 3 — Sonda intrusiva de erosão** | uma sonda a 45° na mesma linha da Erosão 1 (o tubo, o escoamento, a areia e o material dela) | E_L,m = 0.012 mm/ton (0.01158637652902628) |
| **Areia pela sonda 1** | a perda medida de 0.01 mm/ano na sonda da Erosão 3 | areia deduzida de 0.863 ton/ano (0.8630826017908121) |
| **Gestão de areia 1** | sobre a Erosão 1: 3 mm de sobre-espessura em 25 anos; 2 m³ de areia aceitos a cada 0.5 ano | areia aceitável de 6.424 ton/ano (6.424242424242424): quem limita é a capacidade de tratar a areia |
| **Ensaio de material 1** | três velocidades de ensaio, 20, 50 e 200 m/s, com perdas de exemplo | n = 2.475 (2.4747127470988723); K = 1.860e-09 (1.8601132440706026e-09) |
| **Diagnóstico de choke 1** | dois sintomas: passa vazão com o choke fechado e a vazão é maior que a calculada | quatro causas explicam os dois sintomas; uma explica um só |
| **Preparação de CFD 1** | sobre a Rota 1, com o alvo e os comprimentos automáticos e a pressão de 125 bara | o alvo é a redução do nó 6; a geometria cortada tem 1.743 m (1.7433012701892248), 0.7 m antes do cone e 1 m depois; a malha prevista tem 734976 células; o escoamento está na Seção 24, e a erosão, na Seção 25 |
| **Preparação de CFD 2** | sobre a Rota 1, com o alvo no tê do nó 3, a perna cega de 0.2 D, a malha mais grossa e o escoamento no tempo ligado | um escoamento que não assenta no permanente; a geometria cortada tem 1.8 m, 0.7 m antes do tê e 1 m depois; a malha prevista tem 49728 células; os números estão na Seção 24 |
| **Preparação de CFD 3** | sobre a Erosão 3, com uma haste de 12.7 mm que entra até o meio do tubo e a malha mais grossa | a malha prevista tem 147360 células; a perda média na face da ponta está na Seção 25 |
| **Erosão 4 — Galeria de choke** | a galeria de um choke na mesma linha da Erosão 1: gaiola de 0.07 m de raio, folga de 40 mm até o corpo, 0.12 m de altura | E_L,m = 0.024 mm/ton (0.024278451929320353); E_L,y = 0.002 mm/ano (0.0024278451929320355) |
| **Preparação de CFD 4** | sobre a Erosão 4, com quatro janelas de 40 mm abertas 30 mm, a malha mais grossa e um passo de tempo com o dobro do número de Courant de início (20) | a geometria cortada tem 1.98 m; a malha prevista tem 150976 células; a erosão de cada parte do choke está na Seção 25 |
| **Erosão 5 — Curva** | uma curva de 1.5 D numa linha de gás de 0.1 m, v_gs = 20 m/s, gás de 80 kg/m³, areia de 250 μm, 5 ton/ano | E_L,m = 0.097 mm/ton (0.09741126121902582); E_L,y = 0.487 mm/ano (0.4870563060951291) |
| **Preparação de CFD 5** | sobre a Erosão 5, com células maiores e a parede que recua ligada: 20 anos em quatro etapas, com uma parede de 6 mm | a geometria cortada tem 3.956 m; a malha prevista tem 522240 células; a parede gasta está na Seção 27 |
| **Erosão 6 — Duto flexível (carcaça intertravada)** | um duto fino numa linha de gás: D = 0.0508 m, MBR = 0.508 m, fita de 0.8 mm, v_gs = 20 m/s, gás de 70 kg/m³, areia de 150 μm, 0.1 ton/ano | E_L,m = 0.246 mm/ton (0.24639834675135938); E_L,y = 0.025 mm/ano (0.02463983467513594) |
| **Preparação de CFD 6** | sobre a Erosão 6, com a carcaça exata na malha: tiras de 0.8 mm com passo de 10 mm, uma curva de 45° | a geometria cortada tem 0.805 m; a malha prevista tem 2070601 células; os números estão na Seção 29 |

O exemplo da curva bate com o que a referência de cálculo imprime (0.014 mm/ton e 0.0014 mm/ano): com 3 casas a perda
anual aparece como 0.001; em **Exibir → Casas decimais → 4** ela aparece como 0.0014. A tabela completa dos
intermediários (α, A, β, γ, G, F(α), U_p…) e a conferência estão no
[manual técnico, Seção 20](MANUAL_TECNICO.md#20-validação).

As espessuras e os dados das camadas do riser e as medidas da tira da Preparação de CFD 6 são números de exemplo, digitados como o usuário
digitaria: nenhum vem da especificação de dutos flexíveis nem de um fabricante. Também são números de exemplo a perda medida pela sonda, a
sobre-espessura, a vida, o volume de areia e o nível de risco da gestão, as perdas do ensaio de material (de nenhum
material real), a haste da sonda, as medidas do choke (de nenhum choke real) e, na linha de gás, a areia por ano e a espessura da parede.

## 6 Janela principal

- **Menus**: **Arquivo** (*File*: **Novo**, **Abrir…**, **Abrir projeto de exemplo**, **Salvar**, **Salvar como…**, **Sair**) · **Editar**
  (*Edit*: as ações sobre a análise selecionada — abaixo) · **Exibir** (*View*: mostra e esconde os painéis;
  **Idioma** e **Casas decimais**, Seção 9; **Vista 3D**, Seção 11; **Cores dos campos do CFD**, Seção 24) · **Ferramentas** (*Tools*: **Nova análise de erosão…**, **Nova
  análise de abertura mínima de choke…**, **Nova análise de rota…**, **Nova análise de riser flexível…**, **Nova
  análise de ensaio de material (K e n)…**, **Nova análise de vazão de areia pela sonda…**, **Nova análise de gestão
  de areia…**, **Nova análise de diagnóstico de falha de choke…**, **Nova análise de preparação de CFD…**, **Ambiente
  de CFD…** (Seção 23) e **Equações do CFD…** (Seção 26)) · **Ajuda**
  (*Help*: **Manual do usuário** e **Manual técnico** abrem o PDF do manual na língua da tela, no leitor de PDF do
  sistema — a tela em espanhol abre o manual em inglês; **Sobre** mostra a versão do
  programa e a do modelo de cálculo, a licença e os avisos dos programas de terceiros).
- **Barra de ferramentas**: em três grupos, o arquivo (Novo, Abrir, Salvar e Salvar como), a análise selecionada (Editar entradas,
  Recalcular, Duplicar e Apagar) e uma análise nova de cada tipo. Passe o mouse para ver o nome. O ícone de cada tipo é o mesmo na
  barra, no menu e na árvore do painel Projeto; os ícones acompanham o tema claro ou escuro do sistema. O título da janela mostra o nome do projeto; um **\*** depois do nome quer dizer que há
  alterações não salvas.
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
  cadeia (de quais ela depende e quais dependem dela) —, os números com as casas decimais escolhidas (Seção 9), e
  os botões **Editar entradas…** e **Recalcular**. Selecionada a raiz, mostra o projeto (nome, arquivo, unidades,
  número de análises). Numa configuração nova o painel abre estreito: arraste a borda dele para ver os valores
  inteiros (a largura que você deixar volta na próxima abertura).
- **Centro**, sempre da análise selecionada: a aba **Modelo** (*Model*: o desenho — Seções 11, 13, 14, 15, 22 e 23; a vazão
  de areia pela sonda e a gestão de areia mostram o componente da base, e o ensaio de material e o diagnóstico de
  choke não têm desenho, o que a aba diz), a aba
  **Resultados** (*Results*: escolha a variável em **Variável**; a tabela mostra os valores, selecionáveis para
  copiar; Figura 2) e a aba **Gráficos** (*Charts*: Seção 12).

![Figura 2 — A aba Resultados com a análise Erosão 1 selecionada](../capturas/pt/janela_principal_resultados.png)

- **Painel Mensagens** (*Messages*, embaixo): uma lista só com tudo o que o programa diz — o registro (aberto,
  salvo, calculado…), os avisos de cada cálculo (cada um uma vez) e os erros (de entrada, de cálculo, de arquivo) —,
  cada linha com a **Hora**, a **Gravidade** (**Info**, **Aviso**, **Erro**, cada uma com o seu ícone), a análise de **Origem** e a
  **Mensagem**. **Mostrar** filtra pela gravidade; **Copiar** copia as linhas mostradas; **Exportar…** grava-as num
  arquivo de texto; **Limpar** limpa. Clicar numa linha que tem origem seleciona a análise na árvore. As mensagens
  valem na sessão (não vão ao projeto). As colunas Hora, Gravidade e Origem ficam na largura do texto mais largo;
  arraste a divisa no cabeçalho para mudar a largura de uma delas (ela fica como você deixou), e dê duplo clique na
  divisa para voltar à largura do texto. Ao trocar a língua, as linhas já escritas também mudam de língua (só a
  mensagem de erro que vem do sistema operacional fica como veio). Cada aviso e cada erro possível está no
  [Anexo A](#anexo-a-informativo-avisos-e-erros).
- **Barra de estado**: o projeto aberto e o sistema de unidades e, enquanto uma malha é gerada, um escoamento é
  simulado, uma erosão é calculada ou uma parede recua, o andamento, com o botão **Parar** (Seções 23 a 27).
- A janela, os painéis e a posição deles voltam como ficaram na última vez.

## 7 Janelas de diálogo

Toda janela de diálogo abre inteira na tela, com **OK** e **Cancel** fixos no pé (os botões do sistema; eles
aparecem em inglês em todas as línguas); se a tela for pequena, o conteúdo rola por dentro. Cada aba rola sozinha.
A janela não muda de tamanho sozinha: só você a aumenta, diminui ou maximiza. A janela **Cálculo de erosão** abre
grande, com cerca de 57 % da largura e 78 % da altura da tela (ou maior, se o conteúdo pedir), sem passar da
proporção 1459 : 1091 (largura : altura): numa área de tela muito larga — dois monitores que o sistema entrega como
uma tela só — ela não nasce esticada. As caixas de escolha mostram sempre o item mais longo da lista inteiro, em
qualquer língua.

**As caixas numéricas** guardam o número INTEIRO que você digita: 0.25451234 entra com todos os algarismos, e a caixa
passa a mostrar os que o campo não mostraria de costume. O decimal é o ponto, sem separador de milhar; a notação
científica vale (2.545e-1). Só num sistema configurado com vírgula decimal, um número com uma vírgula e nenhum ponto
também vale (0,2545). Um texto que não é um número, ou um número fora da faixa do campo, é **recusado**: ele fica na
caixa, em vermelho, com o motivo na dica (passe o mouse), e nada entra na conta no lugar dele. As setas somam ou tiram o
passo do campo. A roda do mouse só muda a caixa (ou a caixa de escolha) em que você clicou; por cima das outras, ela
rola a página.

**O OK** guarda as entradas e fecha a janela. Se uma caixa tem um número recusado, a janela fica aberta e leva você à
caixa; se outra entrada não pode ser lida — uma célula de tabela que não é um número, ou uma velocidade do ensaio sem a
perda —, a janela fica aberta e escreve o motivo acima dos botões. Nada do que você digitou se perde. O **Cancel**
fecha sempre.

## 8 Arquivo do projeto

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
abrir, cada análise volta **Não calculada** e **Recalcular** refaz a conta. As equações de uma preparação de CFD (Seção 26) e a faixa de cores de cada desenho
dela (Seção 24) também vão. Uma análise cujas entradas não podem ser
lidas, ou de um tipo que esta versão não conhece, aparece na árvore com o motivo, o painel Mensagens avisa, e ela
fica intacta no arquivo. O arquivo de uma versão anterior (formato 1, com um caso de erosão só) abre normalmente: o
caso vira a primeira análise, o Mensagens avisa, e o arquivo no disco só muda (para o formato 2) quando você salvar
— e então não abre mais nas versões anteriores. **Abrir…** e **Salvar como…** começam na pasta do último projeto.

O projeto de exemplo mostra o formato: cada análise tem `id` (16 caracteres no programa; o exemplo usa nomes
legíveis, até 64 caracteres), `tipo` (`erosao`, `rota`, `riser`, `choke_abertura`, `sonda_inversa`, `gestao_areia`,
`ensaio_material`, `choke_diagnostico`, `cfd`), `nome` (vazio = o automático), `entradas` e `depende_de`. Uma versão
anterior do programa, que não conhece os cinco últimos tipos, abre o arquivo e mostra essas análises como **Tipo
desconhecido**, intactas. Uma preparação do CFD com a malha gerada tem também `pasta`, o lugar dela no disco (Seção 23): a
malha, o escoamento e a erosão não vão no arquivo do projeto. Uma análise de erosão com o material do usuário (Seção 10) aparece numa versão anterior com
o motivo de as entradas não serem lidas, também intacta; as outras análises de erosão gravam-se como antes.

## 9 Língua e casas decimais

**Exibir → Idioma** (*View → Language*): English, Português ou Español. A tela inteira troca na hora (menus,
painéis, a janela aberta depois) e a escolha volta na próxima abertura. Na primeira abertura, a tela está em inglês.
Os manuais existem em português e em inglês.

**Exibir → Casas decimais** (*View → Decimal places*): de 0 a 10 casas (3 na primeira abertura) ou **Todos os
dígitos (valor exato)**. Vale para todo número que a tela escreve — as tabelas das janelas e da aba Resultados, o
Propriedades, o Mensagens, a legenda e as cotas dos desenhos, os textos abaixo das tabelas e dos gráficos. Um número
menor que a última casa (com 3 casas, abaixo de 0.001) sai em notação científica, por exemplo 4.134e-04. O valor
EXATO não se perde: passe o mouse sobre o número (a dica), ou selecione e copie (Ctrl+C, ou o botão direito →
**Copiar o valor exato**); o **Copiar** e o **Exportar…** do Mensagens também levam o exato. As contas e o arquivo do
projeto guardam o número inteiro; as caixas onde você digita as entradas não seguem esta escolha: mostram as casas do
campo, ou todos os algarismos quando o número tem mais (Seção 7). O separador decimal que a tela escreve é sempre o
ponto, nas três línguas (50.000 é cinquenta, com três casas; nunca cinquenta mil). Uma janela já aberta fica com
as casas de quando abriu. A escolha volta na próxima abertura.

## 10 Análise de erosão

Abre-se em **Ferramentas → Nova análise de erosão…**. As contas seguem a referência de cálculo citada no README (a
recomendação prática de erosão por areia, edição de 2015 emendada em 2021); o método de cada componente está no
[manual técnico, Seção 12](MANUAL_TECNICO.md#12-componentes). A janela **Cálculo de erosão** (Figura 3) tem quatro
abas:

![Figura 3 — A janela Cálculo de erosão com a análise Erosão 1](../capturas/pt/janela_erosao.png)

- **Componente**: o componente (**Tubo reto e liso**, **Junta soldada — face para o escoamento**, **Junta soldada —
  lado a jusante**, **Curva**, **Tê cego**, **Redução**, **Sonda intrusiva de erosão**, **Duto flexível (carcaça
  intertravada)**, **Galeria de choke**), o **Material do alvo**, o **Agente erosivo**, o **Arranjo da tubulação**
  (o fator de geometria) e a geometria do componente escolhido — só os campos que ele usa aparecem.
- **Material do usuário**, a última opção do Material do alvo: abre uma moldura na mesma aba com os números de um
  material que a lista não tem.
  - **K e n do material**: **digitados aqui**, ou **de uma análise de ensaio do projeto** (Seção 18, com a Figura 35);
  - **Constante de erosão K**, **Expoente de velocidade n** e **Densidade do material**: cada um só entra na conta com a
    marca **informado**. Um número que falta não é completado: o cálculo diz qual falta;
  - **Curva de ângulo F(α)**: **dúctil** ou **frágil**.

  O K é o do ângulo em que F(α) = 1. Num material dúctil, um K medido a 90° dá uma erosão 40 % mais baixa que a certa;
  num frágil, um K medido a 30° dá um terço da certa. O programa não tem como saber o ângulo, e o aviso aparece em toda
  conta que usa o material do usuário. O K e o n valem para a areia do ensaio; com um agente que não é areia de quartzo
  nem cavaco metálico, a conta é recusada. Com o cavaco metálico, e na face da solda, um modelo de aço, um aviso pede para
  conferir se o material é um aço.
- **O agente e o material**: a referência só traz números para aço nos agentes que não são a areia de quartzo. Com um
  material da lista que não é aço, a conta com qualquer um deles é recusada, a do cavaco metálico incluída.
- **O tubo reto e o lado a jusante da solda**: a equação destes dois componentes é a de um tubo de aço com areia de
  quartzo, e não usa o K do material nem o do agente. O Material do alvo continua à vista, e a moldura dos números do
  material do usuário não aparece. Com outro material ou outro agente o número não muda, e um aviso diz de que ele é:
  - com um material da lista que não é aço e não é frágil (os dois PRFV, o PEAD e o alumínio), o aviso diz também para que
    lado o número erra, pela perda do material e a do aço na velocidade da conta. Acima de 1.6 m/s os quatro perdem mais
    espessura que o aço: a erosão esperada é MAIOR que a mostrada;
  - com um material frágil, ou com o material do usuário se ele não for um aço, o programa não diz para que lado o número
    erra;
  - com um agente que erode o aço mais ou menos que o quartzo, o aviso diz o lado num tubo de aço.
- **A curva com gás leve e devagar**: a fórmula desconta a areia que acompanha o fluido e bate menos na curva. Com um gás a baixa pressão ela faz
  esse desconto também com grãos que o gás não desvia, e o resultado pode ficar dezenas de vezes abaixo do real. O número não muda, e um aviso diz por
  quanto a fórmula dividiu a erosão. Entre a velocidade em que ele aparece e uma pouco maior, a erosão calculada pode saltar dezenas de vezes: o
  salto é da fórmula, e não da areia. O aviso vale também para a carcaça de duto flexível e para a galeria de choke, que usam a mesma fórmula.
- **Fluido**: o modo — **Velocidades superficiais**, **Vazões mássicas** ou **Modelo black oil** — e as
  propriedades. As propriedades de uma fase ausente podem ficar desmarcadas (a marca **informado**); faltando a de
  uma fase presente, o cálculo diz qual falta.
- **Areia**: o tamanho e a densidade da partícula (desmarcada, vale a do agente) e a carga de areia (kg/s, g/s,
  ton/ano, ppmW ou ppmV); a massa total de areia, se marcada, dá a perda acumulada.
- **Resultados**: o botão **Calcular**. A tabela mostra a perda por tonelada de areia E_L,m [mm/ton], a perda anual
  E_L,y [mm/ano] e a acumulada E [mm], e depois todos os valores intermediários com a unidade — cada número com as
  casas decimais escolhidas (Seção 9) e o valor exato do cálculo na dica e no Copiar. Os avisos (parâmetro fora da
  faixa de aplicação do modelo, ângulo fora da faixa de validade, precisão do modelo da galeria de choke) aparecem no
  painel Mensagens como **Aviso**; a janela diz quantos são. Um dado que impede a conta (ex.: diâmetro de saída da
  redução maior que o de entrada) aparece na própria janela e no Mensagens como **Erro**, e a tabela fica vazia.
- **Calcular** guarda as entradas na análise (numa análise nova, é aí que ela entra no projeto); **OK** guarda o
  caso sem calcular; **Cancel** fecha sem guardar o que não foi calculado.
- Os resultados também ficam na aba Resultados e no Propriedades, enquanto a análise estiver **Calculada**.
  Guardar com OK um caso diferente do calculado deixa a análise **Desatualizada** e limpa os resultados e os
  gráficos: eles só valem para o caso que os calculou.

**No exemplo**: a análise Erosão 1 é o exemplo da referência (Tabela 1). Mude a carga de areia para 0.2 ton/ano e
aperte Calcular: a perda anual E_L,y dobra exatamente (0.0028791934621093572 mm/ano) e a perda por tonelada E_L,m não
muda (ela é por tonelada de areia; o [manual técnico, 12.1](MANUAL_TECNICO.md#121-saídas-comuns-e-o-c_unit), mostra
as duas saídas); a Rota 1 e a Gestão de areia 1, que dependem dela, ficam **Desatualizadas** até o Recalcular.

## 11 Aba Modelo: desenho do componente

- Mostra o componente da análise de erosão selecionada, cotado com as entradas do caso (diâmetros, raio da curva,
  ângulos, altura do cordão de solda, dimensões da galeria de choke), sem precisar calcular. Sem caso, a aba diz
  como criar um. Se as entradas guardadas da análise não podem ser lidas (um arquivo editado à mão, por exemplo), a
  aba Modelo e a aba Gráficos dizem o motivo.
- Os itens cotados estão em escala; os sem cota (comprimentos retos, por exemplo) são esquemáticos — a nota no pé da
  aba diz isso e o que cada desenho supõe (ex.: a curva é desenhada com 90° de deflexão, que o modelo da curva não
  usa; a galeria de choke é vista de cima).
- O ponto vermelho e as linhas vermelhas marcam onde a erosão é calculada (o ponto de impacto na parede externa da
  curva e do flexível, a extremidade cega do tê, as paredes do cone da redução, o flanco do cordão de solda ou a zona
  a jusante dele, a face da sonda, a parede do corpo em volta da galeria).
- A tabela abaixo do desenho lista cada grandeza do caso com o valor e a unidade. Ela toma até 8 linhas e 30 % da altura da aba; o resto
  vê-se rolando.
- O texto de cada cota fica do lado de fora da linha dela, e uma linha que passa por baixo de um texto interrompe-se em volta das letras.
- **Vista 3D**, na caixa ao lado do título (a outra escolha é o **Desenho cotado**): o mesmo componente em volume (Figura 4), com as
  medidas da análise. A parede do lado de quem olha não aparece, para se ver por dentro, e a parede em que a conta dá a perda está em
  vermelho. O que a análise não tem é
  esquemático, e a nota embaixo do desenho diz o que é: o comprimento dos trechos retos, a perna cega do tê, o tamanho do elemento da
  sonda, o cordão da solda sem a altura dada e a gaiola do choke, que aparece sem as janelas.
- **Ajustar à vista** (*Fit view*) ajusta o desenho à aba; no desenho cotado, a roda do mouse aproxima e afasta, e arrastar o fundo
  move o desenho. Enquanto você não aproxima nem move, o desenho se reajusta quando a janela ou os painéis mudam de
  tamanho; depois da roda, do arraste do fundo ou de uma tecla que rola a vista, o seu zoom e o ponto do meio da
  vista ficam até o Ajustar à vista (ou até trocar de análise ou de desenho). Arrastar um texto ou uma linha de cota
  não conta. O zoom não vai ao arquivo.
- **Exportar…** grava o desenho (Seção 21).

![Figura 4 — A vista 3D da Erosão 1](../capturas/pt/componente_3d.png)

**O mouse e as vistas em 3D** são os mesmos em toda vista 3D do programa: a do componente, a da rota, a do riser, a do choke, a da malha e as dos resultados do CFD. A
Tabela 2 dá os gestos e as teclas. O giro é livre: não para em cima nem embaixo.

Tabela 2 — O mouse e o teclado na vista 3D

| O gesto | O que faz |
|---|---|
| Arrastar com o botão do meio | gira em volta do ponto do modelo que está debaixo do cursor; fora do modelo, em volta do meio da cena |
| Arrastar com o botão esquerdo | gira em volta do centro de giro, que no começo é o meio da cena; um clique num ponto do modelo põe-no ali, e o ponto passa ao meio da vista; um clique fora do modelo desfaz |
| Ctrl + arrastar | move |
| Shift + arrastar | aproxima, para cima, e afasta, para baixo |
| Roda | aproxima e afasta, com o que está debaixo do cursor parado no lugar |
| Arrastar com o botão direito | marca a região a aproximar |
| Clique com o botão direito | abre o menu das vistas |
| 0, 1, 2, 3, 7, 8, 9 no teclado numérico | as vistas isométrica, frente, baixo, direita, esquerda, cima e trás |
| 4 e 6 no teclado numérico | a vista anterior e a seguinte |
| . e 5 no teclado numérico | guarda a vista de agora na tecla 0, e desfaz isso |
| Setas; Ctrl + setas | movem; giram 15° de cada vez |
| F7; H | a cena inteira, da direção em que se está a olhar; a vista em que ela abriu |

- **Os botões em cima da vista** (Figura 5) são a vista do começo, as sete vistas padrão, a anterior, a seguinte e a **projeção ortográfica**, em que as
  linhas paralelas ficam paralelas. O último abre as escolhas do mouse. Numa janela estreita, os que não cabem passam para a seta no fim da barra.
- **Ajustar à vista** mostra a cena inteira sem mudar a direção de que se olha.
- **Os eixos no canto**: um clique numa ponta põe aquele eixo de frente, e um clique na bola do meio, a vista isométrica. O Z é o alto; de frente, o X vai para a
  direita. Eles saem também na imagem exportada.
- **Exibir → Vista 3D** guarda o costume de cada um, para todos os projetos: **Ctrl + arrastar move, Shift + arrastar aproxima** ou o contrário; a projeção ortográfica;
  e **O lugar do cursor escolhe o eixo de giro**, em que o giro é livre perto do meio da vista, em volta do eixo vertical junto dos lados, em volta do horizontal junto do
  alto e de baixo, e em volta do eixo que sai da tela no resto.

![Figura 5 — A aba Modelo com a vista 3D da Rota 1, os botões das vistas e os eixos no canto](../capturas/pt/janela_vista_3d.png)

A Tabela 3 traz os nove desenhos, com os casos de exemplo do acervo de validação do programa.

Tabela 3 — Os desenhos dos nove componentes

| | |
|---|---|
| ![Tubo reto e liso](../figuras/pt/componente_tubo_reto.svg) a) Tubo reto e liso | ![Junta soldada — face](../figuras/pt/componente_solda_face.svg) b) Junta soldada — face para o escoamento |
| ![Junta soldada — jusante](../figuras/pt/componente_solda_jusante.svg) c) Junta soldada — lado a jusante | ![Curva](../figuras/pt/componente_curva.svg) d) Curva (a Erosão 1) |
| ![Tê cego](../figuras/pt/componente_te_cego.svg) e) Tê cego | ![Redução](../figuras/pt/componente_reducao.svg) f) Redução |
| ![Sonda intrusiva](../figuras/pt/componente_sonda.svg) g) Sonda intrusiva de erosão | ![Duto flexível](../figuras/pt/componente_flexivel.svg) h) Duto flexível (a Erosão 2) |
| ![Galeria de choke](../figuras/pt/componente_choke_galeria.svg) i) Galeria de choke | |

## 12 Aba Gráficos

Escolha o gráfico em **Gráfico** e aperte **Desenhar** (Figura 6): o programa calcula o caso da análise e desenha.
Cada ponto de uma curva é o mesmo cálculo da janela de erosão, com todos os algarismos — nada é interpolado. A caixa
Gráfico lista só os gráficos que funcionam com a análise selecionada na árvore: com uma análise de erosão (ou
nenhuma), os quatro abaixo; com uma rota, as barras por componente e os ensaios de validação (Seção 14); com um
riser, os seus dois, os três de caso e os ensaios de validação (Seção 15); com uma abertura de choke, os seus dois e
os ensaios de validação (Seção 13); com uma vazão de areia pela sonda, uma gestão de areia ou um ensaio de material, o
seu e os ensaios de validação (Seções 16 a 18); com uma preparação de CFD, os três do escoamento, os três da erosão, os das equações, os dois da parede que recua e os ensaios de validação (Seções 24 a 27);
com um diagnóstico de choke, só os ensaios de validação.

![Figura 6 — A aba Gráficos com a sensibilidade da Erosão 1](../capturas/pt/janela_principal_graficos.png)

- **Sensibilidade a uma entrada** (Figura 7): escolha a entrada em **Entrada variada** (as do escoamento no modo
  escolhido — velocidades superficiais, vazões mássicas ou as do black oil —, o tamanho da partícula, a carga de
  areia e a geometria do componente; só as que o caso usa), a saída em **Resultado no gráfico** (perda por tonelada,
  anual ou acumulada), a faixa em **De** e **Até** (de início, de 0.25× a 2× o valor do caso) e o **Número de
  pontos**. O ponto de operação (o valor do caso) aparece marcado. Um valor que o cálculo recusa fica como lacuna na
  curva, e o gráfico diz quantos foram recusados e por quê. Um ponto fora de uma faixa (a de aplicação do modelo ou a das
  velocidades do ensaio do material) fica na curva, e o texto abaixo do gráfico diz quantos são.

  ![Figura 7 — Sensibilidade da Erosão 1 à velocidade superficial do líquido](../figuras/pt/grafico_sensibilidade.svg)

- **Perda acumulada e vida** (Figura 8): a perda acumulada E(t) = E_L,y·t até o **Período**, a linha da
  **Sobre-espessura de erosão** e o tempo de vida até consumi-la (vida = espessura admissível / E_L,y). A espessura
  admissível e o período são dados do seu projeto (de início, 3.0 mm e 25 anos). Se a vida passa do período, o
  gráfico diz.

  ![Figura 8 — Perda acumulada e vida da Erosão 1](../figuras/pt/grafico_vida.svg)

- **Função do ângulo de impacto F(α)** (Figura 9): a função do ângulo de impacto do material do alvo (dúctil ou
  frágil), de 0° a 90°, com o α do caso marcado. Os componentes cujo modelo não usa F(α) (tubo reto, tê cego, solda
  a jusante) dizem isso no lugar do gráfico.

  ![Figura 9 — F(α) do aço carbono, com o α = 30° da Erosão 1](../figuras/pt/grafico_f_alfa.svg)

- **Ensaios de validação** (Figura 10): o programa contra os ensaios medidos que validam a referência de cálculo (17
  ensaios: curvas com gás, com ar e com gás e líquido, e a sonda intrusiva). Não usa o caso do projeto: desenha mesmo
  sem caso. Eixo horizontal: a taxa medida (a profundidade de erosão dividida pela massa de areia do ensaio, exata);
  eixo vertical: a taxa calculada pelo programa (círculos) e o cálculo que a referência imprime (quadrados vazados),
  em mm/ton, escala log-log, com a reta da igualdade e as do fator 2. O texto embaixo diz quantos ensaios ficam
  dentro do fator 2 e, para cada um, o programa, o medido e a razão (o exato na dica); os ensaios fora do fator 2 vêm
  marcados. Hoje: 13 dos 17 dentro do fator 2 ([manual técnico, 20.2](MANUAL_TECNICO.md#202-ensaios-do-apêndice-e)).

  ![Figura 10 — Os ensaios de validação](../figuras/pt/grafico_validacao.svg)

- A barra do gráfico volta a vista, aproxima, move e **exporta** (Seção 21).
- Os controles que você muda (a entrada variada, a saída, a faixa, o número de pontos, a espessura admissível e o
  período) ficam guardados com a análise selecionada e vão ao arquivo do projeto (o \* do título mostra que há o que
  salvar): voltam ao selecionar a análise, depois de recalcular e ao abrir o projeto. Cada análise tem os seus; uma
  análise sem nada guardado abre com os valores iniciais. Um valor guardado que não vale mais para o caso (a entrada
  que o componente não tem, a faixa fora da caixa) volta ao inicial. O gráfico escolhido em Gráfico não se guarda:
  ele segue a seleção.

## 13 Abertura mínima de choke

Abre-se em **Ferramentas → Nova análise de abertura mínima de choke…**. Uma orientação de exemplo para chokes de
gaiola: a abertura mínima recomendada, em % do Cv máximo da gaiola, pela carga de areia e pela velocidade de
estrangulamento. Cada cálculo é uma análise do projeto, como a de erosão. O método está no
[manual técnico, 13.1](MANUAL_TECNICO.md#131-abertura-mínima-recomendada). A Figura 11 mostra a janela com o exemplo,
depois do Calcular.

![Figura 11 — A janela Abertura mínima de choke com o exemplo, depois do Calcular](../capturas/pt/janela_choke.png)

- **Pressões e densidades da mistura**: a **Pressão a montante P1** e a **Pressão a jusante P2** [bara] e as
  densidades da mistura a montante **ρ1,m** e a jusante **ρ2,m** [kg/m³]. P1 menor que P2 é recusado na própria
  janela.
- **Carga de areia**: a **Unidade da carga** (g/s, kg/s ou ton/ano) e a carga. A tabela é lida em g/s: a carga em
  outra unidade é convertida exatamente (0.1 g/s = 3.1536 ton/ano).
- **Calcular** mostra a velocidade de estrangulamento V_c = (4·(P1 − P2)/(ρ1,m + ρ2,m))^0.5 [m/s], com as pressões
  em Pa, a carga em g/s e a abertura mínima (o exato na dica e no Copiar), e a faixa de operação recomendada («de
  X % a 100 % do Cv máximo da gaiola»). A **Tabela de orientação**, embaixo, destaca em azul a célula usada. Cada
  faixa da tabela inclui o limite inferior e exclui o superior; um valor sobre o limite recebe a abertura maior.
  Acima de 400 m/s a tabela não dá abertura.
- O aviso de que a orientação é um exemplo (ajuste-a às recomendações do fabricante do choke) vai ao painel
  Mensagens. **Calcular** e **OK** guardam as entradas na análise (e no arquivo, ao salvar); **Editar entradas…**
  reabre a janela com elas; **Cancel** fecha sem guardar o que não foi calculado. O resultado aparece também na aba
  Resultados e no Propriedades.
- **No exemplo**: V_c = (4·(100 − 40)·10⁵ / (300 + 200))^0.5 = 219.089 m/s; a carga de 0.05 g/s cai na linha
  «0.01 ≤ areia < 0.1 g/s» da tabela e a V_c na coluna «200 ≤ V_c ≤ 400 m/s»: abertura mínima de 20 %, faixa
  recomendada de 20 % a 100 %.
- A aba **Modelo**, com a análise selecionada: na caixa ao lado do título, **Corte esquemático** (Figura 12) ou
  **Vista 3D** (Figura 13; o mesmo choke, com o corpo e a gaiola cortados). É um ESQUEMA, sem escala e sem cota: a
  análise não tem as dimensões do choke; a posição do obturador é ilustrativa e não mostra a abertura. A legenda
  traz as entradas e, depois do Calcular, a V_c, a carga em g/s e a abertura mínima.

  ![Figura 12 — O corte esquemático do choke de gaiola](../figuras/pt/choke_corte.svg)

  ![Figura 13 — A vista 3D do choke de gaiola](../capturas/pt/choke_3d.png)

- A aba **Gráficos**: **Choke: abertura mínima contra a V_c** (Figura 14: os degraus da linha da tabela que vale para
  a carga do caso, a faixa recomendada e o ponto de operação; o círculo cheio diz que a ponta pertence à faixa, o
  vazado que não; acima de 400 m/s, a V_c do caso tracejada) e **Choke: V_c contra a queda de pressão** (Figura 15: a
  equação com ρ1,m, ρ2,m e P1 do caso fixos e P2 de P1 a zero; o texto diz a queda em que a V_c chega a 50, 100, 200
  e 400 m/s). Numa linha real ρ2,m muda com P2: a curva é a equação com os números do caso, não um modelo do
  escoamento. Os ensaios de validação também aparecem na lista.

  ![Figura 14 — Abertura mínima contra a V_c](../figuras/pt/grafico_choke_abertura.svg)

  ![Figura 15 — V_c contra a queda de pressão](../figuras/pt/grafico_choke_vc.svg)

## 14 Rota

Abre-se em **Ferramentas → Nova análise de rota…**. A linha de produção ou a anular, nó a nó, com a perda anual de
cada componente no caminho. Cada rota é uma análise do projeto e depende de UMA análise de erosão (a **base**): a rota
aparece na árvore debaixo dela. A Figura 16 mostra a janela inteira com a Rota 1 calculada; a Figura 17 e a Figura 18
mostram de perto a tabela dos nós e a dos resultados.

![Figura 16 — A janela da rota com a Rota 1 (vista geral)](../capturas/pt/janela_rota.png)

![Figura 17 — Detalhe: a tabela dos nós da Rota 1](../capturas/pt/janela_rota_nos.png)

![Figura 18 — Detalhe: a tabela dos resultados da Rota 1, um item por linha](../capturas/pt/janela_rota_resultados.png)

- **Linha**: a linha de produção ou a anular (o nome da análise diz qual). **Análise de erosão base**: a análise de
  erosão de onde vêm, iguais para todo componente da linha, o diâmetro interno, o escoamento, a areia, o material, o
  arranjo do impacto e a geometria da solda, da sonda e da redução. O componente da própria base não entra. A
  carcaça flexível e a galeria de choke não servem de base. Sem análise de erosão no projeto, a janela diz como criar
  uma.
- **Nós (escoamento do primeiro ao último)** (Figura 17): x para o leste, y para o norte, z para cima, em metros; o
  escoamento vai do primeiro nó ao último. Entre dois nós há um tubo reto. Em cada nó, o **Componente no nó**: curva
  ou tê cego num nó interno onde a direção muda (a curva pede o **R** em diâmetros do tubo); solda (face ou jusante)
  ou sonda num nó onde a direção não muda; redução só no último nó; ou nenhum. Uma mudança de direção sem curva nem tê
  é recusada, com o ângulo na mensagem (mesmo um quase reto: corrija a coordenada). Os números só com ponto decimal,
  sem separador de milhar. **Adicionar nó**, **Inserir nó** (acima do selecionado), **Remover nó**. **Inverter o
  sentido** inverte a ordem dos nós: a entrada vira a saída; as coordenadas, o componente e o R de cada nó vão
  juntos, como digitados.
- **Importar CSV…**: Seção 20.
- **Calcular** calcula cada componente pelo mesmo cálculo da janela de erosão, com todos os algarismos: o tubo reto
  de cada trecho e o componente de cada nó. A tabela (Figura 18) mostra a perda por tonelada e a anual de cada item;
  o texto embaixo diz o item de maior perda anual (ou que tudo é zero, se a base não tem areia). Os avisos vão ao
  Mensagens. **OK** guarda; **Editar entradas…** reabre; **Recalcular** calcula antes a base, se ela não estiver
  calculada.
- O modelo da curva usa só o raio R: a deflexão de cada nó aparece (em graus), mas não entra no cálculo. Uma linha
  usa um estado de escoamento só (o da base): sem hidráulica ao longo da rota; para pressão e velocidade que mudam,
  divida a linha em rotas, cada uma com a sua base.
- **No exemplo**: a perda anual de cada item, com todos os algarismos, está na Tabela 4. A solda do nó 4 usa o
  ângulo padrão de 60° do cordão (a base não deu outro), e o Mensagens avisa.

Tabela 4 — A perda anual de cada item da Rota 1 (o valor exato)

| Item | E_L,y [mm/ano] |
|---|---|
| cada um dos cinco tubos retos | 9.056714454886218e-06 |
| nó 2 — Curva (R = 1.5 D, igual à base) | 0.0014395967310546786 |
| nó 3 — Tê cego | 0.00044014883179668547 |
| nó 4 — Junta soldada — face para o escoamento | 0.0012168279540126972 |
| nó 5 — Sonda intrusiva de erosão | 0.0011586376529026281 |
| nó 6 — Redução (D2 = 0.05 m, cone de 30°, os padrões da base) | 0.03094309860424217 |

- **Modelo**: na caixa ao lado do título, **Isométrico** (Figura 19) ou **Vista 3D** (Figura 20). O isométrico (os
  eixos horizontais a 30°: o tamanho no papel não é o verdadeiro; cada cota L é o comprimento 3D verdadeiro do tubo)
  traz os nós numerados (o primeiro como «1 (entrada)», o último como «N (saída)»), uma seta do escoamento no começo
  do primeiro tubo e outra no fim do último, os eixos de referência e cada componente na cor da sua perda anual, do
  azul (a menor) ao vermelho (a maior) desta rota. A legenda traz o comprimento total, a deflexão de cada nó interno
  e a perda anual de cada item (com mais de 8 linhas, ela rola).

  ![Figura 19 — O isométrico da Rota 1](../figuras/pt/rota_isometrico.svg)

- **A vista 3D da rota**: a rota em escala verdadeira, com o tubo no diâmetro interno D da base, cada componente na
  cor da sua perda (as mesmas cores do isométrico), vista no começo da mesma direção dele. O mouse e as vistas padrão estão na Seção 11; enquanto você não gira, move
  nem aproxima, a vista se reajusta sozinha quando a janela ou os painéis mudam de tamanho. Cada curva é o arco de raio R·D tangente aos dois tubos (o nó é onde as
  linhas de centro deles se cruzam); uma curva que não cabe com o seu R entre os vizinhos é desenhada como canto e a
  nota diz os nós (a conta usa o R como foi dado). A solda e a sonda são um colar em volta do tubo, o tê cego ganha o
  lado fechado e a redução é um cone até D2, todos de tamanho esquemático. Numa rota longa o tubo é fino demais para
  se ver de longe: a linha de centro, na mesma cor, fica sempre à vista. A escolha (isométrico ou 3D) fica para as
  próximas rotas que você selecionar.

  ![Figura 20 — A vista 3D da Rota 1](../capturas/pt/rota_3d.png)

- O arranjo do desenho da rota: o número de cada nó nasce do lado que os tubos e as cotas deixam livre. Num desenho pequeno, ou com nós
  muito juntos, dois textos ainda podem encontrar-se: arraste com o mouse o número de um nó, o nome de um eixo ou o texto de uma cota; ele
  fica preso ao seu ponto por uma linha tracejada. A linha de uma cota arrasta-se só na perpendicular ao tubo, e as
  linhas de chamada seguem presas às pontas do tubo. Os nós não se arrastam (as coordenadas mudam-se na tabela). Um
  clique sem arrastar não muda nada. O arranjo vai com o projeto ao salvar (o título ganha o `*`), sem mudar entrada
  nem cálculo: a análise segue **Calculada**. Ele fica igual ao trocar de língua. **Restaurar arranjo** volta ao
  desenho automático. Arrastar o fundo move a vista.
- **Resultados**: uma linha por item, na ordem do escoamento. **Gráficos**: **Rota: perda por componente**
  (Figura 21), as barras da perda anual com as mesmas cores, o item de maior perda com a borda grossa e os números
  exatos embaixo.

  ![Figura 21 — A perda por componente da Rota 1](../figuras/pt/grafico_rota.svg)

- **Propriedades**: a linha, a base, o número de nós e cada nó (as coordenadas, o componente, o R); o resumo e a
  perda anual de cada nó e de cada tubo.

## 15 Riser flexível

Abre-se em **Ferramentas → Nova análise de riser flexível…**. O riser de duto flexível ao longo do comprimento: o
perfil, o raio de curvatura de cada ponto e, por escolha, a perda anual de cada ponto. Cada riser é uma análise do
projeto e depende de UMA análise de erosão de **duto flexível** (a **base**), debaixo da qual aparece na árvore. Da
base vêm o menor diâmetro interno da carcaça D, o menor raio de curvatura em operação de projeto (MBR), o escoamento,
a areia, o fator da carcaça e a espessura da fita. Uma análise de erosão de outro componente não serve de base; sem
nenhuma de flexível, a janela diz como criar. A Figura 22 mostra a janela com o exemplo.

![Figura 22 — A janela do riser com o Riser flexível 1](../capturas/pt/janela_riser.png)

- **Origem do perfil**: **Pontos (tabela ou arquivo CSV)** ou **Catenária estática**.
  - **Pontos**: x e y horizontais, z para cima, em metros, do topo para o fundo, pelo menos 3, dois seguidos nunca
    iguais. O raio em cada ponto interno é o do círculo que passa por ele e pelos dois vizinhos; o primeiro e o
    último não têm raio; num trecho reto o raio é infinito (∞). **Importar CSV…**: Seção 20.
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
  **Isolamento**, **Capa externa** e **Camada externa de proteção**. Não entram na conta da erosão, e nenhuma
  espessura é suposta. A carcaça só pode ser a primeira. **Dados da camada…** diz como cada uma é feita: a tira, os fios, as fitas, os ângulos (Seção 28).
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
- **Modelo**: a caixa ao lado do título escolhe **Perfil** (Figura 23), **Seção transversal** (Figura 24), **Vista
  3D** (Figura 25) ou, com camadas, os dois desenhos da Seção 28. O perfil é a vista desenvolvida (a distância horizontal acumulada desde o topo × a altura z, na
  mesma escala), com o topo, o TDP (ou o fundo) e o menor raio marcados; na catenária, o fundo e as cotas h e X. Com o
  raio local, cada trecho na cor da perda do seu ponto de baixo. A seção desenha o furo D e as camadas em escala, com
  os nomes fora do círculo ligados à camada. Os textos e as linhas de cota arrastam-se como na rota; **Restaurar
  arranjo** volta ao automático. A Vista 3D mostra os pontos do perfil no espaço (x, y, z), em escala verdadeira, com
  o tubo no diâmetro externo das camadas (ou no D da base, sem camadas), as cores da perda como no perfil, o topo, o
  TDP e o menor raio; na catenária, a grade do fundo no plano do TDP. Girar, mover, aproximar, Ajustar à vista e
  Exportar… como na rota.

  ![Figura 23 — O perfil do Riser flexível 1](../figuras/pt/riser_perfil.svg)

  ![Figura 24 — A seção transversal do Riser flexível 1 (medidas de exemplo)](../figuras/pt/riser_secao.svg)

  ![Figura 25 — A vista 3D do Riser flexível 1](../capturas/pt/riser_3d.png)

- **Gráficos**: **Riser: raio de curvatura ao longo do riser** (Figura 26: R em escala logarítmica, a linha do MBR de
  projeto e o menor raio marcado) e **Riser: perda anual ao longo do riser** (Figura 27: com o MBR, uma perda só; com
  o raio local, a de cada ponto e o que governa marcado). Troque o gráfico e aperte Desenhar. Com o riser calculado
  selecionado, a sensibilidade, a vida e o F(α) também funcionam: usam o caso que governa — o da base com o MBR de
  projeto, ou o do ponto que governa com o raio local dele no lugar do MBR —, dito na primeira linha do texto abaixo
  do gráfico. A sensibilidade ao MBR mostra então a perda contra o raio de curvatura. Com o raio local, os outros
  pontos não entram nesses três gráficos.

  ![Figura 26 — O raio de curvatura ao longo do Riser flexível 1](../figuras/pt/grafico_riser_raio.svg)

  ![Figura 27 — A perda anual ao longo do Riser flexível 1](../figuras/pt/grafico_riser_perda.svg)

- **Resultados**: as saídas e os intermediários da conta que vale (a da base, ou a do ponto que governa) e, com o
  raio local, a perda anual de cada ponto. **Propriedades**: a base, a origem do perfil e os números dela, o raio da
  conta, as camadas, o resumo, o menor raio do perfil e as saídas.

## 16 Vazão de areia pela sonda

Abre-se em **Ferramentas → Nova análise de vazão de areia pela sonda…**. A partir da perda de espessura que uma sonda
intrusiva de erosão mediu, a análise deduz quanta areia passa na linha. Ela depende de UMA análise de erosão com o
componente **Sonda intrusiva de erosão** (a **base**), debaixo da qual aparece na árvore. Uma análise de outro
componente não serve; sem nenhuma de sonda, a janela diz como criar. O método está no
[manual técnico, 12.7](MANUAL_TECNICO.md#127-sonda-intrusiva). A Figura 28 mostra a janela com o exemplo.

![Figura 28 — A janela Vazão de areia pela sonda de erosão com o exemplo](../capturas/pt/janela_sonda_inversa.png)

- **Base**: a análise de erosão da sonda. Dela vêm o tubo, o escoamento, a partícula, o material e o ângulo da sonda. A
  carga de areia digitada na base não entra na conta: ela só se compara com a deduzida.
- **Perda de espessura medida**: a leitura da sonda, em mm/ano. Zero dá areia zero.
- **Calcular** mostra a areia deduzida em kg/s, g/s, ton/ano e ppmV (a concentração em volume, na vazão real da base).
  A areia deduzida é a que, na análise base, dá exatamente a perda medida.
- Com o escoamento abaixo de 5 m/s, um aviso diz que o resultado não deve ser usado: a distribuição da areia na seção do
  tubo fica incerta. Os avisos da conta com a areia deduzida também aparecem no Mensagens.
- A conta supõe a areia distribuída por igual na seção do tubo. A orientação do tubo e o trecho antes da sonda podem mudar
  isso: num tubo horizontal, por exemplo, a areia tende a ir para o fundo.
- Numa base com a caixa **F(α) = 1** marcada, um aviso: esse valor é conservador para a erosão, mas não aqui, porque a
  mesma perda medida se explica com menos areia. O aviso dá também a areia com o F(α) da curva; desmarque a caixa na
  análise base. Num aço, com a sonda a 90°, a areia sai 0.6 vez a da curva.
- **Modelo**: o desenho da sonda da base, com a nota que diz de qual análise ele é. **Resultados**: **Areia deduzida** (as
  quatro unidades, a areia digitada na base e a razão entre as duas) e **Conferência: a base com a areia deduzida** (a
  conta inteira da base com essa areia: a perda anual tem de ser a medida).
- **Gráficos**: **Sonda: areia deduzida contra a velocidade** (Figura 29): a areia que daria a mesma perda medida em
  outras velocidades, de 5 m/s ao dobro da velocidade da base (ou a 10 m/s, se a da base for menor que 5 m/s), com
  todas as vazões da base na mesma proporção; o ponto de operação marcado e a menor velocidade para usar a sonda
  tracejada. Cada ponto é a conta inteira, não uma lei aproximada. Um ponto fora de uma faixa fica na curva, e o texto
  abaixo do gráfico diz quantos são. Nas velocidades baixas, a causa mais comum é a concentração: a mesma perda medida pede
  ali muito mais areia.

  ![Figura 29 — A areia deduzida contra a velocidade, da Areia pela sonda 1](../figuras/pt/grafico_sonda_curva.svg)

- **No exemplo**: a sonda da Erosão 3 perde 0.01158637652902628 mm por tonelada de areia; a perda medida de
  0.01 mm/ano dá 0.8630826017908121 ton/ano (0.027368169767592977 g/s), 8.631 vezes a areia digitada na base
  (0.1 ton/ano).

## 17 Gestão de areia

Abre-se em **Ferramentas → Nova análise de gestão de areia…**. A análise diz quanta areia por ano a linha aceita, a
**menor** de duas: a que gasta a sobre-espessura de erosão só no fim da vida restante e a que a instalação consegue
tratar. Ela também dá a classe de serviço erosivo do escoamento e confere as respostas sobre o risco e as salvaguardas.
Ela depende de UMA análise de erosão (a **base**): use a do componente mais crítico da linha. A sonda não serve de base.
O método está no [manual técnico, 10.2](MANUAL_TECNICO.md#102-areia-aceitável-e-gestão-de-areia).

A janela tem duas abas. Em **Areia aceitável** (Figura 30):

- **Base**: dela vêm a perda por tonelada de areia do componente, a velocidade do escoamento e a areia produzida hoje.
- **Erosão aceitável**: a **Sobre-espessura de erosão** [mm] e a **Vida restante** [anos]. As duas são as de hoje: a
  sobre-espessura que ainda resta, sem a parte que a erosão já gastou, e a vida que ainda falta. Uma sobre-espessura menor
  que 0.5 mm num componente de tubulação de aço, ou de um material dúctil do usuário (que pode ser um aço), dá um aviso.
  Os outros avisos dependem do componente da base:
  - carcaça de duto flexível: a sobre-espessura maior que a erosão tolerável da carcaça, a espessura da fita vezes a
    fração tolerável da análise base, dá um aviso com as duas. Sem a espessura da fita na base não há o que conferir, e o
    aviso diz isso. O valor inicial da janela, 0.5 mm, é o de uma tubulação de aço: com a fração de 10 %, passa da
    tolerável em toda fita de menos de 5 mm;
  - galeria de choke: a sobre-espessura tem de vir do fabricante ou de um critério de integridade próprio;
  - face da solda: a erosão arredonda a solda e em geral não limita a linha; confira também o lado a jusante da solda e o
    componente mais crítico.
- **Capacidade de tratar a areia**: **Não informada** (só a erosão limita, e um aviso diz isso), **Volume por ano**
  [m³/ano] ou **Volume acumulado entre remoções** (o volume aceito antes de remover [m³] e o intervalo entre remoções
  [anos]). O volume é o da areia assentada no vaso, saturada de água; as densidades da areia saturada e da água
  convertem o volume em massa de areia seca. A capacidade é a que cabe a ESTA linha: num vaso que recebe outros poços ou
  linhas, informe só a parte dela. Com a capacidade do vaso inteiro, a areia aceitável de cada linha sairia alta demais.
- **Calcular** mostra a areia aceitável [ton/ano], o que limita (a erosão ou a capacidade), a areia da análise base e a
  razão entre as duas; acima de 1, um aviso diz que a areia passa da aceitável.

![Figura 30 — A aba Areia aceitável da janela Gestão de areia com o exemplo](../capturas/pt/janela_gestao_areia.png)

Em **Risco e salvaguardas** (Figura 31), o **Nível de risco** sem e com as salvaguardas (**Não avaliado**, **Baixo**,
**Médio**, **Alto**) e as **Salvaguardas em uso**, uma marca para cada uma:

![Figura 31 — A aba Risco e salvaguardas da janela Gestão de areia com o exemplo](../capturas/pt/janela_gestao_risco.png)

- O nível de risco é a SUA avaliação: ele depende das consequências de uma falha e dos critérios da operação, que o
  programa não conhece. O programa não calcula o risco.
- Os avisos conferem se as respostas combinam: o risco com as salvaguardas maior que sem elas; o risco que baixa sem
  nenhuma salvaguarda marcada; um risco médio ou alto (o que fazer); a classe de serviço mais severa sem a medição
  contínua da erosão; e a areia produzida sem a medição contínua dela, que é a premissa da areia aceitável.

As outras abas da janela principal:

- **Modelo**: o desenho do componente da base, com a nota que diz de qual análise ele é.
- **Resultados**: **Areia aceitável** (também a areia que cada limite aceita, a perda anual aceitável, a vida com a areia
  da base, a velocidade, a classe de serviço erosivo e o potencial de erosão da classe, em relação à classe 1),
  **Capacidade** (o volume por ano e a areia seca por volume assentado) e **Risco e salvaguardas**. O potencial é uma ordem
  de grandeza, na velocidade média da classe, e não entra na conta da areia. Na redução, a velocidade da classe é a de
  jusante, a maior das duas; numa galeria de choke, a do tubo, não a da galeria.
- **Gráficos**: **Areia aceitável contra a velocidade** (Figura 32): a areia que a erosão aceita, de um quarto ao dobro
  da velocidade da base, com todas as vazões na mesma proporção; a que a capacidade aceita, uma reta; os limites das
  classes de serviço; e a areia da base no ponto de operação. A escala da areia é logarítmica. Um ponto fora de uma faixa (a
  de aplicação do modelo, com a areia aceitável do ponto, ou a das velocidades do ensaio do material) fica na curva, e o
  texto abaixo do gráfico diz quantos são.

  ![Figura 32 — A areia aceitável contra a velocidade, da Gestão de areia 1](../figuras/pt/grafico_gestao_curva.svg)

- **No exemplo**: os números, com todos os algarismos, estão na Tabela 5. A erosão aceitaria mais que a capacidade: quem
  limita é a capacidade de tratar a areia, e a areia da base usa 1.6 % da aceitável. Nenhum aviso aparece: a areia
  produzida tem a medição contínua marcada, e o risco com as salvaguardas é baixo.

Tabela 5 — A Gestão de areia 1 (o valor exato)

| Grandeza | Valor |
|---|---|
| perda anual aceitável: 3 mm em 25 anos | 0.12 mm/ano |
| areia aceita pela erosão | 8.33566771939566 ton/ano |
| volume de areia assentada: 2 m³ a cada 0.5 ano | 4.0 m³/ano |
| areia seca por volume assentado | 1606.060606060606 kg/m³ |
| areia aceita pela capacidade | 6.424242424242424 ton/ano |
| areia aceitável | 6.424242424242424 ton/ano |
| areia da base / aceitável | 0.015566037735849058 |
| vida com a areia da base | 2083.916929848915 anos |

## 18 Ensaio de material

Abre-se em **Ferramentas → Nova análise de ensaio de material (K e n)…**. A análise ajusta a constante de erosão K e o
expoente de velocidade n de um material a partir de um ensaio de erosão dele em várias velocidades de impacto. Ela não
depende de outra análise. O método está no
[manual técnico, Seção 14](MANUAL_TECNICO.md#14-parâmetros-de-erosão-por-ensaio). A Figura 33 mostra a janela com o
exemplo.

![Figura 33 — A janela Ensaio de material com o exemplo](../capturas/pt/janela_ensaio_material.png)

- **Pontos do ensaio**: uma linha por velocidade, com a velocidade de impacto **U_p** [m/s] e a perda **E** [kg/kg], a
  massa que o material perdeu dividida pela massa de areia que o atingiu (1 mg/g = 0.001 kg/kg), medida no ângulo em
  que F(α) = 1. Os números só com ponto decimal, sem separador de milhar. **Adicionar velocidade**, **Inserir
  velocidade** (acima da selecionada) e **Remover velocidade**. A ordem das linhas não muda a conta: o programa as põe
  em ordem crescente. São precisas pelo menos duas velocidades distintas; com menos de três, um aviso.
- **O ângulo do ensaio**: num material frágil, F(α) = 1 a 90°; num dúctil, perto de 35°. Num dúctil ensaiado a 90°, o n
  sai certo, mas o K sai 40 % mais baixo que o certo, porque ali F(α) = 0.6: um K assim daria erosão de menos. O programa
  não conhece o ângulo do ensaio; a análise de erosão que usa o K o lembra num aviso, com todo material dúctil.
- **Comparação**: um material da biblioteca do programa, só para comparar.
- **Calcular** mostra o n e o K ajustados e os da biblioteca. O ajuste **não muda** a biblioteca de materiais. Só as
  análises de erosão ligadas a este ensaio usam o K e o n dele.
- Os avisos: menos de três velocidades; um n zero ou negativo (a perda não cresce com a velocidade); e uma perda acima
  de 1 kg/kg (a unidade dos dados é provavelmente outra).
- **Resultados**: **Ajuste**, **Perda ajustada K·U_p^n**, **Perda medida / ajustada** (a dispersão do ensaio em volta da
  curva), **Perda medida / material da biblioteca** e **Expoente entre velocidades vizinhas** (a média deles é o n).
  **Modelo**: esta análise não tem desenho, e a aba diz isso.
- **Gráficos**: **Ensaio: perda contra a velocidade de impacto** (Figura 34), em escala log-log: os pontos do ensaio, a
  curva ajustada e a do material da biblioteca, entre a menor e a maior velocidade do ensaio.

  ![Figura 34 — A perda contra a velocidade de impacto, do Ensaio de material 1](../figuras/pt/grafico_ensaio_curva.svg)

- **O K e o n numa análise de erosão**: na janela de erosão (Seção 10), escolha o **Material do usuário** e, em **K e n do
  material**, **de uma análise de ensaio do projeto**; em **Análise de ensaio** fica a lista das do projeto (Figura 35). A
  densidade e a curva F(α) são digitadas ali. A análise de erosão passa a depender do ensaio e aparece debaixo dele na
  árvore: guardar com **OK** outros pontos no ensaio a deixa **Desatualizada**; o **Calcular** da janela do ensaio, ou o
  **Recalcular**, a refaz com o K e o n novos. O Propriedades dela mostra o nome do ensaio e, com a conta feita, os dois
  números que entraram nela. A rota, o riser, a vazão de areia pela sonda e a gestão de areia usam o material da base.
  Enquanto uma análise de erosão usa o ensaio, ele não se apaga.
- **Os avisos na análise de erosão**: os do próprio ensaio; e a velocidade de impacto da conta fora das velocidades
  ensaiadas, porque ali a perda é uma extrapolação do ajuste (cada componente da rota é conferido com a velocidade dele).

  ![Figura 35 — A janela Cálculo de erosão com o material do usuário e o K e o n do Ensaio de material 1](../capturas/pt/janela_erosao_material.png)

- **No exemplo**: n = 2.4747127470988723 e K = 1.8601132440706026e-09 (m/s)^−n; os três pontos estão na Tabela 6. O
  expoente entre 20 e 50 m/s é 2.440157518479031 e, entre 50 e 200 m/s, 2.5092679757187137: a média dos dois é o n. A curva
  da Erosão 1 com o material da Figura 35 (densidade de 7750 kg/m³, um número de exemplo, e a curva dúctil) dá
  E_L,m = 0.009598290681588703 mm/ton, com dois avisos: o do ângulo do K e o da velocidade, porque os 15 m/s da conta
  estão abaixo dos 20 m/s do ensaio.

Tabela 6 — Os pontos do Ensaio de material 1 (o valor exato)

| U_p [m/s] | E medida [kg/kg] | E ajustada [kg/kg] | medida / ajustada |
|---|---|---|---|
| 20 | 3.1e-06 | 3.0847139649679174e-06 | 1.004955414085611 |
| 50 | 2.9e-05 | 2.9785309116141284e-05 | 0.9736343472857998 |
| 200 | 0.00094 | 0.0009202962379367803 | 1.0214102386285895 |

## 19 Diagnóstico de falha de choke

Abre-se em **Ferramentas → Nova análise de diagnóstico de falha de choke…**. Você marca o que observou no choke, e a
análise lista as causas que explicam pelo menos um dos sintomas marcados, com as origens típicas de cada uma. Ela não
depende de outra análise. O método está no
[manual técnico, 13.2](MANUAL_TECNICO.md#132-diagnóstico-de-falha). A Figura 36 mostra a janela com o exemplo.

![Figura 36 — A janela Diagnóstico de falha de choke com o exemplo](../capturas/pt/janela_choke_diagnostico.png)

- **O que foi observado**: seis sintomas — o choke não chega a abrir por completo; não chega a fechar; passa vazão com o
  choke fechado; a vazão é menor, ou maior, que a calculada para a queda de pressão; há vazamento para fora. Marque pelo
  menos um. Vazão menor e maior marcadas juntas dão um aviso: são sintomas opostos.
- **Calcular** lista as causas, a que explica mais sintomas primeiro. «Só como possível» quer dizer que a tabela de
  orientação dá aquele sintoma como possível, não como certo, para aquela causa. É uma leitura de uma tabela de
  orientação, **não uma probabilidade**: confirme a causa com a inspeção do choke.
- **Resultados**: **Causas** e, para cada causa, o que ela **Explica**, o que **Não explica**, o que ainda se pode
  conferir (**Confira também**: os sintomas dela que você não marcou) e as **Origens típicas**. Quando nenhuma causa
  explica sozinha todos os sintomas, um aviso diz que pode haver mais de uma falha.
- **Modelo** e **Gráficos**: esta análise não tem desenho nem gráfico próprio, e as abas dizem isso.
- **No exemplo**, com vazão com o choke fechado e vazão maior que a calculada: o colapso da gaiola ou do bocal, a erosão da
  ponta do obturador ou da sede e a fratura frágil explicam os dois sintomas; a erosão dos furos da gaiola também, um
  deles só como possível; o dano na vedação de equilíbrio ou nas superfícies de vedação móveis explica um. O que separa as quatro primeiras é o que ainda se pode conferir:
  com vazamento para fora, a erosão da sede; se o choke também não abre ou não fecha, o colapso ou a fratura.

## 20 Arquivos CSV

Três lugares leem CSV; nos três, o separador é `;`, tabulação ou `,`, o ponto é o decimal, sem separador de milhar, e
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
- **Passo da carcaça** (**Importar o passo da carcaça**, na aba **Carcaça** da preparação do CFD, Seção 29): o cabeçalho `s, pitch` em qualquer ordem.
  O `s` é a distância do começo do alvo, em metros, positiva no sentido do escoamento, e tem de crescer de uma linha à outra; o `pitch` é o passo ali, em milímetros.

## 21 Exportação de desenhos, gráficos e mensagens

- **Desenho 2D** (aba Modelo, **Exportar…**): PNG (2400 px no lado maior), SVG ou PDF (A4 paisagem). Os textos e as
  setas das cotas saem no tamanho que têm na tela, em proporção ao desenho, e nenhum texto fica cortado na borda; no
  SVG os textos continuam texto (editáveis num editor de SVG), e as linhas têm a espessura da tela em qualquer leitor
  de SVG, no Word também.
- **Vista 3D** (aba Modelo, **Exportar…** com a Vista 3D escolhida): PNG, a imagem da vista como está, com os eixos do canto.
- **Gráfico** (a barra do gráfico, o ícone de gravar): PNG, SVG ou PDF.
- **Mensagens** (**Exportar…** do painel): um arquivo de texto com as linhas mostradas (o filtro Mostrar vale), com
  os valores exatos.

## 22 Preparação do CFD

Abre-se em **Ferramentas → Nova análise de preparação de CFD…**. Ela escolhe o ponto da linha em que a erosão é maior (o
**ponto quente**) e corta a geometria em volta dele, com o tubo reto que uma simulação precisa antes e depois. É o primeiro
passo de uma conta de erosão em detalhe, por dinâmica dos fluidos computacional (CFD). O segundo é a malha (Seção 23), o
terceiro, o escoamento (Seção 24), e o quarto, a areia e a erosão (Seção 25), nas outras abas da mesma janela. Um quinto, que quase sempre se dispensa, faz a
parede recuar com a erosão (Seção 27). Cada preparação é uma
análise do projeto e depende de UMA análise, a base; ela aparece na árvore debaixo dela. O método está no [manual técnico, Seção 23](MANUAL_TECNICO_2.md#23-preparação-do-cfd). A Figura 37 mostra a janela com
o exemplo, e a Figura 38, a segunda aba dela.

![Figura 37 — A janela Preparação de CFD com o exemplo, aba Ponto quente](../capturas/pt/janela_cfd.png)

![Figura 38 — A aba Comprimentos da janela Preparação de CFD](../capturas/pt/janela_cfd_comprimentos.png)

- **Análise base**: uma rota, um riser ou a análise de erosão de um componente. Dela vêm os pontos quentes, a geometria, o escoamento e a areia. **Calcular** calcula antes
  a base, se ela não estiver calculada.
- **Ponto quente**: a lista vai da maior perda anual para a menor (sem carga de areia, da maior perda relativa para a menor).
  Numa rota entram todos os componentes e todos os tubos retos; num riser, os pontos do perfil. Num riser calculado com o MBR
  de projeto a perda é a mesma na linha inteira, e a ordem é a do raio de curvatura do perfil, do menor para o maior. **O
  primeiro da lista (automático)** acompanha a base: se outro ponto passar a ser o pior, é ele o alvo. Um ponto escolhido
  fica escolhido; se a base não o tiver mais, a conta é recusada, e nenhum outro toma o lugar dele. A janela mostra os 200
  primeiros; a aba Resultados tem todos.
- **Deflexão da curva** (só com a análise de uma curva ou de um flexível sozinho, que não a tem): o ângulo que a peça vira, de
  90° no início. **Sentido do escoamento** (só com um riser): subindo ou descendo.
- **Perna cega do tê, além do ramal** (só quando a base tem um tê cego): o comprimento dela contado da boca do ramal até o
  fundo, em diâmetros. A análise de erosão não tem essa medida, e o 1 D do início é só um ponto de partida: use a do tê de
  verdade. Ela vale para todos os tês da base.
- **Altura do cordão da solda** e **Ângulo do cordão da solda** (só quando a base tem uma solda): o cordão dá a volta no tubo por
  dentro, sobe da parede com esse ângulo e tem essa altura no meio; o perfil é um arco de círculo. Sem a marca «informado», as
  medidas são as da análise de erosão. A conta da face da solda só usa o ângulo, e a do lado a jusante, só a altura: confira a
  outra. Com altura zero, a parede é a do tubo.
- **A montante do alvo**: o comprimento de tubo antes do alvo. Sem a marca «informado», é o maior de dois: a **Distância de
  reciclagem** (a entrada da simulação copia o escoamento de um plano a essa distância dela, até ele não mudar mais, e assim
  o tubo a montante pode ser curto) com 2 diâmetros de folga, porque um componente logo depois desse plano já mexeria no que ela
  copia; e a distância que a areia, solta parada, precisa para alcançar o escoamento. As
  **Constantes de tempo, N** dizem o que é alcançar: a diferença de velocidade cai a e^(−N) da inicial; com N = 5, a menos de
  1 %.
- **A jusante do alvo**: sem a marca «informado», 10 diâmetros. É um ponto de partida: depois da simulação, é preciso
  conferir que não há refluxo na saída.
- **Região do alvo**: só vale para um tubo reto e para um ponto de riser, que não têm comprimento próprio. Nos outros, o alvo é
  o componente inteiro: o arco da curva, a boca do tê, o cone da redução; na solda, o cordão e 1 diâmetro de tubo depois dele;
  na sonda, a haste; no choke, o corpo inteiro.
- Um comprimento informado menor que o mínimo é usado como você o deu, com aviso. Todos eles são em diâmetros internos D da
  base.
- **O corte** nunca passa no meio de um componente, deixa a distância de reciclagem e a folga livres na entrada, sem componente, e o
  comprimento a jusante inteiro depois do último componente; quando precisa, ele fica mais comprido, e um aviso diz quanto.
  Onde a linha acaba antes, o programa acrescenta tubo reto, com aviso. Um componente deixado de fora perto demais da entrada
  também dá aviso, com o comprimento a montante que o traz para dentro.
- **O que é recusado**: uma rota em que os componentes de dois nós não cabem no trecho entre eles (o desenho da rota a mostra
  com um canto; a simulação não pode ser de outra geometria), um raio de curvatura que não passa de metade do diâmetro, uma
  redução a 90°, um cordão de solda que fecha o tubo e um perfil de riser que volta sobre si mesmo. A mensagem diz o nó ou o
  ponto.
- **Modelo**: na caixa ao lado do título, **Pontos quentes** (Figura 39), **Geometria cortada** (Figura 40) e **Vista 3D**
  (Figura 41); os outros desenhos da caixa são os da malha (Seção 23), os do escoamento (Seção 24) e os da erosão (Seção 25). Nos pontos quentes, a base aparece com cada ponto numerado na ordem da lista, na cor da perda anual, o alvo em
  vermelho e, numa faixa larga, o pedaço cortado; **um clique num número faz dele o alvo** e calcula a análise de novo. Onde
  os números não cabem, só parte dos pontos tem um. A geometria cortada está em escala, com os comprimentos ao longo da linha
  de centro; o traço azul tracejado que atravessa o tubo é o plano de onde a entrada copia o escoamento (no exemplo, 0.2 m
  antes do alvo). Quando a linha não cabe num plano, ela sai em projeção isométrica, sem as paredes. Os números e as
  cotas se arrastam, como nos outros desenhos (Seção 14), e cada alvo guarda o arranjo dele. Com a análise de um componente
  sozinho não há o desenho dos pontos quentes.

  ![Figura 39 — Os pontos quentes da Rota 1 e o pedaço cortado](../figuras/pt/cfd_registro.svg)

  ![Figura 40 — A geometria cortada em volta da redução do nó 6](../figuras/pt/cfd_corte.svg)

  ![Figura 41 — A vista 3D da geometria cortada](../capturas/pt/cfd_3d.png)

- **Diâmetro da haste da sonda**, **Distância da parede ao meio da ponta** e **Lado por onde a haste entra** (só quando a base tem uma sonda):
  a análise de erosão não tem as medidas da haste. Sem o diâmetro, a sonda é só uma marca no desenho, e o corte que a tem fica sem malha.
  Um parágrafo no fim desta seção explica as três.
- **Resultados**: **Alvo e geometria cortada**, **Pontos quentes, na ordem** (todos), **Comprimentos** (cada termo, o que
  decidiu e, só para comparar, o comprimento de entrada de um tubo sem reciclagem), **Peças da geometria cortada**,
  **Conferência** (o lugar esperado do impacto, os números de Reynolds e os tempos do grão), **Malha prevista** e **Malha no
  disco** (Seção 23), **Fluido da simulação** e **Escoamento no disco** (Seção 24), e **Erosão por impacto**, um **ponto** de cada vez, e os
  dois estudos (Seção 25). **Gráficos**: os três do escoamento (Seção 24) e os três da erosão (Seção 25).
- **No exemplo**, com tudo automático sobre a Rota 1: o alvo é a redução do nó 6. A areia alcança o escoamento em 0.307 m
  (0.3070257243130068), menos que os 5 D da reciclagem com os 2 D de folga: o trecho a montante fica em 0.7 m. O alvo é o cone de 0.043 m
  (0.04330127018922192), o trecho a jusante tem 1 m, e o total é 1.743 m (1.7433012701892248). Dois avisos do corte: a rota acaba na
  redução, e o tubo de 1 m depois dela foi acrescentado; e a sonda do nó 5 ficou de fora, 4.3 m antes da entrada, mais perto
  que os 4.721 m do comprimento de entrada: com 57 D a montante, ela entra no corte.

**Uma sonda no corte.** A sonda da conta é uma haste: um cilindro reto que atravessa a parede do tubo, com a ponta cortada por um plano. A face da
ponta olha contra o escoamento e faz com ele o ângulo da análise de erosão (Figura 42). A vista 3D abre no lugar da haste, que na linha inteira não se vê; a roda do mouse afasta.

![Figura 42 — A vista 3D da haste da Preparação de CFD 3](../capturas/pt/cfd_sonda_3d.png)

- **Diâmetro da haste**: o do fabricante. Sem a marca «informado», a sonda não tem forma, e o corte fica sem malha.
- **Distância da parede ao meio da ponta**: até onde a haste entra, em diâmetros do tubo. O 0.5 do início põe a ponta no eixo.
- **Lado por onde a haste entra**: um ângulo em volta do tubo, contado a partir de cima no sentido horário de quem olha para onde o fluido vai; num
  tubo vertical, a partir do leste. Num corte com um tê, a haste só entra no plano do tê ou a 90° dele.
- Um corte tem no máximo uma sonda, num trecho reto. Se couberem duas, a tela diz em que nós estão, e um comprimento menor deixa uma de fora.

**Um choke.** Com a análise de erosão de uma galeria de choke como base, aparece a aba **Choke** (Figura 43). A análise de erosão tem o diâmetro da linha de
entrada, o raio da gaiola por fora, a folga até o corpo e a altura da galeria. As outras medidas são do fabricante, o programa não sugere nenhuma, e a
que falta aparece com um traço.

![Figura 43 — A aba Choke com a Preparação de CFD 4](../capturas/pt/janela_cfd_choke.png)

- **Corpo e saída**: a altura da galeria (sem a marca «informado», a da análise de erosão), o comprimento do furo da gaiola abaixo do piso da galeria, o diâmetro da linha de
  saída (sem a marca, o do furo) e o meio ângulo do cone entre os dois, quando são diferentes.
- **Gaiola e janelas**: o diâmetro interno da gaiola e as janelas, que são furos redondos e iguais, em fileiras uma em cima da outra. O **ângulo entre a
  entrada e o centro de uma janela** diz se o jato da linha de entrada bate numa janela, com zero, ou na parede entre duas.
- **Obturador**: um cilindro que corre justo dentro da gaiola e tapa as janelas de cima para baixo. A **abertura** vai da borda de baixo da primeira fileira
  até a borda dele: com zero, o choke está fechado, e com um pouco mais que o diâmetro de uma janela, a primeira fileira está toda aberta.
- Outras formas de guarnição (janelas que não são redondas, discos empilhados, agulha e sede) não cabem nesta conta.
- O alvo é o corpo inteiro. A linha de saída fica no eixo da gaiola, a 90° da de entrada (Figura 44).
- **O programa recusa**, e diz a medida que serve: janelas encostadas umas nas outras, no piso ou no teto; uma galeria mais baixa que a linha de entrada; um
  furo curto demais; e uma abertura em que a borda do obturador para quase na borda de uma janela, porque a fresta não cabe na malha.

![Figura 44 — O corte da Preparação de CFD 4, em 3D](../capturas/pt/cfd_choke_3d.png)

**Um duto flexível.** Com um flexível ou um riser como base, aparece a aba **Carcaça**, que põe as tiras da carcaça na malha (Seção 29). Sem isso, a parede é a de um furo liso.

## 23 Malha do CFD

A malha divide a geometria cortada (Seção 22) em células, em que a simulação calcula o escoamento (Seção 24). Ela é da mesma
análise: as entradas estão na aba **Malha** da janela **Preparação de CFD** (Figura 45), e a geração, na aba **Gerar**
(Figura 48). O programa calcula a malha inteira — o lugar de cada ponto, os números e os desenhos — sem nenhum outro programa.
Para gerá-la no disco, ele usa o solver instalado no computador, sem terminal. O método está no
[manual técnico, Seção 24](MANUAL_TECNICO_2.md#24-malha-do-cfd).

![Figura 45 — A aba Malha da janela Preparação de CFD com o exemplo](../capturas/pt/janela_cfd_malha.png)

- **y⁺ da primeira célula**: a distância do centro da primeira célula à parede, na escala do atrito, da qual sai a altura
  dela. O valor inicial, 50, fica na região em que a lei de parede vale (de 30 para cima); a tela avisa quando ele sai dela.
  É uma estimativa, com o atrito de um tubo liso e longo no diâmetro mais largo do corte, onde o fluido corre mais devagar; no mais
  estreito o y⁺ é maior, e a tela mostra os dois. O y⁺ de verdade só sai da simulação. Com a marca «informado», **Altura da primeira célula** entra no lugar dele, e o y⁺ sai dela.
- **Razão de crescimento**: a maior razão entre duas células vizinhas, para dentro do tubo e ao longo dele. Junto de um
  canto da parede, da boca de um tê e do começo de uma curva a razão no próprio lugar fica maior
  ([manual técnico, 24.6](MANUAL_TECNICO_2.md#246-conferência-da-malha)).
- **Número de camadas**: quantas camadas de células acompanham a parede. Sem a marca «informado», elas vão até a célula
  chegar ao tamanho das do meio do tubo.
- **Faces na parede do alvo**: o lado das células na parede do alvo, em volta e ao longo do tubo. Com o valor inicial, 0.033 D,
  cabem três no disco de 0.1 D em que a erosão do ponto quente se mede. O número de faces em volta é um só na malha toda.
  **Malha fina além do alvo** estende esse tamanho para os dois lados. Junto das duas bocas de uma redução, o programa encurta as células ao
  longo do tubo até a altura da primeira: é na quina que a areia pode gastar mais.
- **Ao longo das outras curvas, tês e reduções** e **Ao longo do tubo reto e do riser**: o comprimento das células fora do alvo.
  O programa passa de um tamanho ao outro sem salto e encurta as células que ficariam mais de 950 vezes mais compridas que a
  altura da primeira, com aviso: o verificador do solver reprovaria a malha.
- **Os valores iniciais são um ponto de partida.** Uma simulação só vale depois de comparada com a de outra malha, mais fina.
- **O aviso do grão**: quando a primeira célula e o grão de areia são da mesma ordem de grandeza (a razão entre os dois é menor
  que 10), o resultado pode não ser físico. O aviso diz com que y⁺ a célula sai dessa faixa. Compare malhas com alturas
  diferentes.
- **Calcular** mostra o que a malha vai ter: as células, a primeira altura, as camadas, as faces, e a memória estimada para
  gerá-la e para simular o escoamento. O programa não limita o tamanho da malha pelo computador: confira a memória antes de
  gerar.
- **O que não tem malha**: um corte com uma sonda sem o diâmetro da haste, ou com duas; um choke a que falta uma medida; um tê em que a direção muda menos de
  45° ou mais de 135°; um tê sem espaço para a malha dele; e dois tês do mesmo corte com os ramais a um ângulo que não é
  múltiplo de 90° um do outro. A tela diz o motivo, e o corte e os comprimentos continuam valendo.
- **Em volta de uma haste**, a malha abre para ela, com camadas junto da haste como as da parede do tubo (Figura 46). Ela serve para uma haste de
  0.02 a 0.3 do diâmetro do tubo, conforme o ângulo da ponta e até onde ela entra: a tela diz os limites do seu caso.
- **No choke**, a malha acompanha a galeria, cada janela, o obturador e o furo (Figura 47). Uma galeria estreita, com menos de 0.2 do diâmetro da linha de
  entrada entre a gaiola e o corpo, pode dar células tortas demais, e o verificador as recusa. O que resolve é mudar o tamanho das células do alvo; se não
  resolver, essa galeria não tem malha neste programa.

![Figura 46 — A malha da Preparação de CFD 3, cortada pelo eixo](../figuras/pt/cfd_sonda_malha_corte.svg)

![Figura 47 — A malha da Preparação de CFD 4, no plano das janelas](../figuras/pt/cfd_choke_malha_secao.svg)

**Os desenhos** da malha estão na aba Modelo, na caixa ao lado do título. Eles saem dos mesmos pontos que vão ao solver e aparecem
antes de a malha ser gerada: **Malha: corte pelo eixo** (Figura 49), **Malha: seção** (Figura 50) e **Malha: parede em 3D**
(Figura 51). A parede do alvo está em vermelho no corte e em amarelo na vista 3D; as setas azuis do corte dão o
sentido do escoamento. Aproxime com a roda do mouse para ver as camadas junto à parede. A Figura 52 e a Figura 53 mostram a malha de um tê: a da mesma análise, com o tê do nó 3 como alvo.

![Figura 48 — A aba Gerar com a malha do exemplo pronta](../capturas/pt/janela_cfd_gerar.png)

![Figura 49 — A malha do exemplo, cortada pelo eixo](../figuras/pt/cfd_malha_corte.svg)

![Figura 50 — A seção da malha do exemplo no meio do alvo](../figuras/pt/cfd_malha_secao.svg)

![Figura 51 — A malha do exemplo na parede, em 3D](../capturas/pt/cfd_malha_3d.png)

![Figura 52 — A malha do tê do nó 3, cortada pelo eixo](../figuras/pt/cfd_te_malha_corte.svg)

![Figura 53 — A malha do tê do nó 3 na parede, em 3D](../capturas/pt/cfd_te_malha_3d.png)

**Gerar malha** (na aba **Gerar**) calcula a análise, se preciso, e gera a malha em segundo plano, em cinco passos: escrever os
arquivos do caso, gerar os blocos, pôr os pontos no lugar, verificar e guardar.

- A janela pode ser fechada enquanto isso: o passo aparece também na barra de estado, com o botão **Parar**, e o resultado, no
  painel Mensagens. Só um trabalho roda de cada vez.
- A malha só é aceita se o verificador do solver a aprova e se as células, os pontos, as paredes e o volume são os que o programa
  previu. A malha anterior só sai quando a nova está pronta e verificada: uma falha, ou **Parar**, não mexe nela.
- **Onde ela fica**: ao lado do arquivo do projeto, numa pasta com o nome dele e o final `_cfd`, com uma pasta por análise; ou
  debaixo de outra pasta, escolhida no ambiente de CFD. Por isso o projeto precisa estar salvo: se não estiver, o programa
  pergunta antes onde salvá-lo. Leve a pasta junto com o arquivo do projeto. **Abrir pasta** mostra-a.
- **Malha no disco**, na aba, no painel Propriedades e nos Resultados, diz em que pé ela está: ainda não foi gerada; pronta, com as
  entradas de agora; gerada com outras entradas (gere de novo); incompleta; ou a pasta não existe mais.
- O programa não apaga a malha de uma análise apagada do projeto: o Mensagens diz onde ela está. Uma pasta com arquivos que não
  são do programa também não é apagada nem escrita por cima.

**Ferramentas → Ambiente de CFD…** (Figura 54) vale para todos os projetos deste computador:

![Figura 54 — A janela Ambiente de CFD depois do teste](../capturas/pt/janela_cfd_ambiente.png)

- **Solver**: o OpenFOAM, na distribuição de www.openfoam.com. O programa usa o que o instalador do Windows trouxe (Seção 4.1) ou, sem ele, a instalação
  mais nova que acha no computador; **Escolher a pasta do solver…** aponta outra. No Windows, ele precisa também do MS-MPI,
  da Microsoft. O programa foi provado com a v2606, e avisa quando a versão é outra.
- **Testar o solver** gera uma malha pequena e simula o escoamento nela, numa pasta temporária, com os mesmos passos de uma análise de
  verdade. Faça-o uma vez depois de instalar ou trocar o solver.
- **Pasta dos casos**: sem a marca, a pasta de cada projeto fica ao lado do arquivo dele. Com ela, todas ficam debaixo da pasta
  escolhida. As simulações ocupam muito espaço: escolha um disco com folga.

OpenFOAM® é marca registrada da OpenCFD Ltd. O Erosion Rate não é aprovado nem endossado por ela, nem pela Keysight Technologies,
que publica o OpenFOAM em www.openfoam.com.

**No exemplo**, na análise **Preparação de CFD 1**, com tudo automático: a malha tem 734976 células, 96 faces em volta do tubo e 264 células ao longo dele. A primeira
célula tem 0.184 mm (0.18399599798557578), para um y⁺ de 50 no tubo de 0.1 m. No de 0.05 m, com a mesma célula, o y⁺ é de 189.308
(189.30758398327885). As 8 camadas somam 3.036 mm (3.0357655736246434). Um aviso: a primeira célula e o grão, de 0.25 mm, são da mesma ordem de grandeza; a razão
entre os dois é 0.736 (0.7359839919423031).

## 24 Escoamento do CFD

A simulação calcula o escoamento na malha da Seção 23: a velocidade, a pressão e a tensão que o fluido faz na parede. Ela é da
mesma análise: as entradas estão na aba **Escoamento** da janela **Preparação de CFD** (Figura 55), e a simulação, na aba
**Simular** (Figura 56). O solver roda sozinho, sem terminal, e o programa mostra o andamento enquanto ele trabalha. A areia entra depois,
no escoamento pronto (Seção 25). O método está no
[manual técnico, Seção 25](MANUAL_TECNICO_2.md#25-escoamento-do-cfd).

![Figura 55 — A aba Escoamento da janela Preparação de CFD com o exemplo](../capturas/pt/janela_cfd_escoamento.png)

- **O fluido** é um só, a mistura da análise de base, com a densidade, a viscosidade e a velocidade dela. Com gás e líquido
  juntos, gotas, filmes e golfadas não estão na simulação. **A densidade** pode ser constante ou mudar com a pressão e a temperatura (ver
  «Um gás que se expande», no fim desta seção).
- **Modelo de turbulência**: no automático, o número de Reynolds decide entre o escoamento laminar e o turbulento, com o modelo k-ω SST.
- **Rugosidade da parede**: o tamanho do grão de areia equivalente, o das tabelas de rugosidade dos tubos comerciais. O atrito segue a fórmula
  de Colebrook. Zero é a parede lisa.
- **Pressão absoluta**: com a densidade constante ela não muda o escoamento. Serve para avisar quando a densidade do gás mudaria demais.
  Sem a marca «informado», vale a da análise de base, quando ela tem uma; sem nenhuma, um aviso pede a pressão.
  Dada ou mudada depois de simular, ela não pede outra simulação: a conferência da densidade refaz-se com ela.
- **Quando a simulação acaba**: o programa olha a cada 50 iterações, contadas de onde ela parte. Ela converge quando o **Resíduo de cada equação** está abaixo do
  limite e, na **Janela dos monitores**, a queda de pressão, a tensão média na parede do alvo e a vazão na saída variam menos que a
  **Variação dos monitores**. Ela para também no **Máximo de iterações**, e então diz que não convergiu.
- **Relaxação**: a parte da mudança que cada iteração aceita na pressão, na velocidade e na turbulência. Se a simulação diverge, ou se os
  resíduos sobem e descem sem cair, diminua a da pressão e a da velocidade: ela fica mais lenta e mais estável.
- **Refluxo na saída**: se o fluido volta pela saída, ela está perto demais do alvo. O programa alonga o tubo a jusante pelo valor de
  **Alongar a saída em**, gera a malha de novo e continua do escoamento que já calculou, até o número pedido de vezes. O comprimento
  novo passa a ser o da análise, e o painel Mensagens diz. Com zero vezes, ele só avisa.

**Simular** calcula a análise, gera a malha se ela não estiver pronta e resolve o escoamento, em segundo plano.

![Figura 56 — A aba Simular com o escoamento do exemplo convergido](../capturas/pt/janela_cfd_simular.png)

- **Processos em paralelo**: sem a marca «informado», o programa usa os núcleos físicos deste computador, até o máximo em que a malha se
  divide. Mais processos nem sempre andam mais depressa: **Medir o melhor número** roda as primeiras iterações com quatro números deles, numa
  cópia da malha, e escolhe o menor dos mais rápidos. Feche antes os outros programas pesados: o que eles tomam do processador falseia a
  medida. A escolha é deste computador, e não do projeto.
- **O andamento**: a tabela dá cada critério, com o valor de agora e o limite, e a barra dá a iteração, o tempo de cada uma e quanto
  falta, no máximo. A janela pode ser fechada: o andamento fica na barra de estado, e a aba Gráficos mostra as curvas crescendo.
- **Parar** faz o solver gravar a iteração em que está e acabar. **Continuar** parte dali, também com outro número de processos, outro
  critério ou outro máximo de iterações. Se o programa ou o computador caírem no meio, ou se o disco falhar, **Continuar** parte da
  última gravação inteira. Uma simulação que diverge não se aproveita: o programa volta ao que havia antes dela.
- **Recomeçar do zero** apaga o escoamento que está no disco e parte do começo, depois de perguntar. Para guardar os dois, duplique a
  análise antes.
- Continuar ou recomeçar muda o escoamento, e uma erosão já calculada nele (Seção 25) deixa de valer: o programa pergunta antes de apagá-la.
- **Escoamento desta análise** diz em que pé ele está: ainda não foi simulado; convergiu; não convergiu, porque chegou ao máximo ou foi
  parado; interrompido; ou simulado com outras entradas (simule de novo). Mudar uma entrada que muda a malha ou o fluido deixa o
  resultado antigo fora da tela; mudar a relaxação ou os critérios, não.
- Só um trabalho roda de cada vez: a malha, a medida ou a simulação de uma análise.

**O resultado** aparece quando a simulação acaba.

- **Resultados**: as seções **Fluido da simulação** e **Escoamento no disco**. Esta tem a queda de pressão, a maior velocidade, a
  tensão e o y⁺ calculados na parede do alvo, o fator de atrito no trecho de entrada contra o de um tubo longo, a mudança de densidade
  que a pressão causaria e a vazão que volta pela saída. O painel Propriedades traz os principais.
- **Os avisos** do resultado vêm com ele: o escoamento que não assentou até o máximo de iterações, o atrito longe do de um tubo longo, o
  y⁺ fora da região em que a lei de parede vale, a densidade que mudaria demais, o refluxo e um lugar em que o fluido ganha energia sem
  uma bomba (Tabela A.1).
- **Modelo**: seis desenhos a mais na caixa. No corte pelo eixo, **Escoamento: velocidade no corte** (Figura 57) e **Escoamento:
  pressão no corte** (Figura 58); **Escoamento: velocidade na seção** (Figura 59), no meio do alvo; e, em 3D, **tensão na parede**
  (Figura 60), **pressão na parede** e **y⁺ na parede**. A legenda dá o menor e o maior valor calculado do desenho; as cores são as do botão **Cores** (abaixo). A
  pressão é a diferença para a da saída, sem o peso da coluna de fluido.
- **Gráficos**: **Escoamento: resíduos** (Figura 62), **Escoamento: monitores** (Figura 63) e **Escoamento: parede ao longo do tubo**
  (Figura 64), a pressão e a tensão médias em volta do tubo, da entrada à saída. Os dois primeiros andam junto com a simulação.

![Figura 57 — A velocidade em volta da redução do nó 6, no corte pelo eixo](../capturas/pt/cfd_campo_velocidade.png)

![Figura 58 — A pressão no mesmo corte](../capturas/pt/cfd_campo_pressao.png)

![Figura 59 — A velocidade na seção do meio do alvo](../capturas/pt/cfd_campo_secao.png)

![Figura 60 — A tensão do fluido na parede, em 3D](../capturas/pt/cfd_campo_tensao.png)

**As cores.** O botão **Cores**, ao lado da caixa dos desenhos, vale para todos os campos do CFD, em 2D e em 3D, e para o relatório. A Figura 61 mostra o corte da
Figura 57 do outro dos dois jeitos.

- **Valores suaves**, a escolha do começo: no meio de cada célula está o valor calculado nela, e daí a cor passa sem degrau até aos cantos, onde está a média das células que
  se encontram ali. Na parede a velocidade é zero. Na seção da carcaça exata e nos desenhos do corpo de um choke o plano corta as células fora do centro: a cor é ali a do
  lugar em que ele passa. **Uma cor por célula** pinta cada célula com o valor calculado nela, e deixa ver a malha.
- **Paleta**: **Azul a vermelho**, a do começo, passa por ciano, verde e amarelo. **Roxo a amarelo** lê-se também em preto e branco. **Azul, branco, vermelho** serve
  a um valor que muda de sinal. A última é **Cinza**.
- **Número de cores**: **Contínuo**, 50, 20 ou 10. Com poucas cores, os números da legenda estão onde uma cor acaba e a seguinte começa.
- **Linhas da malha**: desenha as células por cima da cor.
- **Escala logarítmica** e **Faixa de valores…** são de cada desenho, e guardam-se com a análise. A faixa serve para comparar dois desenhos com as mesmas cores, ou para ver o
  que há longe de um pico: um valor fora dela leva a cor da ponta mais perto. **Faixa do desenho** volta à automática.

As cores não mudam resultado nenhum: as tabelas de resultados e os gráficos dão os valores calculados. O menor e o maior valor da legenda também o são, menos onde o plano corta as células fora do
centro: com valores suaves são os do que se desenha, com o zero da parede na velocidade; com uma cor por célula, os das células.

![Figura 61 — A velocidade no corte do exemplo, com uma cor por célula](../capturas/pt/cfd_campo_velocidade_celulas.png)

![Figura 62 — Os resíduos da simulação do exemplo](../figuras/pt/grafico_cfd_residuos.svg)

![Figura 63 — Os monitores da simulação do exemplo](../figuras/pt/grafico_cfd_monitores.svg)

![Figura 64 — A pressão e a tensão na parede ao longo do tubo do exemplo](../figuras/pt/grafico_cfd_ao_longo.svg)

**O que conferir antes de usar um resultado**: que ele convergiu; que o fator de atrito no trecho de entrada está perto do de um
tubo longo; que o y⁺ está na região em que a lei de parede vale; que não há refluxo; que o fluido não ganha energia; e que outra malha,
mais fina, dá quase o mesmo. O programa faz as cinco primeiras e avisa. Para a erosão, a última é o estudo de malha, que ele também faz (Seção 25). Para o escoamento
sozinho, ela é sua: duplique a análise, diminua as **Faces na parede do alvo** e compare.

**Quando ele não assenta**: a simulação é permanente, ou seja, procura um escoamento que não muda com o tempo, e alguns não o têm. Num tê
de perna cega curta, o fluido balança de um lado para o outro, e mudar a relaxação não o faz parar. Se **Continuar** não faz a
variação dos monitores cair, não use os números: eles mudam de uma iteração para a outra. O
[manual técnico, Seção 25.4](MANUAL_TECNICO_2.md#254-convergência) traz um caso medido. Siga para a aba **No tempo**.

**Um escoamento que muda no tempo.** Quando o permanente não assenta, a aba **No tempo** (Figura 65) continua dele, agora no tempo, e a areia passa a andar no escoamento que muda. Marque **Escoamento da areia: muda no tempo**, e **Simular**.

![Figura 65 — A aba No tempo com o tê do exemplo](../capturas/pt/janela_cfd_tempo.png)

- **O tempo mede-se em D/U**, o que o fluido leva para andar um diâmetro do tubo. A aba diz quantos segundos são, quantos instantes a janela tem e quanto ela ocupa no disco.
- **Janela em que a areia anda** e **Gravar o escoamento a cada**: o pedaço do escoamento que fica no disco para a areia, e de quanto em quanto. Uma janela maior junta mais oscilações. As mais lentas podem durar tanto quanto o fluido leva para atravessar a geometria, e uma janela curta dá a erosão de um momento, e não a média: uma mais curta do que essa passagem dá um aviso. Num choke o aviso sai abaixo de 300 D/U (Seção 25).
- **Erro das médias**: a simulação acaba quando a média da queda de pressão e a da tensão no alvo se sabem com esse erro, o começo já passou, e depois dele passou uma janela inteira.
- **Começo que nunca conta**: as médias e a janela só se procuram depois dele. Um escoamento pode ficar quase parado por muito tempo e só depois começar a balançar. Ele também não deve ser menor do que o fluido leva para atravessar a geometria, que a aba mostra.
- **Avançar, no máximo**: onde ela para se isso não acontecer. **Continuar** avança outro tanto.
- **Maior número de Courant** e **Voltas em cada passo**: quanto menor o Courant, melhor a conta segue o que muda depressa, e mais ela demora. Com uma volta só, peça um perto de 1. Acima de 20 sai um aviso, com qualquer
  fluido: nas células finas a pressão pode cair a valores que não existem, com jatos que nenhum fluido faz, e as médias assentam na mesma.
- **O andamento** tem o gráfico dos dois monitores desde o começo, e a faixa clara é a janela em que a areia anda. Olhe-o antes de usar o resultado: se o balanço
  ainda cresce no fim, aumente o começo que nunca conta e continue. No primeiro passo a pressão dá um pico, porque o permanente não é um instante do escoamento:
  ele fica fora da escala, e o texto embaixo do gráfico diz de quanto a quanto vai.

**O resultado** traz, em **Resultados**, a seção **Escoamento no tempo no disco**, com as médias, o erro de cada uma e quanto elas oscilam; em **Gráficos**, **Escoamento no tempo: monitores** (Figura 66); e em **Modelo**, três desenhos do corte pelo
eixo: a **velocidade num instante**, com uma barra que passa de um instante ao outro (Figura 67), a **velocidade média** e **quanto a velocidade oscila** (Figura 68). A escala de cores é a mesma em todos os instantes.

![Figura 66 — Os monitores do tê do exemplo, no tempo](../figuras/pt/grafico_cfd_no_tempo.svg)

![Figura 67 — A velocidade no tê do exemplo num instante](../capturas/pt/cfd_tempo_instante.png)

![Figura 68 — Quanto a velocidade oscila no tê do exemplo](../capturas/pt/cfd_tempo_oscilacao.png)

**O que conferir**: que as médias assentaram; que a janela em que a areia anda representa a média inteira; que não há refluxo; e que o fluido não ganha energia em nenhum instante. O programa confere as quatro e avisa. Uma é sua: um balanço
que vem e vai mais devagar do que tudo o que se simulou não aparece em nenhum número. Se o gráfico tem um trecho quieto e outro agitado, simule o bastante para cada um deles aparecer várias vezes.

**Um gás que se expande.** Um gás que perde pressão ocupa mais espaço e anda mais depressa, e a areia vai com ele. Quando sai o aviso de que a densidade mudaria demais, escolha, em **A densidade**, **Muda com a pressão e a temperatura**. A malha é a mesma, a
simulação passa a levar a energia do fluido, e a areia sente a densidade de cada lugar.

- **Pressão absoluta** e **Temperatura** são as da entrada do corte. Sem a marca «informado», valem as da análise de base, que só o black oil tem. A densidade do gás na entrada continua a ser a da análise de base, e tem de ser a daquela pressão e daquela temperatura. Para conferir, a tabela traz a **Massa molar do gás sobre o fator Z**: a de um gás natural fica de 10 a 100 kg/kmol, e fora disso sai um aviso.
- **Calor específico** do gás e do líquido, a pressão constante: os do começo são o do metano perto da temperatura ambiente e a baixa pressão, e o da água. Num gás denso o de verdade pode ser bem maior. Com muito líquido, o do gás quase não pesa.
- **A vazão pode não passar.** Um gás não passa por um lugar mais depressa do que o som. Se a análise pede mais do que cabe no lugar mais estreito, ela diz as duas vazões e não simula. Se é o atrito que gasta a pressão, sai um aviso antes, e a simulação, que não tem então resposta, para
  e diz a que pressão a entrada ia. O que resolve é uma pressão maior, uma vazão menor ou um diâmetro maior.
- **Relaxação**: a da pressão e a da densidade são próprias deste fluido, e começam baixas. Se a simulação diverge, diminua a da densidade.
- **O resultado** traz a mais, em **Escoamento no disco**: quanto a densidade muda no corte, o maior número de Mach, a menor e a maior temperatura, a pressão na saída e quanto a da entrada ficou longe da pedida.
- **No tempo** funciona igual, e a saída deixa passar o som, que num tubo cortado ficaria a ir e vir.

**Num choke**, o escoamento é sempre simulado no tempo: os jatos das janelas batem uns nos outros dentro do furo e não param quietos. A marca da aba **No tempo** fica ligada
e presa. O programa faz antes umas iterações do permanente, só como partida.

- A conta demora: nas janelas o fluido anda várias vezes mais depressa que na linha, em células pequenas, e o passo de tempo tem de seguir as duas coisas. Comece com a
  malha grossa e com o maior número de Courant em 20, o dobro do de início; veja quanto tempo ela leva, e só depois refine. Não passe de 20, com nenhum fluido.
- **Um gás que se expande** é comum num choke, onde a pressão cai muito. Com a densidade que muda (acima), o programa diz antes de simular se a vazão não passa nas janelas
  abertas sem o gás chegar à velocidade do som, e avisa quando falta pouco: o jato aperta depois da quina da janela e enche só parte dela. Se a simulação tiver de cortar a pressão em algum lugar para continuar, um aviso diz em que parte do tempo isso aconteceu, e o resultado não serve.
- **Resultados** traz a mais a área aberta das janelas e a velocidade média nelas e no furo.

**No exemplo**, a análise **Preparação de CFD 2** é esse tê. O permanente não assenta: nas últimas 100 das 3000 iterações, a queda de pressão ainda varia 37 % e a tensão no alvo, 21 %. No tempo, a simulação acabou em 150 D/U,
que são 1 s de escoamento. A queda de pressão média é de 64.2 kPa, com erro de 2.6 %, e oscila 17 % em volta dela; a tensão média no alvo é de 183 Pa, com erro de 1.3 %, e oscila 7.7 %. A última iteração do permanente dava 80.1 kPa,
25 % acima daquela média: não era um instante do escoamento, nem a média deles.

Na análise **Preparação de CFD 1**, a simulação converge na iteração 350. A queda de pressão é de 703 kPa, e a maior velocidade, de 93.7 m/s, no canto em que o
cone encontra o tubo de 0.05 m, onde a média é de 60 m/s. Na parede do alvo, a tensão média é de 518 Pa e o y⁺ médio, de 87 (de 27 a 188).
O fator de atrito do trecho de entrada, 0.01023, fica 8.2 % abaixo do de um tubo longo, 0.01114, dentro dos 10 % aceitos, e não há refluxo.
Sai um aviso: entre a maior pressão, no começo do cone, e a menor, no canto do fim dele, a densidade da mistura, que tem dois terços de
gás, mudaria 9.8 %, acima dos 4.5 % em que um fluido de densidade constante ainda serve. Os últimos dígitos mudam de um computador para
outro e com o número de processos.

Nessa mesma análise, com a densidade que muda, a pressão de 125 bara e 60 °C na entrada, a simulação converge também na iteração 350. A densidade muda 10.8 % no corte, e a queda de pressão
sobe de 703 para 750 kPa: o gás que se expande no cone anda mais depressa, até 98.8 m/s. A tensão média na parede do alvo quase não muda, 521 Pa. A temperatura vai de 59.2 a 60.0 °C, porque
o líquido a segura, e o maior número de Mach é 0.44, nesse mesmo canto. O pico da erosão (Seção 25) passa de 0.0311 a 0.0296 mm/ton, com um erro estatístico de 4.6 % e de 4.7 %: aqui a densidade que muda pesa
menos do que o acaso dos grãos. Pesaria mais com menos pressão na entrada ou com uma redução maior.

## 25 Erosão do CFD

Com o escoamento da Seção 24 calculado, o programa lança nele os grãos de areia, segue cada um até ele sair, guarda cada choque na
parede e soma o que os choques tiram. O resultado é a perda em cada lugar da parede, e não só no ponto que as fórmulas da análise de base
preveem. A conta é da mesma análise: as entradas estão na aba **Areia** da janela **Preparação de CFD** (Figura 69), e o cálculo, na aba
**Erosão** (Figura 70). O método está no [manual técnico, Seção 26](MANUAL_TECNICO_2.md#26-areia-e-erosão-por-impacto-do-cfd).

![Figura 69 — A aba Areia da janela Preparação de CFD com o exemplo](../capturas/pt/janela_cfd_areia.png)

O grão (d50 e densidade), a carga de areia e o material da parede são os da análise de base. As entradas desta aba já vêm preenchidas:

- **Partículas por rodada**: cada partícula leva a mesma massa de areia. O mínimo é 50000, o da referência de cálculo.
- **Máximo de rodadas** e **Erro estatístico do pico, até**: o programa lança uma rodada, mede e, se o maior valor ainda depende do acaso,
  lança outra. Ele para quando um desvio padrão do pico fica abaixo do limite e metade das partículas dá o mesmo pico que todas.
- **Espalhamento do diâmetro**: os grãos têm diâmetros diferentes em volta do d50. Zero faz todos iguais.
- **Passo máximo, em partes de uma célula**: quanto uma partícula anda de cada vez.
- **Dispersão pela turbulência**: os redemoinhos do escoamento desviam os grãos. Sem a marca, eles seguem só a velocidade média.
- **Posição do componente** (só com a análise de um componente sozinho como base, que não a tem): para que lado fica o chão. Uma rota e um riser já o dizem.
- **Modelo do ricochete**: com que parte da velocidade o grão volta de um choque. **Medido, com sorteio (Grant e Tabakoff)**, o de uma análise nova, muda com
  o ângulo do choque e varia de um choque para o outro, como nos ensaios com areia em metal. **Medido, sem sorteio (Forder)** também muda com o ângulo. Com
  **Restituições constantes** aparecem dois campos, um para a direção perpendicular à parede e outro para ao longo dela: eles começam com os valores da
  referência de cálculo e valem em todo choque. Uma análise gravada antes de haver os modelos fica com as constantes, que eram as dela.
- **Aspereza da parede, desvio da inclinação dela**: inclina a parede ao acaso em cada choque. Zero é uma parede lisa. Em aço sem acabamento já se
  mediram 3.7°, e em aço polido, 2.6°. Num tubo comprido e deitado ela conta muito: com a parede lisa a areia fica no fundo, e com a áspera os
  choques levantam-na. O [manual técnico, Seção 26.10](MANUAL_TECNICO_2.md#2610-validação) traz quanto isso muda.
- Onde a areia bate mais de uma vez, como numa curva, a erosão depende muito do ricochete. Se tiver restituições medidas para a sua areia e a sua parede,
  use-as. Não as ajuste para a conta dar o valor de um ensaio de erosão: um ajuste assim só vale para aquele ensaio.
- **Diâmetro do disco da média**: a erosão num ponto é a média num disco em volta dele, com 10 % do diâmetro do tubo ou mais. Num lugar menor,
  ela dependeria de poucos choques.
- **Estudo de malha**: quanto cada malha mais grossa difere da anterior, nos tamanhos e na primeira célula.

![Figura 70 — A aba Erosão com o cálculo do exemplo pronto](../capturas/pt/janela_cfd_erosao.png)

**Calcular a erosão** precisa do escoamento pronto (aba **Simular**) e roda em segundo plano, com o andamento na aba e na barra de estado.

- **Com o escoamento no tempo ligado** (aba **No tempo**, Seção 24), os grãos andam nos instantes gravados da janela, e o cálculo precisa deles prontos. Cada
  grão parte num instante dela, e quem chega ao fim sem ter saído volta ao começo. Os resultados dão mais um número, o **erro do pico, medido entre
  os pedaços da janela**: quanto o pico muda de um pedaço dela para outro, com o acaso das partículas. O que passa desse acaso é do escoamento, e um aviso o diz:
  mais partículas não o tiram; uma janela maior, sim.
- **Parar** guarda as rodadas que já acabaram, e **Continuar** lança mais partículas a partir delas. **Recomeçar do zero** pergunta antes e
  apaga o que há.
- Mudar o disco da média ou o material da base não pede outra simulação: os choques estão guardados, e calcular de novo leva segundos.
  Mudar a areia, o ricochete, a malha ou o escoamento pede.
- **Erosão desta análise** diz em que pé ela está: não calculada; o pico assentou; acabaram as rodadas ou foi parada sem ele assentar;
  calculada com outras entradas (calcule de novo).
- **Pontos de maior erosão**: até cinco, do maior para o menor, a pelo menos meio diâmetro um do outro. De cada um, a tabela dá a perda por
  tonelada e por ano, o erro estatístico, a razão para o modelo empírico da análise de base (só nos pontos do alvo), o lugar, quantos choques
  caíram no disco e o ângulo e a velocidade médios deles, pesados pelo que cada um tirou.
- **Fazer o estudo de malha** repete a conta inteira, da malha à erosão, em duas malhas mais grossas, em pastas ao lado da desta análise. A
  tabela põe os três picos lado a lado. Quando eles vão para um valor só, o programa calcula a incerteza da malha; quando não vão, diz a
  diferença entre o maior e o menor. Se essa diferença cabe no erro estatístico, mais células não mudariam o pico, e nenhum aviso sai: para um número mais certo,
  peça mais partículas. O que já acabou não se refaz: depois de uma parada, o estudo continua de onde estava. Com o escoamento no tempo ligado, ele o simula
  também em cada malha, e demora na mesma proporção.
- **Gravar relatório…** grava em PDF ou numa página HTML, num arquivo só: o resultado, os avisos, os desenhos, os gráficos, o que a conta não
  inclui e todas as entradas, das análises de baixo à areia.

**O resultado** está também nas outras abas:

- **Modelo**: **Erosão: mapa na parede em 3D** (Figura 74), com a cor da perda na parede (o botão **Cores**, Seção 24) e os pontos de maior erosão numerados, e **Erosão:
  trajetórias das partículas em 3D** (Figura 75), com os caminhos de 200 partículas na cor da velocidade delas.
- **Gráficos**: **Erosão: ao longo do tubo** (Figura 76), **Erosão: número de partículas** (Figura 77) e **Erosão: estudo de malha** (Figura 78).
  No primeiro, a linha do modelo empírico só aparece quando ele dá até três vezes a maior perda do CFD; acima disso, o valor dele vai na legenda.
- **Resultados** e **Propriedades**: os números de cada ponto e dos dois estudos.

**Numa sonda**, o que ela mede é a perda média na face da ponta, e não um pico. **Resultados** e a aba **Erosão** trazem-na com o erro estatístico dela, ao lado da do modelo empírico, que
é para a mesma face. A **captura** é a razão entre as partículas que batem na face e as que ela veria se a areia viesse por igual na seção: abaixo de 1, o fluido
desvia os grãos em volta da haste. O gráfico **Erosão: ao longo do tubo** marca a média da face, e o mapa mostra onde a haste e o tubo gastam (Figura 71).

![Figura 71 — O mapa da erosão da Preparação de CFD 3](../capturas/pt/cfd_sonda_mapa_erosao.png)

**Num choke**, a perda aparece por parte: a boca da entrada, o corpo, a gaiola por fora, as janelas, o obturador e o furo. A tabela **Erosão: cada parte** e o gráfico do
mesmo nome (Figura 72) dão de cada uma o ponto que mais perde, a média e os choques. O modelo empírico da análise de base é o da galeria, entre o corpo e a gaiola: só se compara com essas duas partes, e no gráfico a linha dele passa só por elas.
Cada ponto de maior erosão diz a parte em que está e, numa janela, qual janela e qual fileira. O mapa mostra o corpo aberto pela metade (Figura 73).

- **Um grão pode quebrar** ao passar por um choke, e os pedaços gastam menos cada um. A conta não tem isso, e um aviso lembra.
- Uma guarnição costuma ser de um material mais duro que o do tubo. A conta usa um material só, o da análise de base, em todas as partes.

![Figura 72 — A erosão de cada parte do choke da Preparação de CFD 4](../figuras/pt/grafico_cfd_erosao_partes.svg)

![Figura 73 — O mapa da erosão da Preparação de CFD 4](../capturas/pt/cfd_choke_mapa_erosao.png)

![Figura 74 — O mapa da erosão do exemplo](../capturas/pt/cfd_mapa_erosao.png)

![Figura 75 — As trajetórias das partículas do exemplo](../capturas/pt/cfd_caminhos.png)

![Figura 76 — A erosão do exemplo ao longo do tubo](../figuras/pt/grafico_cfd_erosao_ao_longo.svg)

![Figura 77 — O pico do exemplo com o número de partículas](../figuras/pt/grafico_cfd_erosao_particulas.svg)

![Figura 78 — O pico do exemplo nas três malhas](../figuras/pt/grafico_cfd_erosao_malha.svg)

**O que conferir antes de usar um resultado.** O programa confere e avisa: se o escoamento convergiu, se o pico assentou, se o estudo de
malha foi feito e o que ele deu, se as restituições constantes são as da referência, se mais de metade do pico vem de grãos que já tinham batido no alvo, se a
areia chega ao alvo pelo fundo do tubo, onde a conta pode dar várias vezes menos que um ensaio (a que escorrega pela parede sem saltar não gasta nada nela), se ela pesa mais de 10 % do fluido, e se o pico caiu fora do alvo, onde a malha é mais grossa. Duas coisas são suas:

- **Compare com um ensaio parecido, se houver.** Mesmo com os dois estudos feitos, os modelos da turbulência, do ricochete e da erosão têm
  erros que nenhum estudo mostra. Contra 14 ensaios medidos em curvas (manual técnico, 26.10), esta conta
  deu de 0.20 a 2.08 vezes o medido, sem ajustar nada: 7 dentro de um fator 2, e 11 com o CFD abaixo do medido.
- **Olhe o CFD ao lado do modelo empírico**, e não no lugar dele. Os dois erram: nas 17 comparações com ensaios da referência de cálculo (manual
  técnico, Seção 20), as fórmulas da análise de base dão de 0.42 a 2.12 vezes o medido. Onde o CFD dá menos, isso sozinho não é razão para baixar uma margem.

**No exemplo**, na análise **Preparação de CFD 1**, o pico assenta em duas rodadas, com 400000 partículas: 0.0311 mm/ton, com 4.6 % de erro estatístico, ou 0.00311 mm/ano com
a areia da base. Ele fica no cone, a meio milímetro da boca de 0.05 m, onde 826 choques caíram no disco, a 4.0° e 49 m/s em média. A aba dá dois
avisos. O primeiro: 55 % do pico vêm de partículas que já tinham batido no alvo, e nele o ricochete pesa tanto quanto o material. O segundo: as três malhas
dão 0.0311, 0.0355 e 0.0366 mm/ton, da mais fina à mais grossa, e não vão para um valor só. A boca deste cone é uma quina viva, e junto de uma quina assim o
pico ainda muda com a malha, até mais que os 18 % entre as três (manual técnico, 26.3); uma peça de verdade tem ali um raio, que a análise não dá.
O modelo empírico da base dá 0.309 mm/ton, 10 vezes mais. Ele supõe que três quartos da areia, os que
seguindo em linha reta encontram o cone, batem nele a 30° e a 60 m/s; neste fluido, de 333 kg/m³, os grãos viram com o escoamento e chegam à parede rentes
e mais devagar, ou nem chegam. Os ensaios com que o programa foi comparado são de curvas e de uma sonda, e nenhum diz qual dos dois números está mais
perto numa redução: sem um ensaio, fique com o maior.

Na análise **Preparação de CFD 3**, o escoamento converge na iteração 600, e a areia precisa de duas rodadas, com 100000 partículas. A média na face da ponta, que é o que a sonda mede, é de
0.0194 mm/ton, com 2.8 % de erro estatístico, ou 0.00194 mm/ano com a areia da base. O modelo empírico dá 0.0116 mm/ton, e o CFD 1.67 vez isso. Os dois contam com o fluido, que desvia da haste os grãos
pequenos, e discordam de quanto. O modelo empírico corta a perda para 0.46 da que haveria sem desvio nenhum; no CFD batem na face 0.78 dos grãos que ela veria em linha reta, a 32° em vez de 45°, e a perda fica em 0.76 dessa.

Na análise **Preparação de CFD 4**, o escoamento permanente não assenta: a queda de pressão ainda varia 26 % no fim, e ele só serve de partida. No tempo, com o começo e a janela de início, as médias assentam em
150.3 D/U, com uma queda de pressão de 302 kPa. Esta análise leva umas 6 horas com 4 processos. A areia assenta numa rodada, com 50000 partículas, e o pico está no obturador, na borda que fica no meio da janela
de trás: 0.129 mm/ton, com 3.5 % de erro estatístico e 8.4 % entre os pedaços da janela, ou 0.0129 mm/ano com a areia da base. Quase todos os grãos que batem ali já bateram antes noutro lugar do alvo: só 0.4 % da
perda vem do primeiro choque de cada um. Na mesma borda, no meio da janela da frente, eles entram direto e batem no lado do obturador a 74° e 25 m/s em média: ali a perda é de 0.080 mm/ton, e 95 % dela vêm do
primeiro choque. O ponto que mais perde tem 0.097 mm/ton no furo e 0.044 mm/ton nas janelas; no corpo e na gaiola por fora ele fica em 0.014 mm/ton (Figura 72). Só com estas duas partes se compara o modelo
empírico da base, o de uma galeria, que dá 0.024 mm/ton: ali o CFD dá 0.57 vez o valor dele. As janelas, o obturador e o furo essa fórmula não cobre, e neste choke são eles que gastam mais depressa. As medidas são
de um exemplo, e não de um choke real. A aba dá três avisos. O pico vem de grãos que já bateram antes, e pode depender do modelo de
ricochete: aqui muda pouco, e com o de Forder dá 0.125 mm/ton, no mesmo lugar. Ele ainda muda 8 % com o pedaço do escoamento em que a areia anda, mais que os 5 % pedidos. E falta o estudo de malha.

Os números mudam um pouco de um computador para outro, dentro do erro da conta. No choke mudam muito mais, porque o escoamento muda devagar e não se repete: a mesma análise noutro computador deu 0.179 mm/ton, no mesmo lugar do obturador e com a mesma queda de pressão, dentro do erro dela. Uma janela três vezes maior, de 300 D/U,
dá 0.157 mm/ton, e cada terço dela dá de 0.134 a 0.188 (manual técnico, 26.14). O erro entre os pedaços da janela, de 5 a 8 % com 100 D/U, não o mostra. Por isso há mais um aviso, que sai já ao calcular a preparação e fica nas **Mensagens**: num choke, use 300 D/U em **Janela em que a areia anda** e pelo menos 350 em **Avançar, no máximo**. Mesmo assim
conte com uns 10 % de erro no pico. O exemplo fica com 100 D/U para não levar mais do dobro do tempo.

## 26 Equações do CFD

Uma preparação de CFD guarda as equações que você escreve com os resultados dela: a velocidade, a pressão, a tensão na parede, a erosão, as iterações, o tempo e as constantes da
análise. O programa faz a conta em cada ponto e mostra-a como mostra os próprios resultados, num desenho, num gráfico ou num número. A janela **Equações do CFD** (Figura 79)
abre-se em **Ferramentas → Equações do CFD…** ou no botão **Equações…** ao lado da caixa dos desenhos, com uma preparação de CFD selecionada. O método está no
[manual técnico, Seção 27](MANUAL_TECNICO_2.md#27-equações-do-usuário).

![Figura 79 — A janela Equações do CFD com o exemplo](../capturas/pt/janela_equacoes.png)

- **Nova** abre a lista dos exemplos prontos que servem a esta análise, do coeficiente de pressão ao número de Stokes da areia, e **Vazia**. **Duplicar** copia a escolhida, e **Apagar** tira-a. Uma análise guarda até 50.
- **Nome** é o que aparece nas caixas e nas tabelas. **Expressão** é a conta. **Unidade** é a do resultado, como `kPa`, `mm/year` ou `kg/(m^2 s)`; vazia, é a do SI.
- **O que uma equação pode usar** é a lista das variáveis, das funções e das regiões desta análise, com a unidade e o que cada uma é. Dois cliques, ou **Inserir**, põem o nome na expressão, onde está o cursor.
- Embaixo, o programa diz se a equação está certa, a unidade do resultado e **onde ele aparece**; se está errada, diz o que falta e marca o lugar.
- **OK** guarda as equações na análise. Uma que tem um erro também se guarda, com o motivo, para se acabar depois.

**Como se escreve**

- As operações são `+`, `-`, `*`, `/` e `^` (ou `**`), com parênteses, e as comparações, `<`, `<=`, `>`, `>=`, `==`, `!=`, `and`, `or` e `not`. O decimal é o ponto.
- Os nomes são os mesmos em todas as línguas, e a maiúscula conta: `k` é a energia da turbulência, e `K_mat`, a constante do material.
- Um número pode levar a unidade dele: `u.mag > 10 [m/s]`. O programa confere as unidades: somar uma pressão com uma velocidade é um erro, e não um número.
- Um vetor, como a velocidade `u`, tem as partes `.x`, `.y` e `.z` e o módulo `.mag`. Um desenho mostra um número em cada ponto, e não um vetor.
- `if(condição, a, b)` dá `a` onde a condição é verdadeira e `b` no resto. `grad`, `div` e `curl` são as derivadas no espaço. `average`, `minimum`, `maximum` e `integral` fazem de uma região um número, como em
  `average(tau_w.mag, target)`. `time_average`, `time_std`, `time_minimum` e `time_maximum` fazem o mesmo do que muda com as iterações ou com o tempo.

A Tabela 7 dá os principais nomes, e a lista da janela, todos.

Tabela 7 — As variáveis de uma equação

| O lugar | Os nomes |
|---|---|
| Em todo o fluido | `u` (velocidade), `p` (pressão contada da saída), `k`, `omega` e `nut` (turbulência), `rho`; num fluido que se comprime, `p_abs` e `T` |
| Na parede | `tau_w` (tensão), `y_plus`, `n` (normal), `area` e, com a erosão calculada, `E_disc`, `E_face`, `E_rate` e `impacts` |
| Posição | `x`, `y`, `z`, `vol` |
| Ao longo das iterações | `iter`, `dp` (pressão na entrada, contada da saída), `tau_target` (tensão média no alvo), `flow_in`, `flow_out`, `backflow`, os resíduos `res_p`, `res_ux`… |
| Ao longo do tempo | `t`, `dt` e os mesmos monitores |
| Constantes da análise | `U_m`, `D`, `rho_m`, `mu_m`, `nu_m`, `Re`, `P`, `T_m`, `d_p`, `rho_p`, `m_p`, `rho_t`, `K_mat`, `n_mat`, `g`, `pi`, `e` |

**Onde o resultado aparece** sai do que a equação usa, e não se escolhe:

- **Com um valor em cada ponto do fluido**, na aba **Modelo**, no corte pelo eixo e na seção do alvo (Figura 80); com o escoamento no tempo ligado, também em cada instante. **Com um valor em cada ponto da parede**, na parede em 3D. O botão **Cores** vale aqui também.
- **Ao longo das iterações ou do tempo**, na aba **Gráficos** (Figura 81).
- **Um número só**, nas abas **Resultados** e no painel **Propriedades**, na seção **Equações**.

A conta de um desenho faz-se em segundo plano, a pedido, e guarda-se enquanto o programa está aberto. Onde a equação não tem valor, como numa divisão por zero, o desenho fica em branco, e uma face em 3D, cinzenta. As
equações vão no arquivo do projeto e não mudam conta nenhuma: a análise não fica desatualizada por causa delas.

![Figura 80 — O coeficiente de pressão no corte do exemplo, por uma equação](../capturas/pt/cfd_equacao_corte.png)

![Figura 81 — A queda de pressão ao longo das iterações, por uma equação](../figuras/pt/grafico_cfd_equacao_iteracoes.svg)

**No exemplo**, a análise **Preparação de CFD 1** tem três: **Cp**, o coeficiente de pressão, `p/(0.5*rho_m*U_m^2)`; **dp**, a queda de pressão em quilopascal; e **St**, o número de Stokes da areia,
`rho_p*d_p^2*U_m/(18*mu_m*D)`, que dá 4.02. Acima de 1, o grão não acompanha as curvas do fluido e bate na parede.

## 27 Parede que recua com a erosão

A erosão da Seção 25 é a da parede de projeto, e a vida que sai dela supõe que a taxa não muda enquanto a parede se gasta. Quase sempre isso basta. Quando a cova fica funda ao pé do diâmetro do tubo, o escoamento
dentro dela já não é o de antes: a areia pode bater mais ou menos ali, e o lugar pior pode andar. Esta conta segue isso. Ela divide o tempo em etapas; em cada uma, a parede recua o que a areia lhe tirou, o programa move a malha com
ela, simula o escoamento de novo e lança a areia outra vez. O método está no [manual técnico, Seção 28](MANUAL_TECNICO_2.md#28-parede-que-recua-com-a-erosão).

Ela está desligada no começo, e **custa caro**: cada etapa depois da primeira é uma simulação inteira. As entradas e o botão estão na aba **Parede que recua** da janela **Preparação de CFD** (Figura 82).

![Figura 82 — A aba Parede que recua com a conta do exemplo pronta](../capturas/pt/janela_cfd_recuo.png)

- **Forma da parede**: a marca **recua com a erosão** liga a conta. A erosão da página **Erosão** continua a ser a da parede de projeto, e é a primeira etapa.
- **Calcular até**: o tempo, em anos, com a vazão de areia da análise de base, sempre a mesma.
- **Tamanho das etapas**: pelo **Número de etapas**, todas iguais; ou pelo **Maior recuo em cada etapa**, em alturas da primeira célula da malha, com um **Máximo de etapas**.
- **Espessura da parede do tubo**: opcional. Com ela, a conta acaba quando a parede fura, e dá o tempo e o lugar. Num choke, é a do corpo.
- **A conta não vê a resistência do tubo.** Sob pressão, uma parede fina pode romper antes de furar: isso confere-se à parte.

**Calcular a parede que recua** precisa da erosão pronta e roda em segundo plano, com o andamento na aba e na barra de estado. **Parar** guarda as etapas que já acabaram, e **Continuar** parte da última. As etapas ficam em
pastas ao lado da pasta da análise. Mudar a areia, a malha ou o escoamento, ou calcular a erosão de novo, tira o valor desta conta, e o programa pergunta antes.

**O resultado**

- **Na aba e em Resultados**, uma linha para cada etapa: de quando até quando, a maior taxa e o erro dela, a profundidade no fim e onde. No resumo, a vida com o recuo e sem ele, e **Quanto a profundidade mudaria com etapas mais curtas**.
- **Modelo**: **Parede que recua: profundidade em 3D** (Figura 83), com a forma gasta na escala do desenho e uma barra que passa de uma etapa à outra; e a cova cortada **ao longo do escoamento** (Figura 84) e **de través**, com a parede de projeto em
  preto, a gasta em vermelho e, com a espessura informada, a face de fora.
- **Gráficos**: **profundidade no tempo** (Figura 85), ao lado da que haveria sem o recuo, e **ao longo do tubo** (Figura 86), no fim das etapas.

![Figura 83 — A parede gasta do exemplo em 3D, com a cor da profundidade](../capturas/pt/cfd_recuo_parede_gasta.png)

![Figura 84 — A cova do exemplo cortada ao longo do escoamento](../figuras/pt/cfd_recuo_cova_ao_longo.svg)

![Figura 85 — A profundidade do exemplo no tempo](../figuras/pt/grafico_cfd_recuo_no_tempo.svg)

![Figura 86 — A profundidade do exemplo ao longo do tubo](../figuras/pt/grafico_cfd_recuo_ao_longo.svg)

**Quando a conta acaba**: no tempo pedido; quando a parede fura; quando uma peça dentro do escoamento, como a haste de uma sonda, fica gasta de um lado ao outro; no máximo de etapas; ou quando a malha já não acompanha a cova. Neste último caso, o
programa diz o motivo e o tempo a que chegou, e as etapas prontas ficam: com células menores no alvo, ou etapas mais curtas, ela vai mais longe.

**O que conferir**: que cada etapa convergiu e assentou; que etapas mais curtas não mudariam a profundidade em mais de 10 %; e que a malha mostra a cova inteira. O programa confere as três e avisa. O que ele não sabe é se a vazão de areia vai ser a mesma
em todos esses anos.

**No exemplo**, a análise **Preparação de CFD 5** é uma curva numa linha de gás, com 5 ton de areia por ano e uma parede de 6 mm. Com quatro etapas de 5 anos, a cova chega a 3.47 mm em 20 anos, logo depois do
fim da curva: 18 % mais que os 2.94 mm da taxa da parede de projeto, 0.147 mm/ano. No lugar em que ela acaba mais funda, a taxa sobe de 0.123 mm/ano na primeira etapa a 0.264 na última. O programa avisa que com etapas mais curtas a profundidade mudaria cerca de
16 %, mais que os 10 % aceitos. O modelo empírico, com 0.487 mm/ano no alvo, daria 9.74 mm no mesmo tempo, e a parede furada em 12.3 anos.

## 28 Dados das camadas do duto flexível

Na janela do riser (Seção 15), cada camada tem o tipo e a espessura. Com uma linha da tabela selecionada, **Dados da camada…** abre a janela em que se diz como ela é feita (Figura 87): a tira da carcaça, os fios, os perfis, as fitas e o ângulo, o
sentido e o material de cada um. O método está no [manual técnico, Seção 29](MANUAL_TECNICO_2.md#29-camadas-do-duto-flexível).

![Figura 87 — A janela Dados da camada com a carcaça do Riser flexível 1](../capturas/pt/janela_camada.png)

- **Nenhum valor é sugerido.** As medidas são do fabricante. Um campo em branco é um dado que falta: a camada guarda-se assim mesmo, a janela diz qual falta, e só faz as contas que já pode. A coluna **Dados** da tabela do riser mostra em que pé cada
  camada está.
- **Os dados não mudam a erosão da referência de cálculo.** Eles servem aos desenhos, às contas desta janela e, os da carcaça, à malha exata do CFD (Seção 29).
- **Tira intertravada** (carcaça): a espessura e a largura da tira, o passo, o número de tiras lado a lado, a folga nominal, a mínima e a máxima, os raios das dobras, o ângulo da alma, o sentido da hélice e a face que olha para o escoamento. As medidas
  são as do corte normal à tira.
- **Capa extrudada** (barreira de pressão, capas, isolamento): o material, e as subcamadas quando há mais de uma.
- **Perfis enrolados** (armadura de pressão): a forma do perfil, Z, C, T ou retangular, quantos vão lado a lado, a largura, a espessura das abas, o ângulo ou o avanço de uma volta, a folga e o sentido.
- **Fios enrolados** (armadura de tração): quantos fios, a largura de um, o ângulo ou o avanço, e o sentido. Duas armaduras seguidas para o mesmo lado dão um aviso, porque elas costumam ir cruzadas.
- **Fitas enroladas** (antidesgaste e antiflambagem, as de aramida entre elas): quantas lado a lado, a largura, a espessura e a sobreposição de uma fita; cada ply com o ângulo e o sentido dele; e a construção do tecido, com o ângulo das fibras em relação
  ao eixo da fita.
- **Todos os ângulos contam-se do eixo do duto**: 90° é um anel. Quando dois dados dizem o mesmo ângulo, como o ângulo e o avanço, têm de bater a menos de 0.1°; se não batem, a camada é recusada, com os dois números.
- **Contas com estes dados**, embaixo, muda enquanto se digita: o ângulo, o avanço, o espaço entre dois vizinhos, quanto da volta eles ocupam, a sobreposição, a direção das fibras e, na carcaça, as cotas do perfil.

**Os desenhos.** Com os dados, a **Seção transversal** (Figura 24) mostra cada fio, perfil e fita no lugar dele. A caixa ao lado do título ganha mais dois desenhos: **Corte das camadas** (Figura 88), a parede do duto cortada ao longo do eixo, e **Camadas
em 3D** (Figura 89), o duto descascado, com cada camada a acabar antes da que está por dentro dela. Uma camada a que faltam dados aparece só com a espessura. De um perfil em C ou em T aparece o lugar que ele ocupa, porque a camada não tem as medidas da
forma dele.

![Figura 88 — As camadas do Riser flexível 1 cortadas ao longo do duto](../figuras/pt/riser_corte.svg)

![Figura 89 — As camadas do Riser flexível 1 em 3D](../capturas/pt/riser_camadas3d.png)

**No exemplo**, todas as medidas são números de exemplo, e não de um fabricante. O duto tem 150 mm por dentro e 242 mm por fora. A
tira da carcaça faz 88.142° com o eixo, os vãos têm 6.000 mm de profundidade, e com o gancho encostado na alma a folga é de 1.142 mm. Os perfis em Z fazem 88.040° e cobrem 5.006 mm um do outro. Nas armaduras de tração, os 41 fios da de dentro ocupam
95.592 % da volta e os 44 da de fora, 96.325 %: entre um fio e o vizinho sobram 0.553 mm e 0.458 mm.

## 29 Carcaça exata no CFD

Numa análise de CFD (Seção 22) com um duto flexível na base, a parede da malha é, no começo, a de um furo liso com o menor diâmetro interno da carcaça, e um aviso o diz. A aba **Carcaça** (Figura 90) põe no lugar dela as tiras intertravadas, com a forma
que têm: o gancho, a face de dentro, a alma e o vão entre uma tira e a seguinte, em hélice, pela linha de centro curva do duto. O método está no [manual técnico, Seção 30](MANUAL_TECNICO_2.md#30-carcaça-exata-na-malha-do-cfd).

![Figura 90 — A aba Carcaça da janela Preparação de CFD com a Preparação de CFD 6](../capturas/pt/janela_cfd_carcaca.png)

- **Malhar a carcaça exata** liga-a. Ela **custa caro**: a malha tem milhões de células, e a simulação leva horas. Vale quando o que se quer saber é a erosão da borda da tira.
- **Espessura da camada da carcaça** e **Dados da tira**: os da janela **Dados da camada** (Seção 28). Quando a base é um riser que já tem a camada da carcaça, valem os de lá, e estes campos somem.
- **Lado das faces nas tiras**: em graus do arco do gancho. Os 15° do início põem seis faces no quarto de volta que recebe o escoamento.
- **Disco da erosão na tira**: a erosão de um ponto é a média num disco em volta dele. O de sempre, com um décimo do diâmetro do duto, é largo como uma tira inteira e mistura a borda dela com a parede ao lado. Sem a marca «informado», o disco cobre só a
  volta da tira que recebe o escoamento. O de sempre, o da aba **Areia**, continua a servir para o fator de geometria.
- **O passo ao longo do duto**: a tabela é opcional. Sem ela, vale o passo da tira em todo o corte. Com ela, é o do fabricante, ou o de uma análise estrutural feita fora, em alguns lugares; entre dois, ele muda em linha reta. **Importar o passo da
  carcaça** lê um arquivo CSV com as colunas `s`, em metros, e `pitch`, em milímetros (Seção 20).
- **A curva abre e fecha os vãos.** Cada tira é rígida e acompanha o duto: a folga cresce no extradorso e diminui no intradorso. O programa confere a folga em toda a volta e em todo o corte, e recusa a malha quando ela sai do que o intertravamento deixa,
  com o lugar e a folga. Isto é geometria, e não uma análise das forças nas camadas.
- **O número de camadas junto da parede** sai da folga do vão, e o que se pede na aba **Malha** não vale; um aviso o diz.
- **O que é recusado**, além da folga: um grão que não passa pelo vão, um corte curto demais para uma volta da carcaça e uma malha com mais de 20 milhões de faces na parede. A parede que recua (Seção 27) não se calcula com a carcaça exata.

**Os desenhos.** O corte pelo eixo abre no lugar do alvo, e a roda do mouse aproxima até as células dentro dos vãos (Figura 91); com o escoamento simulado, os campos aparecem em cores nele (Figura 92) e na seção (Figura 93).
A vista 3D da parede abre por dentro, sem a metade que ficaria à frente (Figura 94, já aproximada do pico).

**Como ler a seção.** O plano da seção atravessa a hélice da tira: dar a volta no desenho é andar ao longo do perfil dela, e com uma tira só uma volta inteira é um passo da carcaça. Por isso o vão não é um anel: abre de um lado do duto, fecha do outro,
e onde a tira volta aparece um degrau, que é a dobra do gancho. O vão acaba numa ponta fina, atrás do gancho.

A linha vermelha é a parede exata do alvo, e em cinzento está o metal da tira, na seção e no corte pelo eixo. O metal não está na malha e não entra em conta nenhuma: serve para ler o desenho. Os braços dos ganchos só aparecem com a largura da tira dada.
Perto das duas pontas do corte, onde a parede passa do furo liso à carcaça, o metal não aparece.

![Figura 91 — A malha da Preparação de CFD 6, cortada pelo eixo, em volta de duas tiras](../capturas/pt/cfd_carcaca_malha_corte.png)

![Figura 92 — A velocidade na Preparação de CFD 6, cortada pelo eixo](../capturas/pt/cfd_carcaca_campo_velocidade.png)

![Figura 93 — A velocidade na seção do meio do alvo da Preparação de CFD 6, com o metal da tira](../capturas/pt/cfd_carcaca_campo_secao.png)

![Figura 94 — A erosão nas tiras da Preparação de CFD 6, em volta do ponto 1](../capturas/pt/cfd_carcaca_mapa_erosao.png)

**Os resultados**

- **Conferência**: o menor e o maior passo no corte, a menor e a maior folga, a largura do vão no fundo e quantas tiras há no alvo.
- **Escoamento**: o fator de atrito da carcaça, pela queda de pressão entre duas tiras do trecho antes do alvo, ao lado do de um tubo com a rugosidade da regra prática, o diâmetro interno dividido por 250. A diferença não é um erro: a regra é a mesma
  para qualquer forma de tira. O y⁺ é o da face de dentro das tiras.
- **Erosão**: a parte da tira em que está cada ponto de maior erosão e, em **Erosão: cada parte** (Figura 95), a perda em cada uma: o **gancho**, a **face de dentro**, a **dobra para a alma**, a **alma** e o **fundo do vão**.
- **O fator de geometria da carcaça pelo CFD**: a análise de erosão de um flexível é o modelo da curva vezes um fator, de pelo menos 2, pela borda da tira. O programa divide a maior erosão do CFD nas tiras do alvo pelo modelo sem esse fator. O número
  depende do disco em que a erosão se mede, porque ela se junta na borda da tira, e por isso saem dois: **o do disco de um décimo do diâmetro** é o que se compara com o modelo da curva e com o fator da análise de erosão; o do disco pequeno da tira diz quanto a borda perde. Os dois levam
  também a diferença entre o CFD e o modelo de curva num furo liso; para a separar, faça outra análise de CFD do mesmo duto sem a carcaça exata.
- **O ponto de maior erosão pode cair numa tira logo depois do alvo**, porque a carcaça vai pelo corte inteiro. Um aviso o diz: a perda em cada parte e os dois fatores contam só o alvo.
- **Com o disco pequeno da tira caem poucos grãos em cada lugar.** Se o pico não assenta, aumente as partículas por rodada na aba **Areia**.
- **O relatório** (Seção 25) traz, além do mapa inteiro, o mapa em volta do ponto 1: com o alvo todo na figura, cada tira é um risco.

![Figura 95 — A erosão em cada parte da tira na Preparação de CFD 6](../figuras/pt/grafico_cfd_carcaca_partes.svg)

**No exemplo**, a folga vai de 2.501 a 3.499 mm, e o fator de atrito pela queda de pressão é de 0.0347, contra 0.0284 da regra prática. O pico está na volta do gancho, 0.7 mm depois do fim da curva: 0.772 mm/ton, com erro de 4.3 %, no disco de 1.837 mm da tira. Dele, 98 % é de grãos que já tinham batido no alvo: depende do modelo de ricochete, e o programa avisa. Com o de Forder o pico vai a 1.001 mm/ton.
No alvo são 0.756 mm/ton nesse disco e, no de um décimo do diâmetro, 0.315, 2.56 vezes os 0.123 que o modelo da curva dá sem o fator: é esse o número que se põe ao lado do 2 da análise de erosão. Com o ricochete de Forder, são 3.16 vezes. O mesmo CFD com um furo liso dá 0.129 mm/ton.

## Anexo A (informativo) Avisos e erros

Todo aviso (**Aviso**: a conta segue) e todo erro (**Erro**: a conta para, ou o arquivo não abre) que o programa pode
escrever, pela chave interna, na ordem das chaves, estão na Tabela A.1. Os campos entre chaves (`{valor}`, `{nome}`…)
são trocados pelos números e nomes do caso. A tabela é gerada do próprio programa
(`scripts/manual_figuras.py mensagens --lingua pt`) e a régua `tests/unit/test_manuais.py` confere que ela é a dos
textos da tela.

*Tabela gerada por `python scripts/manual_figuras.py mensagens --lingua pt`: não editar à mão.*

Tabela A.1 — Os avisos e os erros da tela, pela chave

| Chave | Texto na tela |
|---|---|
| `aviso.agente_so_aco_usuario` | Para {agente}, só há orientação sobre aço: confira se o material do usuário é um aço. |
| `aviso.camada.espessura_fitas` | A espessura da camada {camada} ({espessura} mm) não é a das fitas dela, que vão de {minimo} mm, com uma em cada ply, a {maximo} mm, com as voltas empilhadas. |
| `aviso.camada.mesmo_sentido` | As armaduras de tração das camadas {dentro} e {fora} enrolam-se para o mesmo lado. Elas costumam ir cruzadas, para a tração não torcer o duto: confira o sentido. |
| `aviso.camada.recusada` | Os dados da camada {camada} não batem, e ela foi desenhada só com a espessura. {erro} |
| `aviso.camada.tira_base` | A tira da carcaça tem {tira} mm nos dados da camada {camada} e {base} mm na análise de erosão base, de onde sai a erosão tolerável. Confira qual está certa. |
| `aviso.cfd.alem_da_curva` | O ângulo de impacto do modelo ({alfa}°) é maior que a deflexão da curva: uma partícula que segue reta passa da curva e bate no tubo depois dela. O lugar do impacto foi posto no fim da curva. |
| `aviso.cfd.areia_carga` | A areia pesa {parte} % do fluido. Com essa carga os grãos também batem uns nos outros, e a conta não inclui isso: o pico dela tende a sair maior que o real. |
| `aviso.cfd.areia_dentro` | {n} partículas ({parte} %) ainda não tinham saído do tubo no fim da conta. Os choques que elas dariam não estão na erosão. |
| `aviso.cfd.areia_escoamento` | O escoamento em que as partículas andaram não convergiu: a erosão vale tanto quanto ele. Continue a simulação do escoamento e calcule a erosão de novo. |
| `aviso.cfd.areia_nao_assentou` | O pico da erosão não assentou: com {n} partículas, o erro estatístico dele é {erro} %, e o limite é {maximo} %; ou metade das partículas ainda dá outro pico. Continue a conta. |
| `aviso.cfd.areia_no_fundo` | {parte} % das partículas chegam ao alvo pelo fundo do tubo, a {v} m/s, com o fluido a {u} m/s. O que elas gastam ali depende de quanto o ricochete as levanta da parede, e a areia que só raspa não conta na erosão: a conta pode dar várias vezes menos que um ensaio. Compare-a com a do modelo empírico, com outro modelo de ricochete e com a aspereza da sua parede. |
| `aviso.cfd.atrito` | O fator de atrito calculado no trecho de entrada ({calculado}) está a {desvio} % do de um tubo longo ({tubo}), mais que os {maximo} % aceitos: a malha junto à parede não serve, ou a conta ainda não convergiu. |
| `aviso.cfd.carcaca_camadas` | Com a carcaça exata, o número de camadas junto da parede sai da folga do vão, e as {n} pedidas não valem. |
| `aviso.cfd.choke_janela` | A janela em que a areia anda dura {janela} D/U. Num choke o escoamento muda devagar: no do projeto de exemplo, o pico da erosão de uma janela de 100 D/U chegou a quase 1.5 vez o de outra, mais do que o erro entre os pedaços de uma janela diz. Use uma de {longa} D/U, na página No tempo. Até com ela o pico pode errar uns 10 %. |
| `aviso.cfd.choke_quebra` | Um grão que passa por um choke pode quebrar, e os pedaços gastam menos cada um. A conta não tem isso: cada grão atravessa o corte inteiro com o tamanho da entrada. |
| `aviso.cfd.compressivel_sem_gas` | O fluido da análise de base não tem gás: a densidade dele não muda, e a simulação a trata como constante. |
| `aviso.cfd.densidade` | A diferença de pressão calculada mudaria a densidade do fluido em {valor} %, mais que os {maximo} % aceitos: a simulação a trata como constante. Na página Escoamento há a opção em que ela muda. |
| `aviso.cfd.disco_na_haste` | O disco da média ({disco} mm) é mais largo que a haste da sonda ({haste} mm): o pico junta paredes dos dois lados dela e pode sair menor. A média na face da ponta não depende do disco. |
| `aviso.cfd.disco_na_tira` | O disco da erosão tem {disco} mm, e a volta da tira que recebe o escoamento cabe num de {volta} mm: a média apanha também a parede ao lado, e o pico fica abaixo do que ele é ali. |
| `aviso.cfd.energia` | Num lugar da malha, o fluido tem {vezes} vezes a energia com que entrou, a {velocidade} m/s. Sem uma bomba, nenhum fluido a ganha: é um erro da simulação, e o escoamento e a erosão perto dali não são de confiança. Veja se ela convergiu; se sim, refine a malha, na página Malha, e simule de novo. |
| `aviso.cfd.estudo_malha_nao_inteiro` | No estudo de malha, o escoamento não convergiu ou o pico não assentou na(s) malha(s) {malhas}, contadas da mais fina: a comparação vale menos. |
| `aviso.cfd.estudo_malha_parcial` | O estudo de malha está pela metade, com {n} malha(s) das três. |
| `aviso.cfd.extensao_jusante` | A linha acaba antes da saída do corte: {valor} m de tubo reto foram acrescentados depois dela. |
| `aviso.cfd.extensao_montante` | A linha começa depois da entrada do corte: {valor} m de tubo reto foram acrescentados antes dela. |
| `aviso.cfd.fora_perto` | {componente} (nó {n}) ficou de fora, {distancia} m antes da entrada, mais perto que o comprimento de entrada de um escoamento turbulento ({l_h} m). A entrada dá o escoamento de um tubo reto longo, sem a perturbação desse componente. Com {traz} D a montante, ele entra no corte. |
| `aviso.cfd.isolado` | A base é um componente sozinho: o que vem antes e depois dele na linha não é conhecido. O corte usa tubo reto dos dois lados. |
| `aviso.cfd.janela_curta` | O pico muda cerca de {erro} % com o pedaço do escoamento no tempo em que as partículas andam, mais que os {maximo} % pedidos. Mais partículas não mudam isso: aumente a janela, na página No tempo, continue a simulação e refaça a erosão. |
| `aviso.cfd.jusante_alongado` | O corte ficou {mais} m mais comprido a jusante: nenhum componente pode ser cortado no meio, e o último precisa do comprimento a jusante inteiro depois dele. |
| `aviso.cfd.jusante_curto` | O comprimento a jusante informado ({valor} m) é menor que o mínimo ({minimo} m): a saída pode mexer no escoamento do alvo. |
| `aviso.cfd.laminar_re_alto` | O número de Reynolds chega a {re} e o modelo escolhido é o laminar: acima de {maximo} o escoamento num tubo deixa de ser laminar. |
| `aviso.cfd.mach` | O número de Mach da mistura chega a {mach}, acima de {maximo}: a densidade do fluido muda ao longo do escoamento, e a simulação a trata como constante. Na página Escoamento há a opção em que ela muda. |
| `aviso.cfd.malha_64_bits` | A malha tem {n} milhões de células: ela só abre num solver com índices de 64 bits. |
| `aviso.cfd.malha_aspecto` | As células foram encurtadas ao longo do tubo: na parede, elas têm no máximo {maior} mm, {razao} vezes a altura da primeira. Mais compridas, o verificador do solver reprovaria a malha. |
| `aviso.cfd.malha_aspecto_volta` | As faces da parede medem até {face} mm em volta do tubo, {razao} vezes a altura da primeira célula, e o verificador não acusa isso. Acima de {maximo} vezes o resultado pode não ser físico: diminua as faces do alvo ou aumente a primeira célula. |
| `aviso.cfd.malha_grao` | A primeira célula ({h} µm) e o grão ({d} µm) são da mesma ordem de grandeza: a razão é {razao}. Com isso o resultado pode não ser físico. A célula sai dessa faixa com y⁺ acima de {acima} ou abaixo de {abaixo}. Compare malhas com alturas diferentes. |
| `aviso.cfd.malha_grao_sem_teto` | A primeira célula ({h} µm) e o grão ({d} µm) são da mesma ordem de grandeza: a razão é {razao}. Com isso o resultado pode não ser físico. A célula só sairia dessa faixa com y⁺ acima de {acima}, além do fim da região logarítmica ({teto}), ou abaixo de {abaixo}. Compare malhas com alturas diferentes. |
| `aviso.cfd.malha_grao_sem_y` | A primeira célula ({h} µm) e o grão ({d} µm) são da mesma ordem de grandeza: a razão é {razao}. Com isso o resultado pode não ser físico. Compare malhas com alturas diferentes. |
| `aviso.cfd.malha_lisa` | A malha é a de um furo liso com o diâmetro interno D: as ondas da carcaça do duto flexível não estão nela. |
| `aviso.cfd.malha_nao_converge` | O estudo de malha não mostra o pico indo para um valor: a diferença entre as malhas é {dispersao} %. Refine a malha e repita, ou use essa diferença como a incerteza. |
| `aviso.cfd.malha_re_alto` | O número de Reynolds ({re}) passa de {maximo}, o maior dos ensaios da correlação de atrito: o y⁺ é uma extrapolação. |
| `aviso.cfd.malha_sem_log` | Neste escoamento a região logarítmica acaba em y⁺ = {teto}, antes de {minimo}, onde ela começa: nenhuma primeira célula serve à lei de parede. |
| `aviso.cfd.malha_simetria` | As curvas do corte não estão todas no mesmo plano: a malha é simétrica em relação ao plano da curva do alvo e fica girada até {angulo}° em relação ao de outra. |
| `aviso.cfd.malha_simetria_te` | Um tê e uma curva do corte não estão no mesmo plano: a malha é simétrica em relação ao plano do tê e fica girada até {angulo}° em relação ao da curva. |
| `aviso.cfd.malha_y_alto` | O y⁺ da primeira célula ({valor}) passa de {teto}: no lugar mais estreito a região logarítmica acaba antes dela, e a lei de parede não vale. |
| `aviso.cfd.malha_y_baixo` | O y⁺ da primeira célula ({valor}) é menor que {minimo}: ela fica antes da região logarítmica, onde a lei de parede não vale. |
| `aviso.cfd.massa_molar` | Com esta pressão e esta temperatura, a densidade do gás da análise de base dá uma massa molar sobre o fator de compressibilidade de {valor} kg/kmol. Num gás natural ela fica entre {minimo} e {maximo}: confira a pressão, a temperatura e a densidade do gás. |
| `aviso.cfd.montante_alongado` | O corte ficou {mais} m mais comprido a montante: nenhum componente pode ser cortado no meio, e a reciclagem precisa de {reto} m de tubo reto na entrada, sem componente. |
| `aviso.cfd.montante_curto` | O comprimento a montante informado ({valor} m) é menor que o mínimo ({minimo} m): o escoamento ou a areia podem chegar ao alvo sem estar prontos. |
| `aviso.cfd.nao_assentou` | O escoamento não assentou: nas últimas {janela} iterações, a queda de pressão ainda variou {pressao} % e a tensão média no alvo, {tensao} %. Os números e os desenhos são os da última iteração, e a seguinte daria outros. Continue a simulação. Se a variação não cair, o próprio escoamento pode oscilar, como num tê de perna cega curta, e uma simulação permanente não o representa. |
| `aviso.cfd.perto_do_som` | O número de Mach chega a {mach} só com o atrito da parede, e nesse lugar a vazão poderia crescer no máximo {folga} %. As curvas, os tês e as quinas gastam parte dessa folga, e a vazão pode não passar. |
| `aviso.cfd.perto_do_som_choke` | Com o jato a encher as janelas abertas do choke, a vazão poderia crescer {folga} % até o gás chegar nelas à velocidade do som. O jato aperta depois da quina e pode encher só {cheio} % delas: há o risco de a vazão não passar, ou de haver ali um lugar mais rápido que o som, que a simulação não descreve bem. |
| `aviso.cfd.peso_do_fluido` | O peso do fluido mudaria a densidade dele em {valor} % entre o ponto mais baixo e o mais alto do corte, mais que os {maximo} % aceitos, e a simulação não o conta. Um corte mais curto na vertical diminui essa diferença. |
| `aviso.cfd.pico_fora` | O ponto de maior erosão está fora do alvo, a {s} m da entrada, onde a malha é mais grossa. Faça uma análise com o alvo nesse lugar. |
| `aviso.cfd.pico_fora_na_tira` | O ponto de maior erosão está fora do alvo, a {s} m da entrada. A malha das tiras é a mesma ali. O fator de geometria e a perda em cada parte da tira contam só o alvo. |
| `aviso.cfd.pressao_da_entrada` | A pressão na entrada ficou {desvio} % longe da pedida, mais que {maximo} %: continue a simulação. |
| `aviso.cfd.raio_do_perfil` | A conta da base usa o MBR de projeto ({mbr} m) na linha inteira; a geometria cortada segue a curva do perfil, com raio de {r} m no alvo. |
| `aviso.cfd.re_baixo` | O número de Reynolds do tubo ({valor}) está abaixo de {minimo}: o escoamento não é turbulento de todo, e o comprimento de entrada usado para comparar não vale. |
| `aviso.cfd.recuo_cova_rasa` | A malha é grossa para a cova: ela só mostra {parte} % da maior profundidade, e as outras etapas calcularam o escoamento numa cova mais rasa que a da conta. Diminua o tamanho das células do alvo, na página Malha. |
| `aviso.cfd.recuo_etapas` | A taxa muda muito de uma etapa para a outra: com etapas mais curtas, a profundidade final mudaria cerca de {erro} %, mais que os {maximo} % que o programa aceita sem avisar. Peça mais etapas ou um recuo menor em cada uma. |
| `aviso.cfd.recuo_nao_assentou` | O pico da erosão não assentou na(s) etapa(s) {etapas} da parede que recua: dali em diante, a cova tem mais do acaso das partículas. Aumente o máximo de rodadas, na página Areia. |
| `aviso.cfd.recuo_nao_convergiu` | O escoamento não convergiu na(s) etapa(s) {etapas} da parede que recua: dali em diante, a cova vale tanto quanto ele. |
| `aviso.cfd.recuo_uma_etapa` | A conta da parede que recua tem uma etapa só: ela gasta a parede com a taxa da forma de projeto e não diz se a cova muda essa taxa. Peça mais etapas. |
| `aviso.cfd.refluxo` | O fluido volta pela saída: {parte} % da vazão. A saída está perto demais do que perturba o escoamento. Aumente o comprimento a jusante ou deixe o programa alongá-lo, na página Escoamento. |
| `aviso.cfd.restituicao` | As restituições são {normal} perpendicular à parede e {paralela} ao longo dela. A referência de cálculo recomenda de {de} a {ate} e {referencia}. |
| `aviso.cfd.reto_entrada` | O riser é curvo: {valor} m de tubo reto, tangente a ele, foram acrescentados na entrada, para a reciclagem. |
| `aviso.cfd.ricochetes` | {parte} % da erosão do pico vêm de partículas que já tinham batido no alvo. O ricochete pesa aí tanto quanto o material: de um modelo para outro o pico pode mudar duas vezes ou mais. Confira quanto ele muda com outro modelo de ricochete. |
| `aviso.cfd.sem_estudo_malha` | Falta o estudo de malha. Sem ele não se sabe quanto a erosão depende da malha, e a referência de cálculo o diz indispensável. |
| `aviso.cfd.sem_fluido` | Este escoamento não se simula. {motivo} O corte e os comprimentos continuam valendo. |
| `aviso.cfd.sem_mach` | Não se sabe se a densidade do fluido pode ser tratada como constante, porque falta a pressão. Informe-a na página Escoamento. |
| `aviso.cfd.sem_malha` | Esta geometria não tem malha. {motivo} O corte e os comprimentos continuam valendo. |
| `aviso.cfd.som_no_choke` | O gás chegaria à velocidade do som nas janelas ou no furo do choke: com esta pressão na entrada, a vazão não deve passar. Confira a pressão, a vazão e a abertura do obturador. |
| `aviso.cfd.som_no_corte` | O gás chegaria à velocidade do som a {s} m da entrada do corte, que tem {comprimento} m, só com o atrito da parede: com esta pressão na entrada, a vazão não deve passar. Confira a pressão, a vazão e os diâmetros. |
| `aviso.cfd.tempo_comeco` | O começo que nunca conta dura {comeco} D/U, e o fluido leva {passagem} D/U para atravessar a geometria: quando as médias começam a contar, perto da saída ainda há do escoamento de partida. Aumente esse começo, na página No tempo. |
| `aviso.cfd.tempo_courant` | O maior número de Courant é {courant}: acima de {maximo}, a pressão pode cair, nas células finas, a valores que não existem, com jatos que nenhum fluido faz, ou a simulação divergir depois de muito tempo de cálculo. Baixe-o, na página No tempo. |
| `aviso.cfd.tempo_energia` | No tempo, há um instante e um lugar da malha em que o fluido tem {vezes} vezes a energia com que entrou, a {velocidade} m/s. Sem uma bomba, nenhum fluido a ganha: é um erro da simulação, que aparece quando o passo é grande demais para as células finas, e a erosão dos grãos que passam ali não é de confiança. Baixe o maior número de Courant, na página No tempo, e simule de novo. |
| `aviso.cfd.tempo_janela` | A janela em que a areia anda não representa bem o escoamento: nela, a queda de pressão média está a {pressao} % da média inteira, e a tensão no alvo, a {tensao} %, mais que os {maximo} % pedidos. Ele alterna mais devagar do que a janela dura. Aumente-a, na página No tempo, e continue a simulação. |
| `aviso.cfd.tempo_janela_curta` | A janela em que a areia anda dura {janela} D/U, e o fluido leva {passagem} D/U para atravessar a geometria. As oscilações mais lentas do escoamento podem durar tanto quanto isso, e a erosão seria a de um momento, e não a média. Aumente a janela, na página No tempo: o valor de início é {inicio} D/U. |
| `aviso.cfd.tempo_nao_assentou` | As médias do escoamento no tempo não assentaram: o erro é de {pressao} % na queda de pressão e de {tensao} % na tensão no alvo, para no máximo {maximo} %, ou o começo ainda não passou. Continue a simulação, na página No tempo. |
| `aviso.cfd.tempo_pressao` | No tempo, a pressão média na entrada ficou {desvio} % longe da pedida, mais que {maximo} %: a densidade e a vazão em massa também ficaram. Continue a simulação com uma duração maior. |
| `aviso.cfd.tempo_pressao_cortada` | No tempo, a simulação teve de cortar a pressão em algum lugar da malha, em {parte} % do tempo que conta: ali ela saiu da faixa que a simulação aceita, e o escoamento e a erosão desses instantes não são de confiança. Baixe o maior número de Courant, na página No tempo, e simule de novo. |
| `aviso.cfd.tempo_refluxo` | No tempo, o fluido volta pela saída: {parte} % da vazão, em média. A saída está perto demais do que perturba o escoamento. Aumente o comprimento a jusante, na página Comprimentos. |
| `aviso.cfd.transonico` | O número de Mach chega a {mach}: há um lugar em que o gás passa da velocidade do som, e a volta dele a uma velocidade menor é um choque, que a malha espalha por algumas células. |
| `aviso.cfd.turbulento_re_baixo` | O número de Reynolds desce a {re} e o modelo é o turbulento: abaixo de {minimo} a turbulência ainda não está desenvolvida, e nem ele nem o laminar descreve bem o escoamento. |
| `aviso.cfd.y_calculado_alto` | O y⁺ médio calculado na parede do alvo ({valor}) passa de {teto}, onde a região logarítmica acaba no lugar mais estreito. Diminua a altura da primeira célula. |
| `aviso.cfd.y_calculado_baixo` | O y⁺ médio calculado na parede do alvo ({valor}) é menor que {minimo}: a primeira célula fica antes da região logarítmica. Aumente a altura dela. |
| `aviso.choke_exemplo` | A orientação de abertura do choke é um exemplo; ajuste-a às recomendações do fabricante do choke. |
| `aviso.choke_incerteza` | O modelo da galeria de choke não é mais preciso que um fator ±{fator!r} na taxa de erosão prevista. |
| `aviso.choke_vc_fora` | Velocidade de estrangulamento {valor!r} m/s acima da tabela de orientação ({maximo!r} m/s). |
| `aviso.curva_correcao_grao` | A correção do tamanho do grão divide a erosão desta curva por {reducao!r}, como se a areia acompanhasse o fluido. Aqui um grão anda {parada_d!r} diâmetros antes de parar no fluido, e por isso bate na curva. Em ensaios publicados com ar e areia nesta condição, a erosão medida foi de 13 a 65 vezes a desta fórmula: o número mostrado pode estar muito abaixo do real. |
| `aviso.diagnostico.nenhuma_explica_todos` | Nenhuma causa explica sozinha todos os sintomas marcados: pode haver mais de uma falha. |
| `aviso.diagnostico.vazoes_opostas` | Vazão menor e vazão maior que a calculada estão marcadas juntas: são sintomas opostos. Confira se são da mesma abertura e da mesma época. |
| `aviso.ensaio.n_nao_positivo` | O expoente ajustado é n = {n!r}: a perda não cresce com a velocidade. Confira os dados do ensaio. |
| `aviso.ensaio.perda_alta` | A maior perda é {valor!r} kg/kg, acima de {maximo!r} kg/kg: o material perdeu mais massa que a areia que o atingiu. Confira a unidade dos dados (1 mg/g = 0.001 kg/kg). |
| `aviso.ensaio.poucas_velocidades` | O ajuste usa {n} velocidades de impacto; o recomendado é pelo menos {minimo}. |
| `aviso.equacao_de_aco` | A equação deste componente é a de um tubo de aço e não usa o K do material. Com «{material}», o número mostrado continua o do aço. À velocidade desta conta, a perda desse material é a de um aço. |
| `aviso.equacao_de_aco_alta` | A equação deste componente é a de um tubo de aço e não usa o K do material. Com «{material}», o número mostrado continua o do aço. Com o mesmo impacto, à velocidade desta conta, esse material perde menos espessura que o aço: a erosão esperada é menor que a mostrada. |
| `aviso.equacao_de_aco_baixa` | A equação deste componente é a de um tubo de aço e não usa o K do material. Com «{material}», o número mostrado continua o do aço. Com o mesmo impacto, à velocidade desta conta, esse material perde mais espessura que o aço: a erosão esperada é maior que a mostrada. |
| `aviso.equacao_de_aco_fragil` | A equação deste componente é a de um tubo de aço e não usa o K do material. Com «{material}», o número mostrado continua o do aço. A perda de um material frágil muda com o ângulo do impacto de outro modo, e a equação não dá esse ângulo: o programa não diz para que lado o número erra. |
| `aviso.equacao_de_aco_usuario` | A equação deste componente é a de um tubo de aço e não usa o K do material: o número mostrado é o do aço. Confira se o material do usuário é um aço: se não é, o programa não diz para que lado o número erra. |
| `aviso.equacao_de_quartzo_alta` | A equação deste componente é a da areia de quartzo e não usa o K do agente. Com {agente}, o aço erode menos que com quartzo (K = {k!r}, contra {k_quartzo!r}): num tubo de aço, a erosão esperada é menor que a mostrada. |
| `aviso.equacao_de_quartzo_baixa` | A equação deste componente é a da areia de quartzo e não usa o K do agente. Com {agente}, o aço erode mais que com quartzo (K = {k!r}, contra {k_quartzo!r}): num tubo de aço, a erosão esperada é maior que a mostrada. |
| `aviso.flexivel_r_maximo` | Raio de curvatura de {valor!r} diâmetros acima de {maximo!r}: o modelo de curva não se aplica ao duto flexível. |
| `aviso.fora_tabela_4_1` | O parâmetro {param} ({valor!r} {unidade}) está fora da faixa de aplicação do modelo [{minimo!r}, {maximo!r}] {unidade}. |
| `aviso.gestao.acima` | A areia da análise base, {atual!r} ton/ano, passa da aceitável, {aceitavel!r} ton/ano. |
| `aviso.gestao.acima_das_classes` | A velocidade de {valor!r} m/s passa da última classe de serviço erosivo ({maximo!r} m/s). |
| `aviso.gestao.areia_sem_monitoramento` | A areia aceitável só vale se a areia produzida for medida de forma contínua, e esta salvaguarda não está marcada. |
| `aviso.gestao.carcaca_acima` | A sobre-espessura de erosão de {valor!r} mm passa da erosão tolerável da carcaça, {toleravel!r} mm pela espessura da fita da análise base: a areia aceitável sai alta demais. Use a tolerável, a não ser que o fabricante dê outra. |
| `aviso.gestao.carcaca_sem_fita` | A análise base não traz a espessura da fita da carcaça, e a sobre-espessura não foi conferida. Sem um valor do fabricante, ela não deve passar de {fracao!r} vez a espessura da fita. |
| `aviso.gestao.classe_sem_monitoramento` | Nesta classe de serviço erosivo a erosão tem de ser medida de forma contínua, e esta salvaguarda não está marcada. |
| `aviso.gestao.e_adm_pequena` | A sobre-espessura de erosão de {valor!r} mm é menor que {minimo!r} mm, a menor recomendada para tubulação de aço (a medida de espessura não é mais precisa que isso). |
| `aviso.gestao.fabricante` | A sobre-espessura de erosão do componente {componente} tem de vir do fabricante ou de um critério de integridade próprio. |
| `aviso.gestao.reducao_sem_salvaguarda` | O nível de risco baixa com as salvaguardas, mas nenhuma está marcada. |
| `aviso.gestao.risco_alto` | Risco alto: o sistema não deve operar assim sem mudar o projeto ou os procedimentos, ou sem mais salvaguardas. |
| `aviso.gestao.risco_incoerente` | O nível de risco com as salvaguardas está maior que o sem elas: confira as respostas. |
| `aviso.gestao.risco_medio` | Risco médio: avalie mais medição ou mais salvaguardas, até onde for razoável. |
| `aviso.gestao.sem_capacidade` | A capacidade de tratar a areia não foi informada: só a erosão limita a areia aceitável. |
| `aviso.gestao.solda_face` | A erosão na face da solda arredonda a solda e em geral não limita a linha: confira também o lado a jusante da solda e o componente mais crítico. |
| `aviso.material.angulo` | O K do material do usuário tem de ser o do ângulo em que F(α) = 1 (perto de 35° num material dúctil). Um K medido a 90° dá uma erosão 40 % mais baixa que a certa. |
| `aviso.material.angulo_fragil` | O K do material do usuário tem de ser o do ângulo em que F(α) = 1 (90° num material frágil). Um K medido a 30° dá um terço da erosão certa. |
| `aviso.material.fora_do_ensaio` | A velocidade de impacto {u_p!r} m/s está fora das velocidades do ensaio do material ({inicio!r} a {fim!r} m/s): a perda nela é uma extrapolação do ajuste. |
| `aviso.modelo_so_aco` | Este modelo foi estabelecido para aço; o material «{material}» está fora da base dele. |
| `aviso.modelo_so_aco_usuario` | Este modelo foi estabelecido para aço: confira se o material do usuário é um aço. |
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
| `aviso.sonda_inversa.f_conservador` | A análise base usa F(α) = 1, conservador para a erosão, mas não para a areia deduzida: ela sai {deduzida!r} ton/ano. Com o F(α) da curva, {f!r}, a mesma perda medida dá {da_curva!r} ton/ano. Desmarque o F(α) = 1 na análise base. |
| `aviso.sonda_inversa_v_baixa` | Velocidade de escoamento {valor!r} m/s abaixo de {minimo!r} m/s: a vazão de areia pela leitura da sonda não deve ser usada. |
| `erro.agente_desconhecido` | Agente erosivo desconhecido: {chave}. |
| `erro.agente_sem_dado_para_material` | Não há orientação para {agente} sobre {material}: a prática recomendada só a dá para aço. |
| `erro.analise.campo_faltando` | Falta a entrada "{campo}". |
| `erro.analise.entradas` | As entradas guardadas têm o tipo errado ({tipo}). |
| `erro.analise.opcao` | A entrada "{campo}" tem um valor desconhecido ("{valor}"). |
| `erro.analise.opcao_repetida` | A entrada "{campo}" tem um valor repetido. |
| `erro.base.nao_calculada` | A análise base não está calculada: recalcule-a (ou corrija as entradas dela). |
| `erro.base.sem_base` | Escolha a análise base. |
| `erro.base.tipo` | A base tem de ser uma análise de erosão do projeto. |
| `erro.base.uma_so` | A análise tem de depender de exatamente uma análise base (depende de {n}). |
| `erro.black_oil_sem_oleo` | O modelo black oil precisa de óleo (corte de água abaixo de 1). |
| `erro.caixa.faixa` | {campo} "{texto}" está fora da faixa que o campo aceita, de {minimo} a {maximo}. |
| `erro.caixa.numero` | {campo} "{texto}" não é um número (use ponto decimal, sem separador de milhar). |
| `erro.camada.aba` | Camada {camada}: as abas de dois perfis vizinhos ficam uma sobre a outra, e com {aba} mm cada uma não cabem na altura da camada: o máximo é {maximo} mm. |
| `erro.camada.angulo_avanco` | Camada {camada}: o ângulo ({angulo}°) e o avanço ({avanco} mm) não são da mesma hélice, que com esse avanço faria {outro}°. Informe só um, ou corrija o que está errado. |
| `erro.camada.angulo_largura` | Camada {camada}: o ângulo ({angulo}°) não é o que a largura e o espaço entre as voltas dão neste diâmetro, {outro}°. Informe só um, ou corrija o que está errado. |
| `erro.camada.fora` | Camada {camada}, {param}: {valor} está fora do que se aceita, de {minimo} a {maximo}. |
| `erro.camada.nao_cabem` | Camada {camada}: {n} de {largura} mm de largura não cabem lado a lado na volta, em que cada um tem {vao} mm. |
| `erro.camada.sobreposicao` | Camada {camada}: a sobreposição ({sobreposicao} mm) tem de ser menor que a largura da fita ({largura} mm). |
| `erro.camada.subcamadas` | Camada {camada}: as subcamadas somam {soma} mm, e a camada tem {espessura} mm. |
| `erro.camada.texto` | {param}: "{texto}" não é um número (use ponto decimal, sem separador de milhar). |
| `erro.camada.tira_altura` | A carcaça tem {altura} mm de altura, e o perfil dela precisa de pelo menos {minimo} mm: a tira passa por ela quatro vezes, e o gancho dobra dentro dela. |
| `erro.camada.tira_dobras` | As duas dobras da alma não cabem na altura da carcaça, {altura} mm: com estes raios e este ângulo ela teria de ter pelo menos {minimo} mm. |
| `erro.camada.tira_encosta` | A folga mínima da carcaça ({folga} mm) é menor que a do gancho encostado na alma, {minimo} mm: as duas tiras entrariam uma na outra. |
| `erro.camada.tira_folgas` | A folga nominal da carcaça ({folga} mm) tem de estar entre a mínima ({minimo} mm) e a máxima ({maximo} mm). |
| `erro.camada.tira_largura` | A tira tem {largura} mm de largura, e este perfil gasta pelo menos {minimo} mm dela. |
| `erro.camada.tira_passo` | Com esta folga e estas dobras, o passo da carcaça tem de ser de pelo menos {minimo} mm, e é de {passo} mm. |
| `erro.camada.trespasse` | Camada {camada}: com esta largura, esta folga e este ângulo, o trespasse das abas daria {trespasse} mm, e tem de ser maior que zero e no máximo {maximo} mm, a metade da largura. |
| `erro.camada.valor` | Camada {camada}, {param}: valor inválido ({valor!r}). |
| `erro.caso_chave_desconhecida` | Campo(s) desconhecido(s) no caso: {chaves}. |
| `erro.catenaria.altura` | A altura do topo acima do fundo tem de ser maior que zero (veio {valor!r} m). |
| `erro.catenaria.angulo` | O ângulo do topo com a vertical tem de estar entre 0° e 90°, sem os dois (veio {valor!r}°). |
| `erro.catenaria.passo` | O espaçamento dos pontos tem de ser maior que zero (veio {valor!r} m). |
| `erro.catenaria.pontos_demais` | Este espaçamento dá {n} pontos, mais que {maximo}: use um espaçamento maior. |
| `erro.cfd.alvo_sumiu` | O ponto quente escolhido ({componente}, posição {n}) não está mais na base: escolha outro. |
| `erro.cfd.arquivo_do_solver` | O arquivo {arquivo} do solver não é o que o programa espera: {motivo} |
| `erro.cfd.base_tipo` | A base tem de ser uma análise de rota, de riser ou de erosão do projeto. |
| `erro.cfd.bashrc` | O arquivo etc/bashrc do solver em {pasta} não montou o ambiente: {motivo} |
| `erro.cfd.carcaca_curta` | O corte tem {comprimento} m, e a carcaça exata precisa de pelo menos {minimo} m. Alongue o trecho antes ou depois do alvo. |
| `erro.cfd.carcaca_distancia` | Lugar {n} da tabela do passo: a distância ({valor} m) passa de {maximo} m. |
| `erro.cfd.carcaca_faces` | A malha teria {n} milhões de faces na parede, e o máximo é {maximo} milhões. Confira o passo da carcaça e aumente o lado das faces nas tiras. |
| `erro.cfd.carcaca_falta` | Falta {param} (medidas da tira que faltam: {n}), e sem todas elas a carcaça exata não entra na malha. |
| `erro.cfd.carcaca_folga` | A {s} m do começo do alvo a folga entre duas tiras seria de {folga} mm, e o intertravamento só deixa de {minimo} a {maximo} mm. Confira o raio da curva, o passo ali e os limites da folga. |
| `erro.cfd.carcaca_grao` | O grão tem {d} µm, e o vão entre duas tiras só deixa passar um de até {maximo} µm: a conta das partículas não vale ali. |
| `erro.cfd.carcaca_ordem` | Lugar {n} da tabela do passo: a distância ({valor} m) tem de ser maior que a do lugar anterior ({anterior} m). |
| `erro.cfd.carcaca_passo` | Lugar {n} da tabela do passo: o passo ({valor} mm) tem de ser maior que zero e no máximo {maximo} mm. |
| `erro.cfd.carcaca_sem_dados` | Faltam a espessura e os dados da tira da carcaça. Informe-os na página "Carcaça", ou desligue a carcaça exata. |
| `erro.cfd.carcaca_sem_dados_no_riser` | A camada da carcaça da análise do riser não tem os dados da tira. Informe-os naquela análise, em "Dados da camada…", ou desligue a carcaça exata. |
| `erro.cfd.carcaca_sem_espessura` | Informe a espessura da camada da carcaça para guardar os dados dela. |
| `erro.cfd.carcaca_texto` | Lugar {n} da tabela do passo: "{texto}" não é um número. Use o ponto decimal. |
| `erro.cfd.carcaca_vao` | Com a folga de {folga} mm num passo de {passo} mm, a boca do vão entre duas tiras não deixa lugar para a malha. |
| `erro.cfd.choke_curso` | Com {valor} mm de abertura, o obturador passa do teto da galeria. A maior abertura é {maximo} mm. |
| `erro.cfd.choke_entrada` | A linha de entrada tem {d} mm e a galeria, {altura} mm de altura: a malha precisa de uma galeria de pelo menos {minimo} mm. |
| `erro.cfd.choke_entrada_larga` | A linha de entrada ({d} mm) tem de ser mais estreita que o corpo do choke ({corpo} mm). |
| `erro.cfd.choke_falta` | Falta {param} (medidas que faltam: {n}). Informe-as na página "Choke". |
| `erro.cfd.choke_fileiras_juntas` | A distância entre os centros de duas fileiras ({passo} mm) tem de ser de pelo menos {minimo} mm. |
| `erro.cfd.choke_folga_estreita` | Entre a gaiola e o corpo do choke há {folga} mm, e a malha só põe {n} células ali: ela precisa de pelo menos {minimo}. Diminua o y⁺ ou a altura da primeira célula, que tem {h} mm, ou o tamanho das células do alvo. |
| `erro.cfd.choke_fora_da_galeria` | As janelas ficam a {embaixo} mm do piso e a {em_cima} mm do teto da galeria, e a malha precisa de {minimo} mm. |
| `erro.cfd.choke_fresta` | Com {valor} mm de abertura, a borda do obturador para quase na borda das janelas da fileira {fileira}, e a fresta não cabe na malha. Use uma abertura de até {antes} mm ou de {depois} mm para cima. |
| `erro.cfd.choke_furo_curto` | O furo abaixo da galeria tem {valor} mm, e a malha precisa de pelo menos {minimo} mm. |
| `erro.cfd.choke_janela_h1` | A primeira célula das janelas ({h} mm) é alta demais para uma janela de {d} mm: o máximo é {maximo} mm. Diminua o y⁺ ou a altura da primeira célula. |
| `erro.cfd.choke_janela_larga` | O diâmetro de uma janela ({d} mm) tem de ser menor que o interno da gaiola ({furo} mm). |
| `erro.cfd.choke_janelas_juntas` | Com {n} janelas de {d} mm em cada fileira, sobram {sobra} mm de parede entre duas delas, por dentro da gaiola. A malha precisa de {minimo} mm. |
| `erro.cfd.choke_parede` | O diâmetro interno da gaiola ({furo} mm) tem de ser menor que o de fora ({gaiola} mm). |
| `erro.cfd.choke_quase_fechado` | Com {valor} mm de abertura, o choke está quase fechado: a fresta embaixo das janelas da primeira fileira não cabe na malha. Use uma abertura de {minimo} mm para cima. |
| `erro.cfd.choke_sem_linhas` | O programa não consegue traçar a malha da galeria com estas janelas. Afaste as janelas umas das outras ou diminua o tamanho das células do alvo. |
| `erro.cfd.compressivel_calor` | O calor específico da mistura a pressão constante, {cp} J/(kg·K), não passa do que a densidade do gás pede, {r} J/(kg·K): confira a densidade do gás, a pressão, a temperatura e os calores específicos. |
| `erro.cfd.compressivel_sem_pressao` | Falta a pressão na entrada: com a densidade que muda, informe-a na página Escoamento. |
| `erro.cfd.compressivel_sem_temperatura` | Falta a temperatura na entrada: com a densidade que muda, informe-a na página Escoamento. |
| `erro.cfd.cordao_alto` | Um cordão de solda de {h} mm fecha o tubo (D = {d} m): a altura tem de ser menor que metade de D. |
| `erro.cfd.disco` | Não se conseguiu ler ou gravar em {pasta}: {motivo} |
| `erro.cfd.divergiu` | O escoamento divergiu na iteração {iteracao}: os valores cresceram sem limite. Diminua a relaxação da pressão e da velocidade, na página Escoamento, e recomece. O texto do solver está em {log}. |
| `erro.cfd.divergiu_no_tempo` | O escoamento no tempo divergiu em {instante} s: os valores cresceram sem limite. Diminua o número de Courant ou aumente as voltas de cada passo, e recomece. O texto do solver está em {log}. |
| `erro.cfd.duas_sondas` | O corte tem duas sondas, nos nós {n} e {outro}, e a malha só faz uma. Diminua os comprimentos até sobrar uma. |
| `erro.cfd.entrada_sonica` | O fluido já entraria a {mach} vezes a velocidade do som: a vazão não passa por este tubo a esta pressão. |
| `erro.cfd.espaco` | O solver em {pasta} não aceita espaços nos caminhos, e o arquivo etc/controlDict dele não tem a chave que os permite: use pastas sem espaço no nome. |
| `erro.cfd.estudo_sem_erosao` | Numa das malhas do estudo as partículas não tiraram parede, e não há um pico para comparar. |
| `erro.cfd.falta_dll` | O programa {utilitario} do solver não abriu porque falta uma DLL, quase sempre a do MS-MPI. Veja Ferramentas → Ambiente de CFD… |
| `erro.cfd.garganta_sonica` | A vazão não passa no lugar mais estreito: ele pede {pedida} vezes a vazão por área da entrada, e na velocidade do som cabem {cabe}. |
| `erro.cfd.grao_grande` | O grão é grande demais para este tubo: o raio dele ({raio} µm) passa da distância entre a parede e o núcleo da malha ({altura} µm). A conta das partículas supõe um grão pequeno. |
| `erro.cfd.graos` | A conta das partículas parou com o código {codigo}. O texto inteiro está em {log}, e acaba assim: {final} |
| `erro.cfd.graos_nao_abre` | A conta das partículas não abriu: {motivo} |
| `erro.cfd.haste_angulo` | Com uma haste de {haste} mm neste tubo, a malha em volta da sonda vale até {maximo}° entre a face da ponta e o escoamento, e a análise de erosão da base tem {valor}°. |
| `erro.cfd.haste_diametro` | Neste tubo, a malha em volta de uma sonda vale para uma haste de {minimo} a {maximo} mm de diâmetro, e a sua tem {valor} mm. |
| `erro.cfd.haste_fora` | Com o meio da ponta a {valor} D da parede, a face dela, que passa {sobe} mm para cada lado do meio, não cabe no tubo. |
| `erro.cfd.haste_girada` | Num corte com um tê, a malha segue o plano dele, e a haste só entra nesse plano ou a 90° dele. O lado informado está a {angulo}° do mais perto. |
| `erro.cfd.haste_insercao` | Com esta haste e este ângulo, a malha vale com o meio da ponta de {minimo} a {maximo} D da parede, e ele está a {valor} D. |
| `erro.cfd.haste_larga` | O diâmetro da haste da sonda ({valor} mm) tem de ser menor que o do tubo ({d} mm). |
| `erro.cfd.haste_na_curva` | A sonda está num pedaço curvo do tubo: a malha em volta dela precisa de tubo reto até {meia} m do eixo da haste, para cada lado. |
| `erro.cfd.haste_perto` | A sonda está perto demais de outro componente ou da ponta do corte: a malha em volta dela precisa de mais {falta} m de tubo sem mudar a parede. |
| `erro.cfd.haste_sem_corte` | Numa haste que entra atravessada no tubo, a face da ponta não faz {valor}° com o escoamento: na análise de erosão da base, o ângulo da sonda tem de ser menor que 90°. |
| `erro.cfd.indices_32` | A malha tem {n} milhões de células, e o solver instalado, com índices de 32 bits, não a abre. |
| `erro.cfd.inesperado` | O programa falhou neste trabalho: {motivo} |
| `erro.cfd.malha_aspecto` | A malha gerada tem razão de aspecto de até {valor}, acima do limite de {maximo}. |
| `erro.cfd.malha_aspecto_fundo` | No fundo da perna cega do tê, as células teriam razão de aspecto de {valor}, acima de {maximo}, o limite do verificador do solver: aumente a primeira célula ou diminua as faces do alvo. |
| `erro.cfd.malha_camadas` | {n} camada(s) com esta primeira célula e esta razão de crescimento ocupam {espessura} mm, e cabem {maximo} mm. |
| `erro.cfd.malha_distorcao` | A malha gerada tem distorção de até {valor}, acima do limite de {maximo}. |
| `erro.cfd.malha_estacoes` | A malha teria {n} células ao longo do tubo, mais que {maximo}: aumente os tamanhos. |
| `erro.cfd.malha_h1` | A primeira célula ({h} mm) não cabe nos {maximo} mm que as camadas podem ocupar: diminua o y⁺ ou a altura. |
| `erro.cfd.malha_nao_ortogonal` | A malha gerada tem não ortogonalidade de até {valor}°, acima do limite de {maximo}°. |
| `erro.cfd.malha_outra` | A malha gerada não é a prevista: o verificador contou {celulas} células, e o programa previu {previstas}; ou os pontos e as faces das paredes diferem. |
| `erro.cfd.malha_re_baixo` | O número de Reynolds ({re}) é menor que {minimo}: o escoamento não é turbulento, e a altura da primeira célula não sai do y⁺. Informe a altura. |
| `erro.cfd.malha_reprovada` | O verificador do solver reprovou a malha: {motivo} |
| `erro.cfd.malha_te_angulo` | No tê do nó {n}, a direção muda {angulo}°: a malha de um tê vai de {minimo}° a {maximo}°. |
| `erro.cfd.malha_te_perto` | O tê não tem espaço para a malha dele: faltam {falta} m de tubo entre a boca do ramal e o que vem antes ou depois. |
| `erro.cfd.malha_te_perto_no` | O tê do nó {n} não tem espaço para a malha dele: faltam {falta} m de tubo entre a boca do ramal e o que vem antes ou depois. |
| `erro.cfd.malha_tes_girados` | O tê do nó {n} sai {angulo}° fora das linhas da malha: em volta do tubo, os ramais de dois tês do mesmo corte têm de estar a um múltiplo de 90° um do outro. Com comprimentos menores a montante ou a jusante, talvez só um deles fique no corte. |
| `erro.cfd.malha_torcida` | A célula {celula} da malha está torcida demais para a conta das partículas. Diminua o tamanho das células do alvo e gere a malha de novo. |
| `erro.cfd.malha_volume` | O volume da malha gerada ({valor} m³) não é o previsto ({previsto} m³). |
| `erro.cfd.medida_curta` | A medida com {n} processo(s) acabou depressa demais para se saber o tempo de uma iteração: numa malha deste tamanho, qualquer número serve. |
| `erro.cfd.medir_sem_malha` | A medida roda na malha desta análise, e ela ainda não está pronta no disco. Gere-a antes, na página Gerar. |
| `erro.cfd.memoria` | Faltou memória para pôr os pontos de uma malha de {n} milhões de células. |
| `erro.cfd.memoria_da_conta` | Faltou memória para esta conta. Feche outros programas ou use uma malha com menos células. |
| `erro.cfd.nao_abre` | O programa {utilitario} do solver não abriu: {motivo} |
| `erro.cfd.nao_cabe` | Os componentes dos nós {de} e {ate} não cabem no trecho entre eles: faltam {falta} m. |
| `erro.cfd.parede_dobrada` | A parede gasta dobra-se sobre ela mesma: a cova é mais estreita do que a malha consegue seguir. Diminua o tamanho das células do alvo ou o recuo de cada etapa. |
| `erro.cfd.passo` | O programa {utilitario} do solver parou com o código {codigo}. O texto inteiro está em {log}, e acaba assim: {final} |
| `erro.cfd.pasta_alheia` | A pasta {pasta} tem arquivos que não são do programa, e ele não escreve nela. Mude a pasta dos casos ou tire esses arquivos de lá. |
| `erro.cfd.processos_demais` | {n} processos são demais para esta malha: ela se divide em até {maximo}. |
| `erro.cfd.raio_furo` | O raio de curvatura da linha de centro ({r} m) não é maior que metade do diâmetro interno (D = {d} m): não existe tubo com essa forma. |
| `erro.cfd.razoes_um` | As duas razões do estudo de malha são 1, e as três malhas seriam a mesma. Aumente pelo menos uma. |
| `erro.cfd.recuo_com_carcaca` | A parede que recua não se calcula com a carcaça exata. Use a malha de furo liso, ou compare a erosão desta análise com a espessura da tira. |
| `erro.cfd.recuo_sem_areia` | A análise de base não tem vazão de areia, e sem ela a parede não recua em tempo nenhum. Informe a areia na análise de erosão. |
| `erro.cfd.recuo_sem_erosao` | A primeira etapa da parede que recua é a erosão desta análise com as entradas de agora, e ela não está calculada, ou as partículas não tiraram parede. Calcule-a antes, na página Erosão. |
| `erro.cfd.reducao_brusca` | A redução com ângulo de {alfa}° não tem comprimento: a geometria cortada precisa de um cone, com ângulo menor que 90°. |
| `erro.cfd.riser_volta` | O perfil do riser volta sobre si mesmo no ponto {ponto}: não há curva que passe por ele. |
| `erro.cfd.sem_bash` | O bash não foi encontrado, e o solver precisa dele no Linux. |
| `erro.cfd.sem_erosao` | Esta análise não tem uma erosão calculada com as entradas de agora. Calcule-a antes. |
| `erro.cfd.sem_escoamento` | Esta análise não tem um escoamento calculado com as entradas de agora. Simule-o antes, na página Simular. |
| `erro.cfd.sem_escoamento_no_tempo` | O escoamento no tempo desta análise ainda não foi simulado, ou é de outras entradas. Simule-o antes de lançar as partículas. |
| `erro.cfd.sem_espaco` | O disco de {pasta} tem {livre} GB livres, e este trabalho precisa de cerca de {precisa} GB enquanto corre. Libere espaço, escolha outra pasta para os casos ou, na página No tempo, peça uma janela menor ou grave o escoamento a intervalos maiores. |
| `erro.cfd.sem_haste` | O corte tem uma sonda sem o diâmetro da haste. Informe-o na página "Ponto quente". |
| `erro.cfd.sem_instalacao` | Nenhuma instalação do OpenFOAM foi encontrada neste computador. Instale-o ou aponte a pasta dele em Ferramentas → Ambiente de CFD… |
| `erro.cfd.sem_instalacao_em` | A pasta {pasta} não tem uma instalação do OpenFOAM que o programa use: a de www.openfoam.com, de precisão dupla. Aponte outra em Ferramentas → Ambiente de CFD… |
| `erro.cfd.sem_mpi` | O programa mpirun do solver não foi encontrado, e sem ele a simulação só roda em 1 processo. Instale o MPI do solver ou escolha 1 processo. |
| `erro.cfd.sem_mpi_windows` | O MS-MPI não foi encontrado, e o solver não roda sem ele. Instale-o com o msmpisetup.exe da Microsoft. |
| `erro.cfd.tempo_janela` | A janela em que a areia anda ({janela} D/U) tem de ficar entre dois instantes gravados ({minimo} D/U) e o máximo que a simulação avança ({maximo} D/U). |
| `erro.cfd.tempo_nao_cabe` | O começo que nunca conta ({descarte} D/U) e a janela em que a areia anda ({janela} D/U), juntos, passam do máximo que a simulação avança ({duracao} D/U). |
| `erro.cfd.vazao_nao_passa` | A vazão não passa pelo corte: com a saída já à velocidade do som, a pressão da entrada subiu a {entrada} bara, acima dos {pedida} bara pedidos, e continuava subindo na iteração {iteracao}. Aumente a pressão ou diminua a vazão. |
| `erro.choke_unidade_desconhecida` | Unidade de carga de areia desconhecida: {chave}. |
| `erro.componente_desconhecido` | Componente desconhecido: {chave}. |
| `erro.csv.cabecalho` | Linha {linha}: o cabeçalho tem de ter as colunas {esperado}. |
| `erro.csv.colunas` | Linha {linha}: {n} colunas em vez de {esperado}. |
| `erro.csv.componente` | Linha {linha}: componente desconhecido "{texto}". |
| `erro.csv.numero` | Linha {linha}: {coluna} "{texto}" não é um número (use ponto decimal, sem separador de milhar). |
| `erro.csv.vazio` | O arquivo está vazio. |
| `erro.diagnostico.sem_sintoma` | Marque pelo menos um sintoma. |
| `erro.ensaio.celula` | Linha {linha}: {campo} "{texto}" não é um número (use ponto decimal, sem separador de milhar). |
| `erro.ensaio_expoente` | As velocidades do ensaio estão próximas demais para a diferença entre as perdas: o expoente n sai fora do que se pode calcular. Use velocidades mais espaçadas. |
| `erro.ensaio_poucos` | Dados de ensaio: são precisas pelo menos 2 velocidades (recebidas {n}). |
| `erro.ensaio_tamanhos` | Dados de ensaio: {n_u} velocidades para {n_e} perdas. |
| `erro.ensaio_velocidades_repetidas` | Dados de ensaio: as velocidades têm de ser distintas. |
| `erro.equacao.argumentos` | Argumentos de {nome}: {n}. Aqui há {dados}. |
| `erro.equacao.argumentos_entre` | Argumentos de {nome}: de {n} a {mais}. Aqui há {dados}. |
| `erro.equacao.ausente_incompressivel` | O fluido desta análise não se comprime, e {nome} só existe num que se comprime. |
| `erro.equacao.ausente_laminar` | O escoamento desta análise é laminar, e {nome} só existe num turbulento. |
| `erro.equacao.ausente_permanente` | Esta análise não simula o escoamento no tempo, e {nome} só existe nele. |
| `erro.equacao.ausente_sem_material` | O material da análise de erosão não está completo, e {nome} depende dele. |
| `erro.equacao.ausente_sem_pressao` | A análise de erosão não diz a pressão, e {nome} é ela. |
| `erro.equacao.ausente_sem_temperatura` | A análise não diz a temperatura, e {nome} é ela. |
| `erro.equacao.caractere` | Este caractere não entra numa equação: {caractere} |
| `erro.equacao.com_dimensao` | Aqui entra um número sem unidade, e isto está em [{unidade}]. Divida-o por um valor de referência. |
| `erro.equacao.comparacao_seguida` | Uma comparação não se liga a outra. Junte duas com and: (a < b) and (b < c). |
| `erro.equacao.comprida` | A equação passa de {maximo} caracteres. |
| `erro.equacao.derivada_do_que` | {nome} só se calcula do que existe em todo o fluido do escoamento permanente, como a velocidade ou a pressão. |
| `erro.equacao.dimensoes` | As unidades não combinam: [{a}] de um lado e [{b}] do outro ([1] é um número sem unidade). |
| `erro.equacao.divide_por_vetor` | Não se divide por um vetor. Divida pelo módulo dele, .mag, ou por uma parte. |
| `erro.equacao.dois_vetores` | Dois vetores multiplicam-se com dot(a, b), que dá um número, ou com cross(a, b), que dá um vetor. |
| `erro.equacao.escalar_no_lugar` | Aqui entra um vetor, e isto é um número. |
| `erro.equacao.expoente` | O expoente de um valor com unidade tem de ser um número escrito na equação ou a constante n_mat. |
| `erro.equacao.falta_condicao` | Aqui entra uma condição, como u.mag > 10 [m/s]. |
| `erro.equacao.falta_fechar` | Falta fechar este parêntese. |
| `erro.equacao.falta_valor` | Falta um valor antes de {pedaco}. |
| `erro.equacao.fecha_a_mais` | Este parêntese fecha sem que outro tenha aberto. |
| `erro.equacao.funcao_desconhecido` | Não há uma função chamada {nome}. |
| `erro.equacao.funcao_parecido` | Não há uma função chamada {nome}. Será {perto}? |
| `erro.equacao.funcao_sem_argumentos` | {nome} é uma função: escreva entre parênteses o que ela usa. |
| `erro.equacao.funda` | Há contas demais umas dentro das outras. |
| `erro.equacao.incompleta` | A equação acaba cedo: falta um valor depois daqui. |
| `erro.equacao.logico_no_lugar` | Aqui entra um número, e isto é um sim ou não. |
| `erro.equacao.lugares` | As variáveis da equação não existem no mesmo lugar. A tensão na parede e a erosão só existem na parede, um resíduo só existe na curva das iterações, e a média de uma região é um número do escoamento permanente, que não entra nos instantes nem nas curvas. |
| `erro.equacao.nome_caractere` | O nome da equação tem um espaço no começo ou no fim, ou um caractere que não se vê. |
| `erro.equacao.nome_comprido` | O nome da equação passa de {maximo} caracteres. |
| `erro.equacao.nome_desconhecido` | Não há uma variável chamada {nome}. |
| `erro.equacao.nome_parecido` | Não há uma variável chamada {nome}. Será {perto}? |
| `erro.equacao.nome_repetido` | Já há uma equação com este nome. |
| `erro.equacao.nome_vazio` | A equação precisa de um nome. |
| `erro.equacao.numero_grande` | O número {pedaco} é grande demais. |
| `erro.equacao.outra_unidade` | A unidade [{unidade}] não serve: a equação dá [{da_equacao}] ([1] é um número sem unidade). |
| `erro.equacao.parte` | Depois do ponto só entra x, y, z ou mag. |
| `erro.equacao.parte_de_escalar` | Só um vetor tem .x, .y, .z e .mag, e isto é um número. |
| `erro.equacao.regiao` | A região de {nome} tem de ser uma destas: {regioes}. |
| `erro.equacao.regiao_do_que` | {nome} só se calcula do que tem valor em cada ponto do escoamento permanente. |
| `erro.equacao.regiao_sem_valor` | O que está dentro da função não tem valor na região {regiao}. |
| `erro.equacao.regiao_solta` | {nome} é uma região, e só serve dentro de average, minimum, maximum ou integral. |
| `erro.equacao.resultado_logico` | A equação dá um sim ou não. Para ter um número escreva if(condição, valor se sim, valor se não). |
| `erro.equacao.resultado_vetor` | A equação dá um vetor, e um desenho mostra um número em cada ponto. Escolha uma parte dele, .x, .y ou .z, ou o módulo, .mag. |
| `erro.equacao.sem_erosao` | {nome} sai da erosão por impacto, que esta análise ainda não tem calculada. |
| `erro.equacao.sem_valor_nenhum` | A equação não tem valor em nenhum ponto do desenho. Isso vem de uma divisão por zero, da raiz de um número negativo ou de um logaritmo de zero ou de menos. |
| `erro.equacao.sequencia_do_que` | {nome} só se calcula do que muda com o tempo ou com as iterações. |
| `erro.equacao.sobra` | Falta uma operação antes de {pedaco}. |
| `erro.equacao.unidade` | O programa não conhece a unidade {pedaco}. |
| `erro.equacao.unidade_solta` | Uma unidade só vem depois de um número, como em 10 [m/s]. |
| `erro.equacao.variavel_chamada` | {nome} é uma variável, e não uma função. Para multiplicar escreva *. |
| `erro.equacao.vazia` | Escreva a equação. |
| `erro.equacao.vetor_com_escalar` | De um lado há um vetor e do outro um número: têm de ser os dois da mesma espécie. |
| `erro.equacao.vetor_no_lugar` | Aqui entra um número, e isto é um vetor. Escolha uma parte dele: .x, .y, .z ou .mag. |
| `erro.equacao.virgula` | A vírgula só separa os argumentos de uma função. O separador decimal é o ponto. |
| `erro.falta_propriedade` | A propriedade {nome} é obrigatória para uma fase que escoa. |
| `erro.fora_do_dominio` | {nome} = {valor} está fora de [{minimo}, {maximo}]. |
| `erro.gestao.base_componente` | A análise base é do componente {componente}, que não serve de base à gestão de areia: escolha um componente da linha. |
| `erro.gestao.densidades` | A densidade da areia saturada ({saturada!r} kg/m³) tem de ficar entre a da água ({agua!r} kg/m³) e a do grão ({areia!r} kg/m³). |
| `erro.gf_carcaca_minimo` | O fator da carcaça tem de ser pelo menos {minimo!r} (recebido {valor}). |
| `erro.gf_menor_que_um` | O fator de geometria tem de ser pelo menos 1 (recebido {valor}). |
| `erro.gf_sem_valor` | O fator de geometria informado precisa de um valor. |
| `erro.material.ensaio_nao_calculado` | Faltam o K e o n do material: a análise de ensaio de onde eles vêm não está calculada (recalcule-a ou corrija as entradas dela) ou não foi escolhida. |
| `erro.material.ensaio_tipo` | O K e o n do material têm de vir de uma análise de ensaio de material do projeto. |
| `erro.material.falta` | O material do usuário precisa de {nome}. |
| `erro.material.sem_ensaio` | Escolha a análise de ensaio de onde vêm o K e o n do material (crie uma em Ferramentas → Nova análise de ensaio de material (K e n)…). |
| `erro.material.um_ensaio` | O K e o n do material têm de vir de exatamente uma análise de ensaio (a análise depende de {n}). |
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
| `erro.sonda_inversa.base_componente` | A análise base é do componente {componente}: esta análise precisa de uma análise de erosão de sonda intrusiva. |
