# Roteiro de validação pela tela — 2026-12-25, a vista 3D, as cores, as equações e a parede que recua (a etapa F6, D-2026-12-25-1 a -4)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_navegador3d.py`, `test_janela_cores_campo.py`, `test_janela_equacoes.py` e `test_janela_cfd_recuo.py`; os valores esperados foram lidos da janela principal com o projeto de exemplo e o solver de
verdade, no seu PC e no Linux (`arquivos/261225_leituras_roteiro_f6.py`), numa cópia do repositório. O resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-25_f6_RESULTADO.md` (o dono), DEPOIS de trazer os commits: uma CÓPIA deste arquivo, marcada.

O que entrou: o mouse e as vistas padrão da vista 3D, as cores suaves dos campos do CFD com a paleta do azul ao vermelho, a janela das equações do usuário e a parede que recua com a erosão, a F6 do plano.

Nenhuma análise que você já tem muda de número, e nenhum cálculo do CFD já feito pede outro. Só uma etapa da parede que recua corre no roteiro (parte D), uns 7 minutos no seu PC: o resto do caso já está pronto em `arquivos\recuo_simulado\`.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os commits — PowerShell

O pacote é `erosion-rate-2026-12-25-f6.bundle`. Já o deixei em `E:\Erosion Rate\arquivos\`; o `sha256` vem na mensagem da conversa.

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager branch --show-current
git --no-pager log --oneline -1
git --no-pager status -s
(Get-FileHash 'arquivos\erosion-rate-2026-12-25-f6.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-25-f6.bundle'
```

⛔ PARE se: o ramo não é `main`; o último commit não é `7b6b4dd`; o `status` lista outra coisa além do `ROTEIRO_VALIDACAO_UI_2026-12-24_cfd_sonda_choke_RESULTADO.md`; o hash difere do da mensagem; o `verify` não diz «is okay».

O pacote já traz esse RESULTADO, byte a byte. A cópia solta sai do caminho primeiro (se o `status` não o listou, pule este bloco):

```powershell
Move-Item 'docs\sessions\ROTEIRO_VALIDACAO_UI_2026-12-24_cfd_sonda_choke_RESULTADO.md' 'arquivos\' -Force
git --no-pager status -s
```

```powershell
git fetch 'arquivos\erosion-rate-2026-12-25-f6.bundle' claude/project-thread-k1wonf
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -16
git --no-pager log -15 --format='%ae %ce'
Select-String -Path 'core\geometria\camera3d.py' -Pattern '^class Camera'
Select-String -Path 'core\equacoes\equacao.py' -Pattern '^class Equacao'
Select-String -Path 'core\cfd\recuo.py' -Pattern '^class Avanco'
```

⛔ PARE se o `merge --ff-only` recusar ou se um dos `Select-String` não achar nada.
- [ok ] Os 15 commits em cima do `7b6b4dd`, de baixo para cima:
      1. `docs: record the owner's UI run of the probe, the choke and the 3D views`
      2. `docs: confirm the readings of the probe, the choke and the 3D views`
      3. `feat(geometry): camera of the 3D view, with no pole and any pivot`
      4. `feat(view3d): full rotation, standard views and the usual mouse of CAD`
      5. `feat(geometry): smooth values of a cell field and its colour range`
      6. `feat(cfd-fields): smooth colours, blue-to-red palette and colour range of the CFD fields`
      7. `feat(equations): user equations over the CFD results, with units and places`
      8. `feat(equations): drawings of the user equations on the cut, the section, the wall and in time`
      9. `feat(equations): equations kept with the analysis, single numbers and ready examples`
      10. `feat(ui): a window to write equations, and their drawings, charts and results`
      11. `feat(cfd): wall that recedes with the erosion, stage by stage`
      12. `feat(ui): the Receding wall page, its drawings, charts and report section`
      13. `docs(manual): explain the 3D mouse, the colours, the equations and the receding wall`
      14. `test: check four things a planted defect could break unseen`
      15. `docs: record the 3D view, the colours, the equations and the receding wall`
      Os e-mails são o noreply.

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
git commit -m "test(gates): register the Windows ratchet reference for the equations and the receding wall"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_f6
Get-Content 'arquivos\vigia\roteiro_f6\status.json' -TotalCount 3
```

- [ ok] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 260 vigiados`** e depois **`CATRACA: OK`**.
- [ok ] A linha esperada: **`SUITE: PASS passed=3154 failed=0 errors=0 skipped=12`**. Cole aqui a linha que saiu, por extenso (é a 2.ª linha do `status.json`):
      - vigia: "SUITE: PASS passed=3154 failed=0 errors=0 skipped=12 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=695.9s",
 "ok": true,

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 3166: mande o arquivo `arquivos\vigia\roteiro_f6\log.txt`.

