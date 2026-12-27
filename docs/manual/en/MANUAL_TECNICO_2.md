# Erosion Rate — Technical manual, part 2

Clauses 23 to 30 (the CFD, the user equations, the wall that recedes with the erosion, the layers and the carcass of the
flexible pipe), Annex A and the Bibliography. The edition, the Contents and Clauses 1 to 22 are in
[part 1](MANUAL_TECNICO.md). In Word and in PDF the manual is a single one.

## 23 CFD setup

Reference: DNV-RP-O501, Appendix C; D-2026-12-22-3; D-2026-12-22-4; D-2026-12-24-4.

The detailed erosion calculation, by computational fluid dynamics (CFD), comes in stages. This clause is that of the first one:
from the calculated base analysis (a route, a riser or a component) to the piece of geometry to be simulated. It has no new
erosion physics, does not simulate and does not use another program. The flow state is that of the base, a single one: $`U_p`$,
$`\rho_m`$ and $`\mu_m`$ of the mixture in the pipe of diameter $`D`$. Code: `core/cfd/dominio.py`, which calls the other modules of `core/cfd/`.

### 23.1 Hot spots

Code: `core/cfd/alvo.py`.

**The order** is that of the annual loss $`E_{L,y}`$ of the base, from the largest to the smallest; in a tie, or without a sand
rate, that of the relative loss $`E_{L,m}`$; then, that of the flow. A route puts in order every component and every straight pipe.
A riser calculated with the radius of the profile (see 16.3) puts every point with a finite radius, each with its own radius. With
the design MBR there is a single calculation for the whole line, and the order is that of the radius of the profile, from the
smallest to the largest. The target is the first of the order, or the one the user chooses; a chosen target that the base no longer
has is refused.

**The expected place of the impact** comes from the geometry of the model of the component. In the bend and in the flexible, with
$`R_c`$ the radius of the centre line in metres, $`\delta`$ the deflection and $`\alpha`$ the angle of Eq. (12.9), it is on the outer
wall, at this length of centre line counted from the start of the bend:

```math
s_{imp} = R_c\,\min(\alpha,\ \delta). \qquad (23.1)
```

With $`\delta < \alpha`$, the particle that goes straight passes the bend and hits the pipe after it: the place is at the end of the
bend, with the warning `aviso.cfd.alem_da_curva`. In the blinded tee, it is the blind end, in the direction of the run; in the
reducer, the cone, all around; in the weld and in the probe, their point; in the straight pipe, the wall all around; at a riser
point, the outer wall, at the point itself.

**The target region** is that of the component: the arc of the bend, the mouth of the tee, the cone; in a weld, the bead (see 24.4) and
$`1\,D`$ of pipe after it, without entering the next component; in a probe, the rod (see 23.5), or one point of the line when the input does not have its diameter; in a choke, the whole body (see 23.6). The straight pipe has no place worse
than another: the target is 10 diameters in the middle of it. At a riser point, it is the arc under the longest straight chord that fits in the bore, the stretch in which a particle that comes straight can
still hit the outer wall:

```math
L_{target} = 2R_c\,\theta,\qquad \cos\theta = \frac{R_c - D/2}{R_c + D/2},\qquad
\theta = \mathop{\mathrm{atan2}}\!\big(\sqrt{2R_c D},\ R_c - D/2\big), \qquad (23.2)
```

the chord that touches the inner wall and meets the outer one at $`\theta`$ on each side. The second form of $`\theta`$ does not lose
digits with $`R_c \gg D`$. It requires $`R_c > D/2`$. The user can give another length in the last two cases.

### 23.2 Centre line

Code: `core/cfd/linha_centro.py`, `tracado.py`, `biarcos.py`.

The centre line is made of exact pieces by arc length: the straight line, the circular arc and the stretch of catenary of
Eq. (16.6). None of them is sampled: only the screen takes points from them. The $`s`$ of the joints is the compensated sum of 16.1.

- **The route**: each bend is the arc tangent to the two straight pipes, which starts and ends at $`R\,D\tan(\delta/2)`$ from the
  node (see 19.3). The 3D drawing of the route shows a bend that does not fit as a corner; here it is refused
  (`erro.cfd.nao_cabe`): that line cannot be built.
- **The blinded tee** is a corner of the line: the run and the branch, of the same diameter, cross at the node. The mouth of the
  branch opens in the run at the distance $`b_1`$ before the node and ends at $`b_2`$ after it, where the blind leg starts; the branch
  is a whole pipe again at the larger of the two:\
  $`\displaystyle b_1 = \frac{D}{2}\tan\frac{\delta}{2},\qquad b_2 = \frac{D}{2}\cot\frac{\delta}{2}. \qquad (23.3)`$\
  With $`\delta = 90°`$, both are $`D/2`$.
- **The reducer** is the cone from $`D_1`$ to $`D_2`$, with the angle $`\alpha`$ of the wall, in the extension of the last straight pipe:\
  $`\displaystyle L_{cone} = \frac{D_1 - D_2}{2\tan\alpha}. \qquad (23.4)`$\
  With $`\alpha = 90°`$ there is no length: refused (`erro.cfd.reducao_brusca`).
- **The riser from the catenary** is the catenary itself. **The riser from points** passes through all of them with a continuous
  direction: at each inner point, the tangent is that of the circle through the three neighbouring points, the same one that gives
  the radius of Eq. (16.1). With $`v_1 = P_i - P_{i-1}`$ and $`v_2 = P_{i+1} - P_i`$,\
  $`\displaystyle t_i \propto \lVert v_2\rVert\,\frac{v_1}{\lVert v_1\rVert} + \lVert v_1\rVert\,\frac{v_2}{\lVert v_2\rVert}. \qquad (23.5)`$\
  At the two ends, the tangent is that of the circle of the neighbour. Between two consecutive points go two circular arcs with a
  common tangent at the joint (the biarc). With $`v = P_2 - P_1`$, $`t = t_1 + t_2`$ and the tangents of the two arcs of equal length
  $`d`$,\
  $`\displaystyle d = \frac{\lVert v\rVert^2}{v\cdot t + \sqrt{(v\cdot t)^2 + \lVert t_1 - t_2\rVert^2\,\lVert v\rVert^2}}, \qquad (23.6)`$\
  and each arc, which turns the angle $`\varepsilon`$, has the radius $`d/\tan(\varepsilon/2)`$. Points on a circle give back the
  circle, and points on a straight line, the straight line, with any spacing. Where the radius changes from one point to the next, the
  radius of the arcs is around the radius of the calculation, not equal to it: the analysis shows both.

### 23.3 Lengths

Code: `core/cfd/comprimentos.py`.

**Upstream** of the target, the minimum is the larger of two terms: the recycling distance $`L_{rec}`$ with a gap $`L_f`$, and the
distance $`L_p`$ in which the sand catches up with the flow.

The recycling: the inlet of the simulation copies the profile of a plane $`L_{rec}`$ further on, with the flow rate of the case imposed,
until it stops changing. The initial value is $`5\,D`$. **No published source fixes this number**: it is a choice of this program, in
sight and editable.

The gap is the straight pipe between the copied plane and the first component. A component disturbs the flow before it. A plane copied
there would hand that distortion back to the inlet, it would return to the plane with the flow, and the calculation would converge to a
flow that is not that of a long pipe. The disturbance of the pressure in a pipe (the Laplace equation, with a zero normal derivative at
the wall) is a sum of modes that fall upstream, at the distance $`x`$, as $`e^{-2jx/D}`$, with $`j`$ the zeros of the derivative of the Bessel
functions. The slowest one to fall, the one that a bend causes, has $`j = 1.8412`$: 2.5 % of it is left at $`1\,D`$ and 0.06 % at $`2\,D`$. The
gap is $`L_f = 2\,D`$, and Table 8 gives its measurement with the solver.

The sand: let $`w`$ be the difference between the velocity of the flow and that of the particle, and $`Re_p = \rho_m w\,d_p/\mu_m`$. With
the drag of Schiller and Naumann [4] up to $`Re_p = 1000`$,

```math
\frac{dw}{dt} = -\frac{w}{\tau}\big(1 + 0.15\,Re_p^{\,0.687}\big),\qquad \tau = \frac{\rho_p\,d_p^2}{18\,\mu_m}. \qquad (23.7)
```

The time $`t`$ in which $`w`$ falls from the initial value $`w_0`$ to $`w_0\,e^{-N}`$ has a closed form. With $`m = 0.687`$ and
$`B = 0.15\,Re_{p,0}^{\,m}`$,

```math
t = \tau\left[N + \frac{1}{m}\ln\frac{1 + B\,e^{-Nm}}{1 + B}\right]. \qquad (23.8)
```

Above $`Re_p = 1000`$ the drag coefficient is 0.44, constant, and

```math
\frac{dw}{dt} = -k\,w^2,\qquad k = \frac{3}{4}\,\frac{\rho_m}{\rho_p}\,\frac{0.44}{d_p},\qquad
t = \frac{1}{k}\left(\frac{1}{w_{final}} - \frac{1}{w_0}\right), \qquad (23.9)
```

until $`Re_p = 1000`$, where Eq. (23.8) goes on with what is left of $`N`$. The worst case is the particle released at rest, $`w_0 = U_p`$:

```math
L_p = U_p\,t,\qquad L_{upstream} = \max(L_{rec} + L_f,\ L_p). \qquad (23.10)
```

$`L_p`$ is an upper bound: the particle, slower than the flow the whole time, travels less than that. The initial $`N`$ is 5 ($`e^{-5} =
0.67\,\%`$). The program has a single fluid, the mixture, in the erosion calculation and here.

**Downstream**, the minimum is $`10\,D`$ after the last component. It is of the order of the distance the profile after a 90° bend takes
to become symmetric again (the $`10\,D`$ measured by Sudo and others, cited in [6]). It is a starting point: what decides is the check
that there is no backflow at the outlet, after the simulation.

**For comparison only**, the entrance length of a turbulent flow without recycling, by Bhatti and Shah [5]:

```math
L_h = 1.359\,D\,Re_D^{1/4}. \qquad (23.11)
```

It does not decide the cut: it measures whether a component left out is too close to the inlet. Below $`Re_D = 4000`$ it does not apply,
and the warning `aviso.cfd.re_baixo` says so. A length given by the user is used as given; below the minimum, with a warning.

### 23.4 Cut

Code: `core/cfd/recorte.py`.

The cut starts $`L_{upstream}`$ before the target, ends $`L_{downstream}`$ after it and is made longer until all of this holds; it is
never made shorter:

1. no component is cut in the middle;
2. between the inlet and the first component there is at least $`L_{rec} + L_f`$ of straight pipe: a component between the inlet and the
   plane it copies would enter the copy, and one right after the plane already disturbs it;
3. between the end of the last component and the outlet there is at least $`L_{downstream}`$.

Making it longer can bring one more component in, and the check starts again with it. Where the line ends before that, the cut goes on
with straight pipe of the same diameter, in the direction of the end, with a warning. The riser is curved all the time: the inlet gets
$`L_{rec} + L_f`$ of straight pipe tangent to it, and the upstream length asked for stays whole on the real curve. The nearest upstream
component left out comes with its distance to the inlet; at less than $`L_h`$, it goes with the warning `aviso.cfd.fora_perto`, which says
the length that brings it in.

**What the erosion analysis does not have** is an input of the setup: the length of the blind leg of the tee, counted from the mouth of
the branch, $`1\,D`$ at the start; of the weld bead, the height or the angle that the calculation of the base does not use (see 24.4); of the probe, the dimensions of 23.5; and of the choke, those of 23.6.

### 23.5 Rod of the probe

Code: `core/cfd/haste.py`.

The probe of the standard is an area exposed at an angle $`\alpha`$ (see 12.7). In the CFD it is a **rod**: a straight cylinder of radius $`r`$ that enters through the wall in the direction of the pipe axis, with its tip
cut by a plane that looks upstream and makes $`\alpha`$ with the flow. In the frame with its origin on the pipe axis, at the station of the rod, $`x`$ in the flow direction, $`y`$ towards the side where it enters and
$`z`$ sideways, the rod is the solid

```math
x^2 + z^2 \le r^2,\qquad y \ge y_t - x\tan\alpha,\qquad y_t = D\,\big(\tfrac12 - i\big), \qquad (23.12)
```

with $`i`$ the insertion, the distance from the wall to the middle of the tip in pipe diameters. The tip face is an ellipse of semi-axes $`r`$ and $`r/\cos\alpha`$, and its projection on the pipe section is the one the sand sees:

```math
A_h = \frac{\pi r^2}{\cos\alpha},\qquad A_h\sin\alpha = \pi r^2\tan\alpha. \qquad (23.13)
```

The angle is that of the base analysis. The rod diameter, the insertion and the side where it enters are inputs: the calculation of the standard does not depend on them, and none is suggested as right. The solid is convex, and from a point of the fluid there is a single distance to
it: to the side of the cylinder, to the plane of the tip or to the edge of the ellipse. The mesh and the grains use this exact surface.

### 23.6 Choke

Code: `core/cfd/caso_choke.py` (the inputs) and `guarnicao.py` (the geometry).

The erosion analysis of a gallery has four dimensions (see 12.9): the diameter $`D`$ of the inlet pipe, the outer radius $`R_o`$ of the cage, the gap to the body and the height of the gallery. The others are inputs of the setup, from the manufacturer; a missing one
comes out with its name, and nothing is simulated. The choke is the cage type: a cylindrical body of radius $`R_c = R_o`$ + gap, with the inlet pipe on its side, the cage in the middle and the outlet through the inside of the cage, downwards. In the frame of the cage axis, with $`Z`$ away from the
outlet and $`H`$ the height of the gallery:

- **the gallery** is $`R_o \le R \le R_c`$, $`\lvert Z\rvert \le H/2`$;
- **the bore** is $`R \le R_i`$, from its end, $`L_f`$ below the gallery floor, to the face of the plug, at $`Z_o`$. If the outlet pipe has another diameter, a cone joins them;
- **the windows** are round holes of diameter $`d_j`$ in the wall of the cage, pointing at its axis, in $`M`$ rows of $`N`$, with the middles of the rows at $`Z_k`$;
- **the plug** is a cylinder that fits closely inside the cage and covers what lies above $`Z_o`$. The opening is counted from the lower edge of the first row.

The open area adds, for each window, the segment of a circle that the edge of the plug leaves below it:

```math
A_j = N\,\frac{\pi d_j^2}{4}\sum_{k=1}^{M}\Big[1 - \frac{\arccos x_k - x_k\sqrt{1-x_k^2}}{\pi}\Big],\qquad x_k = \min\!\Big(1,\ \max\!\Big(-1,\ \frac{Z_o - Z_k}{d_j/2}\Big)\Big). \qquad (23.14)
```

**What is refused**, with the dimension that would do: a cage without thickness; an inlet pipe wider than the body, or less than $`0.05\,D`$ away from the floor or the ceiling; windows less than $`0.2\,d_j`$ from each other or less than $`0.05\,D`$ from the floor or the ceiling; a plug
that would go past the ceiling; and its edge too close to that of a window, less than 0.2 of its radius above the lower edge or from 0.9 to 1.02 of the radius above the middle. There a slit is left, or a wedge between the two walls, in which the cells do not fit.

**The target region** is the whole body. The centre line comes along the inlet pipe to the cage axis and leaves along it. In the passage of the fluid through the geometry, Eq. (25.8), the body enters through its volume $`𝒱`$, with $`4\,𝒱/(\pi D^3)`$, because there the mean velocity does not follow the line.

## 24 CFD mesh

Reference: DNV-RP-O501, Appendix C, C.6 and C.10; D-2026-12-22-4; D-2026-12-24-4.

The mesh is structured, made only of hexahedra: one section, carried along the exact centre line of 23.2 in stations. The program
calculates the place of every point. The block generator of the solver only builds the cells, from a reference drawing with the same
connections and straight edges; then the program puts each point in its place. This way the wall lies on the exact surface (the
cylinder, the torus, the cone, the arc of the bead), which the arc edges of the generator do not give in the middle of a face curved
in both directions. Code: `core/cfd/projeto_malha.py`, which calls the other modules of `core/cfd/`.

Around the rod of a probe and in the body of a choke, the cells belong to no pipe: the program itself makes the whole mesh there, point by point and cell by cell (see 24.8 and 24.9).
The initial values of the inputs are not values of the standard, which asks for a study with different meshes (DNV-RP-O501, C.6): all of
them can be edited.

### 24.1 Height of the first cell

Code: `core/cfd/camada_limite.py`.

The $`y^+`$ asked for is that of the centre of the first cell, at half of its height $`h_1`$, with the friction of the developed flow in a
smooth pipe:

```math
y^+ = \frac{h_1}{2}\,\frac{\rho_m\,u_\tau}{\mu_m},\qquad u_\tau = U\sqrt{\lambda/8}, \qquad (24.1)
```

with $`U`$ the velocity at the widest diameter of the domain, where the flow is slowest. The same height holds in the whole mesh, and the
$`y^+`$ is larger where the pipe is narrower: close to four times when the diameter halves. Asked for at the widest place, it does not fall
below the value asked for in any straight run; the screen also shows that of the narrowest place. The friction factor $`\lambda`$, that of Darcy, is the one of McKeon, Zagarola and Smits [7] for
$`10\cdot10^3 \le Re \le 30\cdot10^6`$, solved by iteration,

```math
\frac{1}{\sqrt\lambda} = 1.920\,\log_{10}\!\big(Re\sqrt\lambda\big) - 0.475 - \frac{7.04}{\big(Re\sqrt\lambda\big)^{0.55}}, \qquad (24.2)
```

and the one of Blasius [8] for $`4000 \le Re < 10\cdot10^3`$:

```math
\lambda = 0.3164\,Re^{-1/4}. \qquad (24.3)
```

Below $`Re = 4000`$ the $`y^+`$ does not give the height, which must be given. It is an estimate: in a bend the friction varies around the
pipe, and the real $`y^+`$ only comes from the simulation.

**The range of the $`y^+`$.** The wall law assumes the centre of the cell in the logarithmic region: $`y^+ \ge 30`$ (Pope [9], chapter 7)
and $`y^+ \le 0.12\,R^+`$, with $`R^+ = \rho_m u_\tau D/(2\mu_m)`$ [7]. The upper limit is that of the narrowest place, the middle of a
weld bead included: there the centre of the cell may not lie more than 0.12 radius from the wall. Outside the range, there is a warning.
The initial value is 50.

**The grain.** A first cell of the same order of magnitude as the grain gives a non-physical result (DNV-RP-O501, C.6). The standard
does not say how much «the same order» is: here it is the ratio between the two below 10, either way. The warning gives the $`y^+`$ values
that take the cell out of this range, when the logarithmic region has room for them.

### 24.2 Section

Code: `core/cfd/secao_malha.py`, `varredura.py`.

The section is the «O» mesh: from the wall to the axis, the layers, the transition and the core. All of them have the same number of
faces around,

```math
n_{around} = 8\left\lceil\frac{\pi}{8\,t_{target}}\right\rceil, \qquad (24.4)
```

with $`t_{target}`$ the size asked for on the target wall, in diameters. The initial value, 0.033, puts three faces in the disc of
$`0.1\,D`$ over which the erosion at the hot spot is averaged (DNV-RP-O501, C.10).

- **The layers** are rings parallel to the wall, and the lines of the mesh are perpendicular to it. Cell $`k`$ has the height
  $`h_1 g^{k-1}`$, with $`g`$ the growth ratio. Without a number asked for, they stop when the cell reaches the size of those of the core, or
  at the largest thickness: half of the smallest radius, and what fits at the corners of the wall (see 24.4) and in a tee (see 24.5).
- **The core** is a square with arched sides, with $`n_{around}/4`$ cells on each side. Its corner is at 0.6 of the inner radius of the
  layers, and each side is an arc of 30°: the three blocks that meet at the corner make 120° with each other.
- **The transition** takes the last ring to the core, with as many cells as it takes for the height not to grow by more than $`g`$ from one
  to the next.

The section is symmetric about two diameters and about the two diagonals. It is oriented by the plane of the bend of the target or, with
a tee in the cut, by that of the tee: a mesh that is not symmetric can divert the flow (DNV-RP-O501, C.6). Its directions go along the
line without turning around the tangent (parallel transport), exact in each plane piece. Bends that lie in another plane give a warning,
with the angle.

In a flexible pipe, the mesh is that of a smooth bore of diameter $`D`$, with a warning, as long as the exact carcass is not asked for (Clause 30).

### 24.3 Sizes along the line

Code: `core/cfd/estacoes.py`, `projeto_malha.py`.

The target, with a margin on both sides, each component and the straight pipe have, each one, a cell size $`h_i`$ in a range of the line.
Between the ranges the size grows with the distance:

```math
h(s) = \min_i\big[h_i + \ln(g)\,d_i(s)\big],\qquad I = \int\frac{ds}{h(s)}, \qquad (24.5)
```

with $`d_i(s)`$ the distance from $`s`$ to range $`i`$. $`I`$ counts the cells, and the stations are at equal steps of it, at most 1. Where $`h`$
grows with the slope $`\ln g`$, a step $`\Delta I`$ makes each cell $`g^{\Delta I} \le g`$ times the previous one. $`h`$ is piecewise linear, and
the integral and its inverse are exact.

No cell measures more than $`950\,h_1`$ on the wall: the checker fails an aspect ratio above 1000, and the standard warns against it
(DNV-RP-O501, C.6). When the limit shortens the size asked for, there is a warning. Around the pipe the number of faces is a single one,
and above the same limit the warning says to change the inputs.

**Next to the two mouths of a cone** the wall has a sharp edge, and the fluid turns there over a distance of the order of its own distance from the wall
(see 26.3). The cell that touches the edge measures the height $`h_1`$ of the first cell along the pipe, and the next ones grow from it by Eq. (24.5). The
mesh study (see 26.7) thus refines the edge as well. The feet of a weld bead do not need this: with cells ten times shorter there, the peak of the
erosion was the same (see 26.3).

### 24.4 Wall, corners and weld bead

Code: `core/cfd/parede.py`, `cordao.py`, `malha_tubo.py`.

**The bead** goes around the pipe on the inside. The erosion analysis has its height $`h`$ (in the calculation of the downstream side) and
its angle $`\alpha`$ (in that of the face), and neither gives the shape. The profile is the arc of a circle that rises from the wall with
the angle $`\alpha`$ at both feet and has the height $`h`$ in the middle. The radius of the arc and the width of the bead along the pipe are

```math
\rho_c = \frac{h}{1 - \cos\alpha},\qquad b = 2\rho_c\sin\alpha = \frac{2h}{\tan(\alpha/2)}. \qquad (24.6)
```

At least 12 equal cells go along it.

**On a cone and on a bead**, the lines of the layers follow the normal of the wall, and not the perpendicular to the axis. At a corner, the
line goes from the corner to the crossing of the parallels of the two walls: between two straight walls that change direction by $`\gamma`$,
at the depth $`e`$, it moves $`e\tan(\gamma/2)`$ to each side. The shift fades out over 3 times itself along the wall, and the layers do not
exceed the thickness at which the shifts of two consecutive corners still fit between them.

### 24.5 Tee

Code: `core/cfd/esquadria.py`, `pernas.py`, `topologia.py`.

The run, the branch and the blind leg are three pipes of the same section, mitred by the three planes in which the cylinders meet. The
planes all pass through the diameter perpendicular to the plane of the tee, at the crossing of the axes. At the distance $`x`$ from this
diameter, with $`\delta`$ the change of direction and $`t = \tan(\delta/2)`$, the point is, along the axis of each pipe, at

```math
z_{run} = -t\,x,\qquad z_{branch} = t\,x\ \text{or}\ x/t,\qquad z_{blind} = x/t, \qquad (24.7)
```

on the branch side (the branch has $`t\,x`$ upstream and $`x/t`$ downstream), and at 0 in the run and in the blind leg on the other side. At
$`x = D/2`$ they are the corners of the mouth of Eq. (23.3). The stations go from flat to this cut in a zone that runs from the crossing to
the corner of the mouth plus $`1\,D`$, or less, if another component is near. In the layers the line stays perpendicular to the wall and
only tilts close to the cut.

The end of the blind leg is a plane, with a first cell of height at most $`h_1`$. The target wall of a tee is that of the three pipes in
these zones, with the end.

**The limits**: $`45° \le \delta \le 135°`$, because the non-orthogonality at the cut is close to $`90° - \delta/2`$ and, to the other side,
to $`\delta/2`$; and two tees of the same cut with the branches at a multiple of 90° from each other around the pipe, because the fold of
each one has to be a line of the mesh. Outside them there is no mesh, with the reason.

### 24.6 Mesh check

Code: `core/cfd/qualidade.py`, `referencia.py`, `execucao/gerar_malha.py`.

Before accepting the mesh, the program reads the report of the checker of the solver and checks that:

- the checker passes it;
- the largest non-orthogonality is not above 70°, the aspect ratio is not above 1000 and the skewness is not above 4: these are the
  limits of the checker itself, which between 70° and 90° only counts the faces;
- the cells, the points, the faces of each wall and the volume are those the program calculated; the volume, with a relative tolerance
  of $`10^{-9}`$.

**The ratio between neighbouring cells** along the pipe does not exceed $`g`$ where the wall is smooth. At the start of a bend, the side of
the cell on the inner wall goes at once to $`1 - D/(2R_c)`$ of that of the centre line; at a corner of the wall, the line moves sideways. The
local ratio is then larger than the one asked for, and Table 5 gives the largest of each geometry.

Table 5 — The largest ratio between two neighbouring cells along the pipe, with $`g = 1.2`$ and the initial inputs

| geometry (D = 0.0978 m, gas at 29.3 m/s) | largest ratio | where |
|---|---|---|
| straight pipe | 1.20 | where the size changes |
| 5 D bend | 1.20 | where the size changes |
| 1.5 D bend | 1.51 | at the start of the bend, on the inner side |
| 0.8 D bend | 2.72 | at the start of the bend, on the inner side |
| 30° reducer | 1.77 | at the corner of the cone |
| 60° reducer | 1.97 | at the corner of the cone |
| 3 mm bead at 60° | 1.67 | at the foot of the bead |
| 90° tee, 1 D blind leg | 1.20 | where the size changes |
| 45° tee, 1 D blind leg | 1.20 | where the size changes |
| 90° tee, 0.2 D blind leg | 2.18 | in the blind leg |

**The memory** shown on the screen is an estimate: 1 kB (1000 bytes) per cell to generate the mesh and 2 kB to simulate the flow. The measured
values, with meshes of 0.23, 0.56 and 2.12 million cells, went from 862 to 975 bytes and from 1565 to 1942 bytes. The program does not limit the size
of the mesh by the computer; it only refuses the mesh that exceeds the 32-bit indices, when the installed solver is the 32-bit one.

