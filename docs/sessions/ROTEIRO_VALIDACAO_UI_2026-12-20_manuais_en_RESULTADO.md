# Roteiro de validação pela tela — 2026-12-20, os manuais em inglês e o menu Help (D-2026-12-20-3)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_manuais.py` e
`tests/unit/test_menu_ajuda.py`.
O resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-20_manuais_en_RESULTADO.md` (o dono), DEPOIS de trazer
os commits: uma CÓPIA deste arquivo, marcada (o próprio roteiro fica sem marcas). Confira, antes do commit, que a
cópia salva tem mesmo as suas marcas. ⚠️ Nas linhas `SUITE:` copie a linha que o vigia imprimiu, por extenso, e
marque «ok» só se ela for IGUAL à esperada.

O que entrou (a etapa 2 dos manuais, `MANUAIS-EN`):
1. **Os dois manuais em inglês** (`docs/manual/en/`), edição 1, na mesma organização ISO dos de português: as mesmas
   seções, figuras, tabelas e fórmulas, com os mesmos números; em Markdown, Word e PDF; as figuras e as capturas da
   tela em inglês, geradas pelo programa; o Anexo A do manual do usuário gerado dos textos da tela em inglês.
2. **O menu Help**: **User manual** e **Technical manual** abrem o PDF do manual na língua da tela, no leitor de PDF
   do sistema (a tela em espanhol abre o inglês); sem o arquivo, ou sem um leitor que o abra, o erro vai ao Messages.
   Depois, o **About** de sempre.
3. A régua nova confere que o inglês acompanha o português (as mesmas seções, figuras, tabelas, fórmulas e imagens
   nos mesmos números, e as mesmas linhas das matrizes do Anexo A do técnico): mudar um manual numa língua só cai.
   E a régua das equações do manual técnico, que só achava o anexo em português, lê os dois (BUGS.md §28).
4. O manual do usuário em português diz, na Seção 6, o que o menu Help faz (o Word e o PDF refeitos).

Nenhum número de erosão mudou: a catraca do Linux deu OK (70 vigiados, 0 mudados). Nenhuma biblioteca nova. As 74
fórmulas em bloco e as 376 na linha do técnico em inglês são as do português, na mesma ordem (a menos das palavras
traduzidas dentro delas, como `[mm/year]`), e os números do texto são os mesmos.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os 3 commits — PowerShell

O pacote tem um NOME NOVO, `erosion-rate-2026-12-20-manuais-en.bundle`, e vem na mensagem da conversa com o
`sha256`. Salve SÓ ele em `E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\` nem em `docs\manual\`: um arquivo
solto lá trava o fast-forward; este roteiro e os manuais chegam pelo próprio pacote).

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log --oneline -1
(Get-FileHash 'arquivos\erosion-rate-2026-12-20-manuais-en.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-20-manuais-en.bundle'
```

