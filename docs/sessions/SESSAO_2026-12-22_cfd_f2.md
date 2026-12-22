# Sessão 2026-12-22 — a fase CFD: a etapa F2, a malha de cada componente (D-2026-12-22-4, BUGS.md §41)

## O ponto de partida

GitHub `736f065` (a F1, publicada pelo dono) e dois commits locais de documentos por cima, `056f2a3` e `dc7152c`. A suíte de
partida, no Linux: `SUITE: PASS passed=1066`. A F0, a prova do solver no computador do dono, fechou no mesmo dia.

A palavra do dono, durante a etapa: «usa o drive E para simulações, ele tem espaço demais quando for salvar» e, meia hora depois,
«lembra que o software não é para este pc exclusivo e sim para qualquer, logo, não se preocupe com tamnho de malha, solver etc...
cada umcom seu pc». A leitura: o drive E é uma escolha que ele faz na janela, e nada no código é do computador dele; o programa
procura o solver ou o usuário o aponta, e o tamanho da malha não tem limite pelo computador.

## O que se fez

1. O domínio (`core/cfd/`): a malha estruturada de tubo reto, curva, redução, solda, tê cego, duto flexível e riser. O programa
   calcula cada ponto; o gerador do solver só monta as células, e o verificador dele aprova ou reprova.
2. O que roda fora do programa (`execucao/`, uma camada nova, sem interface): achar o solver no Windows e no Linux, montar o ambiente
   dele, rodar e parar um utilitário, e trocar a malha anterior pela nova só depois de conferida.
3. A tela: as abas **Mesh** e **Generate** na janela da análise, os três desenhos da malha na Model, a geração em segundo plano com o
   passo na barra de estado, e a janela **Tools → CFD environment…**.
4. Os manuais, nas duas línguas: a Seção 23 do manual do usuário e a 24 do técnico, com as figuras, as capturas, o Word e o PDF.
5. Os achados consertados na sessão: BUGS.md §41.

## O que entrou, por commit

1. `feat(cfd): build the structured mesh of the cut geometry point by point`: `core/cfd/`, `core/geometria/grade3d.py`, os textos nas
   três línguas, as réguas do domínio e a PROVA da catraca.
2. `feat(execution): find the solver, run it without a terminal and swap the mesh in`: `execucao/` e as réguas dele. Nestes dois
   commits sozinhos caem 7 réguas da tela, dos textos da tela e do anexo dos manuais, que entram nos dois seguintes; as do domínio
   e as da execução passam.
3. `feat(gui): add the mesh to the CFD setup analysis`: a janela, o serviço de fundo, os desenhos e as réguas da tela. Sozinho,
   caem 3, do anexo das mensagens e do projeto de exemplo, que entram no seguinte.
4. `docs(manual): add the CFD mesh to both manuals`: com ele a suíte passa inteira.
5. `docs: record the second step of the CFD phase`: este registro.

## As medições

- `arquivos/261222_malha_prova.py`, `261222_te_prova.py`, `261222_volume_prova.py` e `261222_qualidade_prova.py`: a malha de cada
  componente com o solver de verdade, antes de as réguas existirem.
- `arquivos/261222_iscas_malha.py` (`_1.txt` a `_4.txt`): as 71 iscas, uma de cada vez, numa cópia do repositório.
- `arquivos/261222_leituras_roteiro_malha.py` (`.txt`): os valores do roteiro, lidos da janela principal real com o solver de verdade.

## Os números

```
$ python scripts/roda_suite.py completo --saida arquivos/vigia/f2_final1
SUITE: PASS passed=1458 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 112 vigiados · 0 mudados · 0 novos · 0 retirados · referência 684 linhas de número
$ python scripts/censo_debitos.py
abertos = 4 (A:0 B:0 C:1 D:0 E:0 F:3) | fechados = 26 | sem data de medição = 0
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
```

No Windows, no computador do dono, antes de entregar (uma cópia do repositório em `arquivos\prova_f2`, no commit `2ea4e6f`; o
repositório dele não se tocou):

```
CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 112 vigiados · referência 684 linhas de número
SUITE: PASS passed=1451 failed=0 errors=0 skipped=7 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0
```

- Os 7 pulados são os que só valem no Linux: 4 do ambiente do solver, 1 de encerrar à força e os 2 de permissões POSIX.
- As réguas com o solver de verdade rodaram lá, com a v2606 para Windows.
- A mesma leitura do roteiro, pela janela principal: todos os números iguais aos da nuvem, até o último algarismo, e os arquivos da
  malha do mesmo tamanho. A malha do exemplo levou 8.8 s e a do tê, 6.8 s, gravadas no drive E.
- O programa achou sozinho as duas versões do solver instaladas, usou a mais nova e achou o MS-MPI.

## O que ficou

- Abertos, 4: `CHOKE-GEOMETRIA`, `NORMA-APENDICE-C` (em curso), `DES-ROTA-NUMEROS` e `CFD-SONDA-MALHA` (novo: a sonda não tem malha
  porque a análise não tem as medidas dela).
- A W5: as 13 leituras da D-2026-12-22-4, na Parte F do roteiro `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_cfd_f2.md`.
- A etapa seguinte: a F3, o escoamento.
