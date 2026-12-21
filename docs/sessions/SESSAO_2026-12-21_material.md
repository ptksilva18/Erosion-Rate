# Sessão 2026-12-21 — a edição de 2007 e o material do usuário (D-2026-12-21-7 e -8, BUGS.md §36 e §37)

## O ponto de partida

A reconferência publicada (GitHub `c99ff5f`), 6 débitos abertos. O dono, 2026-12-21 22:45 UTC, com o PDF da edição de
novembro de 2007 da norma no projeto: «add a norma de 2007, vamos avançar nos debitos o que conseguirmos de vez agora».

A leitura do pedido: avançar em tudo o que podia avançar agora. Os três desvios (`E3-DESVIO`, `E4-DESVIO`, `E5-DESVIO`)
esperavam essa fonte; o `MATERIAL-ENSAIO-NA-CONTA` esperava a palavra dele. O `CHOKE-GEOMETRIA` e o `NORMA-APENDICE-C` são
da fase CFD, que só começa quando ele a iniciar.

## O que se fez

1. A edição de 2007 lida na página renderizada e refeita à mão, sem importar a conta do projeto: ela dá, nos 4 dígitos, os
   72 resultados que aquela edição imprime do programa dela.
2. As duas edições comparadas: na curva, só a F(α) mudou.
3. As Tabelas E-3, E-4 e E-5 medidas contra as duas, com o arredondamento das entradas impressas: elas saem da de 2007.
4. O material do usuário no domínio, na cadeia das análises, na janela de erosão, no Properties e nos gráficos.
5. A releitura do diff, que achou o campo escondido que parava o tubo reto (BUGS.md §36), consertado antes de entregar.
6. Os manuais nas duas línguas: o material do usuário, a causa dos desvios, a Figura 33 nova.

| débito | como estava | como fecha |
|---|---|---|
| `E3-DESVIO` | +2.75 %, sem causa | o arredondamento do diâmetro impresso |
| `E4-DESVIO` | de −7.3 % a +2.4 %, uma hipótese | a F(α) de 2007; o caso 10, com a velocidade do gás |
| `E5-DESVIO` | −7.79 % e −4.19 %, sem causa | a densidade única dos aços e o F(α) = 1 de 2007 |
| `MATERIAL-ENSAIO-NA-CONTA` | o K e o n do ensaio sem uso | o «Material do usuário» na análise de erosão |

## O que entrou, por commit

1. `test(validation): reproduce Appendix E with the 2007 edition of the reference`: `tests/unit/test_edicao_2007.py` e o
   docstring de `test_dnv_validacao.py`.
2. `feat(material): use a user-defined material in the erosion calculation`: `core/dnv/material_alvo.py`, o `Caso`, o
   executor, a cadeia, a janela, os textos nas três línguas, as réguas e a PROVA da catraca. Verificado sozinho numa
   worktree limpa: 895 passam e só caem as 2 réguas do anexo das mensagens dos manuais, que o commit 3 traz.
3. `docs(manual): cover the user-defined material and the 2007 edition`: a edição 4 em português e a 3 em inglês, as
   figuras, o Word e o PDF.
4. `docs: record the 2007 edition and the user-defined material`: este registro.

## As medições

- `arquivos/261221_edicao_2007.py` (`.txt`): as Tabelas E-1 a E-5 contra as duas edições.
- `arquivos/261221_programa_2007.py` (`.txt`): as janelas e o estudo de parâmetros da edição de 2007.
- `arquivos/261221_leituras_roteiro_material.py` (`.txt`): os valores do roteiro, lidos da janela principal real.
- As iscas: `arquivos/vigia/isca1` e `isca2` (BUGS.md §36 e §37).

## Os números

```
$ python scripts/roda_suite.py completo --saida arquivos/vigia/debitos2_final
SUITE: PASS passed=897 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 78 vigiados · 0 mudados · 0 novos · 0 retirados · referência 684 linhas de número
$ python scripts/censo_debitos.py
abertos = 2 (A:0 B:0 C:0 D:0 E:0 F:2) | fechados = 26 | sem data de medição = 0
```

No Windows esperam-se 895 passed + 2 skipped, depois de registrar a referência do win32.

## O que ficou

- Abertos, 2: `CHOKE-GEOMETRIA` e `NORMA-APENDICE-C`, os dois da fase CFD.
- A W5: as 6 leituras da D-2026-12-21-7 e as 4 da D-2026-12-21-8, na Parte F do roteiro
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-21_material.md`.
