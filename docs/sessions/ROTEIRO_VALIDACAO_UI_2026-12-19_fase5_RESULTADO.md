# Roteiro de validação pela tela — 2026-12-19, a fase 5: as casas decimais e a vista 3D (BUGS.md §17 e §18)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_casas_decimais.py` e
`tests/unit/test_vista3d.py`, e os da captura `arquivos/261219_captura_fase5.py`.
O resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_fase5_RESULTADO.md` (o dono), DEPOIS de trazer os
commits: uma CÓPIA deste arquivo, marcada (o próprio roteiro fica sem marcas). Confira, antes do commit, que a cópia
salva tem mesmo as suas marcas.

O que entrou: **View → Decimal places** (a sua escolha «Tela toda; exato na dica e Copy»: 3 casas por padrão em toda
a tela, o valor exato ao passar o mouse e no Copy) e a **3D view** na aba Model, para a rota e para o riser (a caixa
ao lado do título), com o tubo no diâmetro verdadeiro, cada peça na cor da perda, girar, mover e aproximar com o
mouse. Isso fecha as cinco fases do plano da janela principal. Nenhum número de erosão mudou: a catraca do Linux deu
PROVA (dois módulos novos de geometria, os números iguais), e o Windows pede o registro de plataforma (§1). Duas
bibliotecas novas: pyqtgraph e PyOpenGL (§1 instala).

Os números abaixo são os do Linux. No Windows, o último algarismo de um número pode diferir (a biblioteca matemática
de lá difere no último bit): confira os 14 primeiros algarismos.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os 5 commits — PowerShell

O pacote tem um NOME NOVO, `erosion-rate-2026-12-19-fase5.bundle`, e vem na mensagem da conversa com o `sha256`.
Salve SÓ ele em `E:\Erosion Rate\arquivos\` (⛔ nada em `docs\sessions\`: um arquivo solto lá trava o fast-forward;
este roteiro chega pelo próprio pacote).

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log --oneline -3
(Get-FileHash 'arquivos\erosion-rate-2026-12-19-fase5.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-19-fase5.bundle'
```

⛔ PARE se: o `status` lista algum arquivo; o HEAD (a 1.ª linha do `log`) não é `51c69b5 docs: record the owner's
chart list UI run`; o hash difere do da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-19-fase5.bundle' claude/project-thread-67cxmg
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -6
git --no-pager log -5 --format='%ae %ce'
Select-String -Path 'idiomas\numeros.py' -Pattern '^CASAS_PADRAO = 3'
Select-String -Path 'core\geometria\malha3d.py' -Pattern '^def tubo_varrido'
Select-String -Path 'gui\desenhos\vista_modelo.py' -Pattern '^class PilhaVisivel'
```

⛔ PARE se o `merge --ff-only` recusar, ou se um dos `Select-String` não achar nada (o código novo não entrou).
- [ ok] Os 5 commits no topo, de baixo para cima: `feat(gui): decimal places control for every number on screen`,
      `feat(core): 3D scene geometry for the route and the riser`, `feat(gui): 3D view of the route and the riser in
      the Model tab`, `fix(gui): keep the 3D view inside the Model tab and refit it on resize`, `docs: record phase
      5, decimal places and the 3D view`; em cima do `51c69b5`; os e-mails são o noreply.
- [ ok] Os `Select-String` mostram `CASAS_PADRAO = 3 ...`, `def tubo_varrido(pontos: list[Ponto3], raio: float, lados:
      int = LADOS) -> list[Malha]:` e `class PilhaVisivel(QStackedWidget):`.

## 1 · As bibliotecas novas, a catraca e a suíte

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -c "import pyqtgraph, OpenGL; print(pyqtgraph.__version__, OpenGL.__version__)"
```

- [ok ] A 2.ª linha imprime as duas versões (pyqtgraph `0.14.0` ou mais nova; PyOpenGL `3.1` ou mais nova). Anote as
      duas no RESULTADO.