Agora o projeto das partes A a D. É o de exemplo, com a **CFD setup 5** já simulada, até à terceira das quatro etapas da parede que recua. Os números são de exemplo: uma curva de gás com areia.

```powershell
.\.venv\Scripts\python.exe -m gui.main 'arquivos\recuo_simulado\recuo_simulado.json'
```

Deixe a tela em **English** e **View → Decimal places** em **3**.

## A · O mouse e as vistas

- [ok ] Escolha **Erosion 1**, aba **Model**, e na caixa ao lado do título **3D view**. Arraste com o **botão do meio** em cima da curva: ela gira em volta do ponto que está debaixo do cursor. Continue a arrastar para cima, sem parar: a vista passa por cima da peça e dá a volta inteira.
- [ ok] **Ctrl** com o arraste do meio move, **Shift** com ele aproxima, e a **roda** aproxima no ponto debaixo do cursor. Arraste com o **botão direito**: marca a região, e a vista vai a ela. Um clique do direito abre o menu das vistas.
- [ ok] **View → 3D view → Shift + drag moves, Ctrl + drag zooms**: os dois trocam. Escolha o que preferir; o programa lembra.
- [ok ] Os botões em cima da vista: **Isometric, Front, Back, Left, Right, Top, Bottom**, a **Starting view**, a anterior e a seguinte. No teclado numérico, **0** é a isométrica, **1** a de frente, **8** a de cima e **4** a anterior; **H** volta à vista em que ela abriu. Clique também numa ponta dos eixos
      do canto: esse eixo fica de frente.
- [ok ] Faça o mesmo em **Route 1** e em **CFD setup 5**, desenho **3D view**: os gestos são os mesmos.

## B · As cores dos campos

- [ok ] **CFD setup 5**, aba **Model**, desenho **Flow: velocity on the section**: as cores passam de uma célula à outra sem degrau, do azul ao vermelho.
- [ok ] Botão **Colours → One colour per cell**: volta o desenho de antes, com a cor de cada célula. Volte a **Smooth values**. O número da legenda não muda de um para o outro.
- [ok ] **Colours → Number of colours → 20**, e depois **Continuous**. **Colours → Palette**: há quatro.
- [ok ] **Colours → Range of values…**: marque o máximo e escreva um valor menor que o do desenho. O que passa dele fica com a cor da ponta, e a nota diz que a faixa foi pedida. **Colours → Range of the drawing** desfaz.
- [ok ] Desenho **Erosion: wall map in 3D**: as mesmas cores na parede. **Colours → Logarithmic scale** mostra também onde a areia tira pouco. Desligue de novo.

## C · As equações

- [ok ] Com a **CFD setup 5** escolhida, **Tools → CFD equations…**, **New → Pressure coefficient**: a expressão é **p/(0.5*rho_m*U_m^2)**, e embaixo sai **The equation is right. The result is a number without a unit and appears in: Model, on the section through the axis; Model, on the cross-section; Model, on the wall in 3D.**
- [ok ] **New → Empty**. No nome, **dp**; na expressão, **dp**; na unidade, **kPa**: **The equation is right. The result comes in [kPa] and appears in: Charts, over the iterations; Results, as a number.**
- [ok ] **New → Empty**, nome **teste**, expressão **p + u.mag**: **The units do not match: [Pa] on one side and [m/s] on the other ([1] is a number without a unit).**, com o pedaço errado marcado. Troque a expressão por **maximum(E_rate, target)** e a unidade por **mm/year**: fica certa.
- [k ] **OK**. Na aba **Model** há três desenhos **Eq. Pressure coefficient: …**; na aba **Charts**, **Eq. dp: iterations**, com **the last value is 5.902**; na aba **Results**, seção **Equations**: **dp [kPa]** 5.902 e **teste [mm/year]** 0.143.

      | | seu PC | Linux |
      |---|---:|---:|
      | **dp [kPa]** | 5.902 | 5.900 |
      | **teste [mm/year]** | 0.143 | 0.147 |

