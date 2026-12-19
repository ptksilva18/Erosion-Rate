# Erosion Rate — os manuais

| | Português | English |
|---|---|---|
| Manual do usuário — o que a tela mostra e como usar | [Word](pt/MANUAL_USUARIO.docx) · [PDF](pt/MANUAL_USUARIO.pdf) · [Markdown](pt/MANUAL_USUARIO.md) | (em preparação) |
| Manual técnico — as equações, os métodos e de onde vem cada número | [Word](pt/MANUAL_TECNICO.docx) · [PDF](pt/MANUAL_TECNICO.pdf) · [Markdown](pt/MANUAL_TECNICO.md) | (em preparação) |

Os manuais existem em português e em inglês (o dono, 2026-12-19: «apenas em portugues e ingles os manuais»); a tela
continua em três línguas.

- **Para ler**: o Word (`.docx`) ou o PDF. No Word cada equação é uma equação nativa do Word (OMML), editável no
  editor de equações; as figuras vão dentro do arquivo. O PDF é o mesmo texto, composto pelo XeLaTeX
  (D-2026-12-19-11, o dono: «sim, word né...»).
- **A fonte** é o Markdown (`pt/*.md`): as equações em LaTeX e os diagramas em Mermaid, editáveis como texto. O Word
  e o PDF são gerados dele por `python scripts/manual_word.py word --lingua pt` (os diagramas Mermaid viram PNG por
  `python scripts/manual_word.py diagramas --lingua pt --mermaid <mermaid.min.js>`); uma correção feita no Word volta
  para o Markdown, e o Word e o PDF são refeitos. Os dois comandos rodam só na nuvem ou no Linux (pandoc 3.1.3,
  rsvg-convert, XeLaTeX com as fontes DejaVu, node com o playwright).
- Os desenhos e os gráficos (`figuras/<língua>/*.svg`) e as capturas de tela (`capturas/<língua>/*.png`) saem do
  próprio programa: `python scripts/manual_figuras.py figuras --lingua pt`. Os SVG têm o texto como texto.
- O projeto de exemplo dos dois manuais é [`exemplos/projeto_exemplo.json`](exemplos/projeto_exemplo.json)
  (`python scripts/manual_figuras.py exemplo`); abra-o no programa para refazer cada número do manual do usuário.
- O apêndice dos avisos e dos erros do manual do usuário é gerado dos textos da tela
  (`python scripts/manual_figuras.py mensagens --lingua pt`).
- A régua `tests/unit/test_manuais.py` confere: toda equação citada no código está na matriz de rastreio do manual
  técnico, e cada função e régua que a matriz cita existe; o apêndice das mensagens e o projeto de exemplo são os que
  o script gera; nenhuma constante de tabela da norma foi copiada para os manuais; toda imagem e todo link interno
  dos manuais apontam para um arquivo e uma secção que existem; e o Word e o PDF são os do Markdown atual, com cada
  equação como equação do Word e cada figura dentro do arquivo.
