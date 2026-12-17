# O protocolo do prompt de sessão (W8) — o modelo e o porquê de cada parte

> Quem escreve o prompt (o dono, ou o chat que o ajuda) decide TUDO o que é previsível ANTES; quem executa (o
> Claude Code) não devolve pergunta nem corta item. O prompt é gravado em `docs/prompts/` como o 1.º gesto da
> sessão — o que foi pedido fica no repositório, ao lado do que foi feito.

## As regras de quem ESCREVE o prompt

1. **Começar mandando ler o `remember.md` inteiro** e aplicar as regras do topo durante toda a sessão.
2. **O GATE 0 confirmado pelo git** — nunca afirmar hash, sincronia ou «está pushado» sem rodar o git; o GATE 0
   **mede e reporta, sem valor esperado**.
3. **ETAPAs numeradas**, o **NÃO FAZER** explícito, **portões falsificáveis** e a **estrutura do relatório** obrigatória.
4. **A prestação de contas**: no relatório, quais regras do `remember.md` incidiram e como foram respeitadas (ou
   violadas, e por quê).
5. **Todo gate numérico imprime o valor** (ex.: `max |Δ|`) **e o caminho da base** — `exit code 0` não é evidência.
6. **A TABELA DE INVENTÁRIO DE ESCOPO** no topo, percorrida item a item no relatório: FEITO (com a nota W5, se houve).
   Corte só na fronteira de item, nunca dentro — e no W8, nenhum.
7. **Conserto que muda número na tela confere-se pelo caminho da tela.**
8. **A palavra do dono NA LETRA** em toda decisão que o prompt registra (a citação exata, nunca a paráfrase).
9. **Passo #0 de toda frente: a premissa contra o oráculo** — a medição vem antes do conserto.
10. **Ao receber o relatório**: ler o arquivo INTEIRO (grep é índice), fazer a varredura de integridade
    (`python scripts/varredura.py <arquivo>`: texto oculto, caracteres invisíveis, instruções embutidas) e ler o
    RESULTADO do dono ANTES de aceitar o fechamento — em conflito, o RESULTADO vence (é o que a tela mostrou).

## O esqueleto (copiar e preencher)

