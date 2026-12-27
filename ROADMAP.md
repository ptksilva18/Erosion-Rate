# Roadmap

What comes after version 1.0.0. There are no dates here: each item goes in when it is ready and checked. What has already gone in is in
[CHANGELOG.md](CHANGELOG.md).

## The next revision

### 1. A CFD simulation that is interrupted and goes on, in every case

Today a simulation that stops halfway goes on from the last flow that was saved: every 50 iterations in the steady flow, and at each
recorded instant in the flow in time. What is missing:

- **saving the project when the simulation starts.** Until then, save it yourself before you press **Simulate**: if the program closes with the analysis
  not saved, the simulation in the folder can no longer be joined to it;
- saving in the project the longer outlet that the program chooses by itself when the fluid comes back through the outlet;
- a field for how often the steady flow is saved, like the one that the flow in time already has;
- recognising by itself a last record that the interruption left damaged.

### 2. A whole well, from the flow model to the CFD of its worst point

[fasim](#what-fasim-is) will export a well with everything between the reservoir and the end of the line: tubing, choke, flowlines. Erosion Rate will read
that file, calculate the erosion of every component with the equations of the recommended practice, rank the critical points and cut the exact geometry around
the worst ones for the local CFD.

What it needs here:

- a route in which each stretch has its own pressure, temperature and velocities. Today a route has a single state of the flow;
- an exchange file that both programs read, with the units and the source of each value;
- the choke and the flexible pipe inside the same line.

### 3. The structure of the flexible pipe

The program already draws each layer of a flexible pipe with its own dimensions, and puts the exact interlocked carcass in the CFD. It does not calculate the
forces between the layers, nor their stresses. This item is that structural analysis.

## What the program does not do, without a plan yet

These limits are explained in the [technical manual](docs/manual/en/MANUAL_TECNICO_2.md#2611-what-the-calculation-does-not-include), 26.11. Help and measured cases are welcome.

- Gas and liquid that flow separated in the pipe: the CFD takes the mixture as a single fluid.
- The film of liquid that cushions a grain just before it hits the wall.
- Grains that hit each other, or that change the flow, when there is much sand.
- The abrasion of the sand that slides along the bottom of a horizontal pipe.
- A rebound measured with your own sand on your own steel: the ones in the program come from a few published pairs.

## What still needs to be tried

- The Windows installer was built and tried on one computer, with Windows 11. Reports from other computers are welcome, above all from one without
  Microsoft MPI.
- macOS has not been tried. The program runs from the source code on Windows and on Linux.

## What fasim is

A program for wells and flowlines by the same author, still under construction. It is not available yet.

## Resumo em português

O que vem depois da versão 1.0.0, sem datas: cada item entra quando estiver pronto e conferido.

1. **Retomar em qualquer caso uma simulação CFD interrompida.** Hoje ela já continua do último escoamento gravado. Falta salvar o projeto ao começar a simular,
   guardar a saída que o programa alonga sozinho, um campo para a frequência de gravação do permanente e reconhecer um último registro danificado. Até lá,
   salve o projeto antes de clicar em **Simular**.
2. **O poço inteiro, do modelo de escoamento ao CFD do pior ponto.** O fasim, um programa para poços e linhas do mesmo autor, ainda em construção, vai exportar o
   poço; o Erosion Rate vai lê-lo, calcular a erosão de cada componente pelas equações, ordenar os pontos críticos e fazer o CFD local dos piores.
3. **A estrutura do duto flexível.** As forças e as tensões nas camadas, que hoje o programa desenha mas não calcula.
