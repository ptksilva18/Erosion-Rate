# Roteiro de validação pela tela — 2026-12-24, a sonda, o choke e a vista 3D dos componentes (D-2026-12-24-4)

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_janela_cfd_sonda.py`, `test_janela_cfd_choke.py` e `test_componente_3d.py`; os valores esperados foram lidos da janela principal com o projeto de exemplo e o solver de
verdade, no seu PC e no Linux (`arquivos/261224_leituras_roteiro_sonda_choke.py`), numa cópia do repositório. O resultado vai a `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_cfd_sonda_choke_RESULTADO.md` (o dono), DEPOIS de trazer os commits: uma CÓPIA
deste arquivo, marcada.

**É o único roteiro à espera, e fecha a F5.** O que entrou: a sonda e o choke na análise **CFD setup**, e uma vista 3D de cada componente. Depois do seu push eu paro: a F6 só começa quando você disser.

Nenhuma análise que você já tem muda de número, e nenhum cálculo do CFD já feito pede outro. Só a simulação da sonda (parte C) corre no roteiro, uns 4 minutos no seu PC. A do choke leva horas, e já está feita (parte E).

Rode os blocos UM de cada vez e confira o ⛔ PARE de cada um antes do próximo.

## 0 · Trazer os commits — PowerShell

O pacote é `erosion-rate-2026-12-25-cfd-sonda-choke.bundle`. Já o deixei em `E:\Erosion Rate\arquivos\`; o `sha256` vem na mensagem da conversa.

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager branch --show-current
git --no-pager log --oneline -1
git --no-pager status -s
(Get-FileHash 'arquivos\erosion-rate-2026-12-25-cfd-sonda-choke.bundle' -Algorithm SHA256).Hash.ToLower()
git bundle verify 'arquivos\erosion-rate-2026-12-25-cfd-sonda-choke.bundle'
```

⛔ PARE se: o ramo não é `main`; o último commit não é `b4bf8bb` (o do conserto do parar no Windows); o `status` lista algo; o hash difere do da mensagem; o `verify` não diz «is okay».

```powershell
git fetch 'arquivos\erosion-rate-2026-12-25-cfd-sonda-choke.bundle' claude/project-thread-k1wonf
git merge --ff-only FETCH_HEAD
git --no-pager log --oneline -10
git --no-pager log -9 --format='%ae %ce'
Select-String -Path 'core\cfd\haste.py' -Pattern '^class Haste'
Select-String -Path 'core\cfd\guarnicao.py' -Pattern '^class Medidas'
Select-String -Path 'core\geometria\componente_3d.py' -Pattern '^def cena_componente'
```

