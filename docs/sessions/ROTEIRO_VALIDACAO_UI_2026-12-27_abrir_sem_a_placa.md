# Roteiro de validação pela tela — 2026-12-27, o programa que não abria no segundo computador (D-2026-12-27-5)

O que entrou: a versão 1.0.1, que abre mesmo quando o driver da placa de vídeo tem defeito. Nenhum número muda. Este roteiro faz-se ANTES de juntar o pull request e de publicar, com o instalador que vem na conversa; o resultado pode ir numa mensagem.

## 1 · No segundo computador, com a placa Intel

É a prova que falta. Hoje o programa abre ali porque escolheu a NVIDIA para ele; o teste é sem essa escolha.

1. No Painel de Controle da NVIDIA, em **Gerenciar as configurações em 3D → Configurações do programa**, escolha o Erosion Rate e volte a deixar o processador gráfico na configuração global (ou retire o programa da lista). Aplique.
2. Instale o `ErosionRate-1.0.1-windows-x64-setup.exe` por cima do que lá está.
3. Abra o Erosion Rate pelo menu Iniciar. Na primeira vez ele leva alguns segundos a mais.

- [ ] A janela abre.
- [ ] No painel **Messages**, veja se há uma linha sobre a vista 3D. Se houver, mande-a: ela diz quem desenha e o código da falha. Se não houver, a placa passou no teste.
- [ ] **File → Open example project**: escolha a rota e, na aba Model, a vista 3D. Ela desenha os tubos.
- [ ] Feche e abra outra vez: agora sem a espera da primeira.
- [ ] **Help → About** diz **Version 1.0.1**.

## 2 · As 4 leituras, para você confirmar (hoje W5; o texto inteiro em `docs/DECISOES.md`, D-2026-12-27-5)

- [ ] 1. O teste da placa faz-se só quando é preciso: na primeira vez, quando a placa, o driver ou a versão mudam, e quando da última vez a janela não chegou a abrir. **Confirmo**?
- [ ] 2. Quem escolhe entre a placa e o processador é o programa, sem uma opção na tela. **Confirmo**?
- [ ] 3. O executável sai sem o Control Flow Guard, como o Python oficial. **Confirmo**?
- [ ] 4. As contas não mudam. **Confirmo**?
