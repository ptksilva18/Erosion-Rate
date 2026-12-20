# Roteiro de validação pela tela — 2026-12-20, os manuais na organização ISO e as linhas do SVG exportado (BUGS.md §27)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_manuais.py` e
`tests/unit/test_exportar_desenho.py`.
O resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-20_manuais_iso_RESULTADO.md` (o dono), DEPOIS de trazer
os commits: uma CÓPIA deste arquivo, marcada (o próprio roteiro fica sem marcas). Confira, antes do commit, que a
cópia salva tem mesmo as suas marcas. ⚠️ Nas linhas `SUITE:` copie a linha que o vigia imprimiu, por extenso, e
marque «ok» só se ela for IGUAL à esperada (no roteiro anterior a corrida deu 2 failed e a linha foi marcada «ok»:
BUGS.md §26).

O que entrou, pelo seu pedido de organização (D-2026-12-20-1, «Estilo ISO») e pelo seu print de 17:48 UTC («a do
choke saiu sem o azul da %…», «pode fazer um geral e ter imagens detalhadas menores», «As imagens das linhas nem
aparecem, ex, pg 24», «podemos fazer estilo mapa mental») (D-2026-12-20-2):
1. **As linhas que sumiam** eram do programa (BUGS.md §27): o **Exportar…** da aba Modelo gravava cada linha do SVG
   com um atributo que o navegador respeita, mas o Word e o gerador do PDF ignoram; no perfil do riser a linha saía
   com 0.000634 da espessura e sumia, no isométrico e no choke ficava fina demais, nos componentes saía 2.4 a 2.9
   vezes mais grossa. Agora a espessura vai escrita na escala do desenho: a mesma em qualquer leitor. Na tela nada
   muda.
2. **Os dois manuais em português na organização ISO** (edição 2): o título com a edição e a data, o Sumário, o
   Prefácio, a Introdução, 1 Escopo, 2 Referências normativas, 3 Termos, as seções do assunto, os anexos
   informativos e, no técnico, a Bibliografia; cada figura, tabela e fórmula numerada e citada no texto; o cabeçalho
   de cada página do Word e do PDF com o título e a edição.
3. **As imagens**: a captura do choke depois do **Calcular** (a célula em azul); a da rota em vista geral e mais
   dois detalhes (a tabela dos nós e a dos resultados); a do riser inteira; os dois diagramas do manual técnico como
   mapas mentais.
4. A régua confere a organização: a ordem das seções e das subseções, o Sumário, a numeração das figuras, das
   tabelas e das fórmulas, cada remissão do texto apontando para o que existe, cada figura e tabela citada; e, no
   Word, o cabeçalho, a legenda de cada tabela e o número de cada fórmula.

Nenhum número de erosão mudou: a catraca do Linux deu OK (70 vigiados, 0 mudados). Nenhuma biblioteca nova. Nenhuma
equação mudou: as 450 do Word conferidas contra o LaTeX, e as 74 fórmulas em bloco do técnico contra a edição 1.

Os números abaixo são os do Linux. No Windows, o último algarismo de um número pode diferir: confira os 14 primeiros.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os 3 commits — PowerShell

O pacote tem um NOME NOVO, `erosion-rate-2026-12-20-manuais-iso.bundle`, e vem na mensagem da conversa com o
`sha256`. Salve SÓ ele em `E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\` nem em `docs\manual\`: um arquivo
solto lá trava o fast-forward; este roteiro e os manuais chegam pelo próprio pacote).

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log --oneline -1
(Get-FileHash 'arquivos\erosion-rate-2026-12-20-manuais-iso.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-20-manuais-iso.bundle'
```

