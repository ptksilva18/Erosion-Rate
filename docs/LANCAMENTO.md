# Como se faz um lançamento

O instalador que se publica é o do commit que leva a etiqueta: o código-fonte que acompanha o executável tem de ser o dele. Pode montar-se e ensaiar-se antes do push, para se conferir na tela; se entrar outro commit depois, monta-se outra vez. Quem publica é o dono.

1. **A versão**: `gui/versao.py`, a entrada do `CHANGELOG.md` e o texto da página, `docs/lancamentos/v<versão>.md`. O número do meio sobe quando entra coisa nova; o último, quando só se conserta.
2. **O push**, pelo `scripts/push_gate.ps1`, como sempre, com a suíte inteira verde no Windows.
3. **A montagem**, no Windows, com a árvore limpa no commit que se publica:

   ```powershell
   Set-Location 'E:\Erosion Rate'
   git --no-pager status -s
   py -3.14 -m instalador.montar
   ```

   Sai `dist\ErosionRate-<versão>-windows-x64-setup.exe` e `dist\SHA256SUMS.txt`. A pasta `build\` pode apagar-se depois; com ela, a montagem seguinte não baixa tudo de novo.
4. **O ensaio** do instalador, numa pasta que ainda não existe e sem o Erosion Rate instalado. Ele instala, prova, abre e desinstala, e as configurações do dono ficam como estavam:

   ```powershell
   build\ambiente\Scripts\python.exe -m instalador.ensaio dist\ErosionRate-<versão>-windows-x64-setup.exe 'E:\Erosion Rate\arquivos\ensaio_<versão>'
   ```

   A última linha tem de ser `ENSAIO: PASSOU`.
5. **A página**, em `https://github.com/ptksilva18/Erosion-Rate/releases/new`: a etiqueta `v<versão>` no commit publicado, o título **Erosion Rate <versão>**, o texto de `docs/lancamentos/v<versão>.md` sem o título, e estes arquivos:
   - o instalador e o `SHA256SUMS.txt`, de `dist\`;
   - `OpenFOAM-v2606.tgz`, do endereço e com o sha256 que estão em `instalador/solver.json` (`fonte`);
   - o `.tar.gz` do PyQt6 da versão de `instalador/requisitos.txt`, de `https://pypi.org/project/PyQt6/#files`.

   Os dois últimos são a fonte das partes GPL do pacote. ⛔ Tirá-los enquanto o instalador deles ainda se baixa: a licença pede que a fonte fique ao lado.

Uma biblioteca, o Python ou o solver noutra versão mudam o que a licença pede: a lista está em `THIRD_PARTY_NOTICES.txt`, e `tests/unit/test_pacote.py` cai quando ela não acompanha.
