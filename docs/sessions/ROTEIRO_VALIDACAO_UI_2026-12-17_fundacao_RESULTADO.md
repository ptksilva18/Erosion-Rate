# Roteiro de validação pela tela — a fundação (2026-12-17): a janela principal e a janela-modelo

⛔ Trabalhar SEMPRE em cópias em `arquivos/`. Os passos são os das réguas `tests/unit/test_janela_principal.py`,
`tests/unit/test_janelas_acessiveis.py` e `tests/unit/test_formularios.py`. O resultado vai a
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-17_fundacao_RESULTADO.md` (o dono).

## 0 · Preparação — PowerShell, na raiz do repositório

```powershell
Set-Location 'E:\Erosion Rate'
.\.venv\Scripts\python.exe scripts\roda_suite.py completo --saida arquivos\vigia\roteiro_fundacao
.\.venv\Scripts\python.exe -m gui.main
```

- [ok ] A última linha do vigia começa por **`SUITE: PASS`** com `failed=0 errors=0 quedas=0 limites=0 orfaos_depois=0`.

## 1 · A janela principal

- [ok ] Abre em ~85 % da tela, centrada; o título é «Erosion Rate»; a área do centro (**Model** · **Results**) é a maior.
- [ok ] Os menus **File · Edit · View · Tools · Help**; a barra com **New · Open · Save**.
- [ok ] À esquerda o dock **Project**, à direita **Properties**, embaixo **Messages** (abas **Warnings** e **Log**); no
      centro as abas **Model** e **Results**; na barra de estado **Project: Untitled** e **Units: SI**.
- [ok ] Arrastar um dock para outro lado e fechá-lo; **View** reabre. Fechar o programa e abrir de novo: a janela e os
      docks voltam como ficaram.

⭐ **Bate?**ok

## 2 · A janela-modelo (Tools → Example dialog…)

- [ ok] Abre centrada na principal, inteira dentro da tela; **OK** e **Cancel** no pé. (A aba **General** é alta de
      propósito: numa tela grande aparece inteira; numa pequena, a janela nasce do tamanho da área útil e a página rola.)
- [ok ] A aba **General**: três molduras (**Geometry**, **Conditions**, **Numerics**); todos os campos numéricos começam
      na MESMA coluna e têm a MESMA largura, nas três molduras, com a unidade à direita; **Model** na mesma coluna,
      pelo menos da mesma largura; a nota do pé quebra a linha.
- [ok ] A aba **Results** → **Calculate**: a tabela enche, o aviso aparece e quebra a linha — a janela **não muda de
      tamanho**; a página rola por dentro.
- [ok ] Diminuir a janela até o mínimo: aparece a rolagem; **OK** e **Cancel** continuam à vista, fixos no pé.
- [ok ] Maximizar e restaurar funcionam.
- [ok ] *(opcional)* Com a escala do Windows em **125 %**, repetir: nasce dentro da tela e os botões ficam ao alcance.

⭐ **Bate?**ok

## Parte C — as notas de W5 (para revisão; ⛔ nenhuma decisão pedida)

1. A fundação rodou num contêiner Linux (*offscreen*), não no PC do dono: esta é a 1.ª prova na tela real.
2. ⚠️ A pasta `E:\Erosion Rate` tem um espaço no nome: no PowerShell, o `Set-Location` precisa de aspas —
   `Set-Location 'E:\Erosion Rate'` (sem aspas, o PowerShell recusa o argumento «Rate»). O bloco acima ficou como a
   fundação o gerou (a fundação não «melhora» o esqueleto); a correção vai para a 1.ª frente.
3. A 1.ª corrida da suíte no contêiner deu 1 falha de ambiente (o shell exportou `QT_QPA_PLATFORM=offscreen` e a tela
   caiu na padrão de 800 px); sem a variável, 18 de 18 passaram. Detalhe em `docs/sessions/SESSAO_2026-12-17_fundacao.md`.