- [ ok] Escreva uma sua, se quiser: a lista **What an equation can use** tem as variáveis, com a unidade de cada uma, e dois cliques põem o nome na expressão.

## D · A parede que recua

- [ok ] **CFD setup 5**, **Edit inputs…**, página **Receding wall**: ligada, **Compute up to 20.000** anos, **By their number, all equal**, **4** etapas, parede de **6.000** mm. O estado: **stopped at 15.000 years, with 3 stage(s) finished…**. A tabela tem as três primeiras etapas.
- [ok ] Aperte **Continue**. A quarta etapa refaz o escoamento e a areia na parede gasta, em uns **7 minutos** no seu PC; dá para fechar a janela e continuar a trabalhar. No fim: **reached the 20.000 years asked for, in 4 stage(s)…**.
- [ok ] A tabela:

      | Stage | Highest rate [mm/year], seu PC | Linux | Depth at the end [mm], seu PC | Linux |
      |---:|---:|---:|---:|---:|
      | 1 | 0.143 | 0.147 | 0.717 | 0.734 |
      | 2 | 0.157 | 0.159 | 1.489 | 1.528 |
      | 3 | 0.194 | 0.208 | 2.433 | 2.485 |
      | 4 | 0.258 | 0.270 | 3.362 | 3.465 |

      O lugar mais fundo fica logo depois do fim da curva, **s = 2.965 m, a 3.47°**. O programa avisa que, com etapas mais curtas, a profundidade mudaria uns **13 %**: é o esperado, porque o exemplo tem só quatro para caber numa sessão.
