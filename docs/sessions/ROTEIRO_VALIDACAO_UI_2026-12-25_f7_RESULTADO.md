# Roteiro de validação pela tela — 2026-12-25, as camadas do duto flexível e a carcaça exata no CFD (a etapa F7, D-2026-12-25-5 e -6)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_janela_camada.py` e `test_janela_cfd_carcaca.py`; os valores esperados foram lidos da janela principal com o projeto de exemplo e o solver de verdade, no seu PC
(`arquivos/261225_leituras_roteiro_f7.py`), numa cópia do repositório. O resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-25_f7_RESULTADO.md` (o dono), DEPOIS de trazer os commits: uma CÓPIA deste arquivo, marcada.

O que entrou: cada camada do duto flexível com as medidas dela, desenhada na seção, num corte e em 3D; e a tira intertravada da carcaça, com a forma dela, na malha do CFD.

Nenhuma análise que você já tem muda de número, e nenhum cálculo do CFD já feito pede outro. Nenhuma simulação corre neste roteiro: a da carcaça já está pronta em `arquivos\carcaca_simulada_copia_medida\`.

**A F6 já passou.** Você trouxe os commits dela, registrou a catraca e marcou o roteiro todo ok. Este pacote entra por cima do seu commit da catraca (`360627a`), traz o RESULTADO da F6 e as 31 leituras confirmadas, e a F7. Nada da F6 se repete, e o push é um só, no fim deste roteiro. ⛔ Não use o pacote
`erosion-rate-2026-12-25-f6-f7.bundle`, que saiu de antes do seu commit.

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os commits — PowerShell

O pacote é `erosion-rate-2026-12-26-f7.bundle`. Já o deixei em `E:\Erosion Rate\arquivos\`; o `sha256` vem na mensagem da conversa.

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager branch --show-current
git --no-pager log --oneline -1
git --no-pager status -s
(Get-FileHash 'arquivos\erosion-rate-2026-12-26-f7.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-26-f7.bundle'
```

⛔ PARE se: o ramo não é `main`; o último commit não é `360627a`; o `status` lista outra coisa além do `ROTEIRO_VALIDACAO_UI_2026-12-25_f6_RESULTADO.md`; o hash difere do da mensagem; o `verify` não diz «is okay».

O pacote já traz esse RESULTADO, byte a byte. A cópia solta sai do caminho primeiro (se o `status` não o listou, pule este bloco):

```powershell
Move-Item 'docs\sessions\ROTEIRO_VALIDACAO_UI_2026-12-25_f6_RESULTADO.md' 'arquivos\' -Force
git --no-pager status -s
```

```powershell
git fetch 'arquivos\erosion-rate-2026-12-26-f7.bundle' claude/project-thread-k1wonf
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -17
git --no-pager log -16 --format='%ae %ce'
Select-String -Path 'core\geometria\camadas\tira.py' -Pattern '^class Perfil:'
Select-String -Path 'core\cfd\carcaca\malha_carcaca.py' -Pattern '^class MalhaComCarcaca'
```

⛔ PARE se o `merge --ff-only` recusar ou se um dos `Select-String` não achar nada.
- [ok ] Os 16 commits em cima do `360627a`, de baixo para cima (os dois primeiros são o seu RESULTADO da F6 e as leituras dela):
      1. `docs: record the owner's UI run of the 3D view, the equations and the receding wall`
      2. `docs: confirm the readings of the 3D view, the colours, the equations and the receding wall`
      3. `fix(gui): fit a 2D drawing to the window with its texts at their real size`
      4. `feat(geometry): describe each layer of a flexible pipe by its own data`
      5. `feat(ui): enter the data of each layer of a flexible pipe`
      6. `fix(cfd): stop the solver also while it is still loading`
      7. `fix(gui): keep the heading of a report figure on the page of its figure`
      8. `feat(cfd): mesh the exact interlocked carcass of a flexible pipe`
      9. `feat(ui): the Carcass page of a flexible pipe, its drawings, results and report`
      10. `fix(gui): keep the names of the layers off the layers in the 3D view`
      11. `docs(manual): explain the layer data and the exact carcass of a flexible pipe`
      12. `test(gui): squeeze the numbers of the colour bar with any system font`
      13. `fix(cfd): use the present absolute pressure in the density check of a flow`
      14. `fix(ui): say everything that the absolute pressure is used for with a constant density`
      15. `docs(manual): say that a pressure given after the simulation calls for no other one`
      16. `docs: record the layers of a flexible pipe and its exact carcass in the CFD`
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
git commit -m "test(gates): register the Windows ratchet reference for the exact carcass"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_f7
Get-Content 'arquivos\vigia\roteiro_f7\status.json' -TotalCount 3
```

- [ ok] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 289 vigiados`** e depois **`CATRACA: OK`**.
- [ok ] A linha esperada: **`SUITE: PASS passed=3379 failed=0 errors=0 skipped=12`**. Cole aqui a linha que saiu, por extenso (é a 2.ª linha do `status.json`):
      - vigia: ` "linha": "SUITE: PASS passed=3379 failed=0 errors=0 skipped=12 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=724.7s",
 "ok": true,`

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 3391: mande o arquivo `arquivos\vigia\roteiro_f7\log.txt`.

