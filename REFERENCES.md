# References and acknowledgements

Erosion Rate puts together work published by many people. This page lists every article, book, report, thesis and patent that the program uses, with what
it is used for. The numbers are the ones of the bibliography of the [technical manual](docs/manual/en/MANUAL_TECNICO_2.md#bibliography), where each one is
cited next to the equation or the choice that comes from it.

None of these authors, publishers or institutions took part in this program or endorses it, and any mistake in the use of their work is ours. No article,
standard or figure of theirs is distributed here: only the reference.

*Resumo em português: todos os artigos e livros usados, com o DOI e para que serve cada um, e os agradecimentos. A numeração é a do manual técnico. Nenhum
destes autores participou do programa nem o endossa.*

## The recommended practices

Both are licensed documents. They are not distributed here: obtain them from their publishers.

- **DNV-RP-O501**, *Managing sand production and erosion*. DNV, August 2015 edition, amended September 2021. All the equations of the components, the impact
  equations, the materials and the validation cases of Appendix E. The edition of November 2007 [3] was read only to explain the deviations in those cases.
- **API RP 17B**, *Recommended Practice for Flexible Pipe*. American Petroleum Institute, 5th edition, May 2014. The names and the order of the layers of a flexible pipe.

## Measurements that the program is compared with

The CFD is compared with 14 published tests. Four are from Appendix E of the recommended practice; the other ten come from these two articles.

- [27] Solnordal, C. B.; Wong, C. Y.; Boulanger, J. (2015). An experimental and numerical analysis of erosion caused by sand pneumatically conveyed through a standard
  pipe elbow. *Wear*, 336–337, 43–57. [doi:10.1016/j.wear.2015.04.017](https://doi.org/10.1016/j.wear.2015.04.017)
  — The erosion of an aluminium elbow, one of the 14 tests.
- [30] Vieira, R. E.; Mansouri, A.; McLaury, B. S.; Shirazi, S. A. (2016). Experimental and computational study of erosion in elbows due to sand particles in air flow.
  *Powder Technology*, 288, 339–353. [doi:10.1016/j.powtec.2015.11.028](https://doi.org/10.1016/j.powtec.2015.11.028)
  — The erosion of steel elbows, nine of the 14 tests, among them the ones by Kesana that the article brings together; and the warning for a bend with light, slow gas.

## The sand: impact, rebound and movement

- [26] Grant, G.; Tabakoff, W. (1975). Erosion prediction in turbomachinery resulting from environmental solid particles. *Journal of Aircraft*, 12(5), 471–478.
  [doi:10.2514/3.59826](https://doi.org/10.2514/3.59826) — The measured rebound with which the program starts.
- [32] Tabakoff, W.; Hamed, A. (1977). *Aerodynamic effects on erosion in turbomachinery*. Report ARO 13653.1-E (AD-A046 639), University of Cincinnati.
  — The mean and the scatter of that rebound.
- [33] Forder, A.; Thew, M.; Harrison, D. (1998). A numerical investigation of solid particle erosion experienced within oilfield control valves. *Wear*, 216(2), 184–193.
  [doi:10.1016/S0043-1648(97)00217-2](https://doi.org/10.1016/S0043-1648%2897%2900217-2) — The second rebound model.
- [28] Sommerfeld, M.; Huber, N. (1999). Experimental analysis and modelling of particle-wall collisions. *International Journal of Multiphase Flow*, 25(6–7), 1457–1489.
  [doi:10.1016/S0301-9322(99)00047-6](https://doi.org/10.1016/S0301-9322%2899%2900047-6) — The roughness of the wall.
- [31] Laín, S.; Sommerfeld, M.; Quintero, B. (2009). Numerical simulation of secondary flow in pneumatic conveying of solid particles in a horizontal circular pipe.
  *Brazilian Journal of Chemical Engineering*, 26(3), 583–594. [doi:10.1590/S0104-66322009000300014](https://doi.org/10.1590/S0104-66322009000300014)
  — What the rebound and the roughness do to the sand on the bottom of a horizontal pipe.
- [37] Joseph, G. G.; Zenit, R.; Hunt, M. L.; Rosenwinkel, A. M. (2001). Particle–wall collisions in a viscous fluid. *Journal of Fluid Mechanics*, 433, 329–346.
  [doi:10.1017/S0022112001003470](https://doi.org/10.1017/S0022112001003470) — When the liquid cushions the impact, a limit of the calculation.
- [29] Duarte, C. A. R. (2015). *Numerical investigation of the erosion reduction in elbows promoted by a vortex chamber*. Master's dissertation, Universidade Federal
  de Uberlândia. [doi:10.14393/ufu.di.2015.216](https://doi.org/10.14393/ufu.di.2015.216) — From how much sand on the collisions between grains count.
- [22] Zhang, Y.; McLaury, B. S.; Shirazi, S. A. (2009). Improvements of particle near-wall velocity and erosion predictions using a commercial CFD code. *Journal of
  Fluids Engineering*, 131(3), 031303. [doi:10.1115/1.3077139](https://doi.org/10.1115/1.3077139) — The velocity of the fluid next to the wall.
- [18] Maxey, M. R.; Riley, J. J. (1983). Equation of motion for a small rigid sphere in a nonuniform flow. *Physics of Fluids*, 26(4), 883–889.
  [doi:10.1063/1.864230](https://doi.org/10.1063/1.864230) — The equation of motion of a grain.
- [4] Schiller, L.; Naumann, A. (1933). Über die grundlegenden Berechnungen bei der Schwerkraftaufbereitung. *Zeitschrift des Vereines Deutscher Ingenieure*, 77, 318–320.
  — The drag, for the length that the sand needs to follow the flow.
- [19] Putnam, A. (1961). Integratable form of droplet drag coefficient. *ARS Journal*, 31(10), 1467–1468. — The drag of a grain.
- [20] Amsden, A. A.; O'Rourke, P. J.; Butler, T. D. (1989). *KIVA-II: A computer program for chemically reactive flows with sprays*. Report LA-11560-MS, Los Alamos
  National Laboratory. [doi:10.2172/6228444](https://doi.org/10.2172/6228444) — The drag of a grain.
- [35] Macpherson, G. B.; Nordin, N.; Weller, H. G. (2009). Particle tracking in unstructured, arbitrary polyhedral meshes for use in CFD and molecular dynamics.
  *Communications in Numerical Methods in Engineering*, 25(3), 263–273. [doi:10.1002/cnm.1128](https://doi.org/10.1002/cnm.1128) — The path of a grain through the mesh.

## The turbulence that the sand feels

- [38] Bocksell, T. L.; Loth, E. (2006). Stochastic modeling of particle diffusion in a turbulent boundary layer. *International Journal of Multiphase Flow*, 32(10–11),
  1234–1253. [doi:10.1016/j.ijmultiphaseflow.2006.05.013](https://doi.org/10.1016/j.ijmultiphaseflow.2006.05.013) — The normalized Langevin equation.
- [39] Dehbi, A. (2008). Turbulent particle dispersion in arbitrary wall-bounded geometries: a coupled CFD-Langevin-equation based approach. *International Journal of
  Multiphase Flow*, 34(9), 819–828. [doi:10.1016/j.ijmultiphaseflow.2008.03.001](https://doi.org/10.1016/j.ijmultiphaseflow.2008.03.001) — The same.
- [40] Minier, J.-P.; Peirano, E. (2001). The pdf approach to turbulent polydispersed two-phase flows. *Physics Reports*, 352(1–3), 1–214.
  [doi:10.1016/S0370-1573(01)00011-4](https://doi.org/10.1016/S0370-1573%2801%2900011-4) — How long a grain that crosses the eddies stays in one.
- [41] Thomson, D. J. (1987). Criteria for the selection of stochastic models of particle trajectories in turbulent flows. *Journal of Fluid Mechanics*, 180, 529–556.
  [doi:10.1017/S0022112087001940](https://doi.org/10.1017/S0022112087001940) — The term that keeps the fine grains evenly spread.
- [42] Mofakham, A. A.; Ahmadi, G. (2020). On random walk models for simulation of particle-laden turbulent flows. *International Journal of Multiphase Flow*, 122, 103157.
  [doi:10.1016/j.ijmultiphaseflow.2019.103157](https://doi.org/10.1016/j.ijmultiphaseflow.2019.103157) — Why the eddies are not drawn one by one.
- [21] Gosman, A. D.; Ioannides, E. (1983). Aspects of computer simulation of liquid-fueled combustors. *Journal of Energy*, 7(6), 482–490.
  [doi:10.2514/3.62687](https://doi.org/10.2514/3.62687) — The model of eddies drawn one by one, used by an earlier version.
- [43] Gillespie, D. T. (1996). Exact numerical simulation of the Ornstein-Uhlenbeck process and its integral. *Physical Review E*, 54(2), 2084–2091.
  [doi:10.1103/PhysRevE.54.2084](https://doi.org/10.1103/PhysRevE.54.2084) — The exact step of that equation.
- [44] Wilson, J. D.; Flesch, T. K. (1993). Flow boundaries in random-flight dispersion models: enforcing the well-mixed condition. *Journal of Applied Meteorology*, 32(11),
  1695–1707. [doi:10.1175/1520-0450(1993)032](https://doi.org/10.1175/1520-0450%281993%29032%3C1695:FBIRFD%3E2.0.CO;2) — What happens to it at a wall.
- [53] Stohl, A.; Thomson, D. J. (1999). A density correction for Lagrangian particle dispersion models. *Boundary-Layer Meteorology*, 90(1), 155–167.
  [doi:10.1023/A:1001741110696](https://doi.org/10.1023/A:1001741110696) — The correction for a gas that expands.
- [36] Pirozzoli, S. (2023). Prandtl number effects on passive scalars in turbulent pipe flow. *Journal of Fluid Mechanics*, 965, A7.
  [doi:10.1017/jfm.2023.387](https://doi.org/10.1017/jfm.2023.387) — A check of how fast the turbulence spreads.

## The flow

- [10] Menter, F. R. (1994). Two-equation eddy-viscosity turbulence models for engineering applications. *AIAA Journal*, 32(8), 1598–1605.
  [doi:10.2514/3.12149](https://doi.org/10.2514/3.12149) — The turbulence model.
- [11] Menter, F. R.; Kuntz, M.; Langtry, R. (2003). Ten years of industrial experience with the SST turbulence model. In: Hanjalić, K.; Nagano, Y.; Tummers, M. (ed.),
  *Turbulence, Heat and Mass Transfer 4*, 625–632. Begell House. — The form of it that is used.
- [9] Pope, S. B. (2000). *Turbulent Flows*. Cambridge University Press. [doi:10.1017/CBO9780511840531](https://doi.org/10.1017/CBO9780511840531)
  — The flow next to a wall.
- [7] McKeon, B. J.; Zagarola, M. V.; Smits, A. J. (2005). A new friction factor relationship for fully developed pipe flow. *Journal of Fluid Mechanics*, 538, 429–443.
  [doi:10.1017/S0022112005005501](https://doi.org/10.1017/S0022112005005501) — The friction of a smooth pipe.
- [8] Blasius, H. (1913). Das Aehnlichkeitsgesetz bei Reibungsvorgängen in Flüssigkeiten. *Mitteilungen über Forschungsarbeiten auf dem Gebiete des Ingenieurwesens*, 131.
  Springer. [doi:10.1007/978-3-662-02239-9_1](https://doi.org/10.1007/978-3-662-02239-9_1) — The same, at a lower Reynolds number.
- [16] Colebrook, C. F. (1939). Turbulent flow in pipes, with particular reference to the transition region between the smooth and rough pipe laws. *Journal of the
  Institution of Civil Engineers*, 11(4), 133–156. [doi:10.1680/ijoti.1939.13150](https://doi.org/10.1680/ijoti.1939.13150) — The friction of a rough pipe.
- [5] Bhatti, M. S.; Shah, R. K. (1987). Turbulent and transition flow convective heat transfer in ducts. In: Kakaç, S.; Shah, R. K.; Aung, W. (ed.), *Handbook of
  Single-Phase Convective Heat Transfer*, chapter 4. Wiley. — The entrance length of a pipe, for comparison.
- [6] Bilde, K. G.; Sørensen, K.; Hærvig, J. (2023). Decay of secondary motion downstream bends in turbulent pipe flows. *Physics of Fluids*, 35(1), 015102.
  [doi:10.1063/5.0129339](https://doi.org/10.1063/5.0129339) — The pipe that the flow needs after a bend.
- [15] Van Doormaal, J. P.; Raithby, G. D. (1984). Enhancements of the SIMPLE method for predicting incompressible fluid flows. *Numerical Heat Transfer*, 7(2), 147–163.
  [doi:10.1080/01495728408961817](https://doi.org/10.1080/01495728408961817) — Pressure and velocity in the steady flow.
- [51] Patankar, S. V.; Spalding, D. B. (1972). A calculation procedure for heat, mass and momentum transfer in three-dimensional parabolic flows. *International Journal of
  Heat and Mass Transfer*, 15(10), 1787–1806. [doi:10.1016/0017-9310(72)90054-3](https://doi.org/10.1016/0017-9310%2872%2990054-3) — The same, when the fluid expands.
- [45] Issa, R. I. (1986). Solution of the implicitly discretised fluid flow equations by operator-splitting. *Journal of Computational Physics*, 62(1), 40–65.
  [doi:10.1016/0021-9991(86)90099-9](https://doi.org/10.1016/0021-9991%2886%2990099-9) — The same, in the flow that changes in time.
- [13] Warming, R. F.; Beam, R. M. (1976). Upwind second-order difference schemes and applications in aerodynamic flows. *AIAA Journal*, 14(9), 1241–1249.
  [doi:10.2514/3.61457](https://doi.org/10.2514/3.61457) — How a value is carried from cell to cell.
- [14] Barth, T. J.; Jespersen, D. C. (1989). The design and application of upwind schemes on unstructured meshes. AIAA Paper 89-0366.
  [doi:10.2514/6.1989-366](https://doi.org/10.2514/6.1989-366) — The limit of that value.
- [12] Wood, A. B. (1930). *A Textbook of Sound*. G. Bell and Sons. — The speed of sound in a mixture of gas and liquid.
- [49] Peng, D.-Y.; Robinson, D. B. (1976). A new two-constant equation of state. *Industrial & Engineering Chemistry Fundamentals*, 15(1), 59–64.
  [doi:10.1021/i160057a011](https://doi.org/10.1021/i160057a011) — The way in which the equation of state is given to the solver.
- [50] Shapiro, A. H. (1953). *The Dynamics and Thermodynamics of Compressible Fluid Flow*, vol. 1. New York: Ronald Press. — A gas that expands along a pipe with friction.
- [52] Poinsot, T. J.; Lele, S. K. (1992). Boundary conditions for direct simulations of compressible viscous flows. *Journal of Computational Physics*, 101(1), 104–129.
  [doi:10.1016/0021-9991(92)90046-2](https://doi.org/10.1016/0021-9991%2892%2990046-2) — The outlet that lets the sound leave.
- [55] Kirchhoff, G. (1869). Zur Theorie freier Flüssigkeitsstrahlen. *Journal für die reine und angewandte Mathematik*, 70, 289–298.
  [doi:10.1515/crll.1869.70.289](https://doi.org/10.1515/crll.1869.70.289) — The jet that leaves the port of a choke.

## The error, the statistics and the random numbers

- [23] Roache, P. J. (1994). Perspective: a method for uniform reporting of grid refinement studies. *Journal of Fluids Engineering*, 116(3), 405–413.
  [doi:10.1115/1.2910291](https://doi.org/10.1115/1.2910291) — The uncertainty that comes from the mesh.
- [24] Celik, I. B.; Ghia, U.; Roache, P. J.; Freitas, C. J.; Coleman, H.; Raad, P. E. (2008). Procedure for estimation and reporting of uncertainty due to discretization in
  CFD applications. *Journal of Fluids Engineering*, 130(7), 078001. [doi:10.1115/1.2960953](https://doi.org/10.1115/1.2960953) — The same, step by step.
- [46] White, K. P. (1997). An effective truncation heuristic for bias reduction in simulation output. *Simulation*, 69(6), 323–334.
  [doi:10.1177/003754979706900601](https://doi.org/10.1177/003754979706900601) — The start of a simulation that does not enter the average.
- [47] Geyer, C. J. (1992). Practical Markov chain Monte Carlo. *Statistical Science*, 7(4), 473–483.
  [doi:10.1214/ss/1177011137](https://doi.org/10.1214/ss/1177011137) — The error of an average in time.
- [17] Halton, J. H. (1960). On the efficiency of certain quasi-random sequences of points in evaluating multi-dimensional integrals. *Numerische Mathematik*, 2, 84–90.
  [doi:10.1007/BF01386213](https://doi.org/10.1007/BF01386213) — Where each grain starts.
- [48] Weyl, H. (1916). Über die Gleichverteilung von Zahlen mod. Eins. *Mathematische Annalen*, 77(3), 313–352.
  [doi:10.1007/BF01475864](https://doi.org/10.1007/BF01475864) — When each grain starts.
- [34] Salmon, J. K.; Moraes, M. A.; Dror, R. O.; Shaw, D. E. (2011). Parallel random numbers: as easy as 1, 2, 3. In: *Proceedings of 2011 International Conference for High
  Performance Computing, Networking, Storage and Analysis (SC '11)*, article 16. ACM. [doi:10.1145/2063384.2063405](https://doi.org/10.1145/2063384.2063405)
  — Random numbers that belong to each grain.
- [58] Welford, B. P. (1962). Note on a method for calculating corrected sums of squares and products. *Technometrics*, 4(3), 419–420.
  [doi:10.1080/00401706.1962.10490022](https://doi.org/10.1080/00401706.1962.10490022) — Averages and deviations added up one frame at a time.
- [2] Neumaier, A. (1974). Rundungsfehleranalyse einiger Verfahren zur Summation endlicher Summen. *Zeitschrift für Angewandte Mathematik und Mechanik*, 54(1), 39–51.
  [doi:10.1002/zamm.19740540106](https://doi.org/10.1002/zamm.19740540106) — Long sums that lose no digit.

## The wall that recedes with the erosion

- [59] Nguyen, V. B.; Nguyen, Q. B.; Liu, Z. G.; Wan, S.; Lim, C. Y. H.; Zhang, Y. W. (2014). A combined numerical–experimental study on the effect of surface evolution on the
  water–sand multiphase flow characteristics and the material erosion behavior. *Wear*, 319(1–2), 96–109. [doi:10.1016/j.wear.2014.07.017](https://doi.org/10.1016/j.wear.2014.07.017)
  — The stages of flow, sand and new shape.
- [60] Agrawal, M.; Khanna, S.; Kopliku, A.; Lockett, T. (2019). Prediction of sand erosion in CFD with dynamically deforming pipe geometry and implementing proper treatment of
  turbulence dispersion in particle tracking. *Wear*, 426–427, 596–604. [doi:10.1016/j.wear.2019.01.018](https://doi.org/10.1016/j.wear.2019.01.018) — The same.
- [61] Duarte, C. A. R.; de Souza, F. J. (2021). Dynamic mesh approaches for eroded shape predictions. *Wear*, 484–485, 203438.
  [doi:10.1016/j.wear.2020.203438](https://doi.org/10.1016/j.wear.2020.203438) — The same.
- [62] Jiao, X. (2007). Face offsetting: a unified approach for explicit moving interfaces. *Journal of Computational Physics*, 220(2), 612–625.
  [doi:10.1016/j.jcp.2006.05.021](https://doi.org/10.1016/j.jcp.2006.05.021) — How a surface moves without losing its edges.
- [63] van Cittert, P. H. (1931). Zum Einfluß der Spaltbreite auf die Intensitätsverteilung in Spektrallinien. II. *Zeitschrift für Physik*, 69(5–6), 298–308.
  [doi:10.1007/BF01391351](https://doi.org/10.1007/BF01391351) — The correction that makes each face recede by what it lost.
- [64] Batina, J. T. (1990). Unsteady Euler airfoil solutions using unstructured dynamic meshes. *AIAA Journal*, 28(8), 1381–1388.
  [doi:10.2514/3.25229](https://doi.org/10.2514/3.25229) — How the mesh inside follows the wall.

## The geometry and the drawings

- [1] Menger, K. (1930). Untersuchungen über allgemeine Metrik. *Mathematische Annalen*, 103, 466–501.
  [doi:10.1007/BF01455705](https://doi.org/10.1007/BF01455705) — The radius of a riser from three points.
- [54] Mitchell, S. A.; Tautges, T. J. (1995). Pillowing doublets: refining a mesh to ensure that faces share at most one edge. In: *Proceedings of the 4th International
  Meshing Roundtable*, 231–240. Sandia National Laboratories. — The layers of cells next to the walls of a choke.
- [56] Agmon, S. (1954). The relaxation method for linear inequalities. *Canadian Journal of Mathematics*, 6, 382–392.
  [doi:10.4153/CJM-1954-037-2](https://doi.org/10.4153/CJM-1954-037-2) — A point that sees every face of its cell.
- [57] Möller, T.; Trumbore, B. (1997). Fast, minimum storage ray-triangle intersection. *Journal of Graphics Tools*, 2(1), 21–28.
  [doi:10.1080/10867651.1997.10487468](https://doi.org/10.1080/10867651.1997.10487468) — The point under the cursor in the 3D view.
- [65] Ericson, C. (2005). *Real-Time Collision Detection*. San Francisco: Morgan Kaufmann. — The depth of a worn wall.
- [25] Douglas, D. H.; Peucker, T. K. (1973). Algorithms for the reduction of the number of points required to represent a digitized line or its caricature. *Cartographica*,
  10(2), 112–122. [doi:10.3138/FM57-6770-U75U-7727](https://doi.org/10.3138/FM57-6770-U75U-7727) — The drawn trajectories.

## The interlocked carcass of a flexible pipe

- [66] Jung, P. J. L.; Secher, P. (2012). *Flexible pipe for transporting hydrocarbons, which includes a tubular pipe carcass made of interlocked metal strip*. Patent
  US 8,100,150 B2, 24 January 2012. — The shape of the folded strip.
- [67] Gomes, C. A. P. M. (2017). *Finite element analysis of flexible pipes: bending combined with tensile load*. Master's dissertation, Universidade Federal do Rio de Janeiro.
  — The shape of the folded strip.
- [68] Belfroid, S. P. C.; Shatto, D. P.; Peters, R. M. C. A. M. (2007). Flow induced pulsations caused by corrugated tubes. *ASME Pressure Vessels and Piping Conference*, San
  Antonio, PVP2007-26503. [doi:10.1115/PVP2007-26503](https://doi.org/10.1115/PVP2007-26503) — The shape of the folded strip.
- [69] Wong, C. Y.; Solnordal, C. B.; Morand, H. (2015). Flexible pipe erosion modelling. *11th International Conference on CFD in the Minerals and Process Industries*, CSIRO,
  Melbourne, 7–9 December 2015. — Where the erosion of a carcass is highest, for comparison.

## An earlier edition

- [3] DNV RP O501, *Erosive wear in piping systems*. Det Norske Veritas, revision 4.2, November 2007. Licensed document, not distributed here.

## Acknowledgements

Thank you:

- **to the authors above**, above all to those who published their measurements with enough detail for someone else to repeat them;
- **to the universities, laboratories and repositories** that keep theses, reports and conference papers open to everyone;
- **to the people behind the free software that Erosion Rate uses**: OpenFOAM®, which calculates the flow; Python, Qt, PyQt6, NumPy, Matplotlib, pyqtgraph and
  PyOpenGL, which the program is made with; PyInstaller and Inno Setup, which make its installer. The licence of each one is in
  [THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt);
- **to Anthropic**, for Claude, the artificial intelligence assistant that helped to write the code and the documents.

Erosion Rate was conceived, directed and checked on screen by Patrick Silva Oliveira. It is an independent project: it is not affiliated with Anthropic, nor sponsored,
approved or endorsed by it.

*Em português: obrigado aos autores, a quem mantém os trabalhos abertos a todos, a quem faz o software livre que o programa usa e à Anthropic, pelo Claude, o
assistente de inteligência artificial que ajudou a escrever o código e os documentos. O programa foi concebido, dirigido e conferido na tela por Patrick Silva Oliveira.
É um projeto independente, sem vínculo com a Anthropic nem patrocínio, aprovação ou endosso dela.*

OPENFOAM® is a registered trade mark of OpenCFD Limited, producer and distributor of the OpenFOAM software via www.openfoam.com. This program is not approved or endorsed
by OpenCFD Limited, nor by Keysight Technologies.

## A mistake in a reference?

Open an [issue](https://github.com/ptksilva18/Erosion-Rate/issues). A wrong name, a missing credit or a work used without being cited here is corrected first.
