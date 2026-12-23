"""Textos em português da malha do CFD e do solver que a gera (core/cfd/, execucao/, gui/tipos/malha_cfd.py). As mesmas chaves e
os mesmos campos de en_malha.py e es_malha.py; idiomas/__init__.py junta esta tabela à de pt.py.

O nome do solver só aparece na janela do ambiente e nos erros que mandam o usuário instalá-lo ou apontá-lo (a decisão D2)."""

TEXTOS: dict[str, str] = {
    "ui.acao.ambiente_cfd": "Ambiente de CFD…",
    # ---- a página Malha ----
    "ui.cfd.aba.malha": "Malha",
    "ui.cfd.malha.grupo.parede": "Junto à parede",
    "ui.cfd.malha.y_mais": "y⁺ da primeira célula:",
    "ui.cfd.malha.h1": "Altura da primeira célula:",
    "ui.cfd.malha.crescimento": "Razão de crescimento:",
    "ui.cfd.malha.camadas": "Número de camadas:",
    "ui.cfd.malha.nota_parede": "O y⁺ é o do centro da primeira célula, com o atrito de um tubo liso e longo. Com a altura "
                                "informada, ele sai dela. A razão de crescimento é a maior entre duas células vizinhas. Sem a "
                                "marca \"informado\", as camadas vão até a célula chegar ao tamanho das do meio do tubo.",
    "ui.cfd.malha.grupo.tamanhos": "Tamanho das células",
    "ui.cfd.malha.tamanho_alvo": "Faces na parede do alvo:",
    "ui.cfd.malha.margem": "Malha fina além do alvo:",
    "ui.cfd.malha.tamanho_componentes": "Ao longo das outras curvas, tês e reduções:",
    "ui.cfd.malha.tamanho_tubo": "Ao longo do tubo reto e do riser:",
    "ui.cfd.malha.nota_tamanhos": "Os tamanhos são em diâmetros do tubo, D. Os valores iniciais são um ponto de partida: uma "
                                  "simulação só vale depois de comparada com a de outra malha, mais fina.",
    "ui.cfd.malha.sem_malha": "Sem malha",
    "ui.cfd.malha.sem_malha_motivo": "{nome}: {motivo}",
    "ui.cfd.malha.res.celulas": "Células da malha",
    "ui.cfd.malha.res.h1": "Altura da primeira célula [mm]",
    "ui.cfd.malha.res.y_mais": "y⁺ no centro da primeira célula [-]",
    "ui.cfd.malha.res.y_mais_estreito": "y⁺ dela no lugar mais estreito [-]",
    "ui.cfd.malha.res.sem_estimativa": "sem estimativa: o escoamento não é turbulento",
    "ui.cfd.malha.res.grao": "Altura da primeira célula, em diâmetros do grão [-]",
    "ui.cfd.malha.res.camadas": "Camadas junto à parede",
    "ui.cfd.malha.res.espessura": "Espessura das camadas [mm]",
    "ui.cfd.malha.res.volta": "Faces em volta do tubo",
    "ui.cfd.malha.res.ao_longo": "Células ao longo do tubo",
    "ui.cfd.malha.res.cega": "Células ao longo da perna cega",
    "ui.cfd.malha.res.faces_alvo": "Faces na parede do alvo",
    "ui.cfd.malha.res.lado_ao_longo": "Faces do alvo: maior lado ao longo do tubo [mm]",
    "ui.cfd.malha.res.lado_em_volta": "Faces do alvo: maior lado em volta do tubo [mm]",
    "ui.cfd.malha.res.memoria_gerar": "Memória estimada para gerar a malha [GB]",
    "ui.cfd.malha.res.memoria_resolver": "Memória estimada para simular o escoamento [GB]",
    # ---- a malha no disco ----
    "ui.cfd.sec.malha": "Malha prevista",
    "ui.cfd.sec.malha_disco": "Malha no disco",
    "ui.cfd.disco.situacao": "Malha no disco",
    "ui.cfd.disco.pasta": "Pasta da malha",
    "ui.cfd.disco.nao_gerada": "ainda não foi gerada",
    "ui.cfd.disco.atual": "pronta, gerada em {quando} com as entradas de agora ({solver})",
    "ui.cfd.disco.de_outras": "gerada em {quando} com outras entradas ({solver}): gere de novo para usar as de agora",
    "ui.cfd.disco.incompleta": "incompleta: a geração não chegou ao fim, ou falta um arquivo da malha",
    "ui.cfd.disco.ilegivel": "o registro da pasta não se lê: {motivo}",
    "ui.cfd.disco.sumiu": "a pasta guardada no projeto não existe mais",
    "ui.cfd.qual.celulas": "Células contadas pelo verificador",
    "ui.cfd.qual.nao_ortogonal": "Maior não ortogonalidade, até {maximo} [°]",
    "ui.cfd.qual.nao_ortogonal_media": "Não ortogonalidade média [°]",
    "ui.cfd.qual.distorcao": "Maior distorção, até {maximo} [-]",
    "ui.cfd.qual.aspecto": "Maior razão de aspecto, até {maximo} [-]",
    "ui.cfd.qual.volume_minimo": "Menor célula [m³]",
    "ui.cfd.qual.volume_total": "Volume da malha [m³]",
    # ---- a página Gerar ----
    "ui.cfd.aba.gerar": "Gerar",
    "ui.cfd.gerar.grupo.solver": "Solver",
    "ui.cfd.gerar.grupo.malha": "Malha desta análise",
    "ui.cfd.gerar.gerar": "Gerar malha",
    "ui.cfd.gerar.parar": "Parar",
    "ui.cfd.gerar.abrir_pasta": "Abrir pasta",
    "ui.cfd.gerar.pasta": "Pasta: {pasta}",
    "ui.cfd.gerar.pasta_nao_abriu": "A pasta {pasta} não abriu.",
    "ui.cfd.gerar.nota": "A malha é gerada em segundo plano: dá para fechar esta janela e continuar a trabalhar. O passo aparece "
                         "na barra de estado, e o resultado, no painel Mensagens. A malha anterior só sai quando a nova está "
                         "pronta e verificada.",
    "ui.cfd.gerar.sem_conta": "Calcule a análise para ver em que pé está a malha dela. Gerar malha também calcula.",
    "ui.cfd.gerar.sem_projeto": "O projeto ainda não tem arquivo. Gerar malha pergunta antes onde salvá-lo, porque a pasta da "
                                "malha depende dele.",
    "ui.cfd.gerar.ocupado": "Só um trabalho roda de cada vez, e agora é este: {nome}.",
    "ui.cfd.gerar.barra": "{nome}: passo {i} de {n}, {passo}",
    "ui.cfd.passo.escrever": "escrever os arquivos do caso",
    "ui.cfd.passo.blocos": "gerar os blocos",
    "ui.cfd.passo.pontos": "pôr os pontos no lugar",
    "ui.cfd.passo.verificar": "verificar a malha",
    "ui.cfd.passo.trocar": "guardar a malha",
    "ui.cfd.fechar_titulo": "Trabalho em andamento",
    "ui.cfd.fechar_texto": "{nome}: o trabalho ainda não acabou. Parar e fechar o programa?",
    # ---- a janela do ambiente ----
    "ui.cfd.amb.titulo": "Ambiente de CFD",
    "ui.cfd.amb.grupo.solver": "Solver",
    "ui.cfd.amb.nota_solver": "As malhas são geradas pelo OpenFOAM instalado neste computador, na distribuição de "
                              "www.openfoam.com (versões como a v2606). Ele não vem com o Erosion Rate.",
    "ui.cfd.amb.automatica": "Automático: a mais nova encontrada, {versao}",
    "ui.cfd.amb.nenhuma": "Automático: nenhuma encontrada",
    "ui.cfd.amb.sumiu": "não encontrada",
    "ui.cfd.amb.escolher": "Escolher a pasta do solver…",
    "ui.cfd.amb.procurar": "Procurar de novo",
    "ui.cfd.amb.usada": "{versao}, em {pasta}",
    "ui.cfd.amb.provada": "O programa foi provado com esta versão, a {versao}.",
    "ui.cfd.amb.nao_provada": "O programa foi provado com a {versao}, e não com esta versão: teste-a antes de usar.",
    "ui.cfd.amb.indices": "Índices de {n} bits. Com 32 bits, uma malha tem no máximo 178 milhões de células.",
    "ui.cfd.amb.mpi": "MS-MPI em {pasta}.",
    "ui.cfd.amb.sem_mpi": "O MS-MPI não foi encontrado. O solver não abre sem ele, nem sem cálculo em paralelo: instale-o com o "
                          "msmpisetup.exe da Microsoft.",
    "ui.cfd.amb.grupo.teste": "Teste",
    "ui.cfd.amb.nota_teste": "O teste gera e verifica uma malha pequena numa pasta temporária e simula nela {iteracoes} iterações, com "
                             "os mesmos passos de um caso de verdade.",
    "ui.cfd.amb.testar": "Testar o solver",
    "ui.cfd.amb.testando": "Testando…",
    "ui.cfd.amb.passou": "Teste aprovado: a {versao} gerou e verificou uma malha de {n} células e simulou nela o escoamento, em "
                          "{processos} processo(s).",
    "ui.cfd.amb.falhou": "O teste do solver falhou. {motivo}",
    "ui.cfd.amb.parou": "O teste do solver foi interrompido.",
    "ui.cfd.amb.prova": "Teste do solver {versao}",
    "ui.cfd.amb.grupo.pasta": "Pasta dos casos",
    "ui.cfd.amb.nota_pasta": "Cada projeto tem uma pasta com o nome dele e o final _cfd, e dentro dela uma pasta por análise. As "
                             "simulações ocupam muito espaço: escolha um disco com folga.",
    "ui.cfd.amb.outra_pasta": "Guardar noutra pasta, e não ao lado do arquivo do projeto",
    "ui.cfd.amb.escolher_pasta": "Escolher a pasta dos casos…",
    "ui.cfd.amb.sem_pasta": "Escolha a pasta dos casos ou tire a marca.",
    "ui.cfd.amb.ao_lado": "Ao lado do arquivo do projeto, quando ele for salvo.",
    "ui.cfd.amb.livre": "{pasta}: {livre} GB livres.",
    "ui.cfd.amb.pasta_ruim": "A pasta {pasta} não serve: {motivo}",
    "ui.cfd.amb.marca": "OpenFOAM® é marca registrada da OpenCFD Ltd. O Erosion Rate não é aprovado nem endossado por ela, nem "
                        "pela Keysight Technologies, que publica o OpenFOAM em www.openfoam.com.",
    # ---- o painel Mensagens ----
    "ui.log.cfd.gerando": "Malha de {nome}: começou a geração de {n} células, em {pasta}.",
    "ui.log.cfd.gerada": "Malha de {nome}: {n} células, geradas e verificadas, em {pasta}.",
    "ui.log.cfd.falhou": "Malha de {nome}: não foi gerada. {motivo}",
    "ui.log.cfd.parada": "Malha de {nome}: geração interrompida. A anterior, se existia, continua como estava.",
    "ui.log.cfd.outra_versao": "O solver em uso é a {versao}, e o programa foi provado com a {provada}.",
    "ui.log.cfd.guardada": "A pasta da malha anterior tinha arquivos que não são do programa. Ela foi guardada em {pasta}.",
    "ui.log.cfd.anterior": "A malha anterior desta análise continua em {pasta}. Apague a pasta se não precisar mais dela.",
    "ui.log.cfd.pasta_fica": "A malha de {nome} continua no disco, em {pasta}. O programa não a apaga.",
    # ---- os desenhos ----
    "ui.des.cfd.malha_corte": "Malha: corte pelo eixo",
    "ui.des.cfd.malha_secao": "Malha: seção",
    "ui.des.cfd.malha_3d": "Malha: parede em 3D",
    "ui.des.titulo_cfd_malha_corte": "Malha em volta do alvo, cortada pelo eixo. Alvo: {alvo}",
    "ui.des.titulo_cfd_malha_secao":"Seção da malha no meio do alvo. Alvo: {alvo}",
    "ui.des.titulo_cfd_malha_3d": "Malha na parede em 3D. Alvo: {alvo}",
    "des.cfd.extradorso": "lado de fora da curva",
    "des.cfd.ramal": "lado do ramal",
    "des.leg.cfd.h1": "Altura da primeira célula",
    "des.leg.cfd.y_mais": "y⁺ no centro da primeira célula",
    "des.leg.cfd.y_mais_estreito": "y⁺ dela no lugar mais estreito",
    "des.leg.cfd.camadas": "Camadas junto à parede",
    "des.leg.cfd.espessura": "Espessura das camadas",
    "des.leg.cfd.volta": "Faces em volta do tubo",
    "des.leg.cfd.ao_longo": "Células ao longo do tubo",
    "des.leg.cfd.celulas": "Células da malha",
    "des.leg.cfd.desenhado": "Comprimento desenhado, ao longo da linha de centro",
    "des.nota.cfd_malha_corte": "Em escala, num plano que passa pelo eixo do tubo e por uma linha da malha: o do tê ou o da curva "
                                "do alvo ou, num alvo reto, o de simetria da malha. Vermelho: a parede do alvo. Aproxime com a "
                                "roda para ver as camadas junto à parede.",
    "des.nota.cfd_malha_esticada": "A linha de centro do alvo não cabe num plano que passe por uma linha da malha: ela aparece "
                                   "esticada, com a curva reta e os dois lados do mesmo comprimento. Vermelho: a parede do alvo.",
    "des.nota.cfd_malha_secao": "Em escala, vista no sentido do escoamento.",
    "des.nota.cfd_malha_prevista": "É a malha das entradas de agora, calculada: ela aparece aqui antes de ser gerada.",
    "des3d.nota.cfd_malha": "As faces da malha na parede do tubo e na primeira seção do desenho.",
    "des3d.nota.cfd_malha_alvo": "Amarelo: a parede do alvo.",
    "des3d.nota.cfd_malha_parte": "A malha é grande demais para aparecer inteira: o desenho mostra {desenhado} m dos {total} m, "
                                  "em volta do alvo.",
    "ui.des3d.ajuda_malha": "Arraste para girar; Ctrl + arrastar, ou arrastar com o botão do meio, para mover; a roda aproxima e "
                            "afasta. Ajustar à vista volta ao alvo.",
    # ---- os avisos ----
    "aviso.cfd.sem_malha": "Esta geometria não tem malha. {motivo} O corte e os comprimentos continuam valendo.",
    "aviso.cfd.malha_aspecto_volta": "As faces da parede medem até {face} mm em volta do tubo, {razao} vezes a altura da primeira "
                                     "célula, e o verificador não acusa isso. Acima de {maximo} vezes o resultado pode não ser "
                                     "físico: diminua as faces do alvo ou aumente a primeira célula.",
    "aviso.cfd.malha_aspecto": "As células foram encurtadas ao longo do tubo: na parede, elas têm no máximo {maior} mm, {razao} "
                               "vezes a altura da primeira. Mais compridas, o verificador do solver reprovaria a malha.",
    "aviso.cfd.malha_64_bits": "A malha tem {n} milhões de células: ela só abre num solver com índices de 64 bits.",
    "aviso.cfd.malha_simetria": "As curvas do corte não estão todas no mesmo plano: a malha é simétrica em relação ao plano da "
                                "curva do alvo e fica girada até {angulo}° em relação ao de outra.",
    "aviso.cfd.malha_simetria_te": "Um tê e uma curva do corte não estão no mesmo plano: a malha é simétrica em relação ao plano do "
                                   "tê e fica girada até {angulo}° em relação ao da curva.",
    "aviso.cfd.malha_lisa":"A malha é a de um furo liso com o diâmetro interno D: as ondas da carcaça do duto flexível não estão "
                            "nela.",
    "aviso.cfd.malha_re_alto": "O número de Reynolds ({re}) passa de {maximo}, o maior dos ensaios da correlação de atrito: o y⁺ "
                               "é uma extrapolação.",
    "aviso.cfd.malha_sem_log": "Neste escoamento a região logarítmica acaba em y⁺ = {teto}, antes de {minimo}, onde ela começa: "
                               "nenhuma primeira célula serve à lei de parede.",
    "aviso.cfd.malha_y_baixo": "O y⁺ da primeira célula ({valor}) é menor que {minimo}: ela fica antes da região logarítmica, "
                               "onde a lei de parede não vale.",
    "aviso.cfd.malha_y_alto": "O y⁺ da primeira célula ({valor}) passa de {teto}: no lugar mais estreito a região logarítmica acaba "
                              "antes dela, e a lei de parede não vale.",
    "aviso.cfd.malha_grao_sem_y": "A primeira célula ({h} µm) e o grão ({d} µm) são da mesma ordem de grandeza: a razão é {razao}. "
                                  "Com isso o resultado pode não ser físico. Compare malhas com alturas diferentes.",
    "aviso.cfd.malha_grao": "A primeira célula ({h} µm) e o grão ({d} µm) são da mesma ordem de grandeza: a razão é {razao}. Com "
                            "isso o resultado pode não ser físico. A célula sai dessa faixa com y⁺ acima de {acima} ou abaixo de "
                            "{abaixo}. Compare malhas com alturas diferentes.",
    "aviso.cfd.malha_grao_sem_teto": "A primeira célula ({h} µm) e o grão ({d} µm) são da mesma ordem de grandeza: a razão é "
                                     "{razao}. Com isso o resultado pode não ser físico. A célula só sairia dessa faixa com y⁺ "
                                     "acima de {acima}, além do fim da região logarítmica ({teto}), ou abaixo de {abaixo}. "
                                     "Compare malhas com alturas diferentes.",
    # ---- os erros da malha ----
    "erro.cfd.malha_peca": "{componente}: a malha ainda não sabe fazer este componente.",
    "erro.cfd.malha_te_perto": "O tê não tem espaço para a malha dele: faltam {falta} m de tubo entre a boca do ramal e o que vem "
                               "antes ou depois.",
    "erro.cfd.malha_te_perto_no": "O tê do nó {n} não tem espaço para a malha dele: faltam {falta} m de tubo entre a boca do ramal "
                                  "e o que vem antes ou depois.",
    "erro.cfd.malha_tes_girados": "O tê do nó {n} sai {angulo}° fora das linhas da malha: em volta do tubo, os ramais de dois tês "
                                  "do mesmo corte têm de estar a um múltiplo de 90° um do outro. Com comprimentos menores a "
                                  "montante ou a jusante, talvez só um deles fique no corte.",
    "erro.cfd.malha_te_angulo": "No tê do nó {n}, a direção muda {angulo}°: a malha de um tê vai de {minimo}° a {maximo}°.",
    "erro.cfd.malha_aspecto_fundo": "No fundo da perna cega do tê, as células teriam razão de aspecto de {valor}, acima de "
                                    "{maximo}, o limite do verificador do solver: aumente a primeira célula ou diminua as faces "
                                    "do alvo.",
    "erro.cfd.malha_camadas":"{n} camada(s) com esta primeira célula e esta razão de crescimento ocupam {espessura} mm, e cabem "
                              "{maximo} mm.",
    "erro.cfd.malha_h1": "A primeira célula ({h} mm) não cabe nos {maximo} mm que as camadas podem ocupar: diminua o y⁺ ou a "
                         "altura.",
    "erro.cfd.malha_estacoes": "A malha teria {n} células ao longo do tubo, mais que {maximo}: aumente os tamanhos.",
    "erro.cfd.malha_re_baixo": "O número de Reynolds ({re}) é menor que {minimo}: o escoamento não é turbulento, e a altura da "
                               "primeira célula não sai do y⁺. Informe a altura.",
    "erro.cfd.malha_outra": "A malha gerada não é a prevista: o verificador contou {celulas} células, e o programa previu "
                            "{previstas}; ou os pontos e as faces das paredes diferem.",
    "erro.cfd.malha_reprovada": "O verificador do solver reprovou a malha: {motivo}",
    "erro.cfd.malha_volume": "O volume da malha gerada ({valor} m³) não é o previsto ({previsto} m³).",
    "erro.cfd.malha_nao_ortogonal": "A malha gerada tem não ortogonalidade de até {valor}°, acima do limite de {maximo}°.",
    "erro.cfd.malha_aspecto": "A malha gerada tem razão de aspecto de até {valor}, acima do limite de {maximo}.",
    "erro.cfd.malha_distorcao": "A malha gerada tem distorção de até {valor}, acima do limite de {maximo}.",
    # ---- os erros do solver e do disco ----
    "erro.cfd.sem_instalacao": "Nenhuma instalação do OpenFOAM foi encontrada neste computador. Instale-o ou aponte a pasta dele "
                               "em Ferramentas → Ambiente de CFD…",
    "erro.cfd.sem_instalacao_em": "A pasta {pasta} não tem uma instalação do OpenFOAM que o programa use: a de www.openfoam.com, "
                                  "de precisão dupla. Aponte outra em Ferramentas → Ambiente de CFD…",
    "erro.cfd.sem_bash": "O bash não foi encontrado, e o solver precisa dele no Linux.",
    "erro.cfd.bashrc": "O arquivo etc/bashrc do solver em {pasta} não montou o ambiente: {motivo}",
    "erro.cfd.espaco": "O solver em {pasta} não aceita espaços nos caminhos, e o arquivo etc/controlDict dele não tem a chave que "
                       "os permite: use pastas sem espaço no nome.",
    "erro.cfd.nao_abre": "O programa {utilitario} do solver não abriu: {motivo}",
    "erro.cfd.falta_dll": "O programa {utilitario} do solver não abriu porque falta uma DLL, quase sempre a do MS-MPI. Veja "
                          "Ferramentas → Ambiente de CFD…",
    "erro.cfd.passo": "O programa {utilitario} do solver parou com o código {codigo}. O texto inteiro está em {log}, e acaba "
                      "assim:\n{final}",
    "erro.cfd.arquivo_do_solver": "O arquivo {arquivo} do solver não é o que o programa espera: {motivo}",
    "erro.cfd.pasta_alheia": "A pasta {pasta} tem arquivos que não são do programa, e ele não escreve nela. Mude a pasta dos "
                             "casos ou tire esses arquivos de lá.",
    "erro.cfd.indices_32": "A malha tem {n} milhões de células, e o solver instalado, com índices de 32 bits, não a abre.",
    "erro.cfd.disco": "Não se conseguiu ler ou gravar em {pasta}: {motivo}",
    "erro.cfd.memoria": "Faltou memória para pôr os pontos de uma malha de {n} milhões de células.",
    "erro.cfd.inesperado": "O programa falhou neste trabalho: {motivo}",
}
