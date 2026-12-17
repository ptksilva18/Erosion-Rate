# As decisões — o que foi decidido não se re-litiga

> Uma decisão entra aqui com a palavra do dono **na letra**. Nenhuma linha se apaga: uma decisão nova que muda
> uma antiga diz «supersede a D-…» e a antiga ganha a anotação «supersedida pela D-…». Toda sessão lê este
> arquivo INTEIRO antes de escrever.

## O modelo de uma entrada

```
## D-AAAA-MM-DD-N — <o título>
- **O contexto**: <o que estava em jogo, com o número e a fonte>
- **A palavra do dono** (na letra): «…»
- **A decisão**: <o que passa a valer>
- **O que ela PROÍBE**: <o que fica vedado daqui em diante>
- **As consequências aceitas**: <o que piora de propósito, se houver>
- **Supersede**: <D-… ou «nada»>
```

## D-2026-12-17-1 — a fundação: o projeto nasce com memória no repositório

- **O contexto**: o projeto começa com o método de desenvolvimento estruturado (a skill de fundação).
- **A palavra do dono** (na letra): «Criar este software em Portugues, inlges e espanhol. Adaptar o skil para esse software em python, criar pasta no drive E: do pc com o nome Erosion Rate.
    Software completamente modular, priorizar quantidade de módulo para não ter poucos módulos com códigos muito grandes.
    Git hub e será feito para o Publico. https://github.com/ptksilva18/Erosion-Rate
    Vamos usar a DNV que será a base para as equações. ok?»
- **A decisão**: a memória mora no repositório (CLAUDE.md, remember.md, este arquivo, BUGS.md, o MAPA de débitos,
  as sessões, os handoffs, os prompts); a hierarquia de oráculos é o dado medido do domínio (os casos de validação medidos da DNV-RP-O501 Apêndice E (ensaios de erosão em escala real e reduzida) e o exemplo de cálculo da seção 4.7 da norma) > a referência externa > a literatura;
  o ciclo é Discovery → aprovação → commit local → validação pela tela → push pelo dono; toda suíte pelo vigia;
  a catraca na versão do modelo; o acervo de UM arquivo; as janelas pela peça única.
- **O que ela PROÍBE**: push sem o RESULTADO do roteiro; push fora do `scripts/push_gate.ps1`; número que muda sem
  PROVA, VERSÃO ou REFERÊNCIA registrada na catraca; calibrar contra o placar; conserto antes do passo #0 contra o oráculo.
- **As consequências aceitas**: cada mudança custa o rito inteiro — de propósito.
- **Supersede**: nada.