O projeto das partes A a C daqui é o de exemplo, com a **CFD setup 6** já simulada. Todas as medidas são de exemplo, e não de um fabricante.

```powershell
.\.venv\Scripts\python.exe -m gui.main 'arquivos\carcaca_simulada_copia_medida\carcaca_simulada.json'
```

Deixe a tela em **English** e **View → Decimal places** em **3**.

## A · As camadas do duto flexível

- [ok ] Escolha **Flexible riser 1** e **Edit inputs…**. A tabela das camadas tem nove linhas, e a coluna **Data** diz **complete** em todas. Escolha a primeira, **Carcass**, e aperte **Layer data…**. Embaixo, em **Calculated from these data**: o ângulo de **88.142** °, a profundidade do vão de
      **6.000** mm e a folga de **1.142** mm com o gancho encostado na alma.
- [ok ] Na janela da camada, apague o passo (**pitch: from one strip to the next**): ela diz **Missing: pitch: from one strip to the next.** e não faz conta nenhuma. Escreva **6**: a recusa diz que o passo tem de ter pelo menos **6.535** mm. **Cancel**.
- [ok ] Escolha a camada 5 (a armadura de tração de dentro), **Layer data…**, e mude o número de fios de **41** para **45**: a janela recusa, porque cada um tem **12.000** mm e só há **11.438** mm para ele. **Cancel** nas duas janelas.
- [ok ] Aba **Model**, desenho **Cross-section**: cada fio e cada perfil no lugar dele. **Cut through the layers**: a parede cortada ao longo do duto, com a tira em S em baixo. **Layers in 3D**: o duto descascado, com o nome de cada camada ao lado dela, que gira como as outras vistas.

## B · A carcaça exata

- [ok ] Escolha **CFD setup 6** e **Edit inputs…**, página **Carcass**: **Mesh the exact carcass** marcada, a camada de **4.200** mm e a tira **complete**. A nota diz que nenhuma medida tem valor sugerido.
- [ok ] **Add place** duas vezes: em **0** m, **10** mm; em **0.4** m, **13** mm. Aperte **Calculate**. No painel **Messages**: **This geometry has no mesh. At 0.373 m from the start of the target the gap between two strips would be 6.465 mm, and the interlock only allows 2.500 to 3.600 mm.**
      Tire as duas linhas (**Remove place**) e aperte **Calculate** outra vez: o aviso some, e a página **Erosion** volta a mostrar a erosão que já estava calculada. **OK**.
- [ ok] Aba **Results**, na conferência do corte: **Smallest gap between two strips [mm]** 2.501 e **Largest gap between two strips [mm]** 3.499. São diferentes porque a curva abre o vão por fora e fecha-o por dentro.
- [ok ] Aba **Model**, desenho **Mesh: cut along the axis**: aproxime com a roda numa tira. As células acompanham o gancho, a face e o vão. Desenho **Flow: velocity on the section**: as cores entram no vão, quase parado.
- [ok ] Desenho **Erosion: wall map in 3D**: o tubo aberto por dentro, com a areia a bater na borda das tiras do lado de fora da curva.

## C · O que o CFD diz da carcaça

- [ok ] Aba **Results**, no escoamento: o fator de atrito pela queda de pressão, **0.035**, e o de um tubo com a rugosidade D/250, **0.028**.
- [ok ] Na erosão: **Erosion peak [mm/ton]**, **0.752**, e **CFD / empirical model**, **off the target**: o ponto 1 está na volta do gancho (**hook**) de uma tira 0.7 mm depois do fim da curva, e um aviso o diz.
- [ok ] No alvo, **Highest erosion in the target, in a 5.080 mm disc [mm/ton]**, **0.319**, e **Geometry factor of the carcass by CFD, in a 5.080 mm disc**, **2.586**, contra **2.000** da análise de erosão: é este que se compara. No disco pequeno da tira (**1.837** mm), **5.983**, porque a erosão se junta na borda.
- [ok ] Aba **Charts**, **Erosion: each part**: a perda em cada parte da tira, com a do gancho **1.70 vezes a da face de dentro**.
- [ok ] **Edit inputs…**, página **Erosion**, **Save report…**, num PDF em `arquivos`: depois do mapa inteiro vem **Erosion map: around point 1, 3 diameters wide**, com as tiras e a borda gasta à vista. **Cancel** na janela.
- [ok ] A pressão absoluta dada depois de simular (um defeito antigo, consertado). Aba **Results**, em **Flow on disk**: **Density change that the pressure would cause [%]**, **0.194**. **Edit inputs…**, página **Flow**, **Absolute pressure**: **2** bara, **Calculate** e **OK**. A mesma linha passa a **8.439**, com um aviso, e o pico da erosão
      continua **0.752**: não se pede outra simulação. Volte a **87**, **Calculate** e **OK**.

