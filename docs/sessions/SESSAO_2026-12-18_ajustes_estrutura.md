# Sessão — 2026-12-18 · os ajustes do print da estrutura

`[MODELO] Claude Opus 5.5` — um modelo só na sessão inteira.

## O pedido (a palavra do dono)

Depois do roteiro da estrutura todo OK, dois prints (21:49 UTC). No Messages em inglês, setas em Time, Severity e
Source: «deixar possivel de ajustar as larguras ou fazer automaticamente para ajustar». No print em português, vistos
na conferência: as linhas antigas do Messages em inglês e o valor da área da galeria «0....» na aba Model. O dono
publicou a estrutura às 21:52 UTC (`d164d07`, conferido por fetch). Commits só locais; o push é dele, depois do
roteiro.

## Os números (cada um com o comando e a saída)

As saídas inteiras ficam em `arquivos/vigia/` (fora do git).

```
$ python scripts/varredura.py --repositorio
VARREDURA: LIMPA arquivos=167 achados=0 nomes_proibidos=0 (lista ausente) controle_positivo=OK
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 52 vigiados · 0 mudados · 0 novos · 0 retirados · sistema linux (canônico linux) · referência 684 linhas de número (tests/baselines/gates/catraca_referencia.txt)
$ python scripts/censo_debitos.py
abertos = 12 (A:0 B:0 C:2 D:0 E:3 F:7) | fechados = 8 | sem data de medição = 0
$ python scripts/roda_suite.py coleta --saida arquivos/vigia/ajustes11_coleta
COLETA: 294 nós → arquivos/vigia/ajustes11_coleta/coleta.txt
$ python scripts/roda_suite.py completo --saida arquivos/vigia/ajustes11_completo
SUITE: PASS passed=294 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=12.6s
```

No Windows o esperado é `passed=292` e `skipped=2` (as duas réguas POSIX de `test_projeto.py`), com a catraca OK.

## O que se fez (o detalhe em BUGS.md §11)

1. As colunas que cortavam o texto no Windows (o Messages, a legenda da Model) e as que cortavam em todo sistema (a
   grandeza na aba Results e na janela de erosão, achado na conferência) passam a ter a largura medida pelo programa
   (`gui/widgets/colunas.py`), com o recuo que o estilo usa ao desenhar. As colunas curtas do Messages se arrastam;
   o duplo clique na divisa volta ao texto.
2. O Messages guarda cada linha como chave e campos (`gui/widgets/textos.py`) e a escreve de novo quando a língua
   muda; a origem é o nome da análise da hora da mensagem.
3. As réguas em `tests/unit/test_mensagens_lingua_e_colunas.py` (10 nós), também num estilo que imita o defeito do
   Windows. Quatro iscas, cada uma UMA vez, desfeitas por cópia com o sha256 conferido (BUGS.md §11).

## O que não se mediu

- O estilo do Windows não roda aqui: a causa exata do corte lá não foi medida. As réguas rodam no Windows do dono
  com o estilo de lá no §1 do roteiro — é a primeira prova no sistema dele.

## Um desvio do método, dito aqui

- As 18 trocas das chamadas do Messages em `gui/main.py` foram feitas por um script descartável
  (`arquivos/261218_edita_main.py`: cada troca tinha de casar UMA vez, gravação UTF-8 sem BOM e LF), não pela
  ferramenta de edição, como pede a regra. O arquivo foi conferido depois (sem `\r`, pyflakes limpo, a suíte
  inteira verde), e as edições seguintes voltaram à ferramenta.