### 24.7 Mesh on disk

Code: `execucao/pastas.py`, `estado.py`, `ambiente.py`, `processo.py`, `core/cfd/caso_disco.py`.

The folder of a case has the dictionaries of the solver, the mesh, what each utility wrote and `caso.json`, the record of the program: the
version of the solver, the measured quality and the fingerprint of the mesh (SHA-256 of everything that decides the place of the points).
It is the fingerprint that says whether the mesh on disk is that of the current inputs. The project keeps only the path of the folder,
relative to the project file when the folder is under the same folder. The flow (Clause 25) stays in the same folder, with its record in the
same file, and the impact erosion (Clause 26), in a folder inside it; a new mesh deletes both.

A folder calculated on one computer opens on another as that of the same inputs, also from Windows to Linux and the other way round. The
mathematics libraries of the two differ in the last bit of a sine, and the SHA-256 of the same points is then another one. So each fingerprint
also carries a signature of the same numbers: three weighted sums of each matrix, compared with a tolerance of $`10^{-9}`$ of what is summed, and
what is an integer or a text compared as equal or not. What was recorded before version 1.0.0 has no signature and is recognised only where it
was calculated. Code: `core/cfd/digital.py`.

The new mesh is made in a folder next to it and only takes the place of the previous one after it is checked. The program only writes in a
folder that is new, empty or its own, and does not delete one that has files from elsewhere. The solver is a separate process, without a
terminal, with an environment built by the program: no variable of another installation gets through.

### 24.8 Around a rod

Code: `core/cfd/sonda/`.

The pipe mesh opens in a box from wall to wall around the rod (see 23.5). The cells of the middle columns of the section leave it, and others enter (Figure 5): a **shell**, in layers from the contour of the box to the cylinder
of the rod, in progression from $`h_1`$; and, below the tip, where there is no rod, the continuation of the shell inwards and a square **core**. The points of the contour of the box are those of the pipe mesh, and nothing changes outside it but their place: over a
distance of up to $`1.8\,D`$ on each side, the core of the section widens, goes up or down with the tip and tightens the rows at its height. The first cell measures $`h_1`$ on the pipe wall and on the side of the rod, and from $`h_1`$ to $`1.14\,h_1`$ on the tip face.

![Figure 5 — The mesh around the rod of CFD setup 3, cut along the pipe axis](../figuras/en/cfd_sonda_malha_corte.svg)

- **What it serves**: a rod diameter from 2 % to 30 % of $`D`$; $`\alpha \le 60°`$ and $`r\tan\alpha \le 0.16\,D`$; and $`\lvert y_t\rvert + r\tan\alpha \le 0.25\,D`$. Outside that the cells become too skewed, and the message gives the limit of the case. The rod needs straight pipe in the
  box and $`1\,D`$ more of unchanged wall on each side, and a cut has only one.
- **The shape**. How far the box goes past the rod, and where the core lies, change with $`r`$, $`\alpha`$ and $`y_t`$ by a single rule, taken from a search in 18 rods for the smallest non-orthogonality. At the corners of these limits, with the first cell from $`5\cdot10^{-5}`$ to $`10^{-3}\,D`$, the
  largest was 68.5°.
- **The thin cells do not become skewed.** The levels near the tip move with it in full, and the others less and less up to the walls: with $`u`$ the part of the distance to the wall, a level moves $`2u-u^2`$ of what the tip moves. With $`u`$, in proportion, the height of the cells next to it would change from one side
  of them to the other, and with cells of $`5\cdot10^{-5}\,D`$ the non-orthogonality went past 80°.

The checker of the solver checks this mesh like the others (see 24.6). What it lacks of the volume of the pipe is that of the rod, with the error of the chords between the points, which falls with the square of the number of faces around.

### 24.9 In a choke

Code: `core/cfd/choke/`.

The body of a choke (see 23.6) is made of blocks of hexahedra that meet at the same points, without a seam (Figure 6): the gallery, a grid around the cage; a block in each window, from the gallery to the bore; another one at the mouth of the inlet pipe; and the bore, with the section of a pipe.

![Figure 6 — The mesh of the choke of CFD setup 4, cut in the middle of the open part of the windows](../figuras/en/cfd_choke_malha_secao.svg)

- **The layers of a round hole.** The contour of a block has four corners, and a circle, none. The block is lined: the points of the outer faces stay where they are, the inside shrinks, and between the two enter the layers of the wall, a stack on top of each face. It is the inflation of a dual layer of the mesh,
  by Mitchell and Tautges [54].
- **The plug.** A sheet of layers follows its face. Where it cuts a window, the sheet leaves through its edge and goes up in the middle of the cage wall to the top of the window. The edge is a line of the mesh, and the recess above it, up to the covered window, also has cells. On the way up there is no wall, and
  the jet of the window crosses the sheet: there it takes 0.45 of the cell that it cuts, in equal layers, because cells much thinner than their neighbour let the calculation in time find pressures that do not exist (see 25.7).
- **The sizes** are those of the target. The first cell of the windows, in which the flow is much faster, is smaller in the ratio that gives the same $`y^+`$ there, with the velocity $`Q_m/A_j`$ in a pipe of their diameter, down to a quarter of that of the other walls.
- **The shape of the blocks** changes how far each one goes into the gallery and how much it shrinks, without changing the geometry or the number of cells. The program tries three, always in the same order, and keeps the first with a non-orthogonality up to 67°, or the one with the smallest. The same inputs always give the same mesh.
- **What does not fit.** In 54 chokes drawn at random, with a gallery gap of at least $`0.2\,D`$, 48 stayed below 70° and 6 went past it, up to 73.3°. The checker refuses those, and the program says why. In narrower galleries this is more common. Changing the size of the cells of the target or the position of the plug
  usually solves it; when it does not, the choke gets no mesh.

## 25 CFD flow

Reference: DNV-RP-O501, Appendix C, C.1 to C.7; D-2026-12-23-1; D-2026-12-24-2; D-2026-12-24-3; D-2026-12-24-4.

The flow is that of a single fluid, on the mesh of Clause 24, solved by the solver installed on the computer. Its density is constant or, on request, changes with
the pressure and the temperature (see 25.8). It is calculated as a steady flow and, where that does not settle, also in time (see 25.7). The program writes the whole case, follows the solver while it runs, decides when the calculation has converged and checks the
result. Code: `core/cfd/caso_escoamento.py` (the inputs), `escrita_escoamento.py` (the files) and `execucao/simular.py` (the run).

The sand is not in it: it runs afterwards, in the flow already calculated (Clause 26).

### 25.1 Fluid and turbulence model

Code: `core/cfd/fluido.py`.

The fluid is the mixture of the erosion analysis below it, with its $`\rho_m`$ and $`\mu_m`$ (see 9.1), as the standard admits for a
simulation of a single fluid (DNV-RP-O501, C.3 and C.7). The flow rate is also its own, and the average velocity at the inlet is $`V_m`$.

The flow equation is the Reynolds-averaged Navier-Stokes one, with the k-ω SST model of Menter [10], in the 2003 form [11]. The
«automatic» model looks at the Reynolds number at the narrowest and at the widest diameter of the domain: it is laminar when neither
exceeds 2300, and turbulent in the other cases. Between 2300 and 4000 neither of the two describes the flow, and there is a warning.

**When the constant density does not serve.** In a homogeneous mixture with the gas fraction
$`\alpha_g = V_{gs}/V_m`$, the speed of sound $`c`$ is that of Wood [12]:

```math
\frac{1}{\rho_m c^2} = \frac{\alpha_g}{K_g} + \frac{1-\alpha_g}{K_l},\qquad Ma = \frac{U}{c} \approx U\sqrt{\frac{\alpha_g\,\rho_m}{P}}, \qquad (25.1)
```

with $`K_g`$ and $`K_l`$ the bulk moduli of the gas and of the liquid, $`P`$ the absolute pressure and $`U`$ the average velocity at the
narrowest diameter. The second form uses $`K_g = P`$, that of an ideal gas at constant temperature, and leaves the liquid out, because it is
thousands of times less compressible. Without droplets to hold the temperature, $`K_g = \gamma P`$, and the real $`Ma`$ is $`\sqrt\gamma`$ times
smaller: the calculation errs on the side of warning early. Above $`Ma = 0.3`$, the density changes by more than $`Ma^2/2 = 4.5\,\%`$ between
the fluid that flows and the fluid that stops at the wall, and there is a warning. Without the pressure, the calculation is not made, and
a warning says so. What solves it is the density that changes (see 25.8).

### 25.2 Boundary conditions

Code: `core/cfd/contorno.py`.

- **Inlet.** At each iteration it copies the velocity, the $`k`$ and the $`\omega`$ of the plane at the recycling distance ahead (see 23.3),
  and the velocity is multiplied so that its average over the section is $`V_m`$. The flow reaches the target developed, without any
  correlation. The point copied for each face is the one at the same place of the section: between the two planes there is only straight
  pipe.
- **Outlet.** Zero pressure: that of the solver is $`p/\rho_m`$, counted from the outlet and without the weight of the column of fluid,
  which does not change the flow of a fluid of constant density. The fluid that tries to come back through the outlet enters at rest, and
  the program counts it (see 25.5).
- **Wall.** Zero velocity. With the k-ω SST, the wall law over the first cell, smooth or with the roughness $`k_s`$, in equivalent sand
  grain. The roughness lowers the velocity near the wall by $`\Delta U^+ = \frac{1}{\kappa}\ln(1 + C\,k_s^+)`$, with
  $`k_s^+ = \rho_m u_\tau k_s/\mu_m`$ and $`C = \sqrt8/(3.7 \cdot 2.51) = 0.3046`$: it is Colebrook's formula, Eq. (25.6), written on the scale of the wall.
  The roughness law of the solver has this form only above 90; below, it follows the tests with equal sand grains, and with the constant it
  recommends, 0.5, the friction came out 13 % below Colebrook's with $`k_s`$ = 0.05 mm and 9 % above it with 0.5 mm. As only the product of the
  constant and the grain height enters the first form, the program writes a height $`10^6`$ times larger and a constant $`10^6`$ times smaller.

The starting turbulence is that of the logarithmic region of a developed smooth pipe (Pope [9], chapter 7), at $`0.1\,D`$ from the wall:

```math
k = \frac{u_\tau^2}{\sqrt{C_\mu}},\qquad \omega = \frac{u_\tau}{\sqrt{C_\mu}\,\kappa\,(0.1\,D)},\qquad C_\mu = 0.09,\ \kappa = 0.41, \qquad (25.2)
```

with the $`u_\tau`$ of Eq. (24.1). It only decides where the calculation starts from.

### 25.3 Numerics

Code: `core/cfd/numerica.py`.

- **The convection** is second order, because the standard asks for care with numerical diffusion (DNV-RP-O501, C.4 and C.5): each face
  takes the value of the cell the fluid comes from, carried to the face with the gradient [13]. This gradient is limited, so that the
  value carried does not go beyond those of the neighbouring cells [14].
- **The other gradients** are those of Gauss, without a limit. With that of the pressure also limited, the pressure drop of a blind tee
  became 5 to 7 % larger and changed by 2 % with the relaxation, and the residual of the pressure stopped at $`4\cdot10^{-4}`$.
- **The pressure and the velocity** are coupled by SIMPLEC [15], with the pressure, the velocity and the turbulence relaxed, 0.7 at the
  start. SIMPLEC does without the relaxation of the pressure in a mesh whose faces are perpendicular to the line between the centres of the
  cells. On an inclined face, part of the gradient of the pressure comes from the previous iteration: in a blind tee of 330 048 cells, with
  faces up to 48.6° away from that position, the calculation without this relaxation diverged in 136 iterations. In the converged result,
  the previous pressure is the current one, and the relaxation does not change it.
- **The start** is the potential flow on the same mesh. Its equation has the matrix of the pressure and is solved like it, by conjugate gradients
  with one multigrid cycle. Without the multigrid, in a cut 84 $`D`$ long with 2.1 million cells, it did not converge in 1000 iterations, and the
  calculation started from a wrong flow.
- **In parallel**, each process takes a slice of the pipe with the same number of stations; the division is a calculation, not a search,
  and is the same on any computer (`core/cfd/decomposicao.py`).

### 25.4 Convergence

Code: `core/cfd/convergencia.py`, `monitores.py`.

The calculation has converged when the residuals are below the limit **and** the monitors have settled. The program looks every 50
iterations, counted from where the run starts: those at which the solver writes the fields. The result is that of the first one at which
this happened.

**The residuals.** The solver divides the residual $`r`$ of each equation by the size of its terms. That of a velocity component that hardly
exists, such as the transverse ones in a straight pipe, is divided by almost nothing. For this reason each component is weighted by its
size:

```math
R_i = r_i\,\frac{\max|U_i|}{\max_j \max|U_j|}, \qquad (25.3)
```

with the maxima taken over the domain. The largest of the last 10 iterations counts.

**The monitors.** Over the window asked for, the pressure drop from the inlet to the outlet and the average shear stress on the target
wall vary by less than the fraction asked for,

```math
\frac{\max M - \min M}{\max|M|} \le v, \qquad (25.4)
```

and the flow rate at the outlet is that of the inlet to within the same fraction $`v`$.

**The initial values** come from simulating different geometries far beyond the stop and looking at where each criterion would stop. Table 6
gives, for $`10^{-3}`$ on the residuals and $`v = 0.1\,\%`$ over 100 iterations, the iteration at which the calculation stops and by how much the
pressure drop and the shear stress at the target differ there from the average of the last 100 iterations of the run. For the geometries that do
not stop, the last two columns say how much the pressure and the shear stress still move around their average in those 100 iterations (±).

Table 6 — Where the calculation stops with the initial criteria, and the difference from the continued run

| geometry | cells | stops at iteration | pressure drop | shear at the target |
|---|---:|---:|---:|---:|
| straight pipe | 138368 | 450 | 0.00 % | +0.01 % |
| 1.75 D bend | 85376 | 450 | −0.03 % | +0.01 % |
| the same bend, $`y^+ = 50`$ | 111360 | 700 | 0.00 % | 0.00 % |
| 0.8 D bend | 74336 | does not stop | ±0.08 % | ±0.01 % |
| two 1.5 D bends in a row | 107456 | 500 | −0.02 % | −0.01 % |
| 30° reducer | 106176 | 400 | −0.01 % | +0.01 % |
| 60° reducer | 89984 | 350 | −0.01 % | +0.03 % |
| 3 mm bead at 60° | 81280 | 450 | −0.03 % | 0.00 % |
| 3 mm bead at 5° | 81664 | 450 | −0.02 % | +0.01 % |
| 3 mm bead at 90° | 83200 | 500 | 0.00 % | 0.00 % |
| 20 mm bead at 60° | 81920 | does not stop | ±0.08 % | ±0.02 % |
| 3 mm bead, target downstream of it | 81280 | 450 | −0.03 % | 0.00 % |
| two beads in a row | 92160 | 450 | −0.03 % | 0.00 % |
| 90° tee, 1 D blind leg | 95680 | 700 | −0.03 % | 0.00 % |
| the same tee, $`y^+ = 50`$ | 131520 | 900 | +0.04 % | −0.01 % |
| 45° tee, 1 D blind leg | 96096 | 600 | +0.14 % | −0.22 % |
| 120° tee, 1 D blind leg | 100096 | does not stop | ±5.05 % | ±1.65 % |
| 90° tee, 0.2 D blind leg | 81984 | does not stop | ±9.18 % | ±5.77 % |
| two 90° tees in a row | 135424 | does not stop | ±1.24 % | ±0.02 % |
| tee and bend, target at the tee | 107456 | 750 | +0.26 % | +0.01 % |
| tee and bend, target at the bend | 106720 | 850 | +0.10 % | +0.01 % |
| tee and reducer, target at the tee | 149952 | 700 | +0.01 % | +0.03 % |
| bead, tee and bead, target at the tee | 145824 | does not stop | ±0.23 % | ±0.02 % |
| flexible pipe, smooth bore | 143936 | 400 | 0.00 % | 0.00 % |
| riser, at the touchdown point | 156000 | 400 | 0.00 % | 0.00 % |
| riser that changes plane | 167232 | 400 | 0.00 % | 0.00 % |

The gas is that of Table 5, with a $`y^+`$ four times that of the two rows that state it; the flexible pipe and the riser have their own fluid
and size.

The monitors decide. In the bend with $`y^+ = 50`$, all the residuals are already below $`10^{-3}`$ at iteration 350, with the pressure drop still
moving by 3.3 %. With the monitors at 0.5 % instead of 0.1 %, the 0.8 D bend would stop at iteration 400, with the pressure drop 1.3 % below
that of the end. And tightening the residuals improves nothing. At $`5\cdot10^{-4}`$, all those that stop still stop at the same iteration.
At $`10^{-4}`$, the pipes, the bends, the reducers and the beads that stop still stop where they did, and five of the cuts with a tee never
stop: their pressure residual stays between $`1.5\cdot10^{-4}`$ and $`2.8\cdot10^{-3}`$ however long the calculation goes on.

Those that do not stop are of two kinds. The 0.8 D bend, the 20 mm bead and the tee between two beads still move a little, and an accepted
variation of 0.2 % instead of 0.1 % would make them stop, between iterations 700 and 800. In the other three, not even the pressure residual
falls to $`10^{-3}`$: the flow does not settle. In both cases the program goes on to the maximum number of iterations, says that the calculation
did not converge, and warns how much the pressure and the shear stress still move.

**A flow that does not settle.** The simulation looks for a flow that does not change in time, and not every flow is like that. The
measured case is a 90° blind tee with a blind leg 0.2 D long beyond the branch mouth (gas at 29.3 m/s in a 97.8 mm pipe, 81 984 cells).
With 17 different numerical set-ups (the relaxation, the gradient limit, the order of the convection, the pressure corrections), the
inlet pressure kept moving, by 13 % to more than 100 % of its average from the lowest to the highest value. The same mesh, simulated in time
with the same turbulence model, shows that the iteration is not the cause: the flow stays nearly symmetric until about 45 $`D/V_m`$, with the
pressure within ±3 % of its average, and then the asymmetry grows by itself and the flow starts to swing from side to side. Between 55 and
90 $`D/V_m`$, the inlet pressure went from −23 % to +57 % of its average in time, and the shear stress on the target from −16 % to +17 %. The
average of the last five hundred iterations of the steady calculation was 14 % above that average in time: an average of iterations is not an
average in time, and the program does not make one. It shows the last iteration, says that the calculation did not converge and warns how
much the pressure and the shear stress are still moving (Annex A of the user manual, `aviso.cfd.nao_assentou`). The true average is that of the
flow in time (see 25.7). With the initial blind leg, 1 D, the same tee converges.

### 25.5 Run

Code: `execucao/simular.py`, `core/cfd/partida.py`, `execucao/medir_processos.py`.

- **Stopping and continuing.** Stop makes the solver write the iteration it is at. The fields of the processes are joined into one, and
  the calculation goes on from them, also with another number of processes or another criterion. After a crash of the program or of the
  computer, or a failure of the disk, it goes on from the last complete write.
- **Whose result it is.** A fingerprint (SHA-256) of the mesh, the fluid, the velocity, the model, the roughness and the recycling distance
  says whether the flow on the disk is that of the current inputs. The relaxation and the criteria are left out: they only change the way
  the calculation goes and where it stops.
- **The backflow.** If the calculation ends with the fluid coming back through the outlet, the outlet is too close to what disturbs the
  flow. The program lengthens it, makes the mesh again, takes the fields to it (each new cell takes those of the previous cell at the same
  place of the pipe) and goes on, until there is no backflow or up to the number of times asked for. The backflow is the share of the flow
  rate that comes back: $`(\sum|q| - \sum q)/2`$ over the faces of the outlet, divided by the flow rate at the inlet.
- **The number of processes.** Without a choice, it is the number of physical cores available to the program. The measurement makes the first
  iterations with all of them, three quarters, half and one quarter, on a copy of the mesh, and keeps the smallest number among those that
  tie to within 5 %.

### 25.6 Checks of the flow

Code: `core/cfd/resultado_escoamento.py`.

**The friction** on the inlet stretch, between the inlet and the plane it copies from, against that of the developed pipe:

```math
\lambda = \frac{8\,\bar\tau}{\rho_m V_m^2}, \qquad (25.5)
```

with $`\bar\tau`$ the average shear stress on the wall of this stretch. The reference is $`64/Re`$ in laminar flow; Eq. (24.2) or Eq. (24.3)
in smooth turbulent flow; and, with a rough wall, that of Colebrook [16], solved by iteration:

```math
\frac{1}{\sqrt\lambda} = -2\log_{10}\!\Big(\frac{k_s}{3.7\,D} + \frac{2.51}{Re\sqrt\lambda}\Big). \qquad (25.6)
```

Above a 10 % difference there is a warning. It is the proof that the recycled inlet has reached the developed flow and that the mesh at the
wall serves the model. Table 7 gives the check in straight pipes.

Table 7 — The friction factor of the inlet stretch against that of the developed pipe

| $`Re`$ | model | $`k_s`$ [µm] | around × layers | $`y^+`$ | λ computed | λ reference | difference |
|---:|---|---:|---:|---:|---:|---:|---:|
| 500 | laminar | 0 | 32 × 4 | – | 0.128260 | 0.128000 | +0.20 % |
| 500 | laminar | 0 | 64 × 5 | – | 0.128081 | 0.128000 | +0.06 % |
| 2000 | laminar | 0 | 32 × 4 | – | 0.032068 | 0.032000 | +0.21 % |
| 50000 | k-ω SST | 0 | 32 × 1 | 47.3 | 0.019632 | 0.021094 | −6.93 % |
| 500000 | k-ω SST | 0 | 32 × 4 | 195.4 | 0.012660 | 0.013362 | −5.26 % |
| 500000 | k-ω SST | 0 | 32 × 8 | 97.6 | 0.012558 | 0.013362 | −6.02 % |
| 500000 | k-ω SST | 0 | 32 × 11 | 48.2 | 0.012378 | 0.013362 | −7.36 % |
| 500000 | k-ω SST | 0 | 32 × 14 | 28.1 | 0.012087 | 0.013362 | −9.54 % |
| 500000 | k-ω SST | 0 | 64 × 5 | 97.9 | 0.012554 | 0.013362 | −6.05 % |
| 500000 | k-ω SST | 0 | 64 × 14 | 48.3 | 0.012375 | 0.013362 | −7.39 % |
| 5000000 | k-ω SST | 0 | 32 × 15 | 196.4 | 0.008627 | 0.009198 | −6.21 % |
| 500000 | k-ω SST | 50 | 32 × 8 | 112.4 | 0.016681 | 0.017663 | −5.56 % |
| 500000 | k-ω SST | 200 | 32 × 4 | 259.6 | 0.022424 | 0.023789 | −5.74 % |
| 500000 | k-ω SST | 500 | 32 × 1 | 580.5 | 0.028683 | 0.030562 | −6.15 % |
| 500000 | k-ω SST | 500 | 32 × 4 | 292.8 | 0.028586 | 0.030562 | −6.46 % |
| 500000 | k-ω SST | 500 | 32 × 11 | 72.8 | 0.028242 | 0.030562 | −7.59 % |

In laminar flow, the difference is the error of the mesh, and it falls with it. In turbulent flow, smooth or rough, the solver stays below the
reference: by 5 to 8 % with $`y^+`$ from 47 upwards, and by 9.5 % at 28, below the logarithmic region. The mesh is not the cause: with four to
five times more cells and the same $`y^+`$, the difference changes by 0.03 %. It belongs to the turbulence model with the wall law, and it grows
as the first cell gets closer to the wall. That is why the warning only comes above 10 %.

**The gap** after the plane that the inlet copies (see 23.3): Table 8 repeats five geometries of Table 6 with the plane at 0, 1, 2 and 3 $`D`$
from the component. The shear stress at the target is compared with that of the longest gap, and the cross velocity, the largest one off the
pipe axis in the copied plane, is a fraction of the mean $`V_m`$.

Table 8 — The flow with the copied plane further and further from the component

| geometry | gap | friction at the inlet | shear at the target | cross velocity at the plane |
|---|---:|---:|---:|---:|
| 1.75 D bend | 0 D | +35.16 % | +18.84 % | 11.50 % |
| 1.75 D bend | 1 D | −5.95 % | −0.91 % | 0.27 % |
| 1.75 D bend | 2 D | −6.24 % | −0.06 % | 0.02 % |
| 1.75 D bend | 3 D | −6.24 % | reference | 0.00 % |
| 0.8 D bend | 0 D | +85.94 % | +32.24 % | 30.64 % |
| 0.8 D bend | 1 D | −5.01 % | −1.13 % | 0.58 % |
| 0.8 D bend | 2 D | −6.24 % | −0.12 % | 0.03 % |
| 0.8 D bend | 3 D | −6.24 % | reference | 0.00 % |
| 30° reducer | 0 D | −23.57 % | +6.27 % | 16.60 % |
| 30° reducer | 1 D | −6.28 % | 0.00 % | 0.02 % |
| 30° reducer | 2 D | −6.26 % | 0.00 % | 0.00 % |
| 30° reducer | 3 D | −6.26 % | reference | 0.00 % |
| 3 mm bead at 60° | 0 D | −24.49 % | +4.01 % | 19.61 % |
| 3 mm bead at 60° | 1 D | −6.27 % | +0.01 % | 0.00 % |
| 3 mm bead at 60° | 2 D | −6.27 % | +0.02 % | 0.00 % |
| 3 mm bead at 60° | 3 D | −6.27 % | reference | 0.00 % |
| 90° tee, 1 D blind leg | 0 D | +94.69 % | +12.41 % | 11.77 % |
| 90° tee, 1 D blind leg | 1 D | −4.79 % | −2.15 % | 0.93 % |
| 90° tee, 1 D blind leg | 2 D | −6.24 % | −0.14 % | 0.04 % |
| 90° tee, 1 D blind leg | 3 D | −6.24 % | reference | 0.00 % |

Without the gap, the friction at the inlet comes out from 24 % below to 95 % above that of a long pipe, and the shear stress at the target
from 4 to 32 % above the one measured with $`3\,D`$. The calculation converges all the same, with no other sign than the friction warning. With
$`1\,D`$, the difference in the shear stress is no more than 2.2 %; with $`2\,D`$, those of the program, it is no more than 0.14 %, and the
friction does not change any more.

**The $`y^+`$**, the average one computed on the target wall, against the limits of 24.1. The upper one is that of the mesh, $`y \le 0.12\,R`$ with
the radius of the narrowest place, put on the scale of the computed $`y^+`$: $`y^+_{max} = y^+ \cdot 0.12\,R/y`$, with $`y = h_1/2`$.

**The density.** With the computed pressure, the density of the mixture changes over the domain by

