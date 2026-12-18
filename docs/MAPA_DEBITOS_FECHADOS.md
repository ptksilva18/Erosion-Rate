# Os débitos fechados

> A linha sai do `docs/MAPA_DEBITOS.md` e entra aqui com o commit que fechou, a data e como (conserto, decisão,
> evidência). Nenhuma linha se apaga.

| ID | classe | aberto em | fechado em | como fechou (commit, decisão) | a evidência (BUGS.md §) |
|---|---|---|---|---|---|
| `LEITURAS-NORMA-DONO` | E | 2026-12-17 | 2026-12-17 | o dono confirmou as 11 leituras da D-2026-12-17-2 (a confirmação na própria decisão); nenhum código mudou — commit de docs «docs: record the owner's confirmation of the norm readings» | §4.1 |
| `GUI-ABERTURA-CHOKE` | F | 2026-12-17 | 2026-12-18 | a janela Tools → Minimum choke opening… (`gui/dialogs/choke.py`) sobre `choke_abertura.calcular`, com a régua pela tela — commit «feat(gui): minimum choke opening window in the Tools menu» | §7.2 |
| `JANELA-FASES-2-A-5` | F | 2026-12-18 | 2026-12-18 | a fase 2 entregue (a janela do choke e o gráfico de validação, commits «feat(gui): minimum choke opening window in the Tools menu» e «feat(gui): validation tests chart in the Charts tab»); as fases 3 a 5 seguem em `JANELA-FASES-3-A-5` | §7.2 |
| `VALIDACAO-FATOR2-LEITURA` | E | 2026-12-18 | 2026-12-18 | o dono confirmou a leitura do «±2» como fator 2 («sim», 12:41 UTC; na D-2026-12-18-3); nenhum código mudou — commit «docs: record the owner's confirmation of the factor-2 reading». Com ela, 13 de 17 ensaios dentro (fora: E-2, E-3, E-4 casos 7 e 8) | §7.3 |
| `GRAF-ESCOLHA-CORTADA` | C | 2026-12-18 | 2026-12-18 | a caixa de escolha nunca fica mais estreita que o item mais longo (`CaixaEscolha`, em todas as janelas) e a coluna dos controles da aba Charts segue a largura que eles pedem (`RolagemVertical`), com a régua pela tela nas três línguas — commit «fix(gui): combo boxes keep their longest item; erosion window keeps the print's proportion». O dono marcou no print do roteiro da fase 2: «largura do combobox» | §8 |
| `GUI-VISTA-MODELO` | F | 2026-12-17 | 2026-12-18 | a aba Model mostra o desenho cotado do componente do caso (os 9 componentes, `core/geometria/` e `gui/desenhos/`), com a régua pela tela — commit «feat(gui): draw the component and chart sensitivity, life and F(alpha)» | §6.2 |
| `CHOKE-PARAMETROS-PROJETO` | F | 2026-12-18 | 2026-12-18 | a abertura de choke é uma análise do projeto (D-2026-12-18-5): o Calcular e o OK guardam as entradas, Edit inputs… reabre a janela com elas, o arquivo as grava — commits «feat(core): project analyses as objects in a chain, project format 2» e «feat(gui): analyses in the project tree, Properties summary and one Messages list» | §10.2 |
| `AVISOS-ARREDONDAM` | C | 2026-12-18 | 2026-12-18 | as 10 chaves passam de `:g`/`:.4g`/`:.6g` a `!r` nas três línguas (o número do aviso em repr, como nas tabelas), com a régua `test_nenhum_numero_arredondado_nos_textos` — commit «feat(gui): analyses in the project tree, Properties summary and one Messages list» | §10.3 |
