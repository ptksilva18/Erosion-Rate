# Roteiro de validação pela tela — 2026-12-26, o instalador e a licença do primeiro lançamento (D-2026-12-26-4)

O resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-26_instalador_RESULTADO.md` (o dono), DEPOIS de trazer os commits: uma CÓPIA deste arquivo, marcada.

O que entrou: a licença GPL, o instalador e o desinstalador do Windows com a parte do OpenFOAM que o programa usa, e os textos da página do lançamento. Nenhum número muda, e nada do que você já calculou pede outro cálculo.

Este pacote é o último e traz tudo: também os commits dos acabamentos, os da seção da carcaça e do choke, e o aviso novo sobre a janela da areia num choke. Ele toma o lugar do `erosion-rate-2026-12-26-instalador.bundle`, e o instalador que o acompanha toma o lugar do de ontem. Se ainda não trouxe os outros dois, basta este, e os roteiros deles fazem-se com ele, saltando a parte 0 de cada um. Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os commits — PowerShell

O pacote é `erosion-rate-2026-12-27-lancamento.bundle`, em `E:\Erosion Rate\arquivos\`; o `sha256` vem na mensagem da conversa.

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager branch --show-current
git --no-pager log --oneline -1
git --no-pager status -s
(Get-FileHash 'arquivos\erosion-rate-2026-12-27-lancamento.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-27-lancamento.bundle'
```

⛔ PARE se: o ramo não é `main`; o último commit não é `20441fd`, `a84fedf`, `37b44a6` nem `c79592b`; o `status` lista, com um `M`, alguma coisa além do `ROTEIRO_VALIDACAO_UI_2026-12-25_f7_RESULTADO.md`; o hash difere do da mensagem; o `verify` não diz «is okay».

Só se o último commit é `20441fd` ou `a84fedf`: o seu RESULTADO da F7 já vem no pacote, tal como o mandou. A cópia deste computador guarda-se em `arquivos\` e devolve-se a do git, porque um arquivo mudado impediria o passo seguinte:

```powershell
Copy-Item 'docs\sessions\ROTEIRO_VALIDACAO_UI_2026-12-25_f7_RESULTADO.md' 'arquivos\f7_RESULTADO_deste_computador.md'
git restore 'docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-25_f7_RESULTADO.md'
git --no-pager status -s
```

```powershell
git fetch 'arquivos\erosion-rate-2026-12-27-lancamento.bundle' claude/project-thread-m87555
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -10
Select-String -Path 'LICENSE' -Pattern 'Version 3, 29 June 2007'
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

⛔ PARE se o `merge --ff-only` recusar, se o `Select-String` não achar nada ou se a catraca disser outra coisa que não `OK`.
- [ok ] Os 10 commits em cima do `37b44a6`, de baixo para cima:
      1. `docs: license the code under the GNU GPL, version 3 or later`
      2. `feat(cfd): run the sand and the solver of a packed program`
      3. `build(installer): make and prove the Windows installer`
      4. `docs: describe the installer, the licence and the first release`
      5. `docs: record the installer and the licence`
      6. `feat(flow): warn that the erosion of a choke needs a long window`
      7. `docs(manual): say how much the erosion of a choke depends on the window`
      8. `docs: record the window of the sand in a choke`
      9. `test(gates): register the Windows ratchet for the window of a choke`
      10. `docs: bring the installer roteiro up to the last commit`
- [ ok] **`CATRACA: OK`** (sistema win32, 294 vigiados). A referência do Windows já vem no pacote; não há nada para registrar.

A suíte inteira já passou neste computador, numa cópia à parte, com o código deste pacote: 3547 passaram, 12 foram puladas e nenhuma caiu. O `push_gate` corre-a outra vez no fim, e esperam-se os mesmos números.

## 1 · Instalar

