# Roteiro de validação pela tela — 2026-12-26, os acabamentos da primeira versão pública (D-2026-12-26-2)

O resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-26_acabamentos_RESULTADO.md` (o dono), DEPOIS de trazer os commits: uma CÓPIA deste arquivo, marcada.

O que entrou: os ícones, os textos dos desenhos que não se cobrem, os botões da aba Model do mesmo tamanho, o Properties sem linha cortada, o About com a versão e a licença, o projeto de exemplo no menu File, e um projeto simulado noutro computador que abre com os resultados válidos.

Nenhum número muda, e nada do que você já calculou pede outro cálculo. Nenhuma simulação corre neste roteiro.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os commits — PowerShell

O pacote é `erosion-rate-2026-12-26-acabamentos.bundle`, em `E:\Erosion Rate\arquivos\`; o `sha256` vem na mensagem da conversa.

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager branch --show-current
git --no-pager log --oneline -1
git --no-pager status -s
(Get-FileHash 'arquivos\erosion-rate-2026-12-26-acabamentos.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-26-acabamentos.bundle'
```

⛔ PARE se: o ramo não é `main`; o último commit não é `20441fd`; o `status` lista alguma coisa além do `ROTEIRO_VALIDACAO_UI_2026-12-25_f7_RESULTADO.md`; o hash difere do da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-26-acabamentos.bundle' claude/project-thread-ryh7zp
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -7
Select-String -Path 'gui\versao.py' -Pattern '1\.0\.0'
Select-String -Path 'core\geometria\lado_livre.py' -Pattern '^def sem_sobrepor'
```

⛔ PARE se o `merge --ff-only` recusar ou se um dos `Select-String` não achar nada.
- [ ] Os 6 commits em cima do `20441fd`, de baixo para cima:
      1. `feat(gui): one icon set, clear drawing texts, About window and example project`
      2. `fix(gui): show every line of the Properties panel whole`
      3. `docs(manual): show the new icons, drawing texts, About window and example project`
      4. `fix(cfd): recognise results simulated on another computer`
      5. `test(gates): register the Windows ratchet reference for the finishing touches`
      6. `docs: record the finishing touches of the first public release`

## 1 · A catraca e a suíte

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

- [ok ] **`CATRACA: OK`** (sistema win32, 291 vigiados). A referência do Windows já vem no pacote: foi registrada numa cópia à parte neste computador. Não há nada para registrar nem para gravar no git.

⛔ PARE se disser outra coisa que não `OK`.

A suíte inteira já passou neste computador, na cópia à parte: `SUITE: PASS passed=3456 failed=0 errors=0 skipped=12`, em 14 minutos. O bloco seguinte repete-a e é **opcional**; o `push_gate` corre-a de qualquer forma no fim.

```powershell
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_acabamentos
Get-Content 'arquivos\vigia\roteiro_acabamentos\status.json' -TotalCount 3
```

- [ok ] (Opcional) A linha esperada: **`SUITE: PASS passed=3456 failed=0 errors=0 skipped=12`**. Cole aqui a que saiu (é a 2.ª linha do `status.json`):
      - vigia: `COLE_AQUI`

⛔ PARE se `failed` ou `errors` não for 0: mande o arquivo `arquivos\vigia\roteiro_acabamentos\log.txt`.

```powershell
.\.venv\Scripts\python.exe -m gui.main
```

Deixe a tela em **English**.

## A · Os ícones e o projeto de exemplo

- [ok ] **File → Open example project**: abre o projeto **Example project**, com 19 análises, todas «Not calculated». O **Save** abre a janela de escolher o arquivo; cancele.
- [ok ] A barra de ferramentas tem três grupos: o arquivo (New, Open, Save, Save As), a análise selecionada (Edit inputs, Recalculate, Duplicate, Delete) e uma análise nova de cada tipo (nove botões). A dica de cada botão diz o que ele faz.
- [ok ] Na árvore, cada análise tem o ícone do tipo dela, o mesmo que está na barra e no menu **Tools**. A coluna **State** lê-se inteira.
- [ok ] O menu **Tools** já não tem a janela de exemplo dos desenvolvedores.
- [ok ] No **Messages**, os avisos têm um triângulo e as informações um círculo com «i».

## B · Os desenhos

Selecione cada análise e aperte F5.

- [ok ] **Erosion 1 — Pipe bend**: as três cotas (R·D no centro da curva, D por baixo da entrada, α ao lado do ponto vermelho) leem-se sem linha por baixo.
- [ok ] **Erosion 2 — Flexible pipe**: o mesmo, com o duto fino.
- [ok ] **Route 1 — Production line**: o número de cada nó fica fora do círculo e longe dos tubos e das cotas; os três eixos têm cada um o seu nome.
- [ ok] **Flexible riser 1**: a altura e a distância escrevem-se ao lado das linhas delas, e não por cima do riser.
- [ok ] Na rota, **3D view**: gire com o botão do meio. Um nome que ia cobrir outro muda de lado.
- [ok ] **CFD setup 1**: os botões por cima do desenho (**Colours**, **Fit view**, **Export…**) têm todos a mesma largura e altura.
- [ok ] Diminua a janela na altura: a legenda por baixo do desenho encolhe e ganha rolagem, e o desenho continua à vista.
- [ok ] **Export…** em SVG da rota, e abra o arquivo no navegador: os textos leem-se, sem se cobrirem.

## C · O Properties e o About

- [ok ] No **Properties** da rota, nenhuma linha aparece cortada ao meio, também depois de estreitar e alargar o painel.
- [ok ] **Help → About**: três abas. **Program** diz **Version 1.0.0** e **Calculation model version 2**. **Licence** e **Third-party notices** dizem que o arquivo não veio com o programa: os dois chegam com o pacote do instalador, que entra por cima deste.
- [ ok] Se usa o Windows no tema escuro: os ícones leem-se nele.
- [ok ] **Help → User manual**: abre a edição 15, de 2026-12-26 (em inglês).
- [ok ] Feche o programa SEM gravar.

## D · O que já estava simulado

- [ok ] Abra um projeto seu com uma simulação feita (**File → Open**), selecione a análise de CFD e aperte F5: o desenho e os resultados aparecem como antes, sem pedir outra malha nem outra simulação. Feche SEM gravar.

## E · As 8 leituras, para você confirmar (hoje W5; o texto inteiro em `docs/DECISOES.md`, D-2026-12-26-2)

- [ok ] 1. Um conjunto só de ícones, desenhado pelo programa, igual em qualquer computador. **Confirmo**?
- [ok ] 2. A barra tem as ações da análise selecionada e uma análise nova de cada tipo. **Confirmo**?
- [ok ] 3. Todos os botões por cima do desenho têm a largura do mais comprido, e não só o Colours. **Confirmo**?
- [ok ] 4. A janela-modelo sai do menu Tools, e o projeto de exemplo abre pelo menu File sem nunca se gravar por cima. **Confirmo**?
- [ok ] 5. A primeira versão pública é a **1.0.0**, outra coisa que a versão do modelo de cálculo, que continua a 2. **Confirmo**?
- [ok ] 6. O texto de uma cota nasce do lado de fora dela; um texto que você já tinha arrastado num projeto antigo pode aparecer deslocado até a largura dele, e **Reset layout** acerta. **Confirmo**?
- [ok ] 7. A legenda toma no máximo 30 % da altura da aba. **Confirmo**?
- [ok ] 8. Uma simulação feita noutro computador vale neste quando as entradas são as mesmas até uma parte em mil milhões. **Confirmo**?

## Depois

Mande o RESULTADO pela conversa. Não o grave no git nem faça o push agora: por cima deste pacote entram o do corte da carcaça e o do instalador, e um commit seu aqui impediria o `merge --ff-only` deles. O push é um só, depois do último, pelo `scripts\push_gate.ps1`, e o RESULTADO segue num dos pacotes.
