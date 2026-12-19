# Roteiro de validação pela tela — 2026-12-19, as camadas da seção do riser, os parâmetros da aba Charts e o zoom do desenho 2D (BUGS.md §20 a §22)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_secao_flexivel.py`,
`tests/unit/test_janela_riser.py`, `tests/unit/test_parametros_graficos.py` e `tests/unit/test_zoom_desenho.py`, e os
do script `arquivos/261219_leituras_roteiro_camadas.py` (que leu os números abaixo na janela principal real).
O resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_camadas_RESULTADO.md` (o dono), DEPOIS de trazer os
commits: uma CÓPIA deste arquivo, marcada (o próprio roteiro fica sem marcas). Confira, antes do commit, que a cópia
salva tem mesmo as suas marcas.

O que entrou, pelo seu «2 e 3» e pela sua escolha «Nomes, família e conferência»:
1. A **seção do riser pela especificação de dutos flexíveis** que você pôs no projeto (a 5.ª edição, maio de 2014;
   a cópia ficou em `arquivos\fontes\`, fora do git): os 11 tipos de camada com os nomes dela, a **Product family**
   (II ou III, as de furo rugoso, as que têm carcaça), o botão **Fill typical layers** e a conferência da pilha, que
   dá avisos. A seção continua SÓ desenho: nenhum número de erosão mudou.
2. Os **parâmetros da aba Charts** gravados com cada análise (o débito `GRAF-PARAMETROS-PROJETO`).
3. O **zoom do desenho 2D** que fica quando a janela muda de tamanho (o débito `DES-ZOOM-REDIMENSIONAR`), como na
   vista 3D.

A catraca do Linux deu PROVA (o domínio do riser e das análises mudou, os números iguais); o Windows pede o registro
de plataforma (§1). Nenhuma biblioteca nova.

Os números abaixo são os do Linux. No Windows, o último algarismo de um número pode diferir: confira os 14 primeiros.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os 4 commits — PowerShell

O pacote tem um NOME NOVO, `erosion-rate-2026-12-19-camadas.bundle`, e vem na mensagem da conversa com o `sha256`.
Salve SÓ ele em `E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\`: um arquivo solto lá trava o fast-forward;
este roteiro chega pelo próprio pacote).

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log --oneline -3
(Get-FileHash 'arquivos\erosion-rate-2026-12-19-camadas.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-19-camadas.bundle'
```

⛔ PARE se: o `status` lista algum arquivo; o HEAD (a 1.ª linha do `log`) não é `82b426a test(gates): register the
Windows ratchet reference for phase 5`; o hash difere do da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-19-camadas.bundle' claude/project-thread-67cxmg
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -5
git --no-pager log -4 --format='%ae %ce'
Select-String -Path 'core\geometria\secao_flexivel.py' -Pattern '^def conferir'
Select-String -Path 'core\parametros_graficos.py' -Pattern '^def validar'
Select-String -Path 'gui\desenhos\vista_modelo.py' -Pattern 'self.ajustada = True'
```

⛔ PARE se o `merge --ff-only` recusar, ou se um dos `Select-String` não achar nada (o código novo não entrou).
- [ok ] Os 4 commits no topo, de baixo para cima: `feat(riser): name the section layers after the flexible pipe spec,
      with product family and stack check`, `feat(charts): save the Charts parameters with each analysis in the
      project file`, `fix(gui): keep the user's zoom and pan in the Model drawing when the view is resized`, `docs:
      record the flexible pipe layers, the saved Charts parameters and the kept zoom`; em cima do `82b426a`; os
      e-mails são o noreply.
- [ok ] Os `Select-String` mostram `def conferir(camadas: tuple[Camada, ...], familia: str | None) -> list[Aviso]:`,
      `def validar(bruto: Any) -> dict[str, Any]:` e `self.ajustada = True`.

## 1 · A catraca e a suíte

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py verificar
```

- [ ok] **`CATRACA: PLATAFORMA PENDENTE`** (sistema win32), «difere da canônica só no último bit» ou a referência
      igual.

⛔ PARE se disser `DERIVA`, `VERSÃO` ou qualquer outra coisa que não `PLATAFORMA PENDENTE` ou `OK`.

