# Erosion Rate

Calcula a taxa de erosão por partículas de areia em componentes de tubulação (tubo reto, solda, curva, tê cego, redução, sonda intrusiva, carcaça de duto flexível e galeria de choke) segundo a DNV-RP-O501, em português, inglês e espanhol.

## Rodar

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt -r requirements-dev.txt
.venv/Scripts/python.exe -m gui.main
```

## A árvore

```
<raiz>/
├── CLAUDE.md                 o estado vigente e as convenções (comece por aqui)
├── remember.md               as armadilhas e as regras do topo (toda sessão lê inteiro)
├── BUGS.md                   o inventário bruto dos achados, uma secção por sessão
├── CHANGELOG.md              uma linha por frente que entrou
├── core/                     o domínio — sem nenhum import de interface
│   ├── projeto.py            o arquivo do projeto (JSON, ida e volta sem perder campo)
│   └── versao_modelo.py      MODEL_VERSION (a catraca)
├── gui/
│   ├── main.py               a janela principal (python -m gui.main)
│   ├── dialogs/              as janelas (exemplo.py é o modelo)
│   └── widgets/              as peças partilhadas: accessible_window.py, mensagens.py
├── scripts/
│   ├── roda_suite.py         o vigia — toda corrida de suíte passa por ele
│   ├── push_gate.ps1         o único caminho de push (o dono)
│   ├── catraca.py            a versão do modelo: PROVA, VERSÃO ou REFERÊNCIA
│   ├── catraca_referencia.py o caso canônico da catraca
│   ├── censo_debitos.py      o placar dos débitos
│   ├── r3_alcance.py         as réguas que um commit pode mover
│   ├── check_fixture_archive.py  o acervo de um arquivo
│   ├── pre_gate.py           as réguas numéricas de portão contra as bases versionadas
│   ├── varredura.py          a integridade do texto: BOM, CR, invisíveis, instruções embutidas, nomes proibidos
│   └── gates/                os gate_*.py
├── tests/
│   ├── conftest.py
│   ├── harness_janelas.py    o arnês das réguas pela tela (processo filho por tela)
│   ├── unit/                 as réguas
│   └── baselines/            fixture/ (o acervo) e gates/ (as bases e a catraca)
├── docs/
│   ├── ARQUITETURA.md        as camadas, a janela principal, as regras das janelas, os portões
│   ├── DECISOES.md           as decisões, na letra do dono
│   ├── MAPA_DEBITOS.md       os débitos abertos (classe, data) · MAPA_DEBITOS_FECHADOS.md
│   ├── PROTOCOLO_PROMPT.md   o modelo do prompt de sessão (W8)
│   ├── PROTOCOLO_ROTEIRO_VALIDACAO_UI.md
│   ├── sessions/             os fechamentos, os selos, os roteiros e os RESULTADOS
│   ├── handoffs/             o ponteiro de retomada
│   ├── prompts/              o texto de cada prompt executado
│   └── manual/               o manual do usuário
└── arquivos/                 ⛔ fora do git: os oráculos, as fontes, as medições, as saídas
```
