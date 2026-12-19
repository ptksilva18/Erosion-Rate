# Roteiro de validação pela tela — 2026-12-19, o complemento das camadas: o perfil 2D com a legenda (BUGS.md §23)

O seu print do roteiro das camadas: «2D quando cria não acompanha a tabela com os resultados, olha o 3D, deveria
ficar igual ao 3d». Reproduzido aqui na janela maximizada: depois de passar pela vista 3D, todo desenho 2D da aba
Model (o perfil, a seção, a erosão) esticava a aba para baixo da área visível, e a legenda e as notas ficavam
embaixo, só pela barra de rolagem da aba. Era DE ANTES (já no `82b426a`, da fase 5). O conserto é um commit só da
tela; nenhum número mudou e a catraca não muda.

Este complemento vem por cima do pacote das camadas (`c182b64`), em qualquer ponto do roteiro das camadas em que
você esteja: os dois commits novos entram por `cherry-pick`, por cima dos seus (o registro do win32 e o RESULTADO,
se você já os fez). Os hashes dos dois commits no seu PC vão ser outros que os daqui: é o esperado.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os 2 commits — PowerShell

O pacote tem um NOME NOVO, `erosion-rate-2026-12-19-camadas-perfil.bundle`, e vem na mensagem da conversa com o
`sha256`. Salve SÓ ele em `E:\Erosion Rate\arquivos\`.

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log --oneline -4
git merge-base --is-ancestor c182b64 HEAD; $LASTEXITCODE
(Get-FileHash 'arquivos\erosion-rate-2026-12-19-camadas-perfil.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-19-camadas-perfil.bundle'
```

⛔ PARE se: o `$LASTEXITCODE` não é `0` (o pacote das camadas não entrou: faça antes o §0 do roteiro das camadas); o
`status` lista algo que não seja o seu `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_camadas_RESULTADO.md` (ou uma
linha ` M` de um arquivo que você não mexeu de propósito); o hash difere do da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-19-camadas-perfil.bundle' claude/project-thread-67cxmg
git cherry-pick c182b64..FETCH_HEAD
git --no-pager log --oneline -3
Select-String -Path 'gui\desenhos\vista_modelo.py' -Pattern 'return QSize\(MINIMO_VISTA\)'
```

⛔ PARE se o `cherry-pick` disser `CONFLICT` (rode `git cherry-pick --abort` e me mande a saída) ou se o
`Select-String` não achar nada.
- [ok ] Os 2 commits no topo, de baixo para cima: `fix(gui): keep the legend and notes in view under the 2D drawing
      after the 3D view` e `docs: record the 2D drawing that pushed the legend out of view after the 3D view`.
- [ok ] O `Select-String` mostra `return QSize(MINIMO_VISTA)`.

## 1 · A catraca e a suíte

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

- [ok ] **`CATRACA: OK`** (se você já registrou o win32 das camadas) ou **`CATRACA: PLATAFORMA PENDENTE`** (se ainda não:
      siga o §1 do roteiro das camadas, o registro e o commit, e volte aqui).

⛔ PARE se disser `DERIVA`, `VERSÃO` ou outra coisa.

```powershell
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_camadas_perfil
```

- [ok ] A última linha do vigia: **`SUITE: PASS passed=504 failed=0 errors=0 skipped=2`** (uma régua nova; o roteiro
      das camadas dizia 503). Copie a linha no RESULTADO das camadas.

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 506.

## G · O perfil 2D com a legenda e as notas (no RESULTADO das camadas, como Parte G)

Com a janela MAXIMIZADA, como no seu print:
- [ok ] Abra o seu `arquivos\camadas.json` (ou refaça a Erosion 1 e o riser da Parte A), selecione o **Riser flexível 1**
      e **Recalcular**. Aba **Modelo**, **Perfil**: embaixo do desenho, a legenda (**Comprimento do riser do topo ao TDP
      (arco)** … **Perda de espessura anual E_L,y**) e as notas (**Vista desenvolvida: …**), SEM barra de rolagem na
      aba Modelo.
- [ok ] **Vista 3D** e de volta ao **Perfil**: a legenda e as notas continuam à vista (era aqui que elas sumiam), sem
      barra de rolagem.
- [ok ] **Seção transversal**, e depois a **Erosão 1** (o desenho da curva do flexível): a legenda e as notas à vista
      nos dois, sem barra de rolagem.
- [ ok] Mude o tamanho da janela (restaure e maximize de novo): o desenho fica com a sobra, a legenda e as notas
      sempre embaixo, à vista.

⭐ **Bate?** Mande um print do perfil depois da vista 3D, com a janela maximizada.

## O push

Do jeito do handoff das camadas (`docs/handoffs/HANDOFF_2026-12-19_camadas.md`), com o RESULTADO das camadas
(com a Parte G) commitado; o ensaio do `push_gate.ps1` agora termina em `SUITE: PASS passed=504 failed=0 errors=0
skipped=2`.