## D · O que não muda, e os manuais

- [ ok] **File → Open…**, sem gravar o de antes, e abra `arquivos\recuo_simulado\recuo_simulado.json`, o do roteiro da F6. A **CFD setup 5** tem os números que você viu nele, com as quatro etapas da parede que recua, e nenhuma página diz que o que está em disco é de outras entradas. A página **Carcass** não aparece: a base é uma curva.
- [ok ] **Help → User manual** e **Help → Technical manual**: abrem as edições novas (a 15 em português, a 14 em inglês). No do usuário, os capítulos 28 e 29; no técnico, as seções 29 e 30.
- [ok ] Feche o programa SEM gravar.

## E · As 26 leituras, para você confirmar (hoje W5; o texto inteiro em `docs/DECISOES.md`, D-2026-12-25-5 e -6)

As camadas (D-2026-12-25-5):

- [ok ] 1. Nenhum valor é sugerido: um campo em branco é um dado que falta. **Confirmo**?
- [ ok] 2. Os dados das camadas não mudam a erosão da norma; se a tira tem outra espessura que a da análise de erosão, sai um aviso. **Confirmo**?
- [ok ] 3. O ângulo conta-se do eixo do duto, no diâmetro do meio da camada. **Confirmo**?
- [ok ] 4. Dois dados do mesmo ângulo têm de bater a 0.1°; fora disso a camada é recusada. **Confirmo**?
- [ok ] 5. A carcaça é um S deitado com cantos em arco, e a folga mede-se na face do furo. **Confirmo**?
- [ok ] 6. O lado de fora da tira, que o fluido não molha, só se desenha; as cristas das pontas ficam ditas em milímetros. **Confirmo**?
- [ok ] 7. De um perfil em C ou em T desenha-se o lugar que ele ocupa, e uma nota o diz. **Confirmo**?
- [ok ] 8. As fitas sobem umas por cima das outras, e a espessura da camada confere-se com a delas. **Confirmo**?
- [ok ] 9. Duas armaduras de tração seguidas para o mesmo lado dão um aviso. **Confirmo**?
- [ok ] 10. O comprimento de cada camada nos desenhos é do desenho, e não um dado. **Confirmo**?
- [ok ] 11. Trocar o tipo de uma camada não apaga os dados dela enquanto a janela está aberta. **Confirmo**?
- [ok ] 12. O desenho 2D ajusta-se à janela contando os textos do tamanho que eles têm: muda um pouco o enquadramento de todos. **Confirmo**?

A carcaça exata (D-2026-12-25-6):

- [ok ] 1. Desligada no começo: a malha exata tem milhões de células e pede as medidas do fabricante. **Confirmo**?
- [ok ] 2. A malha é do próprio programa, em hélice, e não a do gerador automático que o plano previa. **Confirmo**?
- [ok ] 3. A carcaça vai pelo corte inteiro, também antes do alvo. **Confirmo**?
- [ok ] 4. Cada tira é rígida e acompanha o duto; o vão abre por fora da curva e fecha por dentro. **Confirmo**?
- [ok ] 5. Uma folga fora do que o intertravamento deixa recusa a malha. **Confirmo**?
- [ok ] 6. O passo ao longo do duto é seu, digitado ou de um CSV. **Confirmo**?
- [ok ] 7. O bico no fundo do vão fecha-se onde nenhum grão entra, e um grão que não passa pelo vão é recusado. **Confirmo**?
- [ok ] 8. O número de camadas junto da parede sai da folga do vão, e o y⁺ é o da face de dentro das tiras. **Confirmo**?
- [ok ] 9. O grão bate na tira exata, com a normal dela. **Confirmo**?
- [ok ] 10. O disco em que a erosão se mede cobre só a volta da tira que recebe o escoamento. **Confirmo**?
- [ok ] 11. A parede que recua não se calcula com a carcaça exata. **Confirmo**?
- [ ok] 12. O fator de geometria do CFD é a maior erosão dividida pelo modelo da curva sem o fator da carcaça, e o que se compara com o 2 da norma é o do disco de 10 % do diâmetro. **Confirmo**?
- [ok ] 13. O fator de atrito compara-se com o da regra D/250; é uma comparação, e não uma conferência. **Confirmo**?
- [ok ] 14. Na seção as tiras aparecem cortadas pela hélice, e a vista 3D abre-se por dentro. **Confirmo**?

## O push (só DEPOIS do RESULTADO)

Escreva o RESULTADO em `docs/sessions/`, uma cópia deste roteiro, marcada: `ROTEIRO_VALIDACAO_UI_2026-12-25_f7_RESULTADO.md`. O da F6 já está nos commits. Depois, um bloco de cada vez:

```powershell
Set-Location 'E:\Erosion Rate'
git add docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-25_f7_RESULTADO.md
git commit -m "docs: record the owner's UI run of the exact carcass"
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
