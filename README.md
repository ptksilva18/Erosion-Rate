# Erosion Rate

Sand particle erosion in piping components, from the equations of a recommended practice to a local calculation by computational fluid
dynamics (CFD). Free software for the desktop, in **English, Portuguese and Spanish**.

![The choke of the example project, coloured by the wall loss that the CFD calculates](docs/manual/capturas/en/cfd_choke_mapa_erosao.png)

*The choke of the example project: the wall loss per tonne of sand, calculated by following the grains one by one.*

**[Download for Windows](https://github.com/ptksilva18/Erosion-Rate/releases)** ·
[User manual](docs/manual/en/MANUAL_USUARIO.md) ·
[Technical manual](docs/manual/en/MANUAL_TECNICO.md) ·
[Roadmap](ROADMAP.md) ·
[References and acknowledgements](REFERENCES.md) ·
[Português](#português) ·
[Español](#español)

## What it does

- **Components**: straight pipe, welded joint, bend, blinded tee, reducer, intrusive erosion probe, flexible pipe carcass and choke gallery,
  following the recommended practice **DNV-RP-O501**. The results are the loss per mass of sand [mm/ton], per year [mm/year] and in total [mm],
  with every intermediate value and its equation.
- **Lines**: a pipe route, with its isometric drawing, and a flexible riser, by its static catenary or by its points, with
  the loss along them and the place where it is highest.
- **Sand and materials**: the sand rate that explains the loss an erosion probe measured, the sand a line accepts per year, the K and n of a
  material from its erosion test, the minimum choke opening and the likely causes of a choke failure.
- **CFD where it matters**: the exact geometry is cut around the most critical point, and the program builds a structured mesh, simulates the flow
  and follows the sand grains in it. The flow can be steady or change in time, and a gas can expand. Probes, choke cages, the interlocked
  carcass of a flexible pipe and a wall that recedes as it wears are included.
- **Results you can check**: 2D drawings with dimensions, 3D views, charts, erosion maps, trajectories, your own equations on the results, and a
  PDF or HTML report. An input outside the application range gives a warning, never silence.

| A pipe route in 3D, coloured by loss | The sensitivity of a bend to one input |
|---|---|
| ![The main window with a route in 3D](docs/manual/capturas/en/janela_vista_3d.png) | ![The Charts tab](docs/manual/capturas/en/janela_principal_graficos.png) |
| **The loss on a reducer, by CFD** | **The loss on the interlocked carcass of a flexible pipe, by CFD** |
| ![The erosion map of a reducer](docs/manual/capturas/en/cfd_mapa_erosao.png) | ![The erosion map of the interlocked carcass](docs/manual/capturas/en/cfd_carcaca_mapa_erosao.png) |

## How close it is to measurements

No coefficient is tuned to the tests, and the comparison is published as it came out.

- **The equations** reproduce the calculation example and are compared with the validation cases of the recommended practice (Appendix E). The deviations
  that remain, and what is known of each one, are in [`BUGS.md`](BUGS.md) §2.4 and §37 to §39.
- **The CFD**, over 14 published tests, gives a peak from 0.20 to 2.08 times the measured one, with 7 of the 14 within a factor of 2. In 11 of the 14 it
  gives less than was measured. The table, the likely causes and what the calculation leaves out are in the
  [technical manual](docs/manual/en/MANUAL_TECNICO_2.md#2610-validation), 26.10 and 26.11.

Read that part before you use a CFD number in a decision.

## Install on Windows

Download `ErosionRate-<version>-windows-x64-setup.exe` from the
[releases page](https://github.com/ptksilva18/Erosion-Rate/releases) and run it (Windows 10 version 1809 or newer, 64-bit). It installs for
the current user without an administrator, or for all users if you choose so, and it can bring the CFD solver with it. The file is not
signed, so Windows may warn that it does not know the publisher: check its SHA-256 against the one on the release page.

- **CFD solver (optional)**: the part of OpenFOAM® v2606 that the program runs, taken unchanged from the official Windows build.
- **Microsoft MPI**: the solver needs it, and it is not in the package. When it is missing, the installer downloads it from Microsoft and opens
  Microsoft's own installer.
- **Uninstall** from Settings → Apps. Your projects and simulations stay, and so does Microsoft MPI, which other programs may use.

To start, **File → Open example project** opens the project of the manuals, and the manuals are in the **Help** menu. What each release changes is in
[CHANGELOG.md](CHANGELOG.md), in Portuguese.

## Run from the source code

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt -r requirements-dev.txt
.venv/Scripts/python.exe -m gui.main
```

On Linux, use `.venv/bin/python` instead of `.venv/Scripts/python.exe`. The test suite runs on Windows and on Linux; macOS has not been tried.
To build the installer yourself, on Windows: `py -3.14 -m instalador.montar`.

### The CFD solver

Generating a mesh and simulating the flow need **OpenFOAM** installed on the computer, in the distribution from
[www.openfoam.com](https://www.openfoam.com); on Windows, also Microsoft MPI (MS-MPI). Everything else works without them.
The Windows installer can bring the part of OpenFOAM v2606 that the program uses; from the source code, install OpenFOAM yourself.
**Tools → CFD environment…** finds the installation, or lets you point to it, and tests it. The program was proven with v2606. It
runs OpenFOAM as a separate program, and no part of it is in this repository. How many processes a simulation uses is
a choice of each computer, and the program can measure which number is the fastest there.

**This offering is not approved or endorsed by OpenCFD Limited, producer and distributor of the OpenFOAM software via
www.openfoam.com, and owner of the OPENFOAM® and OpenCFD® trade marks**, nor by Keysight Technologies. OPENFOAM® is a registered
trade mark of OpenCFD Limited.

### Tests

```bash
.venv/Scripts/python.exe scripts/roda_suite.py completo --saida arquivos/vigia/manual
```

All test runs go through the watcher `scripts/roda_suite.py`. The model version is guarded by
`scripts/catraca.py`: any change of a reference number requires a new `MODEL_VERSION`.

## How it calculates

- Every equation in `core/dnv/` names its section and equation number of the recommended practice.
- Every calculation keeps full floating-point precision. The screen shows the decimal places chosen in View → Decimal places (3 by default, or
  all digits), and the exact value is in each number's tooltip and in Copy. A typed number is kept exactly as typed; one the program cannot read is shown
  in red with the reason, never replaced.
- The target material comes from the library of the recommended practice or is the user's own: density, K, n and angle
  curve, with K and n typed or taken from a material test analysis of the project. The equations of the straight pipe and
  of the downstream side of a weld have no K (they are for steel and quartz sand): with another material or agent the
  number is the same, and a warning says so and, when it is known, to which side the number errs.
- In the CFD, the program itself follows the particles in the flow that the solver calculated, with one of three published rebound models, keeps every
  impact on the wall and takes the erosion of each from the impact equations of the recommended practice. It gives the statistical error of the peak and
  can repeat the calculation on three meshes by itself.
- The project is a `.json` file (UTF-8), written atomically: a failed save never leaves a half-written file. Results are not stored in it: an opened
  project is recalculated only on request.

## Reference and disclaimer

> **The recommended practice itself is not distributed here.** DNV-RP-O501 is a licensed document; obtain it
> from DNV. This repository contains only the implementation, the section/equation references and the numbers the tests
> compare against (inputs and printed or measured results of its cases).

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

## References and acknowledgements

The methods come from other people's work: the recommended practice and 68 articles, books, reports, theses and one patent. All of them, with their DOI
and what each one is used for, are in [REFERENCES.md](REFERENCES.md), with the thanks to those who published measurements and to the free
software that this program stands on. To cite Erosion Rate itself, use [CITATION.cff](CITATION.cff) or the button **Cite this repository**.

## Take part

What comes next is in the [roadmap](ROADMAP.md). Found a bug? Describe it in the [form](https://github.com/ptksilva18/Erosion-Rate/issues/new/choose): the
reports are gathered, and what is confirmed is corrected in a future revision. Only the author changes this repository, and pull requests from others are not
accepted. [CONTRIBUTING.md](CONTRIBUTING.md) says what to write, and what not to attach.

## Português

Calcula a taxa de erosão por areia em componentes de tubulação segundo a DNV-RP-O501, com a tela em português,
inglês e espanhol (View → Language), e, nos pontos que mais importam, por CFD: a geometria exata, a malha, o escoamento e os grãos seguidos um a
um. A norma não é distribuída aqui (documento licenciado da DNV). Os manuais em português estão em [`docs/manual/pt/`](docs/manual/pt/MANUAL_USUARIO.md) e no menu **Ajuda**.

**O Erosion Rate é um projeto independente: não é afiliado à DNV, nem endossado, patrocinado ou aprovado por ela, e
não é um produto ou serviço da DNV.** O nome da norma serve só para identificar a origem dos métodos; «DNV» é marca
do seu titular, e as janelas do programa não levam esse nome de propósito. Os resultados são responsabilidade de
quem os usa (confira-os contra a norma antes de qualquer decisão de projeto ou integridade); o programa é fornecido
como está, sem garantia de qualquer tipo.

**Instalar no Windows**: baixe `ErosionRate-<versão>-windows-x64-setup.exe` da
[página de lançamentos](https://github.com/ptksilva18/Erosion-Rate/releases) e abra-o. Ele instala sem administrador, em português, inglês ou
espanhol, com ou sem o solver do CFD, e desinstala-se em Configurações → Aplicativos, sem tocar nos seus projetos.

**O que falta** está no [roadmap](ROADMAP.md), e **os artigos usados e os agradecimentos**, em [REFERENCES.md](REFERENCES.md) (os dois em inglês, com um resumo em
português).

**Achou um erro?** Descreva-o no [formulário](https://github.com/ptksilva18/Erosion-Rate/issues/new/choose), em português: os relatos ficam reunidos, e o que se confirma
é corrigido numa revisão futura. Só o autor altera este repositório.

**Licença**: software livre, sob a GNU General Public License, versão 3 ou posterior (`LICENSE`). Pode usar, estudar, mudar e passar adiante;
uma versão mudada que se distribua vai sob a mesma licença, com o código.

Só a malha e o escoamento do CFD (Tools → CFD environment…) usam o OpenFOAM, um programa à parte: o instalador traz a parte dele que é usada. O Erosion
Rate não é aprovado nem endossado pela OpenCFD Limited, dona das marcas OPENFOAM® e OpenCFD®, nem pela Keysight Technologies.

## Español

Calcula la tasa de erosión por arena en componentes de tubería según la DNV-RP-O501, con la interfaz en español,
inglés y portugués (View → Language), y, en los puntos más importantes, con CFD: la geometría exacta, la malla, el flujo y los granos seguidos uno a
uno. La norma no se distribuye aquí (documento con licencia de DNV). Los manuales están en inglés y en portugués.

**Erosion Rate es un proyecto independiente: no está afiliado a DNV, ni respaldado, patrocinado o aprobado por
ella, y no es un producto o servicio de DNV.** El nombre de la norma sirve solo para identificar el origen de los
métodos; «DNV» es una marca de su titular, y las ventanas del programa no llevan ese nombre a propósito. Los
resultados son responsabilidad de quien los usa (compárelos con la norma antes de cualquier decisión de diseño o
integridad); el programa se ofrece tal cual, sin garantía de ningún tipo.

**Instalar en Windows**: descargue `ErosionRate-<versión>-windows-x64-setup.exe` de la
[página de versiones](https://github.com/ptksilva18/Erosion-Rate/releases) y ábralo. Se instala sin administrador, en español, inglés o
portugués, con o sin el solver de CFD, y se desinstala en Configuración → Aplicaciones, sin tocar sus proyectos.

**¿Encontró un error?** Descríbalo en el [formulario](https://github.com/ptksilva18/Erosion-Rate/issues/new/choose), en español: los informes se reúnen, y lo que se
confirma se corrige en una revisión futura. Solo el autor modifica este repositorio.

**Licencia**: software libre, bajo la GNU General Public License, versión 3 o posterior (`LICENSE`). Puede usarlo, estudiarlo, cambiarlo y
compartirlo; una versión modificada que se distribuya va bajo la misma licencia, con el código.

Solo la malla y el flujo de CFD (Tools → CFD environment…) usan OpenFOAM, un programa aparte: el instalador trae la parte que se usa.
Erosion Rate no está aprobado ni respaldado por OpenCFD Limited, titular de las marcas OPENFOAM® y OpenCFD®, ni por Keysight
Technologies.

## What is in the repository

The program is in English, Portuguese and Spanish; the code, its comments and the project's notes are in Portuguese.

```
<root>/
├── README.md                 this page
├── ROADMAP.md                what comes in the next revision, and what the program does not do
├── REFERENCES.md             the articles used, what each one is used for, and the acknowledgements
├── CONTRIBUTING.md           how to report a bug, and who changes the code
├── .github/                  the form to report a bug, in the three languages
├── CITATION.cff              how to cite the program
├── CHANGELOG.md              what each version changed
├── LICENSE                   GNU General Public License, version 3
├── THIRD_PARTY_NOTICES.txt   the software by others in the Windows installer, and the licence of each one
├── requirements.txt          the libraries the program uses
├── requirements-dev.txt      the ones the tests use
├── pytest.ini                the settings of the tests
├── core/                     the calculations, without any interface
│   ├── dnv/                  the equations of the recommended practice: one subject per module
│   │   ├── componentes/      one module per component
│   │   └── escoamento/       the velocities and the properties of the mixture
│   ├── cfd/                  hot spots, cut geometry, mesh, flow, sand, erosion and the receding wall
│   │   ├── carcaca/          the interlocked carcass
│   │   ├── choke/            the choke cage
│   │   ├── sonda/            the probe
│   │   ├── avulsas/, livre/  what the meshes of the probe and the choke share
│   │   └── variaveis/        the variables that the user's equations can read
│   ├── geometria/            the drawings as data: 2D, 3D, isometric, catenary, cross-section
│   │   ├── camadas/          the layers of the flexible pipe
│   │   └── componentes/      one drawing per component
│   ├── equacoes/             the user's own equations, with their units checked
│   ├── analises.py           the types of analysis and the chain between them
│   ├── projeto.py            the project file (JSON, without losing a field)
│   ├── disco.py, parametros_campos.py, parametros_graficos.py
│   └── versao_modelo.py      the version of the calculations
├── execucao/                 what runs outside the window: the CFD solver, as a separate program, and the sand
├── gui/                      the interface
│   ├── main.py               the main window (python -m gui.main)
│   ├── dialogs/              the windows of each analysis
│   ├── tipos/                the analyses that enter the program by a definition
│   ├── desenhos/             the 2D drawings on screen
│   ├── vista3d/              the 3D view
│   ├── graficos/             the charts
│   ├── icones/               the icons, drawn in code
│   ├── widgets/              the pieces that the windows share
│   ├── ajuda.py, leitor.py, relatorio_cfd.py, servico_cfd.py
│   └── versao.py             the version of the program
├── idiomas/                  the texts of the screen in the three languages
├── instalador/               what builds, proves and rehearses the Windows installer
├── scripts/                  the tools of the project: tests, checks, manuals and icons
├── tests/
│   ├── unit/                 the tests
│   ├── baselines/            the reference cases and numbers
│   └── *.py                  what the tests share, with an imitated CFD solver
├── docs/
│   ├── manual/               the two manuals (Markdown, Word and PDF), their figures and the example project
│   ├── lancamentos/          the text of each release
│   ├── ARQUITETURA.md        the layers, and where each piece goes
│   ├── DECISOES.md           every decision, with its reason
│   ├── LANCAMENTO.md         how a release is made
│   ├── MAPA_DEBITOS.md, MAPA_DEBITOS_FECHADOS.md    the known gaps, open and closed
│   ├── PROTOCOLO_*.md        the working rules
│   └── sessions/, handoffs/, prompts/    the diary of the project
├── CLAUDE.md, remember.md    the state and the rules, read at the start of each working session
└── BUGS.md                   every finding, with its cause, its fix and its test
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
