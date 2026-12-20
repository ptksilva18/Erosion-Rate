# Roteiro de validação pela tela — 2026-12-19, os manuais em português (Markdown, Word e PDF) e o desenho exportado (BUGS.md §25)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_manuais.py` e
`tests/unit/test_exportar_desenho.py`, e os dos scripts `scripts/manual_figuras.py` (que gerou o projeto de exemplo,
as figuras e as capturas dos manuais na janela principal real) e `scripts/manual_word.py` (que gerou o Word e o PDF
do mesmo texto).
O resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_manuais_RESULTADO.md` (o dono), DEPOIS de trazer os
commits: uma CÓPIA deste arquivo, marcada (o próprio roteiro fica sem marcas). Confira, antes do commit, que a cópia
salva tem mesmo as suas marcas.

O que entrou, pelo seu «SIM», «todas as equações devem ser editávies assim como os desenhos» e «apenas em portugues e
ingles os manuais» (D-2026-12-19-10):
1. O **manual do usuário** (`docs/manual/pt/MANUAL_USUARIO.md`) e o **manual técnico**
   (`docs/manual/pt/MANUAL_TECNICO.md`) em português; o índice `docs/manual/MANUAL.md`. As equações em LaTeX, dois
   diagramas em Mermaid, 22 desenhos e gráficos em SVG e 10 capturas em PNG, todos gerados do próprio programa por
   `scripts/manual_figuras.py` a partir do projeto de exemplo `docs/manual/exemplos/projeto_exemplo.json`.
2. A régua `tests/unit/test_manuais.py`: toda equação citada no código está na matriz do manual técnico, toda equação
   da norma tem a sua linha, cada função e régua citada existe, o apêndice das mensagens e o exemplo são os gerados,
   nenhuma constante de tabela copiada, toda imagem e todo link existem.
3. Um defeito do programa achado ao gerar as figuras (BUGS.md §25): o **Export…** da aba Model gravava o SVG de um
   desenho grande (a rota, o riser, o choke) e TODO PDF sem os textos das cotas legíveis, e o rótulo da direita do
   corte do choke saía cortado na borda. Consertado; na tela nada muda.

E, pela sua pergunta «me fala como uma pessoa vai ler o manual em .md?» e o seu «sim, word né... era para ter sido
assim desde o começo, mas tá bom» (D-2026-12-19-11):
4. Cada manual também em **Word** (`docs/manual/pt/MANUAL_USUARIO.docx`, `MANUAL_TECNICO.docx`), com CADA equação
   como equação nativa do Word (as 450 do manual técnico; clicar numa abre o editor de equações), as figuras e os
   diagramas dentro do arquivo, e em **PDF** (`MANUAL_USUARIO.pdf`, `MANUAL_TECNICO.pdf`) para ler e imprimir. Os
   dois saem do mesmo Markdown por `scripts/manual_word.py`; o Markdown continua a fonte (uma correção feita no Word
   volta para o Markdown e os arquivos são refeitos).
5. A régua confere que o Word e o PDF são os do Markdown atual, que toda equação do Word é equação do Word (nenhum
   LaTeX solto no texto) e que cada figura e cada diagrama estão dentro do .docx.

Nenhum número de erosão mudou: a catraca do Linux deu OK (nenhum arquivo vigiado mudou). Nenhuma biblioteca nova. O
pacote traz também o commit `docs: record the confirmed choke opening readings` (as 8 leituras do choke confirmadas),
se você ainda não o tinha.

Os números abaixo são os do Linux. No Windows, o último algarismo de um número pode diferir: confira os 14 primeiros.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os 6 commits — PowerShell

O pacote tem um NOME NOVO, `erosion-rate-2026-12-19-manuais-word.bundle`, e vem na mensagem da conversa com o
`sha256`. Ele SUBSTITUI o pacote anterior dos manuais (`erosion-rate-2026-12-19-manuais.bundle`): se você ainda não
o aplicou, não aplique; use só este. Salve SÓ ele em `E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\` nem em
`docs\manual\`: um arquivo solto lá trava o fast-forward; este roteiro e os manuais chegam pelo próprio pacote).

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log --oneline -3
(Get-FileHash 'arquivos\erosion-rate-2026-12-19-manuais-word.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-19-manuais-word.bundle'
```