⛔ PARE se o `merge --ff-only` recusar ou se um dos `Select-String` não achar nada.
- [ok ] Os 9 commits em cima do `b4bf8bb`, de baixo para cima:
      `fix(cfd): warn when the pressure of a gas is cut in the flow in time`,
      `fix(gui): open a window wide enough for the titles of all its pages`,
      `fix(gui): leave out of a report what the flow in time measures by itself`,
      `fix(geometry): refuse too small a catenary spacing before building the points`,
      `feat(cfd): mesh an intrusive probe and a cage choke, and carry the sand in them`,
      `feat(gui): add the probe and choke inputs, their drawings and the erosion by part`,
      `feat(gui): show each component of an erosion analysis in 3D`,
      `docs(manual): explain the probe, the choke and the 3D views, and run an example of each`,
      `docs: record the probe and the choke of the CFD phase`.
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
git commit -m "test(gates): register the Windows ratchet reference for the probe and the choke in the CFD"
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_sonda_choke
Get-Content 'arquivos\vigia\roteiro_sonda_choke\status.json' -TotalCount 3
```

- [ok ] **`CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 222 vigiados`** e depois **`CATRACA: OK`**.
- [ok ] A linha esperada: **`SUITE: PASS passed=2671 failed=0 errors=0 skipped=12`**. Cole aqui a linha que saiu, por extenso (é a 2.ª linha do `status.json`):
      - vigia: `COLE_AQUI`

⛔ PARE se `failed` ou `errors` não for 0, ou se `passed` + `skipped` não somar 2683: mande o arquivo `arquivos\vigia\roteiro_sonda_choke\log.txt`.

```powershell
Copy-Item 'docs\manual\exemplos\projeto_exemplo.json' 'arquivos\exemplo_sonda_choke.json'
.\.venv\Scripts\python.exe -m gui.main 'arquivos\exemplo_sonda_choke.json'
```

Deixe a tela em **English** e **View → Decimal places** em **3**. A pasta dos casos é a mesma dos roteiros anteriores (**Tools → CFD environment…**).

## A · A vista 3D de um componente

- [ok ] Na árvore, escolha **Erosion 1**, aba **Model**: ao lado do título há uma caixa com **Dimensioned drawing** e **3D view**. Escolha **3D view**: a curva aparece aberta do seu lado, com a parede de fora em vermelho, a seta do escoamento e a nota do que é esquemático. Arraste para girar.
- [ ok] **Erosion 3**: na mesma vista, a ponta da sonda aparece no meio do tubo, com o ângulo dela. **Erosion 4**: a gaiola dentro do corpo do choke, com a nota **The cage is shown closed: its windows are not part of the gallery calculation.**

## B · A sonda na página Hot spot

- [ok ] **CFD setup 3**, **Edit inputs…**, página **Hot spot**: **Probe rod diameter** em **0.012700** m, **Distance from the wall to the middle of the tip** em **0.500** D e **Side where the rod enters** em **0.000** °.
- [ok ] Desmarque **given** no diâmetro, página **Mesh**, **Calculate**: **No mesh: The cut has a probe without the rod diameter. Give it on the "Hot spot" page.**. Marque de novo.
- [ok ] Ponha o diâmetro em **0.031** e aperte **Calculate**: **No mesh: In this pipe, the mesh round a probe is valid for a rod of 2.000 to 30.000 mm in diameter, and yours has 31.000 mm.**. Volte para **0.0127**.
- [ok] Ponha a distância em **0.1** e aperte **Calculate**: **No mesh: With this rod and this angle, the mesh is valid with the middle of the tip 0.314 to 0.686 D from the wall, and it is at 0.100 D.**. Volte para **0.5** e **Calculate**: **147360** células.

## C · A sonda no escoamento e na areia

- [ok ] Página **Generate**, **Generate mesh**: **147360** células, com todas as conferências **ok**.
- [ok ] Página **Simulate**, **Simulate**: **converged at iteration 600**, em uns **2 minutos** no seu PC.
- [ok ] Página **Erosion**, **Compute the erosion**: **the peak settled with 100000 particles**, em pouco mais de **1 minuto**.
- [ok ] Debaixo da tabela: **What a probe measures is the average loss on its tip face…**, e na aba **Results**, seção **Erosion: probe tip face**:

      | | seu PC | Linux |
      |---|---:|---:|
      | **Average loss on the probe tip face [mm/ton]** | 0.019 | 0.019 |
      | **Statistical error [%]** | 2.826 | 2.826 |
      | **Loss by the empirical model, at the target [mm/ton]** | 0.012 | 0.012 |
      | **CFD / empirical model [-]** | 1.671 | 1.671 |
      | **Impacts on the tip face** | 1311 | 1310 |
      | **Particles that hit the face / those it would see with the sand spread evenly over the section [-]** | 0.784 | 0.784 |
      | **Mean angle of the impacts [°]** | 32.390 | 32.391 |

      Os dois computadores não dão o mesmo número até a última casa, porque a corrida do solver com outro número de processos muda os algarismos do fim. Confere se o seu ficou entre **0.018** e **0.021** mm/ton.
- [ok ] Aba **Model**, **Erosion: wall map in 3D**: a face da ponta em cores, com os pontos numerados. **Flow: velocity on the section**: a haste branca no meio, e o fluido a contorná-la.

## D · O choke na página Choke

- [ok ] **CFD setup 4**, **Edit inputs…**: há uma página **Choke**, que as outras análises não têm. As medidas dela são **0.100**, **4**, **0.040**, **0.030** e **0.050**; são números de exemplo, de nenhum choke real.
- [ok ] Tire o **given** da abertura (**Plug opening**) e aperte **Calculate**: **Cannot calculate: Missing: the plug opening (missing dimensions: 1). Give them on the "Choke" page.**. Marque de novo.
- [ok ] Ponha a abertura em **0.039** e aperte **Calculate**: **No mesh: With an opening of 39.000 mm, the edge of the plug stops almost at the edge of the windows of row 1, and the gap does not fit in the mesh. Use an opening of up to 38.000 mm, or of 40.400 mm and above.**. Volte para **0.03** e **Calculate**.
- [ok ] Página **In time**: a simulação no tempo está ligada e não se pode desligar.
- [ok ] Aba **Messages**: **A grain that goes through a choke may break, and each piece wears less. The calculation does not include this: each grain crosses the whole cut with its size at the inlet.**

## E · O choke no escoamento e na areia (já simulado, no seu PC)

Um choke simula-se no tempo, e uma simulação que dê um número de confiança leva horas: a deste exemplo levou umas 8 horas no seu PC, com 10 processos. Deixei-a pronta em `arquivos\choke_simulado\`: a areia e o último trecho do escoamento são do programa deste pacote, que reconhece o caso inteiro como o desta análise.

- [ ok] **File → Open…**, sem gravar o de antes, e escolha `arquivos\choke_simulado\choke_simulado.json`. Escolha **CFD setup 4**.
- [ok ] **Edit inputs…**, página **Generate**: a malha em disco é a desta análise, com **150976** células e todas as conferências **ok**.
- [ok ] Página **Simulate**: **did not converge: it reached the maximum number of iterations, at 3000**. É só a partida da conta no tempo, e num choke ele não assenta mesmo.
- [ ok] Página **In time**: **the averages settled at 154.200 D/U**. Aba **Charts**, **Flow in time: monitors**: a faixa clara é a janela em que a areia anda, e a queda de pressão sai com **average of 403134.702 Pa, with an error of 1.441 %**.
- [ok ] Página **Erosion**: **the peak settled with 100000 particles**. O ponto 1 é no obturador (**plug, z 0.010 m**), com **0.498** mm/ton. Por baixo da tabela: **The empirical model of the base analysis is that of the gallery, between the body and the cage, and gives 0.024 mm/ton. There, the highest CFD point has 0.022 mm/ton.** O aviso de que falta o estudo de malha é o esperado.
- [ok ] Aba **Results**, seção **Erosion: parts of the choke**:

      | a perda no ponto que mais perde [mm/ton] | seu PC | Linux |
      |---|---:|---:|
      | **plug** | 0.498 | 0.540 |
      | **bore** | 0.313 | 0.259 |
      | **windows** | 0.225 | 0.201 |
      | **outside of the cage** | 0.022 | 0.018 |
      | **body** | 0.019 | 0.015 |
      | **inlet mouth** | 7.788e-05 | 6.384e-05 |

      Num choke os dois computadores afastam-se mais que na sonda: o escoamento é turbulento e muda no tempo, e cada corrida é uma amostra dele. Os dois dão o pico no mesmo ponto do obturador, a 8 % um do outro, e o erro da diferença é de 9 %. Na sua tela devem aparecer os da coluna **seu PC**.

- [ok ] Aba **Charts**, **Erosion: parts of the choke**: duas barras em cada parte, e a linha pontilhada do modelo empírico só ao lado do corpo e da gaiola por fora (**body** e **outside of the cage**), as duas partes que a fórmula cobre. Aba **Model**, **Erosion: wall map in 3D**: o corpo cortado ao meio, com a gaiola, as janelas e o obturador nas cores da perda.
- [ok ] **Save report…** em PDF, para `arquivos\`: a seção da erosão traz a tabela das partes e a frase dos grãos que não se quebram.

## F · O que não muda, e os manuais

- [ok ] **File → Open…**, sem gravar o de antes, e abra um dos projetos dos roteiros de 24 de dezembro em que você simulou alguma coisa: `arquivos\exemplo_ricochete_261224.json`, `arquivos\exemplo_tempo.json` ou `arquivos\exemplo_comprime.json`. Os números são os de antes, e nenhuma página diz que o que está em disco é de outras entradas. Se não simulou nada neles, passe adiante.
- [ok ] **Help → User manual** e **Help → Technical manual**: abrem as edições novas (a 13 em português, a 12 em inglês). No do usuário, os capítulos 22, 23 e 25; no técnico, as seções 19.7, 23.5, 23.6, 24.9, 25.9, 26.13 e 26.14.
- [ok ] Feche o programa SEM gravar.

## G · As 15 leituras, para você confirmar (hoje W5; o texto inteiro em `docs/DECISOES.md`, D-2026-12-24-4)

- [ ok] 1. A sonda é uma haste que entra pela parede do tubo, com a ponta cortada por um plano. A cunha no eixo, que a norma também desenha, não entra. **Confirmo**?
- [ ok] 2. O diâmetro da haste, quanto ela entra e de que lado são entradas. Sem o diâmetro o corte fica sem malha, e a ponta começa no eixo do tubo. **Confirmo**?
- [ok ] 3. O que se compara com a fórmula da norma é a perda média na face da ponta, que é o que uma sonda mede, e não o pico. **Confirmo**?
- [ ok] 4. A malha serve para hastes de 2 % a 30 % do diâmetro do tubo, num trecho reto, uma por corte. **Confirmo**?
- [ok ] 5. O choke é o de gaiola, com janelas redondas e iguais, um obturador que as tapa de cima para baixo e a saída a 90° da entrada. As outras guarnições não entram nesta conta. **Confirmo**?
- [ok ] 6. As medidas do choke são do fabricante, e o programa não sugere nenhuma. A abertura é a posição do obturador em milímetros: uma curva de Cv não entra nesta conta. **Confirmo**?
- [ ok] 7. Num choke o escoamento é sempre no tempo. **Confirmo**?
- [ ok] 8. A erosão sai por parte do choke. A fórmula da norma só se compara com o corpo e a gaiola por fora. **Confirmo**?
- [ok ] 9. Todas as partes têm o material da análise de base, e os grãos não se quebram; um aviso lembra disso em todo choke. **Confirmo**?
- [ ok] 10. Com o fluido que se comprime, a passagem mais apertada são as janelas, com o jato em 61 % da abertura. Se a vazão não cabe nem com as janelas cheias, a simulação não começa. **Confirmo**?
- [ok ] 11. Com esse fluido, no tempo, um aviso sai com o número de Courant acima de 20, e outro quando o solver corta a pressão para continuar. **Confirmo**?
- [ok ] 12. Uma galeria estreita pode não ter malha que preste. O verificador recusa-a, e o programa diz o que mudar. **Confirmo**?
- [ok ] 13. O alvo da erosão é a peça inteira: a haste com a ponta, ou o corpo do choke com a guarnição. **Confirmo**?
- [ ok] 14. A vista 3D é a segunda escolha na aba **Model**; o desenho cotado continua a primeira. **Confirmo**?
- [ok ] 15. Uma janela da areia mais curta do que o fluido leva para atravessar o corte dá um aviso. O valor de início, 100 D/U, continua. **Confirmo**?

## O push (só DEPOIS do RESULTADO acima)

Escreva o RESULTADO em `docs/sessions/`, uma cópia deste roteiro, marcada: `ROTEIRO_VALIDACAO_UI_2026-12-24_cfd_sonda_choke_RESULTADO.md`. Depois, um bloco de cada vez:

```powershell
Set-Location 'E:\Erosion Rate'
git add docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_cfd_sonda_choke_RESULTADO.md
git commit -m "docs: record the owner's UI run of the probe, the choke and the 3D views"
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