⛔ PARE se: o `status` lista algum arquivo; o HEAD não é `e1a48d6 docs: record the confirmed ISO manuals readings`;
o hash difere do da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-20-manuais-en.bundle' claude/project-thread-ty0dco
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -4
git --no-pager log -3 --format='%ae %ce'
Select-String -Path 'gui\ajuda.py' -Pattern '^def caminho_manual'
Select-String -Path 'gui\main.py' -Pattern 'def abrir_manual'
Select-String -Path 'docs\manual\en\MANUAL_TECNICO.md' -Pattern '^## 1 Scope|^## Annex A \(informative\)|^## Bibliography'
Select-String -Path 'docs\manual\en\MANUAL_USUARIO.md' -Pattern '^## 1 Scope|^## Annex A \(informative\)'
Test-Path 'docs\manual\en\MANUAL_TECNICO.pdf'
Test-Path 'docs\manual\en\MANUAL_USUARIO.pdf'
```

⛔ PARE se o `merge --ff-only` recusar, se um dos `Select-String` não achar nada ou se um `Test-Path` disser `False`.
- [ok ] Os commits no topo, de baixo para cima: `docs(manual): add the English user and technical manuals`,
      `feat(gui): open the manuals from the Help menu`, `docs: record the English manuals and the Help menu`; em cima
      do `e1a48d6`; os e-mails são o noreply.
- [ok ] Os `Select-String` mostram `def caminho_manual(…`, `def abrir_manual(self, qual: str) -> bool:`, as três
      seções do técnico e as duas do usuário; os dois `Test-Path` dizem `True`.

## 1 · A catraca, a suíte e o script dos manuais

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

- [ ok] **`CATRACA: OK`** (sistema win32, 70 vigiados, 0 mudados).

⛔ PARE se não disser `OK`.

```powershell
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_manuais_en
Get-Content 'arquivos\vigia\roteiro_manuais_en\log.txt' -Tail 1
```

- [ok ] A última linha do vigia, esperada: **`SUITE: PASS passed=600 failed=0 errors=0 skipped=2`** com `quedas=0
      limites=0 orfaos_depois=0`; e a última linha do `log.txt`: `600 passed, 2 skipped`. Copie as duas aqui, por
      extenso:
      - vigia: `…`
      - log: `…`

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 602: mande a saída inteira.

O projeto de exemplo e os anexos das mensagens nas duas línguas têm de sair do script iguais, byte a byte, no Windows:

```powershell
.\.venv\Scripts\python.exe scripts\manual_figuras.py exemplo
.\.venv\Scripts\python.exe scripts\manual_figuras.py mensagens --lingua pt
.\.venv\Scripts\python.exe scripts\manual_figuras.py mensagens --lingua en
git --no-pager status -s
```

- [ ok] O `status` não lista NADA.

⛔ PARE se o `status` listar algum arquivo: mande `git --no-pager diff --stat` e desfaça com `git checkout -- <arquivo>`.
(⛔ NÃO rode `manual_figuras.py figuras` nem `manual_word.py` no Windows: as fontes de lá mudam os SVG e as capturas,
e o Word e o PDF precisam de ferramentas que só a nuvem tem.)

```powershell
.\.venv\Scripts\python.exe -m gui.main
```

## A · O menu Help nas três línguas

- [ok ] **View → Language → English**. O menu **Help** tem, nesta ordem: **User manual**, **Technical manual**, um
      traço separador e **About**.
- [ok ] **Help → User manual**: abre `docs\manual\en\MANUAL_USUARIO.pdf` no seu leitor de PDF (o título **Erosion Rate
      — User manual**, **Edition 1 — 2026-12-20**). No **Messages**, uma linha **Info** «Manual opened:
      E:\Erosion Rate\docs\manual\en\MANUAL_USUARIO.pdf.».
- [ok ] **Help → Technical manual**: abre `docs\manual\en\MANUAL_TECNICO.pdf` (**Erosion Rate — Technical manual**).
- [ok ] **View → Language → Português**. O menu **Ajuda**: **Manual do usuário**, **Manual técnico**, o separador,
      **Sobre**. **Ajuda → Manual do usuário** abre `docs\manual\pt\MANUAL_USUARIO.pdf` (**Edição 2**), e o Messages
      diz «Manual aberto: …MANUAL_USUARIO.pdf.».
- [ok ] **View → Language → Español**. O menu **Ayuda**: **Manual de usuario**, **Manual técnico**, o separador,
      **Acerca de**. **Ayuda → Manual técnico** abre o manual técnico em INGLÊS (`docs\manual\en\MANUAL_TECNICO.pdf`):
      não há manual em espanhol.
- [ ok] Feche o leitor de PDF e o programa.

O manual que falta (num nome trocado de propósito, desfeito logo depois):

```powershell
Rename-Item 'docs\manual\en\MANUAL_USUARIO.pdf' 'MANUAL_USUARIO.pdf.fora'
.\.venv\Scripts\python.exe -m gui.main
```

- [ ok] Com a tela em **English**, **Help → User manual**: nada abre, e o Messages mostra uma linha **Error** «The
      manual file E:\Erosion Rate\docs\manual\en\MANUAL_USUARIO.pdf was not found. …». Nenhuma janela de aviso.
- [ok ] Feche o programa.

```powershell
Rename-Item 'docs\manual\en\MANUAL_USUARIO.pdf.fora' 'MANUAL_USUARIO.pdf'
git --no-pager status -s
```

⛔ PARE se o `status` listar algum arquivo.

⭐ **Bate?** Mande um print do menu Help aberto (em inglês) e do Messages com a linha do manual aberto.

## D · O Word e o PDF em inglês

Trabalhe em CÓPIAS (o Word grava o arquivo aberto e o `git status` passaria a acusar):

```powershell
Copy-Item 'docs\manual\en\MANUAL_TECNICO.docx' 'arquivos\MANUAL_TECNICO_en_ed1.docx'
Copy-Item 'docs\manual\en\MANUAL_USUARIO.docx' 'arquivos\MANUAL_USUARIO_en_ed1.docx'
git --no-pager status -s
```

⛔ PARE se o `status` listar algum arquivo.

O manual técnico (`arquivos\MANUAL_TECNICO_en_ed1.docx`; se abrir no «Modo de Exibição Protegido», **Habilitar
Edição**):

- [ok ] A primeira página: **Erosion Rate — Technical manual**, **Edition 1 — 2026-12-20**, os **Contents** com um link
      por seção; o cabeçalho de cada página com o título e a edição.
- [ok ] O **Painel de Navegação**: Contents, Foreword, Introduction (0.1 a 0.3), **1 Scope**, **2 Normative
      references**, **3 Terms, definitions and symbols**, 4 a 22, **Annex A (informative) Traceability matrix** (A.1
      a A.3) e **Bibliography** — as mesmas seções do português, nos mesmos números.
- [ok ] A **Figure 1** (Clause 5) e a **Figure 2** (Clause 17), os mapas mentais em inglês.
- [ ok] Em **12.4 Pipe bend**, as fórmulas **(12.9)** a **(12.16)**, as mesmas do português; clique numa: abre no editor
      de equações. Na **(12.15)**, a unidade **[mm/year]**.
- [ok ] Os nomes da tela no texto são os da tela em inglês (ex.: no começo da Seção 20, o gráfico «Validation tests»
      da «Charts tab»).

O manual do usuário (`arquivos\MANUAL_USUARIO_en_ed1.docx`):

- [ok ] **Erosion Rate — User manual**, **Edition 1 — 2026-12-20**, os Contents, as 17 seções e o **Annex A
      (informative) Warnings and errors** com a **Table A.1** (os textos de aviso e erro da tela em inglês).
- [ok ] As capturas com a tela em INGLÊS (ex.: a **Figure 1**, a janela principal com File, Edit, View, Tools, Help; a
      **Figure 9**, a janela Minimum choke opening depois do Calculate, com a célula em azul).
- [ok ] Os desenhos e os gráficos com os textos em inglês (ex.: a **Figure 21**, o perfil do riser, com as linhas
      visíveis).
- [ok ] Na Seção 6, o menu **Help** com **User manual** e **Technical manual**.
- [ok ] Feche os dois SEM gravar (ou grave, são cópias em `arquivos\`).
- [ok ] Abra `docs\manual\en\MANUAL_TECNICO.pdf` (33 páginas) e `docs\manual\en\MANUAL_USUARIO.pdf` (37 páginas): o
      cabeçalho em cada página, os números das fórmulas à direita, as figuras com as linhas.
- [ok ] Abra `docs\manual\pt\MANUAL_USUARIO.pdf` (37 páginas), Seção 6: a **Ajuda** diz o que **Manual do usuário** e
      **Manual técnico** fazem.

```powershell
git --no-pager status -s
```

⛔ PARE se o `status` listar algum arquivo (desfaça com `git checkout -- <arquivo>`).

⭐ **Bate?** Mande um print de uma página do técnico em inglês com o cabeçalho e uma fórmula numerada.

## F · As leituras para você confirmar (hoje W5, D-2026-12-20-3)

- [ok ] 1. Cada manual em inglês é a **Edition 1** (2026-12-20), dita no Foreword a versão em inglês da edição 2 do
      português: as mesmas seções, figuras, tabelas e fórmulas, nos mesmos números. **Confirmo**?
- [ok ] 2. Os subscritos de palavra das fórmulas vão em inglês ($t_{year}$, $t_{strip}$, $t_{life}$, $e_{allow}$,
      $GF_{carcass}$, $E^{bend}$; no português, $t_{ano}$, $t_{fita}$, $t_{vida}$, $e_{adm}$, $GF_{carcaça}$,
      $E^{curva}$); os nomes do código (módulos, funções, chaves) ficam em português, como no código. **Confirmo**?
- [ok ] 3. Os nomes da tela são os da tela em inglês, na grafia britânica que a tela já usa («colour», «metres»), com
      as citações entre «» como na tela; as seções do manual citadas «Clause N» e «see N.M» (as Diretivas ISO/IEC em
      inglês); a norma citada como no português («DNV-RP-O501, 4.7», «Appendix E», «Table 4-1»). **Confirmo**?
- [ok ] 4. O menu Help abre o PDF LOCAL (`docs\manual\<língua>\MANUAL_*.pdf`, ao lado do programa), não a página do
      GitHub: o manual é o da versão instalada e abre sem rede; a tela em português abre o português, em inglês e em
      espanhol o inglês. **Confirmo**?
- [ok ] 5. Sem o PDF, ou sem um leitor de PDF que o abra, o erro vai ao Messages (uma linha Error), sem janela de aviso;
      aberto, uma linha Info com o caminho. **Confirmo**?

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-20_manuais_en_RESULTADO.md` (uma cópia deste
arquivo, marcada), confira que ela tem as marcas e as duas linhas copiadas, faça o commit dela (`docs: record the
owner's English manuals UI run`) e siga o `scripts/push_gate.ps1` como no handoff
(`docs/handoffs/HANDOFF_2026-12-20_manuais_en.md`), com o ensaio (`PUSH_GATE_DRY`) primeiro: ele tem de terminar em
`SUITE: PASS passed=600 failed=0 errors=0 skipped=2` e `PUSH_GATE: ENSAIO - tudo verde`. Ou mande o RESULTADO na
conversa e peça o push pela nuvem, como da última vez.
