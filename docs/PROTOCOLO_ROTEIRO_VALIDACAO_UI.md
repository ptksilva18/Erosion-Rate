# O protocolo do roteiro de validação pela tela

> O roteiro é como o DONO confere, na tela DELE, o que a sessão fez. A régua mede no *offscreen*; o roteiro
> confere na tela real (a escala, a fonte, a área útil de verdade). O push só sai DEPOIS do RESULTADO.

## As regras

1. **Sempre em CÓPIAS** em `arquivos/` — nunca abrir o original para salvar, nunca o arquivo do acervo.
2. **Os passos são os das réguas** (o mesmo caminho da tela que elas fazem) — o roteiro é gerado delas.
3. **PowerShell, todo comando por extenso** (⛔ reticências), abrindo o arquivo antes de cada caso.
4. **Cada passo com o ESPERADO** — o número, o texto, o tamanho medido nesta máquina — e uma caixa `- [ ]`.
5. **«⭐ Bate?»** no fim de cada secção — o dono escreve ok ou o que viu.
6. **A Parte C** — as notas de W5 da sessão, para revisão; ⛔ nenhuma decisão pedida ali.
7. O dono grava a cópia preenchida como `…_RESULTADO.md` na mesma pasta; ela entra no commit de abertura da
   sessão seguinte.

## O esqueleto

~~~markdown
# Roteiro de validação pela tela — Sessão <id> (<AAAA-MM-DD>): <as frentes>

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas <lista>. O resultado vai a
`docs/sessions/ROTEIRO_VALIDACAO_UI_<AAAA-MM-DD>_<tema>_RESULTADO.md` (o dono).

## 0 · Preparação — PowerShell, na raiz do repositório
```powershell
Set-Location '<RAIZ>'   # entre aspas: a RAIZ pode ter espaço (BUGS.md §2.6)
Copy-Item -LiteralPath "arquivos\<caso>.json" -Destination "arquivos\<caso>_roteiro_<AAMMDD>.json"
.\.venv\Scripts\python.exe -m gui.main
```
- [ ] <o que conferir antes>

## 1 · (<item>) <o que se confere>
- [ ] <o gesto>. Esperado: <o valor>.
⭐ **Bate?**

## Parte C — as notas de W5 (para revisão; ⛔ nenhuma decisão pedida)
1. …
~~~
