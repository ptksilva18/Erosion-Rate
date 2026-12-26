# Erosion Rate

Sand particle erosion in piping components — straight pipe, welded joint, bend, blinded tee, reducer, intrusive
erosion probe, flexible pipe carcass and choke gallery — following the recommended practice **DNV-RP-O501**
(*Managing sand production and erosion*, August 2015 edition, amended September 2021). Desktop program in Python
(PyQt6) with the interface in **English, Portuguese and Spanish** (View → Language).

- Every equation in `core/dnv/` names its section and equation number of the recommended practice.
- Every calculation keeps full floating-point precision; the screen shows the decimal places chosen in View →
  Decimal places (3 by default, or all digits), and the exact value is in each number's tooltip and in Copy.
- Results: thickness loss per mass of sand [mm/ton], annual thickness loss [mm/year] (with a sand rate) and
  total thickness loss [mm] (with a total sand mass), plus every intermediate value with its equation.
- Besides the erosion of a component: a pipe route, a flexible riser and the minimum choke opening; the sand rate
  that explains the loss an erosion probe measured; the K and n of a material from its erosion test; the sand a line
  accepts per year (sand management, with the erosive service class); and the likely causes of a choke failure from
  the observed symptoms.
- A detailed calculation by computational fluid dynamics (CFD). First, the points of a route, a riser
  or a component where the erosion is highest, and the exact geometry cut around one of them, with the straight pipe before
  and after it. Then, a structured mesh of that geometry, calculated point by point, drawn on screen and generated on disk
  with an installed CFD solver (see below). Then, the steady flow in that mesh, simulated in the background with its progress
  on screen, checked against the friction of a long pipe and drawn on the mesh. A gas that expands can have a density that
  changes with the pressure and the temperature. Where that flow does not settle, it can go on in time, until its averages
  are known. Last, the sand: the program itself follows the particles in that flow, steady or changing, with
  one of three published rebound models, keeps every impact on the wall and takes the erosion of each from the impact equations of the
  recommended practice, with the statistical error of the peak, an automatic mesh study, a 3D map, the trajectories and a PDF or HTML
  report. No coefficient is tuned to the tests; the comparison with them is in the technical manual (Clause 26): over
  14 published tests the calculated peak goes from 0.20 to 2.08 times the measured one, with 7 within a factor of 2.
- Out-of-range inputs (the application limits of the recommended practice) give a warning, never silence. A typed
  number is kept exactly as typed; one the program cannot read is shown in red with the reason, never replaced.
- The target material comes from the library of the recommended practice or is the user's own: density, K, n and angle
  curve, with K and n typed or taken from a material test analysis of the project. The equations of the straight pipe and
  of the downstream side of a weld have no K (they are for steel and quartz sand): with another material or agent the
  number is the same, and a warning says so and, when it is known, to which side the number errs.
- Validated against the calculation example and the validation cases of the recommended practice (Appendix E);
  the measured agreement is in `BUGS.md` §2.4. What is known of the deviations is in `BUGS.md` §37 to §39: Table E-4
  was most likely calculated with the angle function of the November 2007 edition, not today's (one of its twelve cases
  stays unexplained); Table E-5 points to the steel density of that edition; Table E-3 is within the rounding of its inputs.

> **The recommended practice itself is not distributed here.** DNV-RP-O501 is a licensed document; obtain it
> from DNV. This repository contains only the implementation, the section/equation references and the numbers the tests
> compare against (inputs and printed or measured results of its cases).

## Reference and disclaimer

The calculation methods follow the recommended practice **DNV-RP-O501** *Managing sand production and erosion*
(August 2015 edition, amended September 2021). Its name is used here only to identify the source of the methods;
the code cites the section and the equation number of each one.

**Erosion Rate is an independent project. It is not affiliated with, endorsed, sponsored or approved by DNV, and
it is not a DNV product or service.** "DNV" is a trademark of its owner. The program's windows deliberately do
not carry that name, so that the program is not mistaken for a DNV product.

The layer names, the product families and the stack check of the flexible riser cross-section (a drawing only: the
layers do not enter the erosion calculation) follow **API RP 17B** *Recommended Practice for Flexible Pipe* (5th
edition, May 2014), Tables 1 and 2. That document is licensed too and is not distributed here; the code cites the
table it follows, and the program's windows do not carry its name. Erosion Rate is not affiliated with or endorsed
by API.

