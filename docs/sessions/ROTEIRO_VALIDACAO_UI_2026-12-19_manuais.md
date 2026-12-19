# Roteiro de validação pela tela — 2026-12-19, os manuais em português e o desenho exportado (BUGS.md §25)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_manuais.py` e
`tests/unit/test_exportar_desenho.py`, e os do script `scripts/manual_figuras.py` (que gerou o projeto de exemplo, as
figuras e as capturas dos manuais na janela principal real).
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

Nenhum número de erosão mudou: a catraca do Linux deu OK (nenhum arquivo vigiado mudou). Nenhuma biblioteca nova. O
pacote traz também o commit `docs: record the confirmed choke opening readings` (as 8 leituras do choke confirmadas),
se você ainda não o tinha.

Os números abaixo são os do Linux. No Windows, o último algarismo de um número pode diferir: confira os 14 primeiros.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os 4 commits — PowerShell

O pacote tem um NOME NOVO, `erosion-rate-2026-12-19-manuais.bundle`, e vem na mensagem da conversa com o `sha256`.
Salve SÓ ele em `E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\`: um arquivo solto lá trava o fast-forward;
este roteiro chega pelo próprio pacote).

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log --oneline -3
(Get-FileHash 'arquivos\erosion-rate-2026-12-19-manuais.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-19-manuais.bundle'
```

⛔ PARE se: o `status` lista algum arquivo; o HEAD (a 1.ª linha do `log`) não é `2a2ab46 docs: record the owner's
choke opening UI run` (ou `cf19df7 docs: record the confirmed choke opening readings`, se você já tinha aplicado o
pacote das confirmações); o hash difere do da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-19-manuais.bundle' claude/project-thread-ty0dco
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -5
git --no-pager log -4 --format='%ae %ce'
Select-String -Path 'gui\desenhos\vista_modelo.py' -Pattern '^LARGURA_SVG = 1200'
Select-String -Path 'gui\desenhos\vista_modelo.py' -Pattern 'def area_exportada'
Select-String -Path 'docs\manual\pt\MANUAL_TECNICO.md' -Pattern '^### 19.1 As equações'
Test-Path 'docs\manual\pt\MANUAL_USUARIO.md'
```

⛔ PARE se o `merge --ff-only` recusar, se um dos `Select-String` não achar nada ou se o `Test-Path` disser `False`.
- [ ] Os commits no topo, de baixo para cima: `docs: record the confirmed choke opening readings` (se você não o
      tinha), `fix(gui): export drawings with legible dimension texts in SVG and PDF`, `docs: add the user and
      technical manuals in Portuguese`, `docs: record the manuals session and the export fix`; em cima do `2a2ab46`;
      os e-mails são o noreply.
- [ ] Os `Select-String` mostram `LARGURA_SVG = 1200`, `def area_exportada(self, escala_de: …` e `### 19.1 As
      equações`; o `Test-Path` diz `True`.

## 1 · A catraca, a suíte e o script dos manuais

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

- [ ] **`CATRACA: OK`** (sistema win32, 70 vigiados, 0 mudados).

⛔ PARE se disser `DERIVA`, `VERSÃO` ou qualquer outra coisa que não `OK`. (Se disser `PLATAFORMA PENDENTE`, anote,
rode `scripts\catraca.py registrar --plataforma`, faça o commit `test(gates): register the Windows ratchet reference
for the manuals` com os arquivos que o `status` mostrar, um `git add` por arquivo, e siga.)

```powershell
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_manuais
```

- [ ] A última linha do vigia: **`SUITE: PASS passed=551 failed=0 errors=0 skipped=2`** com `quedas=0 limites=0
      orfaos_depois=0`. (Copie essa linha no RESULTADO, por extenso.)

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 553. Se cair uma régua de
`test_exportar_desenho.py`, mande a saída inteira dela (as fontes do Windows são outras; a régua mede o tamanho do
texto e a borda).

O projeto de exemplo e o apêndice das mensagens têm de sair do script iguais, byte a byte, no Windows:

```powershell
.\.venv\Scripts\python.exe scripts\manual_figuras.py exemplo
.\.venv\Scripts\python.exe scripts\manual_figuras.py mensagens --lingua pt
git --no-pager status -s
```

- [ ] O `status` não lista NADA (o script regravou os dois arquivos iguais).

⛔ PARE se o `status` listar algum arquivo: mande `git --no-pager diff --stat` e desfaça com `git checkout -- <arquivo>`.
(⛔ NÃO rode `manual_figuras.py figuras` no Windows: as fontes de lá mudam os SVG e as capturas.)

```powershell
Copy-Item 'docs\manual\exemplos\projeto_exemplo.json' 'arquivos\manual_exemplo.json'
.\.venv\Scripts\python.exe -m gui.main
```

## A · O projeto de exemplo na tela (em Português, 3 casas decimais)

- [ ] **View → Language → Português**. **Arquivo → Abrir…** `arquivos\manual_exemplo.json`: a árvore com as cinco
      análises, cada uma **Não calculada**: **Erosão 1 — Curva**, **Rota 1 — Linha de produção** (debaixo da Erosão 1),
      **Erosão 2 — Duto flexível (carcaça intertravada)**, **Riser flexível 1** (debaixo da Erosão 2) e **Abertura
      mínima de choke 1**.
- [ ] Selecione cada uma e **Recalcular** (F5). Na aba **Resultados**, a **Erosão 1**: E_L,m **0.014** mm/ton (a dica
      **0.014395967310546785**) e E_L,y **0.001** mm/ano (**0.0014395967310546786**).
- [ ] A **Rota 1**: o item de maior perda é a redução do nó 6, **0.031** mm/ano (**0.03094309860424217**).
- [ ] A **Erosão 2**: E_L,m **0.004** mm/ton (**0.004133653121347108**), E_L,y **4.134e-04** mm/ano
      (**0.00041336531213471083**). O **Riser flexível 1**: E_L,y **4.134e-04** mm/ano, igual à base (o MBR de
      projeto), e na aba **Modelo** o perfil da catenária com o menor raio **242.511** m no TDP.
- [ ] A **Abertura mínima de choke 1**: V_c **219.089** m/s (**219.08902300206645**) e a abertura mínima **20.000** %.
- [ ] As telas batem com as capturas do manual (`docs\manual\capturas\pt\janela_principal.png` e as outras; o tamanho
      da sua janela e a largura dos painéis podem ser outros).

⭐ **Bate?**

## B · O desenho exportado (o conserto do BUGS.md §25)

- [ ] Selecione a **Rota 1**, aba **Modelo** (o isométrico), **Exportar…** → `arquivos\rota.svg`; de novo →
      `arquivos\rota.pdf`. Abra os dois no navegador: os números das cotas e os nomes dos nós LEGÍVEIS, do tamanho que
      têm na tela em proporção ao desenho (antes da correção o SVG da rota tinha os textos minúsculos e o PDF nenhum).
- [ ] Selecione a **Erosão 1**, **Exportar…** → `arquivos\curva.pdf`: as cotas da curva legíveis no PDF.
- [ ] Selecione a **Abertura mínima de choke 1**, **Corte esquemático**, **Exportar…** → `arquivos\choke.png` e
      `arquivos\choke.svg`: o rótulo **Janelas da gaiola (estrangulamento: V_c)** inteiro, sem corte na borda direita.
- [ ] Abra `arquivos\rota.svg` num editor de texto (o Bloco de Notas): os textos das cotas estão lá como texto
      (`<text …>`), editáveis.

⭐ **Bate?** Mande um print do PDF da rota.

## C · Os manuais

A leitura do conteúdo é sua, com calma: o GitHub mostra o LaTeX e o Mermaid formatados, e a melhor leitura é lá,
DEPOIS do push. Correções do texto voltam como pedido e entram num pacote seguinte, antes da tradução para o inglês
(etapa 2). Aqui, só a forma:

- [ ] Abra `docs\manual\MANUAL.md`, `docs\manual\pt\MANUAL_USUARIO.md` e `docs\manual\pt\MANUAL_TECNICO.md` num
      editor (o Bloco de Notas basta): as equações são texto LaTeX (ex.: `$$E_{m,m} = K\,U_p^{\,n}\,F(\alpha) …$$`), os diagramas são texto
      (` ```mermaid `), as figuras são links para `../figuras/pt/*.svg` e `../capturas/pt/*.png`.
