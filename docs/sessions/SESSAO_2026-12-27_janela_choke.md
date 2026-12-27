# Sessão 2026-12-27 — a janela da areia num choke (D-2026-12-27-1, BUGS.md §55)

## O ponto de partida

O choke do projeto de exemplo, simulado no computador do dono para o roteiro da seção e do choke, deu um pico de 0.179 mm/ton, e os manuais traziam 0.129. A diferença era maior que o erro que o programa declara.

## O que se fez

1. **As duas corridas comparadas**: a malha, a queda de pressão, a vazão por cada janela, as velocidades médias em 32032 células e o giro no furo. São o mesmo escoamento, e a diferença vem do trecho que cada uma simulou.
2. **A janela longa**: a corrida do Windows continuou até 350 D/U, com 300 de janela, 10 processos e 100000 grãos. O computador caiu a meio, com uma tela azul, e ela continuou do último instante gravado.
3. **O aviso** (`aviso.cfd.choke_janela`) e os manuais, com a Tabela 13 do técnico refeita.

## Os portões

- A catraca no Linux: `OK`, 294 módulos vigiados, a referência de 684 linhas de número. No Windows, registrada com `registrar --plataforma`, contra a do Linux: 2386 números comparados e 8 diferentes, só no último bit (a pior diferença relativa, 3.018e-16); depois, `OK`.
- A suíte no Linux, com o solver instalado: `SUITE: PASS passed=3555 failed=0 errors=0 skipped=4`, 941.0 s. No Windows, numa cópia à parte no computador do dono: `SUITE: PASS passed=3547 failed=0 errors=0 skipped=12`, 678.6 s.
- `VARREDURA: LIMPA arquivos=957 achados=0 nomes_proibidos=0 (lista ausente) controle_positivo=OK`; `ACERVO: 1 de 1 íntegros`; o censo: `abertos = 0`, `fechados = 32`.
- As iscas: 4, uma de cada vez; as 4 derrubam a régua.

## As medições (em `arquivos/`)

- `261227_choke_janela_longa.py`: continua numa cópia o choke já simulado, com a janela de 300 D/U.
- `261227_le_janela_longa.py`: o pico e o maior de cada parte em pedaços da janela de vários comprimentos.
