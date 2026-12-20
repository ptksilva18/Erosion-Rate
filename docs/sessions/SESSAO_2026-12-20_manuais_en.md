# Sessão 2026-12-20 — os manuais em inglês e o menu Help (D-2026-12-20-3)

## O ponto de partida

O GitHub em `e1a48d6` (o push da nuvem a pedido do dono, 21:11 UTC; o PC dele em dia, 21:12 UTC). A etapa 2 dos
manuais (`MANUAIS-EN`): os dois em inglês na organização ISO dos de português e o menu Help.

## O menu Help

- `gui/ajuda.py`: `PASTA_MANUAIS` (`docs/manual/` ao lado do programa), `ARQUIVOS` (os dois PDF),
  `LINGUA_DO_MANUAL` (pt → pt, en → en, es → en) e `caminho_manual`.
- `gui/main.py`: Help → User manual, Technical manual, o separador e About; `MainWindow.abrir_manual` abre o PDF pelo
  `QDesktopServices.openUrl` (em `self.abrir_url`, que as réguas trocam) e escreve no Messages: «Manual opened» (info),
  o arquivo que falta (erro), o sistema que não abriu (erro). As 5 chaves novas nas três línguas.
- A régua `tests/unit/test_menu_ajuda.py`: o menu nas três línguas, o PDF da língua da tela nos 6 casos (pt, en, es ×
  os dois manuais) com a linha do Messages, o arquivo que falta e o leitor que recusa, e os 4 PDF do programa no
  disco.
- O manual do usuário em português (Seção 6) diz o que o Help faz; o Word e o PDF dele refeitos.

## Os manuais em inglês

- As figuras e as capturas em inglês: `manual_figuras.py figuras --lingua en` (22 SVG, 12 PNG; o `MATPLOTLIBRC` do
  venv e o Xvfb no mesmo comando); os diagramas `manual_word.py diagramas --lingua en` (os dois mapas mentais em
  inglês, olhados); o Anexo A do usuário `manual_figuras.py mensagens --lingua en` (o do português não mudou: as
  chaves novas são `ui.log.*`, fora do anexo).
- `docs/manual/en/MANUAL_USUARIO.md` (17 seções, Anexo A, 25 figuras, 3 tabelas) e `MANUAL_TECNICO.md` (22 seções,
  Anexo A, Bibliografia, 4 figuras, 4 tabelas, 74 fórmulas em bloco), edição 1; os nomes da tela tirados de
  `idiomas/en.py`.
- A auditoria das fórmulas e dos números (`arquivos/261220_compara_formulas_pt_en.py`): o técnico com
  `em bloco pt/en: 74 74 | na linha pt/en: 376 376`, 0 diferenças em bloco e 0 na linha, na ordem, depois de trocar só
  as palavras traduzidas (a lista `MAPA` do script); os números do texto fora das fórmulas iguais nos dois manuais,
  a menos da edição e das datas do Prefácio.
- O Word e o PDF: `manual_word.py word --lingua en` (técnico 33 páginas, usuário 37) e `--lingua pt` (o usuário
  refeito; o técnico saiu idêntico, byte a byte). O PDF em inglês olhado inteiro numa folha de contatos e a página 11
  do técnico de perto (o cabeçalho, as fórmulas (12.5) a (12.11) com o número à direita).
- A régua (BUGS.md §28): a das equações do técnico só achava o anexo em português (`"## Anex"`), corrigida; a nova
  `test_manual_em_ingles_acompanha_o_portugues`. As duas iscas, cada uma UMA vez e desfeitas por cópia
  (`docs/manual/en/MANUAL_TECNICO.md` `e67b2f59…9f65`): `arquivos/vigia/en_isca/log.txt` e
  `arquivos/vigia/en_par_isca/log.txt`.

## Os números

```
$ python scripts/roda_suite.py completo --saida arquivos/vigia/manuais_en
SUITE: PASS passed=602 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=22.1s
$ python scripts/roda_suite.py coleta --saida arquivos/vigia/manuais_en_coleta
COLETA: 602 nós
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 70 vigiados · 0 mudados · 0 novos · 0 retirados
$ python scripts/varredura.py --repositorio
VARREDURA: LIMPA arquivos=314 achados=0
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
$ python scripts/censo_debitos.py
abertos = 13 (A:0 B:0 C:2 D:2 E:3 F:6) | fechados = 14 | sem data de medição = 0
```

No Windows esperam-se 600 passed + 2 skipped.

## O que fechou e o que mudou

- Fechou `MANUAIS-EN`. A W5: as 5 leituras da D-2026-12-20-3, no roteiro
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-20_manuais_en.md`, Parte F.