⛔ PARE se: o `status` lista algum arquivo; o HEAD (a 1.ª linha do `log`) não é `2a2ab46 docs: record the owner's
choke opening UI run` (ou `cf19df7 docs: record the confirmed choke opening readings`, se você já tinha aplicado o
pacote das confirmações, ou `31ff36e docs: record the manuals session and the export fix`, se você já tinha aplicado
o pacote anterior dos manuais); o hash difere do da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-19-manuais-word.bundle' claude/project-thread-ty0dco
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -7
git --no-pager log -6 --format='%ae %ce'
Select-String -Path 'gui\desenhos\vista_modelo.py' -Pattern '^LARGURA_SVG = 1200'
Select-String -Path 'gui\desenhos\vista_modelo.py' -Pattern 'def area_exportada'
Select-String -Path 'docs\manual\pt\MANUAL_TECNICO.md' -Pattern '^### 19.1 As equações'
Select-String -Path 'scripts\manual_word.py' -Pattern '^VERSAO_PANDOC = "3.1.3"'
Test-Path 'docs\manual\pt\MANUAL_USUARIO.md'
Test-Path 'docs\manual\pt\MANUAL_USUARIO.docx'
Test-Path 'docs\manual\pt\MANUAL_TECNICO.docx'
Test-Path 'docs\manual\pt\MANUAL_USUARIO.pdf'
Test-Path 'docs\manual\pt\MANUAL_TECNICO.pdf'
```

⛔ PARE se o `merge --ff-only` recusar, se um dos `Select-String` não achar nada ou se um `Test-Path` disser `False`.
- [ok ] Os commits no topo, de baixo para cima: `docs: record the confirmed choke opening readings` (se você não o
      tinha), `fix(gui): export drawings with legible dimension texts in SVG and PDF`, `docs: add the user and
      technical manuals in Portuguese`, `docs: record the manuals session and the export fix` (esses três, se você
      não tinha o pacote anterior), `docs: add Word and PDF editions of the manuals`, `docs: record the Word and PDF
      manuals decision`; em cima do `2a2ab46`; os e-mails são o noreply.
- [ ok] Os `Select-String` mostram `LARGURA_SVG = 1200`, `def area_exportada(self, escala_de: …`, `### 19.1 As
      equações` e `VERSAO_PANDOC = "3.1.3"`; os cinco `Test-Path` dizem `True`.

## 1 · A catraca, a suíte e o script dos manuais

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

- [ok ] **`CATRACA: OK`** (sistema win32, 70 vigiados, 0 mudados).

⛔ PARE se disser `DERIVA`, `VERSÃO` ou qualquer outra coisa que não `OK`. (Se disser `PLATAFORMA PENDENTE`, anote,
rode `scripts\catraca.py registrar --plataforma`, faça o commit `test(gates): register the Windows ratchet reference
for the manuals` com os arquivos que o `status` mostrar, um `git add` por arquivo, e siga.)

```powershell
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_manuais
```

- [ok ] A última linha do vigia: **`SUITE: PASS passed=557 failed=0 errors=0 skipped=2`** com `quedas=0 limites=0
      orfaos_depois=0`. (Copie essa linha no RESULTADO, por extenso.)

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 559. Se cair uma régua de
`test_exportar_desenho.py`, mande a saída inteira dela (as fontes do Windows são outras; a régua mede o tamanho do
texto e a borda).

O projeto de exemplo e o apêndice das mensagens têm de sair do script iguais, byte a byte, no Windows:

```powershell
.\.venv\Scripts\python.exe scripts\manual_figuras.py exemplo
.\.venv\Scripts\python.exe scripts\manual_figuras.py mensagens --lingua pt
git --no-pager status -s
```

- [ ok] O `status` não lista NADA (o script regravou os dois arquivos iguais).

⛔ PARE se o `status` listar algum arquivo: mande `git --no-pager diff --stat` e desfaça com `git checkout -- <arquivo>`.
(⛔ NÃO rode `manual_figuras.py figuras` nem `manual_word.py` no Windows: as fontes de lá mudam os SVG e as capturas,
e o Word e o PDF precisam de ferramentas que só a nuvem tem; a régua já conferiu os dois na suíte acima.)

```powershell
Copy-Item 'docs\manual\exemplos\projeto_exemplo.json' 'arquivos\manual_exemplo.json'
.\.venv\Scripts\python.exe -m gui.main
```

## A · O projeto de exemplo na tela (em Português, 3 casas decimais)

- [ok ] **View → Language → Português**. **Arquivo → Abrir…** `arquivos\manual_exemplo.json`: a árvore com as cinco
      análises, cada uma **Não calculada**: **Erosão 1 — Curva**, **Rota 1 — Linha de produção** (debaixo da Erosão 1),
      **Erosão 2 — Duto flexível (carcaça intertravada)**, **Riser flexível 1** (debaixo da Erosão 2) e **Abertura
      mínima de choke 1**.
- [ok ] Selecione cada uma e **Recalcular** (F5). Na aba **Resultados**, a **Erosão 1**: E_L,m **0.014** mm/ton (a dica
      **0.014395967310546785**) e E_L,y **0.001** mm/ano (**0.0014395967310546786**).
- [ok ] A **Rota 1**: o item de maior perda é a redução do nó 6, **0.031** mm/ano (**0.03094309860424217**).
- [ok ] A **Erosão 2**: E_L,m **0.004** mm/ton (**0.004133653121347108**), E_L,y **4.134e-04** mm/ano
      (**0.00041336531213471083**). O **Riser flexível 1**: E_L,y **4.134e-04** mm/ano, igual à base (o MBR de
      projeto), e na aba **Modelo** o perfil da catenária com o menor raio **242.511** m no TDP.
- [ok ] A **Abertura mínima de choke 1**: V_c **219.089** m/s (**219.08902300206645**) e a abertura mínima **20.000** %.
- [ok ] As telas batem com as capturas do manual (`docs\manual\capturas\pt\janela_principal.png` e as outras; o tamanho
      da sua janela e a largura dos painéis podem ser outros).

⭐ **Bate?**ok

## B · O desenho exportado (o conserto do BUGS.md §25)

- [ok ] Selecione a **Rota 1**, aba **Modelo** (o isométrico), **Exportar…** → `arquivos\rota.svg`; de novo →
      `arquivos\rota.pdf`. Abra os dois no navegador: os números das cotas e os nomes dos nós LEGÍVEIS, do tamanho que
      têm na tela em proporção ao desenho (antes da correção o SVG da rota tinha os textos minúsculos e o PDF nenhum).
- [ok ] Selecione a **Erosão 1**, **Exportar…** → `arquivos\curva.pdf`: as cotas da curva legíveis no PDF.
- [ok ] Selecione a **Abertura mínima de choke 1**, **Corte esquemático**, **Exportar…** → `arquivos\choke.png` e
      `arquivos\choke.svg`: o rótulo **Janelas da gaiola (estrangulamento: V_c)** inteiro, sem corte na borda direita.
- [ok ] Abra `arquivos\rota.svg` num editor de texto (o Bloco de Notas): os textos das cotas estão lá como texto
      (`<text …>`), editáveis.

⭐ **Bate?** Mande um print do PDF da rota.

## C · Os manuais em Markdown (a fonte)

A leitura do conteúdo é sua, com calma, no Word ou no PDF (Parte D). Correções do texto voltam como pedido, entram
no Markdown num pacote seguinte e o Word e o PDF são refeitos, antes da tradução para o inglês (etapa 2). Aqui, só a
forma da fonte:

- [ ok] Abra `docs\manual\MANUAL.md`, `docs\manual\pt\MANUAL_USUARIO.md` e `docs\manual\pt\MANUAL_TECNICO.md` num
      editor (o Bloco de Notas basta): as equações são texto LaTeX (ex.: `$$E_{m,m} = K\,U_p^{\,n}\,F(\alpha) …$$`), os diagramas são texto
      (` ```mermaid `), as figuras são links para `../figuras/pt/*.svg` e `../capturas/pt/*.png`.
