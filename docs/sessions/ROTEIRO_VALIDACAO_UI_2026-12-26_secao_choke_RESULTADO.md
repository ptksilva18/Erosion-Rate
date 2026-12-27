# Roteiro de validação pela tela — 2026-12-26, a seção da carcaça e o jato do choke (D-2026-12-26-1)

O resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-26_secao_choke_RESULTADO.md` (o dono), DEPOIS de trazer os commits: uma CÓPIA deste arquivo, marcada.

O que entrou: a seção da carcaça exata que se lê, com a parede exata e o metal da tira; as cores suaves sem dentes; as leituras da F7 confirmadas; e o conserto de um defeito do choke no CFD, publicado com a F5: no exemplo, o escoamento no tempo tinha um jato de 300 m/s que nenhum fluido faz, e os números da erosão dele não valiam.

Nenhum número das fórmulas da norma muda, nem de uma simulação que não seja de um choke. **Um choke que você já simulou pede outra malha e outra simulação.** Nenhuma simulação corre neste roteiro.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo. Se ainda não fez o roteiro dos acabamentos, faça-o primeiro ou depois deste, como preferir: este pacote já os traz.

## 0 · Trazer os commits — PowerShell

**Se você já trouxe o pacote do instalador, ou vai trazê-lo, salte esta parte**: ele tem tudo, também o aviso novo da janela do choke, que o pacote desta parte não tem.

O pacote é `erosion-rate-2026-12-26-secao-choke.bundle`, em `E:\Erosion Rate\arquivos\`; o `sha256` vem na mensagem da conversa.

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager branch --show-current
git --no-pager log --oneline -1
git --no-pager status -s
(Get-FileHash 'arquivos\erosion-rate-2026-12-26-secao-choke.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-26-secao-choke.bundle'
```

⛔ PARE se: o ramo não é `main`; o último commit não é `20441fd` nem `a84fedf`; o `status` lista, com um `M`, alguma coisa além do `ROTEIRO_VALIDACAO_UI_2026-12-25_f7_RESULTADO.md`; o hash difere do da mensagem; o `verify` não diz «is okay».