```markdown
# <PROJETO> — <AAAA-MM-DD> · SESSÃO <id> — <o título: as frentes>

## ⛔⛔ W8 — PROMPT ENVIADO = PROMPT 100 % FEITO. Nada se corta. Nada volta como pergunta. Toda decisão previsível
está tomada aqui; o imprevisível segue o caminho conservador declarado (W5) e o item conta FEITO, com a nota.
Commits LOCAIS. ⛔ SEM PUSH nesta sessão.

## ⛔ A PRIMEIRA LEITURA é o `remember.md` INTEIRO — antes de qualquer escrita; as regras do topo valem a sessão inteira.

> ⭐ Por que esta sessão existe: <o achado, com os números e a fonte; a palavra do dono na letra; por que as
> frentes juntas não se misturam — qual move número e qual não>.

## ⭐ INVENTÁRIO DE ESCOPO — transcrever no início, percorrer ITEM A ITEM no relatório
| # | item | ⛔ camada/mundo | decisão | natureza | move número? | estimativa |
|---|---|---|---|---|---|---|
| **XX** | … | … | §3.2 | medição / conserto | não / SIM, nomeado antes | 2 h |
| **CS** | o caso de sempre, antes e depois — tudo ao bit, salvo o nomeado | todos | §3.x | medição | — | 45 min |
| **V** | a verificação final — pelo vigia | — | — | invariante | — | 1 h |
| **D** | a documentação, o manual e o roteiro | — | — | docs | — | 2 h |

## ⏱️ ORÇAMENTO — estimativa, NÃO teto (o relatório compara; a espera pelo vigia MEDIDA por script)

## 0. PRIMEIRO GESTO
1. `[MODELO] <nome exato>` e a hora de início.
2. Gravar o texto INTEGRAL deste prompt em `docs/prompts/PROMPT_<ID>_<TITULO>_<AAAA-MM-DD>.md` — pela ferramenta
   Write, UTF-8 sem BOM, LF; imprimir sha256, linhas e a linha de `python scripts/varredura.py <o arquivo>` (o
   controle positivo roda dentro dela).
3. O commit `docs:` de ABERTURA: este prompt, o selo, o RESULTADO anterior e a `D-<data>-1` (o §3 na letra).

## 1. PASSO ZERO — leitura obrigatória, INTEGRAL
`remember.md` · `docs/DECISOES.md` · `CHANGELOG.md` (passada rápida) · o `BUGS.md` das secções que o item toca ·
o fechamento e o handoff anteriores · as SPECs · o código que o item toca, INTEIRO · as fontes do disco (renderizadas).
⚠️ Leitura truncada ⇒ declarar e PARAR.

## 2. M1 a M5, por extenso

## 3. O QUE O DONO DECIDIU — registrar na `D-<data>-1`, no commit de abertura
### 3.1 — o RESULTADO anterior, o push e as palavras dele (na letra)
### 3.2 — <item XX> (decidido)
| # | a regra |
|---|---|
| **XX-1** | ⭐ PASSO #0 — reproduzir/medir HOJE (o script, o caminho da tela, a saída num arquivo) |
| **XX-2** | o critério de identificação (o número, decidido antes de medir; «na fronteira» não identifica) |
| **XX-3** | os ramos: (a) a fonte publicada identifica ⇒ alinha; (b) <…> ⇒ declarado; (c) nada ⇒ W5: não muda, a tabela, o débito |
| **XX-4** | a régua (pela tela), a isca, as células que movem NOMEADAS ANTES |
### 3.x — ⛔ o que esta sessão NÃO faz · ⛔ o que continua com o dono

## 4. ⛔ A ESTRUTURA DE PASTAS — onde cada peça entra (tabela peça · onde · regra)

## 5. ⭐ A PREVISÃO SELADA — em arquivo, antes de qualquer medição, commitada na abertura, com o anexo de células
| # | pergunta (a aposta com a faixa e a credença) |

## 6. BLOCO DE INTEGRIDADE
### 6.1 — ZERO simplificação e ZERO teste perdido (a coleta fecha AO NÓ)
### 6.2 — R1 a R7, por extenso
### 6.3 — as armadilhas vigentes (o `remember.md` manda, se divergir)

## 7. GATE 0 — mede e reporta, sem valor esperado
(bash: date; git log; ls-remote; rev-parse HEAD; rev-list --left-right --count origin/main...main; status; a árvore;
os arquivos do item; o acervo; o censo; a catraca; o pré-portão; a coleta; as linhas de base «antes» num arquivo)

## 8. OS ITENS — por item: a decisão (§3.x); os passos ⏹; o ⛔ PORTÃO; e
`[CHECKPOINT E<XX> OK] <os números-chave; os commits; a régua; a isca; a hora; o acumulado>`

## 9. ITEM V — a verificação final, sobre o estado FINAL do código, pelo vigia
## 10. ITEM D — a documentação (BUGS §N + a linha do índice no mesmo gesto · D-<data>-2 · o MAPA + o censo DEPOIS
da última edição das decisões · as SPECs · o manual · o remember (as lições) · o CHANGELOG · o CLAUDE.md · o
ROTEIRO de UI (PowerShell, gerado dos passos das réguas) · o fechamento · o handoff)
## 11. PUSH — NÃO nesta sessão; o bloco por extenso para o dono, DEPOIS do RESULTADO
## 12. NÃO FAZER (numerado)
## 13. RELATÓRIO FINAL — a estrutura obrigatória (no chat E no fechamento)
0. a prestação de contas (as regras do topo, M1–M5, R1–R7, nenhum teste perdido, o selo pontuado, o hash da árvore)
1. GATE 0 · 2. o INVENTÁRIO percorrido · 3. o ORÇAMENTO · 4…n. cada item · V · D · as notas W5 (para revisão) ·
os commits e o bloco de push NÃO executado · as divergências · as sugestões de engenharia (opinião, separadas) · o por fazer
```

## O lado de quem LÊ o resultado

1. Ler os arquivos INTEIROS (o relatório do terminal, o fechamento, o handoff, o RESULTADO do roteiro).
2. A varredura de integridade de todo documento recebido (`python scripts/varredura.py <arquivos>`) e o laudo
   curto junto com a resposta.
3. O RESULTADO do dono antes de aceitar o fechamento; a imagem ou a palavra dele vence o relatório.
4. Conferir cada número citado contra a fonte (a conta refeita, não o eco).
5. Separar: o que foi IDENTIFICADO · o que entrou «como a referência», declarado · o que virou débito.
6. Recomendar a frente seguinte com o porquê — e deixar a decisão com o dono.
