# Erosion Rate

Sand particle erosion in piping components — straight pipe, welded joint, bend, blinded tee, reducer, intrusive
erosion probe, flexible pipe carcass and choke gallery — following the recommended practice **DNV-RP-O501**
(*Managing sand production and erosion*, August 2015 edition, amended September 2021). Desktop program in Python
(PyQt6) with the interface in **English, Portuguese and Spanish** (View → Language).

- Every equation in `core/dnv/` names its section and equation number of the recommended practice.
- Every number on screen is shown at full floating-point precision (no display rounding).
- Results: thickness loss per mass of sand [mm/ton], annual thickness loss [mm/year] (with a sand rate) and
  total thickness loss [mm] (with a total sand mass), plus every intermediate value with its equation.
- Out-of-range inputs (the application limits of the recommended practice) give a warning, never silence.
- Validated against the calculation example and the validation cases of the recommended practice (Appendix E);
  the measured agreement, including the known deviations, is in `BUGS.md` §2.4 and `docs/MAPA_DEBITOS.md`.

> **The recommended practice itself is not distributed here.** DNV-RP-O501 is a licensed document; obtain it
> from DNV. This repository contains only the implementation, the section/equation references and numeric
> test inputs.

## Run

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt -r requirements-dev.txt
.venv/Scripts/python.exe -m gui.main
```

(on Linux and macOS use `.venv/bin/python` instead of `.venv/Scripts/python.exe`)

Then **Tools → Erosion calculation…**: choose the component, the fluid (superficial velocities, mass rates or
the black-oil model), the sand and press **Calculate**.

## Tests

```bash
.venv/Scripts/python.exe scripts/roda_suite.py completo --saida arquivos/vigia/manual
```

All test runs go through the watcher `scripts/roda_suite.py`. The model version is guarded by
`scripts/catraca.py` (any change of a reference number requires a new `MODEL_VERSION`).

## Português

Calcula a taxa de erosão por areia em componentes de tubulação segundo a DNV-RP-O501, com a tela em português,
inglês e espanhol (View → Language). A norma não é distribuída aqui (documento licenciado da DNV). A memória do
projeto (decisões, débitos, sessões) está em `CLAUDE.md` e `docs/`.

## Español

Calcula la tasa de erosión por arena en componentes de tubería según la DNV-RP-O501, con la interfaz en español,
inglés y portugués (View → Language). La norma no se distribuye aquí (documento con licencia de DNV).

## Tree

```
<root>/
├── CLAUDE.md                 current state and conventions (start here)
├── remember.md               the top rules (every session reads it whole)
├── BUGS.md                   raw findings, one section per session
├── CHANGELOG.md              one line per front that went in
├── core/                     the domain — no interface imports
│   ├── dnv/                  DNV-RP-O501: one subject per module (see docs/ARQUITETURA.md)
│   ├── projeto.py            the project file (JSON round trip without losing a field)
│   └── versao_modelo.py      MODEL_VERSION (the ratchet)
├── idiomas/                  the screen texts: pt.py, en.py, es.py (one key, three languages)
├── gui/
│   ├── main.py               the main window (python -m gui.main)
│   ├── dialogs/              the dialogs (erosao.py: the erosion calculation)
│   └── widgets/              shared pieces: accessible_window.py, mensagens.py, campos_erosao.py, formatacao.py
├── scripts/                  the watcher, push gate, ratchet, debt census, fixture archive, integrity scan
├── tests/
│   ├── harness_janelas.py    the on-screen harness (one child process per screen)
│   ├── unit/                 the tests
│   └── baselines/            fixture/ (the case archive) and gates/ (the ratchet reference)
├── docs/                     architecture, decisions, debts, sessions, handoffs, prompts, manual
└── arquivos/                 ⛔ not in git: sources, measurements and outputs
```

## License

No license file has been chosen yet; until the owner adds one, all rights are reserved by the author.
