# Handoff — Erosion Rate · 2026-12-21 (oito débitos fechados)

## Estado

- O GitHub está em `91e8122`. Seis commits LOCAIS por cima, no ramo `claude/project-thread-imq7j1`: o domínio das quatro
  análises, as réguas (a imagem 3D e a fonte do Windows), a tela (as quatro janelas, as caixas numéricas, a regra I), os
  manuais (pt edição 3, en edição 2), um docstring e o `docs` desta sessão. ⛔ sem push.
- No Linux: `SUITE: PASS passed=781`; a catraca OK (77 vigiados; a referência idêntica). No Windows esperam-se 779
  passed + 2 skipped, DEPOIS de registrar a referência do win32: `core/` tem módulos novos, e o `verificar` de lá diz
  `PLATAFORMA PENDENTE` até o `registrar --plataforma` (o roteiro §1, com um commit do dono).
- ⚠️ O pacote inteiro ainda não rodou no Windows; a régua da imagem 3D (`tests/unit/test_imagem_3d.py`) roda lá pela
  primeira vez no roteiro.
- O dono recebe `erosion-rate-2026-12-21-debitos.bundle` (NOME NOVO, de `91e8122`) com o roteiro
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-21_debitos.md` (as caixas, as quatro análises, a erosão que não se lê, os
  manuais, 27 leituras W5).
- Débitos abertos, 6: `CHOKE-GEOMETRIA` e `NORMA-APENDICE-C` (a fase CFD), `E3-DESVIO`, `E4-DESVIO`, `E5-DESVIO` (esperam
  uma fonte), `MATERIAL-ENSAIO-NA-CONTA` (novo).

## Depois do RESULTADO do dono — PowerShell, um bloco de cada vez

Depois do RESULTADO marcado e commitado (`docs: record the owner's closed debts UI run`):

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log --oneline -9
$env:PUSH_GATE_DRY = "1"
& .\scripts\push_gate.ps1
Remove-Item Env:PUSH_GATE_DRY
```

⛔ PARE se o `status` listar algo, ou se o ensaio não terminar em `SUITE: PASS passed=779 failed=0 errors=0
skipped=2` e `PUSH_GATE: ENSAIO - tudo verde`.

```powershell
& .\scripts\push_gate.ps1
git --no-pager ls-remote origin refs/heads/main
git --no-pager rev-parse HEAD
```

O veredito: o `ls-remote` = o `rev-parse HEAD`.

## Próximo

1. Conferir o GitHub por fetch depois do push; marcar CONFIRMADAS na letra as leituras que o dono confirmar.
2. Se a régua da imagem 3D cair no Windows: ler o `log.txt` do dono antes de mexer; a luz e a placa de vídeo de lá são
   outras. ⛔ afrouxar a régua sem a medição de lá.
3. `E4-DESVIO`: com a edição de novembro de 2007 da norma em `arquivos/fontes/`, ler a F(α) dela na página renderizada e
   refazer `arquivos/261221_apendice_e_edicao_anterior.py` com os coeficientes lidos (os de agora são de memória).
4. `MATERIAL-ENSAIO-NA-CONTA`: um material do usuário no projeto (ρ_t, K, n e a dependência do ângulo) é escopo novo:
   pede a palavra do dono.
5. A F0 do CFD: SÓ quando o dono a iniciar («próximo passo, o CFD, mas quando eu inciar, ok?»).
6. Refazer as figuras, o Word e o PDF: os comandos e as ferramentas em `docs/handoffs/HANDOFF_2026-12-19_manuais.md`,
   sempre nas duas línguas. Num contêiner novo, a régua da imagem 3D pede `xvfb` e `libgl1-mesa-dri`.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md` («As análises por definição», «As
caixas numéricas»), `BUGS.md` §29 a §34, `docs/MAPA_DEBITOS.md`.