The results are the responsibility of whoever uses them: check them against the recommended practice before any
design or integrity decision. The program is provided as is, without warranty of any kind.

## Install on Windows

Download `ErosionRate-<version>-windows-x64-setup.exe` from the
[releases page](https://github.com/ptksilva18/Erosion-Rate/releases) and run it (Windows 10 version 1809 or newer, 64-bit). It installs for
the current user without an administrator, or for all users if you choose so, and it can bring the CFD solver with it. The file is not
signed, so Windows may warn that it does not know the publisher: check its SHA-256 against the one on the release page.

- **CFD solver (optional)**: the part of OpenFOAM® v2606 that the program runs, taken unchanged from the official Windows build.
- **Microsoft MPI**: the solver needs it, and it is not in the package. When it is missing, the installer downloads it from Microsoft and opens
  Microsoft's own installer.
- **Uninstall** from Settings → Apps. Your projects and simulations stay, and so does Microsoft MPI, which other programs may use.

What each release changes is in [CHANGELOG.md](CHANGELOG.md); the user manual is in the program (**Help → User manual**) and in
[`docs/manual/`](docs/manual/MANUAL.md). To build the installer yourself, on Windows: `py -3.14 -m instalador.montar`.

## Run from the source code

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt -r requirements-dev.txt
.venv/Scripts/python.exe -m gui.main
```

(on Linux and macOS use `.venv/bin/python` instead of `.venv/Scripts/python.exe`)

Then **Tools → New erosion analysis…**: choose the component, the fluid (superficial velocities, mass rates or
the black-oil model), the sand and press **Calculate**. Each calculation becomes an analysis in the **Project**
tree (name and state), which **Edit** reopens, recalculates, duplicates, renames or deletes; **Properties**
summarises the selected analysis and **Messages** collects the log, the warnings and the errors. Results are not
stored in the file: an opened project is recalculated only on request. **File → Save** stores the project as a `.json` file
(UTF-8, written atomically: a failed save never leaves a half-written file); the program asks before discarding
unsaved changes. A project path given on the command line opens directly.

### CFD mesh, flow and erosion (optional)

Generating a mesh and simulating the flow need **OpenFOAM** installed on the computer, in the distribution from
[www.openfoam.com](https://www.openfoam.com); on Windows, also Microsoft MPI (MS-MPI). Everything else works without them.
The Windows installer can bring the part of OpenFOAM v2606 that the program uses; from the source code, install OpenFOAM yourself.
**Tools → CFD environment…** finds the installation, or lets you point to it, and tests it. The program was proven with v2606. It
runs OpenFOAM as a separate program, and no part of it is in this repository. How many processes a simulation uses is
a choice of each computer, and the program can measure which number is the fastest there.

**This offering is not approved or endorsed by OpenCFD Limited, producer and distributor of the OpenFOAM software via
www.openfoam.com, and owner of the OPENFOAM® and OpenCFD® trade marks**, nor by Keysight Technologies. OPENFOAM® is a registered
trade mark of OpenCFD Limited.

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

**O Erosion Rate é um projeto independente: não é afiliado à DNV, nem endossado, patrocinado ou aprovado por ela, e
não é um produto ou serviço da DNV.** O nome da norma serve só para identificar a origem dos métodos; «DNV» é marca
do seu titular, e as janelas do programa não levam esse nome de propósito. Os resultados são responsabilidade de
quem os usa (confira-os contra a norma antes de qualquer decisão de projeto ou integridade); o programa é fornecido
como está, sem garantia de qualquer tipo.

**Instalar no Windows**: baixe `ErosionRate-<versão>-windows-x64-setup.exe` da
[página de lançamentos](https://github.com/ptksilva18/Erosion-Rate/releases) e abra-o. Ele instala sem administrador, em português, inglês ou
espanhol, com ou sem o solver do CFD, e desinstala-se em Configurações → Aplicativos, sem tocar nos seus projetos.

**Licença**: software livre, sob a GNU General Public License, versão 3 ou posterior (`LICENSE`). Pode usar, estudar, mudar e passar adiante;
uma versão mudada que se distribua vai sob a mesma licença, com o código.

Só a malha e o escoamento do CFD (Tools → CFD environment…) usam o OpenFOAM, um programa à parte: o instalador traz a parte dele que é usada. O Erosion
Rate não é aprovado nem endossado pela OpenCFD Limited, dona das marcas OPENFOAM® e OpenCFD®, nem pela Keysight Technologies.

## Español

Calcula la tasa de erosión por arena en componentes de tubería según la DNV-RP-O501, con la interfaz en español,
inglés y portugués (View → Language). La norma no se distribuye aquí (documento con licencia de DNV).

**Erosion Rate es un proyecto independiente: no está afiliado a DNV, ni respaldado, patrocinado o aprobado por
ella, y no es un producto o servicio de DNV.** El nombre de la norma sirve solo para identificar el origen de los
métodos; «DNV» es una marca de su titular, y las ventanas del programa no llevan ese nombre a propósito. Los
resultados son responsabilidad de quien los usa (compárelos con la norma antes de cualquier decisión de diseño o
integridad); el programa se ofrece tal cual, sin garantía de ningún tipo.

**Instalar en Windows**: descargue `ErosionRate-<versión>-windows-x64-setup.exe` de la
[página de versiones](https://github.com/ptksilva18/Erosion-Rate/releases) y ábralo. Se instala sin administrador, en español, inglés o
portugués, con o sin el solver de CFD, y se desinstala en Configuración → Aplicaciones, sin tocar sus proyectos.

**Licencia**: software libre, bajo la GNU General Public License, versión 3 o posterior (`LICENSE`). Puede usarlo, estudiarlo, cambiarlo y
compartirlo; una versión modificada que se distribuya va bajo la misma licencia, con el código.

Solo la malla y el flujo de CFD (Tools → CFD environment…) usan OpenFOAM, un programa aparte: el instalador trae la parte que se usa.
Erosion Rate no está aprobado ni respaldado por OpenCFD Limited, titular de las marcas OPENFOAM® y OpenCFD®, ni por Keysight
Technologies.

## Tree

```
<root>/
├── CLAUDE.md                 current state and conventions (start here)
├── remember.md               the top rules (every session reads it whole)
├── BUGS.md                   raw findings, one section per session
├── CHANGELOG.md              one line per front that went in
├── core/                     the domain — no interface imports
│   ├── dnv/                  DNV-RP-O501: one subject per module (see docs/ARQUITETURA.md)
│   ├── cfd/                  the CFD steps: hot spots, exact cut geometry, structured mesh, flow, sand and impact erosion
│   ├── projeto.py            the project file (JSON round trip without losing a field)
│   └── versao_modelo.py      MODEL_VERSION (the ratchet)
├── idiomas/                  the screen texts: pt.py, en.py, es.py (one key, three languages)
├── execucao/                 the CFD solver as a separate process (finds it, runs it, checks the mesh, the flow and the flow in time) and the sand run
├── gui/
│   ├── main.py               the main window (python -m gui.main)
│   ├── dialogs/              the dialogs (erosao.py: the erosion calculation)
│   ├── tipos/                the analyses that enter the program by a definition (registro.py)
│   └── widgets/              shared pieces: accessible_window.py, mensagens.py, campos_erosao.py, formatacao.py,
│                             icones.py (the file-action icons and the program icon, drawn in code)
├── instalador/               what builds the Windows installer (montar.py), and what proves it (prova.py, ensaio.py)
├── scripts/                  the watcher, push gate, ratchet, debt census, fixture archive, integrity scan
├── tests/
│   ├── harness_janelas.py    the on-screen harness (one child process per screen)
│   ├── unit/                 the tests
│   └── baselines/            fixture/ (the case archive) and gates/ (the ratchet reference)
├── docs/                     architecture, decisions, debts, sessions, handoffs, prompts, manual
└── arquivos/                 ⛔ not in git: sources, measurements and outputs
```

## License

Copyright (C) 2026 Patrick Silva Oliveira.

Erosion Rate is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the
Free Software Foundation, either version 3 of the License, or (at your option) any later version. It is distributed in the hope that it will be
useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See
[LICENSE](LICENSE) for the full text.

The program that the Windows installer puts on the computer is, as a whole, under version 3 of that licence: PyQt6, which it uses, is only under
that version. The software by others that the installer includes, the licence of each one and where its source code is are in
[THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt).