```math
\frac{\Delta\rho}{\rho} = \alpha_g\,\frac{p_{max} - p_{min}}{P}. \qquad (25.7)
```

Above 4.5 %, the same limit as that of the $`Ma`$, there is a warning.

**The energy.** Without a pump, the fluid has nowhere more mechanical energy per kilogram than the one with which it came in: friction only spends it. Counted from the pressure $`p_s`$ of the outlet, along the path without friction
or heat exchange that starts at the inlet, it is $`e = \int_{p_s}^{p} v\,dp + \tfrac12 u^2`$, with $`v`$ the volume of one kilogram of the fluid; with a constant density, $`e = (p-p_s)/\rho_m + \tfrac12 u^2`$. The program divides the largest $`e`$
of the mesh by the largest of the cells next to the inlet, in the steady flow and at each saved instant of a flow in time (`core/cfd/energia.py`). The ratio may go a little over 1: the mean pressure of a turbulent flow also carries
the normal part of the stresses, a flow that changes in time passes energy from one piece of it to another, and the mesh has its own error. In the examples of the program it goes from 1.00 to 1.67 in the steady flow and reaches 2.42 in time.
Above 3 there is a warning: at that place the simulation is wrong, even when the monitors settle.

**The averages along the pipe**, in the chart, weigh each face by its size around the pipe. By area, in a bend the outer side, with longer
faces, would count more, and the average would show at each end a jump that the flow does not have.

### 25.7 Flow in time

Code: `core/cfd/caso_tempo.py`, `numerica_no_tempo.py`, `media_no_tempo.py`, `assentou_no_tempo.py`, `tempo_disco.py`, `execucao/simular_tempo.py`.

Where the steady simulation does not settle (see 25.4), it can go on in time, as the standard asks of a flow that changes (DNV-RP-O501, C.4). It starts from the last iteration of the steady one, converged
or not, on the same mesh, with the same fluid, the same turbulence model and the same boundary conditions. Time is measured in $`D/V_m`$, what the fluid takes to travel one diameter of the pipe of the base analysis.

- **In time**, the derivative is the implicit backward one of three levels and second order, the one that the standard recommends so as not to add a diffusion that the flow does not have. The step changes so that the largest Courant
  number of the domain, $`Co = \tfrac12\sum_f\lvert q_f\rvert\,\Delta t/V`$ with the flow rates $`q_f`$ of the faces of a cell of volume $`V`$, does not go over the one asked for.
- **Convection** is that of the steady simulation, unchanged. **Pressure and velocity** are coupled by PISO loops [45] inside the PIMPLE ones, without relaxation. With a single loop, the Courant number has to stay near 1.
- **The largest Courant number that serves.** The loops of a step that is too large do not get the pressure right in the thin cells. In the choke of the example project, with the largest Courant number at 40 and the sheet of the plug taking only 0.15 of the
  cell that it crosses (see 24.9), the pressure fell to −13 MPa in two cells inside a window, and a jet of more than 300 m/s came out of them, with 37 times the energy of the inlet (see 25.6). The pressure drop and the mean stress on the target settled all the same:
  the monitors do not show it. With 40 and the present sheet it did not appear on that mesh, but it did on a finer one; with 20 and the present sheet, on neither. This is why above 20 a warning comes out before simulating, with any fluid, and the starting one is 10.

**The start that does not count.** An oscillation that is born on its own takes time to be born: it grows from a small deviation, and until then the monitors stay almost still. No calculation on them tells this from a flow that
has settled. So the program leaves aside a fixed start, an input in $`D/V_m`$, and only after it looks for the averages and the window. Those who know their flow may change it. It should not be shorter than the time the fluid takes to
go through the cut geometry, and a warning says so: with the same flow rate everywhere, the passage is, in $`D/V_m`$,

```math
t_P = \frac{1}{D}\int\Big(\frac{d(s)}{D}\Big)^2\,ds, \qquad (25.8)
```

with $`d(s)`$ the diameter along the centreline, without the blind leg of a tee (`core/cfd/passagem.py`).

**When it ends.** What settles in a flow that changes are the averages. The program follows two monitors, the pressure drop from inlet to outlet and the average shear stress on the wall of the target, with one value for each frame, their average over
the frame. From what comes after the fixed start it also takes away what still remembers the steady flow: with $`N`$ values $`x_1 \dots x_N`$, the cut $`i`$ is the one that gives the average of the rest the smallest standard error (White [46]),

```math
i = \arg\min_{i\le N/2}\ \frac{\sum_{j>i}(x_j-\bar x_i)^2}{(N-i)^2}, \qquad (25.9)
```

and a minimum at the end of the first half says that the start is not over yet. A flow that has already stopped and still creeps by nothing also puts the minimum there: the cut is then the first place of the first half after which no
frame is farther from their average than the requested error, if there is one. Consecutive values are alike, and the error of the average of the rest, with $`n`$ values, counts that:

```math
s_{\bar x}^2 = \frac{\gamma_0}{n}\Big(1+2\sum_{k\ge1}\frac{\gamma_k}{\gamma_0}\Big), \qquad (25.10)
```

with $`\gamma_k`$ the covariance between two values $`k`$ frames apart. The sum stops at the first pair $`\gamma_{2m}+\gamma_{2m+1}`$ that is not positive, with each pair limited by the one before it (Geyer [47]). The simulation ends
at the first frame in which the start of both monitors is over, both errors are smaller than the one asked for and, after the start, the whole window in which the sand will travel has gone by. The window is the
last frames written.

**Does the window represent the flow?** The sand travels only in the window, and the averages count everything after the start. The program also takes the average of each monitor in the window alone, and
warns when it is farther from the other than the requested error and than the error of the average itself: the sand would travel in a stretch more restless, or quieter, than the whole flow. That can only be seen after the simulation; before it, a warning appears when the window is shorter than the passage of Eq. (25.8), because the slowest oscillations can last as long as that (see 25.9). All these averages, and the standard deviation that says how much the
monitor oscillates, weigh each step of the solver by its duration.

**Stopping and continuing** work as in the steady simulation (see 25.5): the calculation goes on from the last whole frame, also with another window, another error or another number of processes. The disk keeps the frames of the window and a few more.

**Against an exact solution.** A laminar pipe in which the fluid starts with the same velocity over the whole section has an exact solution: the wall stress falls, along a Bessel series, to that of the developed flow. The simulation, on
11 520 cells and with everything that the program uses (the mesh, the inlet that copies the flow, the monitors), follows that fall with up to 0.3 % of difference between 0.5 and 8 $`D/V_m`$, while the stress goes from 1.84 to 1.01 times
the final one (`tests/unit/test_tempo_de_verdade.py`).

**The tee with a short blind leg.** With $`L_B = 0.2\,D`$ the steady simulation does not settle (see 25.4). In time, on 81 984 cells and starting from its iteration 800:

- the oscillation takes close to 45 $`D/V_m`$ to be born, and after that it does not stop: it comes and goes in stretches of 20 to 30 $`D/V_m`$. From 50 to 170 $`D/V_m`$ the pressure drop oscillates 15.6 % about its average, which is known with an
  error of 2.1 %, and the stress on the target oscillates 7.1 %, with an error of 1.0 %;
- with the starting inputs the simulation ends at 150 $`D/V_m`$, with the pressure drop 0.3 % from that average. With a window of 20 $`D/V_m`$ it would end in a quiet stretch, 8 % below it;
- with a Courant number of 1 and one loop per step, the average pressure drop changes by 1.6 % and the stress by 0.4 %, less than their errors, and the calculation takes three times longer: this is why the Courant number starts at 10,
  with three loops.

### 25.8 Fluid that compresses

Code: `core/cfd/mistura_compressivel.py` (the equation of state and the energy), `em_uma_dimensao.py` (the one-dimensional calculation), `partida_compressivel.py` (where the simulation starts from), `numerica_compressivel.py` (the
steady flow) and `numerica_compressivel_no_tempo.py` (in time).

In a mixture with gas, the density follows the pressure, and the fluid speeds up when the pressure falls. With a constant density this does not appear, and a warning says so (see 25.1). On request, the simulation takes the change of density
into account, in the steady flow and in time. Gas and liquid are still a single fluid, which is what the standard admits, and what it asks for is the functions of pressure and temperature (DNV-RP-O501, C.7).

**The state.** The pressure $`P_0`$ and the temperature $`T_0`$ at the inlet, with the density of the gas $`\rho_g`$, that of the liquid $`\rho_l`$ and the velocities of the base analysis, say everything. Gas and liquid travel at the same velocity and at the
same temperature, and nothing evaporates or condenses: the part of the mass that is gas, $`x = \rho_g V_{gs}/(\rho_m V_m)`$, does not change. The volume of one kilogram of the mixture is that of the gas, ideal with the compressibility factor of the
inlet, plus that of the liquid, which does not compress:

```math
\frac{1}{\rho} = \frac{R\,T}{P} + b,\qquad R = \frac{x\,P_0}{\rho_g T_0},\qquad b = \frac{1-x}{\rho_l}. \qquad (25.11)
```

At the inlet it gives the $`\rho_m`$ of the analysis, exactly. The pressure, the temperature and the density of the gas have to belong to the same gas: its molar mass over the compressibility factor, $`M/Z = \rho_g R_u T_0/P_0`$ with
$`R_u`$ = 8314.46 J/(kmol·K), goes to the screen, and outside 10 to 100 kg/kmol there is a warning. In a natural gas it lies between that of methane at 1000 bar, with $`Z`$ close to 1.5, and that of ethane near the critical point, with 0.28. The energy, with the specific heat $`c_p = x\,c_{p,g} + (1-x)\,c_l`$ constant, and the speed of sound come out of it with no further assumption:

```math
h = c_p T + b\,P,\qquad c^2 = \gamma R\,T\left(1+\frac{b\,P}{R\,T}\right)^2,\qquad \gamma = \frac{c_p}{c_p-R}. \qquad (25.12)
```

The liquid holds the temperature of the gas. With much liquid $`\gamma`$ stays close to 1, and $`c`$ is that of Wood at a constant temperature, the one of Eq. (25.1); in a gas without liquid, it is that of an ideal gas that exchanges no heat. The wall
lets no heat through.

**The weight of the fluid** is left out, as with a constant density. There it does not change the flow; here it does, because the pressure is higher below. Between the lowest and the highest point of the cut, at a height $`H`$ from each other, the density
would change by $`\rho_m g H (1-b\rho_m)/P_0`$, and above 4.5 % there is a warning. In a mixture of 250 kg/m³ at 50 bar it is less than 0.5 % in 10 m.

**What the solver solves.** Eq. (25.11) is that of Noble and Abel. The solver does not have it under that name, but the one of Peng and Robinson [49] becomes it when the acentric factor cancels the term that depends on the temperature and the critical
temperature tends to zero, and the program writes it that way: the density saved is that of Eq. (25.11) with an error of up to $`2.2\cdot10^{-6}`$. One more equation comes in, that of the enthalpy, with its residual in the convergence (see 25.4). The
work of the viscous stress inside the fluid is left out: it carries energy from one side of the cross section to the other, and neither adds nor removes any. The temperature next to the wall is therefore up to $`V^2/(2 c_p)`$ below what it would be, 2 K at
100 m/s with $`c_p`$ = 2260 J/(kg·K). The viscosity is that of the analysis everywhere.

**The boundary conditions.** At the inlet, the velocity is that of the recycling plane, as in 25.2, and the temperature is also copied from it, with its average brought to $`T_0`$. The pressure at the inlet has to be $`P_0`$, and what the flow
spends is not known beforehand: the pressure at the outlet moves, in each iteration,

```math
P_s \leftarrow \max\big[P_s + 0.1\,(P_0 - \bar P_e),\ P_c\big], \qquad (25.13)
```

with $`\bar P_e`$ the average at the inlet, until it is $`P_0`$. $`P_c`$ is the pressure at which the fluid would leave at the speed of sound: below it the outlet does not control the flow.

**The flow that does not pass.** A gas only goes through a place up to the speed of sound. The program checks this three times:

- **before anything else**, at the narrowest place, without friction: the mass flow per area that it asks for against the one that fits, with the energy and the entropy of the inlet. If it does not fit, the simulation is not done, and the message gives
  both numbers;
- **before simulating**, with the friction of the wall, in the one-dimensional calculation of Eq. (25.14), along the cut. If it reaches $`Ma = 1`$, or if the margin left is less than 10 %, a warning comes out: the bends, the tees and the edges spend
  part of it, and the calculation does not have them;
- **during the simulation**: with the outlet stuck at $`P_c`$ and the pressure at the inlet above $`P_0`$ and rising for 100 iterations in a row, the program stops and says that the flow does not pass.

The one-dimensional calculation is that of a pipe with friction and with an area that changes, that of Fanno when the fluid is an ideal gas and the area is a single one [50]:

```math
\frac{dP}{ds} = -\,\frac{\rho V^2}{1-Ma^2}\left[\Big(1+\frac{\beta V^2}{c_p}\Big)\frac{\lambda}{2D} - \frac{1}{A}\frac{dA}{ds}\right],\qquad \beta = \frac{R\,\rho}{P}, \qquad (25.14)
```

and the fields of the simulation start at its pressure and its temperature.

**The numerics** are those of 25.3, with SIMPLE [51] in place of SIMPLEC, the pressure relaxed at 0.3 and the density at 0.05. Both are needed: in a blind tee at Mach 0.2, with that of the pressure at 0.7, or without that of the density, the calculation diverges. The
converged result does not depend on them: in that tee, with that of the density at 0.3, the pressure drop changes by 0.004 %.

**In time** (see 25.7), the outlet has to let the sound leave. A fixed pressure would send it back, and between it and the inlet the sound would go to and fro, with a note that belongs to the cut and not to the piping. The pressure at the outlet then
follows the equation of a wave that only leaves [52], with a correction that holds the average at the inlet:

```math
\frac{\partial P}{\partial t} + (V_n + c)\Big(\frac{\partial P}{\partial n} - G\Big) = \frac{P_0-\bar P_e}{T_p}, \qquad (25.15)
```

with $`V_n`$ the velocity that leaves and $`G`$ the slope of the pressure that the friction puts there, measured in the steady flow when it converged and taken from Eq. (25.14) when it did not. $`T_p`$ is the larger of four times what the sound takes from the
outlet to the inlet and 10 $`D/V_m`$.

The solver cuts the pressure that leaves the range from $`0.05\,P_0`$ to $`3\,P_0`$ in some cell, and goes on. In the steady simulation this only happens while the calculation finds its way. In time, an instant with a cut pressure does not satisfy the equations and stays in the result: the program measures at each step the lowest and the highest pressure of the
mesh, and a warning says during what part of the time that counts one of them is at the limit. The cause is a step that is too large. In a choke with the jet at $`Ma = 0.5`$, with the largest Courant number at 40 the simulation diverged in 0.9 $`D/V_m`$ (see 25.9); with 20 the pressure was not cut at all, and above 20 a
warning comes out before simulating.

**The grains** (see 26.2) feel the density of the place where they are, in the drag, in the buoyancy and in the pressure gradient, and the law of the wall uses the kinematic viscosity there.

**The check of the result** is that of 25.6, plus two: the pressure at the inlet, which has to have ended less than 1 % of the pressure drop away from $`P_0`$, and the largest Mach number. Above 1 there is a place where the gas goes past the speed of sound and
comes back with a shock, which the mesh spreads over a few cells. This happens at the turn of a corner while the whole pipe is still subsonic.

**Against exact solutions.**

- **A nozzle without friction**, with the mixture (60 % of the mass in gas, 50 bar, 320 K), up to Mach 0.97 at the throat: the total enthalpy $`h + V^2/2`$ is constant within $`5\cdot10^{-5}`$ of the largest $`V^2/2`$.
- **The one-dimensional calculation** in an ideal gas, against the solution of Fanno: from Mach 0.5 to the speed of sound, $`\lambda L/D`$ = 1.06906 and $`P/P^*`$ = 2.1381.
- **A pipe with friction** at Mach 0.58, with the solver: the pressure drop, section by section, is that of the friction, from the stress calculated on the wall, plus that of the fluid that speeds up because it expands, within 0.2 %, and the second is 38 % of
  it. The total enthalpy changes $`1.4\cdot10^{-4}`$ of $`V^2/2`$ (`tests/unit/test_compressivel_de_verdade.py`).
- **The sound that leaves**: a pulse of 5000 Pa in the middle of a pipe splits in two, and the inlet, where the velocity is given, sends back the one that reaches it (4758 Pa high there). After both reach the outlet, 218 Pa are left, which are the correction of the
  average at the inlet. With a fixed pressure at the outlet, 3996 Pa are left, and the pipe goes on ringing.

### 25.9 Flow in a choke

Code: `core/cfd/caso_tempo.py` and `em_uma_dimensao.py`.

The standard asks for a choke to be simulated in time (DNV-RP-O501, C.4), and here it always is: the jets of the windows hit each other inside the bore and do not stay still. The steady simulation (see 25.3) runs before, as a starting point, without having to converge, and from there on everything in 25.7 holds. The fluid, the boundary conditions and the wall
are those of the other cuts.

**A fluid that compresses** (see 25.8) has in the windows the narrowest place of the cut. In the one-dimensional calculation, that of Eq. (25.14), the flow reaches them without friction, with the energy and the entropy from before. The jet narrows after the edge and fills only a part of the opening: in a slit with sharp corners, with a liquid,

```math
C = \frac{\pi}{\pi+2} = 0.611, \qquad (25.16)
```

from the theory of free streamlines (Kirchhoff [55]). If the flow rate per area $`\rho_m V_m \pi D^2/(4\,C A_j)`$ does not fit with the narrowed jet, the calculation is that of the filled windows; if it does not fit even then, the gas reaches the speed of sound there, the flow does not pass, and the simulation does not start. Between the two cases a warning says what is missing. After the windows the
jets enter sideways and bring no force along the bore: between the face of the plug, with the pressure $`P_j`$ of the jets, and the place where the bore runs full, at the pressure $`P`$, the momentum gives

```math
P_j = P + \frac{G^2}{\rho(P)},\qquad G = \rho_m V_m\,\frac{D^2}{(2R_i)^2}, \qquad (25.17)
```

with the energy of the inlet, on the subsonic side. It is only where the simulation starts from, and the warning before it: the pressure drop of the choke comes from the simulation.

**A check with the solver.** In the choke of the example project, with a gas of 45 kg/m³ that enters at 50 m/s and 50 bar, the one-dimensional calculation gives the narrowed jet the Mach number 0.50. The simulation, with 127488 cells, the highest Courant number at 20, and a short start and a short window, of 12 D/U each, settled at 24.3 D/U. The highest Mach number
of each of the 41 saved instants is, on average, 0.54, and the highest of all, 0.63. The pressure drops by 468 kPa, with an error of 1.6 %. In the starting calculation it dropped by 759 kPa: that is why the pressure drop of a choke is taken from the simulation, and not from it. In no step did the solver cut the
pressure. With the Courant number at 40 the calculation diverged at 0.9 D/U: hence the warning above 20.

**What changes slowly.** Inside the bore the fluid turns around its axis, and the swirl comes and goes by itself. In the same choke, with the fluid of the example project (333 kg/m³ at 15 m/s) and the starting window, of 100 D/U, the angular momentum per unit mass, as a fraction of the bore
radius times $`V_m`$ and in averages over every 5 D/U, goes from 0.41 in one direction to 0.39 in the other. It changes direction several times, and once it stays 25 D/U in a row in the same one. It keeps a memory of about 10 D/U, and the fluid takes 22.4 D/U to cross this cut. A window for the sand that does not
reach several of these durations catches one moment of the flow, and not the average; what this changes in the erosion is in 26.14.

## 26 Sand and impact erosion in the CFD

Reference: DNV-RP-O501, Appendix C, C.2, C.3, C.4, C.6, C.8, C.9 and C.10; D-2026-12-23-2; D-2026-12-24-1; D-2026-12-24-2; D-2026-12-24-3; D-2026-12-24-4.

In the flow of Clause 25, held still or changing in time (see 26.12), the program carries a sample of sand grains, one by one, from the inlet to the outlet, and records each
impact on the wall. With Eq. 3.1 of the standard it calculates what each impact removes, and it measures the loss on the wall. The solver only makes the mesh and the
flow: the calculation of the grains is that of the program. The sand does not change the flow, and one grain does not see another: the standard admits this for the
concentrations of oil and gas production (DNV-RP-O501, C.2). No coefficient is adjusted to a test.

### 26.1 Where the grains start from

Code: `core/cfd/injecao_areia.py`.

The sand enters with the fluid, at the same concentration over the whole section. The chance of a grain starting from a face of the inlet is the share
of the flow rate that crosses it; within the face, the place is uniform over the area; and the starting velocity is that of the fluid there. The upstream length
(see 23.3) gives the grain the way to reach its own velocity.

The diameters follow the normal distribution around the $`d_{50}`$ (DNV-RP-O501, C.8), with the standard deviation $`\sigma`$ of the inputs:

```math
d = d_{50} + \sigma\,\Phi^{-1}(u),\qquad 0 < u < 1, \qquad (26.1)
```

with $`\Phi`$ the cumulative normal. The normal goes from minus to plus infinity, and a grain does not: $`u`$ stays between $`\Phi(-6)`$ and $`\Phi(6)`$, which leaves
out two grains in a billion. They all carry the same **mass** of sand, and not the same number of grains: half of the mass is on each side of the $`d_{50}`$, which is
what it means in a sieve analysis. The program releases at least 50 000 (DNV-RP-O501, C.8).

The four numbers with which each grain starts (the face, two for the place on it, the diameter) are not drawn at random. They are those of the Halton sequence [17] in
bases 2, 3, 5 and 7, which covers the inlet evenly, without the clumps and gaps of chance. Any beginning of it is already well spread: this is why
a new round goes on with the sequence from where the previous one stopped, and why the first half of the grains serves to study their number (see 26.6).

### 26.2 Motion

Code: `core/cfd/trajetoria.py`, `flutuacao.py`, `gravidade.py`, `sorteio.py`.

Each grain is a sphere of mass $`m_p`$ and density $`\rho_p`$, with the velocity $`𝐮_p`$, in the fluid of velocity $`𝐮`$ [18]:

```math
\begin{aligned}
m_p\frac{d𝐮_p}{dt} &= \frac{\pi d^2}{8}\,\rho_m C_D\,\lvert𝐮-𝐮_p\rvert(𝐮-𝐮_p)
+ m_p\Big(1-\frac{\rho_m}{\rho_p}\Big)𝐠
\\ &\quad + m_p\frac{\rho_m}{\rho_p}\frac{D𝐮}{Dt}
+ C_{vm}\,m_p\frac{\rho_m}{\rho_p}\Big(\frac{D𝐮}{Dt}-\frac{d𝐮_p}{dt}\Big),
\end{aligned} \qquad (26.2)
```

the drag, the weight with the buoyancy, the pressure gradient of the flow and the virtual mass, with $`C_{vm} = 1/2`$, that of a sphere. The drag coefficient is
that of a smooth sphere, with the Reynolds number of the grain, $`Re_p = \rho_m\,\lvert𝐮-𝐮_p\rvert\,d/\mu_m`$ [19, 20]:

```math
C_D = \frac{24}{Re_p}\Big(1+\frac{Re_p^{2/3}}{6}\Big)\ \ (Re_p \le 1000),\qquad C_D = 0.424\ \ (Re_p > 1000). \qquad (26.3)
```

- **Gravity** is the standard one, 9.80665 m/s². A route and a riser have $`z`$ upwards; a single component has no position, and the inputs give it.
- **The step** takes the grain half of the way in a straight line, calculates the new velocity there, with the exact solution of Eq. (26.2) for the fluid and the drag
  of that point, and makes the other half with it. The error falls with the square of the step. In each one, the grain moves at most through the fraction given in the inputs of the
  size of the cell it is in, counting the velocity it is about to gain.
- **The path in the mesh** is continuous: each cell is split into twelve tetrahedra, and the grain goes from one to the next through the face between them [35]. It does not get lost.
- **The shape of the grain** enters here only through the drag of the sphere.
- **In a fluid that compresses** (see 25.8), the $`\rho_m`$ of Eqs. (26.2) and (26.3) is that of the place of the grain, the one of Eq. (25.11) with the pressure and the temperature there. The drift of Eq. (26.4) gains
  $`\sigma\,\nabla(\ln\rho_m)/(1+\tau_p/T)`$: the grains that follow the fluid stay spread like its mass, more where it is denser [53].

**Turbulence** deflects the grains. The velocity of the fluid that a grain meets is the mean plus $`𝐮' = \sigma\,𝐬`$, with $`\sigma = \sqrt{2k/3}`$ in each direction and
$`𝐬`$ drawn from the normalized Langevin equation [38, 39]:

```math
\begin{aligned}
d𝐬 &= -\frac{𝐬}{T}\,dt + \sqrt{\frac{2}{T}}\;d𝐖 + \frac{\nabla\sigma}{1+\tau_p/T}\,dt,
\\ T_\parallel &= \frac{T_L}{\sqrt{1+\zeta^2}},\qquad T_\perp = \frac{T_L}{\sqrt{1+4\,\zeta^2}},\qquad
T_L = \frac{\sqrt{1.5\,C_\mu}}{2}\,\frac{k}{\varepsilon},\qquad \zeta = \frac{\lvert𝐰\rvert}{\sigma}.
\end{aligned} \qquad (26.4)
```

- **The time** $`T`$ is the one in which the fluid around the grain forgets what it was. A grain that goes with the fluid has the time $`T_L`$ of the fluid. A grain with a mean velocity $`𝐰`$ relative to the
  fluid crosses the eddies, and $`T`$ is shorter: $`T_\parallel`$ in the direction of $`𝐰`$ and $`T_\perp`$ sideways [40].
- **The spreading.** A grain that follows the fluid spreads with the coefficient $`\sigma^2 T_L`$, and the eddy viscosity divided by it, the Schmidt number, is
  $`3\,C_\mu^{1/2}/\sqrt{1.5} = 0.73`$; in the logarithmic region of a pipe, the direct simulation of the turbulence gives 0.84 [36].
- **The drift**, the last part of Eq. (26.4), with $`\tau_p`$ the time in which the drag takes the grain to the velocity of the fluid, keeps the grains that follow the fluid evenly spread, like the fluid
  [41]. Eddies drawn one by one [21], which the previous version used, do not have it, and gather the fine grains near the wall for no physical reason [42].
- **The step** uses the exact solution of Eq. (26.4) with the values of the place [43]: the grain feels the mean of $`𝐮'`$ over the step. A grain that follows the fluid moves in steps of at most one tenth of
  $`T + \tau_p`$. At an impact the part of $`𝐬`$ towards the wall comes back with the grain [44].

