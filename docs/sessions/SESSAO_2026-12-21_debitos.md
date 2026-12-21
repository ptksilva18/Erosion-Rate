# Sessão 2026-12-21 — oito débitos fechados (D-2026-12-21-1 a -5, BUGS.md §29 a §34)

## O ponto de partida

O GitHub em `91e8122` (publicado pelo dono, 2026-12-20 22:29 UTC); 13 débitos abertos (A:0 B:0 C:2 D:2 E:3 F:6). O dono,
2026-12-21 20:03 UTC: «ok, conseguimos fechar os debitos de uma vez?». A leitura do pedido: fechar agora, num pacote só,
todos os que se podem fechar. Fora: `CHOKE-GEOMETRIA` e `NORMA-APENDICE-C`, que são da fase CFD (o dono, 2026-12-20 22:29
UTC: «próximo passo, o CFD, mas quando eu inciar, ok?»), e os três desvios do Apêndice E, que esperam uma fonte (⛔ fator
de ajuste).

## O que entrou, por commit

1. `feat(core): add four analyses from the calculation reference`: `core/dnv/sonda_inversa.py`, `ensaio_ajuste.py`,
   `gestao_areia.py`, `salvaguardas.py`, `choke_diagnostico.py`, `escala_escoamento.py`, `entradas.py`; os quatro tipos
   em `core/analises.py`; os textos em `idiomas/*_analises.py`; as réguas do domínio, com as contas refeitas à mão.
2. `test: check the 3D picture and measure text with a real font`: `tests/imagem_3d.py`, `test_imagem_3d.py`, as fontes
   do Windows em `tests/harness_janelas.py`, `test_fonte_das_reguas.py`.
3. `feat(gui): open the four analyses and keep the exact typed numbers`: `gui/tipos/`, `gui/dialogs/analise.py` e as
   quatro janelas, os três gráficos, `gui/widgets/caixa_numerica.py` e `roda.py`, a regra I, o motivo da entrada que não
   vale nas abas, a base que fica na lista.
4. `docs(manual): cover the four analyses in both manuals`: o português na edição 3 e o inglês na edição 2 (as Seções 16
   a 19 do usuário; as 10.2, 12.7, 13.2 e 14 do técnico), as Figuras 26 a 33, o projeto de exemplo com 10 análises.
5. `docs(gui): state what the field decimals mean now`: o docstring de `gui/widgets/campos_erosao.py`, que ainda dizia que
   a caixa arredonda.
6. `docs: record the eight closed debts`: este registro.

Os commits 1 a 3 foram verificados sozinhos em worktrees limpas: só caem as 3 réguas dos manuais esperadas (o anexo das
mensagens nas duas línguas e o projeto de exemplo), que o commit 4 traz.

## As medições

- As teclas digitadas uma a uma, em três sistemas: `arquivos/261221_mede_caixas_numericas.py` (`…_antes.txt`,
  `…_depois.txt`), BUGS.md §29.
- A luz e a linha de centro da vista 3D: `arquivos/261221_mede_luz_3d.py`, `261221_mede_linha_3d.py`, BUGS.md §31.
- A F(α) da edição anterior da norma contra a Tabela E-4: `arquivos/261221_apendice_e_edicao_anterior.py`, BUGS.md §34
  (hipótese, não prova).
- Os valores do roteiro, lidos da janela principal real: `arquivos/261221_leituras_roteiro_debitos.py`, `_2.py`, `_3.py`.

As iscas, uma por régua nova, estão nas §29 a §33, com a pasta de cada corrida em `arquivos/vigia/`.

## No PC do dono

O dono autorizou uma sessão remota às 20:25 UTC. Ela serviu só ao conserto da fonte das réguas (BUGS.md §32): a suíte de
então, com ele, deu no Windows 614 passed e 2 skipped. ⚠️ O pacote inteiro ainda não rodou no Windows: o roteiro é a
primeira vez, também da régua da imagem 3D.

## Os números

```
$ python scripts/roda_suite.py completo --saida arquivos/vigia/debitos_final
SUITE: PASS passed=781 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=29.1s
$ python scripts/roda_suite.py coleta --saida arquivos/vigia/debitos_coleta
COLETA: 781 nós
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 77 vigiados · 0 mudados · 0 novos · 0 retirados · referência 684 linhas de número
$ python scripts/varredura.py --repositorio
VARREDURA: LIMPA arquivos=366 achados=0 nomes_proibidos=0 (lista ausente)
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
$ python scripts/censo_debitos.py
abertos = 6 (A:0 B:0 C:0 D:0 E:3 F:3) | fechados = 22 | sem data de medição = 0
```

A suíte também passa inteira com o sistema em pt_BR (`arquivos/vigia/completo_ptbr`: 781 passed). No Windows esperam-se
779 passed + 2 skipped, depois de registrar a referência da catraca do win32 (77 vigiados; os números são os mesmos).

## O que fechou e o que ficou

- Fechados: `GUI-CASAS-DECIMAIS`, `DES-EROSAO-ENTRADA-INVALIDA`, `REGUA-IMAGEM-3D`, `REGUA-FONTE-WINDOWS`,
  `GUI-SONDA-INVERSA`, `GUI-ENSAIO-B10`, `NORMA-SECAO-2`, `NORMA-TAB-4-4`.
- Nasceu `MATERIAL-ENSAIO-NA-CONTA` (o K e o n ajustados não podem ser usados direto numa análise de erosão).
- Abertos, 6: os dois da fase CFD, os três do Apêndice E e o novo.
- A W5: as 27 leituras das D-2026-12-21-1 a -5, no roteiro
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-21_debitos.md`, Parte F.
