# Erosion Rate — os manuais

| | Português | English |
|---|---|---|
| Manual do usuário — o que a tela mostra e como usar | [Word](pt/MANUAL_USUARIO.docx) · [PDF](pt/MANUAL_USUARIO.pdf) · [Markdown](pt/MANUAL_USUARIO.md) | User manual: [Word](en/MANUAL_USUARIO.docx) · [PDF](en/MANUAL_USUARIO.pdf) · [Markdown](en/MANUAL_USUARIO.md) |
| Manual técnico — as equações, os métodos e de onde vem cada número | [Word](pt/MANUAL_TECNICO.docx) · [PDF](pt/MANUAL_TECNICO.pdf) · [Markdown](pt/MANUAL_TECNICO.md) e [parte 2](pt/MANUAL_TECNICO_2.md) | Technical manual: [Word](en/MANUAL_TECNICO.docx) · [PDF](en/MANUAL_TECNICO.pdf) · [Markdown](en/MANUAL_TECNICO.md) and [part 2](en/MANUAL_TECNICO_2.md) |

Os manuais existem em português e em inglês (o dono, 2026-12-19: «apenas em portugues e ingles os manuais»); a tela
continua em três línguas. O inglês (edição 15) é a versão da edição 16 do português, com as mesmas seções, figuras,
tabelas e fórmulas, nos mesmos números (D-2026-12-20-3).

- **No programa**: **Help → User manual** e **Help → Technical manual** abrem o PDF do manual na língua da tela, no
  leitor de PDF do sistema (a tela em espanhol abre o inglês); sem o arquivo, ou sem um leitor que o abra, o erro vai
  ao Messages (`gui/ajuda.py`, D-2026-12-20-3).

- **Para ler**: o Word (`.docx`) ou o PDF. No Word cada equação é uma equação nativa do Word (OMML), editável no
  editor de equações; as figuras vão dentro do arquivo. O PDF é o mesmo texto, composto pelo XeLaTeX
  (D-2026-12-19-11, o dono: «sim, word né...»).
- **A organização** segue as Diretivas ISO/IEC, Parte 2 (D-2026-12-20-1 e -2): o título com a edição e a data, o
  Sumário, o Prefácio, a Introdução, as seções numeradas (1 Escopo, 2 Referências normativas, 3 Termos…), os anexos
  informativos e, no técnico, a Bibliografia; cada figura, tabela e fórmula com número próprio (Figura N, Tabela N,
  Eq. (N.n) pela seção; no anexo, A.n) e citada no texto pelo número; o cabeçalho de cada página do Word e do PDF com
  o título e a edição. A fórmula traz também o número da equação na norma, entre colchetes.
- **A fonte** é o Markdown (`pt/*.md`, `en/*.md`; nos comandos abaixo, `--lingua en` para o inglês): as equações em LaTeX e os diagramas em Mermaid, editáveis como texto. O do
  manual técnico está em dois arquivos (as seções 23 em diante no `MANUAL_TECNICO_2.md`), porque o GitHub desenha só um tanto de equações por página; o Word e o PDF juntam os dois. As
  equações escrevem-se na forma que o GitHub desenha certo (D-2026-12-27-4; `scripts/manual_equacoes.py` diz qual é e por quê): depois de mudar uma, veja-a na página dele. O Word
  e o PDF são gerados dele por `python scripts/manual_word.py word --lingua pt` (os diagramas Mermaid viram PNG por
  `python scripts/manual_word.py diagramas --lingua pt --mermaid <mermaid.min.js>`); uma correção feita no Word volta
  para o Markdown, e o Word e o PDF são refeitos. Os dois comandos rodam só na nuvem ou no Linux (pandoc 3.1.3,
  rsvg-convert, XeLaTeX com as fontes DejaVu, node com o playwright).
- Os desenhos e os gráficos (`figuras/<língua>/*.svg`) e as capturas de tela (`capturas/<língua>/*.png`) saem do
  próprio programa: `python scripts/manual_figuras.py figuras --lingua pt`. Os SVG têm o texto como texto e
  a espessura de cada linha escrita na escala do desenho, a mesma em qualquer leitor (BUGS.md §27).
- O projeto de exemplo dos dois manuais é [`exemplos/projeto_exemplo.json`](exemplos/projeto_exemplo.json)
  (`python scripts/manual_figuras.py exemplo`); abra-o no programa para refazer cada número do manual do usuário.
- O Anexo A (os avisos e os erros) do manual do usuário é gerado dos textos da tela
  (`python scripts/manual_figuras.py mensagens --lingua pt`).
- A régua `tests/unit/test_manuais.py` confere: toda equação citada no código está na matriz de rastreio do manual
  técnico (o Anexo A dele), e cada função e régua que a matriz cita existe; o anexo das mensagens e o projeto de
  exemplo são os que o script gera; nenhuma constante de tabela da norma foi copiada para os manuais; toda imagem e
  todo link interno dos manuais apontam para um arquivo e uma seção que existem; a organização ISO (a ordem das
  seções e das subseções, o Sumário, a numeração das figuras, das tabelas e das fórmulas, e cada remissão do texto
  apontando para o que existe, com cada figura e cada tabela citada); o manual em inglês acompanha o português (as
  mesmas seções, figuras, tabelas, fórmulas e imagens nos mesmos números, e as mesmas linhas das matrizes: um manual
  mudado numa língua só cai); cada equação está na forma que o GitHub desenha, e cada página cabe no limite dele; e o Word e o PDF são os do Markdown atual, com
  cada equação como equação do Word com o número dela, o cabeçalho, a legenda de cada tabela e cada figura dentro do
  arquivo.
