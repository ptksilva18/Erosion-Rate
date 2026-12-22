# Sessão 2026-12-22 — a verificação das dez respostas (D-2026-12-22-1, BUGS.md §38)

## O ponto de partida

O pacote do material do usuário e da edição de 2007 (`e5032ca`) entregue e NÃO publicado (GitHub `c99ff5f`). O dono,
2026-12-22 01:06 UTC, com o RESULTADO do roteiro todo OK e as dez leituras confirmadas: «OK, verifica minhas respostas e se
achar que estou errado, pode refutar». A suíte do Windows, mandada na conversa às 01:06 UTC: `SUITE: PASS passed=895
failed=0 errors=0 skipped=2`.

A leitura do pedido: conferir cada resposta de novo contra a norma, o código e contas novas, e consertar o que não se
sustentasse, por cima do pacote que ele ainda não publicou.

## O que se fez

1. As páginas das duas edições relidas renderizadas (4.2, 4.5, 4.6, as Tabelas 3-2, 5-1 e 5-2, o Apêndice E), e cada
   componente calculado com cada tipo de material e de agente, ANTES de mudar nada.
2. O veredito, resposta por resposta (BUGS.md §38): cinco se sustentam, quatro ajustadas e uma refutada.
3. O conserto no programa: quatro avisos novos, uma recusa, a densidade da partícula conferida em todo componente, o material
   à vista, os pontos fora de faixa contados na sensibilidade. Nenhum número calculado mudou.
4. A causa dos desvios do Apêndice E dita por tabela, com três réguas novas em `tests/unit/test_edicao_2007.py`.
5. Os manuais nas duas línguas (edição 5 em português, 4 em inglês) e o README.

## O que entrou, por commit

1. `docs: record the owner's user material UI run`: o RESULTADO do dono, byte a byte (sha256
   `729eaf6e58c5751e8f739b4084685edfa2ccc44992defb931266d8a22a55833e`).
2. `fix(erosion): warn where the equation does not use the material or the agent`: `core/dnv/base_empirica.py`, os agentes, o
   material do usuário, o executor, a sensibilidade, a janela, o Properties, os textos nas três línguas, as réguas e a PROVA da
   catraca. Verificado sozinho numa worktree limpa: 923 passam e só caem as 2 réguas do anexo das mensagens dos manuais, que
   o commit 4 traz.
3. `test(validation): tell the 2007 cause table by table`: `tests/unit/test_edicao_2007.py`.
4. `docs(manual): cover the basis of the equations without K`: os manuais, o Word e o PDF. As figuras e as capturas não
   mudaram (só a hora do Messages, desfeita).
5. `docs: record the check of the ten readings`: este registro.

## As medições

- `arquivos/261222_verificacao_leituras.py` (`.txt`): os nove componentes × os materiais × os agentes, antes do conserto.
- `arquivos/261222_leituras_edicao_2007.py` (`.txt`): a coluna da razão, o caso 10, as duas edições contra o medido.
- `arquivos/261222_versao_anterior.py` (`.txt`): o projeto com o material do usuário aberto e regravado pela versão `c99ff5f`.
- `arquivos/261222_leituras_roteiro_verificacao.py` (`.txt`): os valores do roteiro, lidos da janela principal real.
- As iscas: `arquivos/vigia/isca1` e `isca2` (BUGS.md §38).

## Os números

```
$ python scripts/roda_suite.py completo --saida arquivos/vigia/verificacao_final
SUITE: PASS passed=929 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 79 vigiados · 0 mudados · 0 novos · 0 retirados · referência 684 linhas de número
$ python scripts/censo_debitos.py
abertos = 2 (A:0 B:0 C:0 D:0 E:0 F:2) | fechados = 26 | sem data de medição = 0
```

No Windows esperam-se 927 passed + 2 skipped, depois de registrar a referência do win32.

## O que ficou

- Abertos, 2: `CHOKE-GEOMETRIA` e `NORMA-APENDICE-C`, os dois da fase CFD, que só começa quando o dono a iniciar.
- A W5: as 5 leituras da D-2026-12-22-1, na Parte F do roteiro
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_verificacao.md`.
