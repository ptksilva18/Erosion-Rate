# Sessão 2026-12-26 — a seção da carcaça que se lê, e o jato do choke que nenhum fluido faz (D-2026-12-26-1, BUGS.md §52)

## O ponto de partida

O publicado, `20441fd`, e por cima dele os acabamentos, `a84fedf`. O dono testou a F7, com as 26 leituras ok, e mandou um print da velocidade na seção da carcaça exata: «Pq ficou distorcido assim?»

## O que se fez

1. **A resposta**, com a tira exata calculada à parte e posta por cima do desenho: o vão que abre de um lado e fecha do outro e o degrau são reais, porque o plano da seção atravessa a hélice; as cores serrilhadas e a parede em trechos retos eram do desenho.
2. **O desenho consertado**: as cores suaves nas células finas (2D e 3D), as das células que o plano corta fora do centro (a seção da carcaça e o corpo de um choke), a parede exata e o metal da tira.
3. **O defeito que os desenhos do choke mostraram**: no escoamento no tempo do exemplo publicado, um jato de 302 a 322 m/s em duas células, com 37 vezes a energia da entrada. A causa, por corridas curtas: camadas finas demais do obturador atravessadas pelo jato de uma janela, com um passo de tempo grande demais.
4. **Três consertos no programa**: as camadas do obturador na subida, o aviso do Courant com qualquer fluido, e a energia do fluido conferida contra a da entrada, no permanente e em cada instante gravado, em qualquer corte.
5. **O choke do exemplo simulado de novo** do princípio ao fim, e tudo o que os manuais dizem dele: a erosão de cada parte, os pedaços da janela (26.14), o giro no furo (25.9) e as figuras.
6. **As leituras da F7 confirmadas**, com o RESULTADO completo do dono.

## Os portões

- A catraca: `PROVA`, a referência idêntica, 684 linhas de número, 294 módulos vigiados (três novos: `core/cfd/no_corte.py`, `core/cfd/carcaca/tiras_no_plano.py` e `core/cfd/energia.py`). A referência do Windows vem registrada neste pacote, de uma cópia à parte no computador do dono.
- A suíte no Linux: `SUITE: PASS passed=3532 failed=0 errors=0 skipped=4`.
- A suíte no Windows, numa cópia à parte com o código final e os manuais de antes: `SUITE: FAIL passed=3522 failed=2 errors=0 skipped=12`. As duas são `test_apendice_das_mensagens_e_o_gerado`, em português e em inglês: a cópia não tinha os manuais deste pacote, que já trazem `aviso.cfd.energia` no apêndice. No Linux, com eles, passam.
- `VARREDURA: LIMPA arquivos=936 achados=0 nomes_proibidos=0 (lista ausente) controle_positivo=OK`; `ACERVO: 1 de 1 íntegros · 1 no disco · OK`; o censo: `abertos = 0`, `fechados = 32`.
- As iscas: 56 no desenho e 29 no choke, uma de cada vez. Sete passaram na primeira volta; as réguas endureceram, e cada uma das 85 derruba agora pelo menos uma.

## As medições (em `arquivos/`)

- `261226_leituras_secao.py`: os valores e as imagens do roteiro, lidos da janela principal com um projeto já simulado. Nada se simula e nada se grava.
- `261226_choke_malha_de_inicio.py`: o choke do exemplo com a malha de início do programa, uns milissegundos no tempo, com a subida e o Courant que se pedem.
- `261226_choke_conferencias.py`: a qualidade da malha em 54 chokes sorteados, com a subida de antes e a de agora, e o choke com um gás que se comprime.
- `261226_choke_simulado.py`: o choke do exemplo simulado da malha à erosão, num projeto à parte que o programa abre.
- `261225_giro_no_furo.py`: o giro do fluido dentro do furo e a memória dele.
- `261224_choke_longo.py`, com `so_ler`: a perda de cada parte em cada pedaço da janela da areia.
- `261226_iscas_secao.py` e `261226_iscas_choke.py`: os 85 defeitos.
