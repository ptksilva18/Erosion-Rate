# Sessão 2026-12-27 — o programa que não abria no segundo computador (D-2026-12-27-5, BUGS.md §57)

## O ponto de partida

O dono instalou a 1.0.0 publicada noutro computador, com Windows 10 22H2, e nada aparecia ao abrir. No principal, onde o instalador foi montado, funciona.

## O que se fez

1. **O registro de eventos** do segundo computador, copiado pelo dono: `ntdll.dll`, `0xc0000409`, subcódigo `0xa`, que é o Control Flow Guard. As placas: uma Intel com um driver de 2017 e uma NVIDIA. Com a NVIDIA escolhida para o programa, ele abre.
2. **A proteção fora dos executáveis** (`instalador/sem_cfg.py`) e as bibliotecas do Windows fora do pacote (`instalador/erosion_rate.spec`).
3. **A placa testada à parte** (`gui/vista3d/escolha_gl.py`, `prova_gl.py`), com o processador ou ninguém no lugar dela, e a mensagem no painel Mensagens nas três línguas.
4. **Dois defeitos do próprio conserto**, que só o Windows mostrou: a vista desenhada pelo processador saía sem a malha, e a janela do teste, toda fora da tela, fazia-o esperar 5 s à toa.
5. **A versão 1.0.1**: os manuais na edição 17 (pt) e 16 (en), o texto da página (`docs/lancamentos/v1.0.1.md`) e o débito `ERRO-SEM-AVISO`.

## Os portões

- A catraca no Linux: `OK`, 294 módulos vigiados, 0 mudados.
- A suíte no Linux, sobre o código que se entrega: `SUITE: PASS passed=3594 failed=0 errors=0 skipped=4`, 754.2 s.
- No Windows, no computador principal do dono, o programa montado do `7823fc5` (o conserto sem a janela do teste na borda e ainda com o número 1.0.0): os dois executáveis sem o Control Flow Guard; nenhuma `ucrtbase*.dll` nem `api-ms-win-*.dll`; o autoteste sem o solver com o código 0 em 49.3 s, com a placa e o processador a desenhar e 114 imagens; a janela aberta em 10.7 s na primeira vez e em 3.0 s na segunda. O instalador final monta-se do último commit, e o que ele der fica no pull request.
- `VARREDURA: LIMPA arquivos=978 achados=0 nomes_proibidos=0 (lista ausente) controle_positivo=OK`, antes de entrar este arquivo; o censo: `abertos = 1`, `fechados = 32`.
- As iscas: 13, uma de cada vez; as 13 derrubam a régua.

## O que falta provar

Abrir a 1.0.1 no segundo computador com a placa Intel: `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-27_abrir_sem_a_placa.md`.

## As medições (em `arquivos/`)

- `261227_tempo_da_prova.py`, no computador do dono: o tempo do teste da placa com a janela fora da tela e na borda dela.