- [ok ] Abra três SVG de `docs\manual\figuras\pt\` no navegador (ex.: `componente_curva.svg`, `rota_isometrico.svg`,
      `grafico_validacao.svg`): os desenhos e os gráficos com os textos legíveis.
- [ok ] (Opcional) No VS Code, a pré-visualização do Markdown (Ctrl+Shift+V) mostra as equações formatadas.

⭐ **Bate?**ok

## D · O Word e o PDF (D-2026-12-19-11)

Feche o programa. Trabalhe em CÓPIAS (o Word grava o arquivo aberto e o `git status` passaria a acusar):

```powershell
Copy-Item 'docs\manual\pt\MANUAL_TECNICO.docx' 'arquivos\MANUAL_TECNICO.docx'
Copy-Item 'docs\manual\pt\MANUAL_USUARIO.docx' 'arquivos\MANUAL_USUARIO.docx'
git --no-pager status -s
```

⛔ PARE se o `status` listar algum arquivo.

- [ ok] Abra `arquivos\MANUAL_TECNICO.docx` no Word. Se ele abrir no «Modo de Exibição Protegido», clique em
      **Habilitar Edição**. Abra o **Painel de Navegação** (Exibir → Painel de Navegação): os títulos do manual
      (0. Como ler este manual, 1. A política de precisão, …, 3.1 A perda de material, …) aparecem na lista.
- [ok ] Vá a **3.1 A perda de material**: a Eq. 3.1 aparece formatada (E com os índices m,m, U_p com o expoente n,
      F(α)). **Clique nela**: o Word mostra a moldura da equação e a guia **Equação** na faixa de opções; mude uma
      letra e veja que muda (depois **Ctrl+Z**).
- [ok ] Vá a **3.2 A função do ângulo de impacto**: a Eq. 3.3 inteira (a soma dos termos em seno e cosseno, até o
      intervalo de α), sem nada cortado; clique nela: abre no editor de equações.
- [ok ] Vá a **9.4 A curva**: a Eq. 4.30 com as chaves dos casos (γ_c ≤ … e o «ou»), editável do mesmo jeito.
- [ok ] Clique numa equação no meio de uma frase (ex.: o $C_1$ da secção 0.2 ou o $\alpha$ da secção 15.3): também é
      equação do Word.
- [ok ] As figuras: em **2. O caminho de uma conta de erosão** e em **14. A cadeia das análises**, o diagrama aparece
      como imagem; no fim do manual, a curva e o isométrico da rota. Nenhum quadro vazio, nenhum «X» vermelho.
- [ok ] O rodapé de cada página tem o número da página; a página é A4.
- [ok ] Abra `arquivos\MANUAL_USUARIO.docx`: as capturas de tela e os desenhos aparecem; em **8. A aba Modelo: o
      desenho do componente**, o desenho de cada componente dentro da tabela, do tamanho da coluna; o rodapé com o
      número.
- [ok ] Feche os dois SEM gravar (ou grave, são cópias em `arquivos\`).
- [ok ] Abra `docs\manual\pt\MANUAL_TECNICO.pdf` (28 páginas) e `docs\manual\pt\MANUAL_USUARIO.pdf` (36 páginas) no
      leitor de PDF: as equações formatadas, as figuras perto do texto que as cita, nada passando da margem, as
      tabelas sem texto por cima da coluna vizinha.

```powershell
git --no-pager status -s
```

⛔ PARE se o `status` listar algum arquivo (desfaça com `git checkout -- <arquivo>`).

⭐ **Bate?** Mande um print de uma equação aberta no editor do Word (a guia **Equação** visível).

## F · As leituras para você confirmar (hoje W5, D-2026-12-19-10 e D-2026-12-19-11)

Da D-2026-12-19-10:

- [ok ] 1. «Editáveis» = texto que se edita sem ferramenta especial: as equações em LaTeX no Markdown (nenhuma equação
      em imagem), os diagramas em Mermaid, os desenhos e os gráficos em SVG com o texto como texto, gerados do
      programa por `scripts/manual_figuras.py` a partir do projeto de exemplo; as capturas de tela e as vistas 3D em
      PNG (uma foto de tela e uma imagem de OpenGL não têm forma vetorial), também pelo script. **Confirmo**?
- [ok ] 2. O manual do usuário em português usa os nomes da tela em português, com o nome em inglês entre parênteses
      na primeira vez (a tela abre em inglês). **Confirmo**?
- [ok ] 3. O projeto de exemplo: a curva do exemplo de cálculo da referência, uma rota de seis nós sobre ela, o
      flexível do acervo, um riser pela catenária (h = 1500 m, θ = 8°, Δs = 50 m) com o raio de projeto (o padrão) e
      a seção típica da família II com espessuras de exemplo ditas digitadas, e a abertura de choke de 100 → 40 bara.
      **Confirmo**?
- [ok ] 4. (Mudada pela D-2026-12-19-11.) Etapa 2: **Help → User manual / Technical manual** abre o PDF local do
      manual na língua da tela (sem rede); a tela em espanhol abre o manual em inglês; a página do GitHub fica como o
      lugar do Markdown. **Confirmo**?

Da D-2026-12-19-11 (o Word e o PDF):

- [ok ] 1. O PDF é composto pelo XeLaTeX a partir do mesmo texto, e não convertido do Word: o PDF feito pelo
      LibreOffice a partir do .docx foi medido e recusado (mostrou «\(Eq. 4.4\)» e cortou a Eq. 3.3 em «F(α) = A ¿»,
      com o Word certo). O Word e o PDF têm o mesmo texto, as mesmas equações e as mesmas figuras; a paginação e a
      tipografia diferem. **Confirmo**?
- [ok ] 2. A página: A4 retrato, margens de 2 cm, corpo de 11 pt, o número da página no rodapé; as tabelas com grade e
      as larguras das colunas pelo texto delas. **Confirmo**?
- [ ok] 3. O Word e o PDF se refazem só na nuvem ou no Linux (as ferramentas que os geram); no Windows só a régua os
      confere. Uma correção que você fizer direto no Word volta para o Markdown e os dois são refeitos. **Confirmo**?
- [ok ] 4. Para caber na largura do PDF, seis blocos de equações do manual técnico foram partidos em blocos menores (as
      relações do black oil, a Eq. 4.30 com a definição de γ, as Eq. 4.40 a 4.42, 4.47 e 4.48, 4.55 e 4.56, 4.61 e
      4.62) e o índice «carcaça» do GF virou texto; nenhuma equação mudou (as 450 do Word conferidas contra o texto).
      **Confirmo**?

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_manuais_RESULTADO.md` (uma cópia deste
arquivo, marcada), confira que ela tem as marcas, faça o commit dela (`docs: record the owner's manuals UI run`) e
siga o `scripts/push_gate.ps1` como no handoff (`docs/handoffs/HANDOFF_2026-12-19_manuais.md`), com o ensaio
(`PUSH_GATE_DRY`) primeiro.