O seu RESULTADO da F7 já vem no pacote, tal como o mandou na conversa. A cópia deste computador guarda-se em `arquivos\` e devolve-se a do git, porque um arquivo mudado impediria o passo seguinte:

```powershell
Copy-Item 'docs\sessions\ROTEIRO_VALIDACAO_UI_2026-12-25_f7_RESULTADO.md' 'arquivos\f7_RESULTADO_deste_computador.md'
git restore 'docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-25_f7_RESULTADO.md'
git --no-pager status -s
```

```powershell
git fetch 'arquivos\erosion-rate-2026-12-26-secao-choke.bundle' claude/project-thread-k1wonf
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -13
Select-String -Path 'core\cfd\energia.py' -Pattern '^VEZES_MAXIMO = 3\.0'
Select-String -Path 'core\cfd\choke\corpo.py' -Pattern 'na_subida: float = 0\.45'
```

⛔ PARE se o `merge --ff-only` recusar ou se um dos `Select-String` não achar nada.
- [ ] Os commits em cima do `a84fedf`, de baixo para cima:
  - `e1bb9e3` fix(ui): draw smooth colours without teeth across thin cells
  - `6259c1b` fix(ui): draw the smooth colours of cut cells where the plane is
  - `e5a4d02` test: fail when an error is raised inside a gesture
  - `e5f918c` fix(ui): draw the exact wall and the metal of the strips of a carcass
  - `8121e12` feat(flow): check the energy of the fluid against the one it came in with
  - `3578de0` fix(flow): warn of a Courant number above 20 with any fluid
  - `e381905` fix(mesh): keep the layers of the choke plug thick where the jet crosses them
  - `d1a2699` docs: confirm the readings of the layers and the exact carcass
  - `baa1ab0` test: check both ends of a side that the line of centres misses
  - `59a19e6` docs(flow): bring the measured limits of the choke layers up to date
  - `e149d34` docs(manual): bring the choke example and the carcass section up to date
  - `d2b0963` test(gates): register the Windows ratchet reference for the choke and section fixes
  - e o último, `docs: record the carcass section and the choke fix`.

## 1 · A catraca e a suíte

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

- [ok ] **`CATRACA: OK`** (sistema win32, 294 vigiados). A referência do Windows já vem no pacote. Não há nada para registrar nem para gravar no git.

⛔ PARE se disser outra coisa que não `OK`.

A suíte inteira já correu neste computador, numa cópia à parte com o código deste pacote: 3522 passaram, 12 foram saltadas e 2 caíram, as duas que conferem o apêndice das mensagens nos manuais. Essa cópia ainda tinha os manuais de antes; os deste pacote já trazem a mensagem nova, e no Linux a suíte inteira passa com eles (3532, e 4 saltadas). Não precisa de a repetir: ela corre outra vez no pacote do instalador e no `push_gate`.

## A · A seção da carcaça

```powershell
.\.venv\Scripts\python.exe -m gui.main 'arquivos\carcaca_simulada_copia_medida\carcaca_simulada.json'
```

Deixe a tela em **English** e selecione a **CFD setup 6**. Se ela pedir, aperte F5.

- [ok ] Na aba **Model**, **Flow: velocity on the cross section**, o desenho do seu print. A linha vermelha da parede é lisa, sem cantos, e em cinzento está o metal da tira: o gancho, a alma e o vão entre as duas voltas leem-se. A legenda vai de 0 a 24.342 m/s.
- [ok ] Aproxime com a roda do mouse até a parede: as cores passam de uma para a outra sem dentes.
- [ok ] **Colours → One colour per cell**: cada célula tem a cor do valor calculado nela, como antes, e a legenda vai de 0.422 a 24.342 m/s. Volte para **Smooth values**.
- [ok ] **Flow: velocity on the section**, o corte pelo eixo: o metal de cada tira aparece no lugar dela, dos dois lados do duto. A nota por baixo diz que em cinzento está o metal da tira.
- [ok ] Os números da aba **Results** são os de antes: o pico, 0.752 mm/ton.

Feche o programa SEM gravar.

## B · O choke

```powershell
.\.venv\Scripts\python.exe -m gui.main
```

- [ok ] **File → Open example project**, selecione a **CFD setup 4** e aperte F5. Na aba **Model**, os desenhos **Mesh** mostram o choke. Na página **In time** da janela da análise, o **Largest Courant number** é 20.
- [ok ] Ponha 40 no lugar do 20: sai um aviso, também com este fluido, que não se comprime. Ele diz que acima de 20 a pressão pode cair, nas células finas, a valores que não existem, com jatos que nenhum fluido faz. Cancele a janela.
- [ok ] Feche SEM gravar. O choke já foi simulado de novo neste computador, num projeto à parte. Veja se acabou:

```powershell
Get-Content 'arquivos\choke_simulado_novo\andamento.txt' -Tail 2 -Encoding UTF8
```

A última linha tem de ser `FIM`. Se ainda não é, deixe este passo e o seguinte para depois.

```powershell
.\.venv\Scripts\python.exe -m gui.main 'arquivos\choke_simulado_novo\choke_simulado.json'
```

- [ok ] Selecione a **CFD setup 4** e aperte F5. Na aba **Model**, em **Flow in time: velocity at an instant**, a escala vai até umas dezenas de m/s, e não a 300. Na aba **Results**, o pico está no obturador (**plug**), 0.179 mm/ton; antes do conserto eram 0.50 a 0.54. O manual traz 0.129, da mesma simulação noutro computador: o escoamento de um choke muda devagar, e com esta janela o pico depende do trecho que se simulou.
- [ok ] Em **Messages** há um aviso sobre isso: a janela em que a areia anda dura 100 D/U, e o programa pede 300. No seu computador correu também uma simulação com 300 D/U, e deu 0.157 mm/ton (manual técnico, 26.14).
- [ok ] Feche SEM gravar e abra o choke antigo, o do roteiro da F5, `arquivos\choke_simulado\`: a **CFD setup 4** diz que o que está em disco é de outras entradas. É o que se espera: a malha de um choke mudou, e aquela simulação tinha o defeito.
- [ok ] **Help → User manual** e **Help → Technical manual** (as edições 16 em português e 15 em inglês): no do usuário, os capítulos 24, 25 e 29; no técnico, 25.6, 25.7, 25.9, 26.12, 26.14 e 30.2.

Feche o programa SEM gravar.

## C · As 11 leituras, para você confirmar (hoje W5; o texto inteiro em `docs/DECISOES.md`: as 9 primeiras na D-2026-12-26-1, as duas últimas na D-2026-12-27-1)

- [ok ] 1. Onde o plano corta as células fora do centro, a cor suave é a do lugar em que ele passa. **Confirmo**?
- [ok ] 2. A legenda desses desenhos diz o menor e o maior do que se desenha; as tabelas, os gráficos e a erosão continuam com os calculados. **Confirmo**?
- [ok ] 3. A parede da seção é a exata, e não a dos lados da malha. **Confirmo**?
- [ok ] 4. O metal da tira aparece em cinzento só para ler o desenho; sem a largura da tira, os braços dos ganchos não aparecem, e uma nota o diz. **Confirmo**?
- [ok ] 5. Perto das duas pontas do corte e numa curva fechada demais, a parede é a da malha, sem o metal. **Confirmo**?
- [ok ] 6. As camadas do obturador tomam 0.45 da célula que cortam onde o jato as atravessa; um choke já simulado simula-se de novo, e em 54 chokes sorteados o verificador recusa 6 malhas, e não 3. **Confirmo**?
- [ok ] 7. O aviso do Courant acima de 20 sai com qualquer fluido. É um aviso, e não uma recusa. **Confirmo**?
- [ok ] 8. Um lugar em que o fluido tem mais de 3 vezes a energia com que entrou dá um aviso, em qualquer simulação. **Confirmo**?
- [ok ] 9. O choke do projeto de exemplo corre com o Courant em 20, e os manuais trazem os números novos. **Confirmo**?
- [ok ] 10. Num choke, uma janela da areia menor que 300 D/U dá um aviso, e não uma recusa; o valor de início continua a ser 100. **Confirmo**?
- [ok ] 11. O exemplo do choke fica com 100 D/U, e os manuais dizem ao lado o que deu a janela de 300. **Confirmo**?

## Depois

Mande o RESULTADO pela conversa. Não o grave no git nem faça o push agora: por cima deste pacote entra o do instalador, e um commit seu aqui impediria o `merge --ff-only` dele. O push é um só, depois do último, pelo `scripts\push_gate.ps1`.