Heavy sand does gather near the wall: it comes from where the turbulence stirs it and stays where it is stirred less. Where $`\sigma`$ is uniform and the stopping distance is short, Eq. (26.4) gives a concentration
proportional to $`1+\tau_p/T`$, and the calculation of the program reproduces it.

**Each random number belongs to one grain only**: it comes from its number in the sequence and from the number of the draw [34], and not from a queue. The path of a grain is the same to the last bit with
any number of processes, and the calculation run again gives the same result.

**Check against the solver.** It can also carry particles, with constant restitutions. Without turbulence and with the same rebound, all the grains hit the same face
of the wall of a bend in both calculations, and 99 % of them less than $`2.3\times10^{-4}\,D`$ apart. With a shorter step, that of the solver, of first order, goes to that of the program.

### 26.3 Fluid next to the wall

Code: `core/cfd/meio_do_grao.py`, `tetraedros.py`.

The centre of a grain stops one radius away from the wall, $`r = d/2`$, where the fluid already moves fast. This is the fluid it has to meet: a calculation that makes the centre
hit the wall itself finds it at rest there, and in a horizontal pipe the grain that its weight takes to the bottom hardly leaves the place again. Zhang, McLaury and Shirazi [22] found
this in a commercial CFD program: without the impact at one radius from the wall and without the velocity profile next to it, impacts appear that do not exist.

Away from the wall, each field varies in a straight line between the value at the centre of the cell, which is that of the solver, and those at its corners, the means of the cells around them. Below
the centre of the first cell, at the height $`y_c`$, the wall law from which the solver took the stress there holds. With $`\nu_w`$ the turbulent
viscosity that it put on the face, which carries the roughness (see 25.2),

```math
\frac{U(y)}{U(y_c)} = \min\Big[\Big(1+\frac{\nu_w}{\nu}\Big)\frac{y}{y_c},\ 1+\frac{\ln(y/y_c)}{\Lambda}\Big],\qquad
\Lambda = \frac{\kappa\,y_c^+}{1+\nu_w/\nu},\qquad y_c^+ = \frac{C_\mu^{1/4}\sqrt{k}\,y_c}{\nu}: \qquad (26.5)
```

the viscous sublayer with the stress of the face, and the logarithmic region. The part of the velocity perpendicular to the wall falls with $`y`$, and in the cell at the corner between the wall of a blind leg
and its end the product of the two laws holds. A grain with a radius larger than the wall layers and the transition (see 24.2) is not calculated, and the program says so.

**At a sharp edge**, the mouth of a cone, the foot of a bead or the corner of the mouth of a tee, the fluid next to the wall turns over a distance of the
order of the height $`\eta`$ at which the centre of the grain is, much shorter than a cell. The calculation by cells goes wrong there twice, and the
program corrects it (`core/cfd/quinas.py`, `aceleracao.py`):

- at a corner of the mesh that is on the edge, the mean of the cells on the two sides gives a velocity that points into one of the walls. Each side takes the mean
  of its own cells;
- the acceleration of the fluid, $`D𝐮/Dt`$, which gives the forces of the pressure gradient and of the virtual mass in Eq. (26.2), spreads over
  whole cells, and the grain that passes close to the wall is thrown against it before the edge. In a gas these forces hardly count. In a liquid they do.

The program calculates the acceleration with the rule of the solver and multiplies, in the two layers of cells on each side of the edge, the part
perpendicular to the wall that the edge gives it by $`\sqrt{(4\ln 2/\pi)\,\eta/L}`$, at most 1. The number comes from the inviscid flow that follows a wall that turns
through a small angle: at the distance $`x`$ from the edge, the grain gains against the wall the velocity $`V\,(2/\pi)\arctan(\eta/\lvert x\rvert)`$, and the wear, which goes with its square,
adds up to $`(4\ln 2/\pi)\,\eta V^2`$ along the wall. The calculation by cells adds up to $`LV^2`$, with $`L`$ close to the length of one cell, and the factor makes the two equal. The
acceleration that comes from the curvature of the wall itself does not change. In a pipe, a bend, a flexible pipe or a riser there is no edge, and the
calculation is that of the solver.

With this and with the mesh refined next to the mouths (see 24.3), the peak of the example is 0.0366, 0.0355 and 0.0311 mm/ton in the three meshes, from the coarsest to the finest, with a
statistical error of 4 to 5 %. The fluid also moves faster next to a perfect edge, and each refinement shows a little more of it: with cells three times shorter along the pipe only there, the
two coarser ones go up to 0.0486 and 0.0411, with a statistical error of 5 and 4 %. Next to a perfect edge, the peak still depends on the mesh. A real part has a radius at the edge, which the analysis does
not give.

In a weld bead, the peak does not change with this beyond the statistical error. In gas, on a 3 mm bead at 60°, it is at the start of the bead, on the side the fluid comes from, where the grain hits at about 41°: 0.0879 mm/ton
with the 12 equal cells of 24.4, and 0.0878 with cells ten times shorter at the foot, with a statistical error of 4 % in each one. In water, with grains of 250 µm at 5 m/s, it gives 0.000145 and
0.000133, with 4.3 and 4.5 %: the difference, of 8 %, is 1.3 times its own error.

### 26.4 Impact and loss

Code: `core/cfd/trajetoria.py`, `ricochete.py`, `impactos.py`, `erosao_impacto.py`.

The grain hits when its surface touches the wall: its centre is at $`r`$ from it. The wall is the smooth one, and not that of the flat faces of the mesh. In a tetrahedron with the corners $`𝐱_i`$, with the
heights $`y_i`$ and the normals $`𝐧_i`$ of the wall under them, the height of the point $`\sum\lambda_i𝐱_i`$ is

```math
Y = \sum_i \lambda_i\,y_i + \frac{1}{2}\sum_{i < j} \lambda_i\lambda_j\,(𝐧_j-𝐧_i)\cdot(𝐱_j-𝐱_i), \qquad (26.6)
```

the height above the flat face, plus how far the curved wall goes beyond it. Along a straight line it is a polynomial of the second degree, and the instant of the impact comes out exact. With $`U_n`$ and $`U_t`$ the parts
of the velocity against the wall and along it, the grain comes back with

```math
U_n' = -e_\perp U_n,\qquad U_t' = e_\parallel U_t. \qquad (26.7)
```

The two restitutions come from the **rebound model**, one of the inputs, with $`\beta = \arcsin(U_n/U)`$ the angle of the impact, in radians:

- **Grant and Tabakoff** [26]: at each impact, $`e_\perp`$ and $`e_\parallel`$ are drawn from two normal distributions. The means and the standard deviations change with the angle, with the coefficients of
  Tabakoff and Hamed [32], those of Eq. (26.8).
  They measured quartz sand of about 0.2 mm on an aluminium alloy, at some 76 m/s. Below 15°, where they did not measure, the loss along the wall, $`1-\bar e_\parallel`$, goes with $`\tan\beta`$ from
  that at 15°: it is the law of friction, and without it a grain that only brushes the wall would lose velocity at each touch. Many publications swap the two directions; head on, the sand comes back with a fifth
  of the velocity, and not with all of it.
- **Forder, Thew and Harrison** [33], sand on AISI 4130 steel, without random draws, with those of Eq. (26.9).
- **Constant restitutions**: the two are those of the inputs, at every impact. The starting values, $`e_\perp = 0.85`$ and $`e_\parallel = 1`$, are those the standard recommends (DNV-RP-O501,
  C.8: the perpendicular one from 0.8 to 0.9).

The means and the standard deviations of Grant and Tabakoff:

```math
\begin{aligned}
\bar e_\perp &= 0.993-1.76\beta+1.56\beta^2-0.49\beta^3, & s_\perp &= 2.15\beta-5.02\beta^2+4.05\beta^3-1.085\beta^4,
\\ \bar e_\parallel &= 0.988-1.66\beta+2.11\beta^2-0.67\beta^3, & s_\parallel &= -0.0005+0.62\beta-0.535\beta^2+0.089\beta^3.
\end{aligned} \qquad (26.8)
```

The restitutions of Forder, Thew and Harrison:

```math
\begin{aligned}
e_\perp &= 0.988-0.78\beta+0.19\beta^2-0.024\beta^3+0.027\beta^4,
\\ e_\parallel &= 1-0.78\beta+0.84\beta^2-0.21\beta^3+0.028\beta^4-0.022\beta^5.
\end{aligned} \qquad (26.9)
```

A draw that would give more velocity than the grain brought, or that would put it through the wall, is made again.

**The roughness of the wall** [28], zero at the start, tilts the facet the grain hits: its slope in each direction is a normal distribution of standard deviation $`\tan\Delta\gamma`$, and the facets that face the grain
take more impacts, in the ratio of the area it sees. The rebound is that of the model, with the angle on the facet. Sommerfeld and Huber measured $`\Delta\gamma = 3.7°`$ with quartz of 100 µm on
unfinished steel, and 2.6° on polished steel. The deviations of Eq. (26.8) already carry the roughness of the plate on which they were measured.

**Grains that slide.** The grain that its weight or a bend presses against the wall makes shorter and shorter hops, infinitely many in a time that ends, and from then on moves along it. If each contact of this
calculation were an impact, the loss would depend on the size of the step. So the contact after a hop that does not take the grain farther from the wall than the gap between the wall and the flat face of the mesh, or than a hundredth of the radius
of the grain, only takes from it the velocity against the wall: it does not wear, and does not brake. The same goes for a contact at less than 0.1°. With 96 faces around the pipe the gap is 0.00027 of its diameter, and it falls with the square of the number
of faces. The grain hits again when the wall turns more than 1° between one contact and the next, as at the mouth of a cone. On a rough wall no grain slides: each contact throws it up.

The impact of the grain $`p`$, with the velocity $`U`$ and the angle $`\alpha`$ from before it to the mean wall, removes the volume of wall

```math
w = \frac{K\,U^n F(\alpha)}{\rho_t\,N}, \qquad (26.10)
```

per kilogram of sand released, with $`N`$ the grains released: it is Eq. 3.1 of the standard, as it recommends for CFD (DNV-RP-O501, C.9), with the $`K`$, the $`n`$, the $`\rho_t`$ and the
$`F(\alpha)`$ of the base analysis (see 6.1 and 6.2). The geometry factor of the base does not enter: the geometry is in the calculation. Another material does not
call for another simulation, because the impacts are the same.

### 26.5 Measure over a disc

Code: `core/cfd/disco_erosao.py`, `pontos_erosao.py`.

The erosion on a face is that of the impacts that fall on it. With smaller faces it is that of fewer impacts, and the largest value on the wall keeps growing with the
refinement, by chance. The standard asks to look at a hot spot over an extent of at least 10 % of the size that governs the geometry (DNV-RP-O501, C.10). Here, the erosion at a
point $`x`$ of the wall is the average over the disc of radius $`r`$ around it, with a diameter of $`0.1\,D`$ at the start:

```math
\bar E(x) = \frac{1}{A(x)}\sum_{\lvert x_i-x\rvert\le r} w_i,\qquad A(x) = \int_{\lvert y-x\rvert\le r} dA(y), \qquad (26.11)
```

with $`x_i`$ the exact place of each impact and $`A`$ the area of the wall within the disc, which on a curved wall or near a corner is not $`\pi r^2`$. The
calculation does not depend on how the faces cut the wall.

The **statistical error** comes from each grain, with all its impacts on the disc: with $`X_p`$ the sum of the $`w_i/A`$ of the grain $`p`$, the standard deviation of the
sum of $`N`$ independent grains is

```math
s = \sqrt{\sum_p X_p^2 - \frac{1}{N}\Big(\sum_p X_p\Big)^2}. \qquad (26.12)
```

The Halton sequence spreads the start of the grains better than chance, but from there on the turbulence and the rebound of each one are drawn at random, and the calculation for independent grains holds. In the test E-1, the dispersion
between 20 consecutive and equal blocks of a round of 50 000 grains was 0.99 of the calculated error, in the root mean square over 60 places where the erosion is at least half of the peak.

A **hot spot** is a face whose erosion over the disc is the largest within half a diameter of it. The five largest are kept, and only those with at least
a tenth of the first. For each one, the program gives what the standard says to ask (DNV-RP-O501, C.10): whether it comes from isolated impacts (the share of the erosion that a
single grain removed), whether it is direct impact or scouring sand (the average angle and velocity, weighted by $`w`$) and how much comes from grains that had not
yet hit the target.

The ratio to the empirical model uses the $`E_{L,m}`$ of the base analysis, with its geometry factor, and is only given at the points on the target.

### 26.6 Number of grains

Code: `core/cfd/estudo_particulas.py`, `execucao/simular_areia.py`.

The peak with the first $`N/32`$, $`N/16`$, …, $`N/2`$ and $`N`$ particles is the study that the standard asks for (DNV-RP-O501, C.8), and it does not cost another simulation. The
peak has **settled** when its statistical error does not exceed the limit of the inputs, 5 % at the start, and the peak with half of the grains differs from that of all of
them by up to twice this. While it does not settle, the program releases another round, up to the maximum of the inputs.

A round ends when all its grains have left. One that does not leave, caught in a corner without flow, is followed for 30 transit times, and a warning says how
many stayed.

### 26.7 Mesh study

Code: `core/cfd/estudo_malha.py`, `execucao/estudar_malha.py`.

The standard says that it is indispensable, with different heights of the first cell (DNV-RP-O501, C.3): there are cases in which the erosion depends a lot on the
mesh near the wall, above all when the first cell and the grain are of the same order (DNV-RP-O501, C.6). The program repeats the whole calculation on two meshes
coarser than that of the analysis. In each one, the cell sizes and the height of the first are those of the previous one times the ratios of the inputs,
1.5 and 1.5 at the start, and the growth of the layers goes from $`g`$ to $`g^{1.5}`$: the three are the same mesh with another spacing.

With $`\varphi_1`$, $`\varphi_2`$ and $`\varphi_3`$ the peaks from the finest to the coarsest, $`N_i`$ the cells, $`r_{21} = (N_1/N_2)^{1/3}`$ and $`r_{32} = (N_2/N_3)^{1/3}`$, the calculation is that of Roache [23], in
the form of Celik and others [24]:

```math
\begin{aligned}
q &= \frac{1}{\ln r_{21}}\left\lvert \ln\frac{\varphi_3-\varphi_2}{\varphi_2-\varphi_1} + \ln\frac{r_{21}^q-1}{r_{32}^q-1}\right\rvert,
\\ \varphi_{ext} &= \frac{r_{21}^q\varphi_1-\varphi_2}{r_{21}^q-1},\qquad
I = \frac{5}{4}\,\frac{1}{r_{21}^q-1}\left\lvert\frac{\varphi_2-\varphi_1}{\varphi_1}\right\rvert,
\end{aligned} \qquad (26.13)
```

the apparent order, the value the peak goes towards and the uncertainty of the mesh of the analysis. It only holds when the three go the same way and by less
each time, $`0 < (\varphi_2-\varphi_1)/(\varphi_3-\varphi_2) < 1`$. In the other cases, and when the first cell changes in another way than the sizes, the program gives the
dispersion, the largest peak minus the smallest, over that of the analysis. A difference between the two finest meshes smaller than twice the statistical error of
the two together cannot be told from chance, and it says so. When none of the three can be told apart, no warning comes out: the peak needs more
particles, not more cells.

### 26.8 Run and record

Code: `execucao/simular_areia.py`, `levar_graos.py`, `core/cfd/lancamento.py`, `erosao_disco.py`, `trajetorias.py`.

- **Several processes** carry the grains, each one with a part of the sequence. They all read the flow from the same files: the memory does not grow with their number.
- **What stays on the disk**, in the `erosao` folder of the case: the impacts of each round, the map, the trajectories and the record with the numbers. Two
  fingerprints (SHA-256) say whose it is: one of the impacts, with the flow, the sand, the rebound, the roughness, the dispersion, the step and the gravity; another of the
  measure, with the material and the disc. When only the second changes, it is enough to measure again.
- **The trajectories** are those of the first two hundred grains of the sequence, in a separate run. For the drawing, the points within $`0.002\,D`$ of the straight line between
  the ones that stay are left out [25]. No calculation uses them.
- **The erosion only holds with the flow in which the grains travelled**: simulating the flow again deletes it.

### 26.9 How much the inputs weigh

Table 9 changes one input at a time in test E-1 of the standard (Table 3). For the nineteen calculations to fit in the time, the cut has $`8\,D`$ of pipe before
the bend, not the $`72\,D`$ that the grain asks for (see 23.3), and each row is one mesh only: the numbers hold against one another, not against the test. The six
rows that begin with "constant," start from the third, that of the model of constant restitutions.

Table 9 — The peak of test E-1 with one input changed at a time

| what changes | peak [mm/ton] | statistical error | difference | from first impacts |
|---|---:|---:|---:|---:|
| the initial inputs | 0.219 | 2.1 % | — | 36 % |
| Forder rebound | 0.268 | 2.0 % | +22 % | 34 % |
| constant restitutions, 0.85 and 1 | 0.349 | 1.8 % | +59 % | 27 % |
| constant, 0.9 along the wall | 0.264 | 2.1 % | +20 % | 35 % |
| constant, 0.8 along the wall | 0.213 | 2.5 % | −3 % | 48 % |
| constant, 0.6 along the wall | 0.170 | 2.2 % | −22 % | 50 % |
| constant, 0.9 perpendicular | 0.340 | 1.9 % | +55 % | 27 % |
| constant, 0.8 perpendicular | 0.359 | 1.8 % | +64 % | 26 % |
| constant, 0.5 perpendicular | 0.401 | 2.2 % | +83 % | 20 % |
| roughness of 2.6° | 0.220 | 2.1 % | 0 % | 37 % |
| roughness of 3.7° | 0.204 | 2.2 % | −7 % | 40 % |
| first cell of $`1.09\,d_{50}`$ | 0.216 | 2.2 % | −2 % | 41 % |
| first cell of $`3.63\,d_{50}`$ | 0.213 | 2.1 % | −3 % | 34 % |
| first cell of $`9.99\,d_{50}`$ | 0.217 | 2.1 % | −1 % | 39 % |
| averaging disc of 0.2 $`D`$ | 0.176 | 1.2 % | −20 % | 44 % |
| averaging disc of 0.3 $`D`$ | 0.149 | 0.9 % | −32 % | 51 % |
| without turbulent dispersion | 0.220 | 2.1 % | 0 % | 40 % |
| every grain at the $`d_{50}`$ | 0.220 | 2.1 % | 0 % | 37 % |
| step of 0.1 of a cell | 0.218 | 2.1 % | −1 % | 35 % |

- **The rebound model is the input that weighs the most.** With that of Forder the peak rises 22 %, and with the constant restitutions, 59 %. Nearly two thirds of the peak come
  from grains that had already hit the bend, and each impact takes to them the velocity that the previous one left.
- **In the constant model, the restitution along the wall weighs more than the perpendicular one.** From 1 to 0.9, 0.8 and 0.6, the peak falls 24 %, 39 % and 51 %. The perpendicular one
  changes it by 3 % within the range of the standard, 0.8 to 0.9, and with 0.5 raises it 15 %.
- **The roughness of the wall weighs little in this case:** that of 2.6° does not change the peak, and that of 3.7° lowers it 7 %, little more than the statistical error of the difference, 3 %.
- **The height of the first cell does not change the peak**, from a fifth of a grain to ten grains: the difference is within the statistical error.
- **The averaging disc** is part of the definition of the result: a larger one adds to the peak the wall around it, which loses less.
- The turbulence, the spread of the diameters and the step do not change the peak beyond the statistical error in this case. With a smaller grain or a
  liquid, the turbulence can weigh more.

### 26.10 Validation

Each measured test went through the whole chain of the program: the mesh, the flow, 50 000 particles and the mesh study, with the initial
inputs and without adjusting any. The position is that of the test: in E-1 the pipe comes down from a choke; in E-2 there are more than $`30\,D`$ of
vertical pipe, with no direction given, and here the fluid goes up; the others of the standard give no position, and are horizontal. Beside those of the standard
come two published sets, both with air in an elbow of radius $`1.5\,D`$: that of Solnordal and others [27], in aluminium, and that of Vieira and others [30], in 316 steel, with the
tests of Kesana that they cite. Table 10 gives them all.

Table 10 — The CFD against the measured tests, the peaks in mm/ton

| test | measured | formula / test | CFD | CFD / test | coarser meshes | uncertainty | cell / $`d_{50}`$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| E-1 | 0.208 | 1.23 | 0.192 ± 3.1 % | 0.92 | 0.187 · 0.179 | 3 % | 0.182 |
| E-2 | 0.0804 | 2.12 | 0.168 ± 3.3 % | **2.08** | 0.163 · 0.162 | (3 %) | 3.90 |
| E-4, case 5 | 2.80 | 1.20 | 3.71 ± 3.7 % | 1.32 | 3.76 · 3.40 | (10 %) | 0.306 |
| E-4, case 8 | 8.00 | 0.47 | 3.85 ± 4.3 % | **0.48** | 3.78 · 3.56 | 1 % | 0.320 |
| Solnordal [27], 80 m/s, 184 µm | 5.25 | 2.92 | 9.92 ± 2.9 % | 1.89 | 9.83 · 9.21 | < 1 % | 2.55 |
| Vieira [30], 11 m/s, 150 µm | 0.0705 | 0.02 | 0.0283 ± 3.5 % | **0.40** | 0.0271 · 0.0261 | (8 %) | 17.9 |
| Vieira [30], 15 m/s, 150 µm | 0.153 | 0.02 | 0.0666 ± 3.3 % | **0.44** | 0.0668 · 0.0614 | (8 %) | 13.6 |
| Vieira [30], 23 m/s, 150 µm | 0.386 | 1.22 | 0.241 ± 3.3 % | 0.62 | 0.215 · 0.209 | (13 %) | 9.27 |
| Vieira [30], 27 m/s, 150 µm | 0.719 | 0.99 | 0.365 ± 3.2 % | 0.51 | 0.349 · 0.327 | 6 % | 8.02 |
| Vieira [30], 27 m/s, 300 µm | 1.39 | 0.51 | 0.375 ± 3.1 % | **0.27** | 0.346 · 0.332 | (11 %) | 4.01 |
| Kesana [30], 19 m/s, 150 µm | 0.476 | 0.08 | 0.0946 ± 1.7 % | **0.20** | 0.0984 · 0.123 | < 1 % | 11.0 |
| Kesana [30], 29 m/s, 150 µm | 0.683 | 1.26 | 0.442 ± 1.8 % | 0.65 | 0.414 · 0.454 | (9 %) | 7.52 |
| Kesana [30], 33 m/s, 150 µm | 1.20 | 1.00 | 0.665 ± 1.8 % | 0.55 | 0.677 · 0.686 | (3 %) | 6.70 |
| Kesana [30], 34 m/s, 150 µm | 1.76 | 0.74 | 0.732 ± 1.9 % | **0.42** | 0.712 · 0.759 | (6 %) | 6.52 |

"Formula" is that of the base analysis, "CFD" is the peak on the finest mesh, with its statistical error, and "cell" is the height of the first one. The ratios in bold are outside the factor 2. The uncertainty is that of the mesh; when
the three meshes do not go to one value, their spread stands in its place, in brackets (see 26.7). In four of the tests (that of Solnordal, those of Vieira at 11 and at 15 m/s and that of Kesana at 19 m/s) the residual of the
pressure stopped between 0.003 and 0.007, above the limit of 25.4, with the pressure drop and the stress on the target steady to within 0.11 %.

Table 11 repeats the calculation with each rebound model of Eq. (26.7), on the finest mesh and with 20 000 particles; the columns with "3.7°" have the roughness of an unfinished steel.

Table 11 — The CFD divided by the measured value, with each rebound model

| test | Grant and Tabakoff | Forder | constant | Forder, 3.7° | constant, 3.7° |
|---|---:|---:|---:|---:|---:|
| E-1 | 0.92 | 1.01 | 1.38 | 1.43 | 1.60 |
| E-2 | **2.08** | **2.67** | **4.10** | **2.84** | **3.32** |
| E-4, case 5 | 1.32 | 1.62 | 1.89 | **2.14** | **2.17** |
| E-4, case 8 | **0.48** | 0.64 | 0.82 | 0.86 | 0.91 |
| Solnordal [27], 80 m/s, 184 µm | 1.89 | **2.34** | **3.37** | **2.12** | **2.74** |
| Vieira [30], 11 m/s, 150 µm | **0.40** | **0.496** | 0.69 | 0.72 | 0.79 |
| Vieira [30], 15 m/s, 150 µm | **0.44** | 0.58 | 0.81 | 0.80 | 0.90 |
| Vieira [30], 23 m/s, 150 µm | 0.62 | 0.80 | 1.11 | 0.92 | 1.11 |
| Vieira [30], 27 m/s, 150 µm | 0.51 | 0.64 | 0.92 | 0.81 | 0.90 |
| Vieira [30], 27 m/s, 300 µm | **0.27** | **0.34** | **0.496** | **0.25** | **0.32** |
| Kesana [30], 19 m/s, 150 µm | **0.20** | **0.25** | **0.015** | **0.46** | 0.57 |
| Kesana [30], 29 m/s, 150 µm | 0.65 | 0.71 | **0.16** | 0.88 | 1.13 |
| Kesana [30], 33 m/s, 150 µm | 0.55 | 0.60 | **0.20** | 0.71 | 0.90 |
| Kesana [30], 34 m/s, 150 µm | **0.42** | **0.45** | **0.16** | 0.56 | 0.63 |
| geometric mean | 0.61 | 0.74 | 0.59 | 0.91 | 1.06 |
| within a factor of 2 | 7/14 | 8/14 | 7/14 | 9/14 | 10/14 |

- **7 of the 14 tests come within the factor 2, and the CFD goes from 0.20 to 2.08 times the measured value, with a geometric mean of 0.61; the formulas of the standard, in the same tests, go from 0.019 to
  2.92 times, with a mean of 0.51 and 8 within.** The criterion is the factor 2, which the standard admits as possible to reach in an erosion CFD (C.10). What separates the two is the scatter: about the
  geometric mean of each one, the CFD is off by a factor of 1.9, and the formulas by 4.8.
- **In 11 of the 14 the CFD gives less than was measured, and the most likely cause is the erosion equation.** Vieira and others did these calculations with another program and, among others, with the
  equation of the standard and the rebound of Grant and Tabakoff [30]. In the nine tests of theirs that are in the table, their CFD gives from 0.28 to 0.62 times the measured value, and this one from 0.20 to 0.65: the ratio between the two
  calculations goes from 0.72 to 1.28, with a geometric mean of 1.06. The flow, the trajectories and the rebound of the two agree. What both lack is a K and an n for their sand and their steel: with an
  equation taken from direct impact tests with that pair, the same CFD of theirs exceeds the measured value by 50 % on average. Whoever has a test of their own sand on their own material can put it into the base analysis (see 14).
