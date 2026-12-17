# BUGS.md — o inventário bruto e a triagem

> Cada sessão abre UMA secção (§N), com um sub-§ por item do inventário dela: o que se mediu, como (o script e a
> saída em `arquivos/`), os números, a causa (arquivo:linha), o conserto (o commit), a régua e a isca. As tabelas
> completas moram AQUI; o fechamento da sessão e o handoff só apontam para elas (⛔ copiar tabela).
> A linha do índice entra no MESMO gesto da secção.

## O índice

| § | data | a sessão | o que achou e fechou |
|---|---|---|---|
| §1 | 2026-12-17 | a fundação | a árvore, os documentos de memória, os portões, a janela principal e as réguas — nenhum achado |
| §2 | 2026-12-17 | a 1.ª frente: os modelos da DNV-RP-O501, os idiomas e a janela de erosão | 2 defeitos achados pelas réguas novas e fechados antes do commit; o oráculo medido (desvios E-3, E-4, E-5 abertos como débitos E); o `Set-Location` sem aspas |

## §1 — a fundação (2026-12-17)

### §1.1 — o que nasceu
A árvore de `docs/ARQUITETURA.md`; a suíte inicial pelo vigia (a linha `SUITE:` no handoff); a catraca iniciada
(versão 1); o acervo vazio (0 de 0).

## §2 — a 1.ª frente: os modelos da DNV-RP-O501, os idiomas e a janela de erosão (2026-12-17)

### §2.1 — o que nasceu
`core/dnv/` (32 módulos: as secções 3, 4 e 5 e o Apêndice B.10 da norma, cada equação com o número dela no
docstring), `idiomas/` (pt, en, es — 241 chaves), a janela `gui/dialogs/erosao.py` (Tools → Erosion calculation…)
e 6 arquivos de réguas novos (111 nós no total). As leituras da norma: D-2026-12-17-2. O acervo e a versão 2 do
modelo: D-2026-12-17-3. As línguas: D-2026-12-17-4.

### §2.2 — `ErroEntrada` recusava o próprio parâmetro «chave» (fechado antes do commit)
- **O que se mediu**: `materiais.material("inexistente")` levantava `TypeError: ErroEntrada.__init__() got multiple
  values for argument 'chave'` em vez do erro traduzível — idem agente, componente e modo de fluido desconhecidos.
  Na tela, o erro viraria uma exceção não tratada em vez da mensagem.
- **Como**: `tests/unit/test_dnv_equacoes.py::test_tabelas_3_2_5_1_5_2` e
  `tests/unit/test_dnv_componentes.py::test_executor_cada_componente_e_cada_modo` (vigia `arquivos/vigia/frente1_testes/`).
- **A causa**: `core/dnv/avisos.py` — `def __init__(self, chave, **params)` e as chamadas
  `ErroEntrada("erro.material_desconhecido", chave=...)`.
- **O conserto**: a chave do texto ficou só posicional (`def __init__(self, chave, /, **params)`).
- **A régua e a isca**: as duas acima; a isca é a própria medição (o defeito existia e a régua caiu).

### §2.3 — a tela trocava a propriedade ausente de uma fase por um número (fechado antes do commit)
- **O que se mediu**: um caso de gás seco (ρ_l = μ_l = None, V_ls = 0 — E-1, E-2, E-3, E-5) voltava da janela com
  ρ_l = 800 e μ_l = 0.001. O resultado não mudava (a fase ausente não entra nas Eq. 4.9/4.10), mas o caso salvo no
  projeto deixava de ser o que o usuário deu.
- **Como**: `tests/unit/test_janela_erosao.py::test_tela_devolve_o_caso_ao_bit` (6 casos caíram).
- **A causa**: `gui/widgets/campos_erosao.py` — ρ_l, ρ_g, μ_l, μ_g sem a marca «informado».
- **O conserto**: as quatro propriedades de fase ficaram opcionais (a marca «informado»; desmarcada = None; faltando
  a de uma fase presente, o domínio recusa com a mensagem `erro.falta_propriedade`).

### §2.4 — o oráculo medido (scripts `arquivos/261217_validacao.py` e `arquivos/261217_validacao_e4.py`)
Saídas em `arquivos/261217_validacao.txt` e `arquivos/261217_validacao_e4.txt`; a régua é
`tests/unit/test_dnv_validacao.py`, com os casos do acervo `tests/baselines/fixture/casos_dnv.json`.

