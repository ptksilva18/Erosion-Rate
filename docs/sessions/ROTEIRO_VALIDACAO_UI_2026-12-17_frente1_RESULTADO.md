# Roteiro de validação pela tela — 2026-12-17, a 1.ª frente: a janela de erosão e as três línguas

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_janela_erosao.py`,
`tests/unit/test_janelas_acessiveis.py` e `tests/unit/test_dnv_validacao.py`. O resultado vai a
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-17_frente1_RESULTADO.md` (o dono).

## 0 · Preparação — PowerShell, na raiz do repositório

```powershell
Set-Location 'E:\Erosion Rate'
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_frente1
.\.venv\Scripts\python.exe scripts\catraca.py verificar
.\.venv\Scripts\python.exe -m gui.main
```

- [nok ] A última linha do vigia começa por **`SUITE: PASS`** com `passed=111 failed=0 errors=0 quedas=0 limites=0 orfaos_depois=0`.
- [ nok] A catraca diz **`CATRACA: OK — versão código 2 · registrada 2`**.

## 1 · O exemplo de cálculo da norma (curva, multifásico)

**Tools → Erosion calculation…**

- [ ok] Aba **Component**: Component **Pipe bend**; Target material **Carbon steel**; Erosive agent **Quartz sand**;
      Piping layout **Single component (> 10 D upstream)**; Inner diameter **0.10000 m**; Radius of curvature
      **1.500**.
- [ok ] Aba **Fluid**: Input **Superficial velocities**; as velocidades superficiais **5.0000** (líquido) e **10.0000**
      (gás); Liquid density **800.000**, Gas density **100.0000**, as viscosidades **0.001000000** (líquido) e
      **0.000015000** (gás) — as quatro propriedades com **given** marcado.
- [ok ] Aba **Sand**: Particle diameter (d50) **250.000 µm**; Particle density desmarcada; Load unit **ton/year**;
      Sand load **0.1**; Total sand mass desmarcada.
- [ok ] Aba **Results** → **Calculate**. Esperado, na 1.ª linha: **0.014395967310546785** [mm/ton]; na 2.ª:
      **0.0014395967310546786** [mm/year]. A norma imprime 0.014 e 0.0014.
- [ok ] A janela não muda de tamanho ao calcular; o painel **Messages → Warnings** não mostra aviso (o caso está
      dentro das faixas de aplicação).

⭐ **Bate?**

## 2 · Um caso do Apêndice E com aviso (Tabela E-4, caso 1)

- [ok ] Component **Pipe bend**, **Single component (> 10 D upstream)**, Inner diameter **0.02650 m**, Radius of
      curvature **5.000**; Fluid: velocidades **6.2** (líquido) e **9.0** (gás), as duas densidades **415**, as duas
      viscosidades **0.000410000**; Sand: **250 µm**, Load unit **ton/year**, Sand load **0.1**.
- [ ok] **Calculate**: 1.ª linha **0.2694417556356064** [mm/ton] (a norma imprime 0.3). A janela diz
      **1 warning(s) — see the Messages panel.**; **Messages → Warnings** mostra UMA vez:
      «The gas viscosity (0.00041 kg/ms) is outside the model application range [1e-06, 0.0001] kg/ms.»
      (é um efeito da entrada: a Tabela E-4 só dá a viscosidade da mistura, e as duas fases a recebem.)

⭐ **Bate?**ok

## 3 · As três línguas

- [ok ] **View → Language → Português**: menus **Arquivo · Editar · Exibir · Ferramentas · Ajuda**; os docks e a barra
      de estado em português. Abrir a janela de erosão: título, abas, rótulos, unidades com palavra (mm/ano) e
      avisos em português.
- [ok ] **Español**: o mesmo, em espanhol.
- [ok ] Fechar e abrir o programa: volta na última língua escolhida. Voltar a **English**.

⭐ **Bate?**ok

## 4 · A janela em tela pequena

- [ok ] Com a janela de erosão aberta, diminuir até o mínimo: cada aba rola sozinha; **OK** e **Cancel** à vista.
- [ok ] Trocar de componente (ex.: **Reducer**, **Flexible pipe (interlock carcass)**, **Choke gallery**): só os
      campos daquele componente aparecem; todos os campos numéricos começam na MESMA coluna e têm a MESMA largura.
- [ok ] Um erro de entrada: **Reducer** com o diâmetro de saída igual ao de entrada → **Calculate**: a mensagem
      aparece na janela, a tabela fica vazia, nada fecha.

⭐ **Bate?**ok

## 5 · O projeto guarda o caso

- [ ok] Calcular um caso, **File → Save As…** em `arquivos\caso_roteiro_261217.json`, **File → New**, **File → Open…** o
      mesmo arquivo: o painel **Project** mostra o componente; abrir a janela de erosão: os campos voltam iguais e
      **Calculate** dá os MESMOS números.

⭐ **Bate?**ok

## Parte C — as notas de W5 (para revisão; ⛔ nenhuma decisão pedida aqui)

1. As 11 leituras da norma (D-2026-12-17-2): P0 na Eq. 4.14; m_p uma vez na Eq. 4.48; β ≥ 40 na Eq. 4.43; C_unit
   exato (3.1536·10^10); R em J/(kmol·K); R da galeria em diâmetros; o fator da carcaça por cima do GF; as fronteiras
   da Figura 4-8; GF 4 para «fora do plano»; a Eq. 4.22 como impressa; agente não-quartzo só com alvo de aço.
2. Os desvios do oráculo que ficam abertos: E-3 +2.75 %, E-4 casos 5–12 de −7.3 % a +2.4 %, E-5 −7.8 % / −4.2 %
   (`BUGS.md` §2.4).
3. A E-1 usa o alvo de 7800 kg/m³ (a tabela diz 7800 com a descrição SS-316).
