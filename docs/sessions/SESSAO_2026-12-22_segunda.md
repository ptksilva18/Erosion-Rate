# Sessão 2026-12-22 — a segunda verificação das respostas (D-2026-12-22-2, BUGS.md §39)

## O ponto de partida

O pacote da verificação (`f7aa818`) entregue e NÃO publicado (GitHub `c99ff5f`). O dono, 2026-12-22 01:44 UTC, com o
RESULTADO do roteiro todo OK e as cinco leituras confirmadas: «FEITO, VERIFICAR RESPOSTAS NOVAMNETE». A suíte do Windows,
mandada na conversa às 01:45 UTC: `SUITE: PASS passed=927 failed=0 errors=0 skipped=2`.

A leitura do pedido: a mesma verificação crítica, agora sobre as cinco leituras da D-2026-12-22-1.

## O que se fez

1. O RESULTADO comparado com o roteiro: só as marcas mudam, todas OK.
2. Cada leitura posta à prova com contas novas, ANTES de mudar nada: o lado do erro nos 16 materiais que não são aço, os 12
   parâmetros da Tabela 4-1 nos nove componentes, e todas as explicações da E-4 que dão um fator constante.
3. O veredito (BUGS.md §39): a 2, a 3 e a 4 se sustentam; a 1 e a 5 ajustadas.
4. O conserto: o aviso que diz o lado do erro, os pontos fora de faixa nas duas curvas contra a velocidade, a régua do raio
   da E-4, e os textos dos manuais e das decisões. Nenhum número calculado mudou.

## O que entrou, por commit

1. `docs: record the owner's basis warnings UI run`: o RESULTADO do dono, byte a byte (sha256
   `b878fb039b5b08bb9b3e3c8fa2a126573e5eb76a7f3ae0fcdcfc8572dcbd89a5`).
2. `fix(erosion): say to which side the steel number errs for another material`: `core/dnv/base_empirica.py`, o executor, os
   textos nas três línguas, as réguas e a PROVA da catraca.
3. `fix(charts): count the points out of range in the velocity curves`: `core/dnv/escala_escoamento.py`, `limites.py`, as
   duas análises, os dois gráficos, as réguas e a PROVA da catraca.
4. `test(validation): 2007 is the likely cause of Table E-4, not the only one`: `tests/unit/test_edicao_2007.py`.
5. `docs(manual): cover the side of the error and the likely cause of Table E-4`: os manuais, o Word e o PDF. As figuras não
   mudaram (só a hora do Messages nas capturas, desfeita). O anexo das mensagens muda aqui: nos commits 2 a 4, sozinhos, as
   duas réguas dele caem.
6. `docs: record the second check of the readings`: este registro.

## As medições

- `arquivos/261222_segunda_verificacao_programa.py` (`.txt`): o lado do erro e a matriz das faixas.
- `arquivos/261222_segunda_verificacao_e4.py` e `261222_segunda_verificacao_e4b.py` (`.txt`): as explicações da E-4.
- `arquivos/261222_leituras_roteiro_segunda.py` (`.txt`): os valores do roteiro, lidos da janela principal real.
- As iscas: `arquivos/vigia/isca3` (BUGS.md §39).

## Os números

```
$ python scripts/roda_suite.py completo --saida arquivos/vigia/segunda_completa
SUITE: PASS passed=940 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 79 vigiados · 0 mudados · 0 novos · 0 retirados · referência 684 linhas de número
$ python scripts/censo_debitos.py
abertos = 2 (A:0 B:0 C:0 D:0 E:0 F:2) | fechados = 26 | sem data de medição = 0
```

No Windows esperam-se 938 passed + 2 skipped, depois de registrar a referência do win32.

## O que ficou

- Abertos, 2: `CHOKE-GEOMETRIA` e `NORMA-APENDICE-C`, os dois da fase CFD, que só começa quando o dono a iniciar.
- A W5: as 3 leituras da D-2026-12-22-2, na Parte F do roteiro `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_segunda.md`.