⛔ PARE se o `pip` der erro ou se o `import` falhar.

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

- [ok ] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 65 vigiados`** e depois **`CATRACA: OK`**.
- [ ok] O `status` mostra só ` M tests/baselines/gates/catraca.json` (e o `catraca_referencia_win32.txt`, se ele
      mudar).

```powershell
git add tests/baselines/gates/catraca.json
git add tests/baselines/gates/catraca_referencia_win32.txt
git commit -m "test(gates): register the Windows ratchet reference for phase 5"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_fase5
```

- [ ok] A última linha do vigia: **`SUITE: PASS passed=468 failed=0 errors=0 skipped=2`** com `quedas=0 limites=0
      orfaos_depois=0`. (Copie essa linha no RESULTADO, por extenso.)

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 470.

```powershell
.\.venv\Scripts\python.exe -m gui.main
```

## A · As casas decimais (em English)

- [ok ] **View → Decimal places**: a lista de `0` a `10` e, depois de um separador, **All digits (exact value)**; o `3`
      está marcado.
- [ ok] **Tools → New erosion analysis…**, deixe os valores que abrem, **Calculate**: na tabela do resultado,
      **Annual thickness loss E_L,y** = **`0.003`** e **Relative thickness loss E_L,m** = **`0.029`**. Passe o mouse
      sobre o `0.003`: a dica diz **`0.0028791934621093572`**. Mais abaixo, **Impact angle α [°]** = `30.000` (a
      dica: `30.000000000000004`) e **Sand mass rate m_p [kg/s]** = `3.171e-06`. As caixas de ENTRADA continuam como
      abrem (com as casas delas). Feche.
- [ ok] A aba **Results** com a Erosion 1: os mesmos `0.003` e `0.029`. Clique no `0.003`, **Ctrl+C** e cole no Bloco
      de Notas: **`0.0028791934621093572`**. O botão direito na célula oferece **Copy exact value**.
- [ok ] **View → Decimal places → 5**: a Results passa a **`0.00288`** e **`0.02879`**. **→ 0**: **`3e-03`** e
      **`3e-02`** (abaixo da última casa, a notação científica). **→ All digits (exact value)**:
      **`0.0028791934621093572`** e **`0.02879193462109357`**. Volte a **3**.
- [ok ] O **Properties** da Erosion 1: os resultados com 3 casas; a dica de cada um dá o exato.
- [ok ] (O **Copy** do Messages com número fica na Parte C, depois do riser.)

⭐ **Bate?** Mande um print da Results com 3 casas e a dica aberta.

## B · A rota em 3D (os números são os da fase 3)

- [ok ] **Tools → New route analysis…** (a base já é a Erosion 1). Deixe 4 nós (**Add node**) e digite, nó a nó (x, y,
      z, componente, R): 1: `0`, `0`, `0`, **Intrusive erosion probe** · 2: `12.5`, `0`, `0`, **Pipe bend**, R `1.5`
      · 3: `12.5`, `0`, `-7.25`, **Blinded tee** · 4: `12.5`, `6`, `-7.25`, **(none)**. **Calculate**, **OK**.
- [ ok] Aba **Model**, a Route 1 selecionada: **Production line — isometric** como na fase 3. A caixa ao lado do título
      tem **Isometric** e **3D view**; escolha **3D view**.
- [ok ] O título **Production line — 3D view**; o botão **Reset layout** some (nada se arrasta no 3D). A linha da rota
      vista de cima e de lado, como o isométrico, com **1 (inlet)**, **2**, **3**, **4 (outlet)** ao lado dos pontos
      (sem cobrir as marcas) e os eixos **E (x)**, **N (y)**, **Up (z)** inteiros num canto. As cores as do
      isométrico: o nó 2 (a curva) em vermelho.
- [ok ] A legenda e as notas continuam à vista embaixo do desenho, SEM barra de rolagem na aba Model. A última linha
      da legenda: **Tube diameter drawn (inner diameter D of the base) | 0.100 | m** (a dica: `0.1`); a 1.ª: **Total
      route length (true length) | 25.750**. As notas começam com **3D view in true scale: …** e dizem as curvas em
      cordas de no máximo **5.000°**.
- [ok ] Mouse: arraste com o botão esquerdo (gira); Ctrl + arraste ou o botão do meio (move); a roda (aproxima). Chegue
      perto do nó 2: o tubo de 0.1 m aparece, a curva é um ARCO (não um canto) tangente aos dois tubos; no nó 1 um
      colar em volta do tubo (a sonda); no nó 3 um toco tampado (o lado fechado do tê).
- [ok ] **Fit view**: a rota inteira de volta, na direção do começo. Sem mexer mais no mouse, mude o tamanho da janela
      (ou arraste a divisa do painel Messages): a vista se reajusta sozinha. Gire um pouco e mude o tamanho de novo:
      a SUA vista fica.
- [ok ] **Export…**: o filtro é só **PNG image (*.png)**; grave `arquivos\rota_3d.png` e abra: a imagem da vista.
- [ok ] Selecione a Erosion 1 (o desenho 2D da curva) e volte à Route 1: continua na **3D view**.

⭐ **Bate?** Mande um print da vista ajustada e um de perto do nó 2.

## C · O riser em 3D (os números são os da fase 4)

- [ok ] **Tools → New erosion analysis…**, **Component** = **Flexible pipe (interlock carcass)**, deixe os outros
      valores como abrem, **Calculate**, feche (Erosion 2).
- [ok ] **Tools → New flexible riser analysis…** (a base é a Erosion 2): **Static catenary**, **h** `1000`, **θ** `10`,
      **Δs** `50`; **Add layer** duas vezes: **Carcass** `8`, **Inner pressure sheath** `10`; MARQUE **Use the local
      radius of the profile in the calculation**; **Calculate**: a última linha `25 | 1191.754 | 210.138 |
      4.648e-06`. **OK**.
- [ok ] Aba **Model**: a caixa tem **Profile**, **Cross-section** e **3D view**; escolha **3D view**. O título
      **Flexible riser — 3D view**; o riser INTEIRO à vista, do **Top** ao texto **TDP · R min = 210.138 m** com a
      marca escura; a cor do azul (topo) ao vermelho perto do TDP; a grade é o fundo do mar, no plano do TDP.
- [ok ] A legenda: **Annual thickness loss E_L,y — governing point 25 | 4.648e-06** (a dica:
      `4.648253580496536e-06`) e, na última linha, **Tube diameter drawn (outer, over the layers) | 0.136 | m** (=
      0.1 + 2 × 18 mm). As notas incluem **Static catenary: the line lies in a vertical plane and the grid is the
      seabed, the horizontal plane through the TDP.**
- [ok ] O **Messages** diz **The smallest radius of the profile (210.138 m) is larger than the design MBR (1.000 m)…**;
      o botão **Copy** do Messages e cole no Bloco de Notas: todas as linhas visíveis, e nessa o número exato,
      **(210.1383127306031 m)** e **(1.0 m)**.
- [ok ] Agora o CSV da fase 4 (se o arquivo já não estiver lá):

```powershell
Set-Content -Path 'arquivos\teste_riser.csv' -Encoding utf8 -Value @('z;x;y', '0;0;0', '-1;1;0', '-2.5;1.5;0.5', '-5;1.5;0.5', '-7.5;1.5;0.5')
```

- [ok ] **Tools → New flexible riser analysis…**, **Points (table or CSV file)**, **Import CSV…** →
      `arquivos\teste_riser.csv`, MARQUE o raio local, **Calculate**, **OK**: a Model já abre na **3D view** (a escolha
      lembrada). **Top**, **R min = 2.832 m** no ponto 2 e **Bottom**; o 1.º trecho vermelho (o ponto 2 governa), o
      2.º azul, os dois de baixo cinza (o ponto 4 num trecho reto e a ponta não têm perda). A legenda:
      **Annual thickness loss E_L,y — governing point 2 | 6.854e-04** (a dica: `0.0006853582061087505`) e **Tube
      diameter drawn (carcass inner diameter D: no layers given) | 0.100**. De perto, o tubo emenda nos pontos sem
      fresta.
- [ ok] **Profile** e **Cross-section** continuam os da fase 4.

⭐ **Bate?** Mande um print do riser da catenária e um do riser por pontos.

## D · As línguas, a lembrança das casas e o computador sem OpenGL

- [ok ] **View → Language → Português**, com a Route 1 selecionada na vista 3D: **Linha de produção — vista 3D**,
      **1 (entrada)**, **4 (saída)**, a caixa **Vista 3D**, o botão **Ajustar à vista**. **Español**: **Vista 3D**.
      Volte a **English**.
- [ok ] **View → Decimal places → 5**, **File → Exit** (descarte o projeto), abra o programa de novo: **Decimal
      places** continua no **5**. Volte a **3**.
- [ ok] Se em algum passo a vista 3D mostrou, no lugar da imagem, o aviso de que a tela não tem OpenGL, escreva aqui
      (com o modelo da placa de vídeo): é um computador sem OpenGL, e o 2D continua.

⭐ **Bate?**ok

## E · As leituras para você confirmar (hoje W5)

As casas decimais (D-2026-12-19-4):
- [ok ] 1. As caixas de ENTRADA das janelas não mudam (mostram o que foi digitado, com as casas delas). **Confirmo**?
- [ok ] 2. O menu tem **All digits (exact value)**: a tela inteira volta aos dígitos todos. **Confirmo**?
- [ok ] 3. O separador decimal é sempre o ponto, nas três línguas. **Confirmo**?
- [ok ] 4. Uma contagem (o número de pontos, o nó, o caso) não ganha casas. **Confirmo**?
- [ok ] 5. Uma janela já aberta fica com as casas de quando abriu; a mudança vale na próxima vez. **Confirmo**?
- [ok ] 6. Os números dos EIXOS dos gráficos seguem a escala do matplotlib; os textos dos gráficos seguem as casas.
      **Confirmo**?ok

A vista 3D (D-2026-12-19-5):
- [ ok] 1. O nó da rota é onde as linhas de centro se cruzam; a curva é o arco de raio R·D tangente aos dois tubos, em
      cordas de no máximo 5°. **Confirmo**?
- [ ok] 2. Uma curva que não cabe com o seu R entre os vizinhos vira canto e uma NOTA diz os nós (não um aviso no
      Messages; a conta usa o R como foi dado). **Confirmo**?
- [ ok] 3. O tubo no diâmetro VERDADEIRO (na rota o D da base; no riser o externo das camadas, ou o D sem camadas), sem
      exagero; a linha de centro de 3 pixels por cima para a linha não sumir de longe. **Confirmo**?
- [ok ] 4. A solda e a sonda como colar, o tê com o toco tampado, a redução como cone de 1 D: tamanho esquemático.
      **Confirmo**?
- [ok ] 5. No riser, emenda em meia-esquadria até 90°, acima disso junta redonda; na catenária, a grade no plano do
      TDP. **Confirmo**?
- [ok ] 6. Sem a análise base, só a linha de centro; sem OpenGL, o aviso; o 3D exporta só PNG. **Confirmo**?
- [ok] 7. Os textos do 3D não se arrastam (o arranjo continua só no 2D). **Confirmo**?
- [ok ] 8. A vista do **Fit view** se reajusta ao mudar de tamanho até você girar, mover ou aproximar; depois disso a
      sua vista fica. **Confirmo**?ok

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_fase5_RESULTADO.md` (uma cópia deste arquivo,
marcada), confira que ela tem as marcas, faça o commit dela e siga o `scripts/push_gate.ps1` como no handoff
(`docs/handoffs/HANDOFF_2026-12-19_fase5.md`), com o ensaio (`PUSH_GATE_DRY`) primeiro.
