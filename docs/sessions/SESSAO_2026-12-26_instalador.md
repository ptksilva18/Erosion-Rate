# Sessão 2026-12-26 — a licença e o instalador do primeiro lançamento (D-2026-12-26-4, BUGS.md §54)

## O ponto de partida

O dono, na letra: «vamos preparar toda documentação, verificar questões de licença, e preparar o pack para fazer o executável, com install e uninstall tb. Podemos deixar tudo no mesmo pack? openFOAM,Erosion Rate etc...?» E a licença, escolhida no cartão: «GPLv3 ou posterior». O trabalho entra por cima do dos acabamentos (§53) e do corte da carcaça (§52).

## O que se fez

1. **A licença**: `LICENSE` (GPL versão 3 ou posterior) e `THIRD_PARTY_NOTICES.txt`, com a licença e o código-fonte de cada parte. O Microsoft MPI fica de fora: os termos dele pedem a quem o redistribui que responda pela Microsoft, e o instalador baixa-o do site dela.
2. **O programa empacotado**: a areia com um executável dela, o solver do pacote primeiro (`execucao/levar_graos.py`, `execucao/ambiente.py`).
3. **`instalador/`**: a montagem num comando, a parte do solver conferida arquivo a arquivo, o instalador em três línguas, a prova do programa empacotado e o ensaio de instalar e desinstalar.
4. **Os documentos**: o README, o texto da página (`docs/lancamentos/v1.0.0.md`), o passo a passo (`docs/LANCAMENTO.md`) e a Seção 4 do manual do usuário, nas duas línguas.

## Os portões

- A catraca: `OK`, 294 módulos vigiados, 0 mudados, a referência de 684 linhas de número, no Linux e no Windows.
- A suíte no Linux: `SUITE: PASS passed=3551 failed=0 errors=0 skipped=4`, 864.0 s, com o solver instalado. No Windows, numa cópia à parte no computador do dono: `SUITE: FAIL passed=3542 failed=1 errors=0 skipped=12`, 942.6 s. A que caiu é a das barras dos caminhos (§54, achado 4); consertada, repetiu-se só `tests/unit/test_pacote.py` no Windows, e passou inteira: `SUITE: PASS passed=17 failed=0 errors=0 skipped=0`.
- `VARREDURA: LIMPA arquivos=955 achados=0 nomes_proibidos=0 (lista ausente) controle_positivo=OK`; `ACERVO: 1 de 1 íntegros`; o censo: `abertos = 0`, `fechados = 32`.
- As iscas: 3, uma de cada vez; as 3 derrubam a régua.
- O ensaio do instalador, com este código, no computador do dono: `ENSAIO: PASSOU`, 1744 arquivos e 401 MB instalados, um arquivo de 97.0 MB. O instalador que se publica monta-se outra vez do último commit.

## As medições (em `arquivos/`)

- `261226_solver_do_pacote.py` e `261226_choke_so.py`: a sonda, o tê, a carcaça e o choke com o solver do pacote.
- `261226_captura_ambiente.py`: a captura da janela do ambiente de CFD, sem refazer as simulações dos manuais.