- [ ] Abra três SVG de `docs\manual\figuras\pt\` no navegador (ex.: `componente_curva.svg`, `rota_isometrico.svg`,
      `grafico_validacao.svg`): os desenhos e os gráficos com os textos legíveis.
- [ ] (Opcional) No VS Code, a pré-visualização do Markdown (Ctrl+Shift+V) mostra as equações formatadas.

⭐ **Bate?**

## F · As leituras para você confirmar (hoje W5, D-2026-12-19-10)

- [ ] 1. «Editáveis» = texto que se edita sem ferramenta especial: as equações em LaTeX no Markdown (nenhuma equação
      em imagem), os diagramas em Mermaid, os desenhos e os gráficos em SVG com o texto como texto, gerados do
      programa por `scripts/manual_figuras.py` a partir do projeto de exemplo; as capturas de tela e as vistas 3D em
      PNG (uma foto de tela e uma imagem de OpenGL não têm forma vetorial), também pelo script. **Confirmo**?
- [ ] 2. O manual do usuário em português usa os nomes da tela em português, com o nome em inglês entre parênteses
      na primeira vez (a tela abre em inglês). **Confirmo**?
- [ ] 3. O projeto de exemplo: a curva do exemplo de cálculo da referência, uma rota de seis nós sobre ela, o
      flexível do acervo, um riser pela catenária (h = 1500 m, θ = 8°, Δs = 50 m) com o raio de projeto (o padrão) e
      a seção típica da família II com espessuras de exemplo ditas digitadas, e a abertura de choke de 100 → 40 bara.
      **Confirmo**?
- [ ] 4. Etapa 2: **Help → User manual / Technical manual** abre a página do GitHub na língua da tela e, sem rede, o
      arquivo local; a tela em espanhol abre o manual em inglês. **Confirmo**?

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_manuais_RESULTADO.md` (uma cópia deste
arquivo, marcada), confira que ela tem as marcas, faça o commit dela (`docs: record the owner's manuals UI run`) e
siga o `scripts/push_gate.ps1` como no handoff (`docs/handoffs/HANDOFF_2026-12-19_manuais.md`), com o ensaio
(`PUSH_GATE_DRY`) primeiro.
