# Sessão 2026-12-20 — a régua do PDF exportado no Windows sem fonte (BUGS.md §26) e a organização dos manuais (D-2026-12-20-1)

## O ponto de partida

O dono aplicou o pacote `erosion-rate-2026-12-19-manuais-word.bundle` (até `c7a57ce`), fez o roteiro dos manuais
(o RESULTADO todo marcado «ok», as 8 leituras das D-2026-12-19-10 e -11 confirmadas) e pediu (10:56 UTC) a
organização dos manuais num padrão normativo, «junto com o próximo passo», e o push. O ensaio do
`scripts/push_gate.ps1` no PC dele recusou o push:

```
SUITE: FAIL passed=555 failed=2 errors=0 skipped=2 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=23.5s
PUSH_GATE: RECUSADO - a suite nao passou (a linha SUITE acima)
FAILED tests/unit/test_exportar_desenho.py::test_pdf_com_texto_legivel[rota]
FAILED tests/unit/test_exportar_desenho.py::test_pdf_com_texto_legivel[curva]
E       AssertionError: o PDF não tem texto
```

O GitHub ficou em `2a2ab46` (conferido por `ls-remote`).

## A medição (no PC do dono)

`arquivos/261220_diag_pdf.py` (a curva exportada em PDF e o conteúdo dele), duas corridas:

| plataforma | a fonte real | o PDF |
|---|---|---|
| `windows` (o programa) | `'Segoe UI'` 9.0 pt, 12 px | `BaseFont SegoeUI-0-400`, 1 `/FontFile2`; 3 `BT`, `/F11 12 Tf` × 3, a escala 0.75 → 9 pt |
| `offscreen` (as réguas) | `''` (−0.75 pt) | nenhum `BaseFont`, nenhum `Tf`; 3 caixas preenchidas (`f`) |

Na corrida `offscreen` o Qt avisa: «QFontDatabase: Cannot find font directory E:/Erosion Rate/.venv/Lib/site-packages/
PyQt6/Qt6/lib/fonts. Note that Qt no longer ships fonts.» O programa está certo; a régua mede um processo sem fonte.

## O conserto e as provas

- `tests/unit/test_exportar_desenho.py`: `_sem_fonte`, `exportar_pdf_nativo` e `_exportar_pdf_noutro_processo`; sem
  fonte no processo, o PDF sai da plataforma nativa num processo à parte e é medido com a mesma conta.
- O ramo forçado no Linux (M2): `xvfb-run -a .venv/bin/python arquivos/261220_forca_nativo.py` →
  `plataforma xcb`, `curva: escala 0.75, fontes [12.0] → 9.0 pt`, `rota: … 9.0 pt`, `2 passed`
  (`arquivos/261220_forca_nativo.txt`).
- A isca (o filho sem o `vista.exportar`), UMA vez, desfeita por cópia: `2 failed`
  (`arquivos/261220_isca_nativo.txt`); `tests/unit/test_exportar_desenho.py` 656e0a61…aa59.

```
$ python scripts/roda_suite.py nos --saida arquivos/vigia/fonte1 -- tests/unit/test_exportar_desenho.py
SUITE: PASS passed=10
$ python scripts/roda_suite.py completo --saida arquivos/vigia/fonte_completo
SUITE: PASS passed=559 failed=0 errors=0 skipped=0
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 70 vigiados · 0 mudados
$ python scripts/censo_debitos.py
abertos = 15 (A:0 B:0 C:2 D:3 E:3 F:7) | fechados = 12 | sem data de medição = 0
```

## O que nasceu

- `REGUA-FONTE-WINDOWS` (D): as outras réguas de texto provam o Windows só com a fonte de caixa (BUGS.md §26).
- `MANUAIS-ORGANIZACAO` (D): o estilo das Diretivas ISO/IEC, Parte 2, nos dois manuais (D-2026-12-20-1), na etapa 2.

## O RESULTADO do roteiro dos manuais

`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_manuais-word_RESULTADO.md`, o arquivo do dono byte a byte (sha256
`03cfd018349ec0f2cf9b974932dd530a5a4681c19b92f9098c0055eb6d21f41b`), o primeiro commit do pacote. A linha da suíte do
roteiro está marcada «ok» com `passed=557`; o ensaio do push, no mesmo commit, deu as 2 quedas: a última linha de
`arquivos\vigia\roteiro_manuais\log.txt` foi pedida no roteiro novo.
