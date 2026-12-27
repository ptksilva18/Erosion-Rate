# Handoff — Erosion Rate · 2026-12-27 (as equações do manual técnico na página do GitHub)

## Estado

- A versão 1.0.0 está publicada, com a etiqueta `v1.0.0` em `def0ea2`, e o repositório é público. O `main` do GitHub é o `55e4d91` (a página do projeto e o formulário de erros, pull requests 1 e 2), protegido contra apagar e contra reescrever.
- Por cima, no ramo `claude/project-thread-m87555`, as equações do manual técnico na forma que o GitHub desenha certo (D-2026-12-27-4, BUGS.md §56), nas duas línguas. Nenhuma linha do programa muda.
- As 1231 equações de cada língua foram vistas desenhadas na página, sem erro, e são as mesmas do Word e do PDF.
- A suíte inteira no Linux: 3564 passed + 4 skipped.
- Débitos abertos: nenhum.
- ⛔ **A F8 não**: «o F8 vamos em uma nova revisão daqui a um tempo».

## Próximo

1. O dono junta o pull request ao `main`, e atualiza o computador dele com `git pull`.
2. A próxima revisão: `ROADMAP.md`, e os erros confirmados que chegarem pelo formulário.

## Avisos para quem continua

- **O manual técnico está em dois arquivos por língua.** Uma seção nova entra no `MANUAL_TECNICO_2.md`; um link para as seções 23 em diante aponta para ele. O Sumário fica no primeiro. O gerador junta os dois, e o Word e o PDF são um só.
- **O limite do GitHub é por página**, e a régua soma o que cada arquivo gasta: cada um está em pouco mais da metade.
- **A resposta do servidor não chega para conferir uma equação** (`gh api … Accept: application/vnd.github.html`): ela mostra o LaTeX que vai para o navegador, e não o desenho. Abre-se a página num navegador, pelo endereço do commit, porque a do ramo pode vir de uma cópia antiga; as equações só se desenham quando a página está visível.
- **O instalador da 1.0.0 leva os PDF dela**, com as mesmas equações: não é preciso montar outro.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `ROADMAP.md`, `docs/MAPA_DEBITOS.md`.
