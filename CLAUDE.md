# Erosion Rate — o estado vigente e as convenções

> Este arquivo diz **como o projeto está HOJE**. Ele não é fonte de número nem de narrativa.
> Onde mora a verdade: **CLAUDE.md** = estado e convenções · **remember.md** = as armadilhas e as regras do topo ·
> **docs/DECISOES.md** = as decisões (não se re-litiga) · **BUGS.md** = o inventário bruto dos achados ·
> **docs/MAPA_DEBITOS.md** = os débitos abertos, com classe e data · **docs/sessions/** = os números e a narrativa
> de cada sessão · **docs/handoffs/** = o ponteiro de retomada (o mais recente) · **docs/prompts/** = o texto de
> cada prompt executado. **Em conflito, o git e o código vencem este texto.**

## O que é

Calcula a taxa de erosão por partículas de areia em componentes de tubulação (tubo reto, solda, curva, tê cego, redução, sonda intrusiva, carcaça de duto flexível e galeria de choke) segundo a DNV-RP-O501, em português, inglês e espanhol.

O oráculo do domínio — o topo da hierarquia (o dado medido > a referência externa > a literatura):
os casos de validação medidos da DNV-RP-O501 Apêndice E (ensaios de erosão em escala real e reduzida) e o exemplo de cálculo da seção 4.7 da norma

## Como rodar (por extenso)

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt -r requirements-dev.txt
.venv/Scripts/python.exe -m gui.main
.venv/Scripts/python.exe scripts/roda_suite.py completo --saida arquivos/vigia/manual
.venv/Scripts/python.exe scripts/catraca.py verificar
.venv/Scripts/python.exe scripts/varredura.py --repositorio
```

(no Linux e no macOS, `.venv/bin/python` no lugar de `.venv/Scripts/python.exe`)

## A árvore

`docs/ARQUITETURA.md` — as camadas, onde cada peça entra e as regras das janelas.

## As convenções

- Commits **locais**; o push é do dono, pelo `scripts/push_gate.ps1`, **depois** do RESULTADO do roteiro de UI.
- Conventional Commits em inglês; uma correção de física por commit; `git add` arquivo a arquivo (⛔ `-A`, `-f`);
  `git --no-pager`; ⛔ `Co-Authored-By` nos commits.
- ⛔ revisores automáticos e buscadores de documentação que enviam o fonte ou as consultas para a nuvem.
- ⛔ nome de produto comercial no código, na tela e no GitHub — cita-se a literatura original (a lista que a
  varredura acusa mora fora do git, em `arquivos/NOMES_PROIBIDOS.txt`).
- UTF-8 sem BOM, LF (o `.gitattributes` garante); `.ps1` só com ASCII.
- Toda corrida de suíte pelo vigia (`scripts/roda_suite.py`); a catraca antes de cada commit de código.
- `arquivos/` é ignorado pelo git: os oráculos, os pacotes de referência, as medições `arquivos/AAMMDD_*.py` e as saídas.

## A versão do modelo

`MODEL_VERSION` = **1** (`core/versao_modelo.py`; a catraca em `tests/baselines/gates/catraca.json`).

## Última sessão

2026-12-17 — a fundação: a árvore, os documentos de memória, os portões, a janela principal e as réguas
(`docs/handoffs/HANDOFF_2026-12-17.md`).
