# Sessão — 2026-12-17 · a 1.ª frente: os modelos da DNV-RP-O501, as três línguas e a janela de erosão

`[MODELO] Claude Opus 5.5` — um modelo só na sessão inteira.

## O pedido (a palavra do dono, D-2026-12-17-1)

«Criar este software em Portugues, inlges e espanhol. […] Software completamente modular, priorizar quantidade de
módulo para não ter poucos módulos com códigos muito grandes. […] Vamos usar a DNV que será a base para as
equações. ok?» — com as condições passadas junto: cada equação cita a secção da norma, nada de simplificação,
validação contra os exemplos da própria norma, toda suposição sinalizada.

## Os números (cada um com o comando e a saída — `exit 0` não é evidência)

As saídas inteiras ficam em `arquivos/frente1/` e `arquivos/vigia/` (fora do git).

```
$ python scripts/varredura.py --repositorio
VARREDURA: LIMPA arquivos=100 achados=0 nomes_proibidos=0 (lista ausente) controle_positivo=OK
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 35 vigiados · 0 mudados · 0 novos · 0 retirados · referência 684 linhas de número (tests/baselines/gates/catraca_referencia.txt)
$ python scripts/censo_debitos.py
abertos = 12 (A:0 B:0 C:1 D:0 E:4 F:7) | fechados = 0 | sem data de medição = 0
$ python scripts/roda_suite.py coleta --saida arquivos/vigia/coleta_frente1b
COLETA: 111 nós → arquivos/vigia/coleta_frente1b/coleta.txt
$ python scripts/roda_suite.py completo --saida arquivos/vigia/frente1_final
SUITE: PASS passed=111 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=1.5s
```

O censo fecha contra o anterior (fundação: 0): 0 + 12 nascidos − 0 fechados = 12. A coleta foi de 18 nós (fundação)
para 111 (93 novos, 0 retirados).

## O que entrou

- `core/dnv/` — 32 módulos, um assunto por módulo (a árvore em `docs/ARQUITETURA.md`, «O domínio da erosão»).
- `idiomas/` — 241 chaves em pt, en e es.
- `gui/dialogs/erosao.py` (Tools → Erosion calculation…), `gui/widgets/campos_erosao.py`, `gui/widgets/formatacao.py`;
  `gui/main.py` com View → Language; `gui/widgets/mensagens.py` traduzível; o arnês mede as duas janelas.
- O acervo `tests/baselines/fixture/casos_dnv.json`; a referência da catraca; MODEL_VERSION 2.
- As réguas: `test_dnv_equacoes.py`, `test_dnv_componentes.py` (as equações refeitas à mão), `test_dnv_validacao.py`
  (o oráculo), `test_idiomas.py`, `test_janela_erosao.py` (pela tela); `test_camadas.py` passa a varrer `idiomas/`.
- Os achados, o oráculo medido e as iscas: `BUGS.md` §2. As decisões: D-2026-12-17-2, -3 e -4.

## As notas de W5

1. O dono não estava presente: as 11 leituras de ambiguidade da norma (D-2026-12-17-2) seguem o caminho
   conservador declarado e ficam como débito `LEITURAS-NORMA-DONO` até a confirmação.
2. E-1: a tabela da norma dá ρ_t = 7800 com a descrição «SS-316» (o SS-316 da Tabela 3-2 tem 8000); usou-se o alvo
   de 7800 kg/m³ (os quatro aços têm o mesmo K e n). Com 8000 o resultado seria 0.2504, que não arredonda a 0.26.
3. E-3: a tabela dá V = 40–50 m/s e um só resultado; calculou-se em 40 m/s (a ponta menor, a de menor erosão).
4. E-4: a tabela dá ρ_m e μ_m prontos; as duas fases recebem o mesmo valor para o executor reproduzi-los ao bit.
5. A lista de nomes proibidos (`arquivos/NOMES_PROIBIDOS.txt`) não existe ainda: a varredura roda sem ela. Os nomes
   comerciais do Apêndice E (a areia de ensaio, a liga de níquel) não entraram no código nem na tela.
6. As caixas numéricas têm casas decimais fixas (débito `GUI-CASAS-DECIMAIS`); a régua prova que os casos do acervo
   voltam da tela ao bit.
7. O ambiente: o contêiner Linux da fundação, *offscreen*; `QT_QPA_PLATFORM` NÃO exportado (a lição da fundação).

## Os commits (LOCAIS — o push é do dono, depois do RESULTADO do roteiro)

1. `feat(core): add the DNV-RP-O501 erosion models` — `core/dnv/`, a versão 2, o acervo, a referência da catraca e
   as réguas do domínio.
2. `feat(gui): add the erosion dialog and the pt/en/es screen texts` — `idiomas/`, a janela, a língua na janela
   principal, o arnês e as réguas de tela e de idiomas.
3. `docs: record the first front` — as decisões, os débitos, `BUGS.md` §2, a arquitetura, o manual, o README, o
   CLAUDE.md, o CHANGELOG, esta sessão, o handoff e o roteiro.

`[CHECKPOINT E1 OK] SUITE 111/111 · catraca v2 OK · acervo 1/1 · censo 12 abertos · 22:20 UTC · fundação + frente 1`

O hash da árvore no início (R4): `00d3b09608b9041d6b2d98e3523dcba53e1d0bc4` (o commit da fundação); o do fim fica
no `git log` (um commit não carrega o próprio hash).
