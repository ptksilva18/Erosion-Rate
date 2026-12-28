# Handoff — Erosion Rate · 2026-12-27 (o programa abre mesmo com um driver de vídeo com defeito)

## Estado

- A versão 1.0.0 publicada (`def0ea2`) pode fechar ao abrir num Windows com um driver de vídeo antigo, sem mensagem nenhuma. Aconteceu no segundo computador do dono, com uma Intel de 2017 ao lado de uma NVIDIA (BUGS.md §57).
- O conserto é a versão 1.0.1 (D-2026-12-27-5), no ramo `claude/project-thread-m87555`, por cima do `main` `dcc1a18`: os executáveis sem o Control Flow Guard, e a placa testada num processo à parte antes de o programa a usar. Nenhum número muda.
- Os manuais: a edição 17 em português e a 16 em inglês.
- Débitos abertos: 1, `ERRO-SEM-AVISO` (um erro que o programa não previu perde-se no programa instalado, que não tem terminal).
- ⛔ **A F8 não**: «o F8 vamos em uma nova revisão daqui a um tempo».

## Próximo

1. O instalador montado do último commit do pull request, provado no computador principal do dono e aberto no segundo **com a placa Intel**, que é a prova que falta: `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-27_abrir_sem_a_placa.md`.
2. O dono junta o pull request ao `main` e publica a versão 1.0.1, pelos passos de `docs/LANCAMENTO.md`, com o texto de `docs/lancamentos/v1.0.1.md`. A etiqueta `v1.0.1` vai no commit de que o instalador foi montado, e não no da junção.
3. As leituras das D-2026-12-27-2 a -5 estão W5: foram juntas ao `main` (as três primeiras) sem a confirmação do dono por palavras.

## Avisos para quem continua

- **Criar a `QApplication` já carrega o driver da placa**, por causa dos contextos divididos. Nada do OpenGL se toca antes de `escolha_gl.aplicar`, e uma régua confere que ninguém o importa.
- **No Windows, com o processador a desenhar**, o PyOpenGL tem de mudar inteiro de biblioteca (`trocar_biblioteca`). O Linux não passa por esse caminho: um defeito nele só se vê num Windows, ou na régua que usa a classe do PyOpenGL para o Windows.
- **Um programa que morre no driver não deixa rasto nosso**: nem `except`, nem `faulthandler`. O rasto está no Visualizador de Eventos do Windows (Logs do Windows → Aplicativo, a origem Application Error).
- **O painel da NVIDIA guarda a escolha dele fora do que o programa lê.** Se o dono lá mudar a placa do programa, a prova só se repete quando a janela não chega a abrir.
- **O ensaio do instalador não corre onde o Erosion Rate já está instalado**, e o computador principal do dono tem a 1.0.0.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `ROADMAP.md`, `docs/MAPA_DEBITOS.md`.