⛔ PARE se: o `status` lista algum arquivo; o HEAD não é `84ee49d docs: record the Windows font finding and the
manuals organization decision`; o hash difere do da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-20-manuais-iso.bundle' claude/project-thread-ty0dco
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -4
git --no-pager log -3 --format='%ae %ce'
Select-String -Path 'gui\desenhos\svg_traco.py' -Pattern '^def fixar_tracos'
Select-String -Path 'gui\desenhos\vista_modelo.py' -Pattern 'svg_traco.fixar_tracos'
Select-String -Path 'docs\manual\pt\MANUAL_TECNICO.md' -Pattern '^## 1 Escopo|^## Anexo A \(informativo\)|^## Bibliografia'
Select-String -Path 'docs\manual\pt\MANUAL_USUARIO.md' -Pattern '^## 1 Escopo|^## Anexo A \(informativo\)'
Test-Path 'docs\manual\capturas\pt\janela_rota_nos.png'
Test-Path 'docs\manual\capturas\pt\janela_rota_resultados.png'
```

⛔ PARE se o `merge --ff-only` recusar, se um dos `Select-String` não achar nada ou se um `Test-Path` disser `False`.
- [ ok] Os commits no topo, de baixo para cima: `fix(gui): write SVG stroke widths at the drawing scale instead of
      non-scaling-stroke`, `docs(manual): reorganize the Portuguese manuals in ISO style with numbered,
      cross-referenced figures, tables and formulas`, `docs: record the ISO manuals and the SVG stroke fix`; em cima
      do `84ee49d`; os e-mails são o noreply.
- [ok ] Os `Select-String` mostram `def fixar_tracos(texto: str) -> str:`, a chamada no `vista_modelo.py`, as três
      seções do técnico e as duas do usuário; os dois `Test-Path` dizem `True`.

## 1 · A catraca, a suíte e o script dos manuais

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

- [ok ] **`CATRACA: OK`** (sistema win32, 70 vigiados, 0 mudados).

⛔ PARE se não disser `OK`.

```powershell
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_manuais_iso
Get-Content 'arquivos\vigia\roteiro_manuais_iso\log.txt' -Tail 1
```

- [ok ] A última linha do vigia, esperada: **`SUITE: PASS passed=567 failed=0 errors=0 skipped=2`** com `quedas=0
      limites=0 orfaos_depois=0`; e a última linha do `log.txt`: `567 passed, 2 skipped`. Copie as duas aqui, por
      extenso:
      - vigia: `…`
      - log: `…`

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 569: mande a saída inteira.

O projeto de exemplo e o anexo das mensagens têm de sair do script iguais, byte a byte, no Windows:

```powershell
.\.venv\Scripts\python.exe scripts\manual_figuras.py exemplo
.\.venv\Scripts\python.exe scripts\manual_figuras.py mensagens --lingua pt
git --no-pager status -s
```

- [ ok] O `status` não lista NADA.

⛔ PARE se o `status` listar algum arquivo: mande `git --no-pager diff --stat` e desfaça com `git checkout -- <arquivo>`.
(⛔ NÃO rode `manual_figuras.py figuras` nem `manual_word.py` no Windows: as fontes de lá mudam os SVG e as capturas,
e o Word e o PDF precisam de ferramentas que só a nuvem tem.)

```powershell
Copy-Item 'docs\manual\exemplos\projeto_exemplo.json' 'arquivos\manual_iso_exemplo.json'
.\.venv\Scripts\python.exe -m gui.main
```

## A · O desenho exportado em SVG no Word (o conserto do BUGS.md §27)

- [ok ] **View → Language → Português**. **Arquivo → Abrir…** `arquivos\manual_iso_exemplo.json`; selecione cada
      análise e **Recalcular** (F5).
- [ok ] Selecione o **Riser flexível 1**, aba **Modelo**, **Perfil**, **Exportar…** → `arquivos\riser_perfil.svg`.
      Selecione a **Rota 1**, **Isométrico**, **Exportar…** → `arquivos\rota.svg`. Selecione a **Erosão 1**,
      **Exportar…** → `arquivos\curva.svg`.
- [ ok] Feche o programa. Num documento NOVO do Word, **Inserir → Imagens → Este Dispositivo**, os três SVG: o perfil
      do riser com a linha do riser e as linhas de cota VISÍVEIS (antes saíam invisíveis); o isométrico com os tubos e
      as cotas; a curva com as linhas da mesma espessura que na tela (antes, 2.5 vezes mais grossas).
- [ok ] Abra os mesmos três SVG no navegador: iguais ao que o Word mostrou.
- [ok ] Feche o Word sem gravar (ou grave em `arquivos\`).

⭐ **Bate?** Mande um print do perfil do riser dentro do Word.

## D · O Word e o PDF na organização ISO

Trabalhe em CÓPIAS (o Word grava o arquivo aberto e o `git status` passaria a acusar):

```powershell
Copy-Item 'docs\manual\pt\MANUAL_TECNICO.docx' 'arquivos\MANUAL_TECNICO_ed2.docx'
Copy-Item 'docs\manual\pt\MANUAL_USUARIO.docx' 'arquivos\MANUAL_USUARIO_ed2.docx'
git --no-pager status -s
```

⛔ PARE se o `status` listar algum arquivo.

O manual técnico (`arquivos\MANUAL_TECNICO_ed2.docx`; se abrir no «Modo de Exibição Protegido», **Habilitar
Edição**):

- [ok ] A primeira página: o título **Erosion Rate — Manual técnico** e, embaixo, **Edição 2 — 2026-12-20**; depois o
      **Sumário** com um link por seção (Ctrl + clique num deles leva à seção).
- [ok ] O **cabeçalho** de cada página: **Erosion Rate — Manual técnico** à esquerda, **Edição 2 — 2026-12-20** à
      direita, com um traço embaixo; o número da página no rodapé.
- [ok ] O **Painel de Navegação** (Exibir → Painel de Navegação): Sumário, Prefácio, Introdução (0.1 a 0.3), **1
      Escopo**, **2 Referências normativas**, **3 Termos, definições e símbolos**, 4 a 22, **Anexo A (informativo)
      Matriz de rastreio** (A.1 a A.3) e **Bibliografia**.
- [ok ] A **Figura 1 — Caminho de uma conta de erosão** (Seção 5) é um mapa mental: «Conta de erosão» no centro e oito
      ramos numerados de 1 a 8, cada um com a etapa, a referência, o módulo do código e as grandezas; a **Figura 2**
      (Seção 17) é o mapa mental da cadeia das análises.
- [ok ] Em **12.4 Curva**: cada fórmula com o número dela à direita, de **(12.8)** a **(12.16)**, e o da norma entre
      colchetes dentro dela (ex.: **[Eq. 4.30]** na **(12.11)**); clique numa: abre no editor de equações, com o número
      dentro da equação.
- [ok ] A legenda de cada tabela EM CIMA dela (ex.: **Tabela 2 — …**, em 20.1) e a de cada figura EMBAIXO (ex.:
      **Figura 4 — O isométrico da rota do exemplo**, em 19); a Figura 3 (a curva) e a Figura 4 com as linhas.
- [ok ] No texto, as remissões: «ver 12.1», «Eq. (12.7)», «Tabela 1», «Anexo A» apontam para o que existe.

O manual do usuário (`arquivos\MANUAL_USUARIO_ed2.docx`):

- [ok ] O título, **Edição 2 — 2026-12-20**, o Sumário e o cabeçalho como no técnico (com **Manual do usuário**).
- [ok ] A **Figura 9** (a janela Abertura mínima de choke) DEPOIS do Calcular: a tabela de resultados cheia e a célula
      **20.000 %** em AZUL na tabela de orientação.
- [ok ] A **Figura 14** (a janela da rota inteira, a vista geral) e, logo depois, as **Figuras 15** (o detalhe da
      tabela dos nós) e **16** (o detalhe da tabela dos resultados), legíveis; a **Tabela 3** (a perda anual de cada
      item, com todos os algarismos) logo depois do texto que a cita.
- [ok ] A **Figura 21** (o perfil do Riser flexível 1) com a linha do riser e as cotas visíveis; a **Figura 20** (a
      janela do riser) inteira, sem barra de rolagem cortando as tabelas.
- [ok ] A **Tabela 2** com os nove desenhos de componente nas células a) a i), as linhas na espessura da tela.
- [ok ] O **Anexo A (informativo) Avisos e erros**, com a **Tabela A.1**.
- [ok ] Feche os dois SEM gravar (ou grave, são cópias em `arquivos\`).
- [ ok] Abra `docs\manual\pt\MANUAL_TECNICO.pdf` (32 páginas) e `docs\manual\pt\MANUAL_USUARIO.pdf` (37 páginas): o
      mesmo cabeçalho em cada página, o número de cada fórmula alinhado à margem direita, as figuras do item acima
      com as linhas visíveis (a página do perfil do riser, a do isométrico).

```powershell
git --no-pager status -s
```

⛔ PARE se o `status` listar algum arquivo (desfaça com `git checkout -- <arquivo>`).

⭐ **Bate?** Mande um print de uma página com o cabeçalho e uma fórmula numerada, e o da Figura 9.

## F · As leituras para você confirmar (hoje W5, D-2026-12-20-1 e D-2026-12-20-2)

Da D-2026-12-20-1:

- [ok ] 1. (Mudada pela D-2026-12-20-2, leitura 4.) «cabeça» = o cabeçalho de cada página, com o título do manual à
      esquerda e a edição com a data à direita («Edição 2 — 2026-12-20»: a «revisão» é a edição). **Confirmo**?
- [ok ] 2. As figuras e as capturas saem do programa por `scripts/manual_figuras.py`; um ajuste feito à mão no arquivo
      se perde na próxima geração. As imagens com erro que você apontar são corrigidas no gerador (ou no programa,
      como as linhas do SVG). **Confirmo**?

Da D-2026-12-20-2:

- [ok ] 1. «sem o azul da %, essa era a intenção mesmo?» lido como «não»: a captura do choke é feita depois do
      **Calcular**, com a célula da faixa destacada em azul; o script calcula toda janela de entrada antes da captura e
      recusa a janela sem resultado. **Confirmo**?
- [ok ] 2. «fazer um geral e ter imagens detalhadas menores»: a janela da rota inteira (1100 × 880 px, as colunas sem
      rolagem) e dois recortes, a tabela dos nós e a dos resultados, cada um uma figura citada onde o texto fala
      dela; a janela do riser inteira (1100 × 1300 px). **Confirmo**?
- [ok] 3. «estilo mapa mental»: os dois diagramas do técnico como mapas mentais (o assunto no centro, um ramo por
      etapa com título, referência, módulo e grandezas em linhas separadas, uma cor suave por ramo); o arranjo dos
      ramos não segue a ordem do texto, por isso cada ramo leva o número da etapa («1 ·» …). **Confirmo**?
- [ok ] 4. A organização: o título e a edição com a data (que vão também ao cabeçalho); Sumário, Prefácio, Introdução
      (0.n); 1 Escopo, 2 Referências normativas, 3 Termos (no técnico, também os símbolos); os anexos informativos
      (no técnico, a matriz de rastreio; no usuário, os avisos e os erros); no técnico, a Bibliografia por último. As
      seções do técnico andaram 3 (a antiga 1 é a 4). **Confirmo**?
- [ok ] 5. Os números: Figura N e Tabela N pelo manual inteiro (A.n no anexo); a legenda da figura embaixo e a da
      tabela em cima; cada fórmula com (N.n) pela seção, à direita, e o número da norma entre colchetes dentro dela
      («[Eq. 4.28]»); as remissões «Seção N», «ver N.M», «Anexo A», «Figura N», «Tabela N», «Eq. (N.n)»; a norma
      citada com o nome na frente («DNV-RP-O501, 4.7», «API RP 17B, Tabela 1»); o outro manual por link; toda figura
      e toda tabela citadas no texto. **Confirmo**?
- [ok ] 6. No Word o número da fórmula vai dentro da própria equação, à direita, depois de um espaço largo (o gerador
      do Word perde o número que o PDF usa); no PDF, alinhado à margem. Nenhuma equação mudou. **Confirmo**?

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-20_manuais_iso_RESULTADO.md` (uma cópia deste
arquivo, marcada), confira que ela tem as marcas e as duas linhas copiadas, faça o commit dela (`docs: record the
owner's ISO manuals UI run`) e siga o `scripts/push_gate.ps1` como no handoff
(`docs/handoffs/HANDOFF_2026-12-20_manuais_iso.md`), com o ensaio (`PUSH_GATE_DRY`) primeiro: ele tem de terminar em
`SUITE: PASS passed=567 failed=0 errors=0 skipped=2` e `PUSH_GATE: ENSAIO - tudo verde`.