- [ok ] Aba **Results**, seção **Wall receding with the erosion**: a vida **sem** o recuo é de **41.832** anos, com a taxa da parede de projeto o tempo todo.
- [ok ] Aba **Charts**, **Receding wall: depth over time**: a linha da parede que recua passa por cima da linha sem o recuo, e a do modelo empírico está muito acima das duas. **Receding wall: along the pipe**: uma curva por etapa.
- [ ok] Aba **Model**, **Receding wall: depth in 3D**: a barra por baixo muda de etapa. **Receding wall: the cavity, along the flow**: a parede de projeto em preto, a gasta em vermelho, na mesma escala nos dois sentidos.
- [ok ] Página **Erosion**, **Save report…** em PDF, para `arquivos\`: o relatório traz as equações e a parede que recua.

## E · O que não muda, e os manuais

- [ok ] **File → Open…**, sem gravar o de antes, e abra `arquivos\exemplo_sonda_choke.json`, o do roteiro anterior. **CFD setup 3**: os números são os de antes (a perda média na face da ponta, **0.019** mm/ton), e nenhuma página diz que o que está em disco é de outras entradas. A página **Receding wall** está desligada.
- [ok ] **Help → User manual** e **Help → Technical manual**: abrem as edições novas (a 14 em português, a 13 em inglês). No do usuário, os capítulos 11, 26 e 27; no técnico, as seções 19.3, 19.8, 27 e 28.
- [ok ] Feche o programa SEM gravar.

## F · As 31 leituras, para você confirmar (hoje W5; o texto inteiro em `docs/DECISOES.md`, D-2026-12-25-1 a -4)

A vista 3D (D-2026-12-25-1):

- [ok ] 1. O botão do meio gira em volta do ponto debaixo do cursor; o esquerdo, em volta do centro, que um clique no modelo muda. **Confirmo**?
- [ok ] 2. Ctrl com o arraste move e Shift aproxima; o contrário é uma opção do menu. **Confirmo**?
- [ok ] 3. O botão direito marca a região a aproximar, e um clique dele abre o menu das vistas. **Confirmo**?
- [ok ] 4. O giro é completo em qualquer direção. O lugar do cursor escolher o eixo é uma opção, desligada no começo. **Confirmo**?
- [ok ] 5. Sete vistas padrão, com o Z para cima; de frente, o X vai para a direita. **Confirmo**?
- [ok ] 6. Ajustar à vista não muda a direção de que se olha; a vista em que ela abriu é a tecla H. **Confirmo**?
- [ok ] 7. A projeção continua em perspectiva; a ortográfica é uma opção. **Confirmo**?

As cores (D-2026-12-25-2):

- [ok ] 1. Os valores suaves são o que se vê no começo; uma cor por célula é uma opção. **Confirmo**?
- [ok ] 2. O valor num canto é a média das células em volta, com mais peso para as pequenas. No meio de cada célula fica o valor calculado, e o pico não baixa. **Confirmo**?
- [ok ] 3. Nos valores suaves, a velocidade na parede é zero. **Confirmo**?
- [ok ] 4. A paleta do começo vai do azul ao vermelho; há mais três. **Confirmo**?
- [ok ] 5. A faixa e a escala logarítmica são de cada desenho e vão no projeto; a paleta e o resto são do programa. **Confirmo**?
- [ok ] 6. O relatório usa as cores que estão na aba **Model**. **Confirmo**?

As equações (D-2026-12-25-3):

- [ok ] 1. Uma equação é uma expressão de uma linha, com os nomes das variáveis em inglês nas três línguas. **Confirmo**?
- [ok ] 2. As unidades conferem-se antes da conta: somar pascal com metro é recusado. **Confirmo**?
- [ok ] 3. Onde ela aparece (desenho, gráfico ou número) sai das variáveis que usa. **Confirmo**?
- [ok ] 4. Há 15 exemplos prontos, e cada análise mostra só os que servem nela. **Confirmo**?
- [ok ] 5. As derivadas são do escoamento permanente; num instante do escoamento no tempo não há derivadas nem médias de região. **Confirmo**?
- [ok ] 6. As médias no tempo contam de onde o programa conta as dele. **Confirmo**?
- [ok ] 7. Onde ela não tem valor, o desenho fica em branco, e em 3D a face fica cinzenta. **Confirmo**?
- [ok ] 8. Uma equação com erro também se guarda, com o motivo à vista. **Confirmo**?

A parede que recua (D-2026-12-25-4):

- [ok ] 1. Desligada no começo, com um botão próprio. A erosão da página **Erosion** é a primeira etapa. **Confirmo**?
- [ok ] 2. A taxa fica parada dentro de cada etapa; o programa diz quanto isso vale, e avisa acima de 10 %. **Confirmo**?
- [ok ] 3. O começo do corte, que imita um tubo comprido, não recua. **Confirmo**?
- [ok ] 4. A profundidade é a distância até à parede de projeto. O que a malha não mostra da cova conta na profundidade e no furo. **Confirmo**?
- [ok ] 5. A espessura é a do tubo e do corpo de um choke; uma haste, a gaiola e o obturador acabam quando os dois lados se encontram. **Confirmo**?
- [ok ] 6. A malha acompanha a parede por molas do próprio programa, e não pelo solver, como o plano previa. **Confirmo**?
- [ok ] 7. Quando a malha já não acompanha a cova, a conta acaba ali e diz por quê; ela não se refaz, como o plano previa. **Confirmo**?
- [ok ] 8. O comprimento da saída não muda, e uma análise no tempo repete tudo em cada etapa. **Confirmo**?
- [ ok] 9. A conta não vê a resistência do tubo à pressão, e a página o diz. **Confirmo**?
- [ok ] 10. Mudar a erosão da análise tira o valor da conta, e o programa pergunta antes. **Confirmo**?

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/`, uma cópia deste roteiro, marcada: `ROTEIRO_VALIDACAO_UI_2026-12-25_f6_RESULTADO.md`. Depois, um bloco de cada vez:

```powershell
Set-Location 'E:\Erosion Rate'
git add docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-25_f6_RESULTADO.md
git commit -m "docs: record the owner's UI run of the 3D view, the colours, the equations and the receding wall"
git --no-pager status -s
& .\scripts\push_gate.ps1
```

⛔ PARE se o `status` listar algo. O esperado no fim é `PUSH_GATE: PUSH FEITO`. Depois:

```powershell
git --no-pager ls-remote origin refs/heads/main
git --no-pager rev-parse HEAD
```

O veredito: o `ls-remote` = o `rev-parse HEAD`. ⚠️ O commit da catraca do Windows nasce no SEU PC: se preferir o push pela nuvem, mande o arquivo `tests\baselines\gates\catraca.json` e o
`catraca_referencia_win32.txt` da mesma pasta.