- **The sharper sand removes more, and the equation does not know it.** At 27 m/s, the 300 µm sand of Vieira and others removed 1.9 times what the 150 µm sand did, and they put the difference down to the shape of the grains,
  which are sharper [30]. In the calculation the two remove almost the same, 0.375 and 0.365 mm/ton: Eq. 3.1 has neither the shape nor the size of the grain. The test itself also scatters: three repeats with 300 µm at 15 m/s
  went from 0.276 to 0.394 mm/ton.
- **In a long, level pipe, the sand arrives along the bottom.** In the tests of Kesana the calculation has more than $`110\,D`$ of pipe before the elbow, and more than 99 % of the sand arrives along its bottom, at 0.47 times the
  velocity of the air in the slowest test and at 0.60 to 0.64 times in the others. The CFD gives 0.20 times the measured value in the slowest and from 0.42 to 0.65 in the others, and the program warns about it (see 26.11).
- **The three that exceed the measured value** are E-2, that of Solnordal and case 5 of Table E-4, with 43 %, 47 % and 61 % of the peak coming from grains that had already hit the bend. In E-2 the sand is heavy for the fluid,
  0.21 kg per kg of air: the collisions between grains, which the calculation does not have, lower the peak (see 26.11).
- **The starting velocity matters in a short pipe.** In the test of Solnordal the sand comes from a 0.2 m pipe, in which the air moves at 21 m/s, and has $`25.8\,D`$ to
  speed up before the elbow, little for a 184 µm grain. The program releases the grains at the velocity of the fluid, and they hit at 69 m/s; in a separate
  calculation, with them released at 21 m/s, they hit at 62 m/s, and the peak falls from 1.89 to 1.32 times the measured value.
- **With a light, slow gas, the CFD does not have the reduction for grain size** of the bend formula (see 12.4): in the tests at 11 and 15 m/s with 150 µm, the formula gives
  about 50 times less than was measured, and the CFD, 0.40 and 0.44 times it.
- **Of the three rebound models, that of Forder came slightly closer to these tests.** With the constant restitutions, the CFD goes from 0.015 to 4.10 times the measured value, with 7 within the
  factor 2: they load too much the wall where the bend gathers the sand, and do not lift it from the bottom of a level pipe. With the rebound of Forder, it goes from 0.25 to 2.67, with 8 within and a
  geometric mean of 0.74, against 7 and 0.61 with that of Grant and Tabakoff, and it gives more erosion than the latter in all 14. The program starts with that of Grant and Tabakoff because it is the one that has the
  measured scatter of each impact, a choice made before this comparison; changing it because of the comparison would be fitting the calculation to the tests. Whoever wants the safe side runs both and keeps the larger.
- **With the roughness of an unfinished steel, the other two models come closer to each other and to the tests.** With 3.7° [28], the CFD with the constant restitutions goes from 0.32 to 3.32 times the measured value, with 10 within
  the factor 2 and a geometric mean of 1.06; with the rebound of Forder, from 0.25 to 2.84, with 9 within and 0.91. The largest difference between the two falls from 17 times, with the smooth wall, to 1.3. It weighs more in a long
  level pipe: each impact goes off to one side, and the sand does not stay at the bottom. In the tests of Kesana, the part of it that reaches the elbow along there falls from more than 99 % to between 7 and 18 %, and the constants go from
  0.015 to 0.20 times the measured value up to 0.57 to 1.13. The table does not have the model of Grant and Tabakoff with it, because the scatter that they measured already holds that of their plate: adding another would count it twice. In a
  pipe of unfinished steel, run also with one of the other two and this roughness, and keep the larger.
- **A match here does not prove each part of the calculation.** A rebound that loads the wall too much and an equation that removes too little hide each other.

No input changed because of these tests.

**A probe.** Test 0 of Table E-5 is that of a probe with its tip at 45°, in a 97.8 mm pipe that goes down, with gas at 29.3 m/s and 280 µm sand: 0.15 mm/ton measured, and 0.151 from the formula. It does not give the diameter
of the rod, how far it went in or how much straight pipe there was before it. The calculation assumes a 12.7 mm rod with its tip on the axis of the pipe, and two lengths before it. Table 12 gives the mean loss on the face of the
tip (see 26.13).

Table 12 — The mean on the face of the tip of a probe against the measured test, in mm/ton

| pipe before the tip | cells | CFD | CFD / measured | capture |
|---:|---:|---:|---:|---:|
| $`8\,D`$ | 174548 | 0.228 ± 3.1 % | 1.52 | 1.21 |
| $`71\,D`$ | 501176 | 0.115 ± 4.4 % | 0.77 | 0.62 |
| $`71\,D`$ | 839784 | 0.0980 ± 4.7 % | 0.65 | 0.53 |
| $`71\,D`$ | 2262420 | 0.108 ± 4.5 % | 0.72 | 0.58 |

- **The pipe before the tip weighs more than the mesh.** From $`8\,D`$ to $`71\,D`$ the loss falls to half: in the long pipe less sand reaches the axis, where the tip is, and the capture says how much. The test does not give this
  length, and so it is not known which of the two is closer to it.
- **The three meshes of the long pipe differ by up to 15 %**, a little more than the chance of the grains explains.
- **The flow in time does not change the loss here**: with $`8\,D`$ before the tip and less pipe after it than in the table (163712 cells), 0.224 ± 3.1 %, against 0.231 ± 3.1 % in the steady flow on the same mesh.
- **From 0.65 to 1.52 times the measured value, inside the factor of 2.** It is a single test, with two assumed dimensions: it shows the order of magnitude, and not an error margin.

### 26.11 What the calculation does not include

- The wall does not change shape as it wears. A large loss changes the flow and the impacts, and the rate no longer holds. The calculation that follows the worn wall is that of Clause 28.
- The grains do not break or become rounder on the way. In a choke, where they hit fast and many times, the standard warns that this happens (DNV-RP-O501, C.3), and the program repeats it.
- **The rebound is what we know least about.** The two measured models come from a few pairs of sand and metal, with a new, dry wall [32, 33]; your sand and your wall can give others. What
  it weighs is in 26.9 and 26.10, and the program warns when more than half of the peak comes from grains that had already hit the target.
- **In a liquid, the film between the grain and the wall cushions the impact**, and the calculation does not include it. With $`St = \rho_p\,U\,d/(9\mu_m)`$, a sphere does not come back from the wall when $`St`$ is below some 10, and only
  above some five hundred does it come back close to what it would in air [37]. A grain of 250 µm at 5 m/s in water has $`St`$ near 370.
- **Sand that slides along the wall wears nothing away in this calculation.** Eq. 3.1 of the standard is for impacts: a zero angle removes nothing. The abrasion of the sand that scrapes is left out, and where almost all the sand runs along the
  bottom of a horizontal pipe the calculation gives less than a test (see 26.10). The program counts the grains that enter the target through the bottom quarter of the section, minus those that enter through the top one, and warns when they exceed half
  of those released (`core/cfd/areia_no_fundo.py`). How much the rebound lifts them from the bottom changes with the model and with the roughness [31].
- **The turbulence has the same strength in the three directions**, that of the energy $`k`$ of the flow model. Near a wall the real one is weaker towards it, and fine sand hits a little less than in the
  calculation [42]. The part of that turbulence in the pressure and added-mass forces, which weighs more in a liquid than in a gas, is also left out; that of the oscillations that the flow in time shows is in (see 26.12).
- The grains do not hit one another and do not change the flow. In an elbow, this does not change the peak with 0.013 kg of sand per kg of fluid, and the peak falls about
  23 % with 0.25 [29]. The program warns when the sand exceeds 0.1 kg per kg of fluid.
- A single fluid: with gas and liquid separated in the pipe, the sand takes another path. The lift that the fluid makes on a grain passing close to the wall and its
  rotation are also left out.

### 26.12 Grains in a flow that changes

Code: `core/cfd/trajetoria_no_tempo.py`, `erro_da_janela.py`, `execucao/meio_gravado.py`.

With the flow in time (see 25.7), the motion, the impact and the measurement are the same, with the fields of the instant in which each grain is. Between two written frames, a time $`\Delta`$ apart, every field varies in
a straight line, the turbulence and the wall law too. The acceleration of the fluid (see 26.2) gains the part that changes in time:

```math
\frac{D𝐮}{Dt} = \frac{\partial𝐮}{\partial t}+𝐮\cdot\nabla𝐮,\qquad \Big(\frac{\partial𝐮}{\partial t}\Big)_k = \frac{𝐮_{k+1}-𝐮_{k-1}}{2\,\Delta}, \qquad (26.14)
```

and, at the ends of the window, the difference to the neighbouring frame.

Sand enters all the time: the starting instants cover the window evenly, by the Weyl sequence [48] of step $`\sqrt2-1`$. A grain that reaches the end of the window without having left the domain goes back to its beginning, because the window is a piece
of a flow that repeats itself on average.

**The error of the window.** Grains that start together meet the same eddies, and releasing more of them in the same window does not take this error away. The program cuts the window into ten equal pieces and measures the peak that each
one gives, that of the grains that started in it, $`x_1 \dots x_B`$ with $`B = 10`$. The error of their average, as a fraction of it, is

```math
s_J = \frac{1}{\bar x}\sqrt{\frac{\sum_j(x_j-\bar x)^2}{B\,(B-1)}}, \qquad (26.15)
```

and it already carries the randomness of the grains. What belongs to the flow is what is left after taking from it the statistical error of the peak, $`s`$ (see 26.5):

```math
s_E = \sqrt{\max(s_J^2-s^2,\ 0)}. \qquad (26.16)
```

When $`s_E`$ goes over the error asked for the peak and over $`s`$, a warning says to increase the window. The second limit exists because $`s_J`$, with ten pieces, has a randomness of its own, of a quarter of it either way: in a flow that did not
change, the warning would come out once in every thirty. An eddy that lasts longer than a piece makes two consecutive ones alike, and the true error is then larger than this one. In a choke it was two to three and a half times
larger (see 26.14), and the window alone does not show it: there the program warns by its length.

**Against what is known.** In a fluid that accelerates equally everywhere, the path of a grain between the frames follows the exact solution; in a recorded flow that does not change, the impacts are those of the steady one
(`tests/unit/test_cfd_trajetoria_no_tempo.py`, `test_execucao_areia_no_tempo.py`).

**In the tee with a short blind leg** (see 25.7), with 20 000 quartz grains of 0.28 mm in gas at 29.3 m/s:

- in the steady flow that did not settle, the peak is 0.699 mm/ton, with an error of 4 %, and 99 % of it comes from grains that had already rebounded; 89 of the grains never leave the domain;
- in the flow in time, the peak is 0.183 mm/ton, with an error of 8 %, at another place of the wall, and 89 % of it comes from the first impact; all the grains leave. The average on the target wall falls from 0.030 to 0.018 mm/ton;
- with the frames 0.4 and 0.8 $`D/V_m`$ apart instead of 0.2, the peak is 0.179 and 0.187 mm/ton, at the same place: the difference is within the error.

The iterations of a steady simulation that does not settle are not instants of the flow, and the erosion in one of them can come out very far from that of the flow that changes: here, almost four times above it.

### 26.13 Loss at the tip of a probe

Code: `core/cfd/erosao_na_ponta.py`.

A probe measures the loss of the whole element, the tip face (see 23.5), and the whole face is also what the formula of the standard uses (see 12.7). The number that compares with both is the average over it, and not the peak in a disc:

```math
\bar E_h = \frac{1}{A_h}\sum_{x_i \in \text{tip}} w_i, \qquad (26.17)
```

with $`w_i`$ that of each impact (see 26.4), $`A_h`$ that of Eq. (23.13) and the statistical error of Eq. (26.12). The **capture** says how many grains reach the face, against the $`n_0`$ that would see it with the sand spread evenly over the section and moving in a straight line, which is the hypothesis of the standard:

```math
C_h = \frac{n}{n_0},\qquad n_0 = N\,\frac{\pi r^2\tan\alpha}{\pi D^2/4}, \qquad (26.18)
```

with $`n`$ the grains, out of the $`N`$ released, that hit it at least once. Below 1, the fluid turns the grains around the rod, or the sand runs closer to the wall; above, it comes more in the middle of the pipe. The map, the points of highest erosion and the mesh study still hold, over the whole rod.

**The wall of the rod is exact for the grain**: the distance and the normal are those of the solid of Eq. (23.12), and not those of the flat faces of the mesh.

### 26.14 Erosion in each part of a choke

Code: `core/cfd/erosao_por_parte.py` and `core/cfd/choke/superficies.py`.

The target wall of a choke has parts that are replaced separately: the piece of the inlet pipe, the body (with the floor and the ceiling of the gallery), the outside of the cage, the windows, the plug and the bore. For each one the program gives the largest of the averages in a disc with its centre in it (see 26.5), the average over the whole of it, $`\sum w_i`$ over its area, and the number of impacts. Near
an edge, the disc also takes in the neighbouring part.

- The formula of the gallery (see 12.9) is for the body and the outside of the cage: only those two parts compare with it. For the others the standard has no formula.
- A trim is usually made of a harder material than the body. The calculation uses the material of the base analysis in every part; for another one, run another analysis.

**How long the sand needs to travel.** The choke of the example project was simulated on two computers, with the same program and the same mesh: on one, with 4 processes and the starting window, of 100 D/U; on the other, with 10 processes, a window of 300 D/U and twice the grains. Both windows came after
a start of about 50 D/U. On average the flow is the same: the pressure drop is 302 and 309 kPa, with errors of 2.5 % and 2.0 %. Table 13 gives the largest value of three parts, with the sand in the whole window and in each piece of it alone.

Table 13 — The largest value in three parts of the choke of the example project, in mm/ton, in windows of several lengths

| the window | plug | bore | windows |
|---|---:|---:|---:|
| 300 D/U | 0.157 | 0.099 | 0.040 |
| each third of it, 100 D/U | 0.188, 0.153 and 0.134 | 0.083, 0.122 and 0.117 | 0.039, 0.045 and 0.060 |
| that of the other computer, 100 D/U | 0.129 | 0.097 | 0.044 |
| each sixth of the one of 300 D/U, 50 D/U | 0.119 to 0.194 | 0.056 to 0.215 | 0.033 to 0.100 |
| each piece of it of 25 D/U | 0.106 to 0.233 | 0.064 to 0.253 | 0.031 to 0.110 |
| each piece of it of 12.5 D/U | 0.122 to 0.236 | 0.053 to 0.441 | 0.031 to 0.172 |

- **A hundred D/U are not enough for the peak.** The four windows of that length give the plug from 0.129 to 0.188 mm/ton, with a standard deviation of 18 % of their mean. The error that the program measures between the pieces of a window (see 26.12) does not say so: it was 8.4 % in that of one computer and 5.0 % in the
  first of the other, simulated alone. Each window is a random sample, and with four of them that deviation is only known to about 40 % of itself.
- **The peak remembers what went by for a long time.** At its place, the standard deviation from one piece to another is 28 % with 12.5 D/U, 23 % with 25, 20 % with 50 and 18 % with 100. If each piece did not depend on the one before, it would fall by half each time that the piece is four times longer.
- **With 300 D/U about 10 % are left**: the 18 % divided by $`\sqrt3`$, as if the three thirds did not depend on one another. The program measures 6.5 % in that window. Below 300 D/U a warning says so when the analysis is set up.
- **In a short piece, the peak falls in one part or in another.** In 13 of the 24 pieces of 12.5 D/U, and in 4 of the 6 of 50, the bore loses more than the plug; in none of the four of 100.
- **Only the plug loses at the same place.** In all the pieces of 50 D/U or more its largest value is at the edge across the middle of the back window, within a stretch of 13 mm. In the bore it moves over the whole wall from one piece to another.
- **A piece has fewer grains, and the largest of several uncertain values tends to come out larger.** That is why the lower rows go above the top one. The statistical error, which only counts the grains, is 2.5 % at the peak of the window of 300 D/U and 3.5 % at that of the one of 100.

**The grains in these cells.** The trajectories run in tetrahedra, as in 26.2. A thin, skewed cell, next to a curved wall, can have its centre on the outer side of one of its faces, and a tetrahedron would come out inside out. There their common vertex is no longer the centre: it moves inwards until it sees all the
faces from the right side, by Agmon's relaxation method [56], and the field at it is that of the centre plus the gradient times the offset. If even that does not work, the mesh is refused.

## 27 User equations

Reference: D-2026-12-25-3.

The user writes an expression with the variables of a simulation, and the program calculates it at each point. Code: `core/equacoes/` (the language, which does not know what a pipe or a mesh is) and `core/cfd/variaveis/` (the variables, read from what
the solver wrote).

### 27.1 Reading and checking

A reader of its own turns the text into a tree. It only understands numbers, the names of the list, the four operations, the power, the comparisons, `and`, `or`, `not` and the functions of the list: a project received from someone else brings equations, and nothing
they say is run as a program. The order of the operations is the usual one; $`-a^2`$ is $`-(a^2)`$, and $`a^{b^c}`$ is $`a^{(b^c)}`$.

Before any data, each piece of the tree has three things checked:

- **The dimension**, the exponents of kilogram, metre, second and kelvin, in exact fractions. Only values of the same dimension are added and compared, and a logarithm or a sine asks for a dimensionless number. A velocity raised to 2.6 has the exponent 13/5, with no
  rounding. The exponent of a value with a dimension must be an exact number, or else that of the result is not known. The constant $`K`$ of the material has the dimension $`(\text{m/s})^{-n}`$, with its own $`n`$.
- **Whether it is a number, a vector or a yes or no.**
- **The places where it has a value**: the cells, the wall, the openings, the curve of the iterations, that of the time and the recorded instants. An expression holds in the intersection of the places of its variables, and this decides whether it is a drawing, a curve or a
  number. If that is empty, the equation is refused: a residual and the wall shear stress do not meet anywhere.

The calculation is done in SI units, in double precision. A division by zero, the root of a negative number or the logarithm of zero give a point without a value, which stays without a value to the end, inside an `if` too; an average over a region with such a point has no value.

### 27.2 Where the values come from

- **In a cell**, what the solver wrote in it. The pressure `p` is counted from the average at the outlet, without the weight of the fluid column, as in the drawings.
- **At a point of the wall**, what the solver wrote on the face; where it writes none, that of the cell next to it, its own zero-gradient condition. The velocity at the wall is zero. The stress `tau_w` is the one that the fluid makes on the wall, that of the solver with the opposite sign.
- **On a curve**, what the solver measures at each iteration or at each step.
- **The flow in time**: a drawing of an instant comes from its frame. The other values are those of the steady flow from which it started, and the screen says so.

### 27.3 Gradient

`grad`, `div` and `curl` are only calculated in the steady flow. The gradient in a cell $`c`$ is the least-squares one over the neighbours and, at the boundary, over the centres of the faces, with the inverse of the square of the distance as its weight:

```math
𝐠_c = \Big(\sum_j𝐞_j𝐞_j^{𝖳}\Big)^{-1}\sum_j𝐞_j\,\frac{\varphi_j-\varphi_c}{\lvert𝐝_j\rvert},\qquad 𝐞_j = \frac{𝐝_j}{\lvert𝐝_j\rvert}, \qquad (27.1)
```

with $`𝐝_j`$ from the centre of the cell to that of the neighbour. A field that varies linearly comes out exact in any mesh. The Gauss one, which the solver uses in its own calculation, misses that of such a field in the skewed cells: in the meshes of the example project, by 15 to 33 % in the
worst of every hundred. On a wall face, with $`𝐝`$ from the centre of the cell to that of the face and $`𝐧`$ the normal, the gradient keeps the part that runs along it and changes the one that crosses it:

```math
𝐠 = 𝐠_c+𝐧\,\frac{\varphi_f-\varphi_c-𝐠_c\cdot𝐝}{𝐧\cdot𝐝}. \qquad (27.2)
```

### 27.4 Regions and sequences

`average` is $`\sum w f/\sum w`$ and `integral`, $`\sum w f`$, with $`w`$ the volume of each cell or the area of each face. The functions in time are the average and the deviation with the weight of each row,

```math
\bar f = \frac{\sum_i w_i f_i}{\sum_i w_i},\qquad s_f = \sqrt{\frac{\sum_i w_i\,(f_i-\bar f)^2}{\sum_i w_i}}. \qquad (27.3)
```

- **Over the iterations**, each one weighs 1.
- **Over time**, on a curve, the weight is the duration that the row stands for, half of the step before it and half of the one after it, and the calculations start where those of the program start, after the beginning that does not count (see 25.7).
- **In a drawing of the instants**, all the frames of the window are worth the same, because they come at equal intervals. They do not fit in the memory together: the average and the deviation are added up one frame at a time, by Welford's calculation [58], and a function inside another one asks for
  one more pass over the frames. The deviation is that of each cell, in time; in a cut, the value of each quadrilateral is the average of the two cells that touch it.

## 28 Wall that recedes with the erosion

Reference: DNV-RP-O501, Appendix C, C.3; D6 of the CFD plan; D-2026-12-25-4.

The standard says that the geometry can be changed with the accumulated loss, that this costs a lot and that the fixed shape serves in most cases (C.3). The program does it when asked, in stages. In each one, the geometry is a single one; at its end the wall recedes by what the sand took
from it, and the next stage redoes the flow and the sand in the new shape. It is the usual way of joining the erosion with a mesh that deforms [59, 60, 61]. Code: `core/cfd/recuo.py`, `execucao/recuar.py`.

### 28.1 Stages

The rate at which a place of the wall recedes is its loss per kilogram of sand, the average over the disc around it (see 26.5), times the sand rate of the base analysis, which is always the same: $`r = E_{L,m}\,\dot m_p`$. It stays fixed during the stage, and the wall moves by
$`r\,\Delta t`$. This is the explicit Euler method, and its error falls in proportion to the size of the stages.

- **The size of each one** comes from their number, $`\Delta t = T/N`$, or from the largest recession allowed in one, in heights $`h_1`$ of the first cell: what is left up to $`T`$ is then divided into equal parts, the fewest that fit in $`\Delta t\cdot\max r\le\lambda\,h_1`$.
- **The error of the stages.** With $`r_k`$ the rate of the deepest place in stage $`k`$, the program compares what it added up, $`\sum r_k\Delta t_k`$, with the trapezoidal rule, in which the rate varies in a straight line from one stage to the next; that of the end of the last one was not calculated, and the
  straight line of the last two is used. The difference, as a fraction of the depth, goes to the results, and a warning comes out above 10 %.
- **The beginning of the cut does not recede.** The stretch from which the inlet copies the flow (see 23.3) must have the same section at its two ends. The wall stays in place up to the copied plane, and the recession grows from zero to the whole over the next diameter.
- **The life without the recession** is the usual one, the thickness divided by the highest rate of the design wall (see 18.2).

### 28.2 Movement of the wall

Code: `core/cfd/deformacao.py`.

Each face loses $`\delta_f`$ along its normal. A point of the wall belongs to several faces, and what is asked of it is that the plane of each one move by what it wore, $`𝐧_f\cdot𝐱 = \delta_f`$. The solution is the least-squares one, with the angle $`w_f`$ of the corner of each
face as its weight, written in the eigenvectors $`𝐞_i`$ of $`A`$, of eigenvalue $`\lambda_i`$:

```math
A = \sum_f w_f\,𝐧_f𝐧_f^{𝖳},\quad𝐛 = \sum_f w_f\,\delta_f\,𝐧_f,\qquad𝐱 = \sum_i\frac{𝐞_i\cdot𝐛}{\lambda_i}\,𝐞_i,\quad\text{with }\lambda_i>\lambda_1\tan^2\!\frac{45°}{2}. \qquad (28.1)
```

On a smooth wall only the first eigenvector is left, the normal, and the point moves along it by the average of the depths. At an edge, two planes of the same weight with the angle $`\theta`$ between their normals have $`\lambda_2/\lambda_1 = \tan^2(\theta/2)`$: above 45° each wall recedes by what
it wore, and the edge stays an edge. It is Jiao's way [62] of moving a surface by the planes of its faces, which there weigh by their area; with the angle, a large face does not hide the plane of a small one next to it.