| caso | programa E_L,m [mm/ton] | a norma | razão | critério |
|---|---|---|---|---|
| secção 4.7 | 0.014395967310546785 | 0.014 | 1.028 | arredondado ✓ (E_L,y 0.0014395967310546786 → 0.0014 ✓) |
| E-1 | 0.25679428777544455 | 0.26 | 0.988 | arredondado ✓ |
| E-2 | 0.17061864971320195 | 0.17 | 1.004 | arredondado ✓ |
| E-3 (V = 40 m/s) | 1.9523684283550327 | 1.9 | 1.0275 | desvio +2.75 % (débito `E3-DESVIO`) |
| E-4 casos 1–4 | 0.2694 · 0.3992 · 0.4124 · 0.3863 | 0.3 · 0.4 · 0.4 · 0.4 | 0.898–1.031 | arredondado ✓ |
| E-4 casos 5–12 | 3.366 · 3.341 · 3.059 · 3.767 · 4.114 · 6.143 · 8.520 · 9.000 | 3.6 · 3.6 · 3.3 · 4.0 · 4.4 · 6.0 · 9.1 · 9.7 | 0.927–1.024 | desvio (débito `E4-DESVIO`) |
| E-5, F(α) a 45° | 0.14754133273083814 | 0.16 | 0.922 | desvio −7.79 % (débito `E5-DESVIO`) |
| E-5, F = 1 | 0.15328979125795394 | 0.16 | 0.958 | desvio −4.19 % (débito `E5-DESVIO`) |

Observações (sem calibrar nada): entre os casos 5 e 10 da E-4 a norma dá 6.0/3.6 = 1.67, mas (45.5/36.1)^2.6 =
1.83 com G = 1 nos dois — os valores impressos não seguem uma única entrada comum, logo a causa do desvio não é
determinável pelo Apêndice E. Na E-3, ρ_t = 8000 daria 1.9036 (→ 1.9); na E-5, ρ_t = 7800 com F = 1 daria 0.1572
(→ 0.16): as tabelas trazem 7800 e 8000 trocados em relação a esses arredondamentos. Registrado, não aplicado.

### §2.5 — as iscas (R2), uma de cada vez, desfeitas por cópia e conferidas pelo sha256

| isca | o defeito devolvido | a régua que caiu | vigia |
|---|---|---|---|
| 1 | `C1_CURVA = 2.4` em `core/dnv/componentes/curva.py` | `test_curva` (4), `test_flexivel_4_11`, `test_casos_da_norma[E-1, E-2]`, `test_tabela_e4` (casos 5–9, 11, 12) — 14 nós | `arquivos/vigia/isca1_c1/` |
| 2 | chave `ui.ero.calcular` renomeada em `idiomas/es.py` | `test_mesmas_chaves_e_mesmos_campos` | `arquivos/vigia/isca2_idiomas/` |
| 3 | a tabela da janela em `f"{valor:.6g}"` em vez de `repr` | `test_calcular_pela_tela` | `arquivos/vigia/isca3_tela/` |
| 4 | a janela usa a chave inexistente `ui.ero.calcular_y` | `test_toda_chave_usada_tem_texto` | `arquivos/vigia/isca4_chave/` |
| 5 | 3 casas decimais no diâmetro (em vez de 5) | `test_tela_devolve_o_caso_ao_bit[E-1, E-5_F_alfa, E-5_F_1]` | `arquivos/vigia/isca5_casas/` |

Nota da isca 1: o exemplo da secção 4.7 NÃO caiu com C1 = 2.4 (0.01382 ainda arredonda para 0.014) — o oráculo de
dois algarismos é grosso; quem segura o modelo ao bit são as réguas refeitas à mão e a catraca.

### §2.6 — `Set-Location` sem aspas na pasta com espaço
O roteiro e o handoff da fundação trazem `Set-Location E:\Erosion Rate`; no PowerShell o «Rate» vira um 2.º
argumento e o comando falha. Corrigido no modelo `docs/PROTOCOLO_ROTEIRO_VALIDACAO_UI.md` e nos documentos desta
frente (`Set-Location 'E:\Erosion Rate'`); os da fundação ficam como estão (histórico), com a nota W5 deles.
