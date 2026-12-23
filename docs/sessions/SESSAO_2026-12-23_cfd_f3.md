# Sessão 2026-12-23 — a fase CFD: a etapa F3, o escoamento (D-2026-12-23-1, BUGS.md §42)

## O ponto de partida

GitHub `5c02e00` (a F2, publicada pelo dono) e dois commits locais de documentos por cima: `3e8f950`, o RESULTADO do roteiro da F2, byte
a byte, e `360272e`, as 13 leituras confirmadas. A suíte de partida, no Linux: `SUITE: PASS passed=1458`.

## O que se fez

1. Um erro da F1 consertado, num commit só dele: o corte agora deixa 2 D de tubo reto entre o plano que a entrada copia e o primeiro
   componente. E um da F2, no commit seguinte: a primeira célula da malha sai do tubo mais largo do corte.
2. O domínio (`core/cfd/`): o fluido da análise de base e o modelo de turbulência pelo Reynolds; a entrada que copia o escoamento de um
   plano adiante, a saída que não deixa o fluido voltar acelerado e a parede; a numérica; quando a conta convergiu; a divisão da malha
   entre os processos; a leitura dos campos de volta para o lugar de cada célula; os números do resultado, com as conferências; o corte, a
   seção e a parede em cores.
3. O que roda fora do programa (`execucao/`): a simulação em paralelo, com o andamento lido enquanto o solver roda; parar, continuar e
   recomeçar; a saída que se alonga quando há refluxo; a conta que diverge e para na hora; a medida do número de processos; e a árvore de
   processos que acaba junto com o programa.
4. A tela: as abas **Flow** e **Simulate** na janela da análise, os seis desenhos do escoamento na Model, os três gráficos na Charts e os
   números na Results.
5. Os manuais, nas duas línguas: a Seção 24 do manual do usuário e a 25 do técnico, com as figuras, as capturas, o Word e o PDF.
6. Os achados consertados na sessão: BUGS.md §42.

## O que entrou, por commit

1. `docs: record the owner's CFD mesh UI run` e `docs: record the confirmed CFD mesh readings` (`3e8f950`, `360272e`): o RESULTADO da F2 e as
   13 leituras confirmadas.
2. `fix(cfd): keep two diameters of straight pipe after the recycled plane` (`c14a8a7`): o erro da F1.
3. `fix(cfd): size the first cell from the widest pipe of the cut` (`54bbf24`): o erro da F2.
4. `feat(cfd): write, read and judge the steady flow on the structured mesh` (`ef564bb`): `core/`, os textos nas três línguas, as réguas do
   domínio e a PROVA da catraca. Sozinho, caem 6 réguas, da tela, do anexo dos manuais e do projeto de exemplo.
5. `feat(execution): run the flow in parallel, stop it, continue it and lengthen the outlet` (`2a0b1e4`): `execucao/` e as réguas dele, com as
   do solver de verdade. Sozinho, caem as mesmas e a do teste do solver na tela, 7.
6. `feat(gui): simulate the flow from the CFD setup analysis` (`06b7109`): a janela, os desenhos, os gráficos e as réguas da tela. Sozinho,
   caem 3, do anexo das mensagens e do projeto de exemplo, que entram no seguinte.
7. `docs(manual): add the CFD flow to both manuals` (`26b34dd`): com ele a suíte passa inteira.
8. `docs: record the third step of the CFD phase`: este registro.

## As medições

- `arquivos/261223_todas_as_geometrias.py`: cada geometria das réguas da malha simulada de ponta a ponta (`261223_geometrias_sem_te.txt` e
  `261223_geometrias_parte2.txt` a `parte5.txt`), e `261223_criterios.py` (`.txt`): a iteração em que cada critério de convergência pararia e o
  erro que ele deixa.
- `arquivos/261223_mede_te.py`: o tê de malha fina. `261223_confere_atrito.py`: o atrito em 14 tubos contra a referência.
- `arquivos/261223_folga_reciclagem.py` (`.txt`): o mesmo alvo com 0 a 3 D de folga depois do plano copiado.
- `arquivos/261223_disputa_do_registro.py`: a leitura e a gravação do registro ao mesmo tempo, com e sem insistir.
- `arquivos/261223_tes_no_tempo.py`: os tês simulados no tempo, na mesma malha.
- `arquivos/261223_iscas_escoamento.py` (`_1.txt` a `_13.txt`): as 160 iscas, uma de cada vez, numa cópia do repositório.
- `arquivos/261223_leituras_roteiro_escoamento.py`: os valores do roteiro, lidos da janela principal com o solver de verdade, no
  computador do dono.

## Os números

```
$ python scripts/roda_suite.py completo --saida arquivos/vigia/f3_full
SUITE: PASS passed=1782 failed=0 errors=0 skipped=2 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 129 vigiados · 0 mudados · 0 novos · 0 retirados · referência 684 linhas de número
$ python scripts/censo_debitos.py
abertos = 5 (A:0 B:0 C:1 D:0 E:0 F:4) | fechados = 26 | sem data de medição = 0
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
```

No Windows, no computador do dono, antes de entregar (uma cópia do repositório em `arquivos\prova_f3b`, no commit `26b34dd`; o
repositório dele não se tocou):

```
CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 129 vigiados · referência 684 linhas de número
SUITE: PASS passed=1772 failed=0 errors=0 skipped=12 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0
```

- Os 2 pulados no Linux são só do Windows. Os 12 do Windows: 7 do ambiente e dos arquivos do solver do Linux, 2 de permissões POSIX, 2 de
  encerrar à força (lá, terminar já é à força) e 1 que não vale numa continuação.
- As réguas com o solver de verdade rodaram nos dois, com a v2606.
- O exemplo no computador dele (10 núcleos; 651 456 células): a malha em 7.1 s; a medida escolheu 8 processos; parado na iteração 62 e
  continuado, convergiu na 362. Os números de lá e os da nuvem, que convergiu na 350 sem parar: a queda de pressão 713079.071 e
  713073.531 Pa, a tensão média no alvo 516.855 e 516.833 Pa, o y⁺ médio 86.605 e 86.601.

## O que ficou

- Abertos, 5: `CHOKE-GEOMETRIA`, `NORMA-APENDICE-C` (em curso), `DES-ROTA-NUMEROS`, `CFD-SONDA-MALHA` e `CFD-ESCOAMENTO-NO-TEMPO` (novo: um
  escoamento que oscila não tem uma solução permanente, e o programa só avisa).
- A W5: as leituras da D-2026-12-23-1, na Parte F do roteiro `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-23_cfd_f3.md`.
- A etapa seguinte: a F4, a areia e a erosão por impacto.