```powershell
.\.venv\Scripts\python.exe scripts\catraca.py registrar --plataforma
.\.venv\Scripts\python.exe scripts\catraca.py verificar
git --no-pager status -s
```

- [ok ] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 67 vigiados`** e depois **`CATRACA: OK`**.
- [ok ] O `status` mostra só ` M tests/baselines/gates/catraca.json` (e o `catraca_referencia_win32.txt`, se ele
      mudar).

```powershell
git add tests/baselines/gates/catraca.json
git add tests/baselines/gates/catraca_referencia_win32.txt
git commit -m "test(gates): register the Windows ratchet reference for the flexible pipe layers"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_camadas
```

- [ ok] A última linha do vigia: **`SUITE: PASS passed=503 failed=0 errors=0 skipped=2`** com `quedas=0 limites=0
      orfaos_depois=0`. (Copie essa linha no RESULTADO, por extenso.)

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 505.

```powershell
.\.venv\Scripts\python.exe -m gui.main
```

## A · A seção do riser pela especificação (em English)

- [ok ] **Tools → New erosion analysis…**, **Component** = **Flexible pipe (interlock carcass)**, deixe os outros
      valores como abrem, **Calculate**, feche (Erosion 1).
- [ok ] **Tools → New flexible riser analysis…** (a base é a Erosion 1): **Static catenary**, **h** `1000`, **θ** `10`,
      **Δs** `50`; deixe **Use the local radius…** DESMARCADA.
- [ok ] No grupo da seção: **Product family** = **Not given**, com as opções **II — Rough bore pipe** e **III — Rough
      bore reinforced pipe**; o botão **Fill typical layers** (numa linha só dele, embaixo) está APAGADO.
- [ ok] Escolha **III — Rough bore reinforced pipe**: o botão acende. Aperte: a tabela ganha 6 camadas, SEM espessura —
      **Carcass**, **Internal pressure sheath**, **Pressure armour**, **Tensile armour**, **Tensile armour**, **Outer
      sheath** —, o texto embaixo diz **6 typical layers of family III filled in: type the thicknesses.** e o botão
      APAGA (a tabela não está vazia).
- [ok ] **Calculate** sem digitar: **Cannot calculate: Layer 1: the thickness "" is not a number (use a decimal point,
      no thousands separator).**
- [ok ] Digite as espessuras `8`, `7`, `6`, `3`, `3`, `9` e **Calculate**: **Design MBR: annual loss of 0.002 mm/year,
      the same along the whole riser.** e **No warnings.** (a pilha confere com a família). **OK**.
- [ ok] Os nomes da lista de tipos da tabela (abra a caixa de uma linha): **Carcass**, **Internal pressure sheath**,
      **Pressure armour**, **Anticollapse sheath**, **Intermediate sheath**, **Antiwear layer**, **Tensile armour**,
      **Antibuckling layer**, **Insulation**, **Outer sheath**, **Outer protective layer**.
- [ok ] Aba **Model**, **Cross-section**: o título **Flexible riser — cross-section**; os 6 nomes fora do círculo, cada
      um ligado à sua camada; a legenda com as 6 camadas (`8.000` … `9.000` mm), **Outer diameter (D + 2 × the
      layers) | 0.172 | m** (= 0.1 + 2 × 36 mm) e, na última linha (role a legenda), **Product family | III — Rough
      bore reinforced pipe**. A coluna **Unit** da legenda vai até a borda direita (antes ela ficava estreita, com o
      fundo cinza à direita, num riser novo aberto direto na seção).
- [ok ] O **Properties** do riser: **Product family** = **III — Rough bore reinforced pipe** e **Layer 1** a **Layer 6**
      (os valores ficam à direita, pela barra horizontal, como antes).
- [ok ] **Edit → Edit inputs…** no riser: troque a família para **II — Rough bore pipe** e **Calculate**: **1 warning(s)
      — see the Messages panel.**; no **Messages**: **Cross-section: layer 3 is a pressure armour, and family II has
      none (its tensile armours carry the hoop load).** **OK**.
- [ok ] **Edit inputs…** de novo: a camada 5 (**Tensile armour**) passa a **Insulation**, **Calculate**: 2 avisos, o de
      cima e **Cross-section: odd number of tensile armour layers (1); tensile armours are cross wound in pairs
      (usually two or four).** **OK**.
- [ok ] **Edit inputs…** de novo: a camada 2 passa a **Pressure armour** e a 3 a **Internal pressure sheath**
      (trocadas), **Calculate**: 3 avisos — **…layer 2 is a pressure armour, and family II has none…**, o das armaduras
      ímpares e **Cross-section: layer 3 (internal pressure sheath) is outside layer 2 (pressure armour); the
      pressure armour supports the internal pressure sheath from outside.** O resultado continua **0.002 mm/year**
      (os avisos nunca param a conta). **OK**.
- [ok ] **View → Language → Português**: a janela do riser (**Edit inputs…**) diz **Família do produto**, **II — Duto de
      furo rugoso**, o botão **Preencher camadas típicas**, as camadas **Carcaça**, **Armadura de pressão**…, SEM barra
      de rolagem horizontal. **Cancel**. **Español**: **Familia del producto**, **Rellenar capas típicas**. Volte a
      **English**.
- [ ok] Abra um projeto da fase 4 com riser (se você tiver um gravado): abre como antes, com a família **Not given**;
      as camadas que eram **Inner pressure sheath** aparecem como **Internal pressure sheath** e a antiga **Anti-wear
      tape** como **Antiwear layer** (as chaves do arquivo são as mesmas).

⭐ **Bate?** Mande um print da seção da família III e um do Messages com os 3 avisos.

## B · Os parâmetros da aba Charts gravados com a análise

- [ok ] **File → Save As…** `arquivos\camadas.json` (o * some do título).
- [ok ] Selecione a **Erosion 1**, aba **Charts**, **Chart** = **Sensitivity to one input**. Os valores que abrem:
      **Input varied** = **Superficial liquid velocity [m/s]**, **From** `1.2500`, **To** `10.0000`, **Result plotted**
      = **Relative thickness loss E_L,m [mm/ton]**, **Number of points** `101`.
- [ok ] Mude: **Input varied** = **Superficial gas velocity [m/s]**, **From** `1`, **To** `30`, **Number of points**
      `30`, **Result plotted** = **Annual thickness loss E_L,y [mm/year]**: o * volta ao título (sem precisar do
      **Draw**). **Draw**: a curva de 1 a 30 m/s.
- [ ok] **Chart** = **Accumulated loss and life**: **Erosion allowance** `5`, **Time span** `30`.
- [ok ] Selecione o **Flexible riser 1**: os valores INICIAIS do caso dele (**Superficial liquid velocity**, `1.2500` a
      `10.0000`, `101` pontos; na vida `3.0000` mm e `25.00` anos) — não os que você digitou na Erosion 1.
- [ok ] Volte à **Erosion 1**: os seus (`Superficial gas velocity`, `1.0000` a `30.0000`, `30` pontos, `E_L,y`, `5.0000`
      mm, `30.00` anos). **Edit → Recalculate**: continuam os seus.
- [ok ] **File → Save**, **File → Exit**, abra o programa e **File → Open** `arquivos\camadas.json` (as análises
      voltam sem cálculo, como sempre). Selecione a **Erosion 1**, aba **Charts**: os seus valores de novo, e o título
      SEM o *.

⭐ **Bate?**

## C · O zoom do desenho 2D fica

- [ok ] Selecione a **Erosion 1**, **Edit → Recalculate**, aba **Model** (o desenho cotado da curva do flexível).
- [ok ] Sem mexer no desenho, mude o tamanho da janela (ou arraste a divisa do painel **Messages**): o desenho se
      reajusta sozinho, inteiro na vista (como antes).
- [ok ] Gire a roda do mouse 3 vezes sobre o desenho (aproxima) e mude o tamanho da janela de novo: o zoom FICA, e o
      ponto que estava no meio da vista continua no meio.
- [ok ] Arraste o FUNDO do desenho (move) e mude o tamanho: a vista fica onde você a deixou.
- [ok ] **Fit view**: o desenho inteiro de volta; mude o tamanho: ele volta a se reajustar sozinho.
- [ok ] Selecione o **Flexible riser 1**, **Profile**. Arraste o texto **Top** para outro lugar (o desenho NÃO muda de
      zoom) e mude o tamanho da janela: o desenho se reajusta (arrastar um texto não conta como zoom). **Reset
      layout** devolve o texto.
- [ok ] Aproxime com a roda, troque para **Cross-section** e volte a **Profile**: o desenho volta inteiro (trocar de
      desenho volta ao ajuste).

⭐ **Bate?**ok

## F · As leituras para você confirmar (hoje W5)

A seção pela especificação (D-2026-12-19-6):
- [ok ] 1. Os nomes na tela são os da especificação, em inglês britânico («armour»), traduzidos em português e
      espanhol; os arquivos de antes abrem (as chaves ficam). **Confirmo**?
- [ok ] 2. Só as famílias II e III (furo rugoso, com carcaça): a família I (furo liso) não tem carcaça, e a conta do
      riser é a erosão da carcaça. **Confirmo**?
- [ok ] 3. A pilha típica tem DUAS armaduras de tração (a especificação diz «geralmente duas ou quatro»); as camadas
      opcionais e as não estruturais você acrescenta; o botão só age com a tabela vazia (nunca apaga uma camada sua).
      **Confirmo**?
- [ok ] 4. A conferência dá AVISOS, nunca erro; com a família, o tipo que falta e a armadura de pressão na II; com ou
      sem família, as armaduras de tração em número ímpar e a ordem das camadas. **Confirmo**?
- [ok ] 5. Os avisos saem ao **Calculate** (não ao digitar), por último na lista. **Confirmo**?
- [ok ] 6. A família é opcional no arquivo (sem ela, o arquivo sai igual ao de antes); aparece no Properties e, quando
      dada, na legenda da seção. **Confirmo**?
- [ok ] 7. A tela não nomeia a especificação nem cita tabela ou secção dela (como a norma de erosão); o código e os
      documentos citam. **Confirmo**?

Os parâmetros da aba Charts (D-2026-12-19-7):
- [ok ] 1. Por ANÁLISE, não pelo projeto (cada análise tem o seu caso e a sua faixa). **Confirmo**?
- [ok ] 2. Guardam-se a entrada variada, a saída, a faixa, os pontos, a espessura admissível e o horizonte; o gráfico
      escolhido em **Chart** não (ele segue a seleção). **Confirmo**?
- [ok ] 3. Guarda-se no gesto (sem o **Draw**); o * do título mostra; mudar um parâmetro não desatualiza o cálculo.
      **Confirmo**?
- [ok ] 4. A análise sem nada guardado abre nos valores iniciais, e não mais com os da análise vista antes. **Confirmo**?
- [ok ] 5. Recalcular não volta aos iniciais (antes voltava a faixa). **Confirmo**?
- [ok ] 6. Um valor guardado que não vale mais para o caso (a entrada que o componente não tem, a faixa fora da caixa)
      fica no inicial, sem mensagem. **Confirmo**?
- [ok ] 7. Duplicar a análise copia os parâmetros. **Confirmo**?

O zoom do desenho 2D (D-2026-12-19-8):
- [ok ] 1. Enquanto a vista é a do ajuste (o desenho novo ou o **Fit view**), mudar de tamanho refaz o ajuste.
      **Confirmo**?
- [ ok] 2. Depois da roda, do arraste do fundo ou de uma tecla que rola, mudar de tamanho guarda o zoom e o ponto do
      meio. **Confirmo**?
- [ok ] 3. Arrastar um texto ou uma linha de cota não conta: a vista continua no ajuste. **Confirmo**?
- [ok ] 4. **Fit view**, trocar de análise ou de desenho voltam ao ajuste. **Confirmo**?
- [ ok] 5. O zoom não vai ao arquivo (só o arranjo dos textos e das cotas). **Confirmo**?

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_camadas_RESULTADO.md` (uma cópia deste
arquivo, marcada), confira que ela tem as marcas, faça o commit dela e siga o `scripts/push_gate.ps1` como no
handoff (`docs/handoffs/HANDOFF_2026-12-19_camadas.md`), com o ensaio (`PUSH_GATE_DRY`) primeiro.