**The bottom of a cavity.** The averages at the points smooth what is asked, and a face at the bottom of a cavity of a few faces would move by less than it wore. The program measures how much each face moved, adds what is missing to what it asks for and repeats, twice, never asking for less than
zero (van Cittert's iteration [63]). What the mesh still does not show is not lost: it is added to the depth (see 28.4).

### 28.3 Inner points

Code: `core/cfd/molas.py`.

The inner points of the mesh follow the wall through a network of springs, one on each edge, with the inverse of the square of its length as stiffness. The displacement $`𝐮`$ of each free point is that of the equilibrium,

```math
\sum_b\frac{𝐮_b-𝐮_a}{\ell_{ab}^2} = 0, \qquad (28.2)
```

and is found by conjugate gradients. The short edges are stiff: the thin cells next to the wall move whole with it, and those that give way are the long ones, in the middle of the pipe. Batina [64] uses $`1/\ell`$; in a deep and narrow cavity, with $`1/\ell`$ the edges along the
wall pull the thin layers out of it, and the cells cross one another. A point of the outlet opening only moves in its plane, and a point of the wall still slides along it.

The cells are always the same ones, with the same numbers, and the recession is always counted from the design mesh. That is why each field passes from one stage to the next cell by cell, and the flow of the stage starts from that of the previous one. The new mesh is checked twice before anything is
simulated in it: the cut into tetrahedra of the trajectories (see 26.14) and the solver's checker. One that does not pass ends the calculation there, with the reason.

### 28.4 Depth and perforation

Code: `core/cfd/profundidade.py`, `solido.py`.

The depth of a place is the distance from the worn wall to the design one, to the nearest point of its triangles [65], plus the part that the mesh did not show. Adding up what each face lost would give another number where the worn wall became sloped. When the mesh shows less
than 90 % of the largest depth, a warning says that the flow was redone in a cavity shallower than that of the calculation.

The wall is perforated when the depth reaches the given thickness $`t`$: that of the pipe, that of the end of a blind leg and that of the body of a choke. The time is found inside the stage. A part that the flow surrounds, such as the rod of a probe, wears from both sides: from each face the
program follows the metal there is in front of it, $`L = (𝐲-𝐱)\cdot𝐧`$, with $`𝐲`$ the place of the other wall that the normal meets, and it ends when the first $`L`$ reaches zero.

### 28.5 Checking

- **A wall that recedes evenly** ends where it should, at the worst point, within $`4\times10^{-16}`$ of the recession in a straight pipe, $`5.3\times10^{-4}`$ in a reducer and $`2.3\times10^{-3}`$ in a bend. In a tee the worst point is off by 1.3 %, and only 6 faces exceed 1 %; on the rod of a probe, 12 %, on 32 faces of the foot and of the edge of the tip.
- **A cavity of 0.2 D**, with the starting cells of the target: the mesh shows 95 % of it, and the depth, with what is missing added, comes out within $`10^{-7}`$ of the one asked for.
- **The same calculation stopped and continued** gives the same numbers, because the displacements of each stage are kept.
- **In the example of the user manual**, a bend of 522 240 cells in four stages, the mesh showed 97 % to 99 % of the largest depth and stayed good: the largest non-orthogonality angle went from 24.1° in the first stage to 24.7° in the last. The statistical error of the peak was between
  3.1 % and 4.1 % in all of them.
- What 26.9 and 26.10 say of the calculated erosion holds in each stage: the recession follows the rate of the CFD, with its errors.

### 28.6 What the calculation does not include

- **The strength of the pipe.** A thin wall may burst under the pressure before it is perforated. The smallest thickness that withstands the pressure belongs to another calculation.
- A cavity narrower than a few cells of the target, or a wall that folds over itself, end the calculation. The program does not make the mesh again on the worn surface.
- The roughness of the worn wall is that of the input, the same in every stage, and so is the sand rate.
- The outlet stays where the analysis put it: if the new shape brings backflow, a warning says so, and the downstream length is increased in the analysis.

## 29 Layers of the flexible pipe

Reference: API RP 17B, Table 1 (what each layer is); D7 of the CFD plan; D-2026-12-25-5.

Each layer of the section (see 16.4) can have the manufacturer's data, by form: the interlocked strip, the extruded sheath, the wires, the shaped wires and the tapes. None enters the erosion calculation of the standard. They serve the calculations and the
drawings, and those of the carcass, the exact mesh (see 30). Missing data are not an error: only what depends on them is not calculated. Code: `core/geometria/camadas/`.

### 29.1 Helices

Code: `core/geometria/camadas/helice.py`, `medidas.py`.

Unrolled, the cylinder of the mean diameter $`D_m`$ of a layer is a strip of width $`\pi D_m`$, and $`n`$ equal pieces side by side are $`n`$ parallel lines on it, at the angle $`\varphi`$ from the axis of the pipe. With $`L`$ the lead of one turn of the same piece and
$`b`$ its width,

```math
\tan\varphi = \frac{\pi D_m}{L},\qquad v = \frac{\pi D_m\cos\varphi}{n} = \frac{L\sin\varphi}{n},\qquad F = \frac{b}{v}, \qquad (29.1)
```

with $`v`$ the spacing, the perpendicular distance between the middle of one and that of its neighbour, and $`F`$ the part of the turn that they fill. $`D_m`$ is that of the middle of the thickness of the layer; that of each ply, the one of the middle of its
part, with equal parts.

- **Two data for the same angle** must agree within 0.1°: the angle and the lead or, in a tape, the width with the overlap, which give the spacing. Beyond that the layer is refused; within it, the lead is used, which is measured with more digits.
- **Wires** that do not fit in the turn ($`b>v`$) are refused. **Shaped wires** that interlock are wider than the spacing; the difference, with the gap, is the overlap of the flanges, which does not exceed half of the profile.
- **Tapes**: the overlap is what is left of the width beyond the spacing. The mean thickness of a ply is that of the tape times $`b/v`$; the largest, that of the tape times the smallest integer not below $`b/v`$. The thickness of the layer lies between that of
  one tape in each ply and the largest; beyond that, a warning.
- **Fibres**: those of a unidirectional tape make with the axis of the pipe the angle of the ply plus theirs with the axis of the tape, between −90° and 90°; those of a plain weave, that one and the one at 90° from it.

### 29.2 Carcass strip

Code: `core/geometria/camadas/tira.py`.

In the section normal to the strip, in millimetres, $`x`$ runs along the pipe and $`y`$ from the bore outwards, with $`y=0`$ at the smallest inner diameter. Each strip is an S lying down: a straight part on the inner face, the web that rises, a straight part on
the outside and, at each end, a hook that turns back inside its neighbour. This is the shape of the single-strip carcasses, with the folds as arcs of a circle, as described by a patent of the process [66], the finite element analysis of Gomes [67] and the
tests of Belfroid et al. [68]. With the height $`H`$ of the layer, the thickness $`t`$ of the strip, the inner radii of the folds $`r_g`$, $`r_a`$ and $`r_f`$ and the angle $`\alpha`$ of the web to the axis,

```math
\begin{aligned}
d &= H-t,\quad R_g = r_g+t,\quad R_a = r_a+t,
\\ \ell &= \frac{d-(R_a+r_f)(1-\cos\alpha)}{\sin\alpha},\quad a_c = p-g-R_g-R_a\tan\frac{\alpha}{2},
\end{aligned} \qquad (29.2)
```

where $`d`$ is the depth of the groove, $`\ell`$ the straight part of the web, $`a_c`$ that of the inner face, $`g`$ the gap and $`p = P\sin\varphi_h`$ the pitch $`P`$ in the normal section, with $`\varphi_h`$ the angle of the helix.

- **The gap** $`g`$ is the opening of the groove at the inner face, from the point where the web, extended, cuts it to the hook of the next strip. With a radial web, it is the width of the groove. It cannot be smaller than that of the hook against the web,
  $`g_c = (R_g+(d-R_g)\cos\alpha)/\sin\alpha-R_g`$.
- **The hook touches the bottom of the groove from inside**: this is what holds one strip to the other. Between the two there is a wedge with no height.
- **What the fluid does not wet is only drawn.** The outer part has the length that leaves, on the sheath side, the same gap as on the bore side, and the arms of the hooks come from the width of the strip, which folding does not change on the line at the
  middle of the thickness.

### 29.3 Drawings

Code: `core/geometria/camadas/secoes.py`, `corte_camadas.py`, `camadas_3d.py`.

The shape of a piece is that of the section normal to it. With the layer unrolled, $`s`$ around the pipe and $`z`$ along it, the piece that turns to the side $`\sigma`$ ($`+1`$ to the right) has $`x = z\sin\varphi-\sigma s\cos\varphi`$. A cut by a plane with the axis
of the pipe shows it at $`z = x/\sin\varphi`$, and a cross-section, at $`s = \sigma(z\sin\varphi-x)/\cos\varphi`$: this is why an armour wire appears wider in the section than it is. In 3D, the shape goes along the helix, every few degrees of the turn, and each
layer ends before the one inside it. The corners of the profiles and of the tapes come out sharp. For a C or T profile, of which the layer does not have the dimensions of the shape, the space that it takes is drawn.

## 30 Exact carcass in the CFD mesh

Reference: DNV-RP-O501, 4.11 (the geometry factor of the carcass); D7 of the CFD plan; D-2026-12-25-6.

Without it, the wall of the mesh of a flexible pipe is a smooth bore with the smallest inner diameter, and the edge of the strip, where the sand removes most, does not exist. With it, the strips enter the mesh with the shape of 29.2, as a helix, along the
centreline of the pipe (Figure 7). Code: `core/cfd/carcaca/`, `core/cfd/caso_carcaca.py`.

![Figure 7 — The cells between two strips of CFD setup 6, cut along the axis](../capturas/en/cfd_carcaca_malha_corte.png)

### 30.1 Strips on any centreline

Code: `core/cfd/carcaca/lugar.py`, `passo.py`.

Each strip is rigid and follows the centreline. At the angle $`\psi`$ around the pipe, its section is in the plane that goes through the axis, with the origin at the place $`s_t`$ of the centreline $`𝐂`$:

```math
𝐏(x,y) = 𝐂(s_t)+\frac{x-x_t}{\sin\varphi_h}\,𝐭(s_t)+\Big(\frac D2+y\Big)\,𝐞_r(s_t,\psi),\qquad s_t = s_0+q\,P\pm\frac{E\,P\,\psi}{2\pi}, \qquad (30.1)
```

with $`x_t`$ the middle of the strip, $`q`$ its number, $`E`$ how many go side by side and the sign by the direction of the helix. In a straight pipe all the gaps are equal. In a bend of radius $`R_c`$, the distance from one strip to the next is that of the
centreline times $`1+(D/2)\cos\psi/R_c`$: the gap opens on the extrados and closes on the intrados.

**The gap is checked around the whole turn and along the whole cut.** Outside $`[g_{\min}, g_{\max}]`$, which are data of the strip, that radius or that pitch are not those of an intact carcass, and the mesh is refused, with the place and the gap. This is a
calculation of geometry. How much each gap opens in a real pipe depends on the stiffness of all the layers and on the friction between them, and the program does not calculate that: whoever has the result of such an analysis gives it in the pitch table.

**The pitch along the pipe** is $`P(s)`$, linear between the places given and constant outside them. How many strips there are from one place to another is the integral of $`1/P`$, and in each piece, with $`P = P_i+b\,x`$,

```math
N-N_i = \frac{\ln(1+b\,x/P_i)}{b},\qquad x = \frac{P_i\,(e^{b(N-N_i)}-1)}{b}. \qquad (30.2)
```

### 30.2 Cells

Code: `core/cfd/carcaca/linha.py`, `vao.py`, `molde.py`, `enrolado.py`, `projeto.py`.

The mesh is the program's own: the section of one pitch, in quadrilaterals, wound as a helix in the place of the outer rings of the pipe mesh (see 24.2). Each wall point is on the exact surface, and the folds of the strip are arcs. A generator that cuts
cubes by a surface of triangles rounds off exactly the edge that one wants to see.

- **The size of the faces** on the strips is given in degrees of the outer arc of the hook.
- **The layers at the wall** are those of the pipe mesh up to one fifth of the smaller of the two, the opening or the depth of the groove. If not even two fit, the first cell shrinks.
- **The mouth of the groove** is where the largest circle that fits between the two strips touches them with 60° between the tangents: there the wall layer goes from the inner face into the groove, and three quadrilaterals meet with equal corners.
- **The wedge** between the hook and the bottom has no height. The mesh ends in it where the opening is the larger of two: the one that the hook leaves 30° from the point where it touches, and 1.5 times the largest grain. A grain that still does not go
  through is refused.
- **Around the pipe** the number of faces is a multiple of 8 and of the columns of one turn of the helix, for the lines of the mesh to meet after each turn. The meeting with the core of the pipe, which stays in flat discs, jumps one station every few steps,
  and the faces of the jump are cut along the diagonal, into two triangles.
- **At the two ends of the cut** the wall is a smooth bore, and over one pitch it becomes the carcass. The groove between the strips begins and ends there, at a wall with no thickness.

**The wall and the metal in the drawings** (`core/cfd/carcaca/tiras_no_plano.py`; D-2026-12-26-1, to be confirmed by the owner). Around the pipe the mesh follows the helix by chords, as many as the faces of one turn. The section draws the exact wall: each point
$`(x, y)`$ of the profile moves along the helix of Eq. (30.1), and is in the plane of the section, with centre $`𝐂`$ and normal $`𝐭`$, at the angle $`\psi`$ where $`(𝐏(x,y;\psi)-𝐂)\cdot𝐭 = 0`$, which is found with Newton's method. One turn in the section is
therefore $`E`$ pitches along the profile. The metal is the whole polygon of the strip (see 29.2), taken to the plane in the same way, and in the cut along the axis it is the profile itself, at the place of each strip. None of this enters the mesh or any calculation. In a
bend so tight that a point of the profile passes through the plane more than once, the wall that is drawn is that of the mesh, without the metal.

### 30.3 Flow

The boundary conditions and the numerical schemes are those of 25. The plane that the inlet copies is inside the carcass, and the flow that reaches the target is already that of a pipe with it.

**The friction factor** does not come from the wall shear stress: the flow also pushes the strips, and at the bottom of the groove it goes backwards. It comes from the drop of the mean pressure between two stations of the stretch before the target, a whole
number of strips apart, at a distance $`L`$ from one another, with $`G=\rho U`$ and what the acceleration of the fluid takes:

```math
\lambda = \Big[(p_1-p_2)-G^2\Big(\frac1{\rho_2}-\frac1{\rho_1}\Big)\Big]\frac{2D\rho}{G^2L}. \qquad (30.3)
```

The program shows it next to that of Colebrook with the equivalent roughness of the rule of thumb, $`\varepsilon = D/250`$ (API RP 17B), which is the same for any shape of strip. The difference is shown without a warning. In CFD setup 6 of the example project they are 0.0347 and 0.0284.

The $`y^+`$ of the checks is that of the inner face of the strips. Inside the groove the velocity near the wall is small, and the fluid goes backwards: the wall law is not the one there, nor is the shear stress that it gives.
The faces that close the groove at the two ends of the cut are not a wall of the pipe: the $`y^+`$ drawing leaves them without colour, and a user equation (see 27) does not count them as wall.

### 30.4 Grain next to the strip

Code: `core/cfd/carcaca/paredes.py`.

The trajectories are those of 26. What changes is the wall: the grain meets the exact strip, and not the flat faces of the mesh. In the plane that goes through the point and the axis, its coordinates in the section of the strip give the distance $`d`$ to the
wetted line and its normal, $`(n_x,n_y)`$. The surface is that line taken along the helix. Going around, the foot moves along

```math
𝐓 = A\,\big[(1-\rho\,𝐤\cdot𝐞_r)\,𝐭+z\,𝐤\big]+\rho\,𝐞_\psi, \qquad (30.4)
```

with $`A`$ the lead of the helix per radian, $`\rho`$ the radius of the foot, $`z`$ its distance to the place of the strip and $`𝐤`$ the curvature of the centreline. The distance does not change along $`𝐓`$, and from this come the normal and the
distance to the surface:

```math
𝐦 = n_x\sin\varphi_h\,𝐭+n_y\,𝐞_r,\qquad𝐠 = 𝐦-\frac{𝐦\cdot𝐓}{𝐓\cdot𝐞_\psi}\,𝐞_\psi,\qquad
𝐧 = \frac{𝐠}{\lVert𝐠\rVert},\qquad h = \frac d{\lVert𝐠\rVert}. \qquad (30.5)
```

Against the surface searched point by point, the distance comes out within $`10^{-3}`$ of the radius of the grain, and the normal, within 0.2°.

**Between two steps around the pipe the face of the mesh is a chord**, and the exact wall passes it by $`\frac D2(1-\cos\frac\pi n)`$, with $`n`$ faces around. Where the chord goes into the fluid, the impact is on it. On a fold of small radius this changes the
impact angle: with 16 faces around, 95 % of the impacts on the folds have the angle within 12° of the exact one; with 24, within 6°. The flat faces stay within 2°. The starting mesh has many more faces around than that.

### 30.5 Disc, parts and geometry factor

Code: `core/cfd/disco_erosao.py`, `core/cfd/carcaca/disco_do_duto.py`, `parede_carcaca.py`, `fator.py`.

- **The disc** over which the erosion is measured (see 26.5) is $`4R\sin(\theta/4)`$ wide, with $`R`$ the outer radius and $`\theta`$ the turn of the fold that looks at the flow: with its centre at the middle of the arc, it ends at the two tips. A larger one
  takes in the wall beside it, and a warning says how much.
- **The parts** of the strip are the hook, the inner face, the bend to the web, the web and the groove bottom. For each one, the highest erosion over a disc and the average are given, in the target. A point of highest erosion on a strip outside it also says its part, with a warning: the mesh of the strips is the same along the whole cut, but the bend model only calculates the target.
- **The geometry factor** of the erosion analysis is $`GF\ge2`$, on the bend model (see 12.8). That of the CFD is $`GF_\text{CFD} = E_\text{CFD}/(E_\text{model}/GF)`$, with $`E_\text{CFD}`$ the highest erosion on the strips of the target. **It depends on the disc**: the loss
  gathers in a narrow band of the edge, and a larger disc mixes it with the wall beside it. So there are two. That of the disc $`0.1\,D`$ wide, the usual one (see 26.5), compares with the bend model, which is that of a smooth wall, and with a CFD of a smooth bore. That of the disc of the strip shows how much the edge loses. Both carry the difference between the CFD and the
  bend model in a smooth bore; the same analysis without the exact carcass separates the two.

### 30.6 Checking

- **The cells** passed the checker of the solver in 13 variants: both hands of the helix, the web or the hook facing the flow, one and two strips side by side, a pitch that changes along the pipe, a bend, a thin first cell and an almost sharp corner. The highest
  non-orthogonality lies between 50.7° and 56.0°, and the skewness stays below 1.4 (the limits of the solver are 70° and 4). The volume of the mesh is that of the bore plus that of the grooves.
- **The wall** is checked against a helix written apart, with nothing in common with that of the mesh: its points, the distance and the normal that the grain uses and the area of each part of the strip.
- **The pressure drop** of (30.3) is checked against a field written out in full, also with a gas that expands.

**CFD setup 6 of the example project**, in a 45° bend of a 50.8 mm pipe with a radius of 10 diameters, has 2 070 601 cells. The same cut without the exact carcass, with a smooth bore, has 151 392. Table 14 gives the loss in each part of the strip, and Table 15, the highest erosion in the target over discs of different sizes, with the same impacts.

Table 14 — The erosion in each part of the strip in CFD setup 6, over the disc of the strip

| part | highest, in mm/ton | average, in mm/ton | impacts |
|---|---:|---:|---:|
| hook | 0.756 | 0.0216 | 183632 |
| inner face | 0.452 | 0.0095 | 169801 |
| bend to the web | 0.046 | $`4.4\times10^{-5}`$ | 420 |
| web | $`6.9\times10^{-5}`$ | $`1.3\times10^{-7}`$ | 105 |
| groove bottom | $`1.5\times10^{-5}`$ | $`3.5\times10^{-8}`$ | 58 |

Table 15 — The highest erosion in the target of CFD setup 6, with a larger and larger disc

| disc | in pipe diameters | highest, in mm/ton | error | geometry factor |
|---|---:|---:|---:|---:|
| 0.918 mm | 0.018 D | 1.221 | 7.0 % | 9.91 |
| 1.837 mm (that of the strip) | 0.036 D | 0.756 | 4.3 % | 6.14 |
| 3.048 mm | 0.060 D | 0.481 | 3.3 % | 3.90 |
| 5.080 mm (the usual one) | 0.100 D | 0.315 | 2.3 % | 2.56 |
| 10.160 mm | 0.200 D | 0.153 | 1.5 % | 1.24 |

- **In the smooth bore the CFD and the bend model agree**: the highest erosion of the CFD is 0.129 mm/ton, with an error of 3.5 %, against 0.123 from the model without the carcass factor. What the carcass shows is its own.
- **Over a disc of one tenth of the diameter the geometry factor is 2.56**, where the erosion analysis uses 2, the smallest that the reference allows. Against the CFD of the smooth bore, over the same disc, it is 2.44 times. Table 15 shows why it is always given with its disc: the same impacts give a factor of 9.91 over a disc of 0.918 mm and of 1.24 over one of 10.160 mm.
- **The peak is on the rounded edge of the hook**, on the side of the strip that receives the flow, on the extrados, 0.7 mm after the end of the pipe bend: it is 0.772 mm/ton over the disc of the strip, against 0.756 in the target. That is where another published CFD of a flexible pipe bend finds it, with another strip, another sand and another gas [69]: on the edge of each strip that faces the flow. The values do not compare.
- **Almost the whole peak comes from rebounds**: 98 % of its erosion is from grains that had already hit the target, and the program warns about it. With the rebound model of Forder in place of that of Grant and Tabakoff, in the same flow and with 100 000 grains, the peak becomes 1.001 mm/ton (error of 4.8 %), and the factor over the disc of one tenth of the diameter, 3.16. The place is the same. 26.9 says how much the rebound weighs in other cases.
- **What this does not prove.** The erosion in a carcass was not compared with any test, and the example is a single strip, with example dimensions. The factor by CFD serves to compare strips, pitches and conditions; that of the erosion analysis remains the one the user puts there.

### 30.7 What the calculation does not include

- **The deformation of the strips and the friction between the layers.** The opening of the gaps is that of the geometry, or the one that the user gives.
- **The clearance between the hook and the bottom.** In a real carcass the two touch in some places and leave slits in others; here they touch everywhere, and the fluid does not go behind the carcass.
- **The crests** that many strips have at the tips, which are on the outside.
- **The receding wall** (see 28): the strip has tenths of a millimetre of radius, and the recession changes its whole shape.

## Annex A (informative) Traceability matrix

Each equation of the standard that the program uses → the function that calculates it → the test that redoes it by
hand with the literal constants of the standard (relative tolerance $`10^{-12}`$): Table A.1 for the equations,
Table A.2 for the tables, figures and appendices of the standard and Table A.3 for the methods that do not come from
the standard. The test `tests/unit/test_manuais.py` checks that each equation cited in the code is here, that each
function exists and that each test exists.

### A.1 Equations

Table A.1 — The equations of DNV-RP-O501: the function and the test

| equation | function | test |
|---|---|---|
| 3.1 | `core.dnv.resposta.perda_massa_relativa` | `tests/unit/test_dnv_equacoes.py::test_resposta_4_1_a_4_5` |
| 3.2 | `core.dnv.resposta.taxa_perda_massa` | `tests/unit/test_dnv_equacoes.py::test_resposta_4_1_a_4_5` |
| 3.3 | `core.dnv.angulo.f_ductil` | `tests/unit/test_dnv_equacoes.py::test_f_alfa_ductil_e_fragil` |
| 3.4 | `core.dnv.angulo.f_fragil` | `tests/unit/test_dnv_equacoes.py::test_f_alfa_ductil_e_fragil` |
| 4.1 | `core.dnv.resposta.perda_massa_relativa` | `tests/unit/test_dnv_equacoes.py::test_resposta_4_1_a_4_5` |
| 4.2 | `core.dnv.resposta.taxa_perda_massa` | `tests/unit/test_dnv_equacoes.py::test_resposta_4_1_a_4_5` |
| 4.3 | `core.dnv.resposta.perda_espessura_relativa` | `tests/unit/test_dnv_equacoes.py::test_resposta_4_1_a_4_5` |
| 4.4 | `core.dnv.resposta.taxa_perda_espessura` | `tests/unit/test_dnv_equacoes.py::test_resposta_4_1_a_4_5` |
| 4.5 | `core.dnv.resposta.perda_espessura` | `tests/unit/test_dnv_equacoes.py::test_resposta_4_1_a_4_5` |
| 4.6 | `core.dnv.escoamento.superficial.velocidade_mistura` | `tests/unit/test_dnv_equacoes.py::test_mistura_e_superficiais` |
| 4.7 | `core.dnv.escoamento.superficial.v_ls_de_vazao_massica` | `tests/unit/test_dnv_equacoes.py::test_mistura_e_superficiais` |
| 4.8 | `core.dnv.escoamento.superficial.v_gs_de_vazao_massica` | `tests/unit/test_dnv_equacoes.py::test_mistura_e_superficiais` |
| 4.9 | `core.dnv.escoamento.mistura.densidade_mistura` | `tests/unit/test_dnv_equacoes.py::test_mistura_e_superficiais` |
| 4.10 | `core.dnv.escoamento.mistura.viscosidade_mistura` | `tests/unit/test_dnv_equacoes.py::test_mistura_e_superficiais` |
| 4.11 | `core.dnv.escoamento.mistura.viscosidade_cinematica` | `tests/unit/test_dnv_equacoes.py::test_mistura_e_superficiais` |
| 4.12 | `core.dnv.escoamento.black_oil.corte_agua` | `tests/unit/test_dnv_equacoes.py::test_black_oil_4_12_a_4_18` |
| 4.13 | `core.dnv.escoamento.black_oil.razao_gas_oleo` | `tests/unit/test_dnv_equacoes.py::test_black_oil_4_12_a_4_18` |
| 4.14 | `core.dnv.escoamento.black_oil.calcular` | `tests/unit/test_dnv_equacoes.py::test_black_oil_4_12_a_4_18` |
| 4.15 | `core.dnv.escoamento.black_oil.area_tubo` | `tests/unit/test_dnv_equacoes.py::test_black_oil_4_12_a_4_18` |
| 4.16 | `core.dnv.escoamento.black_oil.calcular` | `tests/unit/test_dnv_equacoes.py::test_black_oil_4_12_a_4_18` |
| 4.17 | `core.dnv.escoamento.black_oil.densidade_gas_padrao` | `tests/unit/test_dnv_equacoes.py::test_black_oil_4_12_a_4_18` |
| 4.18 | `core.dnv.escoamento.black_oil.calcular` | `tests/unit/test_dnv_equacoes.py::test_black_oil_4_12_a_4_18` |
| 4.19 | `core.dnv.areia.de_ppmw` | `tests/unit/test_dnv_equacoes.py::test_areia_unidades_4_19_4_20` |
| 4.20 | `core.dnv.areia.de_ppmv` | `tests/unit/test_dnv_equacoes.py::test_areia_unidades_4_19_4_20` |
| 4.21 | `core.dnv.componentes.tubo_reto.calcular` | `tests/unit/test_dnv_componentes.py::test_tubo_reto_4_21_4_22` |
| 4.22 | `core.dnv.componentes.tubo_reto.calcular` | `tests/unit/test_dnv_componentes.py::test_tubo_reto_4_21_4_22` |
| 4.23 | `core.dnv.componentes.solda.face` | `tests/unit/test_dnv_componentes.py::test_solda_face_4_23_a_4_26` |
| 4.24 | `core.dnv.constantes.C_UNIT` | `tests/unit/test_dnv_componentes.py::test_solda_face_4_23_a_4_26` |
| 4.25 | `core.dnv.correcao_c2.c2` | `tests/unit/test_dnv_equacoes.py::test_c2` |
| 4.26 | `core.dnv.componentes.solda.face` | `tests/unit/test_dnv_componentes.py::test_solda_face_4_23_a_4_26` |
| 4.27 | `core.dnv.componentes.solda.jusante` | `tests/unit/test_dnv_componentes.py::test_solda_jusante_4_27` |
| 4.28 | `core.dnv.componentes.curva.angulo_impacto` | `tests/unit/test_dnv_componentes.py::test_curva` |
| 4.29 | `core.dnv.componentes.curva.grupo_a` | `tests/unit/test_dnv_componentes.py::test_curva` |
| 4.30 | `core.dnv.componentes.curva.gama_critico` | `tests/unit/test_dnv_componentes.py::test_curva_gama_c_teto_e_denominador_zero` |
| 4.31 | `core.dnv.componentes.curva.funcao_g` | `tests/unit/test_dnv_componentes.py::test_curva` |
| 4.32 | `core.dnv.componentes.curva.area_impacto` | `tests/unit/test_dnv_componentes.py::test_curva` |
| 4.33 | `core.dnv.constantes.C_UNIT` | `tests/unit/test_dnv_componentes.py::test_curva` |
| 4.34 | `core.dnv.componentes.saidas.mm_por_ton` | `tests/unit/test_dnv_componentes.py::test_curva` |
| 4.35 | `core.dnv.componentes.saidas.mm_por_ano` | `tests/unit/test_dnv_componentes.py::test_curva` |
| 4.36 | `core.dnv.componentes.saidas.mm_acumulado` | `tests/unit/test_dnv_componentes.py::test_curva` |
| 4.37 | `core.dnv.componentes.te_cego.calcular` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.38 | `core.dnv.componentes.te_cego.calcular` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.39 | `core.dnv.componentes.te_cego.reynolds` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.40 | `core.dnv.componentes.te_cego.fatores_modelo` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.41 | `core.dnv.componentes.te_cego.fatores_modelo` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.42 | `core.dnv.componentes.te_cego.fatores_modelo` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.43 | `core.dnv.componentes.te_cego.fatores_modelo` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.44 | `core.dnv.componentes.te_cego.calcular` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.45 | `core.dnv.componentes.te_cego.calcular` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.46 | `core.dnv.constantes.C_UNIT` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.47 | `core.dnv.componentes.saidas.mm_por_ton` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.48 | `core.dnv.componentes.saidas.mm_por_ano` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.49 | `core.dnv.componentes.saidas.mm_acumulado` | `tests/unit/test_dnv_componentes.py::test_te_cego` |
| 4.50 | `core.dnv.componentes.reducao.calcular` | `tests/unit/test_dnv_componentes.py::test_reducao` |
| 4.51 | `core.dnv.componentes.reducao.calcular` | `tests/unit/test_dnv_componentes.py::test_reducao` |
| 4.52 | `core.dnv.componentes.reducao.calcular` | `tests/unit/test_dnv_componentes.py::test_reducao` |
| 4.53 | `core.dnv.correcao_c2.c2` | `tests/unit/test_dnv_componentes.py::test_reducao` |
| 4.54 | `core.dnv.constantes.C_UNIT` | `tests/unit/test_dnv_componentes.py::test_reducao` |
| 4.55 | `core.dnv.componentes.saidas.mm_por_ton` | `tests/unit/test_dnv_componentes.py::test_reducao` |
| 4.56 | `core.dnv.componentes.saidas.mm_por_ano` | `tests/unit/test_dnv_componentes.py::test_reducao` |
| 4.57 | `core.dnv.componentes.saidas.mm_acumulado` | `tests/unit/test_dnv_componentes.py::test_reducao` |
| 4.58 | `core.dnv.componentes.sonda.calcular` | `tests/unit/test_dnv_componentes.py::test_sonda_4_58_a_4_63` |
| 4.59 | `core.dnv.correcao_c2.c2` | `tests/unit/test_dnv_componentes.py::test_sonda_4_58_a_4_63` |
| 4.60 | `core.dnv.constantes.C_UNIT` | `tests/unit/test_dnv_componentes.py::test_sonda_4_58_a_4_63` |
| 4.61 | `core.dnv.componentes.saidas.mm_por_ton` | `tests/unit/test_dnv_componentes.py::test_sonda_4_58_a_4_63` |
| 4.62 | `core.dnv.componentes.saidas.mm_por_ano` | `tests/unit/test_dnv_componentes.py::test_sonda_4_58_a_4_63` |
| 4.63 | `core.dnv.componentes.sonda.vazao_areia_medida` | `tests/unit/test_dnv_componentes.py::test_sonda_4_58_a_4_63` |

### A.2 Tables, figures and appendices of the standard

Table A.2 — The tables, figures and appendices of DNV-RP-O501 that the program uses

| reference | where it is in the code | test |
|---|---|---|
| DNV-RP-O501, 2.6.1 | `core.dnv.gestao_areia.calcular` | `tests/unit/test_gestao_areia.py::test_a_areia_que_a_erosao_aceita` |
| DNV-RP-O501, 2.6.2 | `core.dnv.gestao_areia.calcular` | `tests/unit/test_gestao_areia.py::test_a_capacidade_em_volume` |
| Table 2-1 | `core.dnv.gestao_areia.TABELA_2_1` | `tests/unit/test_gestao_areia.py::test_a_tabela_das_classes` |
| Table 2-2 | `core.dnv.salvaguardas.conferir` | `tests/unit/test_gestao_areia.py::test_as_respostas_do_risco` |
| Table 3-2 | `core.dnv.materiais.TABELA_3_2` | `tests/unit/test_dnv_equacoes.py::test_tabelas_3_2_5_1_5_2` |
| Table 4-1 | `core.dnv.limites.TABELA_4_1` | `tests/unit/test_dnv_equacoes.py::test_tabela_4_1` |
| Table 4-2 | `core.dnv.fator_geometria.fator_geometria` | `tests/unit/test_dnv_equacoes.py::test_fator_geometria_tabela_4_2` |
| Table 4-3 | `core.dnv.constantes.BLACK_OIL_PADRAO` | `tests/unit/test_dnv_equacoes.py::test_black_oil_4_12_a_4_18` |
| Table 4-4 | `core.dnv.choke_diagnostico.CAUSAS` | `tests/unit/test_choke_diagnostico.py::test_a_matriz_e_a_da_tabela` |
| Table 4-5 | `core.dnv.componentes.choke_galeria.calcular` | `tests/unit/test_dnv_componentes.py::test_choke_galeria_tabela_4_5` |
| Table 5-1 | `core.dnv.agentes.TABELA_5` | `tests/unit/test_dnv_equacoes.py::test_tabelas_3_2_5_1_5_2` |
| Table 5-2 | `core.dnv.agentes.k_efetivo` | `tests/unit/test_dnv_equacoes.py::test_tabelas_3_2_5_1_5_2` |
| Figure 4-8 | `core.dnv.choke_abertura.calcular` | `tests/unit/test_dnv_equacoes.py::test_abertura_choke_figura_4_8` |
| DNV-RP-O501, 4.11 | `core.dnv.componentes.flexivel.calcular` | `tests/unit/test_dnv_componentes.py::test_flexivel_4_11` |
| Appendix B.10 | `core.dnv.ensaio_material.ajustar` | `tests/unit/test_dnv_equacoes.py::test_ensaio_apendice_b10` |
| Appendix E | `core.dnv.validacao.pontos` | `tests/unit/test_dnv_validacao.py::test_programa_contra_o_medido` |

### A.3 Methods that do not come from the standard

Table A.3 — The methods that do not come from the standard: the function and the test

| method | function | test |
|---|---|---|
| radius from three points (Menger) | `core.geometria.curvatura.raio_tres_pontos` | `tests/unit/test_riser.py::test_raio_de_tres_pontos_a_mao` |
| compensated sum (Neumaier) | `core.geometria.curvatura.comprimento_acumulado` | `tests/unit/test_riser.py::test_comprimento_acumulado_compensado` |
| static catenary | `core.geometria.catenaria.resolver` | `tests/unit/test_riser.py::test_catenaria_a_mao` |
| catenary along the arc | `core.geometria.catenaria.no_arco` | `tests/unit/test_riser.py::test_catenaria_a_mao` |
| deflection by atan2 | `core.geometria.rota.deflexao_graus` | `tests/unit/test_rota.py::test_deflexao_e_comprimento_a_mao` |
| isometric projection | `core.geometria.isometrico.projetar` | `tests/unit/test_rota.py::test_projecao_isometrica_com_as_constantes_literais` |
| sensitivity grid | `core.dnv.sensibilidade.grade` | `tests/unit/test_sensibilidade_vida.py::test_grade_extremos_exatos_e_passo` |
| sensitivity to the bit | `core.dnv.sensibilidade.variar` | `tests/unit/test_sensibilidade_vida.py::test_cada_ponto_e_a_conta_isolada_ao_bit` |
| life and accumulated loss | `core.dnv.vida.vida_anos` | `tests/unit/test_sensibilidade_vida.py::test_vida_a_mao` |
| F(α) curve | `core.dnv.sensibilidade.curva_f_alfa` | `tests/unit/test_sensibilidade_vida.py::test_curva_f_alfa_a_mao` |
| choke steps | `core.dnv.choke_graficos.degraus` | `tests/unit/test_choke_dominio.py::test_degraus_a_mao` |
| V_c × pressure drop | `core.dnv.choke_graficos.curva_vc` | `tests/unit/test_choke_dominio.py::test_curva_vc_a_mao` |
| drop at the boundaries | `core.dnv.choke_graficos.quedas_nas_fronteiras` | `tests/unit/test_choke_dominio.py::test_quedas_nas_fronteiras_a_mao` |
| tangent arc of the 3D bend | `core.geometria.cena3d.arco` | `tests/unit/test_geometria_3d.py::test_arco_de_90_graus_a_mao` |
| tube swept with mitre | `core.geometria.malha3d.tubo_varrido` | `tests/unit/test_geometria_3d.py::test_tubo_varrido_mitra_sem_fresta` |
| riser outer diameter | `core.geometria.cena3d.diametro_riser` | `tests/unit/test_geometria_3d.py::test_diametro_riser_a_mao` |
| stack check | `core.geometria.secao_flexivel.conferir` | `tests/unit/test_secao_flexivel.py::test_cada_regra_de_ordem_invertida` |
| decimal places of the screen | `idiomas.numeros.formatar` | `tests/unit/test_casas_decimais.py::test_formatar_a_mao` |
| closure of the sand from the probe | `core.dnv.sonda_inversa.calcular` | `tests/unit/test_sonda_inversa.py::test_o_fechamento_volta_a_perda_medida` |
| scaled flow | `core.dnv.escala_escoamento.escalar` | `tests/unit/test_sonda_inversa.py::test_escalar_so_muda_a_velocidade` |
| density of the dry sand | `core.dnv.gestao_areia.densidade_seca` | `tests/unit/test_gestao_areia.py::test_a_densidade_seca_pelo_balanco_de_volumes` |
| scatter and exponents of the test | `core.dnv.ensaio_ajuste.calcular` | `tests/unit/test_ensaio_ajuste.py::test_ajuste_refeito_a_mao` |
| order of the failure causes | `core.dnv.choke_diagnostico.calcular` | `tests/unit/test_choke_diagnostico.py::test_a_ordem_pela_quantidade_de_sintomas` |
| user-defined material | `core.dnv.material_alvo.do_caso` | `tests/unit/test_material_usuario.py::test_a_conta_refeita_a_mao_com_um_material_que_a_biblioteca_nao_tem` |
| user-defined material with the test | `core.analises.ensaio_do_material` | `tests/unit/test_material_usuario.py::test_as_analises_de_baixo_usam_o_material_do_ensaio` |
| bend against the 2007 edition | `core.dnv.executor.calcular` | `tests/unit/test_edicao_2007.py::test_na_curva_so_a_f_alfa_mudou` |
| sand that does not follow the fluid in the bend | `core.dnv.componentes.curva.avisos_da_correcao` | `tests/unit/test_parada_grao.py::test_o_aviso_onde_a_formula_desconta_uma_areia_que_bate` |
| stopping distance of the grain | `core.dnv.parada_grao.distancia` | `tests/unit/test_parada_grao.py::test_a_distancia_e_a_da_integral` |
| basis of the equations without K | `core.dnv.base_empirica.avisos` | `tests/unit/test_base_empirica.py::test_um_material_que_nao_e_aco_nao_muda_o_numero_e_o_aviso_o_diz` |
| order of the hot spots | `core.cfd.alvo.registrar` | `tests/unit/test_cfd_dominio.py::test_o_registro_da_rota_tem_todos_os_componentes_em_ordem` |
| expected place of the impact | `core.cfd.alvo.registrar` | `tests/unit/test_cfd_dominio.py::test_o_lugar_do_impacto_na_curva_e_no_te` |
| longest straight chord in the bore | `core.cfd.alvo.corda_reta` | `tests/unit/test_cfd_dominio.py::test_a_maior_corda_reta_no_furo` |
| centre line of the route | `core.cfd.tracado.da_rota` | `tests/unit/test_cfd_linha_centro.py::test_a_curva_da_rota_e_o_arco_tangente` |
| mouth of the tee | `core.cfd.tracado.boca_do_te` | `tests/unit/test_cfd_linha_centro.py::test_a_boca_do_te_em_qualquer_angulo` |
| riser on the exact catenary | `core.cfd.tracado.do_riser` | `tests/unit/test_cfd_linha_centro.py::test_o_riser_na_catenaria_exata_nos_dois_sentidos` |
| riser from points (biarcs) | `core.cfd.biarcos.pelos_pontos` | `tests/unit/test_cfd_linha_centro.py::test_a_linha_passa_pelos_pontos_sem_quebrar` |
| time for the sand to catch up with the flow | `core.cfd.comprimentos.tempo_relaxacao` | `tests/unit/test_cfd_comprimentos.py::test_o_tempo_de_relaxacao_contra_a_integracao` |
| upstream and downstream lengths | `core.cfd.comprimentos.calcular` | `tests/unit/test_cfd_comprimentos.py::test_o_gas_a_mao` |
| cut without half a component | `core.cfd.recorte.recortar` | `tests/unit/test_cfd_dominio.py::test_o_corte_nunca_passa_no_meio_de_um_componente` |
| friction factor of the smooth pipe | `core.cfd.camada_limite.fator_atrito` | `tests/unit/test_cfd_camada_limite.py::test_o_fator_de_atrito_do_tubo_liso` |
| height of the first cell from the y⁺ | `core.cfd.camada_limite.primeira_celula` | `tests/unit/test_cfd_camada_limite.py::test_a_altura_que_da_o_y_mais_pedido` |
| «O» section of the mesh | `core.cfd.secao_malha.dimensionar` | `tests/unit/test_cfd_secao.py::test_o_tamanho_nao_salta_da_parede_ao_nucleo` |
| section carried without twist | `core.cfd.varredura.orientar` | `tests/unit/test_cfd_varredura.py::test_o_triedro_e_perpendicular_e_nao_torce` |
| stations along the line | `core.cfd.estacoes.distribuir` | `tests/unit/test_cfd_estacoes.py::test_as_estacoes_contam_a_integral` |
| weld bead as an arc | `core.cfd.cordao.Cordao` | `tests/unit/test_cfd_parede.py::test_o_cordao_e_um_arco_de_circulo` |
| layers parallel to the wall | `core.cfd.parede.juntar` | `tests/unit/test_cfd_parede.py::test_a_borda_das_camadas_fica_a_mesma_distancia_da_parede` |
| mitre of the tee | `core.cfd.esquadria.do_te` | `tests/unit/test_cfd_malha.py::test_o_volume_do_te` |
| mesh of the domain | `core.cfd.projeto_malha.dimensionar` | `tests/unit/test_cfd_malha.py::test_a_malha_e_fechada_e_boa` |
| ratio between neighbouring cells | `core.cfd.projeto_malha.dimensionar` | `tests/unit/test_cfd_malha.py::test_a_razao_com_as_entradas_iniciais` |
| reference drawing of the mesh | `core.cfd.referencia.ordem_dos_pontos` | `tests/unit/test_cfd_referencia.py::test_o_desenho_montado_e_a_malha` |
| mesh check | `core.cfd.qualidade.conferir` | `tests/unit/test_cfd_arquivos.py::test_uma_malha_aprovada_por_ele_ainda_passa_pelos_limites` |
| mesh generated with the solver | `execucao.gerar_malha.gerar` | `tests/unit/test_execucao_gerar.py::test_as_malhas_com_o_solver_de_verdade` |
| fluid and turbulence model | `core.cfd.fluido.do_caso` | `tests/unit/test_cfd_escoamento.py::test_o_modelo_pelo_reynolds` |
| Mach number of the mixture | `core.cfd.fluido.mach` | `tests/unit/test_cfd_escoamento.py::test_o_mach_da_mistura` |
| starting turbulence | `core.cfd.contorno.partida` | `tests/unit/test_cfd_escoamento.py::test_a_turbulencia_de_partida` |
| boundary conditions | `core.cfd.contorno.campos` | `tests/unit/test_cfd_escoamento.py::test_os_campos_de_cada_modelo` |
| rough wall | `core.cfd.contorno.campos` | `tests/unit/test_escoamento_de_verdade.py::test_a_parede_rugosa_segue_colebrook` |
| schemes of the numerics | `core.cfd.numerica.esquemas` | `tests/unit/test_cfd_escoamento.py::test_so_o_gradiente_da_conveccao_e_limitado` |
| division among the processes | `core.cfd.decomposicao.processos` | `tests/unit/test_cfd_escoamento.py::test_cada_processo_leva_uma_fatia_do_tubo` |
| residual weighted by the velocity | `core.cfd.convergencia.pesados` | `tests/unit/test_cfd_convergencia.py::test_o_residuo_de_cada_componente_pesa_pela_velocidade_dela` |
| when the calculation has converged | `core.cfd.convergencia.quando` | `tests/unit/test_cfd_convergencia.py::test_quando_e_a_primeira_multipla_do_passo` |
| numbers and friction of the flow | `core.cfd.resultado_escoamento.medir` | `tests/unit/test_cfd_campos.py::test_os_numeros` |
| friction of the developed pipe | `core.cfd.resultado_escoamento.atrito_desenvolvido` | `tests/unit/test_cfd_campos.py::test_o_atrito_do_tubo_desenvolvido` |
| density change over the domain | `core.cfd.resultado_escoamento.medir` | `tests/unit/test_cfd_campos.py::test_a_densidade_e_o_laminar` |
| energy of the fluid against that of the inlet | `core.cfd.energia.medir` | `tests/unit/test_cfd_energia.py::test_a_maior_do_dominio_em_partes_da_maior_da_entrada` |
| energy in a fluid that compresses | `core.cfd.energia.por_quilo` | `tests/unit/test_cfd_energia.py::test_num_fluido_que_se_comprime` |
| energy at each saved instant | `core.cfd.energia.nos_quadros` | `tests/unit/test_cfd_energia.py::test_o_pior_dos_instantes_com_a_entrada_no_lugar_dela` |
| averages along the pipe | `core.cfd.resultado_escoamento.ao_longo` | `tests/unit/test_cfd_campos.py::test_ao_longo_do_tubo` |
| fingerprint of the flow | `core.cfd.escrita_escoamento.impressao` | `tests/unit/test_cfd_escoamento.py::test_a_impressao_digital_do_escoamento` |
| flow taken to another mesh | `core.cfd.partida.transportar` | `tests/unit/test_cfd_campos.py::test_levar_o_escoamento_a_malha_com_a_saida_mais_longe` |
| outlet lengthened with backflow | `execucao.simular.simular` | `tests/unit/test_execucao_simular.py::test_com_refluxo_a_saida_se_alonga` |
| best number of processes | `execucao.medir_processos.melhor` | `tests/unit/test_execucao_medir.py::test_o_melhor` |
| laminar flow against 64/Re | `execucao.simular.simular` | `tests/unit/test_escoamento_de_verdade.py::test_o_laminar_tem_o_atrito_exato` |
| the same flow in parallel | `execucao.simular.simular` | `tests/unit/test_escoamento_de_verdade.py::test_em_paralelo_da_o_mesmo` |
| where each particle starts | `core.cfd.injecao_areia.partir` | `tests/unit/test_cfd_areia.py::test_a_areia_entra_como_o_fluido` |
| Halton sequence | `core.cfd.injecao_areia.sequencia` | `tests/unit/test_cfd_areia.py::test_a_sequencia` |
| diameters of the normal distribution | `core.cfd.injecao_areia.diametros` | `tests/unit/test_cfd_areia.py::test_os_diametros_da_normal` |
| gravity in each position | `core.cfd.gravidade.vetor` | `tests/unit/test_cfd_areia.py::test_a_gravidade_em_cada_posicao` |
| drag of a sphere | `core.cfd.trajetoria.arrasto` | `tests/unit/test_cfd_trajetoria.py::test_o_arrasto_de_uma_esfera` |
| equation of motion of the grain | `core.cfd.trajetoria.Caminhada` | `tests/unit/test_cfd_trajetoria.py::test_a_equacao_do_movimento_com_o_passo_a_segunda_ordem` |
| step of the Langevin equation | `core.cfd.flutuacao.passo` | `tests/unit/test_cfd_flutuacao.py::test_o_passo_tem_a_media_e_as_covariancias_da_solucao_exata` |
| turbulent dispersion | `core.cfd.trajetoria.Caminhada` | `tests/unit/test_cfd_trajetoria.py::test_quem_segue_o_fluido_fica_espalhado_por_igual` |
| random numbers (Philox) | `core.cfd.sorteio.philox` | `tests/unit/test_cfd_sorteio.py::test_os_valores_publicados` |
| cells split into tetrahedra | `core.cfd.tetraedros.da_malha` | `tests/unit/test_cfd_tetraedros.py::test_do_outro_lado_de_cada_face_esta_o_que_tem_os_mesmos_pontos` |
| height above the smooth wall | `core.cfd.meio_do_grao.montar` | `tests/unit/test_cfd_meio_do_grao.py::test_a_distancia_ate_a_parede_e_a_da_superficie_exata` |
| wall law below the first cell | `core.cfd.meio_do_grao.lei` | `tests/unit/test_cfd_meio_do_grao.py::test_abaixo_do_centro_da_primeira_celula_vale_a_lei_logaritmica` |
| Grant and Tabakoff rebound | `core.cfd.ricochete.medias` | `tests/unit/test_cfd_ricochete.py::test_os_polinomios_de_grant_e_tabakoff` |
| Forder rebound | `core.cfd.ricochete.medias` | `tests/unit/test_cfd_ricochete.py::test_os_polinomios_de_forder` |
| random draw of the rebound | `core.cfd.ricochete.restituicoes` | `tests/unit/test_cfd_ricochete.py::test_o_que_se_sorteia_tem_a_media_e_o_desvio_do_ensaio` |
| roughness of the wall | `core.cfd.ricochete.voltar` | `tests/unit/test_cfd_ricochete.py::test_as_facetas_em_que_o_grao_bate` |
| place and angle of each impact | `core.cfd.trajetoria.Caminhada` | `tests/unit/test_cfd_trajetoria.py::test_sem_fluido_o_grao_vai_em_linha_reta_de_um_choque_ao_outro` |
| grain that slides along the wall | `core.cfd.trajetoria.Caminhada` | `tests/unit/test_cfd_trajetoria.py::test_o_desgaste_de_quem_escorrega_numa_curva_nao_depende_do_passo` |
| rebound in a flow of the solver | `execucao.simular_areia.erodir` | `tests/unit/test_areia_de_verdade.py::test_o_rebote` |
| place of the first impact | `execucao.simular_areia.erodir` | `tests/unit/test_areia_de_verdade.py::test_o_primeiro_choque_e_onde_a_reta_encontra_a_curva` |
| the same impacts in several processes | `execucao.levar_graos.levar` | `tests/unit/test_execucao_levar_graos.py::test_os_choques_nao_dependem_de_quantos_processos_sao` |
| volume removed by one impact | `core.cfd.erosao_impacto.calcular` | `tests/unit/test_cfd_choques.py::test_um_choque_a_mao` |
| material response in the CFD | `core.cfd.erosao_impacto.resposta` | `tests/unit/test_cfd_choques.py::test_a_resposta_e_a_da_analise_de_baixo` |
| wall area inside the disc | `core.cfd.disco_erosao.areas` | `tests/unit/test_cfd_mapa_erosao.py::test_a_area_num_tubo` |
| average erosion over the disc | `core.cfd.disco_erosao.medir` | `tests/unit/test_cfd_mapa_erosao.py::test_a_erosao_num_disco_nao_depende_das_faces` |
| statistical error of the erosion | `core.cfd.disco_erosao.desvio` | `tests/unit/test_cfd_mapa_erosao.py::test_o_erro_estatistico_e_o_de_repetir_a_conta` |
| points of highest erosion | `core.cfd.pontos_erosao.achar` | `tests/unit/test_cfd_mapa_erosao.py::test_os_pontos_quentes_sao_os_maiores_em_volta` |
| study of the number of particles | `core.cfd.estudo_particulas.assentou` | `tests/unit/test_cfd_mapa_erosao.py::test_quando_o_pico_assentou` |
| rounds of particles | `execucao.simular_areia.erodir` | `tests/unit/test_execucao_areia.py::test_as_rodadas_continuam_a_sequencia` |
| coarser meshes of the study | `core.cfd.estudo_malha.entradas` | `tests/unit/test_cfd_estudo_malha.py::test_as_malhas_mais_grossas` |
| order and uncertainty of the mesh (Roache) | `core.cfd.estudo_malha.roache` | `tests/unit/test_cfd_estudo_malha.py::test_o_exemplo_publicado` |
| automatic mesh study | `execucao.estudar_malha.estudar` | `tests/unit/test_execucao_areia.py::test_as_tres_malhas` |
| fingerprint of the impacts | `core.cfd.lancamento.impressao` | `tests/unit/test_cfd_areia.py::test_a_impressao_diz_o_que_muda_os_choques` |
| thinned trajectories (Douglas-Peucker) | `core.cfd.trajetorias.enxugar` | `tests/unit/test_cfd_estudo_malha.py::test_enxugar_uma_linha` |
| erosion along the pipe | `core.cfd.resultado_areia.ao_longo` | `tests/unit/test_cfd_desenho_erosao.py::test_a_erosao_ao_longo_do_tubo` |
| time step and second-order scheme | `core.cfd.numerica_no_tempo.controle` | `tests/unit/test_cfd_escoamento_no_tempo.py::test_a_corrida_grava_os_quadros_e_guarda_os_ultimos` |
| passage through the cut geometry | `core.cfd.passagem.em_du` | `tests/unit/test_cfd_escoamento_no_tempo.py::test_a_passagem_e_o_volume_pela_vazao` |
| start that does not count (White) | `core.cfd.media_no_tempo.corte` | `tests/unit/test_cfd_media_no_tempo.py::test_o_corte_e_o_da_definicao` |
| error of the average of a signal (Geyer) | `core.cfd.media_no_tempo.memoria` | `tests/unit/test_cfd_media_no_tempo.py::test_a_memoria_e_a_da_teoria` |
| when the averages in time settle | `core.cfd.assentou_no_tempo.avaliar` | `tests/unit/test_cfd_escoamento_no_tempo.py::test_acaba_quando_as_duas_medias_se_sabem_e_a_janela_coube_depois_do_comeco` |
| averages, oscillation and deviation of the window | `execucao.simular_tempo.medir` | `tests/unit/test_execucao_simular_tempo.py::test_os_numeros_pesam_cada_passo_pela_duracao_dele` |
| start-up of a laminar pipe | `execucao.simular_tempo.simular` | `tests/unit/test_tempo_de_verdade.py::test_a_partida_de_um_tubo_laminar_segue_a_solucao_exata` |
| grains in a flow that changes | `core.cfd.trajetoria_no_tempo.CaminhadaNoTempo` | `tests/unit/test_cfd_trajetoria_no_tempo.py::test_num_fluido_que_acelera` |
| starting instants of the grains (Weyl) | `core.cfd.trajetoria_no_tempo.partidas` | `tests/unit/test_cfd_trajetoria_no_tempo.py::test_os_instantes_de_partida_cobrem_a_janela` |
| error of the peak from the window | `core.cfd.erro_da_janela.medir` | `tests/unit/test_execucao_areia_no_tempo.py::test_o_erro_da_janela_e_o_dos_dez_pedacos` |
| density, energy and sound of the mixture | `core.cfd.mistura_compressivel.Mistura.som` | `tests/unit/test_cfd_mistura_compressivel.py::test_a_energia_e_o_som_saem_da_equacao_de_estado` |
| the mixture in the equation of Peng and Robinson | `core.cfd.numerica_compressivel.propriedades` | `tests/unit/test_cfd_compressivel.py::test_a_equacao_do_solver_da_a_densidade_da_mistura` |
| molar mass of the gas over the compressibility factor | `core.cfd.fluido.do_caso` | `tests/unit/test_cfd_mistura_compressivel.py::test_a_pressao_e_a_densidade_do_gas_tem_de_ser_do_mesmo_gas` |
| flow that fits in the narrowest place | `core.cfd.mistura_compressivel.Mistura.vazao_maxima` | `tests/unit/test_cfd_mistura_compressivel.py::test_a_garganta_e_a_do_gas_ideal` |
| one-dimensional flow with friction (Fanno) | `core.cfd.em_uma_dimensao.seguir` | `tests/unit/test_cfd_mistura_compressivel.py::test_um_tubo_com_atrito_e_o_de_fanno` |
| margin up to the speed of sound | `core.cfd.partida_compressivel.avisos` | `tests/unit/test_cfd_mistura_compressivel.py::test_o_aviso_de_que_falta_pouco_para_o_som` |
| weight of the column of fluid | `core.cfd.partida_compressivel.pelo_peso` | `tests/unit/test_cfd_mistura_compressivel.py::test_o_aviso_do_peso_do_fluido` |
| outlet that lets the sound leave | `core.cfd.numerica_compressivel_no_tempo.saida` | `tests/unit/test_compressivel_de_verdade.py::test_o_som_sai_do_corte` |
| balance of a pipe with a gas that expands | `execucao.simular.simular` | `tests/unit/test_compressivel_de_verdade.py::test_o_balanco_de_um_tubo_perto_da_velocidade_do_som` |
| density that the grain feels | `execucao.simular_areia.erodir` | `tests/unit/test_execucao_compressivel.py::test_a_areia_sente_a_densidade_do_lugar` |
| rod of a probe: distance and normal | `core.cfd.haste.Haste.distancia` | `tests/unit/test_cfd_haste.py::test_a_distancia_e_a_normal` |
| mesh around the rod | `core.cfd.sonda.desenho.Desenho` | `tests/unit/test_cfd_sonda.py::test_a_qualidade` |
| fine cells next to the tip of the rod | `core.cfd.sonda.desenho.Desenho` | `tests/unit/test_cfd_sonda.py::test_uma_haste_grossa_com_celulas_finas` |
| grain that touches the rod | `core.cfd.sonda.paredes.exatas` | `tests/unit/test_cfd_grao_na_sonda.py::test_sem_fluido_a_esfera_encosta_na_haste_exata` |
| loss at the tip of a probe and capture | `core.cfd.erosao_na_ponta.medir` | `tests/unit/test_cfd_grao_na_sonda.py::test_a_media_na_ponta_a_mao` |
| open area of the windows of a choke | `core.cfd.guarnicao.Medidas.area_aberta` | `tests/unit/test_cfd_choke.py::test_a_abertura_da_maior_para_a_menor` |
| volume of the body of a choke | `core.cfd.guarnicao.Medidas.volume` | `tests/unit/test_cfd_choke.py::test_o_volume_contra_uma_soma_fina` |
| mesh of a choke | `core.cfd.choke.corpo.montar` | `tests/unit/test_cfd_choke.py::test_a_qualidade` |
| parts of a choke that do not fit | `core.cfd.guarnicao.conferir` | `tests/unit/test_cfd_choke.py::test_as_pecas_que_nao_cabem` |
| jet of the windows (Kirchhoff) and the bore after it | `core.cfd.em_uma_dimensao.seguir` | `tests/unit/test_cfd_choke_compressivel.py::test_depois_do_jato_as_tres_leis` |
| erosion in each part of a choke | `core.cfd.erosao_por_parte.medir` | `tests/unit/test_cfd_grao_no_choke.py::test_a_erosao_de_cada_parte_a_mao` |
| tetrahedra of a skewed cell (Agmon) | `core.cfd.livre.tetraedros.cortar` | `tests/unit/test_cfd_livre.py::test_os_tetraedros_enchem_as_celulas` |
| pressure cut by the solver | `core.cfd.numerica_compressivel.cortada` | `tests/unit/test_execucao_compressivel.py::test_a_pressao_que_o_solver_cortou_diz_se` |
| 3D view of a component | `core.geometria.componente_3d.cena_componente` | `tests/unit/test_componente_3d.py::test_a_casca_so_abre_na_entrada_e_na_saida` |
| the point of the model on the screen and the line of sight | `core.geometria.camera3d.projetados` | `tests/unit/test_camera3d.py::test_a_projecao_e_o_raio_dizem_o_mesmo_ponto` |
| rotation of the camera about a point | `core.geometria.camera3d.girada` | `tests/unit/test_camera3d.py::test_o_que_cada_gesto_deixa_no_lugar` |
| point under the cursor (Möller and Trumbore) | `core.geometria.camera3d.primeiro_toque` | `tests/unit/test_camera3d.py::test_o_primeiro_toque_e_o_da_face_que_se_ve` |
| smooth values at the corners of the cells | `core.geometria.suave.nos_valores` | `tests/unit/test_suave.py::test_um_campo_que_varia_a_direito_sai_exato` |
| smooth colours from one cell to the next | `core.geometria.suave.triangulos` | `tests/unit/test_suave.py::test_as_cores_nao_saem_em_dentes` |
| smooth colours where the plane cuts the cells | `core.cfd.no_corte.montar` | `tests/unit/test_cfd_no_corte.py::test_contra_as_celulas_da_malha` |
| place of a value in the colour range | `core.geometria.faixa.Faixa` | `tests/unit/test_suave.py::test_a_faixa_linear_e_a_logaritmica` |
| reading of a user equation | `core.equacoes.sintaxe.ler` | `tests/unit/test_equacoes.py::test_a_ordem_das_contas_e_a_de_sempre` |
| dimension and places of an equation | `core.equacoes.tipos.conferir` | `tests/unit/test_equacoes.py::test_a_dimensao_e_onde_tem_valor` |
| value of an equation at each point | `core.equacoes.avaliar.avaliar` | `tests/unit/test_equacoes.py::test_o_valor_em_cada_ponto` |
| gradient in a cell by least squares | `core.cfd.variaveis.malha_lida.MalhaLida.gradiente` | `tests/unit/test_equacoes_cfd.py::test_o_gradiente_de_um_campo_que_varia_a_direito_sai_exato` |
| gradient on a wall face | `core.cfd.variaveis.malha_lida.MalhaLida.gradiente` | `tests/unit/test_equacoes_cfd.py::test_o_gradiente_na_parede_leva_a_parte_que_a_atravessa` |
| average and integral over a region | `core.cfd.variaveis.no_permanente.NoPermanente` | `tests/unit/test_equacoes_cfd.py::test_as_regioes_contra_as_somas_face_a_face` |
| average and deviation in time, one frame at a time (Welford) | `core.equacoes.avaliar.Seguidos` | `tests/unit/test_equacoes.py::test_instante_a_instante_e_o_mesmo_que_todos_juntos` |
| movement of the wall points (Jiao) | `core.cfd.deformacao.recuar` | `tests/unit/test_cfd_parede_gasta.py::test_um_recuo_igual_anda_igual_em_toda_a_parede` |
| bottom of a cavity (van Cittert) | `core.cfd.deformacao.recuar` | `tests/unit/test_cfd_parede_gasta.py::test_as_passadas_aproximam_o_fundo_sem_ondas` |
| springs of the inner points of the mesh | `core.cfd.molas.equilibrar` | `tests/unit/test_cfd_parede_gasta.py::test_as_molas_de_uma_fila_andam_na_conta_exata` |
| fluid that the grain meets in the worn mesh | `core.cfd.meio_gasto.medir` | `tests/unit/test_cfd_parede_gasta.py::test_o_grao_anda_na_malha_gasta` |
| depth to the design wall | `core.cfd.profundidade.medir` | `tests/unit/test_cfd_parede_gasta.py::test_a_profundidade_e_a_distancia_a_parede_de_projeto` |
| metal between the two sides of a part | `core.cfd.solido.procurar` | `tests/unit/test_cfd_parede_gasta.py::test_o_metal_de_uma_haste_e_o_diametro_dela` |
| size of the recession stages | `core.cfd.recuo.duracao` | `tests/unit/test_cfd_recuo.py::test_as_etapas_pelo_passo_nao_passam_dele` |
| time at which the wall is perforated | `core.cfd.recuo.avancar` | `tests/unit/test_cfd_recuo.py::test_a_parede_fura_quando_a_espessura_acaba` |
| error of the recession stages | `core.cfd.recuo.erro_das_etapas` | `tests/unit/test_cfd_recuo.py::test_o_erro_das_etapas_e_o_da_regra_do_trapezio` |
| stages of the receding wall | `execucao.recuar.recuar` | `tests/unit/test_execucao_recuar.py::test_cada_etapa_tem_a_malha_da_parede_gasta` |
| angle and spacing of wound pieces (29.1) | `core.geometria.camadas.helice.vao` | `tests/unit/test_camadas_do_flexivel.py::test_a_helice_no_cilindro_desenrolado` |
| dimensions of a layer of the flexible pipe | `core.geometria.camadas.medidas.medir` | `tests/unit/test_camadas_do_flexivel.py::test_as_fitas_de_cada_ply` |
| angle of the fibres with the axis of the pipe | `core.geometria.camadas.medidas.fibras` | `tests/unit/test_camadas_do_flexivel.py::test_as_fibras_com_o_eixo_do_duto` |
| profile of the carcass strip (29.2) | `core.geometria.camadas.tira.perfil` | `tests/unit/test_camadas_do_flexivel.py::test_a_linha_molhada_da_carcaca` |
| width of the strip after folding | `core.geometria.camadas.tira.largura_desenvolvida` | `tests/unit/test_camadas_do_flexivel.py::test_a_tira_dobra_a_largura_dada_e_nao_entra_na_vizinha` |
| a wound piece in the two sections | `core.geometria.camadas.secoes.no_corte_transversal` | `tests/unit/test_camadas_desenhos.py::test_os_dois_cortes_mostram_a_mesma_peca` |
| strips along the centreline (30.1) | `core.cfd.carcaca.lugar.Tiras.pontos` | `tests/unit/test_cfd_carcaca.py::test_os_pontos_da_parede_estao_na_helice_exata` |
| gap all around | `core.cfd.carcaca.lugar.Lugar.folgas` | `tests/unit/test_cfd_carcaca.py::test_a_folga_abre_no_extradorso_e_fecha_no_intradorso` |
| pitch that changes along the pipe (30.2) | `core.cfd.carcaca.passo.Passo.s` | `tests/unit/test_cfd_carcaca.py::test_o_passo_que_muda` |
| mouth of the groove between two strips | `core.cfd.carcaca.vao.tocar` | `tests/unit/test_cfd_carcaca.py::test_a_boca_e_o_canto_do_bico` |
| cells of one pitch of the carcass | `core.cfd.carcaca.molde.desenhar` | `tests/unit/test_cfd_carcaca.py::test_o_molde_enche_o_vao` |
| helical mesh of the carcass | `core.cfd.carcaca.projeto.projetar` | `tests/unit/test_cfd_carcaca.py::test_a_malha_fecha_e_tem_qualidade` |
| exact wall and metal of the strip in the section | `core.cfd.carcaca.tiras_no_plano.na_secao` | `tests/unit/test_cfd_tiras_no_plano.py::test_a_secao_na_tira_exata` |
| metal of the strips in the cut along the axis | `core.cfd.carcaca.tiras_no_plano.no_corte` | `tests/unit/test_cfd_tiras_no_plano.py::test_o_corte_na_tira_exata` |
| friction from the pressure drop (30.3) | `core.cfd.resultado_escoamento.medir` | `tests/unit/test_cfd_carcaca_desenhos.py::test_a_perda_de_um_gas_que_se_expande` |
| exact distance and normal of the strip (30.5) | `core.cfd.carcaca.paredes.exatas` | `tests/unit/test_cfd_grao_na_carcaca.py::test_a_altura_e_a_normal_sao_as_da_superficie_exata` |
| parts of the strip | `core.cfd.carcaca.linha.Molhada.parte` | `tests/unit/test_cfd_carcaca.py::test_a_parte_de_cada_ponto` |
| erosion disc on the strip | `core.cfd.carcaca.malha_carcaca.MalhaComCarcaca.disco_da_tira` | `tests/unit/test_cfd_carcaca_desenhos.py::test_o_disco_da_erosao_na_tira` |
| highest erosion over a disc of the size of the pipe | `core.cfd.carcaca.disco_do_duto.medir` | `tests/unit/test_cfd_carcaca_desenhos.py::test_a_maior_erosao_num_disco_do_tamanho_do_duto` |
| geometry factor of the CFD | `core.cfd.carcaca.fator.do_cfd` | `tests/unit/test_janela_cfd_carcaca.py::test_da_malha_a_erosao_na_tira` |

## Bibliography

[1] Menger, K. (1930). Untersuchungen über allgemeine Metrik. *Mathematische Annalen*, 103, 466–501.

[2] Neumaier, A. (1974). Rundungsfehleranalyse einiger Verfahren zur Summation endlicher Summen. *Zeitschrift für
Angewandte Mathematik und Mechanik*, 54(1), 39–51.

[3] DNV RP O501, *Erosive wear in piping systems*. Det Norske Veritas, revision 4.2, November 2007. (The edition before
the one in Clause 2; licensed document; not distributed here.)

[4] Schiller, L.; Naumann, A. (1933). Über die grundlegenden Berechnungen bei der Schwerkraftaufbereitung. *Zeitschrift
des Vereines Deutscher Ingenieure*, 77, 318–320.

[5] Bhatti, M. S.; Shah, R. K. (1987). Turbulent and transition flow convective heat transfer in ducts. In: Kakaç, S.;
Shah, R. K.; Aung, W. (ed.), *Handbook of Single-Phase Convective Heat Transfer*, chapter 4. Wiley.

[6] Bilde, K. G.; Sørensen, K.; Hærvig, J. (2023). Decay of secondary motion downstream bends in turbulent pipe flows.
*Physics of Fluids*, 35(1), 015102.

[7] McKeon, B. J.; Zagarola, M. V.; Smits, A. J. (2005). A new friction factor relationship for fully developed pipe flow.
*Journal of Fluid Mechanics*, 538, 429–443.

[8] Blasius, H. (1913). Das Aehnlichkeitsgesetz bei Reibungsvorgängen in Flüssigkeiten. *Mitteilungen über Forschungsarbeiten auf
dem Gebiete des Ingenieurwesens*, 131. Springer.

[9] Pope, S. B. (2000). *Turbulent Flows*. Cambridge University Press.

[10] Menter, F. R. (1994). Two-equation eddy-viscosity turbulence models for engineering applications. *AIAA Journal*, 32(8),
1598–1605.

[11] Menter, F. R.; Kuntz, M.; Langtry, R. (2003). Ten years of industrial experience with the SST turbulence model. In: Hanjalić,
K.; Nagano, Y.; Tummers, M. (ed.), *Turbulence, Heat and Mass Transfer 4*, 625–632. Begell House.

[12] Wood, A. B. (1930). *A Textbook of Sound*. G. Bell and Sons.

[13] Warming, R. F.; Beam, R. M. (1976). Upwind second-order difference schemes and applications in aerodynamic flows. *AIAA
Journal*, 14(9), 1241–1249.

[14] Barth, T. J.; Jespersen, D. C. (1989). The design and application of upwind schemes on unstructured meshes. AIAA Paper 89-0366.

[15] Van Doormaal, J. P.; Raithby, G. D. (1984). Enhancements of the SIMPLE method for predicting incompressible fluid flows.
*Numerical Heat Transfer*, 7(2), 147–163.

[16] Colebrook, C. F. (1939). Turbulent flow in pipes, with particular reference to the transition region between the smooth and rough
pipe laws. *Journal of the Institution of Civil Engineers*, 11(4), 133–156.

[17] Halton, J. H. (1960). On the efficiency of certain quasi-random sequences of points in evaluating multi-dimensional integrals.
*Numerische Mathematik*, 2, 84–90.

[18] Maxey, M. R.; Riley, J. J. (1983). Equation of motion for a small rigid sphere in a nonuniform flow. *Physics of Fluids*, 26(4),
883–889.

[19] Putnam, A. (1961). Integratable form of droplet drag coefficient. *ARS Journal*, 31(10), 1467–1468.

[20] Amsden, A. A.; O'Rourke, P. J.; Butler, T. D. (1989). *KIVA-II: A computer program for chemically reactive flows with sprays*.
Report LA-11560-MS, Los Alamos National Laboratory.

[21] Gosman, A. D.; Ioannides, E. (1983). Aspects of computer simulation of liquid-fueled combustors. *Journal of Energy*, 7(6), 482–490.

[22] Zhang, Y.; McLaury, B. S.; Shirazi, S. A. (2009). Improvements of particle near-wall velocity and erosion predictions using a
commercial CFD code. *Journal of Fluids Engineering*, 131(3), 031303.

[23] Roache, P. J. (1994). Perspective: a method for uniform reporting of grid refinement studies. *Journal of Fluids Engineering*, 116(3),
405–413.

[24] Celik, I. B.; Ghia, U.; Roache, P. J.; Freitas, C. J.; Coleman, H.; Raad, P. E. (2008). Procedure for estimation and reporting of
uncertainty due to discretization in CFD applications. *Journal of Fluids Engineering*, 130(7), 078001.

[25] Douglas, D. H.; Peucker, T. K. (1973). Algorithms for the reduction of the number of points required to represent a digitized line or its
caricature. *Cartographica*, 10(2), 112–122.

[26] Grant, G.; Tabakoff, W. (1975). Erosion prediction in turbomachinery resulting from environmental solid particles. *Journal of Aircraft*,
12(5), 471–478.

[27] Solnordal, C. B.; Wong, C. Y.; Boulanger, J. (2015). An experimental and numerical analysis of erosion caused by sand pneumatically
conveyed through a standard pipe elbow. *Wear*, 336–337, 43–57.

[28] Sommerfeld, M.; Huber, N. (1999). Experimental analysis and modelling of particle-wall collisions. *International Journal of Multiphase
Flow*, 25(6–7), 1457–1489.

[29] Duarte, C. A. R. (2015). *Numerical investigation of the erosion reduction in elbows promoted by a vortex chamber*. Master's
dissertation, Universidade Federal de Uberlândia.

[30] Vieira, R. E.; Mansouri, A.; McLaury, B. S.; Shirazi, S. A. (2016). Experimental and computational study of erosion in elbows due to
sand particles in air flow. *Powder Technology*, 288, 339–353.

[31] Laín, S.; Sommerfeld, M.; Quintero, B. (2009). Numerical simulation of secondary flow in pneumatic conveying of solid particles in a
horizontal circular pipe. *Brazilian Journal of Chemical Engineering*, 26(3), 583–594.

[32] Tabakoff, W.; Hamed, A. (1977). *Aerodynamic effects on erosion in turbomachinery*. Report ARO 13653.1-E (AD-A046 639), University of Cincinnati.

[33] Forder, A.; Thew, M.; Harrison, D. (1998). A numerical investigation of solid particle erosion experienced within oilfield control
valves. *Wear*, 216(2), 184–193.

[34] Salmon, J. K.; Moraes, M. A.; Dror, R. O.; Shaw, D. E. (2011). Parallel random numbers: as easy as 1, 2, 3. In: *Proceedings of 2011
International Conference for High Performance Computing, Networking, Storage and Analysis (SC '11)*, article 16. ACM.

[35] Macpherson, G. B.; Nordin, N.; Weller, H. G. (2009). Particle tracking in unstructured, arbitrary polyhedral meshes for use in CFD and
molecular dynamics. *Communications in Numerical Methods in Engineering*, 25(3), 263–273.

[36] Pirozzoli, S. (2023). Prandtl number effects on passive scalars in turbulent pipe flow. *Journal of Fluid Mechanics*, 965, A7.

[37] Joseph, G. G.; Zenit, R.; Hunt, M. L.; Rosenwinkel, A. M. (2001). Particle–wall collisions in a viscous fluid. *Journal of Fluid
Mechanics*, 433, 329–346.

[38] Bocksell, T. L.; Loth, E. (2006). Stochastic modeling of particle diffusion in a turbulent boundary layer. *International Journal of
Multiphase Flow*, 32(10–11), 1234–1253.

[39] Dehbi, A. (2008). Turbulent particle dispersion in arbitrary wall-bounded geometries: a coupled CFD-Langevin-equation based approach.
*International Journal of Multiphase Flow*, 34(9), 819–828.

[40] Minier, J.-P.; Peirano, E. (2001). The pdf approach to turbulent polydispersed two-phase flows. *Physics Reports*, 352(1–3), 1–214.

[41] Thomson, D. J. (1987). Criteria for the selection of stochastic models of particle trajectories in turbulent flows. *Journal of Fluid
Mechanics*, 180, 529–556.

[42] Mofakham, A. A.; Ahmadi, G. (2020). On random walk models for simulation of particle-laden turbulent flows. *International Journal of
Multiphase Flow*, 122, 103157.

[43] Gillespie, D. T. (1996). Exact numerical simulation of the Ornstein-Uhlenbeck process and its integral. *Physical Review E*, 54(2),
2084–2091.

[44] Wilson, J. D.; Flesch, T. K. (1993). Flow boundaries in random-flight dispersion models: enforcing the well-mixed condition. *Journal of
Applied Meteorology*, 32(11), 1695–1707.

[45] Issa, R. I. (1986). Solution of the implicitly discretised fluid flow equations by operator-splitting. *Journal of Computational Physics*,
62(1), 40–65.

[46] White, K. P. (1997). An effective truncation heuristic for bias reduction in simulation output. *Simulation*, 69(6), 323–334.

[47] Geyer, C. J. (1992). Practical Markov chain Monte Carlo. *Statistical Science*, 7(4), 473–483.

[48] Weyl, H. (1916). Über die Gleichverteilung von Zahlen mod. Eins. *Mathematische Annalen*, 77(3), 313–352.

[49] Peng, D.-Y.; Robinson, D. B. (1976). A new two-constant equation of state. *Industrial & Engineering Chemistry Fundamentals*, 15(1), 59–64.

[50] Shapiro, A. H. (1953). *The Dynamics and Thermodynamics of Compressible Fluid Flow*, vol. 1. New York: Ronald Press.

[51] Patankar, S. V.; Spalding, D. B. (1972). A calculation procedure for heat, mass and momentum transfer in three-dimensional parabolic flows.
*International Journal of Heat and Mass Transfer*, 15(10), 1787–1806.

[52] Poinsot, T. J.; Lele, S. K. (1992). Boundary conditions for direct simulations of compressible viscous flows. *Journal of Computational
Physics*, 101(1), 104–129.

[53] Stohl, A.; Thomson, D. J. (1999). A density correction for Lagrangian particle dispersion models. *Boundary-Layer Meteorology*, 90(1), 155–167.

[54] Mitchell, S. A.; Tautges, T. J. (1995). Pillowing doublets: refining a mesh to ensure that faces share at most one edge. In: *Proceedings of the 4th International
Meshing Roundtable*, 231–240. Sandia National Laboratories.

[55] Kirchhoff, G. (1869). Zur Theorie freier Flüssigkeitsstrahlen. *Journal für die reine und angewandte Mathematik*, 70, 289–298.

[56] Agmon, S. (1954). The relaxation method for linear inequalities. *Canadian Journal of Mathematics*, 6, 382–392.

[57] Möller, T.; Trumbore, B. (1997). Fast, minimum storage ray-triangle intersection. *Journal of Graphics Tools*, 2(1), 21–28.

[58] Welford, B. P. (1962). Note on a method for calculating corrected sums of squares and products. *Technometrics*, 4(3), 419–420.

[59] Nguyen, V. B.; Nguyen, Q. B.; Liu, Z. G.; Wan, S.; Lim, C. Y. H.; Zhang, Y. W. (2014). A combined numerical–experimental study on the effect of surface evolution on
the water–sand multiphase flow characteristics and the material erosion behavior. *Wear*, 319(1–2), 96–109.

[60] Agrawal, M.; Khanna, S.; Kopliku, A.; Lockett, T. (2019). Prediction of sand erosion in CFD with dynamically deforming pipe geometry and implementing proper treatment of
turbulence dispersion in particle tracking. *Wear*, 426–427, 596–604.

[61] Duarte, C. A. R.; de Souza, F. J. (2021). Dynamic mesh approaches for eroded shape predictions. *Wear*, 484–485, 203438.

[62] Jiao, X. (2007). Face offsetting: a unified approach for explicit moving interfaces. *Journal of Computational Physics*, 220(2), 612–625.

[63] van Cittert, P. H. (1931). Zum Einfluß der Spaltbreite auf die Intensitätsverteilung in Spektrallinien. II. *Zeitschrift für Physik*, 69(5–6), 298–308.

[64] Batina, J. T. (1990). Unsteady Euler airfoil solutions using unstructured dynamic meshes. *AIAA Journal*, 28(8), 1381–1388.

[65] Ericson, C. (2005). *Real-Time Collision Detection*. San Francisco: Morgan Kaufmann. (Section 5.1.5.)

[66] Jung, P. J. L.; Secher, P. (2012). *Flexible pipe for transporting hydrocarbons, which includes a tubular pipe carcass made of interlocked metal strip*. Patent US 8,100,150 B2,
24 January 2012.

[67] Gomes, C. A. P. M. (2017). *Finite element analysis of flexible pipes: bending combined with tensile load*. Master's dissertation, Universidade Federal do Rio de Janeiro.

[68] Belfroid, S. P. C.; Shatto, D. P.; Peters, R. M. C. A. M. (2007). Flow induced pulsations caused by corrugated tubes. *ASME Pressure Vessels and Piping Conference*, San Antonio,
PVP2007-26503.

[69] Wong, C. Y.; Solnordal, C. B.; Morand, H. (2015). Flexible pipe erosion modelling. *11th International Conference on CFD in the Minerals and Process Industries*, CSIRO, Melbourne,
7–9 December 2015.
