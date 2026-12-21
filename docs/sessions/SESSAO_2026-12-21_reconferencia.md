# Sessão 2026-12-21 — a reconferência das 27 leituras (D-2026-12-21-6, BUGS.md §35)

## O ponto de partida

O pacote dos oito débitos (`91e8122`..`5aeded9`) entregue, sem push. O dono, 2026-12-21 22:05 UTC, com o RESULTADO do
roteiro (todos os itens e as 27 leituras marcados ok; a linha da suíte do Windows e a pergunta da edição de 2007 em
branco): «dá uma verificada nas decisões, double check por favor».

## O que se fez

1. Cada uma das 27 leituras relida contra a página renderizada da norma, o código e os números do roteiro.
2. As 12 contas do exemplo refeitas por um caminho independente, sem importar o programa: iguais bit a bit.
3. As caixas numéricas medidas de novo: o mesmo comportamento.
4. Os casos na beira de cada leitura rodados, antes e depois do conserto.

O veredito: 21 se sustentam; 6 precisavam de um aviso, uma nota ou o nome certo. Nenhuma conta estava errada.

| leitura | por que não bastava | o que mudou |
|---|---|---|
| D-2026-12-21-2, 1 (a sonda) | F(α) = 1 na base dá menos areia, até 60 % num aço a 90°, sem aviso | o aviso com as duas areias; a nota da distribuição |
| D-2026-12-21-2, 4 (o ensaio) | a perda a 90° num dúctil dá um K 40 % mais baixo, sem dizer | a leitura no docstring e a nota da janela |
| D-2026-12-21-3, 1 (o limite) | a capacidade é do vaso, não da linha; a sobre-espessura é a que resta | duas notas |
| D-2026-12-21-3, 4 (a classe) | o potencial é uma ordem de grandeza na velocidade média | o rótulo |
| D-2026-12-21-3, 6 (a base) | 0.5 mm iniciais contra 0.1 mm toleráveis na carcaça: 5 vezes a areia | três avisos próprios |
| D-2026-12-21-4, 4 (os nomes) | faltavam o bocal, a vedação de equilíbrio e a limpeza do poço | os nomes e a origem |

## O que entrou, por commit

1. `docs: record the owner's closed debts UI run`: o RESULTADO do dono, byte a byte.
2. `fix: warn where the new analyses lean to the unsafe side`: `core/dnv/sonda_inversa.py`, `gestao_areia.py`,
   `ensaio_material.py` (só o docstring), `choke_diagnostico.py`, a nota em `gui/dialogs/gestao_areia.py`, os textos nas
   três línguas, as réguas e a PROVA da catraca. Verificado sozinho numa worktree limpa: só caem as 2 réguas do anexo das
   mensagens dos manuais, que o commit 3 traz.
3. `docs(manual): state the safe side of the new analyses`: as Seções 16 a 19 do usuário e as 10.2, 12.7, 13.2, 14 e 21
   do técnico, nas duas línguas; o anexo, as 4 capturas de cada língua, o Word e o PDF. A mesma edição (3 em português, 2
   em inglês), que ainda não foi publicada.
4. `docs: record the second check of the decisions`: este registro.

## As medições

- `arquivos/261221_reconferencia_independente.py` (`.txt`): as 12 contas.
- `arquivos/261221_reconferencia_casos.py` (`…_antes.txt`, `…_depois.txt`): os casos na beira.
- `arquivos/261221_leituras_roteiro_reconferencia.py` (`.txt`): os valores do roteiro, lidos da janela principal real.
- As iscas: `arquivos/vigia/isca_35a`, `isca_35b`, `isca_35c` (BUGS.md §35).

## Os números

```
$ python scripts/roda_suite.py completo --saida arquivos/vigia/reconf_final
SUITE: PASS passed=794 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=33.7s
$ python scripts/roda_suite.py coleta --saida arquivos/vigia/reconf_coleta
COLETA: 794 nós
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 77 vigiados · 0 mudados · 0 novos · 0 retirados · referência 684 linhas de número
$ python scripts/varredura.py --repositorio
VARREDURA: LIMPA arquivos=370 achados=0 nomes_proibidos=0 (lista ausente)
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
$ python scripts/censo_debitos.py
abertos = 6 (A:0 B:0 C:0 D:0 E:3 F:3) | fechados = 22 | sem data de medição = 0
```

No Windows esperam-se 792 passed + 2 skipped, depois de registrar a referência do win32. ⚠️ A suíte do Windows com o
pacote dos débitos continua sem linha: a do roteiro novo vale pelas duas.

## O que ficou

- Abertos, 6, os mesmos. Nada nasceu nem fechou.
- A W5: as 6 leituras da D-2026-12-21-6, no roteiro `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-21_reconferencia.md`,
  Parte F.
- Sem resposta: a edição de novembro de 2007 da norma (`E4-DESVIO`, BUGS.md §34).
