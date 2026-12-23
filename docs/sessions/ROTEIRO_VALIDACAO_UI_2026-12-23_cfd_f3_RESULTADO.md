# Roteiro de validação pela tela — 2026-12-23, o escoamento do CFD (a etapa F3, D-2026-12-23-1)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_janela_cfd_escoamento.py` e
`test_execucao_simular.py`; os valores esperados foram lidos da janela principal com o projeto de exemplo e o solver de verdade, no seu
computador (`arquivos/261223_leituras_roteiro_escoamento.py`), numa cópia do repositório. O resultado vai a
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-23_cfd_f3_RESULTADO.md` (o dono), DEPOIS de trazer os commits: uma CÓPIA deste arquivo,
marcada.

O que entrou: a simulação do fluido na malha da análise **CFD setup**, com o solver instalado no computador, sem terminal, com o
andamento na tela e o resultado em desenhos, gráficos e números. A areia ainda não está nela: a erosão por CFD é a etapa seguinte.
Nenhum número da erosão que já existia mudou, e não há nada para instalar. Dois erros meus foram corrigidos. O da F1: o corte do CFD
agora deixa 2 diâmetros de tubo reto entre o plano que a entrada copia e o primeiro componente (a leitura 15). O da F2: a primeira
célula da malha sai do tubo mais largo do corte, e não do mais estreito (a leitura 16). Por isso a geometria cortada do exemplo ficou
maior, a malha dele mudou, e uma malha gerada no roteiro da F2 aparece como de outras entradas.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os commits — PowerShell

O pacote é `erosion-rate-2026-12-23-cfd-f3.bundle` e vem na mensagem da conversa com o `sha256`. Salve SÓ ele em
`E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\` nem em `docs\manual\`).

O RESULTADO da F2, que ficou solto no seu `docs\sessions\`, vem dentro do pacote; a cópia solta sai do caminho antes. Se ela não
estiver lá, o primeiro bloco não faz nada.

```powershell
Set-Location 'E:\Erosion Rate'
$solto = 'docs\sessions\ROTEIRO_VALIDACAO_UI_2026-12-22_cfd_f2_RESULTADO.md'
if (Test-Path -LiteralPath $solto) { Move-Item -LiteralPath $solto -Destination 'arquivos\RESULTADO_cfd_f2_solto.md' }
git --no-pager branch --show-current
git --no-pager ls-remote origin refs/heads/main
git --no-pager log --oneline 5c02e00..HEAD
git --no-pager status -s
(Get-FileHash 'arquivos\erosion-rate-2026-12-23-cfd-f3.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-23-cfd-f3.bundle'
```

O `status` pode listar uma linha só, `?? simulacoes_cfd/`: é a pasta das suas simulações, dentro do repositório. Deixe-a onde está; este
pacote faz o git ignorá-la.

⛔ PARE se: o ramo não é `main`; o `ls-remote` não começa com `5c02e00`; o `log` traz algo; o `status` lista outra coisa; o hash difere
do da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-23-cfd-f3.bundle' claude/project-thread-k1wonf
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -10
git --no-pager log -9 --format='%ae %ce'
Select-String -Path 'core\cfd\comprimentos.py' -Pattern '^FOLGA_D'
Select-String -Path 'core\cfd\numerica.py' -Pattern '^def solucao'
Select-String -Path 'execucao\simular.py' -Pattern '^def simular'
Select-String -Path 'gui\dialogs\cfd_escoamento.py' -Pattern '^class PaginasDoEscoamento'
```

⛔ PARE se o `merge --ff-only` recusar ou se um dos `Select-String` não achar nada.
- [ok ] Os 9 commits em cima do `5c02e00`, de baixo para cima: `docs: record the owner's CFD mesh UI run`,
      `docs: record the confirmed CFD mesh readings`,
      `fix(cfd): keep two diameters of straight pipe after the recycled plane`,
      `fix(cfd): size the first cell from the widest pipe of the cut`,
      `feat(cfd): write, read and judge the steady flow on the structured mesh`,
      `feat(execution): run the flow in parallel, stop it, continue it and lengthen the outlet`,
      `feat(gui): simulate the flow from the CFD setup analysis`, `docs(manual): add the CFD flow to both manuals`,
      `docs: record the third step of the CFD phase`; os e-mails são o noreply.

## 1 · A catraca e a suíte

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

- [ok ] **`CATRACA: PLATAFORMA PENDENTE`** (sistema win32). É o esperado: módulos novos em `core/`.

⛔ PARE se disser `DERIVA`, `VERSÃO` ou qualquer outra coisa que não `PLATAFORMA PENDENTE` ou `OK`.

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py registrar --plataforma
.\.venv\Scripts\python.exe scripts\catraca.py verificar
git add tests/baselines/gates/catraca.json
git add tests/baselines/gates/catraca_referencia_win32.txt
git commit -m "test(gates): register the Windows ratchet reference for the CFD flow"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_cfd_f3
Get-Content 'arquivos\vigia\roteiro_cfd_f3\status.json' -TotalCount 3
```

- [ok ] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 129 vigiados`** e depois **`CATRACA: OK`**.
- [ok ] Os 12 pulados não valem no Windows (11) ou no caso em que cairiam (1). A linha esperada:
      **`SUITE: PASS passed=1772 failed=0 errors=0 skipped=12`**. Cole aqui a linha que saiu, por extenso (é a 2.ª linha do
      `status.json`):
      - vigia: `COLE_AQUI`

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 1784: mande o arquivo
`arquivos\vigia\roteiro_cfd_f3\log.txt`.

```powershell
Copy-Item 'docs\manual\exemplos\projeto_exemplo.json' 'arquivos\exemplo_cfd_f3_261223.json'
.\.venv\Scripts\python.exe -m gui.main 'arquivos\exemplo_cfd_f3_261223.json'
```

Deixe a tela em **English** e **View → Decimal places** em **3**. A pasta dos casos é a que você escolheu no roteiro da malha
(**Tools → CFD environment…**); o escoamento do exemplo ocupa cerca de 130 MB nela.

## A · O teste do solver e o fluido

- [ok ] **Tools → CFD environment…**, **Test the solver**: em poucos segundos, **Test passed: v2606 generated and checked a
      mesh of 2704 cells and simulated the flow on it, in 2 process(es).** **OK**.
- [ ok] Na árvore, **CFD setup 1**, **Edit inputs…**, aba **Flow**, **Calculate**: a tabela do fluido diz densidade **333.333**, velocidade
      média na entrada **15.000 m/s**, Reynolds **1456310.680**, modelo **k-ω SST** e Mach **0.253**.

## B · A simulação do exemplo (cerca de 9 minutos no seu computador)

- [ok ] Aba **Simulate**: **not simulated yet**, e «This computer has 10 physical cores, and this mesh can be divided among up to 234
      processes. Without the "given" mark: 10.».
- [ok ] **Simulate**: a malha se gera antes, se ainda não existe, e os passos aparecem um a um. Quando o solver roda, a janela mostra a
      iteração, os segundos de cada uma e o que falta, no máximo; a tabela mostra cada critério contra o limite dele, e o gráfico dos
      resíduos anda. Feche a janela com **OK**: a simulação continua, e a barra de estado diz em que iteração ela está. Veja também a aba
      **Charts**, com **Flow: residuals** e **Flow: monitors** andando.
- [ok ] Depois da iteração 60, abra de novo a janela, aba **Simulate**, **Stop**: em cerca de 10 segundos aparece **did not converge: it
      was stopped at iteration …**, e o botão vira **Continue**.
- [ ok] **Continue**, e deixe ir até o fim: **converged at iteration …**, entre 350 e 450 conforme
      onde você parou (parando na 62, acaba na 362). Os critérios da tabela ficam todos com ✓. **OK**.

## C · O resultado

- [ok ] No Messages, **Flow of CFD setup 1: converged at iteration …**, em informação, e um aviso: **The computed pressure difference
      would change the density of the fluid by 7.528 %, more than the 4.500 % accepted**. O aviso é verdadeiro: a queda de pressão da
      redução é grande para a pressão de 125 bara do exemplo.
- [ ok] Aba **Results**, a seção **Flow on disk**. As últimas casas podem mudar com a iteração em que a conta acabou: a queda de pressão
      **713079.071 Pa**; a maior velocidade **76.305 m/s**; a tensão média na parede do alvo **516.855 Pa**; o y⁺ médio **86.605**; o
      atrito da entrada **−8.163 %** do de um tubo longo; a mudança de densidade **7.528 %**; e **none** no fluido que volta pela saída.
- [ok ] Aba **Model**, caixa ao lado do título: **Flow: velocity on the section** (o fluido que acelera na redução),
      **Flow: pressure on the section**, **Flow: velocity on the cross section**, e as três em 3D (**wall shear stress**, **wall
      pressure** e **y⁺ on the wall**), com a faixa de cores embaixo e o menor e o maior valor na legenda.
- [ ok] Com **Flow: velocity on the section** escolhido, **Export…** em PNG, para `arquivos\`: a imagem tem os números da faixa de cores
      legíveis.
- [ ok] Aba **Charts**, caixa **Chart:** e **Draw**: **Flow: residuals**, **Flow: monitors** e **Flow: wall along the
      pipe**.

## D · Outras entradas, e recomeçar

- [ok ] **Edit inputs…**, aba **Flow**, **Wall roughness** = 50, **Calculate**; aba **Simulate**: **simulated until … with other inputs**.
      Volte a rugosidade para 0, **Calculate**: o resultado vale outra vez, sem simular de novo.
- [ok ] **Start over**: a pergunta diz que o escoamento calculado será apagado. Responda **No**. **Cancel**.
- [ok ] Opcional: **Measure the best number**, na aba **Simulate**, roda as primeiras iterações com quatro números de processos (2 minutos)
      e fica com o melhor para o seu computador.
- [ ok] Feche o programa SEM gravar.

Opcional: as duas provas que eu rodei no seu computador antes de entregar deixaram cópias do repositório e os casos simulados em
`arquivos\prova_f3` e `arquivos\prova_f3b` (algumas centenas de MB) e os pacotes delas ao lado; a da F2, `arquivos\prova_f2`, também pode estar
lá. Nada disso é usado; para apagar:

```powershell
Remove-Item -LiteralPath 'E:\Erosion Rate\arquivos\prova_f3' -Recurse -Force
Remove-Item -LiteralPath 'E:\Erosion Rate\arquivos\prova_f3b' -Recurse -Force
Remove-Item -Path 'E:\Erosion Rate\arquivos\erosion-rate-prova-cfd-f3-*.bundle*'
```

## F · As dezesseis leituras, para você confirmar (hoje W5; o texto inteiro em `docs/DECISOES.md`, D-2026-12-23-1)

- [ok ] 1. A areia passa para a etapa seguinte (F4), junto com a erosão por impacto e a comparação com os ensaios do Apêndice E. O plano a
      punha nesta. A tela e os manuais dizem que esta versão ainda não calcula a erosão por CFD. **Confirmo**?
- [ ok] 2. O fluido é um só, a mistura da análise de base, com a densidade e a viscosidade dela: gotas, filme e golfada não estão nele.
      **Confirmo**?
- [ok ] 3. A turbulência é a do modelo k-ω SST; o automático usa o laminar quando o Reynolds não passa de 2300 no domínio, e avisa entre
      2300 e 4000. **Confirmo**?
- [ok ] 4. A densidade é constante. A pressão absoluta que você informa só serve para avisar: do Mach acima de 0.3, antes, e da mudança de
      densidade acima de 4.5 %, depois. **Confirmo**?
- [ok ] 5. A entrada copia a velocidade e a turbulência de um plano a 5 D adiante, até o escoamento ficar o de um tubo longo. A saída tem
      pressão zero: toda pressão mostrada é a diferença para ela. **Confirmo**?
- [ok ] 6. A parede começa lisa. A rugosidade se informa em grão de areia equivalente, o das tabelas de tubos comerciais, e o atrito segue a
      fórmula de Colebrook. **Confirmo**?
- [ok ] 7. A conta convergiu quando os resíduos estão abaixo de 0.001 e, nas últimas 100 iterações, a queda de pressão e a tensão na parede
      do alvo variam menos de 0.1 %. São valores de início, tirados das geometrias que simulei até o fim, e se editam. **Confirmo**?
- [ok ] 8. As três relaxações começam em 0.7 e se editam; elas não mudam o resultado convergido. **Confirmo**?
- [ok ] 9. O máximo começa em 3000 iterações por corrida. Quem chega a ele aparece como não convergido, com aviso, e pode ser continuado.
      **Confirmo**?
- [ok ] 10. Se o fluido volta pela saída, o programa a alonga 5 D, até 2 vezes, refaz a malha e continua; o comprimento novo passa a ser o
      da análise, e o Messages diz. Com zero vezes, ele só avisa. **Confirmo**?
- [ok ] 11. O número de processos começa nos núcleos físicos do computador; há uma medida que acha o melhor. A escolha fica no computador, e
      não no projeto. **Confirmo**?
- [ok ] 12. Há um escoamento por análise no disco. Recomeçar do zero pergunta antes de apagar; uma malha nova apaga o escoamento da
      anterior. **Confirmo**?
- [ok ] 13. Alguns escoamentos oscilam, como o de um tê de perna cega de 0.2 D, e uma simulação permanente não os representa. O programa
      avisa e não faz média; a simulação no tempo fica para a F5, com o choke. **Confirmo**?
- [ok ] 14. O programa confere sozinho e avisa: o atrito do trecho de entrada a mais de 10 % do de um tubo longo, o y⁺ fora da faixa, a
      densidade e o refluxo. **Confirmo**?
- [ok ] 15. Um erro meu da F1, corrigido: entre o plano que a entrada copia e o primeiro componente ficam agora 2 D de tubo reto. Sem eles,
      a tensão numa curva saía 19 % errada. O trecho a montante mínimo passa de 5 D a 7 D, e uma malha que estava no mínimo se gera de
      novo. **Confirmo**?
- [ok ] 16. Outro erro meu, da F2, corrigido: a altura da primeira célula sai agora do tubo mais largo do corte, e não do mais estreito do
      alvo. Numa redução de 100 para 50 mm, do jeito antigo a malha não servia para o tubo de antes dela: o atrito ali saía 16.1 %
      abaixo do de um tubo longo, e agora sai 8.2 %. As malhas de redução e de solda se geram de novo. **Confirmo**?

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-23_cfd_f3_RESULTADO.md` (uma cópia deste arquivo, marcada, com a
linha da suíte colada). Depois, um bloco de cada vez:

```powershell
Set-Location 'E:\Erosion Rate'
git add docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-23_cfd_f3_RESULTADO.md
git commit -m "docs: record the owner's CFD flow UI run"
git --no-pager status -s
$env:PUSH_GATE_DRY = "1"
& .\scripts\push_gate.ps1
Remove-Item Env:PUSH_GATE_DRY
```

⛔ PARE se o `status` listar algo, ou se o ensaio não terminar em `SUITE: PASS passed=1772 failed=0 errors=0 skipped=12` e
`PUSH_GATE: ENSAIO - tudo verde`.

```powershell
& .\scripts\push_gate.ps1
git --no-pager ls-remote origin refs/heads/main
git --no-pager rev-parse HEAD
```

O veredito: o `ls-remote` = o `rev-parse HEAD`. ⚠️ O commit da catraca do Windows nasce no SEU PC: se preferir o push pela
nuvem, mande o arquivo `tests\baselines\gates\catraca.json` e o `catraca_referencia_win32.txt` da mesma pasta.