O instalador deste mesmo commit já está montado, em `arquivos\instalador_1.0.0\`.

```powershell
(Get-FileHash 'arquivos\instalador_1.0.0\ErosionRate-1.0.0-windows-x64-setup.exe' -Algorithm SHA256).Hash.ToLower()
Get-Content 'arquivos\instalador_1.0.0\SHA256SUMS.txt'
```

⛔ PARE se os dois não forem o `sha256` da mensagem.

Abra-o com dois cliques no Explorador. O programa que você roda do código-fonte continua igual ao lado dele; os dois partilham as configurações (a língua, as pastas, a posição das janelas).

- [ok ] Ele pergunta se é **só para você** ou para todos. Escolha só para você: nenhum pedido de administrador aparece.
- [ok ] A língua é português, inglês ou espanhol, à escolha, e os textos das telas leem-se inteiros, com os acentos certos.
- [ok ] A primeira página fala da licença, do que vem junto e do Microsoft MPI.
- [ok ] Nas partes, há **Tudo, com o solver do CFD**, **Sem o solver do CFD** e **Escolher as partes**. Fique com a primeira.
- [ok ] O Microsoft MPI NÃO aparece para instalar, porque o seu computador já o tem.
- [ok ] No fim, a caixa de abrir o **Erosion Rate** abre o programa, sem janela preta nenhuma por trás. O ícone aparece no menu Iniciar e na barra de tarefas.

## 2 · O programa instalado

- [ok ] **Help → About**: **Version 1.0.0**, e as abas **Licence** e **Third-party notices** mostram os textos inteiros.
- [ok ] **Help → User manual** abre o PDF; a Seção 4 fala do instalador.
- [ok ] **Tools → CFD environment…**: em **Automatic**, o solver é o da pasta em que instalou, em `…\Erosion Rate\solver`. **Test the solver** diz que passou. Se você já tinha escolhido uma pasta à mão, é essa que aparece: escolha **Automatic** só para ver, e cancele.
- [ ok] **File → Open example project**: uma análise calcula com F5 e desenha.
- [ok ] Abra um projeto seu com uma simulação feita: os resultados aparecem como no programa do código-fonte (um choke simulado antes pede outra simulação, e é o que se espera). Feche SEM gravar.

## 3 · Desinstalar

Feche o programa. Em **Configurações → Aplicativos**, escolha **Erosion Rate** e **Desinstalar**.

- [ok ] Ele pergunta se quer tirar também as configurações. Responda **Não**: são as mesmas do programa que você roda do código-fonte.
- [ ok] O menu Iniciar já não o tem, e a pasta da instalação saiu. Os seus projetos e as simulações estão onde estavam.

## 4 · As 6 leituras, para você confirmar (hoje W5; o texto inteiro em `docs/DECISOES.md`, D-2026-12-26-4)

- [ok ] 1. Do OpenFOAM vai só o que o programa usa, sem mudar um byte: 199 MB em vez de 1.2 GB. **Confirmo**?
- [ok] 2. O programa instalado usa primeiro o solver que veio com ele, mesmo havendo um mais novo no computador. **Confirmo**?
- [ok ] 3. Instala-se só para o usuário, sem administrador; quem quiser instala para todos. **Confirmo**?
- [ok ] 4. O desinstalador deixa os projetos, as simulações e o Microsoft MPI; as configurações só saem com um sim. **Confirmo**?
- [ok ] 5. O arquivo sai sem assinatura digital, que é paga: o Windows avisa que não conhece quem o publicou. **Confirmo**?
- [ok ] 6. O nome OpenFOAM aparece no instalador e nos textos de licença, sempre com o aviso de que não há endosso. **Confirmo**?

## 5 · O push e a página

⛔ Só depois dos três roteiros marcados. Mande os RESULTADOS pela conversa e NÃO os grave no git: o instalador é o deste commit, e um commit a mais pediria outra montagem.

```powershell
Set-Location 'E:\Erosion Rate'
Remove-Item Env:PUSH_GATE_DRY -ErrorAction SilentlyContinue
& .\scripts\push_gate.ps1
```

⛔ PARE se não terminar em `PUSH_GATE: PUSH FEITO`.

A página do lançamento segue o passo 5 de `docs/LANCAMENTO.md`, com o texto de `docs/lancamentos/v1.0.0.md`. Se preferir, diga na conversa que quer que eu a prepare.
