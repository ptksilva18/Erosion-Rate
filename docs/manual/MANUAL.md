# Erosion Rate — os manuais

| | Português | English |
|---|---|---|
| Manual do usuário — o que a tela mostra e como usar | [pt/MANUAL_USUARIO.md](pt/MANUAL_USUARIO.md) | (em preparação) |
| Manual técnico — as equações, os métodos e de onde vem cada número | [pt/MANUAL_TECNICO.md](pt/MANUAL_TECNICO.md) | (em preparação) |

Os manuais existem em português e em inglês (o dono, 2026-12-19: «apenas em portugues e ingles os manuais»); a tela
continua em três línguas.

- As equações são LaTeX dentro do próprio Markdown e os diagramas são Mermaid: editáveis como texto.
- Os desenhos e os gráficos (`figuras/<língua>/*.svg`) e as capturas de tela (`capturas/<língua>/*.png`) saem do
  próprio programa: `python scripts/manual_figuras.py figuras --lingua pt`. Os SVG têm o texto como texto.
- O projeto de exemplo dos dois manuais é [`exemplos/projeto_exemplo.json`](exemplos/projeto_exemplo.json)
  (`python scripts/manual_figuras.py exemplo`); abra-o no programa para refazer cada número do manual do usuário.
- O apêndice dos avisos e dos erros do manual do usuário é gerado dos textos da tela
  (`python scripts/manual_figuras.py mensagens --lingua pt`).
- A régua `tests/unit/test_manuais.py` confere: toda equação citada no código está na matriz de rastreio do manual
  técnico, e cada função e régua que a matriz cita existe; o apêndice das mensagens e o projeto de exemplo são os que
  o script gera; nenhuma constante de tabela da norma foi copiada para os manuais; e toda imagem e todo link interno
  dos manuais apontam para um arquivo e uma secção que existem.
