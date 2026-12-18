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
| §3 | 2026-12-17 | o roteiro da 1.ª frente no PC do dono | as seções 1–5 da tela OK; a catraca em DERIVA de último bit no Windows (o `sin` da plataforma) → uma referência por sistema (D-2026-12-17-5); a régua do registro por sistema, que só passava no Linux |
| §4 | 2026-12-17 | as 11 leituras medidas e os desvios do Apêndice E | nenhuma leitura toca o oráculo; E-4 segue um fator comum 1.0722–1.0740 (menos o caso 10, que bate com U = 44.0); E-5 bate com F = 1 e ρ_t 7800; E-3 com V ≤ 39.5 ou ρ_t 8000 — nenhum conserto de código |
| §5 | 2026-12-18 | a persistência, o tamanho da janela de erosão e o nome da norma fora da tela | 7 faltas da persistência fechadas (gravação atômica, leitura estrita, pergunta antes de descartar, ícones…); o tradutor que recusava o parâmetro «chave»; a janela de erosão no tamanho do print; «DNV» fora da tela |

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

## §3 — o roteiro da 1.ª frente no PC do dono (2026-12-17)

### §3.1 — o RESULTADO
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-17_frente1_RESULTADO.md` (o arquivo do dono): seções 1 a 5 OK na tela
(o exemplo da secção 4.7 com 0.014395967310546785 mm/ton, o caso 1 da E-4 com o aviso, as três línguas, a janela
em tela pequena, o projeto salvo e reaberto); a preparação NOK: o vigia `passed=110 failed=1` e a catraca em DERIVA.
Antes, o `.venv` não existia no `E:\Erosion Rate` (o pacote não leva o ambiente): criado pelo dono com `py -m venv`.

### §3.2 — a catraca em DERIVA no Windows: o `sin` da plataforma erra 1 ulp
- **O que se mediu** (no PC do dono, Windows, Python 3.14.3): 8 números da referência diferem no último bit, todos
  dos casos de sonda a 45° (E-5 e o canônico «sonda»): A_t 0.010623866110553668 → …666, F(α) 0.9624994040376611 →
  …609, e os E_L,m, E_L,y e E da E-5 com F = 1. Nenhum vigiado mudou.
- **Como**: `arquivos/261217_ulp_sin_windows.py` (sha256 `dde0f7fc…43f9`), saída
  `arquivos/261217_ulp_sin_windows.txt`: o seno exato do double radians(45) por série em Decimal (60 dígitos) é
  0.70710678118654750275…, cujo arredondamento correto é 0.7071067811865475 (o do Linux); o A_t com o vizinho de cima
  (0.7071067811865476) dá exatamente o 0.010623866110553666 do Windows.
- **A causa**: a biblioteca matemática do C do Windows (não o código, não o Python). As outras funções usadas
  (atan, exp, potência) deram os mesmos bits nos dois sistemas nos 684 números da referência.
- **O conserto** (D-2026-12-17-5): `scripts/catraca.py` com uma referência por sistema e o registro
  `--plataforma`, que compara com a canônica: o mesmo texto e números até 1·10^-12 relativo. Nos números do
  roteiro: 2386 números comparados, 8 diferentes, pior 3.0·10^-16 relativo (2 ulps).
- **A régua e a isca**: `tests/unit/test_catraca_plataforma.py` (os números do Windows; a mudança de modelo, de
  texto e de linha recusadas; o registro por sistema numa cópia do repositório, com `CATRACA_PLATAFORMA`). Isca 6:
  `LIMITE_RELATIVO_PLATAFORMA = 0.0` → caiu `test_o_ultimo_bit_do_windows_e_aceito` (`arquivos/vigia/isca6_limite/`),
  desfeita por cópia (sha256 `c80b1828…a187` conferido).
- **O que o dono faz no Windows**: `python scripts/catraca.py registrar --plataforma` uma vez, e o commit local da
  referência do Windows (o handoff traz o bloco).

### §3.3 — a régua do registro por sistema só passava no Linux
- **O que se mediu** (no PC do dono, depois do registro do Windows, commit local `b727290`): o vigia
  `passed=113 failed=1`; caiu `test_registro_por_sistema_numa_copia` com `CATRACA: DERIVA` no rótulo «linux».
- **A causa**: `tests/unit/test_catraca_plataforma.py` (o commit `08e2edb`) usava a referência do Linux do
  repositório como a do rótulo «linux», mas `CATRACA_PLATAFORMA` só troca o RÓTULO: os números são os da máquina
  que roda a régua. No Windows eles diferem da referência do Linux no último bit (§3.2) ⇒ DERIVA. No Linux a régua
  passava; o defeito é da régua, não da catraca.
- **Como se reproduziu no Linux**: um `sitecustomize.py` de rascunho que imita o `sin` do Windows
  (sin(0.7853981633974483) = 0.7071067811865476) deu ao `verificar` exatamente a saída do dono (2386 comparados,
  8 diferentes, 3.018·10^-16, 2 ulps) e à régua antiga a mesma queda.
- **O conserto**: a régua começa a cópia do zero (`iniciar`), com os rótulos `sistema_a` e `sistema_b`, sem herdar
  as referências registradas; a diferença de último bit é simulada a partir do número LOCAL (`math.nextafter`,
  2 ulps nas 8 linhas do Windows) e a régua cobre também a saída DIVERGENTE (um número a 10^-6 relativo: o
  `verificar` diz DIVERGENTE e o registro é recusado). Com o `sin` do Windows imitado e o win32 registrado (o estado
  do dono): `SUITE: PASS passed=114 failed=0`.
- **A isca 7**: a recusa do registro DIVERGENTE desligada em `registrar` (`and False`) → caiu
  `test_registro_por_sistema_numa_copia` (`arquivos/vigia/catraca_regua_isca7/`), desfeita por cópia (sha256
  `c80b1828…a187` conferido).

## §4 — as 11 leituras medidas e os desvios do Apêndice E investigados (2026-12-17)

Nenhum código mudou: só medições, com scripts salvos. Apêndice E lido nas páginas renderizadas 73–78.

### §4.1 — o efeito das 11 leituras da D-2026-12-17-2
- **Como**: `arquivos/261217_leituras_efeito.py`, saída `arquivos/261217_leituras_efeito.txt` — o executor com a
  leitura adotada e com a alternativa (uma peça trocada por monkeypatch), nos casos do acervo.
- **O que se mediu**: NENHUMA leitura toca o que o oráculo compara. E-1 a E-4 são curvas isoladas (GF = 1) no modo
  velocidades, aço-carbono e quartzo; E-5 é a sonda em SS-316 (sem GF); todos comparam só E_L,m. A secção 4.7
  compara também E_L,y, que arredonda a 0.0014 nas duas leituras de C_unit (0.0014396 × 0.0014380).
- **As maiores**: L7 (fator da carcaça no lugar do GF do arranjo: −50 % no mesmo plano, −75 % fora do plano), L9
  (GF 3 no lugar de 4: −25 %), L3 (o ramo literal «b ≥ 40» nunca roda — b ∈ (−1.2, −0.2]: −18.4 % no tê com
  β = 88.3), L6 (R da galeria em metros direto na Eq. 4.28: +168.8 % — a leitura adotada é a coerente, não a
  conservadora). L5 não muda número (só a unidade escrita de R).
- **O que espera**: a palavra do dono, leitura a leitura (débito `LEITURAS-NORMA-DONO`).

### §4.2 — os desvios E-3, E-4 e E-5: o fator que a norma precisaria ter aplicado
- **Como**: `arquivos/261217_desvios_hipoteses.py`, saída `arquivos/261217_desvios_hipoteses.txt`. Para cada caso, o
  intervalo do fator impresso/programa que o arredondamento impresso admite. ⛔ calibrar: nada foi aplicado.
- **E-4**: os casos 2–9, 11 e 12 (G = 1) admitem UM fator comum, ∈ [1.0722, 1.0740] (centro 1.07311); com ele os
  casos 1–4 também arredondam ao impresso. O caso 10 sozinho cai fora (intervalo [0.9686, 0.9849]); com o fator
  comum, o 6.0 impresso corresponde a U = 43.88 m/s — o V_gs da linha é 44.0 (U = 44.0 dá 6.04 → 6.0), o V_m é 45.5.
  Isto CORRIGE a observação de §2.4 («os impressos não seguem uma entrada comum»): seguem, menos o caso 10.
- **A causa do fator 1.073 na E-4 não é determinável pelo documento**: com G = 1 só entram K, F(α)·sin α, U^2.6, D²,
  ρ_t, C1 e GF. A tabela E-4 não dá ρ_t, K, n nem GF. Testado e descartado: D nominal 25.4 mm (×1.0885), o termo
  exp(−20α) com α em graus (×1.0022), α por arco-seno (×1.068 em R = 5, mas ×1.165 em R = 1.5, o que quebraria
  E-2 e a secção 4.7), R = 4.5 (×1.0684), os outros aços da Tabela 3-2 (duplex ×0.994, SS-316 ×0.975, liga de
  níquel ×0.924). Igualaria: R efetivo 4.468, D 25.58 mm, ρ_t 7269 ou K 2.146E-09 — nenhum com base no texto.
- **E-5**: das quatro combinações (F(α) ou F = 1; ρ_t 7800 ou 8000), só F = 1 com ρ_t = 7800 arredonda ao 0.16
  impresso (0.1572) — o ρ_t que a E-1 (o mesmo ensaio) traz; com o ρ_t 8000 da própria E-5 dá 0.1533 (F = 1) ou
  0.1475 (F(α)), e F(α) com 7800 dá 0.1513. A tabela vem titulada «RP-Bend model» e traz GF = 1,
  que a sonda não usa: parece copiada da E-1.
- **E-3**: o 1.9 impresso sai com V ≤ 39.5 m/s (39.5 → 1.8895), abaixo da faixa 40–50 da tabela; ou com ρ_t = 8000
  (1.9036, §2.4) no lugar do 7800 impresso.
- **Conclusão**: o programa reproduz a secção 4.7, a E-1 e a E-2 no arredondamento, e as equações da curva estão
  refeitas à mão nas réguas a 1e-12; os desvios vêm de entradas que o Apêndice E não imprime ou imprime trocadas.
  Atenção ao sentido: na E-4 (casos 2–12 menos o 10) e na E-5 o programa dá MENOS que a conta impressa da norma
  (−6.7 % a −6.9 % na E-4, o inverso do fator 1.0722–1.0740).

## §5 — a persistência, o tamanho da janela de erosão e o nome da norma fora da tela (2026-12-18)

### §5.1 — o que havia e o que faltava (medido no código de `d297d30`)
- Havia: File → New, Open, Save, Save As e Exit com atalhos; a barra com New, Open e Save só em texto; o JSON com
  ida e volta sem perder campo e o formato recusado.
- Faltava: (1) a gravação escrevia direto no destino (`Path.write_text`): uma falha no meio deixava o arquivo pela
  metade; (2) um erro ao gravar (pasta sem permissão, disco cheio) subia sem tratamento; (3) nenhum aviso de
  alteração não salva: New, Open e fechar perdiam o caso em silêncio; (4) a leitura aceitava NaN/Infinity (não são
  JSON), chave repetida (o `json` guarda só a última, em silêncio), raiz que não é objeto (`AttributeError` fora
  do `except`) e `"formato": true` (True == 1 no Python); (5) o Save As estático não punha a extensão no Linux nem
  perguntava de sobrescrever o nome com a extensão; (6) nenhum ícone, nem nas ações nem no programa; (7) a mensagem
  de erro do arquivo era texto inglês do `ValueError`, fora de `idiomas/`.
- O conserto: `core/projeto.py` (gravação atômica: temporário na mesma pasta, fsync, `os.replace`; as permissões e
  o link simbólico preservados no POSIX; JSON estrito; `ErroProjeto` com chave traduzível); `gui/main.py` (o * no
  título, `pode_descartar` em New, Open e `closeEvent`, `_gravar` com a mensagem de erro, o Save As por
  `QFileDialog` com sufixo padrão, a última pasta, o caminho na linha de comando, o ícone do programa e o
  AppUserModelID no Windows); `gui/widgets/icones.py` (novo). As réguas: `tests/unit/test_projeto.py` e
  `tests/unit/test_persistencia.py` (novo).
- Visto e deixado para a frente dos gráficos (ela já o conserta no ramo dela): ao abrir outro projeto, a aba
  Results ainda mostra o resultado do projeto anterior (`abrir_arquivo` não limpa `ultimo_resultado`).

### §5.2 — o tradutor não aceitava um parâmetro de texto chamado «chave» (achado pela régua nova)
- **O que se mediu**: `test_leitura_estrita[...chave_repetida]` e dois nós de `test_persistencia.py` caíram com
  `TypeError: traduzir() got multiple values for argument 'chave'` (`arquivos/vigia/261218_persist_1/`).
- **A causa**: `idiomas/__init__.py` — `traduzir(chave, lingua, **params)` e `Tradutor.__call__(chave, **params)`
  aceitavam `chave` por nome; um texto com o campo `{chave}` (o «erro.componente_desconhecido», o
  «erro.material_desconhecido», o novo «erro.projeto.chave_repetida») não se traduzia. É o mesmo defeito do §2.2,
  que só se consertou no `ErroEntrada`; nunca apareceu na tela porque os comboboxes não produzem chave desconhecida.
- **O conserto**: `chave` e `lingua` só posicionais (o «/»).
- **A isca 8**: o «/» tirado do `Tradutor.__call__` → caíram `test_abrir_caso_ilegivel_avisa_e_preserva` e
  `test_abrir_arquivo_ilegivel_mantem_o_projeto` (`arquivos/vigia/261218_isca8/`), desfeita por cópia (sha256
  `5836df86…465d` conferido).

### §5.3 — as outras iscas (R2), uma de cada vez, desfeitas por cópia e conferidas pelo sha256
- **Isca 9**: `destino.write_bytes(conteudo)` antes do temporário em `salvar` (a gravação não atômica) → caiu
  `test_gravacao_atomica_falha_no_meio_preserva_o_anterior` (`arquivos/vigia/261218_isca9/`); `core/projeto.py`
  sha256 `27385155…b112` conferido.
- **Isca 10 e 11** (na mesma corrida, em arquivos diferentes): a fração inicial desligada (`if False and …` em
  `JanelaAcessivel._nascer`) e a pergunta desligada (`if True or not self.alterado()` em `pode_descartar`) →
  caíram `test_janela_de_erosao_nasce_no_tamanho_do_print` e os 5 nós da pergunta
  (`arquivos/vigia/261218_isca10_11/`); `accessible_window.py` `1b8cf231…398b` e `main.py` `3e7cb60f…6be8`
  conferidos.

### §5.4 — a janela de erosão e o nome da norma
- O tamanho: o print do dono medido nas bordas (1459 × 1091 px por fora, área útil 2560 × 1392 a 100 %) →
  `FRACAO_INICIAL = (0.57, 0.784)` em `gui/dialogs/erosao.py`, pela regra C′ (D-2026-12-18-1). Na tela das
  réguas (1920 × 1040) a janela nasce com 1094 × 815 por fora.
- O nome: «DNV-RP-O501» saiu de `ui.ero.titulo`, `ui.sobre.texto` e `ui.ero.nota_precisao` nas três línguas
  (D-2026-12-18-2); a régua `test_nenhum_texto_de_tela_com_o_nome_da_norma` varre todos os textos.
- A catraca: `core/projeto.py` é vigiado; a referência saiu idêntica → PROVA registrada no Linux. O win32 ficou
  PENDENTE, como manda a D-2026-12-17-5; com o `sin` do Windows imitado aqui, o `verificar` diz «difere da
  canônica só no último bit» (8 números, 2 ulps): o registro no PC do dono será aceito.
