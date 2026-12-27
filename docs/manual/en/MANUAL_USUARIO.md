# Erosion Rate — User manual

Edition 16 — 2026-12-27

## Contents

- [Foreword](#foreword)
- [Introduction](#introduction)
- [1 Scope](#1-scope)
- [2 Normative references](#2-normative-references)
- [3 Terms and definitions](#3-terms-and-definitions)
- [4 Installation and start-up](#4-installation-and-start-up)
- [5 Example project](#5-example-project)
- [6 Main window](#6-main-window)
- [7 Dialog windows](#7-dialog-windows)
- [8 Project file](#8-project-file)
- [9 Language and decimal places](#9-language-and-decimal-places)
- [10 Erosion analysis](#10-erosion-analysis)
- [11 Model tab: component drawing](#11-model-tab-component-drawing)
- [12 Charts tab](#12-charts-tab)
- [13 Minimum choke opening](#13-minimum-choke-opening)
- [14 Route](#14-route)
- [15 Flexible riser](#15-flexible-riser)
- [16 Sand rate from the probe](#16-sand-rate-from-the-probe)
- [17 Sand management](#17-sand-management)
- [18 Material test](#18-material-test)
- [19 Choke failure diagnosis](#19-choke-failure-diagnosis)
- [20 CSV files](#20-csv-files)
- [21 Export of drawings, charts and messages](#21-export-of-drawings-charts-and-messages)
- [22 CFD setup](#22-cfd-setup)
- [23 CFD mesh](#23-cfd-mesh)
- [24 CFD flow](#24-cfd-flow)
- [25 CFD erosion](#25-cfd-erosion)
- [26 CFD equations](#26-cfd-equations)
- [27 Wall that recedes with the erosion](#27-wall-that-recedes-with-the-erosion)
- [28 Data of the layers of the flexible pipe](#28-data-of-the-layers-of-the-flexible-pipe)
- [29 Exact carcass in the CFD](#29-exact-carcass-in-the-cfd)
- [Annex A (informative) Warnings and errors](#annex-a-informative-warnings-and-errors)

## Foreword

This document is the user manual of Erosion Rate, the program that calculates the sand particle erosion rate in
piping components. It is kept in the same repository as the code, and every change to the screen updates its clause
in the same documentation commit.

This sixteenth edition cancels and replaces the fifteenth edition (2026-12-26). It is the English version of the seventeenth edition
of the Portuguese user manual (2026-12-27), with the same organization (ISO/IEC Directives, Part 2; D-2026-12-20-1 and
D-2026-12-20-2), the same clauses, the same figures and tables, and the screen names in English. The change from the
previous edition is the test of the graphics card that the program runs when it opens on Windows, and what happens when the card does not pass it (4.4).

Erosion Rate is an independent project; it is not affiliated with, nor endorsed by, DNV or API.

## Introduction

### 0.1 How to read this manual

This manual describes what the SCREEN shows, with the screen names in English (**View → Language → English**; the
screen opens in English the first time). The equations, the methods and where each number comes from are in the
[technical manual](MANUAL_TECNICO.md). The drawings and charts of this manual are SVG (editable text) and the screen
captures are PNG; all of them come from the program itself through `scripts/manual_figuras.py`, with the example
project [`projeto_exemplo.json`](../exemplos/projeto_exemplo.json). This manual also comes in Word
(`MANUAL_USUARIO.docx`) and in PDF (`MANUAL_USUARIO.pdf`), generated from this text by `scripts/manual_word.py`;
**Help → User manual** opens the PDF.

### 0.2 Numbering and cross-references

The clauses of this manual are cited by number: «Clause 12» is clause 12 of this manual. Figures and tables are
numbered in sequence (Figure 1, Table 1) and, in the annex, with its letter (Table A.1); the caption of a figure is
below it, that of a table above it. A clause of the technical manual is cited with its name, as in
[technical manual, Clause 20](MANUAL_TECNICO.md#20-validation).

## 1 Scope

This manual describes the use of Erosion Rate through the screen: the installation, the main window, the window of
each analysis type (the erosion of a component, the minimum choke opening, the route, the flexible riser, the sand rate
from the probe, sand management, the material test, the choke failure diagnosis and the CFD setup, with the mesh, the flow, the impact erosion, the user equations, the receding wall and the exact carcass), the Model,
Results and Charts tabs, the project file, the CSV files, the export, and every warning and every error the screen can write (Annex A). It follows the example project, which has one analysis of each type (Clause 5).

The manual does not describe the equations nor the calculation methods, which are in the technical manual.

## 2 Normative references

The following document is referred to in the text in such a way that some or all of its content constitutes
requirements of this manual.

- Erosion Rate — Technical manual, 16th edition, 2026-12-27 ([`MANUAL_TECNICO.md`](MANUAL_TECNICO.md)).

## 3 Terms and definitions

For the purposes of this manual, the following terms and definitions apply.

**3.1 analysis**: a calculation kept in the project, with its type, name, inputs and dependencies; it appears as one
row in the tree of the Project panel.

**3.2 base**: the erosion analysis that a route, a riser, a sand rate from the probe or a sand management analysis
depends on; the analysis that depends on it appears in the tree under the base. The base of a CFD setup can also be a route
or a riser (Clause 22). An erosion analysis that takes K and n from a material test (Clause 18) also appears this way,
under the test.

**3.3 case**: the inputs of an erosion analysis (the component, the flow, the sand, the material).

**3.4 warning**: the message of a value outside the range of application; the calculation goes on.

**3.5 error**: the message of an input that prevents the calculation, or of a file that does not open; the
calculation stops.

**3.6 calculation reference**: the recommended practice for sand erosion cited in the README, from which the
calculations come; the screen says «the calculation reference».

**3.7 hot spot**: a place of the line where the calculation of the base says that the erosion is high; the CFD setup puts
them in order and cuts the geometry around one of them, the target (Clause 22).

**3.8 mesh**: the cut geometry divided into cells, in which the simulation calculates the flow (Clause 23).

**3.9 solver**: the CFD program, separate from Erosion Rate, that builds and checks the mesh (Clause 23) and computes the flow
(Clause 24) at its request. The sand grains are followed by Erosion Rate itself (Clause 25).

**3.10 monitor**: a number of the flow that the program follows while the simulation runs, to know when it has stopped changing
(Clause 24).

**3.11 backflow**: the fluid that comes back in through the outlet of the cut geometry (Clause 24).

**3.12 particle**: a sand grain of the simulation; the particles are a sample of the sand, and each one stands for many grains (Clause 25).

**3.13 impact**: one hit of a particle on the wall, with its place, velocity and angle (Clause 25).

**3.14 rebound**: how a particle comes back from an impact. The **restitutions** are the shares of the velocity it keeps, against the wall and
along it (Clause 25).

**3.15 peak**: the largest erosion computed on the wall, averaged over the disc (Clause 25).

**3.16 rod**: the cylinder of a probe, which enters through the pipe wall and has at its tip the face that loses material (Clause 22).

**3.17 cage, windows and plug**: the perforated part of a choke, its holes, through which the fluid passes, and the cylinder that travels inside it and
covers them (Clause 22).

**3.18 equation**: a calculation that you write with the variables of a simulation and that the program shows in a drawing, in a chart or as a number
(Clause 26).

**3.19 cavity**: the place of the wall that the sand has worn; its **depth** is the distance to the design wall (Clause 27).

**3.20 stage**: a piece of the time in which the receding wall computation uses a single shape of the wall (Clause 27).

**3.21 strip**: the folded steel sheet of which the carcass is made, wound as a helix and locked to the next turn. The parts of it that the fluid wets are the **hook**, the
**inner face**, the **web** and the bottom of the **groove** between one turn and the other (Clause 28).

**3.22 gap**: the opening of the groove between two turns of the strip, at the inner face (Clause 28).

**3.23 ply**: one full wrap of tapes in a layer that has several, each with its own angle and direction (Clause 28).

## 4 Installation and start-up

### 4.1 With the Windows installer

It needs Windows 10 (version 1809) or newer, 64-bit. The installer is the file `ErosionRate-<version>-windows-x64-setup.exe`, on the releases page of the
project (`https://github.com/ptksilva18/Erosion-Rate/releases`). It is not signed with a paid certificate: Windows may warn that it does not know the
publisher. Check first that the file is the published one: the SHA-256 that the command below shows is the one on the release page.

```powershell
Get-FileHash .\ErosionRate-1.0.1-windows-x64-setup.exe -Algorithm SHA256
```

The installer speaks English, Portuguese and Spanish, and asks:

- **for whom to install**: only for you, which needs no administrator, or for all users of the computer;
- **what to install**: **Everything, with the CFD solver**; **Without the CFD solver**, which takes less space; or **Choose the parts**. Without the solver, only
  the mesh, the flow and the erosion of the CFD (Clauses 23 to 25) cannot be generated;
- **Microsoft MPI**, when the solver was chosen and the computer does not have it: the solver does not open without it. It is not in the package: the installer
  downloads it from Microsoft, checks it and opens its own installer, which asks for an administrator and shows Microsoft's licence. If refused, the rest works, and it can be installed later.

The program is in the Start menu as **Erosion Rate**. After the first installation, **Test the solver** (Clause 23) confirms that the CFD works on the computer.
A new version installs over the previous one. The licence texts are in the installation folder, in `LICENSE.txt`, `THIRD_PARTY_NOTICES.txt` and `licenses`.

### 4.2 Uninstalling

In **Settings → Apps** of Windows, choose **Erosion Rate** and **Uninstall**. What the installer put there is removed. Your projects and simulations stay, because
they are yours, and so does Microsoft MPI, which other programs may use and which is uninstalled from the same list. The uninstaller asks whether to remove
the settings too (language, folders, window positions).

### 4.3 From the source code

The program is Python (3.13 or newer) with the interface in PyQt6. On Windows, in the program folder (the example
uses `E:\Erosion Rate`; the folder name has a space, hence the quotes), in PowerShell:

```powershell
Set-Location 'E:\Erosion Rate'
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m gui.main
```

On Linux and macOS, `.venv/bin/python` instead of `.venv\Scripts\python.exe`. A project given on the command line
opens directly: `.venv\Scripts\python.exe -m gui.main docs\manual\exemplos\projeto_exemplo.json`.

### 4.4 What some parts need

The 3D view (Clauses 11, 13 to 15 and 22 to 25) needs OpenGL; on a computer without it, the view says so in place of the image and
the rest of the program works the same.

On Windows the driver of the graphics card runs inside the program, and a faulty driver can close it. That is why the program tests the card in a separate
process before using it: the first time it opens, when the card, the driver or the version of the program changes, and when it did not manage to open the last
time. The test takes a few seconds. If the card does not pass it, the processor draws the 3D view, more slowly; if the processor does not draw it either, the
view is off. In both cases the **Messages** panel says which one it was, with the code of the failure, and the calculations are the same. A newer driver for the
card may solve it.

Only the mesh, the flow and the erosion of the CFD (Clauses 23 to 25) need another program, the solver: the Windows installer brings the part of it that is
used, and whoever runs the program from the source code installs it separately. Without it, everything else works the same, the drawings and the numbers of the
predicted mesh included.

## 5 Example project

The file [`docs/manual/exemplos/projeto_exemplo.json`](../exemplos/projeto_exemplo.json) has one analysis of each
type and their bases. Open it with **File → Open example project**: it opens as a new project, without a file, and **Save** asks where
to write yours, without changing the one that comes with the program. The analyses arrive **Not calculated**: select each one in the
tree and press **Recalculate** (F5) — an analysis with a base calculates its base first. Figure 1 shows the main
window with the example open, and Table 1 gives the analyses and the results.

![Figure 1 — The main window with the example project](../capturas/en/janela_principal.png)

Table 1 — The analyses of the example project

| Analysis in the tree | What it is | The result (3 decimal places on screen; the exact value in parentheses) |
|---|---|---|
| **Erosion 1 — Pipe bend** | the calculation example of the reference: a 1.5 D bend in a 0.1 m pipe, v_ls = 5 m/s, v_gs = 10 m/s, 250 μm sand, 0.1 ton/year | E_L,m = 0.014 mm/ton (0.014395967310546785); E_L,y = 0.001 mm/year (0.0014395967310546786) |
| **Route 1 — Production line** | six nodes on the base Erosion 1: bend at node 2, blinded tee at 3, weld (flow-facing) at 4, probe at 5, reducer at 6 | the item with the highest loss is the reducer at node 6: 0.031 mm/year (0.03094309860424217) |
| **Erosion 2 — Flexible pipe (interlock carcass)** | D = 0.15 m, MBR = 2.0 m, 1.0 mm strip, the rest as the window default | E_L,m = 0.004 mm/ton (0.004133653121347108); E_L,y = 4.134e-04 mm/year (0.00041336531213471083) |
| **Flexible riser 1** | static catenary with h = 1500 m, θ = 8°, Δs = 50 m, on Erosion 2, family III section with nine layers (Clause 28) | the calculation radius is the design MBR (the default): E_L,y = 4.134e-04 mm/year, equal to the base; smallest radius of the profile 242.511 m at the TDP |
| **Minimum choke opening 1** | P1 = 100 bara, P2 = 40 bara, ρ1,m = 300 kg/m³, ρ2,m = 200 kg/m³, 0.05 g/s | V_c = 219.089 m/s (219.08902300206645); minimum opening of 20 % of the maximum trim Cv |
| **Erosion 3 — Intrusive erosion probe** | a probe at 45° in the same line as Erosion 1 (its pipe, flow, sand and material) | E_L,m = 0.012 mm/ton (0.01158637652902628) |
| **Sand rate from probe 1** | the measured loss of 0.01 mm/year on the probe of Erosion 3 | deduced sand of 0.863 ton/year (0.8630826017908121) |
| **Sand management 1** | on Erosion 1: a 3 mm allowance in 25 years; 2 m³ of sand accepted every 0.5 year | acceptable sand of 6.424 ton/year (6.424242424242424): the sand handling capacity is the limit |
| **Material test 1** | three test velocities, 20, 50 and 200 m/s, with example losses | n = 2.475 (2.4747127470988723); K = 1.860e-09 (1.8601132440706026e-09) |
| **Choke diagnosis 1** | two symptoms: flow passes with the choke closed and there is more flow than calculated | four causes explain both symptoms; one explains only one |
| **CFD setup 1** | on Route 1, with the automatic target and lengths and the pressure of 125 bara | the target is the reducer at node 6; the cut geometry has 1.743 m (1.7433012701892248), 0.7 m before the cone and 1 m after it; the predicted mesh has 734976 cells; the flow is in Clause 24, and the erosion, in Clause 25 |
| **CFD setup 2** | on Route 1, with the target at the tee of node 3, the blind leg of 0.2 D, the coarser mesh and the flow in time on | a flow that does not settle in the steady simulation; the cut geometry has 1.8 m, 0.7 m before the tee and 1 m after it; the predicted mesh has 49728 cells; the numbers are in Clause 24 |
| **CFD setup 3** | on Erosion 3, with a 12.7 mm rod that enters up to the middle of the pipe and the coarser mesh | the predicted mesh has 147360 cells; the average loss on the tip face is in Clause 25 |
| **Erosion 4 — Choke gallery** | the gallery of a choke in the same line as Erosion 1: a cage of 0.07 m radius, a 40 mm gap to the body, 0.12 m high | E_L,m = 0.024 mm/ton (0.024278451929320353); E_L,y = 0.002 mm/year (0.0024278451929320355) |
| **CFD setup 4** | on Erosion 4, with four 40 mm windows opened 30 mm, the coarser mesh and a time step with twice the starting Courant number (20) | the cut geometry has 1.98 m; the predicted mesh has 150976 cells; the erosion of each part of the choke is in Clause 25 |
| **Erosion 5 — Bend** | a 1.5 D bend in a 0.1 m gas line, v_gs = 20 m/s, gas of 80 kg/m³, 250 μm sand, 5 ton/year | E_L,m = 0.097 mm/ton (0.09741126121902582); E_L,y = 0.487 mm/year (0.4870563060951291) |
| **CFD setup 5** | on Erosion 5, with larger cells and the receding wall on: 20 years in four stages, with a 6 mm wall | the cut geometry has 3.956 m; the predicted mesh has 522240 cells; the worn wall is in Clause 27 |
| **Erosion 6 — Flexible pipe (interlock carcass)** | a thin pipe in a gas line: D = 0.0508 m, MBR = 0.508 m, 0.8 mm strip, v_gs = 20 m/s, 70 kg/m³ gas, 150 μm sand, 0.1 ton/year | E_L,m = 0.246 mm/ton (0.24639834675135938); E_L,y = 0.025 mm/year (0.02463983467513594) |
| **CFD setup 6** | on Erosion 6, with the exact carcass in the mesh: 0.8 mm strips with a 10 mm pitch, a 45° bend | the cut geometry has 0.805 m; the predicted mesh has 2070601 cells; the numbers are in Clause 29 |

The bend example matches what the calculation reference prints (0.014 mm/ton and 0.0014 mm/year): with 3 decimal
places the annual loss shows as 0.001; with **View → Decimal places → 4** it shows as 0.0014. The full table of the
intermediate values (α, A, β, γ, G, F(α), U_p…) and the check are in the
[technical manual, Clause 20](MANUAL_TECNICO.md#20-validation).

The thicknesses and the data of the layers of the riser and the dimensions of the strip of CFD setup 6 are example numbers, typed as a user would
type them: none comes from the flexible pipe specification nor from a manufacturer. The loss measured by the probe, the allowance, the life, the sand
volume and the risk level of the sand management, the losses of the material test (of no real material), the rod of the
probe, the dimensions of the choke (of no real choke) and, in the gas line, the sand per year and the wall thickness are example numbers too.

## 6 Main window

- **Menus**: **File** (**New**, **Open…**, **Open example project**, **Save**, **Save As…**, **Exit**) · **Edit** (the actions on the
  selected analysis — below) · **View** (shows and hides the panels; **Language** and **Decimal places**, Clause 9; **3D view**, Clause 11; **Colours of the CFD fields**, Clause 24)
  · **Tools** (**New erosion analysis…**, **New minimum choke opening analysis…**, **New route analysis…**, **New
  flexible riser analysis…**, **New material test analysis (K and n)…**, **New sand rate from probe analysis…**, **New
  sand management analysis…**, **New choke failure diagnosis…**, **New CFD setup analysis…**, **CFD environment…**
  (Clause 23) and **CFD equations…** (Clause 26)) · **Help** (**User manual** and **Technical manual** open the PDF of the manual in the screen language,
  in the system PDF reader — the screen in Spanish opens the English manual; **About** shows the version of the program and of the
  calculation model, the licence and the notices of the third-party programs).
- **Toolbar**: in three groups, the file (New, Open, Save and Save As), the selected analysis (Edit inputs, Recalculate, Duplicate and
  Delete) and a new analysis of each type. Hover the mouse to see the name. The icon of each type is the same in the toolbar, in the menu
  and in the tree of the Project panel; the icons follow the light or dark theme of the system. The window title shows the project name; a
  **\*** after the name means there are unsaved changes.
- **Project panel** (left): the project and its **analyses**, one per row, with the name and the state. Every
  calculation you make becomes an analysis kept in the project; an analysis that depends on another appears under
  it. The automatic name is the type and the order (e.g. «Erosion 1 — Pipe bend»); **Rename…** gives another. The
  states: **Not calculated** (never calculated in this session — opening a project does not recalculate),
  **Calculated**, **Out of date** (the inputs, or an analysis above, changed after the calculation), **Input error**
  (the saved inputs could not be read), **Calculation error** (the calculation refused the inputs) and **Unknown type**
  (an analysis type this version does not know; it stays intact in the file). Hover the mouse over the state to see
  the reason.
- **Edit** (also with the right button on the analysis): **Edit inputs…** (opens the window of the analysis with
  its inputs; also with a double click), **Recalculate** (F5: redoes its calculation and that of the analyses that
  depend on it), **Duplicate** (a copy right below, without calculation), **Rename…** (F2; empty goes back to the
  automatic name) and **Delete** (Del, with confirmation; refused while another analysis depends on it). F2 and Del
  work with the cursor in the tree.
- **Properties panel** (right): the summary of the selected analysis — the type, the name, the state and the
  reason; the inputs, with the names and units of its window; the results and the warnings of the last calculation;
  the chain (which analyses it depends on and which depend on it) —, the numbers with the chosen decimal places
  (Clause 9), and the buttons **Edit inputs…** and **Recalculate**. With the root selected, it shows the project
  (name, file, units, number of analyses). In a new configuration the panel opens narrow: drag its edge to see the
  whole values (the width you leave comes back at the next start).
- **Centre**, always for the selected analysis: the **Model** tab (the drawing — Clauses 11, 13, 14, 15, 22 and 23; the sand
  rate from the probe and sand management show the component of the base, and the material test and the choke diagnosis
  have no drawing, which the tab says), the **Results** tab (choose the variable in **Variable**; the table shows the values, selectable for copying; Figure 2)
  and the **Charts** tab (Clause 12).

![Figure 2 — The Results tab with the analysis Erosion 1 selected](../capturas/en/janela_principal_resultados.png)

- **Messages panel** (bottom): one single list with everything the program says — the log (opened, saved,
  calculated…), the warnings of each calculation (each one once) and the errors (of input, of calculation, of file)
  —, each row with the **Time**, the **Severity** (**Info**, **Warning**, **Error**, each with its icon), the **Source** analysis and the
  **Message**. **Show** filters by severity; **Copy** copies the rows shown; **Export…** writes them to a text file;
  **Clear** clears. Clicking a row that has a source selects the analysis in the tree. The messages belong to the
  session (they do not go to the project). The Time, Severity and Source columns take the width of their widest
  text; drag the divider in the header to change the width of one of them (it stays as you left it), and double-click
  the divider to go back to the width of the text. When the language changes, the rows already written change
  language too (only an error message that comes from the operating system stays as it came). Every possible warning
  and error is in [Annex A](#annex-a-informative-warnings-and-errors).
- **Status bar**: the open project and the unit system and, while a mesh is being generated, a flow is being
  simulated, an erosion is being computed or a wall is receding, the progress, with the **Stop** button (Clauses 23 to 27).
- The window, the panels and their position come back as they were the last time.

## 7 Dialog windows

Every dialog window opens whole on the screen, with **OK** and **Cancel** fixed at the bottom (the system buttons;
they appear in English in every language); if the screen is small, the content scrolls inside. Each tab scrolls on its
own. The window does not change size by itself: only you enlarge, shrink or maximize it. The **Erosion calculation**
window opens large, with about 57 % of the width and 78 % of the height of the screen (or larger, if the content
needs it), without going beyond the ratio 1459 : 1091 (width : height): on a very wide screen area — two monitors
that the system delivers as a single screen — it is not born stretched. The combo boxes always show the longest item
of the list whole, in any language.

**The numeric boxes** keep the WHOLE number you type: 0.25451234 goes in with all its digits, and the box then shows the
ones the field would not usually show. The decimal separator is the point, with no thousands separator; scientific
notation is valid (2.545e-1). Only on a system set to the decimal comma, a number with one comma and no point is also
valid (0,2545). A text that is not a number, or a number outside the range of the field, is **refused**: it stays in the
box, in red, with the reason in the tooltip (hover the mouse), and nothing goes into the calculation in its place. The
arrows add or subtract the step of the field. The mouse wheel only changes the box (or the combo box) you clicked; over
the others, it scrolls the page.

**OK** saves the inputs and closes the window. If a box has a refused number, the window stays open and takes you to the
box; if another input cannot be read — a table cell that is not a number, or a test velocity without its loss —, the
window stays open and writes the reason above the buttons. Nothing you typed is lost. **Cancel** always closes.

## 8 Project file

The project is saved in JSON (UTF-8), with the extension `.json` (if only the name is typed in **Save As…**, the
extension is added). Saving is safe: the program first writes a temporary copy in the same folder and only then
replaces the file; if something fails (full disk, folder without permission), the error message appears and the
previous file stays as it was. **New**, **Open…** and closing the program ask before losing unsaved changes: **Save**
(saves and goes on; if you give up the Save As, nothing changes), **Discard** (goes on without saving) or **Cancel**
(goes back) — the system buttons.

On opening, a file that is not a project this version reads is refused with the reason (a newer format, invalid JSON
with line and column, a repeated key, NaN or infinity, text that is not UTF-8) — nothing is read halfway and the open
project stays the same; the error also appears in the Messages panel. The analyses go to the file with the inputs,
the name, the dependencies, the drawing layout and the controls of the Charts tab — the results do not: on opening,
every analysis comes back **Not calculated** and **Recalculate** redoes the calculation. The equations of a CFD setup (Clause 26) and the colour range of each of its
drawings (Clause 24) also go. An analysis whose inputs
cannot be read, or of a type this version does not know, appears in the tree with the reason, the Messages panel
warns, and it stays intact in the file. The file of an earlier version (format 1, with a single erosion case) opens
normally: the case becomes the first analysis, the Messages panel warns, and the file on disk only changes (to format
2) when you save — and then it no longer opens in the earlier versions. **Open…** and **Save As…** start in the
folder of the last project.

The example project shows the format: each analysis has `id` (16 characters in the program; the example uses
readable names, up to 64 characters), `tipo` (`erosao`, `rota`, `riser`, `choke_abertura`, `sonda_inversa`,
`gestao_areia`, `ensaio_material`, `choke_diagnostico`, `cfd`), `nome` (empty = the automatic one), `entradas` and
`depende_de`. An earlier version of the program, which does not know the last five types, opens the file and shows these
analyses as **Unknown type**, intact. A CFD setup with a generated mesh also has `pasta`, its place on the disk (Clause 23): the
mesh, the flow and the erosion do not go in the project file. An erosion analysis with the user-defined material (Clause 10) appears in an earlier
version with the reason why its inputs are not read, also intact; the other erosion analyses are saved as before.

## 9 Language and decimal places

**View → Language**: English, Português or Español. The whole screen changes at once (menus, panels, the window
opened afterwards) and the choice comes back at the next start. The first time, the screen is in English. The
manuals exist in English and in Portuguese.

**View → Decimal places**: from 0 to 10 places (3 the first time) or **All digits (exact value)**. It applies to
every number the screen writes — the tables of the windows and of the Results tab, the Properties panel, the Messages
panel, the legend and the dimensions of the drawings, the texts under the tables and the charts. A number smaller
than the last place (with 3 places, below 0.001) is written in scientific notation, for example 4.134e-04. The EXACT
value is not lost: hover the mouse over the number (the tooltip), or select and copy it (Ctrl+C, or the right button
→ **Copy exact value**); the **Copy** and **Export…** of the Messages panel also carry the exact value. The
calculations and the project file keep the whole number; the boxes where you type the inputs do not follow this choice:
they show the places of the field, or all the digits when the number has more (Clause 7). The decimal separator the
screen writes is always the point, in the three languages (50.000 is fifty, with three places; never fifty thousand).
A window already open keeps the places it opened with. The choice comes back at the next start.

## 10 Erosion analysis

It opens with **Tools → New erosion analysis…**. The calculations follow the calculation reference cited in the
README (the recommended practice for sand erosion, 2015 edition amended in 2021); the method of each component is in
the [technical manual, Clause 12](MANUAL_TECNICO.md#12-components). The **Erosion calculation** window (Figure 3)
has four tabs:

![Figure 3 — The Erosion calculation window with the analysis Erosion 1](../capturas/en/janela_erosao.png)

- **Component**: the component (**Smooth straight pipe**, **Welded joint — flow-facing side**, **Welded joint —
  downstream side**, **Pipe bend**, **Blinded tee**, **Reducer**, **Intrusive erosion probe**, **Flexible pipe
  (interlock carcass)**, **Choke gallery**), the **Target material**, the **Erosive agent**, the **Piping layout** (the
  geometry factor) and the geometry of the chosen component — only the fields it uses appear.
- **User-defined material**, the last option of Target material: it opens a frame on the same tab with the numbers of a
  material that is not in the list.
  - **Material K and n**: **typed here**, or **from a material test analysis of the project** (Clause 18, with
    Figure 35);
  - **Erosion constant K**, **Velocity exponent n** and **Material density**: each one only enters the calculation with
    the **given** mark. A missing number is not filled in: the calculation says which one is missing;
  - **Angle curve F(α)**: **ductile** or **brittle**.

  K is the one at the angle where F(α) = 1. For a ductile material, a K measured at 90° gives an erosion 40 % lower than
  the right one; for a brittle material, a K measured at 30° gives one third of the right one. The program has no way to
  know the angle, and the warning appears in every calculation that uses the user-defined material. K and n are valid for
  the sand of the test; with an agent that is neither quartz sand nor metal chips, the calculation is refused. With metal
  chips, and on the flow-facing side of the weld, a model for steel, a warning asks to check whether the material is a
  steel.
- **The agent and the material**: the reference only gives numbers for steel with the agents other than quartz sand. With a
  material of the list that is not steel, the calculation with any of them is refused, metal chips included.
- **The straight pipe and the downstream side of the weld**: the equation of these two components is that of a steel pipe
  with quartz sand, and uses neither the K of the material nor that of the agent. The Target material stays in sight, and
  the frame with the numbers of the user-defined material does not appear. With another material or another agent the number
  does not change, and a warning says what it is for:
  - with a material of the list that is neither steel nor brittle (the two GRP, HDPE and aluminium), the warning also says
    to which side the number errs, from the loss of the material and that of steel at the velocity of the calculation. Above
    1.6 m/s the four of them lose more thickness than steel: the expected erosion is HIGHER than the one shown;
  - with a brittle material, or with the user-defined material if it is not a steel, the program does not say to which side
    the number errs;
  - with an agent that erodes steel more or less than quartz, the warning says the side in a steel pipe.
- **The bend with a light, slow gas**: the formula discounts the sand that follows the fluid and hits the bend less. With a low-pressure gas it
  makes that discount also with grains that the gas does not turn, and the result can be tens of times below the real one. The number does not
  change, and a warning says by how much the formula divided the erosion. Between the velocity at which it appears and a slightly higher one, the calculated
  erosion can jump tens of times: the jump belongs to the formula, not to the sand. The warning also applies to the carcass of a flexible pipe and to
  the choke gallery, which use the same formula.
- **Fluid**: the mode — **Superficial velocities**, **Mass flow rates** or **Black oil model** — and the
  properties. The properties of an absent phase can stay unticked (the **given** mark); when one of a present phase
  is missing, the calculation says which is missing.
- **Sand**: the size and the density of the particle (unticked, the agent's value applies) and the sand load (kg/s,
  g/s, ton/year, ppmW or ppmV); the total sand mass, if ticked, gives the accumulated loss.
- **Results**: the **Calculate** button. The table shows the loss per ton of sand E_L,m [mm/ton], the annual loss
  E_L,y [mm/year] and the accumulated loss E [mm], and then all the intermediate values with their unit — each
  number with the chosen decimal places (Clause 9) and the exact value of the calculation in the tooltip and in Copy.
  The warnings (a parameter outside the range of application of the model, an angle outside the range of validity,
  the accuracy of the choke gallery model) appear in the Messages panel as **Warning**; the window says how many
  there are. An input that prevents the calculation (e.g. a reducer outlet diameter larger than the inlet one)
  appears in the window itself and in the Messages panel as **Error**, and the table stays empty.
- **Calculate** keeps the inputs in the analysis (for a new analysis, this is when it enters the project); **OK**
  keeps the case without calculating; **Cancel** closes without keeping what was not calculated.
- The results also stay in the Results tab and in the Properties panel while the analysis is **Calculated**.
  Keeping with OK a case different from the calculated one leaves the analysis **Out of date** and clears the
  results and the charts: they only apply to the case that calculated them.

**In the example**: the analysis Erosion 1 is the example of the reference (Table 1). Change the sand load to 0.2
ton/year and press Calculate: the annual loss E_L,y exactly doubles (0.0028791934621093572 mm/year) and the loss per
ton E_L,m does not change (it is per ton of sand; the
[technical manual, 12.1](MANUAL_TECNICO.md#121-common-outputs-and-c_unit), shows the two outputs); Route 1 and Sand
management 1, which depend on it, are **Out of date** until Recalculate.

## 11 Model tab: component drawing

- It shows the component of the selected erosion analysis, dimensioned with the inputs of the case (diameters, bend
  radius, angles, weld bead height, choke gallery dimensions), without the need to calculate. Without a case, the tab
  says how to create one. If the saved inputs of the analysis cannot be read (a file edited by hand, for example), the
  Model and Charts tabs give the reason.
- The dimensioned items are to scale; those without a dimension (straight lengths, for example) are schematic — the
  note at the bottom of the tab says so and what each drawing assumes (e.g. the bend is drawn with a 90° deflection,
  which the bend model does not use; the choke gallery is seen from above).
- The red dot and the red lines mark where the erosion is calculated (the impact point on the outer wall of the bend
  and of the flexible pipe, the blind end of the tee, the walls of the reducer cone, the flank of the weld bead or the
  zone downstream of it, the face of the probe, the body wall around the gallery).
- The table under the drawing lists each quantity of the case with its value and unit. It takes up to 8 rows and 30 % of the height of the
  tab; the rest is seen by scrolling.
- The text of each dimension stays on the outer side of its line, and a line that passes under a text breaks around the letters.
- **3D view**, in the box next to the title (the other choice is the **Dimensioned drawing**): the same component in volume (Figure 4), with the
  dimensions of the analysis. The wall on the side of the viewer does not appear, so that the inside can be seen, and the wall where the calculation gives
  the loss is red. What the analysis does not have is
  schematic, and the note under the drawing says what it is: the length of the straight pipes, the blind leg of the tee, the size of the probe
  element, the weld bead without a given height and the cage of the choke, which appears without its windows.
- **Fit view** fits the drawing to the tab; in the dimensioned drawing, the mouse wheel zooms in and out, and dragging the background moves the
  drawing. While you neither zoom nor move, the drawing refits itself when the window or the panels change size;
  after the wheel, a drag of the background or a key that scrolls the view, your zoom and the centre point of the
  view stay until Fit view (or until another analysis or drawing is chosen). Dragging a text or a dimension line
  does not count. The zoom does not go to the file.
- **Export…** saves the drawing (Clause 21).

![Figure 4 — The 3D view of Erosion 1](../capturas/en/componente_3d.png)

**The mouse and the views in 3D** are the same in every 3D view of the program: that of the component, the route, the riser, the choke, the mesh and the CFD results. Table 2
gives the gestures and the keys. The rotation is free: it stops neither at the top nor at the bottom.

Table 2 — The mouse and the keyboard in the 3D view

| The gesture | What it does |
|---|---|
| Drag with the middle button | rotates about the point of the model under the cursor; off the model, about the middle of the scene |
| Drag with the left button | rotates about the rotation centre, which at the start is the middle of the scene; a click on a point of the model puts it there, and the point goes to the middle of the view; a click off the model undoes it |
| Ctrl + drag | moves |
| Shift + drag | zooms in, upwards, and out, downwards |
| Wheel | zooms in and out, with what is under the cursor staying in place |
| Drag with the right button | marks the region to zoom into |
| Click with the right button | opens the menu of the views |
| 0, 1, 2, 3, 7, 8, 9 on the numeric keypad | the isometric, front, bottom, right, left, top and back views |
| 4 and 6 on the numeric keypad | the previous view and the next one |
| . and 5 on the numeric keypad | keeps the current view in key 0, and undoes that |
| Arrows; Ctrl + arrows | move; rotate 15° at a time |
| F7; H | the whole scene, from the current direction; the view in which it opened |

- **The buttons above the view** (Figure 5) are the starting view, the seven standard views, the previous one, the next one and the **orthographic projection**, in which
  parallel lines stay parallel. The last one opens the mouse choices. In a narrow window, those that do not fit go to the arrow at the end of the bar.
- **Fit view** shows the whole scene without changing the direction from which it is seen.
- **The axes in the corner**: a click on a tip turns that axis to face you, and a click on the ball in the middle gives the isometric view. Z is up; from the front, X goes to the
  right. They also appear in the exported image.
- **View → 3D view** keeps the habit of each person, for every project: **Ctrl + drag moves, Shift + drag zooms** or the other way round; the orthographic projection; and **The place of the cursor
  chooses the rotation axis**, in which the rotation is free near the middle of the view, about the vertical axis by the sides, about the horizontal one by the top and the bottom, and about the
  axis that comes out of the screen elsewhere.

![Figure 5 — The Model tab with the 3D view of Route 1, the buttons of the views and the axes in the corner](../capturas/en/janela_vista_3d.png)

Table 3 gives the nine drawings, with the example cases of the program's validation archive.

Table 3 — The drawings of the nine components

| | |
|---|---|
| ![Smooth straight pipe](../figuras/en/componente_tubo_reto.svg) a) Smooth straight pipe | ![Welded joint — flow-facing](../figuras/en/componente_solda_face.svg) b) Welded joint — flow-facing side |
| ![Welded joint — downstream](../figuras/en/componente_solda_jusante.svg) c) Welded joint — downstream side | ![Pipe bend](../figuras/en/componente_curva.svg) d) Pipe bend (Erosion 1) |
| ![Blinded tee](../figuras/en/componente_te_cego.svg) e) Blinded tee | ![Reducer](../figuras/en/componente_reducao.svg) f) Reducer |
| ![Intrusive probe](../figuras/en/componente_sonda.svg) g) Intrusive erosion probe | ![Flexible pipe](../figuras/en/componente_flexivel.svg) h) Flexible pipe (Erosion 2) |
| ![Choke gallery](../figuras/en/componente_choke_galeria.svg) i) Choke gallery | |

## 12 Charts tab

Choose the chart in **Chart** and press **Draw** (Figure 6): the program calculates the case of the analysis and
draws. Each point of a curve is the same calculation as the erosion window, with all the digits — nothing is
interpolated. The Chart box lists only the charts that work with the analysis selected in the tree: with an erosion
analysis (or none), the four below; with a route, the bars per component and the validation tests (Clause 14); with
a riser, its two, the three case charts and the validation tests (Clause 15); with a choke opening, its two and the
validation tests (Clause 13); with a sand rate from the probe, a sand management analysis or a material test, its own and
the validation tests (Clauses 16 to 18); with a CFD setup, the three of the flow, the three of the erosion, those of the equations, the two of the receding wall and the validation tests (Clauses 24 to 27); with a choke
diagnosis, only the validation tests.

![Figure 6 — The Charts tab with the sensitivity of Erosion 1](../capturas/en/janela_principal_graficos.png)

- **Sensitivity to one input** (Figure 7): choose the input in **Input varied** (those of the flow in the chosen
  mode — superficial velocities, mass flow rates or the black oil ones —, the particle size, the sand load and the
  geometry of the component; only those the case uses), the output in **Result plotted** (loss per ton, annual or
  accumulated), the range in **From** and **To** (at first, from 0.25× to 2× the value of the case) and the **Number of
  points**. The operating point (the value of the case) is marked. A value the calculation refuses is left as a gap in
  the curve, and the chart says how many were refused and why. A point outside a range (the application range of the model
  or the velocities of the material test) stays on the curve, and the text below the chart says how many there are.

  ![Figure 7 — Sensitivity of Erosion 1 to the superficial liquid velocity](../figuras/en/grafico_sensibilidade.svg)

- **Accumulated loss and life** (Figure 8): the accumulated loss E(t) = E_L,y·t up to the **Time span**, the line of
  the **Erosion allowance** and the life until it is consumed (life = allowable thickness / E_L,y). The allowable
  thickness and the time span are data of your project (at first, 3.0 mm and 25 years). If the life is beyond the
  time span, the chart says so.

  ![Figure 8 — Accumulated loss and life of Erosion 1](../figuras/en/grafico_vida.svg)

- **Impact angle function F(α)** (Figure 9): the impact angle function of the target material (ductile or brittle),
  from 0° to 90°, with the α of the case marked. The components whose model does not use F(α) (straight pipe, blinded
  tee, downstream weld) say so in place of the chart.

  ![Figure 9 — F(α) of carbon steel, with the α = 30° of Erosion 1](../figuras/en/grafico_f_alfa.svg)

- **Validation tests** (Figure 10): the program against the measured tests that validate the calculation reference
  (17 tests: bends with gas, with air and with gas and liquid, and the intrusive probe). It does not use the project
  case: it draws even without a case. Horizontal axis: the measured rate (the erosion depth divided by the sand mass
  of the test, exactly); vertical axis: the rate calculated by the program (circles) and the calculation the reference
  prints (hollow squares), in mm/ton, log-log scale, with the line of equality and those of the factor of 2. The text
  below says how many tests are within the factor of 2 and, for each one, the program, the measured value and the
  ratio (the exact value in the tooltip); the tests outside the factor of 2 are marked. Today: 13 of the 17 within the
  factor of 2 ([technical manual, 20.2](MANUAL_TECNICO.md#202-appendix-e-tests)).

  ![Figure 10 — The validation tests](../figuras/en/grafico_validacao.svg)

- The chart toolbar resets the view, zooms, moves and **exports** (Clause 21).
- The controls you change (the input varied, the output, the range, the number of points, the allowable thickness and
  the time span) are kept with the selected analysis and go to the project file (the \* of the title shows there is
  something to save): they come back when the analysis is selected, after recalculating and when the project is
  opened. Each analysis has its own; an analysis with nothing kept opens with the initial values. A kept value that no
  longer applies to the case (the input the component does not have, the range outside the box) goes back to the
  initial one. The chart chosen in Chart is not kept: it follows the selection.

## 13 Minimum choke opening

It opens with **Tools → New minimum choke opening analysis…**. An example guidance for cage chokes: the recommended
minimum opening, in % of the maximum trim Cv, by the sand load and the throttling velocity. Each calculation is an
analysis of the project, like the erosion one. The method is in the
[technical manual, 13.1](MANUAL_TECNICO.md#131-recommended-minimum-opening). Figure 11 shows the window with the
example, after Calculate.

![Figure 11 — The Minimum choke opening window with the example, after Calculate](../capturas/en/janela_choke.png)

- **Pressures and mixture densities**: the **Upstream pressure P1** and the **Downstream pressure P2** [bara] and the
  upstream **ρ1,m** and downstream **ρ2,m** mixture densities [kg/m³]. P1 smaller than P2 is refused in the window
  itself.
- **Sand load**: the **Load unit** (g/s, kg/s or ton/year) and the load. The table is read in g/s: a load in another
  unit is converted exactly (0.1 g/s = 3.1536 ton/year).
- **Calculate** shows the throttling velocity V_c = (4·(P1 − P2)/(ρ1,m + ρ2,m))^0.5 [m/s], with the pressures in Pa,
  the load in g/s and the minimum opening (the exact value in the tooltip and in Copy), and the recommended operating
  range («X % to 100 % of the maximum trim Cv»). The **Guidance table**, below, highlights in blue the cell used.
  Each range of the table includes its lower limit and excludes its upper one; a value on a limit gets the larger
  opening. Above 400 m/s the table gives no opening.
- The warning that the guidance is an example (adjust it to the choke vendor's recommendations) goes to the Messages
  panel. **Calculate** and **OK** keep the inputs in the analysis (and in the file, on saving); **Edit inputs…**
  reopens the window with them; **Cancel** closes without keeping what was not calculated. The result also appears in
  the Results tab and in the Properties panel.
- **In the example**: V_c = (4·(100 − 40)·10⁵ / (300 + 200))^0.5 = 219.089 m/s; the load of 0.05 g/s falls in the
  row «0.01 ≤ sand < 0.1 g/s» of the table and V_c in the column «200 ≤ V_c ≤ 400 m/s»: minimum opening of 20 %,
  recommended range from 20 % to 100 %.
- The **Model** tab, with the analysis selected: in the box next to the title, **Schematic cut** (Figure 12) or **3D
  view** (Figure 13; the same choke, with the body and the cage cut away). It is a SCHEMATIC, not to scale and
  without dimensions: the analysis does not have the choke dimensions; the position of the plug is illustrative and
  does not show the opening. The legend gives the inputs and, after Calculate, V_c, the load in g/s and the minimum
  opening.

  ![Figure 12 — The schematic cut of the cage choke](../figuras/en/choke_corte.svg)

  ![Figure 13 — The 3D view of the cage choke](../capturas/en/choke_3d.png)

- The **Charts** tab: **Choke: minimum opening against V_c** (Figure 14: the steps of the row of the table that
  applies to the load of the case, the recommended range and the operating point; a filled circle says the end belongs
  to the range, a hollow one that it does not; above 400 m/s, the V_c of the case dashed) and **Choke: V_c against
  the pressure drop** (Figure 15: the equation with ρ1,m, ρ2,m and P1 of the case fixed and P2 from P1 to zero; the
  text gives the drop at which V_c reaches 50, 100, 200 and 400 m/s). In a real line ρ2,m changes with P2: the curve
  is the equation with the numbers of the case, not a flow model. The validation tests also appear in the list.

  ![Figure 14 — Minimum opening against V_c](../figuras/en/grafico_choke_abertura.svg)

  ![Figure 15 — V_c against the pressure drop](../figuras/en/grafico_choke_vc.svg)

## 14 Route

It opens with **Tools → New route analysis…**. The production line or the annulus line, node by node, with the
annual loss of each component along the way. Each route is an analysis of the project and depends on ONE erosion
analysis (the **base**): the route appears in the tree under it. Figure 16 shows the whole window with Route 1
calculated; Figure 17 and Figure 18 show the table of the nodes and that of the results up close.

![Figure 16 — The route window with Route 1 (overview)](../capturas/en/janela_rota.png)

![Figure 17 — Detail: the table of the nodes of Route 1](../capturas/en/janela_rota_nos.png)

![Figure 18 — Detail: the table of the results of Route 1, one item per row](../capturas/en/janela_rota_resultados.png)

- **Line**: the production line or the annulus line (the name of the analysis says which). **Base erosion
  analysis**: the erosion analysis from which come, the same for every component of the line, the inner diameter,
  the flow, the sand, the material, the impact layout and the geometry of the weld, of the probe and of the reducer.
  The component of the base itself is not used. The flexible carcass and the choke gallery cannot be a base. Without
  an erosion analysis in the project, the window says how to create one.
- **Nodes (flow from the first to the last)** (Figure 17): x to the east, y to the north, z up, in metres; the flow
  goes from the first node to the last. Between two nodes there is a straight pipe. At each node, the **Component on
  the node**: a bend or a blinded tee at an inner node where the direction changes (the bend asks for **R** in pipe
  diameters); a weld (flow-facing or downstream) or a probe at a node where the direction does not change; a reducer
  only at the last node; or none. A change of direction without a bend or a tee is refused, with the angle in the
  message (even an almost straight one: correct the coordinate). Numbers only with a decimal point, without a
  thousands separator. **Add node**, **Insert node** (above the selected one), **Remove node**. **Reverse flow**
  reverses the order of the nodes: the inlet becomes the outlet; the coordinates, the component and the R of each node
  go together, as typed.
- **Import CSV…**: Clause 20.
- **Calculate** calculates each component with the same calculation as the erosion window, with all the digits: the
  straight pipe of each stretch and the component of each node. The table (Figure 18) shows the loss per ton and the
  annual loss of each item; the text below gives the item with the highest annual loss (or that everything is zero,
  if the base has no sand). The warnings go to the Messages panel. **OK** keeps; **Edit inputs…** reopens;
  **Recalculate** first calculates the base, if it is not calculated.
- The bend model uses only the radius R: the deflection of each node is shown (in degrees), but it does not enter the
  calculation. A line uses a single flow state (that of the base): no hydraulics along the route; for pressure and
  velocity that change, split the line into routes, each with its own base.
- **In the example**: the annual loss of each item, with all the digits, is in Table 4. The weld at node 4 uses the
  default bead angle of 60° (the base gave no other), and the Messages panel warns.

Table 4 — The annual loss of each item of Route 1 (the exact value)

| Item | E_L,y [mm/year] |
|---|---|
| each of the five straight pipes | 9.056714454886218e-06 |
| node 2 — Pipe bend (R = 1.5 D, equal to the base) | 0.0014395967310546786 |
| node 3 — Blinded tee | 0.00044014883179668547 |
| node 4 — Welded joint — flow-facing side | 0.0012168279540126972 |
| node 5 — Intrusive erosion probe | 0.0011586376529026281 |
| node 6 — Reducer (D2 = 0.05 m, 30° cone, the defaults of the base) | 0.03094309860424217 |

- **Model**: in the box next to the title, **Isometric** (Figure 19) or **3D view** (Figure 20). The isometric (the
  horizontal axes at 30°: the size on paper is not the true one; each dimension L is the true 3D length of the pipe)
  has the numbered nodes (the first as «1 (inlet)», the last as «N (outlet)»), a flow arrow at the start of the first
  pipe and another at the end of the last one, the reference axes and each component in the colour of its annual
  loss, from blue (the smallest) to red (the largest) of this route. The legend gives the total length, the
  deflection of each inner node and the annual loss of each item (with more than 8 rows, it scrolls).

  ![Figure 19 — The isometric of Route 1](../figuras/en/rota_isometrico.svg)

- **The 3D view of the route**: the route at true scale, with the pipe at the inner diameter D of the base, each
  component in the colour of its loss (the same colours as the isometric), seen at the start from the same direction as it. The mouse and the standard views are in Clause 11; while you
  neither rotate, move nor zoom, the view refits itself when the window or the panels change size. Each bend is the arc of radius R·D tangent to the two pipes (the node is where
  their centre lines cross); a bend that does not fit with its R between its neighbours is drawn as a corner and the
  note gives the nodes (the calculation uses R as given). The weld and the probe are a collar around the pipe, the
  blinded tee gets its closed side and the reducer is a cone down to D2, all of schematic size. In a long route the
  pipe is too thin to be seen from far away: the centre line, in the same colour, always stays visible. The choice
  (isometric or 3D) stays for the next routes you select.

  ![Figure 20 — The 3D view of Route 1](../capturas/en/rota_3d.png)

- The layout of the route drawing: the number of each node starts on the side that the pipes and the dimensions leave free. In a small
  drawing, or with nodes very close together, two texts can still meet: drag with the mouse the number of a node, the name of an axis or the text of a
  dimension; it stays tied to its point by a dashed line. The line of a dimension is dragged only perpendicular to the
  pipe, and the extension lines stay tied to the ends of the pipe. The nodes are not dragged (the coordinates are
  changed in the table). A click without dragging changes nothing. The layout goes with the project on saving (the
  title gets the `*`), without changing any input or calculation: the analysis stays **Calculated**. It stays the
  same when the language changes. **Reset layout** goes back to the automatic drawing. Dragging the background moves
  the view.
- **Results**: one row per item, in the order of the flow. **Charts**: **Route: loss per component** (Figure 21), the
  bars of the annual loss with the same colours, the item with the highest loss with a thick border and the exact
  numbers below.

  ![Figure 21 — The loss per component of Route 1](../figuras/en/grafico_rota.svg)

- **Properties**: the line, the base, the number of nodes and each node (the coordinates, the component, the R); the
  summary and the annual loss of each node and of each pipe.

## 15 Flexible riser

It opens with **Tools → New flexible riser analysis…**. The flexible pipe riser along its length: the profile, the
radius of curvature at each point and, by choice, the annual loss at each point. Each riser is an analysis of the
project and depends on ONE erosion analysis of a **flexible pipe** (the **base**), under which it appears in the
tree. From the base come the minimum inner diameter of the carcass D, the design minimum bend radius in operation
(MBR), the flow, the sand, the carcass factor and the strip thickness. An erosion analysis of another component
cannot be a base; without any flexible one, the window says how to create it. Figure 22 shows the window with the
example.

![Figure 22 — The riser window with Flexible riser 1](../capturas/en/janela_riser.png)

- **Profile source**: **Points (table or CSV file)** or **Static catenary**.
  - **Points**: x and y horizontal, z up, in metres, from the top to the bottom, at least 3, two in a row never
    equal. The radius at each inner point is that of the circle through it and its two neighbours; the first and the
    last have no radius; in a straight stretch the radius is infinite (∞). **Import CSV…**: Clause 20.
  - **Static catenary**: the **Height of the top above the seabed h**, the **Top angle from the vertical θ** (between
    0° and 90°) and the **Point spacing along the riser Δs**. The riser reaches the flat seabed tangent to it at the
    touchdown point (TDP); the parameter a = h·sin θ/(1 − sin θ) is the smallest radius, at the TDP, and the radius at
    each point is the exact one of the catenary. It has no bending stiffness, current, vessel motion nor dynamics: it
    is a reference profile.
  - Numbers only with a decimal point, without a thousands separator.
- **Use the local radius of the profile in the calculation (instead of the design MBR)**: unticked (the default), the
  calculation uses the **Design MBR of the base**, the conservative value, the same along the whole riser — the result
  is that of the base, and a warning says if the profile has a radius smaller than the MBR (and where). Ticked, each
  point of finite radius is calculated with its radius, and the point of highest annual loss governs; the warnings
  say that the local radius was chosen (the reference asks for the radius in operation, with the dynamics), that the
  catenary is static, whether the smallest radius of the profile is above the MBR (less conservative) and how many
  points are above 50 diameters (outside the range of the model; they are calculated and warned). Points without a
  finite radius have no loss.
- **Cross-section (drawing only)**: the layers from the inside out, each with the thickness in mm you type (**Add
  layer**, **Insert layer**, **Remove layer**). The types are those of the unbonded flexible pipe specification:
  **Carcass**, **Internal pressure sheath**, **Pressure armour**, **Anticollapse sheath**, **Intermediate sheath**,
  **Antiwear layer**, **Tensile armour**, **Antibuckling layer**, **Insulation**, **Outer sheath** and **Outer
  protective layer**. They do not enter the erosion calculation, and no thickness is assumed. The carcass can
  only be the first. **Layer data…** says how each one is made: the strip, the wires, the tapes, the angles (Clause 28).
  - **Product family**: **Not given** (the default), **II — Rough bore pipe** or **III — Rough bore reinforced pipe**
    (the two rough bore families, those with a carcass). With the layer table EMPTY, **Fill typical layers** puts the
    typical stack of the family, without thickness (you type it): II has carcass, internal pressure sheath, two
    tensile armours and outer sheath; III, the same with the pressure armour after the sheath. The optional and
    non-structural ones (insulation, antibuckling, antiwear, outer protective layer) you add.
  - On **Calculate**, the stack is checked and the warnings go to the Messages panel (they never stop the
    calculation): with the family, a type of the typical stack that is missing and the pressure armour in family II;
    with or without the family, an odd number of tensile armours and a layer out of the usual order (e.g. the sheath
    outside an armour). Each warning gives the numbers of the layers. The family appears in the Properties panel and,
    when given, in the legend of the section.
- **Calculate**: the table gives each point (s along from the top, R, and E_L,y when the local radius is the one of
  the calculation); the text below gives the loss that governs and where. The warnings go to the Messages panel.
- **In the example**: with h = 1500 m and θ = 8°, the catenary has a = 242.511 m (the smallest radius, at the TDP),
  1725.553 m of length from the top to the TDP and a horizontal reach X = 645.152 m; with Δs = 50 m there are 36
  points, and the radius at the top is 12520.455 m. With the local radius box unticked, the loss that governs is that
  of the base with the MBR of 2.0 m: 4.134e-04 mm/year. As the smallest radius of the profile (242.511 m) is larger
  than the MBR, no warning of a radius below the MBR appears.
- **Model**: the box next to the title chooses **Profile** (Figure 23), **Cross-section** (Figure 24), **3D view**
  (Figure 25) or, with layers, the two drawings of Clause 28. The profile is the developed view (the accumulated horizontal distance from the top × the height z, at
  the same scale), with the top, the TDP (or the bottom) and the smallest radius marked; on the catenary, the seabed
  and the dimensions h and X. With the local radius, each stretch in the colour of the loss of its lower point. The
  section draws the bore D and the layers to scale, with the names outside the circle tied to the layer. The texts
  and the dimension lines are dragged as in the route; **Reset layout** goes back to the automatic one. The 3D view
  shows the points of the profile in space (x, y, z), at true scale, with the pipe at the outer diameter of the layers
  (or at the D of the base, without layers), the colours of the loss as in the profile, the top, the TDP and the
  smallest radius; on the catenary, the seabed grid in the plane of the TDP. Rotate, move, zoom, Fit view and
  Export… as in the route.

  ![Figure 23 — The profile of Flexible riser 1](../figuras/en/riser_perfil.svg)

  ![Figure 24 — The cross-section of Flexible riser 1 (example dimensions)](../figuras/en/riser_secao.svg)

  ![Figure 25 — The 3D view of Flexible riser 1](../capturas/en/riser_3d.png)

- **Charts**: **Riser: radius of curvature along the riser** (Figure 26: R on a logarithmic scale, the line of the
  design MBR and the smallest radius marked) and **Riser: annual loss along the riser** (Figure 27: with the MBR, a
  single loss; with the local radius, that of each point and the governing one marked). Change the chart and press
  Draw. With the calculated riser selected, the sensitivity, the life and F(α) also work: they use the governing case
  — that of the base with the design MBR, or that of the governing point with its local radius in place of the MBR
  —, given in the first line of the text below the chart. The sensitivity to the MBR then shows the loss against the
  radius of curvature. With the local radius, the other points do not enter these three charts.

  ![Figure 26 — The radius of curvature along Flexible riser 1](../figuras/en/grafico_riser_raio.svg)

  ![Figure 27 — The annual loss along Flexible riser 1](../figuras/en/grafico_riser_perda.svg)

- **Results**: the outputs and the intermediate values of the calculation that governs (that of the base, or that
  of the governing point) and, with the local radius, the annual loss of each point. **Properties**: the base, the
  profile source and its numbers, the calculation radius, the layers, the summary, the smallest radius of the profile
  and the outputs.

## 16 Sand rate from the probe

It opens with **Tools → New sand rate from probe analysis…**. From the thickness loss that an intrusive erosion probe
measured, the analysis deduces how much sand flows in the line. It depends on ONE erosion analysis with the component
**Intrusive erosion probe** (the **base**), under which it appears in the tree. An analysis of another component cannot
be the base; without any probe one, the window says how to create it. The method is in the
[technical manual, 12.7](MANUAL_TECNICO.md#127-intrusive-probe). Figure 28 shows the window with the example.

![Figure 28 — The Sand rate from the erosion probe window with the example](../capturas/en/janela_sonda_inversa.png)

- **Base**: the erosion analysis of the probe. From it come the pipe, the flow, the particle, the material and the probe
  angle. The sand load typed in the base is not used in the calculation: it is only compared with the deduced one.
- **Measured thickness loss**: the probe reading, in mm/year. Zero gives zero sand.
- **Calculate** shows the deduced sand in kg/s, g/s, ton/year and ppmV (the volume concentration, in the actual flow rate
  of the base). The deduced sand is the one that gives exactly the measured loss in the base analysis.
- With a flow velocity below 5 m/s, a warning says that the result should not be used: the sand distribution over the
  pipe section is uncertain. The warnings of the calculation with the deduced sand also appear in the Messages panel.
- The calculation assumes sand evenly distributed over the pipe section. The pipe orientation and the piping upstream of
  the probe can change this: in a horizontal pipe, for example, the sand tends to go to the bottom.
- With the **F(α) = 1** box ticked in the base, a warning: that value is conservative for the erosion, but not here,
  because the same measured loss is explained with less sand. The warning also gives the sand with the F(α) of the curve;
  clear the box in the base analysis. For a steel, with the probe at 90°, the sand comes out 0.6 times that of the curve.
- **Model**: the drawing of the probe of the base, with the note that says which analysis it belongs to. **Results**:
  **Deduced sand** (the four units, the sand typed in the base and the ratio between the two) and **Check: the base with
  the deduced sand** (the whole calculation of the base with that sand: the annual loss must be the measured one).
- **Charts**: **Probe: deduced sand against velocity** (Figure 29): the sand that would give the same measured loss at
  other velocities, from 5 m/s to twice the velocity of the base (or to 10 m/s, if that of the base is below 5 m/s), with
  all flow rates of the base in the same proportion; the operating point marked and the lowest velocity for using the
  probe dashed. Each point is the whole calculation, not an approximate law. A point outside a range stays on the curve, and
  the text below the chart says how many there are. At low velocities, the most common cause is the concentration: the same
  measured loss asks for much more sand there.

  ![Figure 29 — The deduced sand against velocity, for Sand rate from probe 1](../figuras/en/grafico_sonda_curva.svg)

- **In the example**: the probe of Erosion 3 loses 0.01158637652902628 mm per ton of sand; the measured loss of
  0.01 mm/year gives 0.8630826017908121 ton/year (0.027368169767592977 g/s), 8.631 times the sand typed in the base
  (0.1 ton/year).

## 17 Sand management

It opens with **Tools → New sand management analysis…**. The analysis says how much sand per year the line accepts, the
**smaller** of two: the one that uses up the erosion allowance only at the end of the remaining life, and the one that
the installation can handle. It also gives the erosive service class of the flow and checks the answers about the risk
and the safeguards. It depends on ONE erosion analysis (the **base**): use that of the most critical component of the
line. The probe cannot be the base. The method is in the
[technical manual, 10.2](MANUAL_TECNICO.md#102-acceptable-sand-and-sand-management).

The window has two tabs. In **Acceptable sand** (Figure 30):

- **Base**: from it come the component's loss per ton of sand, the flow velocity and the sand produced today.
- **Acceptable erosion**: the **Erosion allowance** [mm] and the **Remaining life** [years]. Both are those of today: the
  allowance that is still left, without the part that erosion has already consumed, and the life that still remains. An
  allowance smaller than 0.5 mm in a piping component of steel, or of a ductile user-defined material (which may be a
  steel), gives a warning. The other warnings depend on the component of
  the base:
  - flexible pipe carcass: an allowance larger than the tolerable erosion of the carcass, the strip thickness times the
    tolerable fraction of the base analysis, gives a warning with both. Without the strip thickness in the base there is
    nothing to check against, and the warning says so. The initial value of the window, 0.5 mm, is that of steel piping:
    with the fraction of 10 %, it exceeds the tolerable one for every strip thinner than 5 mm;
  - choke gallery: the allowance must come from the manufacturer or from a specific integrity criterion;
  - flow-facing side of the weld: the erosion rounds the weld and usually does not limit the line; also check the
    downstream side of the weld and the most critical component.
- **Sand handling capacity**: **Not given** (only erosion is the limit, and a warning says so), **Volume per year**
  [m³/year] or **Volume accumulated between removals** (the volume accepted before removal [m³] and the interval between
  removals [years]). The volume is that of the sand settled in the vessel, saturated with water; the densities of the
  saturated sand and of the water convert the volume into a mass of dry sand. The capacity is the one that belongs to THIS
  line: for a vessel that receives other wells or lines, enter only its share. With the capacity of the whole vessel, the
  acceptable sand of each line would come out too high.
- **Calculate** shows the acceptable sand [ton/year], what limits it (erosion or the capacity), the sand of the base
  analysis and the ratio between the two; above 1, a warning says that the sand is above the acceptable one.

![Figure 30 — The Acceptable sand tab of the Sand management window with the example](../capturas/en/janela_gestao_areia.png)

In **Risk and safeguards** (Figure 31), the **Risk level** without and with the safeguards (**Not assessed**, **Low**,
**Medium**, **High**) and the **Safeguards in use**, one tick for each:

![Figure 31 — The Risk and safeguards tab of the Sand management window with the example](../capturas/en/janela_gestao_risco.png)

- The risk level is YOUR assessment: it depends on the consequences of a failure and on the operator's criteria, which
  the program does not know. The program does not calculate the risk.
- The warnings check whether the answers agree: a risk with the safeguards higher than without them; a risk that goes
  down without any safeguard selected; a medium or high risk (what to do); the most severe service class without the
  continuous measurement of the erosion; and the produced sand without its continuous measurement, which is the premise
  of the acceptable sand.

The other tabs of the main window:

- **Model**: the drawing of the component of the base, with the note that says which analysis it belongs to.
- **Results**: **Acceptable sand** (also the sand each limit accepts, the acceptable annual loss, the life with the sand
  of the base, the velocity, the erosive service class and the erosion potential of the class, relative to class 1),
  **Capacity** (the volume per year and the dry sand per settled volume) and **Risk and safeguards**. The potential is an
  order of magnitude, at the mean velocity of the class, and it does not enter the calculation of the sand. In the reducer,
  the velocity of the class is the downstream one, the higher of the two; in a choke gallery, that of the pipe, not that of
  the gallery.
- **Charts**: **Acceptable sand against velocity** (Figure 32): the sand that erosion accepts, from one quarter to twice
  the velocity of the base, with all flow rates in the same proportion; the sand that the capacity accepts, a straight
  line; the service class limits; and the sand of the base at the operating point. The sand scale is logarithmic. A point
  outside a range (the application range of the model, with the acceptable sand of the point, or that of the velocities of
  the material test) stays on the curve, and the text below the chart says how many there are.

  ![Figure 32 — The acceptable sand against velocity, for Sand management 1](../figuras/en/grafico_gestao_curva.svg)

- **In the example**: the numbers, with all the digits, are in Table 5. Erosion would accept more than the capacity: the
  limit is the sand handling capacity, and the sand of the base uses 1.6 % of the acceptable one. No warning appears: the
  produced sand has its continuous measurement selected, and the risk with the safeguards is low.

Table 5 — Sand management 1 (the exact value)

| Quantity | Value |
|---|---|
| acceptable annual loss: 3 mm in 25 years | 0.12 mm/year |
| sand accepted by erosion | 8.33566771939566 ton/year |
| settled sand volume: 2 m³ every 0.5 year | 4.0 m³/year |
| dry sand per settled volume | 1606.060606060606 kg/m³ |
| sand accepted by the capacity | 6.424242424242424 ton/year |
| acceptable sand | 6.424242424242424 ton/year |
| sand of the base / acceptable | 0.015566037735849058 |
| life with the sand of the base | 2083.916929848915 years |

## 18 Material test

It opens with **Tools → New material test analysis (K and n)…**. The analysis fits the erosion constant K and the velocity
exponent n of a material from an erosion test of it at several impact velocities. It does not depend on another analysis.
The method is in the [technical manual, Clause 14](MANUAL_TECNICO.md#14-erosion-parameters-from-tests). Figure 33 shows
the window with the example.

![Figure 33 — The Material test window with the example](../capturas/en/janela_ensaio_material.png)

- **Test points**: one row per velocity, with the impact velocity **U_p** [m/s] and the loss **E** [kg/kg], the mass the
  material lost divided by the mass of sand that hit it (1 mg/g = 0.001 kg/kg), measured at the angle where F(α) = 1. The
  numbers only with a decimal point, no thousands separator. **Add velocity**, **Insert velocity** (above the selected
  one) and **Remove velocity**. The order of the rows does not change the calculation: the program puts them in ascending
  order. At least two distinct velocities are needed; with fewer than three, a warning.
- **The angle of the test**: for a brittle material, F(α) = 1 at 90°; for a ductile one, close to 35°. For a ductile
  material tested at 90°, n comes out right, but K comes out 40 % lower than the right one, because there F(α) = 0.6: such
  a K would give too little erosion. The program does not know the angle of the test; the erosion analysis that uses this
  K recalls it in a warning, with every ductile material.
- **Comparison**: a material of the program's library, only for comparison.
- **Calculate** shows the fitted n and K and those of the library. The fit **does not change** the material library. Only
  the erosion analyses linked to this test use its K and n.
- The warnings: fewer than three velocities; an n that is zero or negative (the loss does not grow with the velocity);
  and a loss above 1 kg/kg (the unit of the data is probably another one).
- **Results**: **Fit**, **Fitted loss K·U_p^n**, **Measured / fitted loss** (the scatter of the test around the curve),
  **Measured loss / library material** and **Exponent between neighbouring velocities** (their mean is n). **Model**: this
  analysis has no drawing, and the tab says so.
- **Charts**: **Test: loss against impact velocity** (Figure 34), on a log-log scale: the test points, the fitted curve
  and that of the library material, between the lowest and the highest velocity of the test.

  ![Figure 34 — The loss against impact velocity, for Material test 1](../figuras/en/grafico_ensaio_curva.svg)

- **K and n in an erosion analysis**: in the erosion window (Clause 10), choose **User-defined material** and, in
  **Material K and n**, **from a material test analysis of the project**; **Material test** has the list of those of the
  project (Figure 35). The density and the F(α) curve are typed there. The erosion analysis then depends on the test and
  appears under it in the tree: keeping other points in the test with **OK** makes it **Out of date**; **Calculate** in the
  test window, or **Recalculate**, redoes it with the new K and n. Its Properties show the name of the test and, once
  calculated, the two numbers that entered the calculation. The route, the riser, the sand rate from the probe and the
  sand management use the material of the base. While an erosion analysis uses the test, the test cannot be deleted.
- **The warnings in the erosion analysis**: those of the test itself; and the impact velocity of the calculation outside
  the tested velocities, because the loss there is an extrapolation of the fit (each component of the route is checked
  with its own velocity).

  ![Figure 35 — The Erosion calculation window with the user-defined material and the K and n of Material test 1](../capturas/en/janela_erosao_material.png)

- **In the example**: n = 2.4747127470988723 and K = 1.8601132440706026e-09 (m/s)^−n; the three points are in Table 6. The
  exponent between 20 and 50 m/s is 2.440157518479031 and, between 50 and 200 m/s, 2.5092679757187137: the mean of the
  two is n. The pipe bend of Erosion 1 with the material of Figure 35 (a density of 7750 kg/m³, an example number, and the
  ductile curve) gives E_L,m = 0.009598290681588703 mm/ton, with two warnings: the one of the K angle and the one of the
  velocity, because the 15 m/s of the calculation are below the 20 m/s of the test.

Table 6 — The points of Material test 1 (the exact value)

| U_p [m/s] | measured E [kg/kg] | fitted E [kg/kg] | measured / fitted |
|---|---|---|---|
| 20 | 3.1e-06 | 3.0847139649679174e-06 | 1.004955414085611 |
| 50 | 2.9e-05 | 2.9785309116141284e-05 | 0.9736343472857998 |
| 200 | 0.00094 | 0.0009202962379367803 | 1.0214102386285895 |

## 19 Choke failure diagnosis

It opens with **Tools → New choke failure diagnosis…**. You select what you observed in the choke, and the analysis lists
the causes that explain at least one of the selected symptoms, with the typical origins of each one. It does not depend
on another analysis. The method is in the [technical manual, 13.2](MANUAL_TECNICO.md#132-failure-diagnosis). Figure 36
shows the window with the example.

![Figure 36 — The Choke failure diagnosis window with the example](../capturas/en/janela_choke_diagnostico.png)

- **What was observed**: six symptoms — the choke does not open fully; it does not close; flow passes with the choke
  closed; there is less, or more, flow than calculated for the pressure drop; there is a leak to the outside. Select at
  least one. Less and more flow selected together give a warning: they are opposite symptoms.
- **Calculate** lists the causes, the one that explains more symptoms first. «Only as possible» means that the guidance
  table gives that symptom as possible, not as certain, for that cause. This reads a guidance table, it is **not a
  probability**: confirm the cause by inspecting the choke.
- **Results**: **Causes** and, for each cause, what it **Explains**, what it **Does not explain**, what can still be
  checked (**Also check**: its symptoms that you did not select) and the **Typical origins**. When no cause explains all
  the symptoms by itself, a warning says that there may be more than one failure.
- **Model** and **Charts**: this analysis has no drawing and no chart of its own, and the tabs say so.
- **In the example**, with flow with the choke closed and more flow than calculated: the collapse of the cage or of the
  nozzle, the erosion of the plug tip or of the seat and the brittle fracture explain both symptoms; so does the erosion of
  the cage holes, one of them only as possible; the damage to the balance seal or to the moving seal surfaces explains one.
  What separates the first four is what can still be
  checked: with a leak to the outside, the erosion of the seat; if the choke does not open or does not close either, the
  collapse or the fracture.

## 20 CSV files

Three places read CSV; in all three, the separator is `;`, tab or `,`, the point is the decimal mark, without a thousands
separator, and a wrong line is given by its number in the file.

- **Route** (**Import CSV…** in the route window): the header `x, y, z, component, r` in any order (`component` or
  `componente`), and the component by its key: `curva`, `te_cego`, `solda_face`, `solda_jusante`, `sonda`, `reducao`
  (empty = none). The `r` only for the bend, in diameters. The nodes of Route 1 of the example:

  ```csv
  x;y;z;component;r
  0;0;0;;
  10;0;0;curva;1.5
  10;0;6;te_cego;
  10;8;6;solda_face;
  10;15;6;sonda;
  10;20;6;reducao;
  ```

- **Riser from points** (**Import CSV…** in the riser window): the header `x, y, z` in any order; another column
  refuses the file. The points go from the top to the bottom, in metres, z up.
- **Carcass pitch** (**Import the carcass pitch**, in the **Carcass** tab of the CFD setup, Clause 29): the header `s, pitch` in any order. The `s` is the
  distance from the start of the target, in metres, positive in the flow direction, and must grow from one line to the next; the `pitch` is the pitch there, in millimetres.

## 21 Export of drawings, charts and messages

- **2D drawing** (Model tab, **Export…**): PNG (2400 px on the longer side), SVG or PDF (A4 landscape). The texts and
  the arrows of the dimensions come out at the size they have on screen, in proportion to the drawing, and no text is
  cut at the edge; in the SVG the texts remain text (editable in an SVG editor), and the lines have the screen width in
  any SVG reader, Word included.
- **3D view** (Model tab, **Export…** with the 3D view chosen): PNG, the image of the view as it is, with the axes of the corner.
- **Chart** (the chart toolbar, the save icon): PNG, SVG or PDF.
- **Messages** (**Export…** of the panel): a text file with the rows shown (the Show filter applies), with the exact
  values.

## 22 CFD setup

It opens with **Tools → New CFD setup analysis…**. It chooses the point of the line where the erosion is highest (the **hot
spot**) and cuts the geometry around it, with the straight pipe a simulation needs before and after. It is the first step of a
detailed erosion calculation, by computational fluid dynamics (CFD). The second is the mesh (Clause 23), the
third, the flow (Clause 24), and the fourth, the sand and the erosion (Clause 25), in the other tabs of the same window. A fifth, which can almost always be left out, makes the
wall recede with the erosion (Clause 27). Each setup is an
analysis of the project and depends on ONE analysis, the base; it appears in the tree under it.
The method is in the [technical manual, Clause 23](MANUAL_TECNICO_2.md#23-cfd-setup). Figure 37 shows the window with the
example, and Figure 38 its second tab.

![Figure 37 — The CFD setup window with the example, Hot spot tab](../capturas/en/janela_cfd.png)

![Figure 38 — The Lengths tab of the CFD setup window](../capturas/en/janela_cfd_comprimentos.png)

- **Base analysis**: a route, a riser or the erosion analysis of one component. The hot spots, the geometry, the flow and the sand come from it.
  **Calculate** first calculates the base, if it is not calculated.
- **Hot spot**: the list goes from the largest annual loss to the smallest (without a sand rate, from the largest relative
  loss to the smallest). In a route, it has every component and every straight pipe; in a riser, the points of the profile.
  In a riser calculated with the design MBR the loss is the same along the whole line, and the order is that of the bend
  radius of the profile, from the smallest to the largest. **The first of the list (automatic)** follows the base: if another
  point becomes the worst, that one is the target. A chosen point stays chosen; if the base no longer has it, the calculation
  is refused, and no other takes its place. The window shows the first 200; the Results tab has all of them.
- **Bend deflection** (only with the analysis of a single bend or flexible, which does not have it): the angle that the part
  turns, 90° at the start. **Flow direction** (only with a riser): upwards or downwards.
- **Blind leg of the tee, beyond the branch** (only when the base has a blinded tee): its length counted from the mouth of the
  branch to the end, in diameters. The erosion analysis does not have this dimension, and the 1 D at the start is only a starting
  point: use that of the real tee. It holds for every tee of the base.
- **Weld bead height** and **Weld bead angle** (only when the base has a weld): the bead goes all the way round the inside of the
  pipe, rises from the wall at this angle and has this height in the middle; the profile is an arc of a circle. Without «given»
  ticked, the dimensions are those of the erosion analysis. The calculation of the flow-facing side only uses the angle, and
  that of the downstream side, only the height: check the other one. With zero height, the wall is that of the pipe.
- **Upstream of the target**: the length of pipe before the target. Without «given» ticked, it is the larger of two: the
  **Recycling distance** (the inlet of the simulation copies the flow from a plane at that distance from it, until the flow
  stops changing, so that the pipe upstream can be short) with a gap of 2 diameters, because a component right after that plane would
  already disturb what it copies; and the distance the sand, released at rest, needs to catch up with
  the flow. The **Time constants, N** say what catching up means: the velocity difference falls to e^(−N) of its initial
  value; with N = 5, to less than 1 %.
- **Downstream of the target**: without «given» ticked, 10 diameters. It is a starting point: after the simulation, it is
  necessary to check that there is no backflow at the outlet.
- **Target region**: used only for a straight pipe and for a riser point, which have no length of their own. In the others, the
  target is the whole component: the arc of the bend, the mouth of the tee, the cone of the reducer; in a weld, the bead and
  1 diameter of pipe after it; in a probe, the rod; in a choke, the whole body.
- A length given below the minimum is used as you gave it, with a warning. All of them are in inner diameters D of the base.
- **The cut** never passes through the middle of a component, leaves the recycling distance and the gap free at the inlet, with
  no component, and the whole downstream length after the last component; when it has to, it becomes longer, and a warning says by
  how much. Where the line ends before that, the program adds straight pipe, with a warning. A component left out too close to
  the inlet also gives a warning, with the upstream length that brings it in.
- **What is refused**: a route in which the components of two nodes do not fit in the run between them (the drawing of the route
  shows it with a corner; the simulation cannot be of another geometry), a bend radius that is not larger than half of the
  diameter, a reducer at 90°, a weld bead that closes the pipe and a riser profile that folds back on itself. The message says the
  node or the point.
- **Model**: in the box next to the title, **Hot spots** (Figure 39), **Cut geometry** (Figure 40) and **3D view**
  (Figure 41); the other drawings of the box are those of the mesh (Clause 23), of the flow (Clause 24) and of the erosion (Clause 25). In the hot spots, the base appears with each point numbered in the order of the list, in the colour of its annual
  loss, the target in red and, in a wide band, the piece that is cut; **a click on a number makes it the target** and calculates
  the analysis again. Where the numbers do not fit, only some of the points have one. The cut geometry is at true scale, with the
  lengths along the centre line; the dashed blue line across the pipe is the plane from which the inlet copies the flow (in the
  example, 0.2 m before the target). When the line does not fit in one plane, it comes out in isometric projection,
  without the walls. The numbers and the dimensions can be dragged, as in the other drawings (Clause 14), and each target keeps
  its own arrangement. With the analysis of a single component there is no drawing of the hot spots.

  ![Figure 39 — The hot spots of Route 1 and the piece that is cut](../figuras/en/cfd_registro.svg)

  ![Figure 40 — The cut geometry around the reducer at node 6](../figuras/en/cfd_corte.svg)

  ![Figure 41 — The 3D view of the cut geometry](../capturas/en/cfd_3d.png)

- **Probe rod diameter**, **Distance from the wall to the middle of the tip** and **Side where the rod enters** (only when the base has a probe):
  the erosion analysis does not have the dimensions of the rod. Without the diameter, the probe is only a mark on the drawing, and the cut that has it gets no mesh.
  A paragraph at the end of this clause explains the three.
- **Results**: **Target and cut geometry**, **Hot spots, in order** (all of them), **Lengths** (each term, which one decided
  and, for comparison only, the entrance length of a pipe without recycling), **Pieces of the cut geometry**, **Check** (the
  expected place of the impact, the Reynolds numbers and the times of the grain), **Predicted mesh** and **Mesh on disk** (Clause
  23), **Fluid of the simulation** and **Flow on disk** (Clause 24), and **Impact erosion**, one **point** at a time, and the two studies
  (Clause 25). **Charts**: the three of the flow (Clause 24) and the three of the erosion (Clause 25).
- **In the example**, with everything automatic on Route 1: the target is the reducer at node 6. The sand catches up with the
  flow in 0.307 m (0.3070257243130068), less than the 5 D of the recycling with the 2 D gap: the upstream length is 0.7 m. The target is the cone
  of 0.043 m (0.04330127018922192), the downstream length is 1 m, and the total is 1.743 m (1.7433012701892248). Two warnings about the cut: the
  route ends at the reducer, and the 1 m pipe after it was added; and the probe at node 5 was left out, 4.3 m before the inlet,
  closer than the 4.721 m of the entrance length: with 57 D upstream, it enters the cut.

**A probe in the cut.** The probe of the calculation is a rod: a straight cylinder that goes through the pipe wall, with its tip cut by a plane. The tip
face looks against the flow and makes with it the angle of the erosion analysis (Figure 42). The 3D view opens where the rod is, since in the whole line it cannot be seen; the mouse
wheel moves away.

![Figure 42 — The 3D view of the rod of CFD setup 3](../capturas/en/cfd_sonda_3d.png)

- **Probe rod diameter**: that of the manufacturer. Without «given» ticked, the probe has no shape, and the cut gets no mesh.
- **Distance from the wall to the middle of the tip**: how far the rod enters, in pipe diameters. The 0.5 at the start puts the tip on the axis.
- **Side where the rod enters**: an angle round the pipe, counted from the top, clockwise when looking where the fluid goes; in a vertical
  pipe, from the east. In a cut with a tee, the rod only enters in the plane of the tee or at 90° to it.
- A cut has at most one probe, in a straight run. If two would fit, the screen says at which nodes they are, and a shorter length leaves one out.

**A choke.** With the erosion analysis of a choke gallery as the base, the **Choke** tab appears (Figure 43). The erosion analysis has the diameter of the
inlet pipe, the outer radius of the cage, the gap to the body and the height of the gallery. The other dimensions are those of the manufacturer, the program suggests none, and the
missing ones appear with a dash.

![Figure 43 — The Choke tab with CFD setup 4](../capturas/en/janela_cfd_choke.png)

- **Body and outlet**: the height of the gallery (without «given» ticked, that of the erosion analysis), the length of the bore of the cage below the gallery floor, the diameter of the
  outlet pipe (without the tick, that of the bore) and the half angle of the cone between the two, when they differ.
- **Cage and windows**: the inner diameter of the cage and the windows, which are equal round holes, in rows one above the other. The **Angle between the inlet and the centre of a
  window** says whether the jet of the inlet pipe hits a window, with zero, or the wall between two.
- **Plug**: a cylinder that fits closely inside the cage and covers the windows from the top down. The **opening** goes from the lower edge of the first row
  to the edge of the plug: with zero, the choke is closed, and with a little more than the diameter of a window, the first row is fully open.
- Other kinds of trim (windows that are not round, stacked discs, needle and seat) do not fit in this calculation.
- The target is the whole body. The outlet pipe is on the axis of the cage, at 90° to the inlet pipe (Figure 44).
- **The program refuses**, and says the dimension that works: windows too close to each other, to the floor or to the ceiling; a gallery lower than the inlet pipe; a
  bore that is too short; and an opening in which the edge of the plug stops almost at the edge of a window, because the slit does not fit in the mesh.

![Figure 44 — The cut geometry of CFD setup 4, in 3D](../capturas/en/cfd_choke_3d.png)

**A flexible pipe.** With a flexible pipe or a riser as the base, the **Carcass** tab appears, which puts the strips of the carcass in the mesh (Clause 29). Without that, the wall is that of a smooth bore.

## 23 CFD mesh

The mesh divides the cut geometry (Clause 22) into cells, in which the simulation calculates the flow (Clause 24). It belongs to the same
analysis: the inputs are in the **Mesh** tab of the **CFD setup** window (Figure 45), and the generation, in the **Generate** tab
(Figure 48). The program calculates the whole mesh — the place of every point, the numbers and the drawings — without any other
program. To generate it on the disk, it uses the solver installed on the computer, without a terminal. The method is in the
[technical manual, Clause 24](MANUAL_TECNICO_2.md#24-cfd-mesh).

![Figure 45 — The Mesh tab of the CFD setup window with the example](../capturas/en/janela_cfd_malha.png)

- **y⁺ of the first cell**: the distance from the centre of the first cell to the wall, in the scale of the friction, from which its
  height comes. The initial value, 50, lies in the region in which the wall law holds (from 30 up); the screen warns when it leaves it.
  It is an estimate, with the friction of a long smooth pipe at the widest diameter of the cut, where the fluid runs slowest; at the
  narrowest one the y⁺ is larger, and the screen shows both. The real y⁺ only comes from the simulation. With «given» ticked, **Height of the first cell** takes its place, and the y⁺ comes from it.
- **Growth ratio**: the largest ratio between two neighbouring cells, towards the inside of the pipe and along it. Next to a corner of
  the wall, to the mouth of a tee and to the start of a bend the local ratio is larger
  ([technical manual, 24.6](MANUAL_TECNICO_2.md#246-mesh-check)).
- **Number of layers**: how many layers of cells follow the wall. Without «given» ticked, they go on until the cell reaches the size of
  those in the middle of the pipe.
- **Faces on the target wall**: the side of the cells on the target wall, around and along the pipe. With the initial value, 0.033 D,
  three of them fit in the disc of 0.1 D over which the erosion of the hot spot is measured. The number of faces around is the same in
  the whole mesh. **Fine mesh beyond the target** extends this size to both sides. Next to the two mouths of a reducer, the program
  shortens the cells along the pipe down to the height of the first one: the edge is where the sand can wear most.
- **Along the other bends, tees and reducers** and **Along the straight pipe and the riser**: the length of the cells outside the
  target. The program goes from one size to the other without a jump and shortens the cells that would be more than 950 times longer
  than the height of the first one, with a warning: the checker of the solver would fail the mesh.
- **The initial values are a starting point.** A simulation only counts after being compared with that of another, finer mesh.
- **The warning about the grain**: when the first cell and the sand grain are of the same order of magnitude (the ratio between the two
  is below 10), the result may not be physical. The warning says with which y⁺ the cell leaves that range. Compare meshes with
  different heights.
- **Calculate** shows what the mesh will have: the cells, the first height, the layers, the faces, and the estimated memory to generate
  it and to simulate the flow. The program does not limit the size of the mesh by the computer: check the memory before generating it.
- **What has no mesh**: a cut with a probe without the rod diameter, or with two probes; a choke with a missing dimension; a tee in which the direction changes by
  less than 45° or more than 135°; a tee without room for its mesh; and two tees of the same cut with the branches at an angle that is
  not a multiple of 90° from each other. The screen gives the reason, and the cut and the lengths still hold.
- **Around a rod**, the mesh opens for it, with layers next to the rod like those of the pipe wall (Figure 46). It serves a rod of
  0.02 to 0.3 of the pipe diameter, depending on the angle of the tip and on how far it enters: the screen gives the limits of your case.
- **In the choke**, the mesh follows the gallery, each window, the plug and the bore (Figure 47). A narrow gallery, with less than 0.2 of the inlet pipe diameter
  between the cage and the body, can give cells that are too skewed, and the checker refuses them. What solves it is a different size of the cells of the target; if that
  does not, this gallery has no mesh in this program.

![Figure 46 — The mesh of CFD setup 3, cut along the axis](../figuras/en/cfd_sonda_malha_corte.svg)

![Figure 47 — The mesh of CFD setup 4, on the plane of the windows](../figuras/en/cfd_choke_malha_secao.svg)

**The drawings** of the mesh are in the Model tab, in the box next to the title. They come from the same points that go to the solver and
appear before the mesh is generated: **Mesh: cut along the axis** (Figure 49), **Mesh: section** (Figure 50) and **Mesh: wall in 3D**
(Figure 51). The target wall is red in the cut and yellow in the 3D view; the blue arrows of the cut give the
flow direction. Zoom in with the mouse wheel to see the layers near the wall. Figure 52 and Figure 53 show the mesh of a tee: that of the same analysis, with the tee at node 3 as the target.

![Figure 48 — The Generate tab with the mesh of the example ready](../capturas/en/janela_cfd_gerar.png)

![Figure 49 — The mesh of the example, cut along the axis](../figuras/en/cfd_malha_corte.svg)

![Figure 50 — The section of the mesh of the example at the middle of the target](../figuras/en/cfd_malha_secao.svg)

![Figure 51 — The mesh of the example on the wall, in 3D](../capturas/en/cfd_malha_3d.png)

![Figure 52 — The mesh of the tee at node 3, cut along the axis](../figuras/en/cfd_te_malha_corte.svg)

![Figure 53 — The mesh of the tee at node 3 on the wall, in 3D](../capturas/en/cfd_te_malha_3d.png)

**Generate mesh** (in the **Generate** tab) calculates the analysis, if needed, and generates the mesh in the background, in five steps:
write the case files, generate the blocks, put the points in place, check and store.

- The window can be closed meanwhile: the step also appears in the status bar, with the **Stop** button, and the result, in the Messages
  panel. Only one job runs at a time.
- The mesh is only accepted if the checker of the solver passes it and if the cells, the points, the walls and the volume are those the
  program predicted. The previous mesh only goes away when the new one is ready and checked: a failure, or **Stop**, does not touch it.
- **Where it is stored**: next to the project file, in a folder with its name and the ending `_cfd`, with one folder per analysis; or
  under another folder, chosen in the CFD environment. This is why the project must be saved: if it is not, the program first asks
  where to save it. Take the folder along with the project file. **Open folder** shows it.
- **Mesh on disk**, in the tab, in the Properties panel and in the Results, says where it stands: not generated yet; ready, with the
  current inputs; generated with other inputs (generate it again); incomplete; or the folder no longer exists.
- The program does not delete the mesh of an analysis deleted from the project: the Messages panel says where it is. A folder with files
  that are not from the program is not deleted nor overwritten either.

**Tools → CFD environment…** (Figure 54) holds for every project on this computer:

![Figure 54 — The CFD environment window after the test](../capturas/en/janela_cfd_ambiente.png)

- **Solver**: OpenFOAM, in the distribution from www.openfoam.com. The program uses the one that the Windows installer brought (Clause 4.1) or, without it, the
  newest installation that it finds on the computer; **Choose the solver folder…** points to another. On Windows, it also
  needs MS-MPI, from Microsoft. The program was proven with v2606, and warns when the version is another one.
- **Test the solver** generates a small mesh and simulates the flow in it, in a temporary folder, with the same steps as a real
  analysis. Do it once after installing or changing the solver.
- **Case folder**: with the box not ticked, the folder of each project is next to its file. With it, all of them are under the chosen
  folder. The simulations take a lot of space: choose a disk with room to spare.

OpenFOAM® is a registered trademark of OpenCFD Ltd. Erosion Rate is not approved or endorsed by it, nor by Keysight Technologies, which
releases OpenFOAM at www.openfoam.com.

**In the example**, in the analysis **CFD setup 1**, with everything automatic: the mesh has 734976 cells, 96 faces around the pipe and 264 cells along it. The first cell
has 0.184 mm (0.18399599798557578), for a y⁺ of 50 in the 0.1 m pipe, which is 189.308 (189.30758398327885) in the 0.05 m one, and the 8
layers add up to 3.036 mm (3.0357655736246434). One warning: the first cell and the grain, of 0.25 mm, are of the same order of
magnitude; the ratio between the two is 0.736 (0.7359839919423031).

## 24 CFD flow

The simulation computes the flow on the mesh of Clause 23: the velocity, the pressure and the shear stress of the fluid on the wall.
It belongs to the same analysis: the inputs are on the **Flow** tab of the **CFD setup** window (Figure 55), and the simulation, on the
**Simulate** tab (Figure 56). The solver runs by itself, without a terminal, and the program shows the progress while it works. The sand
comes afterwards, in the finished flow (Clause 25). The method is in the
[technical manual, Clause 25](MANUAL_TECNICO_2.md#25-cfd-flow).

![Figure 55 — The Flow tab of the CFD setup window with the example](../capturas/en/janela_cfd_escoamento.png)

- **The fluid** is a single one, the mixture of the base analysis, with its density, viscosity and velocity. With gas and liquid
  together, droplets, films and slugs are not in the simulation. **The density** can be constant or change with pressure and temperature (see
  «A gas that expands», at the end of this clause).
- **Turbulence model**: in the automatic one, the Reynolds number decides between the laminar and the turbulent flow, with the k-ω SST
  model.
- **Wall roughness**: the size of the equivalent sand grain, the one in the roughness tables of commercial pipes. The friction follows
  Colebrook's formula. Zero is a smooth wall.
- **Absolute pressure**: with a constant density it does not change the flow. It is there to warn when the density of the gas would change too
  much. Without the «given» mark, it is that of the base analysis, when it has one; without any, a warning asks for the pressure.
  Given or changed after the simulation, it calls for no other simulation: the check of the density is made again with it.
- **When the simulation ends**: the program looks every 50 iterations, counted from where it starts. It converges when the **Residual of each equation** is below the
  limit and, over the **Window of the monitors**, the pressure drop, the average shear stress on the target wall and the flow rate at the
  outlet vary by less than the **Variation of the monitors**. It also stops at the **Maximum number of iterations**, and then it says that
  it did not converge.
- **Relaxation**: the share of the change that each iteration accepts in the pressure, the velocity and the turbulence. If the simulation
  diverges, or if the residuals go up and down without falling, lower the ones of the pressure and the velocity: it becomes slower and more
  stable.
- **Backflow at the outlet**: if the fluid comes back through the outlet, the outlet is too close to the target. The program lengthens the
  downstream pipe by the value of **Lengthen the outlet by**, generates the mesh again and goes on from the flow it has already computed, up
  to the number of times asked for. The new length becomes that of the analysis, and the Messages panel says so. With zero times, it only
  warns.

**Simulate** calculates the analysis, generates the mesh if it is not ready and solves the flow, in the background.

![Figure 56 — The Simulate tab with the flow of the example converged](../capturas/en/janela_cfd_simular.png)

- **Parallel processes**: without the «given» mark, the program uses the physical cores of this computer, up to the largest number the mesh
  can be divided among. More processes are not always faster: **Measure the best number** runs the first iterations with four numbers of
  them, on a copy of the mesh, and picks the smallest of the fastest ones. Close the other heavy programs first: what they take from the
  processor distorts the measurement. The choice belongs to this computer, not to the project.
- **The progress**: the table gives each criterion, with its current value and the limit, and the bar gives the iteration, the time of each
  one and how much is left, at most. The window can be closed: the progress stays in the status bar, and the Charts tab shows the curves
  growing.
- **Stop** makes the solver save the iteration it is at and end. **Continue** goes on from there, also with another number of processes,
  another criterion or another maximum number of iterations. If the program or the computer crashes halfway, or if the disk fails,
  **Continue** goes on from the last complete save. A simulation that diverges is discarded: the program goes back to what was there before it.
- **Start over** deletes the flow that is on the disk and starts from the beginning, after asking. To keep both, duplicate the analysis
  first.
- Continuing or starting over changes the flow, and an erosion already computed in it (Clause 25) no longer holds: the program asks before
  deleting it.
- **Flow of this analysis** says where it stands: not simulated yet; converged; not converged, because it reached the maximum or was
  stopped; interrupted; or simulated with other inputs (simulate it again). Changing an input that changes the mesh or the fluid takes the
  old result off the screen; changing the relaxation or the criteria does not.
- Only one job runs at a time: the mesh, the measurement or the simulation of one analysis.

**The result** appears when the simulation ends.

- **Results**: the sections **Fluid of the simulation** and **Flow on disk**. The latter has the pressure drop, the highest velocity, the
  shear stress and the y⁺ computed on the target wall, the friction factor in the inlet pipe against that of a long pipe, the density
  change that the pressure would cause and the flow rate that comes back through the outlet. The Properties panel has the main ones.
- **The warnings** of the result come with it: the flow that did not settle by the maximum number of iterations, the friction far from that
  of a long pipe, the y⁺ outside the region where the wall law holds, a density that would change too much, the backflow and a place where
  the fluid gains energy without a pump (Table A.1).
- **Model**: six more drawings in the box. On the section through the axis, **Flow: velocity on the section** (Figure 57) and **Flow:
  pressure on the section** (Figure 58); **Flow: velocity on the cross section** (Figure 59), at the middle of the target; and, in 3D, **wall
  shear stress** (Figure 60), **wall pressure** and **y⁺ on the wall**. The legend gives the lowest and the highest computed value of the drawing; the colours are those of the
  **Colours** button (below). The pressure is the difference from the one at the outlet, without the weight of the fluid column.
- **Charts**: **Flow: residuals** (Figure 62), **Flow: monitors** (Figure 63) and **Flow: wall along the pipe** (Figure 64), the pressure and
  the shear stress averaged around the pipe, from the inlet to the outlet. The first two advance with the simulation.

![Figure 57 — The velocity around the reducer of node 6, on the section through the axis](../capturas/en/cfd_campo_velocidade.png)

![Figure 58 — The pressure on the same section](../capturas/en/cfd_campo_pressao.png)

![Figure 59 — The velocity on the cross section at the middle of the target](../capturas/en/cfd_campo_secao.png)

![Figure 60 — The shear stress of the fluid on the wall, in 3D](../capturas/en/cfd_campo_tensao.png)

**The colours.** The **Colours** button, next to the box of the drawings, holds for every CFD field, in 2D and in 3D, and for the report. Figure 61 shows the cut of Figure 57 in the
other of the two ways.

- **Smooth values**, the choice at the start: the middle of each cell has the value computed in it, and from there the colour goes with no step to the corners, which have the average of the
  cells that meet there. At the wall the velocity is zero. In the section of the exact carcass and in the drawings of the body of a choke, the plane cuts the cells away from their centre: the colour there is that of the
  place where it passes. **One colour per cell** paints each cell with the value computed in it, and lets the mesh be seen.
- **Palette**: **Blue to red**, the one at the start, goes through cyan, green and yellow. **Purple to yellow** can also be read in black and white. **Blue, white, red** suits a value
  that changes sign. The last one is **Grey**.
- **Number of colours**: **Continuous**, 50, 20 or 10. With few colours, the numbers of the legend are where one colour ends and the next one starts.
- **Mesh lines**: draws the cells over the colour.
- **Logarithmic scale** and **Range of values…** belong to each drawing, and are saved with the analysis. The range serves to compare two drawings with the same colours, or to see what
  there is far from a peak: a value outside it has the colour of the nearest end. **Range of the drawing** goes back to the automatic one.

The colours change no result: the tables of results and the charts give the computed values. So do the lowest and the highest value of the legend, except where the plane cuts the cells away from
their centre: with smooth values they are those of what is drawn, with the zero of the wall in the velocity; with one colour per cell, those of the cells.

![Figure 61 — The velocity in the cut of the example, with one colour per cell](../capturas/en/cfd_campo_velocidade_celulas.png)

![Figure 62 — The residuals of the simulation of the example](../figuras/en/grafico_cfd_residuos.svg)

![Figure 63 — The monitors of the simulation of the example](../figuras/en/grafico_cfd_monitores.svg)

![Figure 64 — The pressure and the shear stress on the wall along the pipe of the example](../figuras/en/grafico_cfd_ao_longo.svg)

**What to check before using a result**: that it converged; that the friction factor in the inlet pipe is close to that of a long pipe;
that the y⁺ is in the region where the wall law holds; that there is no backflow; that the fluid gains no energy; and that
another mesh, a finer one, gives almost the same. The program does the first five and warns. For the erosion, the last one is the mesh study, which it also does (Clause 25). For the flow
alone, it is yours: duplicate the analysis, make the **Faces on the target wall** smaller and compare.

**When it does not settle**: the simulation is steady, that is, it looks for a flow that does not change with time, and some have none. In a
tee with a short blind leg, the fluid swings from one side to the other, and changing the relaxation does not make it stop. If **Continue**
does not make the variation of the monitors fall, do not use the numbers: they change from one iteration to the next. The
[technical manual, Clause 25.4](MANUAL_TECNICO_2.md#254-convergence) gives a measured case. Go on to the **In time** tab.

**A flow that changes in time.** When the steady one does not settle, the **In time** tab (Figure 65) goes on from it, now in time, and the sand then travels in the flow that changes. Check **Flow that carries the sand: changes in time**, and **Simulate**.

![Figure 65 — The In time tab with the tee of the example](../capturas/en/janela_cfd_tempo.png)

- **Time is measured in D/U**, what the fluid takes to travel one pipe diameter. The tab says how many seconds that is, how many instants the window has and how much disk it takes.
- **Window in which the sand travels** and **Save the flow every**: the piece of the flow that stays on disk for the sand, and how often it is saved. A longer window gathers more oscillations. The slowest ones can last as long as the fluid takes to go through the geometry, and a short window gives the erosion of one moment, and not the average: a window shorter than that passage gives a warning. In a choke the warning comes out below 300 D/U (Clause 25).
- **Error of the averages**: the simulation ends when the average of the pressure drop and that of the stress on the target are known within this error, the start is over, and a whole window has gone by after it.
- **Start that never counts**: the averages and the window are only looked for after it. A flow can stay almost still for a long time and only then start to swing. It should not be shorter than the time the fluid takes to go through the geometry either, which the tab shows.
- **Advance, at most**: where it stops if that does not happen. **Continue** advances as much again.
- **Largest Courant number** and **Loops in each step**: the smaller the Courant number, the better the calculation follows what changes fast, and the longer it takes. With a single loop, ask for one near 1. Above 20 there is a warning, with any
  fluid: in the thin cells the pressure may fall to values that do not exist, with jets that no fluid makes, and the averages settle all the same.
- **The progress** has the chart of the two monitors from the start, and the light band is the window in which the sand travels. Look at it before you use the result: if the swing
  still grows at the end, make the start that never counts longer and continue. In the first step the pressure has a spike, because the steady simulation is not an
  instant of the flow: it is left off the scale, and the text under the chart says from what to what it goes.

**The result** brings, on **Results**, the section **Flow in time on disk**, with the averages, the error of each and how much they oscillate; on **Charts**, **Flow in time: monitors** (Figure 66); and on **Model**, three drawings of the section through the
axis: the **velocity at an instant**, with a slider that goes from one instant to the next (Figure 67), the **average velocity** and **how much the velocity oscillates** (Figure 68). The colour scale is the same at every instant.

![Figure 66 — The monitors of the tee of the example, in time](../figuras/en/grafico_cfd_no_tempo.svg)

![Figure 67 — The velocity in the tee of the example at an instant](../capturas/en/cfd_tempo_instante.png)

![Figure 68 — How much the velocity oscillates in the tee of the example](../capturas/en/cfd_tempo_oscilacao.png)

**What to check**: that the averages settled; that the window in which the sand travels represents the whole average; that there is no backflow; and that the fluid gains no energy at any instant. The program checks the four and warns. One is yours: a swing
that comes and goes more slowly than everything that was simulated shows in no number. If the chart has a quiet stretch and a restless one, simulate long enough for each to appear several times.

**A gas that expands.** A gas that loses pressure takes more room and travels faster, and the sand goes with it. When the warning that the density would change too much comes out, choose, in **The density**, **Changes with pressure and temperature**. The mesh is
the same, the simulation starts to follow the energy of the fluid, and the sand feels the density of each place.

- **Absolute pressure** and **Temperature** are those at the inlet of the cut. Without the mark «given», those of the base analysis apply, which only the black oil has. The density of the gas at the inlet is still that of the base analysis, and has to be the one
  at that pressure and that temperature. To check it, the table gives the **Molar mass of the gas over the Z factor**: that of a natural gas lies between 10 and 100 kg/kmol, and outside there is a warning.
- **Specific heat** of the gas and of the liquid, at constant pressure: the starting ones are that of methane near room temperature and at low pressure, and that of water. In a dense gas the real one can be much higher. With much liquid, that of the gas hardly
  counts.
- **The flow may not pass.** A gas does not go through a place faster than sound. If the analysis asks for more than fits in the narrowest place, it gives the two flows and does not simulate. If it is the friction that spends the pressure, a warning comes out
  beforehand, and the simulation, which then has no answer, stops and says what pressure the inlet was going to. What solves it is a higher pressure, a lower flow rate or a larger diameter.
- **Relaxation**: that of the pressure and that of the density belong to this fluid, and start low. If the simulation diverges, lower that of the density.
- **The result** also brings, in **Flow on disk**: how much the density changes in the cut, the largest Mach number, the lowest and the highest temperature, the pressure at the outlet and how far that at the inlet ended from the one asked for.
- **In time** works the same way, and the outlet lets the sound go through, which in a cut pipe would go to and fro.

**In a choke**, the flow is always simulated in time: the jets of the windows hit each other inside the bore and do not stay still. The mark of the **In time** tab stays on
and locked. Before that, the program makes some iterations of the steady simulation, only as a starting point.

- The calculation takes long: in the windows the fluid travels several times faster than in the pipe, in small cells, and the time step has to follow both. Start with the
  coarse mesh and with the largest Courant number at 20, twice the starting one; see how long it takes, and only then refine. Do not go above 20, with any fluid.
- **A gas that expands** is common in a choke, where the pressure falls a lot. With the density that changes (above), the program says before simulating whether the flow does not pass through the open
  windows without the gas reaching the speed of sound, and warns when little is missing: the jet narrows after the edge of the window and fills only part of it. If the simulation has to cut the pressure somewhere to go on, a warning says during what part of the time it happened, and the result is of no use.
- **Results** also brings the open area of the windows and the mean velocity in them and in the bore.

**In the example**, the analysis **CFD setup 2** is that tee. The steady simulation does not settle: in the last 100 of its 3000 iterations, the pressure drop still varies by 37 % and the stress on the target by 21 %. In time, the
simulation ended at 150 D/U, which is 1 s of flow. The average pressure drop is 64.2 kPa, with an error of 2.6 %, and it oscillates 17 % about it; the average stress on the target is 183 Pa, with an error of 1.3 %, and it oscillates 7.7 %.
The last iteration of the steady simulation gave 80.1 kPa, 25 % above that average: it was not an instant of the flow, nor the average of them.

In the analysis **CFD setup 1**, the simulation converges at iteration 350. The pressure drop is 703 kPa, and the highest velocity, 93.7 m/s, at the
corner where the cone meets the 0.05 m pipe, in which the average is 60 m/s. On the target wall, the average shear stress is 518 Pa and the
average y⁺ is 87 (from 27 to 188). The friction factor of the inlet pipe, 0.01023, is 8.2 % below that of a long pipe, 0.01114, within the
10 % accepted, and nothing comes back through the outlet. There is one warning: between the highest pressure, at the start of the cone, and
the lowest, at the corner at its end, the density of the mixture, two thirds of which is gas, would change by 9.8 %, above the 4.5 % up to
which a fluid of constant density still serves. The last digits change from one computer to another and with the number of processes.

In that same analysis, with the density that changes, a pressure of 125 bara and 60 °C at the inlet, the simulation also converges at iteration 350. The density changes by 10.8 % in the cut, and the pressure drop
goes up from 703 to 750 kPa: the gas that expands in the cone travels faster, up to 98.8 m/s. The average shear stress on the target wall hardly changes, 521 Pa. The temperature goes from 59.2 to 60.0 °C, because
the liquid holds it, and the highest Mach number is 0.44, at that same corner. The erosion peak (Clause 25) goes from 0.0311 to 0.0296 mm/ton, with statistical errors of 4.6 % and 4.7 %: here the density that changes
weighs less than the chance of the particles. It would weigh more with less pressure at the inlet or with a larger reduction.

## 25 CFD erosion

With the flow of Clause 24 computed, the program releases the sand grains in it, follows each one until it leaves, keeps each impact on the
wall and adds up what the impacts remove. The result is the loss at each place of the wall, and not only at the point that the formulas of
the base analysis predict. It belongs to the same analysis: the inputs are on the **Sand** tab of the **CFD setup** window (Figure 69), and
the calculation, on the **Erosion** tab (Figure 70). The method is in the
[technical manual, Clause 26](MANUAL_TECNICO_2.md#26-sand-and-impact-erosion-in-the-cfd).

![Figure 69 — The Sand tab of the CFD setup window with the example](../capturas/en/janela_cfd_areia.png)

The grain (d50 and density), the sand load and the wall material are those of the base analysis. The inputs of this tab come filled in:

- **Particles per round**: each particle carries the same mass of sand. The minimum is 50000, that of the calculation reference.
- **Maximum number of rounds** and **Statistical error of the peak, down to**: the program releases one round, measures and, if the largest
  value still depends on chance, releases another. It stops when one standard deviation of the peak is below the limit and half of the
  particles give the same peak as all of them.
- **Spread of the diameter**: the grains have different diameters around the d50. Zero makes them all equal.
- **Largest step, as a fraction of a cell**: how far a particle travels at a time.
- **Turbulent dispersion**: the eddies of the flow deflect the grains. Without the mark, they follow only the mean velocity.
- **Position of the component** (only when the base is the analysis of a single component, which does not have one): on which side the ground is. A route
  and a riser already say it.
- **Rebound model**: with what share of its velocity the grain comes back from an impact. **Measured, random (Grant and Tabakoff)**, that of a new analysis, changes with
  the angle of the impact and varies from one impact to the next, as in the tests with sand on metal. **Measured, not random (Forder)** also changes with the angle. With
  **Constant restitutions** two fields appear, one for the direction perpendicular to the wall and another for along it: they start with the values of the
  calculation reference and hold at every impact. An analysis saved before the models existed keeps the constant ones, which were its own.
- **Wall roughness, deviation of its slope**: tilts the wall at random at each impact. Zero is a smooth wall. On unfinished steel 3.7° has been
  measured, and on polished steel, 2.6°. In a long level pipe it matters a great deal: with a smooth wall the sand stays at the bottom, and with a
  rough one the impacts lift it. The [technical manual, Clause 26.10](MANUAL_TECNICO_2.md#2610-validation) has how much that changes.
- Where the sand hits more than once, as in a bend, the erosion depends heavily on the rebound. If you have restitutions measured for your sand and your wall,
  use them. Do not adjust them so that the calculation gives the value of an erosion test: such an adjustment only holds for that test.
- **Diameter of the averaging disc**: the erosion at a point is the average over a disc around it, of 10 % of the pipe diameter or more. Over a
  smaller place, it would depend on a few impacts.
- **Mesh study**: how much each coarser mesh differs from the previous one, in the sizes and in the first cell.

![Figure 70 — The Erosion tab with the calculation of the example done](../capturas/en/janela_cfd_erosao.png)

**Compute the erosion** needs the flow (**Simulate** tab) and runs in the background, with the progress on the tab and in the status bar.

- **With the flow in time on** (**In time** tab, Clause 24), the grains travel in the saved instants of the window, and the calculation needs them ready. Each
  grain starts at an instant of it, and one that reaches the end without having left goes back to the beginning. The results give one more number, the **error of the peak,
  measured between the pieces of the window**: how much the peak changes from one piece of it to another, with the chance of the particles. What goes beyond that chance
  belongs to the flow, and a warning says so: more particles do not take it away; a longer window does.
- **Stop** keeps the rounds that have finished, and **Continue** releases more particles on top of them. **Start over** asks first and deletes
  what is there.
- Changing the averaging disc or the material of the base does not call for another simulation: the impacts are kept, and computing again takes
  seconds. Changing the sand, the rebound, the mesh or the flow does.
- **Erosion of this analysis** says where it stands: not computed; the peak settled; the rounds ended or it was stopped before it settled;
  computed with other inputs (compute it again).
- **Points of highest erosion**: up to five, from the largest to the smallest, at least half a diameter apart. For each one, the table gives the
  loss per tonne and per year, the statistical error, the ratio to the empirical model of the base analysis (only at the points on the target),
  the place, how many impacts fell on the disc, and their average angle and velocity, weighted by what each one removed.
- **Run the mesh study** repeats the whole calculation, from the mesh to the erosion, on two coarser meshes, in folders beside the one of this
  analysis. The table puts the three peaks side by side. When they go towards a single value, the program calculates the uncertainty of the mesh;
  when they do not, it gives the difference between the largest and the smallest. If that difference is within the statistical error, more cells would
  not change the peak, and no warning comes out: for a surer number, ask for more particles. What has finished is not done again: after a stop, the study goes
  on from where it was. With the flow in time on, it also simulates it on each mesh, and takes longer in the same proportion.
- **Save report…** saves a PDF or an HTML page, in a single file: the result, the warnings, the drawings, the charts, what the calculation does
  not include and all the inputs, from the analyses below to the sand.

**The result** is also on the other tabs:

- **Model**: **Erosion: wall map in 3D** (Figure 74), with the colour of the loss on the wall (the **Colours** button, Clause 24) and the points of highest erosion numbered, and
  **Erosion: particle trajectories in 3D** (Figure 75), with the paths of 200 particles in the colour of their velocity.
- **Charts**: **Erosion: along the pipe** (Figure 76), **Erosion: number of particles** (Figure 77) and **Erosion: mesh study** (Figure 78).
  In the first one, the line of the empirical model shows only when it gives up to three times the highest CFD loss; above that, its value goes in the legend.
- **Results** and **Properties**: the numbers of each point and of the two studies.

**In a probe**, what it measures is the average loss on the tip face, and not a peak. **Results** and the **Erosion** tab bring it with its statistical error, next to that of the empirical model, which
is for the same face. The **capture** is the ratio between the particles that hit the face and those it would see if the sand came evenly over the section: below 1, the fluid
turns the grains around the rod. The chart **Erosion: along the pipe** marks the average of the face, and the map shows where the rod and the pipe wear (Figure 71).

![Figure 71 — The erosion map of CFD setup 3](../capturas/en/cfd_sonda_mapa_erosao.png)

**In a choke**, the loss appears by part: the inlet mouth, the body, the outside of the cage, the windows, the plug and the bore. The table **Erosion: each part** and the chart of
the same name (Figure 72) give, for each one, the point that loses most, the average and the impacts. The empirical model of the base analysis is that of the gallery, between the body and the cage: it only compares with those two parts, and in the chart its line passes only by them.
Each point of highest erosion says the part where it is and, in a window, which window and which row. The map shows the body cut in half (Figure 73).

- **A grain may break** when it goes through a choke, and each of the pieces wears less. The calculation does not have that, and a warning reminds you.
- A trim is usually made of a harder material than the pipe. The calculation uses a single material, that of the base analysis, in every part.

![Figure 72 — The erosion of each part of the choke of CFD setup 4](../figuras/en/grafico_cfd_erosao_partes.svg)

![Figure 73 — The erosion map of CFD setup 4](../capturas/en/cfd_choke_mapa_erosao.png)

![Figure 74 — The erosion map of the example](../capturas/en/cfd_mapa_erosao.png)

![Figure 75 — The particle trajectories of the example](../capturas/en/cfd_caminhos.png)

![Figure 76 — The erosion of the example along the pipe](../figuras/en/grafico_cfd_erosao_ao_longo.svg)

![Figure 77 — The peak of the example against the number of particles](../figuras/en/grafico_cfd_erosao_particulas.svg)

![Figure 78 — The peak of the example on the three meshes](../figuras/en/grafico_cfd_erosao_malha.svg)

**What to check before using a result.** The program checks and warns: whether the flow converged, whether the peak settled, whether the mesh
study was run and what it gave, whether the constant restitutions are those of the reference, whether more than half of the peak comes from grains that
had already hit the target, whether the sand reaches the target along the bottom of the pipe, where the sand that slides without hopping wears nothing away in it and the calculation can give several
times less than a test, whether it weighs more than 10 % of the fluid, and whether the peak fell outside the target, where the mesh is coarser. Two things are yours:

- **Compare with a similar test, if there is one.** Even with both studies done, the models of the turbulence, of the rebound and of the
  erosion have errors that no study shows. Against 14 measured tests on bends (technical manual, 26.10), this calculation
  gave from 0.20 to 2.08 times the measured value, with nothing adjusted: 7 within a factor of 2, and 11 with the CFD below the measured value.
- **Look at the CFD beside the empirical model**, and not in its place. Both are wrong by some amount: in the 17
  comparisons with tests of the calculation reference (technical manual, Clause 20), the formulas of the base analysis give from 0.42 to
  2.12 times the measured value. Where the CFD gives less, that alone is no reason to lower a margin.

**In the example**, in the analysis **CFD setup 1**, the peak settles in two rounds, with 400000 particles: 0.0311 mm/ton, with a statistical error of 4.6 %, or 0.00311 mm/year
with the sand of the base. It is on the cone, half a millimetre from its 0.05 m mouth, where 826 impacts fell in the disc, at 4.0° and 49 m/s on average. The tab
gives two warnings. The first: 55 % of the peak comes from particles that had already hit the target, and there the rebound counts as much as the material. The
second: the three meshes give 0.0311, 0.0355 and 0.0366 mm/ton, from the finest to the coarsest, and do not go to a single value. The mouth of this cone is a
sharp edge, and next to such an edge the peak still changes with the mesh, even by more than the 18 % between the three (technical manual, 26.3); a real part has
a radius there, which the analysis does not give. The empirical model of the base gives 0.309 mm/ton, 10 times more. It takes three
quarters of the sand, the grains that would meet the cone in a straight line, to hit it at 30° and 60 m/s; in this fluid, of 333 kg/m³, the
grains turn with the flow and reach the wall almost along it and more slowly, or do not reach it at all. The tests that the program was compared with are
of bends and of a probe, and none tells which of the two numbers is closer in a reducer: without a test, keep the larger one.

In the analysis **CFD setup 3**, the flow converges at iteration 600, and the sand needs two rounds, with 100000 particles. The average over the tip face, which is what the probe measures, is
0.0194 mm/ton, with a statistical error of 2.8 %, or 0.00194 mm/year with the sand of the base. The empirical model gives 0.0116 mm/ton, and the CFD 1.67 times that. Both take into account the fluid, which carries small grains
round the rod, and they disagree on how much. The empirical model cuts the loss to 0.46 of what it would be with no deflection at all; in the CFD the face is hit by 0.78 of the grains that it would meet in a straight line, at 32° instead of 45°, and the loss is 0.76 of that.

In the analysis **CFD setup 4**, the steady flow does not settle: the pressure drop still changes by 26 % at the end, and it only serves as the start. In time, with the starting
discard and window, the averages settle at 150.3 D/U, with a pressure drop of 302 kPa. This analysis takes about 6 hours with 4 processes. The sand settles in one round, with 50000 particles, and the peak is on the
plug, at the edge that lies across the middle of the back window: 0.129 mm/ton, with a statistical error of 3.5 % and 8.4 % between the pieces of the window, or 0.0129 mm/year with the sand of the base. Almost all the
grains that hit there have already hit somewhere else on the target: only 0.4 % of the loss comes from the first impact of each. On the same edge, across the middle of the front window, they come straight in and hit the
side of the plug at 74° and 25 m/s on average: there the loss is 0.080 mm/ton, and 95 % of it comes from the first impact. The point that loses most has 0.097 mm/ton in the bore and 0.044 mm/ton in the
windows; in the body and on the outside of the cage it stays at 0.014 mm/ton (Figure 72). Only with these two parts does the empirical model of the base, that of a gallery, compare; it gives 0.024 mm/ton, and the CFD
gives 0.57 times that there. That formula does not cover the windows, the plug and the bore, and in this choke they are the ones that wear fastest. The dimensions are those of an example, not of a real choke. The tab gives
three warnings. The peak comes from grains that have already hit before, and may depend on the rebound model: here it changes little, and with that of Forder it is 0.125 mm/ton, at the same place. It still changes by 8 % with
the piece of the flow in which the sand travels, more than the 5 % asked for. And the mesh study is missing.

The numbers change a little from one computer to another, within the error of the calculation. In the choke they change much more, because the flow changes slowly and does not repeat itself: the same analysis on another computer gave 0.179 mm/ton, at the same place of the plug and with the same pressure drop, within its error. A window three times
longer, of 300 D/U, gives 0.157 mm/ton, and each third of it gives from 0.134 to 0.188 (technical manual, 26.14). The error between the pieces of the window, of 5 to 8 % with 100 D/U, does not show it. So there is one more warning, which comes out as soon as the setup is calculated and stays in the **Messages**: in a choke, use 300 D/U in **Window in which the sand travels** and at least
350 in **Advance, at most**. Even then, allow for an error of about 10 % in the peak. The example stays at 100 D/U so as not to take more than twice as long.

## 26 CFD equations

A CFD setup keeps the equations that you write with its results: the velocity, the pressure, the wall shear stress, the erosion, the iterations, the time and the constants of the analysis. The program does the calculation at each point and
shows it as it shows the results themselves, in a drawing, in a chart or as a number. The **CFD equations** window (Figure 79) opens with **Tools → CFD equations…** or with the **Equations…** button next to the box of the drawings, with a CFD setup
selected. The method is in the [technical manual, Clause 27](MANUAL_TECNICO_2.md#27-user-equations).

![Figure 79 — The CFD equations window with the example](../capturas/en/janela_equacoes.png)

- **New** opens the list of the ready examples that suit this analysis, from the pressure coefficient to the Stokes number of the sand, and **Empty**. **Duplicate** copies the chosen one, and **Delete** removes it. An analysis keeps up to 50.
- **Name** is what appears in the boxes and in the tables. **Expression** is the calculation. **Unit** is that of the result, such as `kPa`, `mm/year` or `kg/(m^2 s)`; empty, it is the SI one.
- **What an equation can use** is the list of the variables, the functions and the regions of this analysis, with the unit and what each one is. A double click, or **Insert**, puts the name in the expression, where the cursor is.
- Below, the program says whether the equation is right, the unit of the result and **where it appears**; if it is wrong, it says what is missing and marks the place.
- **OK** saves the equations in the analysis. One with an error is saved too, with the reason, to be finished later.

**How to write one**

- The operations are `+`, `-`, `*`, `/` and `^` (or `**`), with parentheses, and the comparisons, `<`, `<=`, `>`, `>=`, `==`, `!=`, `and`, `or` and `not`. The decimal separator is the point.
- The names are the same in every language, and upper and lower case matter: `k` is the turbulence energy, and `K_mat`, the constant of the material.
- A number can carry its unit: `u.mag > 10 [m/s]`. The program checks the units: adding a pressure to a velocity is an error, and not a number.
- A vector, such as the velocity `u`, has the parts `.x`, `.y` and `.z` and the magnitude `.mag`. A drawing shows a number at each point, and not a vector.
- `if(condition, a, b)` gives `a` where the condition is true and `b` elsewhere. `grad`, `div` and `curl` are the derivatives in space. `average`, `minimum`, `maximum` and `integral` turn a region into a number, as in
  `average(tau_w.mag, target)`. `time_average`, `time_std`, `time_minimum` and `time_maximum` do the same with what changes over the iterations or over time.

Table 7 gives the main names, and the list of the window, all of them.

Table 7 — The variables of an equation

| The place | The names |
|---|---|
| In the whole fluid | `u` (velocity), `p` (pressure counted from the outlet), `k`, `omega` and `nut` (turbulence), `rho`; in a compressible fluid, `p_abs` and `T` |
| On the wall | `tau_w` (shear stress), `y_plus`, `n` (normal), `area` and, with the erosion computed, `E_disc`, `E_face`, `E_rate` and `impacts` |
| Position | `x`, `y`, `z`, `vol` |
| Over the iterations | `iter`, `dp` (pressure at the inlet, counted from the outlet), `tau_target` (average shear stress on the target), `flow_in`, `flow_out`, `backflow`, the residuals `res_p`, `res_ux`… |
| Over time | `t`, `dt` and the same monitors |
| Constants of the analysis | `U_m`, `D`, `rho_m`, `mu_m`, `nu_m`, `Re`, `P`, `T_m`, `d_p`, `rho_p`, `m_p`, `rho_t`, `K_mat`, `n_mat`, `g`, `pi`, `e` |

**Where the result appears** follows from what the equation uses, and is not chosen:

- **With a value at each point of the fluid**, in the **Model** tab, in the cut through the axis and in the section of the target (Figure 80); with the flow in time on, also at each instant. **With a value at each point of the wall**, on the wall in 3D. The **Colours** button holds here too.
- **Over the iterations or over time**, in the **Charts** tab (Figure 81).
- **A single number**, in the **Results** tab and in the **Properties** panel, in the **Equations** section.

The calculation of a drawing runs in the background, when asked for, and is kept while the program is open. Where the equation has no value, as in a division by zero, the drawing is left blank, and a face in 3D, grey. The
equations go in the project file and change no calculation: the analysis does not go out of date because of them.

![Figure 80 — The pressure coefficient in the cut of the example, from an equation](../capturas/en/cfd_equacao_corte.png)

![Figure 81 — The pressure drop over the iterations, from an equation](../figuras/en/grafico_cfd_equacao_iteracoes.svg)

**In the example**, the **CFD setup 1** analysis has three: **Cp**, the pressure coefficient, `p/(0.5*rho_m*U_m^2)`; **dp**, the pressure drop in kilopascals; and **St**, the Stokes number of the sand,
`rho_p*d_p^2*U_m/(18*mu_m*D)`, which gives 4.02. Above 1, the grain does not follow the bends of the fluid and hits the wall.

## 27 Wall that recedes with the erosion

The erosion of Clause 25 is that of the design wall, and the life drawn from it assumes that the rate does not change while the wall wears. Almost always this is enough. When the cavity becomes deep compared with the diameter of the pipe, the flow
inside it is no longer the one of before: the sand can hit more or less there, and the worst place can move. This computation follows that. It divides the time into stages; in each one, the wall recedes by what the sand took from it, the program moves the mesh
with it, simulates the flow again and releases the sand again. The method is in the [technical manual, Clause 28](MANUAL_TECNICO_2.md#28-wall-that-recedes-with-the-erosion).

It is off at the start, and **it is expensive**: each stage after the first is a whole simulation. The inputs and the button are in the **Receding wall** tab of the **CFD setup** window (Figure 82).

![Figure 82 — The Receding wall tab with the computation of the example finished](../capturas/en/janela_cfd_recuo.png)

- **Shape of the wall**: the mark **recedes with the erosion** turns the computation on. The erosion of the **Erosion** page is still that of the design wall, and is the first stage.
- **Compute up to**: the time, in years, with the sand rate of the base analysis, always the same.
- **Size of the stages**: by the **Number of stages**, all equal; or by the **Largest recession per stage**, in heights of the first cell of the mesh, with a **Maximum number of stages**.
- **Pipe wall thickness**: optional. With it, the computation ends when the wall is perforated, and gives the time and the place. In a choke, it is that of the body.
- **The computation does not look at the strength of the pipe.** Under pressure, a thin wall may burst before it is perforated: this is checked separately.

**Compute the receding wall** needs the erosion and runs in the background, with the progress on the tab and in the status bar. **Stop** keeps the stages that have finished, and **Continue** starts from the last one. The stages stay in
folders next to the folder of the analysis. Changing the sand, the mesh or the flow, or computing the erosion again, makes this computation no longer valid, and the program asks first.

**The result**

- **On the tab and in Results**, a row for each stage: from when to when, the highest rate and its error, the depth at the end and where. In the summary, the life with the recession and without it, and **How much the depth would change with shorter stages**.
- **Model**: **Receding wall: depth in 3D** (Figure 83), with the worn shape at the scale of the drawing and a bar that goes from one stage to the next; and the cavity cut **along the flow** (Figure 84) and **across the flow**, with the design wall in
  black, the worn one in red and, with the thickness given, the outer face.
- **Charts**: **depth over time** (Figure 85), next to the one there would be without the recession, and **along the pipe** (Figure 86), at the end of the stages.

![Figure 83 — The worn wall of the example in 3D, with the colour of the depth](../capturas/en/cfd_recuo_parede_gasta.png)

![Figure 84 — The cavity of the example cut along the flow](../figuras/en/cfd_recuo_cova_ao_longo.svg)

![Figure 85 — The depth of the example over time](../figuras/en/grafico_cfd_recuo_no_tempo.svg)

![Figure 86 — The depth of the example along the pipe](../figuras/en/grafico_cfd_recuo_ao_longo.svg)

**When the computation ends**: at the time asked for; when the wall is perforated; when a part inside the flow, such as the rod of a probe, is worn through from one side to the other; at the maximum number of stages; or when the mesh no longer follows the cavity. In this last case, the
program gives the reason and the time it reached, and the finished stages stay: with smaller cells at the target, or shorter stages, it goes further.

**What to check**: that each stage converged and settled; that shorter stages would not change the depth by more than 10 %; and that the mesh shows the whole cavity. The program checks the three and warns. What it does not know is whether the sand rate will be the same
in all those years.

**In the example**, the **CFD setup 5** analysis is a bend in a gas line, with 5 tonnes of sand per year and a 6 mm wall. With four stages of 5 years, the cavity reaches 3.47 mm in 20 years, just after the
end of the bend: 18 % more than the 2.94 mm of the rate of the design wall, 0.147 mm/year. At the place where it ends deepest, the rate goes from 0.123 mm/year in the first stage to 0.264 in the last. The program warns that with shorter stages the depth would change by about
16 %, more than the 10 % accepted. The empirical model, with 0.487 mm/year at the target, would give 9.74 mm in the same time, and the wall perforated in 12.3 years.

## 28 Data of the layers of the flexible pipe

In the riser window (Clause 15), each layer has a type and a thickness. With a row of the table selected, **Layer data…** opens the window that says how the layer is made (Figure 87): the strip of the carcass, the wires, the shaped wires, the tapes, and the
angle, the direction and the material of each one. The method is in the [technical manual, Clause 29](MANUAL_TECNICO_2.md#29-layers-of-the-flexible-pipe).

![Figure 87 — The Layer data window with the carcass of Flexible riser 1](../capturas/en/janela_camada.png)

- **No value is suggested.** The dimensions are the manufacturer's. A blank field is missing data: the layer is kept all the same, the window says which one is missing, and only calculates what it already can. The **Data** column of the riser table shows
  where each layer stands.
- **The data do not change the erosion of the calculation reference.** They serve the drawings, the calculations of this window and, those of the carcass, the exact mesh of the CFD (Clause 29).
- **Interlocked strip** (carcass): the thickness and the width of the strip, the pitch, the number of strips side by side, the nominal, the smallest and the largest gap, the radii of the folds, the angle of the web, the direction of the helix and the face
  that looks at the flow. The dimensions are those of the section normal to the strip.
- **Extruded sheath** (pressure sheath, outer sheaths, insulation): the material, and the sublayers when there is more than one.
- **Wound shaped wires** (pressure armour): the shape of the profile, Z, C, T or rectangular, how many go side by side, the width, the thickness of the flanges, the angle or the lead of one turn, the gap and the direction.
- **Wound wires** (tensile armour): how many wires, the width of one, the angle or the lead, and the direction. Two consecutive armours to the same side give a warning, because they are usually crossed.
- **Wound tapes** (antiwear and antibuckling, the aramid ones among them): how many side by side, the width, the thickness and the overlap of a tape; each ply with its own angle and direction; and the construction of the fabric, with the angle of the
  fibres to the axis of the tape.
- **All angles are measured from the axis of the pipe**: 90° is a ring. When two data give the same angle, such as the angle and the lead, they must agree within 0.1°; if they do not, the layer is refused, with the two numbers.
- **Calculated from these data**, at the bottom, changes as you type: the angle, the lead, the space between two neighbours, how much of the turn they fill, the overlap, the direction of the fibres and, in the carcass, the dimensions of the profile.

**The drawings.** With the data, the **Cross-section** (Figure 24) shows each wire, profile and tape in its place. The box next to the title gets two more drawings: **Cut through the layers** (Figure 88), the wall of the pipe cut along the axis, and
**Layers in 3D** (Figure 89), the pipe peeled back, with each layer ending before the one inside it. A layer with missing data appears with its thickness only. For a C or T profile, the space that it takes is shown, because the layer does not have the
dimensions of its shape.

![Figure 88 — The layers of Flexible riser 1 cut along the pipe](../figuras/en/riser_corte.svg)

![Figure 89 — The layers of Flexible riser 1 in 3D](../capturas/en/riser_camadas3d.png)

**In the example**, all the dimensions are example numbers, and not those of a manufacturer. The pipe has 150 mm inside and 242 mm outside.
The carcass strip makes 88.142° with the axis, the grooves are 6.000 mm deep, and with the hook against the web the gap is 1.142 mm. The Z profiles make 88.040° and overlap each other by 5.006 mm. In the tensile armours, the 41 wires of the inner one
fill 95.592 % of the turn and the 44 of the outer one, 96.325 %: between a wire and its neighbour there are 0.553 mm and 0.458 mm left.

## 29 Exact carcass in the CFD

In a CFD analysis (Clause 22) with a flexible pipe as the base, the wall of the mesh is, at the start, that of a smooth bore with the smallest inner diameter of the carcass, and a warning says so. The **Carcass** tab (Figure 90) puts the interlocked
strips in its place, with the shape they have: the hook, the inner face, the web and the groove between one strip and the next, as a helix, along the curved centreline of the pipe. The method is in the
[technical manual, Clause 30](MANUAL_TECNICO_2.md#30-exact-carcass-in-the-cfd-mesh).

![Figure 90 — The Carcass tab of the CFD setup window with CFD setup 6](../capturas/en/janela_cfd_carcaca.png)

- **Mesh the exact carcass** turns it on. It **is expensive**: the mesh has millions of cells, and the simulation takes hours. It is worth it when what you want to know is the erosion of the edge of the strip.
- **Thickness of the carcass layer** and **Strip data**: those of the **Layer data** window (Clause 28). When the base is a riser that already has the carcass layer, the ones there are used, and these fields disappear.
- **Side of the faces on the strips**: in degrees of the hook arc. The 15° at the start put six faces in the quarter of a turn that receives the flow.
- **Erosion disc on the strip**: the erosion of a point is the average over a disc around it. The usual one, one tenth of the pipe diameter wide, is as wide as a whole strip and mixes its edge with the wall beside it. Without «given» ticked, the disc
  covers only the bend of the strip that receives the flow. The usual one, that of the **Sand** tab, still serves for the geometry factor.
- **The pitch along the pipe**: the table is optional. Without it, the pitch of the strip is used in the whole cut. With it, the pitch is that of the manufacturer, or that of a structural analysis made elsewhere, at some places; between two of them it
  changes in a straight line. **Import the carcass pitch** reads a CSV file with the columns `s`, in metres, and `pitch`, in millimetres (Clause 20).
- **The bend opens and closes the gaps.** Each strip is rigid and follows the pipe: the gap grows on the extrados and shrinks on the intrados. The program checks the gap all around the pipe and along the whole cut, and refuses the mesh when it leaves
  what the interlock allows, with the place and the gap. This is geometry, not an analysis of the forces in the layers.
- **The number of layers at the wall** comes from the gap between strips, and the one asked for in the **Mesh** tab is not used; a warning says so.
- **What is refused**, besides the gap: a grain that does not go through the groove, a cut too short for one turn of the carcass, and a mesh with more than 20 million wall faces. The receding wall (Clause 27) is not calculated with the exact carcass.

**The drawings.** The cut along the axis opens at the target, and the mouse wheel zooms in to the cells inside the grooves (Figure 91); with the flow simulated, the fields appear in colour in it (Figure 92) and in the section
(Figure 93). The 3D view of the wall is open from the inside, without the half that would be in front (Figure 94, already zoomed in on the peak).

**How to read the section.** The plane of the section crosses the helix of the strip: going round the drawing is moving along its profile, and with a single strip one whole turn is one pitch of the carcass. That is why the groove is not a ring: it opens on
one side of the pipe, closes on the other, and where the strip comes round there is a step, which is the bend of the hook. The groove ends in a thin tip, behind the hook.

The red line is the exact wall of the target, and in grey is the metal of the strip, in the section and in the cut along the axis. The metal is not in the mesh and enters no calculation: it is there to make the drawing readable. The arms of the hooks appear only
when the width of the strip is given. Near the two ends of the cut, where the wall goes from the smooth bore to the carcass, the metal does not appear.

![Figure 91 — The mesh of CFD setup 6, cut along the axis, around two strips](../capturas/en/cfd_carcaca_malha_corte.png)

![Figure 92 — The velocity in CFD setup 6, cut along the axis](../capturas/en/cfd_carcaca_campo_velocidade.png)

![Figure 93 — The velocity on the section at the middle of the target of CFD setup 6, with the metal of the strip](../capturas/en/cfd_carcaca_campo_secao.png)

![Figure 94 — The erosion on the strips of CFD setup 6, around point 1](../capturas/en/cfd_carcaca_mapa_erosao.png)

**The results**

- **Check**: the smallest and the largest pitch in the cut, the smallest and the largest gap, the depth of the groove and how many strips there are in the target.
- **Flow**: the friction factor of the carcass, from the pressure drop between two strips of the stretch before the target, next to that of a pipe with the rule-of-thumb roughness, the inner diameter divided by 250. The difference is not an error: the
  rule is the same for any shape of strip. The y⁺ is that of the inner face of the strips.
- **Erosion**: the part of the strip where each point of highest erosion is and, in **Erosion: each part** (Figure 95), the loss in each one: the **hook**, the **inner face**, the **bend to the web**, the **web** and the **groove bottom**.
- **The geometry factor of the carcass by CFD**: the erosion analysis of a flexible pipe is the bend model times a factor, of at least 2, for the edge of the strip. The program divides the highest erosion of the CFD on the strips of the target by the model without that factor.
  The number depends on the disc over which the erosion is measured, because the erosion gathers at the edge of the strip, and so there are two: **that of the disc of one tenth of the diameter** is the one to compare with the bend model and with the factor of the erosion analysis; that of the small disc of the strip says how much the edge loses. Both also carry the difference between the CFD and the bend model in a smooth bore; to separate it, make another CFD analysis of the same pipe without the exact carcass.
- **The point of highest erosion can fall on a strip just after the target**, because the carcass runs along the whole cut. A warning says so: the loss in each part and the two factors count the target only.
- **With the small disc of the strip few grains fall in each place.** If the peak does not settle, increase the particles per round in the **Sand** tab.
- **The report** (Clause 25) carries, besides the whole map, the map around point 1: with the whole target in the figure, each strip is a thin line.

![Figure 95 — The erosion on each part of the strip in CFD setup 6](../figuras/en/grafico_cfd_carcaca_partes.svg)

**In the example**, the gap goes from 2.501 to 3.499 mm, and the friction factor from the pressure drop is 0.0347, against 0.0284 from the rule of thumb. The peak is on the rounded edge of the hook, 0.7 mm after the end of the pipe bend: 0.772 mm/ton, with an error of 4.3 %, over the 1.837 mm disc of the strip. Of it, 98 % is from grains that had already hit the target: it depends on the rebound model, and the program warns about it. With that of Forder the peak goes to 1.001 mm/ton.
In the target it is 0.756 mm/ton over that disc and, over that of one tenth of the diameter, 0.315, 2.56 times the 0.123 that the bend model gives without the factor: that is the number to put beside the 2 of the erosion analysis. With the rebound of Forder, it is 3.16 times. The same CFD with a smooth bore gives 0.129 mm/ton.

## Annex A (informative) Warnings and errors

Every warning (**Warning**: the calculation goes on) and every error (**Error**: the calculation stops, or the file
does not open) the program can write, by internal key, in the order of the keys, is in Table A.1. The fields in
braces (`{valor}`, `{nome}`…) are replaced by the numbers and names of the case. The table is generated from the
program itself (`scripts/manual_figuras.py mensagens --lingua en`) and the test `tests/unit/test_manuais.py` checks
that it is the one of the screen texts.

*Table generated by `python scripts/manual_figuras.py mensagens --lingua en`: do not edit by hand.*

Table A.1 — The warnings and errors on screen, by key

| Key | Text on screen |
|---|---|
| `aviso.agente_so_aco_usuario` | For {agente}, there is guidance on steel only: check that the user-defined material is a steel. |
| `aviso.camada.espessura_fitas` | The thickness of layer {camada} ({espessura} mm) is not that of its tapes, which go from {minimo} mm, with one in each ply, to {maximo} mm, with the turns stacked. |
| `aviso.camada.mesmo_sentido` | The tensile armours of layers {dentro} and {fora} are wound the same way. They usually go crossed, so that tension does not twist the pipe: check the direction. |
| `aviso.camada.recusada` | The data of layer {camada} do not agree, and it was drawn with its thickness only. {erro} |
| `aviso.camada.tira_base` | The carcass strip is {tira} mm thick in the data of layer {camada} and {base} mm in the base erosion analysis, which gives the tolerable erosion. Check which one is right. |
| `aviso.cfd.alem_da_curva` | The impact angle of the model ({alfa}°) is larger than the deflection of the bend: a particle that goes straight passes the bend and hits the pipe after it. The place of the impact was put at the end of the bend. |
| `aviso.cfd.areia_carga` | The sand weighs {parte} % of the fluid. With this load the grains also hit one another, and the calculation does not include that: its peak tends to come out higher than the real one. |
| `aviso.cfd.areia_dentro` | {n} particles ({parte} %) had not left the pipe at the end of the calculation. The impacts they would make are not in the erosion. |
| `aviso.cfd.areia_escoamento` | The flow in which the particles travelled did not converge: the erosion is worth as much as it is. Continue the flow simulation and compute the erosion again. |
| `aviso.cfd.areia_nao_assentou` | The erosion peak did not settle: with {n} particles, its statistical error is {erro} %, and the limit is {maximo} %; or half of the particles still give another peak. Continue the calculation. |
| `aviso.cfd.areia_no_fundo` | {parte} % of the particles reach the target along the bottom of the pipe, at {v} m/s, with the fluid at {u} m/s. What they wear away there depends on how much the rebound lifts them from the wall, and sand that only scrapes does not count in the erosion: the calculation can give several times less than a test. Compare it with that of the empirical model, with another rebound model and with the roughness of your wall. |
| `aviso.cfd.atrito` | The friction factor computed in the inlet pipe ({calculado}) is {desvio} % away from the one of a long pipe ({tubo}), more than the {maximo} % accepted: the mesh near the wall is not suitable, or the calculation has not converged yet. |
| `aviso.cfd.carcaca_camadas` | With the exact carcass, the number of layers at the wall comes from the gap between strips, and the {n} asked for are not used. |
| `aviso.cfd.choke_janela` | The window in which the sand travels lasts {janela} D/U. In a choke the flow changes slowly: in the one of the example project, the erosion peak of one window of 100 D/U was almost 1.5 times that of another, more than the error between the pieces of a window says. Use one of {longa} D/U, on the In time page. Even then the peak can be off by about 10 %. |
| `aviso.cfd.choke_quebra` | A grain that goes through a choke may break, and each piece wears less. The calculation does not include this: each grain crosses the whole cut with its size at the inlet. |
| `aviso.cfd.compressivel_sem_gas` | The fluid of the base analysis has no gas: its density does not change, and the simulation treats it as constant. |
| `aviso.cfd.densidade` | The computed pressure difference would change the density of the fluid by {valor} %, more than the {maximo} % accepted: the simulation treats it as constant. The Flow page has the option in which it changes. |
| `aviso.cfd.disco_na_haste` | The averaging disc ({disco} mm) is wider than the probe rod ({haste} mm): the peak joins walls from both sides of it and may come out lower. The average on the tip face does not depend on the disc. |
| `aviso.cfd.disco_na_tira` | The erosion disc is {disco} mm wide, and the bend of the strip that faces the flow fits in one of {volta} mm: the average also takes the wall beside it, and the peak comes out below what it is there. |
| `aviso.cfd.energia` | At one place of the mesh, the fluid has {vezes} times the energy with which it came in, at {velocidade} m/s. Without a pump, no fluid gains it: it is an error of the simulation, and the flow and the erosion near that place are not to be trusted. See whether it converged; if so, refine the mesh, on the Mesh page, and simulate again. |
| `aviso.cfd.estudo_malha_nao_inteiro` | In the mesh study, the flow did not converge or the peak did not settle on mesh(es) {malhas}, counted from the finest: the comparison is worth less. |
| `aviso.cfd.estudo_malha_parcial` | The mesh study is unfinished, with {n} of the three mesh(es). |
| `aviso.cfd.extensao_jusante` | The line ends before the outlet of the cut: {valor} m of straight pipe were added after it. |
| `aviso.cfd.extensao_montante` | The line starts after the inlet of the cut: {valor} m of straight pipe were added before it. |
| `aviso.cfd.fora_perto` | {componente} (node {n}) was left out, {distancia} m before the inlet, closer than the entrance length of a turbulent flow ({l_h} m). The inlet gives the flow of a long straight pipe, without the disturbance of that component. With {traz} D upstream, it enters the cut. |
| `aviso.cfd.isolado` | The base is a single component: what comes before and after it in the line is not known. The cut uses straight pipe on both sides. |
| `aviso.cfd.janela_curta` | The peak changes by about {erro} % with the stretch of the flow in time in which the particles travel, more than the {maximo} % asked for. More particles do not change this: make the window longer, on the In time page, continue the simulation and calculate the erosion again. |
| `aviso.cfd.jusante_alongado` | The cut is {mais} m longer downstream: no component can be cut in the middle, and the last one needs the whole downstream length after it. |
| `aviso.cfd.jusante_curto` | The downstream length given ({valor} m) is below the minimum ({minimo} m): the outlet may disturb the flow in the target. |
| `aviso.cfd.laminar_re_alto` | The Reynolds number reaches {re} and the chosen model is the laminar one: above {maximo} the flow in a pipe is no longer laminar. |
| `aviso.cfd.mach` | The Mach number of the mixture reaches {mach}, above {maximo}: the density of the fluid changes along the flow, and the simulation treats it as constant. The Flow page has the option in which it changes. |
| `aviso.cfd.malha_64_bits` | The mesh has {n} million cells: it only opens in a solver with 64-bit indices. |
| `aviso.cfd.malha_aspecto` | The cells were shortened along the pipe: on the wall they are at most {maior} mm long, {razao} times the height of the first one. If they were longer, the solver checker would reject the mesh. |
| `aviso.cfd.malha_aspecto_volta` | The wall faces measure up to {face} mm around the pipe, {razao} times the height of the first cell, and the checker does not flag it. Above {maximo} times the result may be unphysical: reduce the target faces or increase the first cell. |
| `aviso.cfd.malha_grao` | The first cell ({h} µm) and the grain ({d} µm) are of the same order of magnitude: the ratio is {razao}. The result may then be unphysical. The cell leaves this range with y⁺ above {acima} or below {abaixo}. Compare meshes with different heights. |
| `aviso.cfd.malha_grao_sem_teto` | The first cell ({h} µm) and the grain ({d} µm) are of the same order of magnitude: the ratio is {razao}. The result may then be unphysical. The cell would only leave this range with y⁺ above {acima}, beyond the end of the logarithmic region ({teto}), or below {abaixo}. Compare meshes with different heights. |
| `aviso.cfd.malha_grao_sem_y` | The first cell ({h} µm) and the grain ({d} µm) are of the same order of magnitude: the ratio is {razao}. The result may then be unphysical. Compare meshes with different heights. |
| `aviso.cfd.malha_lisa` | The mesh is that of a smooth bore with the inner diameter D: the carcass waves of the flexible pipe are not in it. |
| `aviso.cfd.malha_nao_converge` | The mesh study does not show the peak going to a value: the difference between the meshes is {dispersao} %. Refine the mesh and repeat it, or take that difference as the uncertainty. |
| `aviso.cfd.malha_re_alto` | The Reynolds number ({re}) is above {maximo}, the largest in the tests of the friction correlation: the y⁺ is an extrapolation. |
| `aviso.cfd.malha_sem_log` | In this flow the logarithmic region ends at y⁺ = {teto}, before {minimo}, where it starts: no first cell suits the wall law. |
| `aviso.cfd.malha_simetria` | The bends of the cut are not all in the same plane: the mesh is symmetric about the plane of the target bend and is rotated by up to {angulo}° relative to that of another one. |
| `aviso.cfd.malha_simetria_te` | A tee and a bend of the cut are not in the same plane: the mesh is symmetric about the plane of the tee and is rotated by up to {angulo}° relative to that of the bend. |
| `aviso.cfd.malha_y_alto` | The y⁺ of the first cell ({valor}) is above {teto}: at the narrowest place the logarithmic region ends before it, and the wall law does not hold. |
| `aviso.cfd.malha_y_baixo` | The y⁺ of the first cell ({valor}) is below {minimo}: it lies before the logarithmic region, where the wall law does not hold. |
| `aviso.cfd.massa_molar` | With this pressure and this temperature, the gas density of the base analysis gives a molar mass over the compressibility factor of {valor} kg/kmol. In a natural gas it lies between {minimo} and {maximo}: check the pressure, the temperature and the gas density. |
| `aviso.cfd.montante_alongado` | The cut is {mais} m longer upstream: no component can be cut in the middle, and the recycling needs {reto} m of straight pipe at the inlet, with no component. |
| `aviso.cfd.montante_curto` | The upstream length given ({valor} m) is below the minimum ({minimo} m): the flow or the sand may reach the target before they are settled. |
| `aviso.cfd.nao_assentou` | The flow did not settle: over the last {janela} iterations, the pressure drop still varied by {pressao} % and the average shear stress on the target by {tensao} %. The numbers and the drawings are those of the last iteration, and the next one would give others. Continue the simulation. If the variation does not fall, the flow itself may oscillate, as in a tee with a short blind leg, and a steady simulation does not represent it. |
| `aviso.cfd.perto_do_som` | The Mach number reaches {mach} with the wall friction alone, and at that place the flow rate could grow by {folga} % at most. Bends, tees and corners use up part of that margin, and the flow rate may not pass. |
| `aviso.cfd.perto_do_som_choke` | With the jet filling the open windows of the choke, the flow rate could grow by {folga} % before the gas reaches the speed of sound there. The jet narrows after the edge and may fill only {cheio} % of them: the flow rate may not pass, or there may be a place faster than sound, which the simulation does not describe well. |
| `aviso.cfd.peso_do_fluido` | The weight of the fluid would change its density by {valor} % between the lowest and the highest point of the cut, more than the {maximo} % accepted, and the simulation does not take it into account. A cut that is shorter vertically reduces this difference. |
| `aviso.cfd.pico_fora` | The point of highest erosion is off the target, {s} m from the inlet, where the mesh is coarser. Make an analysis with the target at that place. |
| `aviso.cfd.pico_fora_na_tira` | The point of highest erosion is off the target, {s} m from the inlet. The mesh of the strips is the same there. The geometry factor and the loss in each part of the strip count the target only. |
| `aviso.cfd.pressao_da_entrada` | The pressure at the inlet ended {desvio} % away from the one asked for, more than {maximo} %: continue the simulation. |
| `aviso.cfd.raio_do_perfil` | The base calculation uses the design MBR ({mbr} m) for the whole line; the cut geometry follows the curve of the profile, with a radius of {r} m at the target. |
| `aviso.cfd.re_baixo` | The Reynolds number of the pipe ({valor}) is below {minimo}: the flow is not fully turbulent, and the entrance length used for comparison does not apply. |
| `aviso.cfd.recuo_cova_rasa` | The mesh is coarse for the cavity: it shows only {parte} % of the greatest depth, and the other stages computed the flow in a cavity shallower than the computed one. Reduce the size of the target cells, on the Mesh page. |
| `aviso.cfd.recuo_etapas` | The rate changes a lot from one stage to the next: with shorter stages, the final depth would change by about {erro} %, more than the {maximo} % the program accepts without a warning. Ask for more stages or for a smaller recession in each one. |
| `aviso.cfd.recuo_nao_assentou` | The erosion peak did not settle in stage(s) {etapas} of the receding wall: from there on, the cavity carries more of the chance of the particles. Raise the maximum number of rounds, on the Sand page. |
| `aviso.cfd.recuo_nao_convergiu` | The flow did not converge in stage(s) {etapas} of the receding wall: from there on, the cavity is worth as much as the flow is. |
| `aviso.cfd.recuo_uma_etapa` | The receding wall computation has a single stage: it wears the wall at the rate of the design shape and does not say whether the cavity changes that rate. Ask for more stages. |
| `aviso.cfd.refluxo` | The fluid comes back through the outlet: {parte} % of the flow rate. The outlet is too close to what disturbs the flow. Increase the downstream length or let the program lengthen it, on the Flow page. |
| `aviso.cfd.restituicao` | The restitutions are {normal} perpendicular to the wall and {paralela} along it. The calculation reference recommends {de} to {ate} and {referencia}. |
| `aviso.cfd.reto_entrada` | The riser is curved: {valor} m of straight pipe, tangent to it, were added at the inlet for the recycling. |
| `aviso.cfd.ricochetes` | {parte} % of the erosion of the peak comes from particles that had already hit the target. There the rebound weighs as much as the material: from one model to another the peak can change by a factor of two or more. Check how much it changes with another rebound model. |
| `aviso.cfd.sem_estudo_malha` | The mesh study is missing. Without it, it is not known how much the erosion depends on the mesh, and the calculation reference calls it indispensable. |
| `aviso.cfd.sem_fluido` | This flow is not simulated. {motivo} The cut and the lengths are still valid. |
| `aviso.cfd.sem_mach` | It is not known whether the density of the fluid can be treated as constant, because the pressure is missing. Give it on the Flow page. |
| `aviso.cfd.sem_malha` | This geometry has no mesh. {motivo} The cut and the lengths are still valid. |
| `aviso.cfd.som_no_choke` | The gas would reach the speed of sound in the windows or in the bore of the choke: with this inlet pressure, the flow rate should not pass. Check the pressure, the flow rate and the plug opening. |
| `aviso.cfd.som_no_corte` | The gas would reach the speed of sound {s} m from the inlet of the cut, which is {comprimento} m long, with the wall friction alone: at this inlet pressure, the flow rate should not pass. Check the pressure, the flow rate and the diameters. |
| `aviso.cfd.tempo_comeco` | The start that never counts lasts {comeco} D/U, and the fluid takes {passagem} D/U to go through the geometry: when the averages begin to count, there is still some of the starting flow near the outlet. Make this start longer, on the In time page. |
| `aviso.cfd.tempo_courant` | The largest Courant number is {courant}: above {maximo}, the pressure may fall, in the thin cells, to values that do not exist, with jets that no fluid makes, or the simulation may diverge after a long calculation. Lower it, on the In time page. |
| `aviso.cfd.tempo_energia` | In time, there is an instant and a place of the mesh where the fluid has {vezes} times the energy with which it came in, at {velocidade} m/s. Without a pump, no fluid gains it: it is an error of the simulation, which appears when the step is too large for the thin cells, and the erosion of the grains that go through that place is not to be trusted. Lower the largest Courant number, on the In time page, and simulate again. |
| `aviso.cfd.tempo_janela` | The window in which the sand travels does not represent the flow well: in it, the average pressure drop is {pressao} % away from the whole average, and the stress on the target, {tensao} %, more than the {maximo} % asked for. The flow alternates more slowly than the window lasts. Make it longer, on the In time page, and continue the simulation. |
| `aviso.cfd.tempo_janela_curta` | The window in which the sand travels lasts {janela} D/U, and the fluid takes {passagem} D/U to go through the geometry. The slowest oscillations of the flow can last as long as that, and the erosion would be that of one moment, and not the average. Make the window longer, on the In time page: the starting value is {inicio} D/U. |
| `aviso.cfd.tempo_nao_assentou` | The averages of the flow in time did not settle: the error is {pressao} % in the pressure drop and {tensao} % in the stress on the target, for at most {maximo} %, or the start has not passed yet. Continue the simulation, on the In time page. |
| `aviso.cfd.tempo_pressao` | In time, the average pressure at the inlet ended {desvio} % away from the one asked for, more than {maximo} %: so did the density and the mass flow rate. Continue the simulation with a longer duration. |
| `aviso.cfd.tempo_pressao_cortada` | In time, the simulation had to cut the pressure somewhere in the mesh, during {parte} % of the time that counts: there it left the range that the simulation accepts, and the flow and the erosion of those instants are not to be trusted. Lower the largest Courant number, on the In time page, and simulate again. |
| `aviso.cfd.tempo_refluxo` | In time, the fluid comes back through the outlet: {parte} % of the flow rate, on average. The outlet is too close to what disturbs the flow. Increase the downstream length, on the Lengths page. |
| `aviso.cfd.transonico` | The Mach number reaches {mach}: there is a place where the gas goes past the speed of sound, and its return to a lower velocity is a shock, which the mesh spreads over a few cells. |
| `aviso.cfd.turbulento_re_baixo` | The Reynolds number drops to {re} and the model is the turbulent one: below {minimo} the turbulence is not developed yet, and neither it nor the laminar one describes the flow well. |
| `aviso.cfd.y_calculado_alto` | The average y⁺ computed on the target wall ({valor}) is above {teto}, where the logarithmic region ends at the narrowest place. Decrease the height of the first cell. |
| `aviso.cfd.y_calculado_baixo` | The average y⁺ computed on the target wall ({valor}) is lower than {minimo}: the first cell lies before the logarithmic region. Increase its height. |
| `aviso.choke_exemplo` | Choke opening guidance is an example; adjust it to the choke vendor's recommendations. |
| `aviso.choke_incerteza` | The choke gallery model is not more accurate than a factor of ±{fator!r} on the predicted erosion rate. |
| `aviso.choke_vc_fora` | Throttling velocity {valor!r} m/s is above the guidance table ({maximo!r} m/s). |
| `aviso.curva_correcao_grao` | The grain size correction divides the erosion of this bend by {reducao!r}, as if the sand followed the fluid. Here a grain travels {parada_d!r} diameters before it stops in the fluid, so it does hit the bend. In published tests with air and sand in this condition, the measured erosion was 13 to 65 times that of this formula: the number shown can be far below the real one. |
| `aviso.diagnostico.nenhuma_explica_todos` | No single cause explains all the selected symptoms: there may be more than one failure. |
| `aviso.diagnostico.vazoes_opostas` | Less and more flow than calculated are both selected: they are opposite symptoms. Check whether they are from the same opening and the same period. |
| `aviso.ensaio.n_nao_positivo` | The fitted exponent is n = {n!r}: the loss does not grow with the velocity. Check the test data. |
| `aviso.ensaio.perda_alta` | The highest loss is {valor!r} kg/kg, above {maximo!r} kg/kg: the material lost more mass than the sand that hit it. Check the unit of the data (1 mg/g = 0.001 kg/kg). |
| `aviso.ensaio.poucas_velocidades` | The fit uses {n} impact velocities; at least {minimo} are recommended. |
| `aviso.equacao_de_aco` | The equation of this component is that of a steel pipe and does not use the material K. With «{material}», the number shown is still the one for steel. At the velocity of this calculation, the loss of this material is that of a steel. |
| `aviso.equacao_de_aco_alta` | The equation of this component is that of a steel pipe and does not use the material K. With «{material}», the number shown is still the one for steel. For the same impact, at the velocity of this calculation, this material loses less thickness than steel: the expected erosion is lower than the one shown. |
| `aviso.equacao_de_aco_baixa` | The equation of this component is that of a steel pipe and does not use the material K. With «{material}», the number shown is still the one for steel. For the same impact, at the velocity of this calculation, this material loses more thickness than steel: the expected erosion is higher than the one shown. |
| `aviso.equacao_de_aco_fragil` | The equation of this component is that of a steel pipe and does not use the material K. With «{material}», the number shown is still the one for steel. The loss of a brittle material changes with the impact angle in another way, and the equation does not give that angle: the program does not say to which side the number errs. |
| `aviso.equacao_de_aco_usuario` | The equation of this component is that of a steel pipe and does not use the material K: the number shown is the one for steel. Check that the user-defined material is a steel: if it is not, the program does not say to which side the number errs. |
| `aviso.equacao_de_quartzo_alta` | The equation of this component is that of quartz sand and does not use the agent K. With {agente}, steel erodes less than with quartz (K = {k!r}, against {k_quartzo!r}): in a steel pipe, the expected erosion is lower than the one shown. |
| `aviso.equacao_de_quartzo_baixa` | The equation of this component is that of quartz sand and does not use the agent K. With {agente}, steel erodes more than with quartz (K = {k!r}, against {k_quartzo!r}): in a steel pipe, the expected erosion is higher than the one shown. |
| `aviso.flexivel_r_maximo` | Radius of curvature of {valor!r} diameters is above {maximo!r}: the elbow model is not applicable to the flexible pipe. |
| `aviso.fora_tabela_4_1` | The {param} ({valor!r} {unidade}) is outside the model application range [{minimo!r}, {maximo!r}] {unidade}. |
| `aviso.gestao.acima` | The sand of the base analysis, {atual!r} ton/year, exceeds the acceptable sand, {aceitavel!r} ton/year. |
| `aviso.gestao.acima_das_classes` | The velocity of {valor!r} m/s is above the last erosive service class ({maximo!r} m/s). |
| `aviso.gestao.areia_sem_monitoramento` | The acceptable sand only holds if the produced sand is measured continuously, and that safeguard is not selected. |
| `aviso.gestao.carcaca_acima` | The erosion allowance of {valor!r} mm exceeds the tolerable erosion of the carcass, {toleravel!r} mm from the strip thickness of the base analysis: the acceptable sand comes out too high. Use the tolerable one, unless the manufacturer gives another. |
| `aviso.gestao.carcaca_sem_fita` | The base analysis does not give the carcass strip thickness, and the allowance was not checked. Without a value from the manufacturer, it should not exceed {fracao!r} times the strip thickness. |
| `aviso.gestao.classe_sem_monitoramento` | In this erosive service class the erosion has to be measured continuously, and that safeguard is not selected. |
| `aviso.gestao.e_adm_pequena` | The erosion allowance of {valor!r} mm is smaller than {minimo!r} mm, the smallest recommended for steel piping (wall thickness measurement is not more accurate than that). |
| `aviso.gestao.fabricante` | The erosion allowance of the component {componente} has to come from the manufacturer or from its own integrity criterion. |
| `aviso.gestao.reducao_sem_salvaguarda` | The risk level drops with the safeguards, but none is selected. |
| `aviso.gestao.risco_alto` | High risk: the system should not operate like this without changing the design or the procedures, or without more safeguards. |
| `aviso.gestao.risco_incoerente` | The risk level with the safeguards is higher than without them: check the answers. |
| `aviso.gestao.risco_medio` | Medium risk: consider more measurement or more safeguards, as far as reasonable. |
| `aviso.gestao.sem_capacidade` | The sand handling capacity was not given: only erosion limits the acceptable sand. |
| `aviso.gestao.solda_face` | Erosion of the flow-facing side of the weld rounds the weld and usually does not limit the line: also check the downstream side of the weld and the most critical component. |
| `aviso.material.angulo` | The K of the user-defined material must be the one at the angle where F(α) = 1 (close to 35° for a ductile material). A K measured at 90° gives an erosion 40 % lower than the right one. |
| `aviso.material.angulo_fragil` | The K of the user-defined material must be the one at the angle where F(α) = 1 (90° for a brittle material). A K measured at 30° gives one third of the right erosion. |
| `aviso.material.fora_do_ensaio` | The impact velocity of {u_p!r} m/s is outside the velocities of the material test ({inicio!r} to {fim!r} m/s): the loss there is an extrapolation of the fit. |
| `aviso.modelo_so_aco` | This model was established for steel; the material «{material}» is outside its basis. |
| `aviso.modelo_so_aco_usuario` | This model was established for steel: check that the user-defined material is a steel. |
| `aviso.reducao_angulo` | The reducer angle {valor!r}° is outside the model validity range [{minimo!r}, {maximo!r}]°. |
| `aviso.riser.catenaria_estatica` | Static catenary: no bending stiffness, no current, no vessel motion, no dynamics, flat seabed. It is a reference profile, not a global analysis. |
| `aviso.riser.r_abaixo_mbr` | The profile has a radius of curvature of {r!r} m at point {ponto} (s = {s!r} m), smaller than the design MBR of {mbr!r} m used in the calculation. |
| `aviso.riser.r_acima_50d` | {n} points have a radius of curvature above {maximo!r} diameters (up to {maior!r}): the elbow model is not applicable to the flexible pipe there. |
| `aviso.riser.r_acima_mbr` | The smallest radius of the profile ({r!r} m) is larger than the design MBR ({mbr!r} m): the loss is smaller than with the design MBR (less conservative). |
| `aviso.riser.r_do_perfil` | The local radius of the profile was chosen for the calculation. The calculation reference asks for the minimum bending radius in operation, also considering dynamic behaviour; the design MBR is the conservative value. |
| `aviso.secao.falta.armadura_pressao` | Cross-section: family {familia} has a pressure armour, and the layers have none. |
| `aviso.secao.falta.armadura_tracao` | Cross-section: family {familia} has tensile armours, and the layers have none. |
| `aviso.secao.falta.barreira_pressao` | Cross-section: family {familia} has an internal pressure sheath, and the layers have none. |
| `aviso.secao.falta.capa_externa` | Cross-section: family {familia} has an outer sheath, and the layers have none. |
| `aviso.secao.falta.carcaca` | Cross-section: family {familia} has a carcass, and the layers have none. |
| `aviso.secao.ordem.anticolapso_capa_externa` | Cross-section: layer {dentro} (anticollapse sheath) is outside the outermost outer sheath (layer {fora}); the anticollapse sheath goes under the outer sheath. |
| `aviso.secao.ordem.antiflambagem_capa_externa` | Cross-section: layer {dentro} (antibuckling layer) is outside the outermost outer sheath (layer {fora}); the antibuckling layer goes under the outer sheath. |
| `aviso.secao.ordem.barreira_anticolapso` | Cross-section: layer {dentro} (internal pressure sheath) is outside layer {fora} (anticollapse sheath); the anticollapse sheath keeps the sea pressure off the internal pressure sheath from outside. |
| `aviso.secao.ordem.barreira_armadura_pressao` | Cross-section: layer {dentro} (internal pressure sheath) is outside layer {fora} (pressure armour); the pressure armour supports the internal pressure sheath from outside. |
| `aviso.secao.ordem.barreira_intermediaria` | Cross-section: layer {dentro} (internal pressure sheath) is outside layer {fora} (intermediate sheath); the intermediate sheath goes between the internal pressure sheath and the outer sheath. |
| `aviso.secao.ordem.barreira_tracao` | Cross-section: layer {dentro} (internal pressure sheath) is outside layer {fora} (tensile armour); the armours go outside the internal pressure sheath. |
| `aviso.secao.ordem.capa_externa_camada_externa` | Cross-section: layer {dentro} (outer sheath) is outside layer {fora} (outer protective layer); the protective layer goes over the outer sheath. |
| `aviso.secao.ordem.intermediaria_capa_externa` | Cross-section: layer {dentro} (intermediate sheath) is outside the outermost outer sheath (layer {fora}); the intermediate sheath goes between the internal pressure sheath and the outer sheath. |
| `aviso.secao.ordem.isolamento_capa_externa` | Cross-section: layer {dentro} (insulation) is outside the outermost outer sheath (layer {fora}); the insulation goes between the tensile armours and the outer sheath. |
| `aviso.secao.ordem.pressao_tracao` | Cross-section: layer {dentro} (pressure armour) is outside layer {fora} (tensile armour); the pressure armour goes inside the tensile armours. |
| `aviso.secao.ordem.tracao_antiflambagem` | Cross-section: layer {dentro} (tensile armour) is outside layer {fora} (antibuckling layer); the antibuckling layer holds the tensile armours from outside. |
| `aviso.secao.ordem.tracao_capa_externa` | Cross-section: layer {dentro} (tensile armour) is outside layer {fora} (outer sheath); the outer sheath goes over the tensile armours. |
| `aviso.secao.ordem.tracao_isolamento` | Cross-section: layer {dentro} (tensile armour) is outside layer {fora} (insulation); the insulation goes between the tensile armours and the outer sheath. |
| `aviso.secao.pressao_na_ii` | Cross-section: layer {camada} is a pressure armour, and family II has none (its tensile armours carry the hoop load). |
| `aviso.secao.tracao_impar` | Cross-section: odd number of tensile armour layers ({n}); tensile armours are cross wound in pairs (usually two or four). |
| `aviso.solda_angulo_padrao` | Weld impact angle unknown: the conservative value {valor!r}° was used. |
| `aviso.sonda_angulo` | The probe angle {valor!r}° is outside the model range [{minimo!r}, {maximo!r}]°. |
| `aviso.sonda_inversa.f_conservador` | The base analysis uses F(α) = 1, conservative for the erosion but not for the deduced sand, which comes out as {deduzida!r} ton/year. With the F(α) of the curve, {f!r}, the same measured loss gives {da_curva!r} ton/year. Clear F(α) = 1 in the base analysis. |
| `aviso.sonda_inversa_v_baixa` | Bulk velocity {valor!r} m/s is below {minimo!r} m/s: sand rate from the probe reading should not be used. |
| `erro.agente_desconhecido` | Unknown erosive agent: {chave}. |
| `erro.agente_sem_dado_para_material` | There is no guidance for {agente} on {material}: the recommended practice gives it for steel only. |
| `erro.analise.campo_faltando` | The input "{campo}" is missing. |
| `erro.analise.entradas` | The saved inputs have the wrong type ({tipo}). |
| `erro.analise.opcao` | The input "{campo}" has an unknown value ("{valor}"). |
| `erro.analise.opcao_repetida` | The input "{campo}" has a repeated value. |
| `erro.base.nao_calculada` | The base analysis is not calculated: recalculate it (or fix its inputs). |
| `erro.base.sem_base` | Choose the base analysis. |
| `erro.base.tipo` | The base must be an erosion analysis of the project. |
| `erro.base.uma_so` | The analysis must depend on exactly one base analysis (it depends on {n}). |
| `erro.black_oil_sem_oleo` | The black oil model needs oil (water cut below 1). |
| `erro.caixa.faixa` | {campo} "{texto}" is outside the range the field accepts, from {minimo} to {maximo}. |
| `erro.caixa.numero` | {campo} "{texto}" is not a number (use a decimal point, no thousands separator). |
| `erro.camada.aba` | Layer {camada}: the flanges of two neighbouring profiles lie one over the other, and at {aba} mm each they do not fit in the height of the layer: the maximum is {maximo} mm. |
| `erro.camada.angulo_avanco` | Layer {camada}: the angle ({angulo}°) and the lead ({avanco} mm) are not of the same helix, which with that lead would be at {outro}°. Give only one, or correct the wrong one. |
| `erro.camada.angulo_largura` | Layer {camada}: the angle ({angulo}°) is not the one that the width and the space between turns give at this diameter, {outro}°. Give only one, or correct the wrong one. |
| `erro.camada.fora` | Layer {camada}, {param}: {valor} is outside what is accepted, from {minimo} to {maximo}. |
| `erro.camada.nao_cabem` | Layer {camada}: {n} with a width of {largura} mm do not fit side by side round the pipe, where each has {vao} mm. |
| `erro.camada.sobreposicao` | Layer {camada}: the overlap ({sobreposicao} mm) must be smaller than the tape width ({largura} mm). |
| `erro.camada.subcamadas` | Layer {camada}: the sublayers add up to {soma} mm, and the layer is {espessura} mm thick. |
| `erro.camada.texto` | {param}: "{texto}" is not a number (use a decimal point, without a thousands separator). |
| `erro.camada.tira_altura` | The carcass is {altura} mm high, and its profile needs at least {minimo} mm: the strip runs through it four times, and the hook folds inside it. |
| `erro.camada.tira_dobras` | The two folds of the web do not fit in the height of the carcass, {altura} mm: with these radii and this angle it would have to be at least {minimo} mm. |
| `erro.camada.tira_encosta` | The minimum gap of the carcass ({folga} mm) is smaller than that of the hook against the web, {minimo} mm: the two strips would overlap each other. |
| `erro.camada.tira_folgas` | The nominal gap of the carcass ({folga} mm) must be between the minimum ({minimo} mm) and the maximum ({maximo} mm). |
| `erro.camada.tira_largura` | The strip is {largura} mm wide, and this profile takes at least {minimo} mm of it. |
| `erro.camada.tira_passo` | With this gap and these folds, the carcass pitch must be at least {minimo} mm, and it is {passo} mm. |
| `erro.camada.trespasse` | Layer {camada}: with this width, this gap and this angle, the overlap of the flanges would be {trespasse} mm, and it must be greater than zero and at most {maximo} mm, half of the width. |
| `erro.camada.valor` | Layer {camada}, {param}: invalid value ({valor!r}). |
| `erro.caso_chave_desconhecida` | Unknown field(s) in the case: {chaves}. |
| `erro.catenaria.altura` | The height of the top above the seabed must be greater than zero (got {valor!r} m). |
| `erro.catenaria.angulo` | The top angle from the vertical must be between 0° and 90°, both excluded (got {valor!r}°). |
| `erro.catenaria.passo` | The point spacing must be greater than zero (got {valor!r} m). |
| `erro.catenaria.pontos_demais` | This spacing gives {n} points, more than {maximo}: use a larger spacing. |
| `erro.cfd.alvo_sumiu` | The chosen hot spot ({componente}, position {n}) is no longer in the base: choose another one. |
| `erro.cfd.arquivo_do_solver` | The solver file {arquivo} is not what the program expects: {motivo} |
| `erro.cfd.base_tipo` | The base must be a route, riser or erosion analysis of the project. |
| `erro.cfd.bashrc` | The etc/bashrc file of the solver in {pasta} did not set up the environment: {motivo} |
| `erro.cfd.carcaca_curta` | The cut is {comprimento} m long, and the exact carcass needs at least {minimo} m. Make the stretch before or after the target longer. |
| `erro.cfd.carcaca_distancia` | Place {n} of the pitch table: the distance ({valor} m) is above {maximo} m. |
| `erro.cfd.carcaca_faces` | The mesh would have {n} million wall faces, and the limit is {maximo} million. Check the carcass pitch and increase the side of the faces on the strips. |
| `erro.cfd.carcaca_falta` | {param} is missing (missing strip dimensions: {n}), and without all of them the exact carcass does not enter the mesh. |
| `erro.cfd.carcaca_folga` | At {s} m from the start of the target the gap between two strips would be {folga} mm, and the interlock only allows {minimo} to {maximo} mm. Check the bend radius, the pitch there and the limits of the gap. |
| `erro.cfd.carcaca_grao` | The grain is {d} µm, and the groove between two strips only lets one of up to {maximo} µm through: the particle calculation does not hold there. |
| `erro.cfd.carcaca_ordem` | Place {n} of the pitch table: the distance ({valor} m) must be larger than that of the place before it ({anterior} m). |
| `erro.cfd.carcaca_passo` | Place {n} of the pitch table: the pitch ({valor} mm) must be above zero and at most {maximo} mm. |
| `erro.cfd.carcaca_sem_dados` | The thickness and the strip data of the carcass are missing. Give them on the "Carcass" page, or turn the exact carcass off. |
| `erro.cfd.carcaca_sem_dados_no_riser` | The carcass layer of the riser analysis has no strip data. Give them in that analysis, in "Layer data…", or turn the exact carcass off. |
| `erro.cfd.carcaca_sem_espessura` | Give the thickness of the carcass layer to keep its data. |
| `erro.cfd.carcaca_texto` | Place {n} of the pitch table: "{texto}" is not a number. Use the decimal point. |
| `erro.cfd.carcaca_vao` | With a gap of {folga} mm in a pitch of {passo} mm, the mouth of the groove between two strips leaves no room for the mesh. |
| `erro.cfd.choke_curso` | With an opening of {valor} mm, the plug goes past the ceiling of the gallery. The largest opening is {maximo} mm. |
| `erro.cfd.choke_entrada` | The inlet pipe is {d} mm wide and the gallery is {altura} mm high: the mesh needs a gallery of at least {minimo} mm. |
| `erro.cfd.choke_entrada_larga` | The inlet pipe ({d} mm) must be narrower than the choke body ({corpo} mm). |
| `erro.cfd.choke_falta` | Missing: {param} (missing dimensions: {n}). Give them on the "Choke" page. |
| `erro.cfd.choke_fileiras_juntas` | The distance between the centres of two rows ({passo} mm) must be at least {minimo} mm. |
| `erro.cfd.choke_folga_estreita` | There are {folga} mm between the cage and the body of the choke, and the mesh only puts {n} cells there: it needs at least {minimo}. Reduce the y⁺ or the height of the first cell, which is {h} mm, or the size of the target cells. |
| `erro.cfd.choke_fora_da_galeria` | The windows are {embaixo} mm from the floor and {em_cima} mm from the ceiling of the gallery, and the mesh needs {minimo} mm. |
| `erro.cfd.choke_fresta` | With an opening of {valor} mm, the edge of the plug stops almost at the edge of the windows of row {fileira}, and the gap does not fit in the mesh. Use an opening of up to {antes} mm, or of {depois} mm and above. |
| `erro.cfd.choke_furo_curto` | The bore below the gallery is {valor} mm long, and the mesh needs at least {minimo} mm. |
| `erro.cfd.choke_janela_h1` | The first cell of the windows ({h} mm) is too high for a window of {d} mm: the maximum is {maximo} mm. Reduce the y⁺ or the height of the first cell. |
| `erro.cfd.choke_janela_larga` | The diameter of a window ({d} mm) must be smaller than the inner diameter of the cage ({furo} mm). |
| `erro.cfd.choke_janelas_juntas` | With {n} windows of {d} mm in each row, {sobra} mm of wall are left between two of them on the inside of the cage. The mesh needs {minimo} mm. |
| `erro.cfd.choke_parede` | The inner diameter of the cage ({furo} mm) must be smaller than the outer one ({gaiola} mm). |
| `erro.cfd.choke_quase_fechado` | With an opening of {valor} mm, the choke is almost closed: the gap at the bottom of the windows of the first row does not fit in the mesh. Use an opening of {minimo} mm and above. |
| `erro.cfd.choke_sem_linhas` | The program cannot lay out the gallery mesh with these windows. Move the windows apart or make the target cells smaller. |
| `erro.cfd.compressivel_calor` | The specific heat of the mixture at constant pressure, {cp} J/(kg·K), is not above what the density of the gas requires, {r} J/(kg·K): check the gas density, the pressure, the temperature and the specific heats. |
| `erro.cfd.compressivel_sem_pressao` | The pressure at the inlet is missing: with a density that changes, give it on the Flow page. |
| `erro.cfd.compressivel_sem_temperatura` | The temperature at the inlet is missing: with a density that changes, give it on the Flow page. |
| `erro.cfd.cordao_alto` | A weld bead of {h} mm closes the pipe (D = {d} m): the height must be less than half of D. |
| `erro.cfd.disco` | Could not read or write in {pasta}: {motivo} |
| `erro.cfd.divergiu` | The flow diverged at iteration {iteracao}: the values grew without limit. Lower the relaxation of the pressure and of the velocity, on the Flow page, and start over. The text of the solver is in {log}. |
| `erro.cfd.divergiu_no_tempo` | The flow in time diverged at {instante} s: the values grew without limit. Lower the Courant number or raise the loops of each step, and start again. The solver's text is in {log}. |
| `erro.cfd.duas_sondas` | The cut has two probes, at nodes {n} and {outro}, and the mesh handles only one. Reduce the lengths until one is left. |
| `erro.cfd.entrada_sonica` | The fluid would already enter at {mach} times the speed of sound: the flow rate does not pass through this pipe at this pressure. |
| `erro.cfd.espaco` | The solver in {pasta} does not accept spaces in paths, and its etc/controlDict file lacks the switch that allows them: use folders without spaces in their names. |
| `erro.cfd.estudo_sem_erosao` | On one of the meshes of the study the particles removed no wall, and there is no peak to compare. |
| `erro.cfd.falta_dll` | The solver program {utilitario} did not open because a DLL is missing, almost always the MS-MPI one. See Tools → CFD environment… |
| `erro.cfd.garganta_sonica` | The flow rate does not pass at the narrowest place: it needs {pedida} times the flow rate per area of the inlet, and at the speed of sound only {cabe} fit. |
| `erro.cfd.grao_grande` | The grain is too large for this pipe: its radius ({raio} µm) exceeds the distance between the wall and the core of the mesh ({altura} µm). The particle calculation assumes a small grain. |
| `erro.cfd.graos` | The particle calculation stopped with code {codigo}. The whole text is in {log}, and it ends like this: {final} |
| `erro.cfd.graos_nao_abre` | The particle calculation did not open: {motivo} |
| `erro.cfd.haste_angulo` | With a rod of {haste} mm in this pipe, the mesh round the probe is valid up to {maximo}° between the tip face and the flow, and the base erosion analysis has {valor}°. |
| `erro.cfd.haste_diametro` | In this pipe, the mesh round a probe is valid for a rod of {minimo} to {maximo} mm in diameter, and yours has {valor} mm. |
| `erro.cfd.haste_fora` | With the middle of the tip {valor} D from the wall, its face, which extends {sobe} mm to each side of the middle, does not fit in the pipe. |
| `erro.cfd.haste_girada` | In a cut with a tee, the mesh follows its plane, and the rod can only enter in that plane or at 90° to it. The side given is {angulo}° from the nearest one. |
| `erro.cfd.haste_insercao` | With this rod and this angle, the mesh is valid with the middle of the tip {minimo} to {maximo} D from the wall, and it is at {valor} D. |
| `erro.cfd.haste_larga` | The probe rod diameter ({valor} mm) must be smaller than that of the pipe ({d} mm). |
| `erro.cfd.haste_na_curva` | The probe is in a curved piece of the pipe: the mesh round it needs straight pipe up to {meia} m from the rod axis, on each side. |
| `erro.cfd.haste_perto` | The probe is too close to another component or to the end of the cut: the mesh round it needs {falta} m more of pipe with an unchanged wall. |
| `erro.cfd.haste_sem_corte` | In a rod that enters across the pipe, the tip face does not make {valor}° with the flow: in the base erosion analysis, the probe angle must be smaller than 90°. |
| `erro.cfd.indices_32` | The mesh has {n} million cells, and the installed solver, with 32-bit indices, cannot open it. |
| `erro.cfd.inesperado` | The program failed in this job: {motivo} |
| `erro.cfd.malha_aspecto` | The generated mesh has an aspect ratio of up to {valor}, above the limit of {maximo}. |
| `erro.cfd.malha_aspecto_fundo` | At the end of the blind leg of the tee, the cells would have an aspect ratio of {valor}, above {maximo}, the limit of the solver checker: increase the first cell or reduce the target faces. |
| `erro.cfd.malha_camadas` | {n} layer(s) with this first cell and this growth ratio take {espessura} mm, and {maximo} mm fit. |
| `erro.cfd.malha_distorcao` | The generated mesh has skewness of up to {valor}, above the limit of {maximo}. |
| `erro.cfd.malha_estacoes` | The mesh would have {n} cells along the pipe, more than {maximo}: increase the sizes. |
| `erro.cfd.malha_h1` | The first cell ({h} mm) does not fit in the {maximo} mm that the layers can take: reduce the y⁺ or the height. |
| `erro.cfd.malha_nao_ortogonal` | The generated mesh has non-orthogonality of up to {valor}°, above the limit of {maximo}°. |
| `erro.cfd.malha_outra` | The generated mesh is not the predicted one: the checker counted {celulas} cells, and the program predicted {previstas}; or the points and the wall faces differ. |
| `erro.cfd.malha_re_baixo` | The Reynolds number ({re}) is below {minimo}: the flow is not turbulent, and the height of the first cell cannot come from the y⁺. Give the height. |
| `erro.cfd.malha_reprovada` | The solver checker rejected the mesh: {motivo} |
| `erro.cfd.malha_te_angulo` | At the tee of node {n} the direction changes by {angulo}°: the mesh of a tee goes from {minimo}° to {maximo}°. |
| `erro.cfd.malha_te_perto` | The tee has no room for its mesh: {falta} m of pipe are missing between the branch opening and what comes before or after it. |
| `erro.cfd.malha_te_perto_no` | The tee at node {n} has no room for its mesh: {falta} m of pipe are missing between the branch opening and what comes before or after it. |
| `erro.cfd.malha_tes_girados` | The tee at node {n} is {angulo}° off the mesh lines: around the pipe, the branches of two tees in the same cut must be a multiple of 90° from each other. With shorter lengths upstream or downstream, only one of them may stay in the cut. |
| `erro.cfd.malha_torcida` | Cell {celula} of the mesh is too distorted for the particle calculation. Reduce the size of the target cells and generate the mesh again. |
| `erro.cfd.malha_volume` | The volume of the generated mesh ({valor} m³) is not the predicted one ({previsto} m³). |
| `erro.cfd.medida_curta` | The measurement with {n} process(es) ended too soon to tell the time of an iteration: on a mesh of this size, any number will do. |
| `erro.cfd.medir_sem_malha` | The measurement runs on the mesh of this analysis, and it is not ready on disk yet. Generate it first, on the Generate page. |
| `erro.cfd.memoria` | Not enough memory to place the points of a mesh of {n} million cells. |
| `erro.cfd.memoria_da_conta` | Not enough memory for this calculation. Close other programs or use a mesh with fewer cells. |
| `erro.cfd.nao_abre` | The solver program {utilitario} did not open: {motivo} |
| `erro.cfd.nao_cabe` | The components of nodes {de} and {ate} do not fit in the run between them: {falta} m are missing. |
| `erro.cfd.parede_dobrada` | The worn wall folds over itself: the cavity is narrower than the mesh can follow. Reduce the size of the target cells or the recession of each stage. |
| `erro.cfd.passo` | The solver program {utilitario} stopped with code {codigo}. The whole text is in {log}, and it ends like this: {final} |
| `erro.cfd.pasta_alheia` | The folder {pasta} has files that are not from the program, and it does not write there. Change the case folder or move those files away. |
| `erro.cfd.processos_demais` | {n} processes are too many for this mesh: it can be divided among up to {maximo}. |
| `erro.cfd.raio_furo` | The bend radius of the centre line ({r} m) is not larger than half of the inner diameter (D = {d} m): no pipe has that shape. |
| `erro.cfd.razoes_um` | The two ratios of the mesh study are 1, and the three meshes would be the same. Increase at least one. |
| `erro.cfd.recuo_com_carcaca` | The receding wall is not calculated with the exact carcass. Use the smooth-bore mesh, or compare the erosion of this analysis with the strip thickness. |
| `erro.cfd.recuo_sem_areia` | The base analysis has no sand rate, and without it the wall never recedes. Give the sand in the erosion analysis. |
| `erro.cfd.recuo_sem_erosao` | The first stage of the receding wall is the erosion of this analysis with the current inputs, and it is not computed, or the particles took off no wall. Compute it first, on the Erosion page. |
| `erro.cfd.reducao_brusca` | The reducer with an angle of {alfa}° has no length: the cut geometry needs a cone, with an angle below 90°. |
| `erro.cfd.riser_volta` | The riser profile folds back on itself at point {ponto}: no curve passes through it. |
| `erro.cfd.sem_bash` | bash was not found, and the solver needs it on Linux. |
| `erro.cfd.sem_erosao` | This analysis has no erosion computed with the current inputs. Compute it first. |
| `erro.cfd.sem_escoamento` | This analysis has no flow computed with the current inputs. Simulate it first, on the Simulate page. |
| `erro.cfd.sem_escoamento_no_tempo` | The flow in time of this analysis has not been simulated yet, or it belongs to other inputs. Simulate it before releasing the particles. |
| `erro.cfd.sem_espaco` | The disk of {pasta} has {livre} GB free, and this job needs about {precisa} GB while it runs. Free some space, choose another folder for the cases or, on the In time page, ask for a shorter window or save the flow at longer intervals. |
| `erro.cfd.sem_haste` | The cut has a probe without the rod diameter. Give it on the "Hot spot" page. |
| `erro.cfd.sem_instalacao` | No OpenFOAM installation was found on this computer. Install it or point to its folder in Tools → CFD environment… |
| `erro.cfd.sem_instalacao_em` | The folder {pasta} has no OpenFOAM installation that the program can use: the one from www.openfoam.com, in double precision. Point to another in Tools → CFD environment… |
| `erro.cfd.sem_mpi` | The solver's mpirun program was not found, and without it the simulation only runs in 1 process. Install the solver's MPI or choose 1 process. |
| `erro.cfd.sem_mpi_windows` | MS-MPI was not found, and the solver does not run without it. Install it with Microsoft's msmpisetup.exe. |
| `erro.cfd.tempo_janela` | The window in which the sand travels ({janela} D/U) has to be between two saved instants ({minimo} D/U) and the most the simulation advances ({maximo} D/U). |
| `erro.cfd.tempo_nao_cabe` | The start that never counts ({descarte} D/U) and the window in which the sand travels ({janela} D/U) together are longer than the most the simulation advances ({duracao} D/U). |
| `erro.cfd.vazao_nao_passa` | The flow rate does not pass through the cut: with the outlet already at the speed of sound, the inlet pressure rose to {entrada} bara, above the {pedida} bara asked for, and it was still rising at iteration {iteracao}. Raise the pressure or lower the flow rate. |
| `erro.choke_unidade_desconhecida` | Unknown sand load unit: {chave}. |
| `erro.componente_desconhecido` | Unknown component: {chave}. |
| `erro.csv.cabecalho` | Line {linha}: the header must have the columns {esperado}. |
| `erro.csv.colunas` | Line {linha}: {n} columns instead of {esperado}. |
| `erro.csv.componente` | Line {linha}: unknown component "{texto}". |
| `erro.csv.numero` | Line {linha}: {coluna} "{texto}" is not a number (use a decimal point, no thousands separator). |
| `erro.csv.vazio` | The file is empty. |
| `erro.diagnostico.sem_sintoma` | Select at least one symptom. |
| `erro.ensaio.celula` | Row {linha}: {campo} "{texto}" is not a number (use a decimal point, no thousands separator). |
| `erro.ensaio_expoente` | The test velocities are too close to each other for the difference between the losses: the exponent n falls outside what can be calculated. Use velocities further apart. |
| `erro.ensaio_poucos` | Test data: at least 2 velocities are needed (got {n}). |
| `erro.ensaio_tamanhos` | Test data: {n_u} velocities for {n_e} losses. |
| `erro.ensaio_velocidades_repetidas` | Test data: the velocities must be distinct. |
| `erro.equacao.argumentos` | Arguments of {nome}: {n}. There are {dados} here. |
| `erro.equacao.argumentos_entre` | Arguments of {nome}: from {n} to {mais}. There are {dados} here. |
| `erro.equacao.ausente_incompressivel` | The fluid of this analysis is incompressible, and {nome} only exists in a compressible one. |
| `erro.equacao.ausente_laminar` | The flow of this analysis is laminar, and {nome} only exists in a turbulent one. |
| `erro.equacao.ausente_permanente` | This analysis does not simulate the flow in time, and {nome} only exists there. |
| `erro.equacao.ausente_sem_material` | The material of the erosion analysis is not complete, and {nome} depends on it. |
| `erro.equacao.ausente_sem_pressao` | The erosion analysis does not give the pressure, which is what {nome} is. |
| `erro.equacao.ausente_sem_temperatura` | The analysis does not give the temperature, which is what {nome} is. |
| `erro.equacao.caractere` | This character cannot be used in an equation: {caractere} |
| `erro.equacao.com_dimensao` | A number without a unit goes here, and this is in [{unidade}]. Divide it by a reference value. |
| `erro.equacao.comparacao_seguida` | One comparison cannot be chained to another. Join two with and: (a < b) and (b < c). |
| `erro.equacao.comprida` | The equation has more than {maximo} characters. |
| `erro.equacao.derivada_do_que` | {nome} is only calculated for what exists in all the fluid of the steady flow, such as the velocity or the pressure. |
| `erro.equacao.dimensoes` | The units do not match: [{a}] on one side and [{b}] on the other ([1] is a number without a unit). |
| `erro.equacao.divide_por_vetor` | A vector cannot be a divisor. Divide by its magnitude, .mag, or by a component. |
| `erro.equacao.dois_vetores` | Two vectors are multiplied with dot(a, b), which gives a number, or with cross(a, b), which gives a vector. |
| `erro.equacao.escalar_no_lugar` | A vector goes here, and this is a number. |
| `erro.equacao.expoente` | The exponent of a value with a unit must be a number written in the equation or the constant n_mat. |
| `erro.equacao.falta_condicao` | A condition goes here, such as u.mag > 10 [m/s]. |
| `erro.equacao.falta_fechar` | This parenthesis is not closed. |
| `erro.equacao.falta_valor` | A value is missing before {pedaco}. |
| `erro.equacao.fecha_a_mais` | This parenthesis closes without another one opening. |
| `erro.equacao.funcao_desconhecido` | There is no function called {nome}. |
| `erro.equacao.funcao_parecido` | There is no function called {nome}. Did you mean {perto}? |
| `erro.equacao.funcao_sem_argumentos` | {nome} is a function: write what it uses in parentheses. |
| `erro.equacao.funda` | Too many operations are inside one another. |
| `erro.equacao.incompleta` | The equation ends too soon: a value is missing after this. |
| `erro.equacao.logico_no_lugar` | A number goes here, and this is a yes or no. |
| `erro.equacao.lugares` | The variables of the equation do not exist in the same place. The wall shear stress and the erosion exist only on the wall, a residual exists only on the curve of the iterations, and the average over a region is a number of the steady flow, which does not enter the instants or the curves. |
| `erro.equacao.nome_caractere` | The name of the equation has a space at the start or at the end, or a character that cannot be seen. |
| `erro.equacao.nome_comprido` | The name of the equation has more than {maximo} characters. |
| `erro.equacao.nome_desconhecido` | There is no variable called {nome}. |
| `erro.equacao.nome_parecido` | There is no variable called {nome}. Did you mean {perto}? |
| `erro.equacao.nome_repetido` | There is already an equation with this name. |
| `erro.equacao.nome_vazio` | The equation needs a name. |
| `erro.equacao.numero_grande` | The number {pedaco} is too large. |
| `erro.equacao.outra_unidade` | The unit [{unidade}] does not fit: the equation gives [{da_equacao}] ([1] is a number without a unit). |
| `erro.equacao.parte` | Only x, y, z or mag can come after the point. |
| `erro.equacao.parte_de_escalar` | Only a vector has .x, .y, .z and .mag, and this is a number. |
| `erro.equacao.regiao` | The region of {nome} must be one of these: {regioes}. |
| `erro.equacao.regiao_do_que` | {nome} is only calculated for what has a value at each point of the steady flow. |
| `erro.equacao.regiao_sem_valor` | What is inside the function has no value in the region {regiao}. |
| `erro.equacao.regiao_solta` | {nome} is a region, and is only used inside average, minimum, maximum or integral. |
| `erro.equacao.resultado_logico` | The equation gives a yes or no. To get a number write if(condition, value if yes, value if no). |
| `erro.equacao.resultado_vetor` | The equation gives a vector, and a drawing shows one number at each point. Choose a component, .x, .y or .z, or the magnitude, .mag. |
| `erro.equacao.sem_erosao` | {nome} comes from the impact erosion, which has not been calculated in this analysis yet. |
| `erro.equacao.sem_valor_nenhum` | The equation has no value at any point of the drawing. This comes from a division by zero, the root of a negative number or a logarithm of zero or less. |
| `erro.equacao.sequencia_do_que` | {nome} is only calculated for what changes with time or with the iterations. |
| `erro.equacao.sobra` | An operation is missing before {pedaco}. |
| `erro.equacao.unidade` | The program does not know the unit {pedaco}. |
| `erro.equacao.unidade_solta` | A unit only comes after a number, as in 10 [m/s]. |
| `erro.equacao.variavel_chamada` | {nome} is a variable, not a function. To multiply write *. |
| `erro.equacao.vazia` | Write the equation. |
| `erro.equacao.vetor_com_escalar` | There is a vector on one side and a number on the other: both must be of the same kind. |
| `erro.equacao.vetor_no_lugar` | A number goes here, and this is a vector. Choose a part of it: .x, .y, .z or .mag. |
| `erro.equacao.virgula` | A comma only separates the arguments of a function. The decimal separator is the point. |
| `erro.falta_propriedade` | The property {nome} is required for a phase that flows. |
| `erro.fora_do_dominio` | {nome} = {valor} is outside [{minimo}, {maximo}]. |
| `erro.gestao.base_componente` | The base analysis is of the component {componente}, which cannot be the base of the sand management: choose a component of the line. |
| `erro.gestao.densidades` | The density of the saturated sand ({saturada!r} kg/m³) has to be between that of the water ({agua!r} kg/m³) and that of the grain ({areia!r} kg/m³). |
| `erro.gf_carcaca_minimo` | The carcass factor must be at least {minimo!r} (got {valor}). |
| `erro.gf_menor_que_um` | The geometry factor must be at least 1 (got {valor}). |
| `erro.gf_sem_valor` | The custom geometry factor needs a value. |
| `erro.material.ensaio_nao_calculado` | The material K and n are missing: the test analysis that they come from is not calculated (recalculate it or correct its inputs) or was not chosen. |
| `erro.material.ensaio_tipo` | The material K and n must come from a material test analysis of the project. |
| `erro.material.falta` | The user-defined material needs {nome}. |
| `erro.material.sem_ensaio` | Choose the test analysis that the material K and n come from (create one in Tools → New material test analysis (K and n)…). |
| `erro.material.um_ensaio` | The material K and n must come from exactly one test analysis (the analysis depends on {n}). |
| `erro.material_desconhecido` | Unknown material: {chave}. |
| `erro.modo_fluido_desconhecido` | Unknown flow input: {chave}. |
| `erro.nao_finito` | {nome} must be a finite number (got {valor}). |
| `erro.nao_positivo` | {nome} must be greater than zero (got {valor}). |
| `erro.negativo` | {nome} must not be negative (got {valor}). |
| `erro.projeto.analise` | an analysis in the file has an invalid field "{detalhe}" |
| `erro.projeto.campo` | the project field "{campo}" has the wrong type |
| `erro.projeto.chave_repetida` | the key "{chave}" appears twice in the same object, so the file is ambiguous |
| `erro.projeto.ciclo` | the analyses depend on each other in a cycle (at "{detalhe}") |
| `erro.projeto.codificacao` | the file is not UTF-8 text (invalid byte at position {posicao}) |
| `erro.projeto.dependencia` | the analysis "{detalhe}" depends on itself or on an analysis that is not in the file |
| `erro.projeto.formato` | project format {formato} is not supported (this version reads format {esperado}) |
| `erro.projeto.id_repetido` | two analyses in the file have the same identifier "{detalhe}" |
| `erro.projeto.json` | the file is not valid JSON (line {linha}, column {coluna}) |
| `erro.projeto.nao_finito` | the file contains {valor}, which is not a valid JSON number |
| `erro.projeto.raiz` | the content is not a project (the file must hold one JSON object) |
| `erro.reducao_d2_maior` | The downstream diameter D2 ({d2}) must be smaller than D1 ({d1}). |
| `erro.reynolds_baixo` | Reynolds number {re!r} is too low for the model (turbulent flow required). |
| `erro.rho_p_obrigatoria` | The particle density must be given for {agente}. |
| `erro.riser.base_componente` | The base analysis is a {componente}: the riser needs a flexible pipe erosion analysis as its base. |
| `erro.riser.camada_campos` | Layer {camada}: wrong fields ({chaves}). |
| `erro.riser.camada_espessura` | Layer {camada}: the thickness must be greater than zero (got {valor!r} mm). |
| `erro.riser.camada_tipo` | Layer {camada}: unknown layer type "{chave}". |
| `erro.riser.camadas_lista` | The layers must be a list (got {tipo}). |
| `erro.riser.campo_texto` | {campo} "{texto}" is not a number (use a decimal point, no thousands separator). |
| `erro.riser.carcaca_dentro` | Layer {camada}: the carcass can only be the innermost layer. |
| `erro.riser.catenaria_campo` | The catenary needs {campo}. |
| `erro.riser.celula_camada` | Layer {camada}: the thickness "{texto}" is not a number (use a decimal point, no thousands separator). |
| `erro.riser.celula_ponto` | Point {ponto}: {campo} "{texto}" is not a number (use a decimal point, no thousands separator). |
| `erro.riser.familia` | Unknown product family "{chave}" (II or III). |
| `erro.riser.fonte` | Unknown profile source "{chave}". |
| `erro.riser.numero` | {campo} must be a finite number (got {valor!r}). |
| `erro.riser.ponto` | Point {ponto}: {erro} |
| `erro.riser.ponto_campos` | Point {ponto}: wrong fields ({chaves}). |
| `erro.riser.pontos_iguais` | Points {de} and {ate} are at the same position. |
| `erro.riser.pontos_lista` | The points must be a list (got {tipo}). |
| `erro.riser.poucos_pontos` | The profile needs at least {minimo} points to have a radius of curvature (got {n}). |
| `erro.riser.sem_raio` | No point of the profile has a finite radius of curvature (the profile is straight): the local radius cannot be used. |
| `erro.rota.base_componente` | The base analysis is a {componente}: its diameter is not the pipe inner diameter. Choose a base with a pipe component. |
| `erro.rota.celula` | Node {no}: {campo} "{texto}" is not a number (use a decimal point, no thousands separator). |
| `erro.rota.componente` | Node {no}: unknown component "{chave}". |
| `erro.rota.componente_na_ponta` | Node {no}: a bend or a blinded tee needs a pipe on both sides (not the first or the last node). |
| `erro.rota.deflexao_sem_componente` | Node {no}: the direction changes by {delta}° without a bend or a blinded tee (check the coordinates if the line should be straight). |
| `erro.rota.item_no` | Node {no}: {erro} |
| `erro.rota.item_trecho` | Straight pipe {de}–{ate}: {erro} |
| `erro.rota.linha` | Unknown line type "{chave}". |
| `erro.rota.no_campos` | Node {no}: wrong fields ({chaves}). |
| `erro.rota.nos_iguais` | Nodes {de} and {ate} are at the same point. |
| `erro.rota.numero` | Node {no}: {campo} must be a finite number (got {valor}). |
| `erro.rota.poucos_nos` | A route needs at least 2 nodes (got {n}). |
| `erro.rota.r_obrigatorio` | Node {no}: the bend needs the radius R in pipe diameters. |
| `erro.rota.r_positivo` | Node {no}: the bend radius R must be greater than zero (got {valor}). |
| `erro.rota.r_sem_curva` | Node {no}: R is only for a bend. |
| `erro.rota.reducao_no_fim` | Node {no}: a reducer only fits on the last node (downstream of it the diameter is another: start a new route). |
| `erro.rota.sem_deflexao` | Node {no}: the direction does not change here, so a bend or a blinded tee does not fit. |
| `erro.sem_escoamento` | There is no flow: liquid and gas are both zero. |
| `erro.sensibilidade_campo` | The input {campo} cannot be varied for this component. |
| `erro.sensibilidade_campo_vazio` | The input {campo} has no value in this case. |
| `erro.sensibilidade_faixa` | The range start ({inicio}) must be below its end ({fim}). |
| `erro.sensibilidade_pontos` | The number of points must be between {minimo} and {maximo} (received {n}). |
| `erro.sonda_inversa.base_componente` | The base analysis is of the component {componente}: this analysis needs an intrusive probe erosion analysis. |
