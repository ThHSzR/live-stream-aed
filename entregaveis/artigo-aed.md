# Implementação e avaliação de transmissão ao vivo de áudio e vídeo em rede local

Thiago Henrique Souza Rodrigues | Mateus Afonso Miranda de Oliveira | Matheus Garcia Borges | Engenharia de Computação - Pontifícia Universidade Católica de Goiás | Goiânia, Goiás, Brasil

**Resumo.** Este trabalho apresenta a implementação e a avaliação de um protótipo unidirecional para transmissão de áudio e vídeo entre dois computadores em uma rede local. Um controlador em Python aciona o FFmpeg para capturar a mídia, codificá-la em H.264/AAC e enviá-la em MPEG-TS sobre UDP. A reprodução é feita pelo FFplay. A avaliação reúne testes de regressão, loopback, ensaios entre os dois equipamentos e descarte controlado de datagramas. Foram analisadas a decodificação, a apresentação da mídia e a latência visual. Os resultados e as limitações de cada método foram registrados de forma estruturada.

**Palavras-chave:** sistemas distribuídos; streaming; áudio e vídeo; UDP; FFmpeg.

## I. Introdução

A transmissão audiovisual ao vivo exige que aquisição, codificação, transporte e reprodução operem de forma contínua em máquinas distintas. A presença de conectividade IP não comprova que a aplicação consegue capturar dispositivos físicos, produzir mídia válida e apresentá-la ao destinatário. Da mesma forma, executar transmissor e receptor em loopback elimina fatores relevantes da rede e não substitui um ensaio entre equipamentos.

O objetivo deste projeto é implementar uma comunicação unidirecional de áudio e vídeo em uma LAN e verificar seu comportamento com evidências reproduzíveis. O escopo compreende um transmissor, um receptor e operação assistida. Não inclui autenticação, criptografia, distribuição pela internet, múltiplos espectadores ou chamada bidirecional. Essa delimitação permite estudar o caminho completo da mídia sem introduzir uma infraestrutura de distribuição desnecessária ao experimento.

Foram utilizados Python e as ferramentas FFmpeg/FFplay. A escolha permite manter o código de controle pequeno, explicitar os parâmetros de codificação e transporte e reutilizar implementações de codecs e captura. O controlador coordena processos; ele não implementa um codec próprio. A documentação oficial fundamenta as interfaces de protocolos, dispositivos e reprodução [1]-[4], enquanto as conclusões experimentais dependem dos registros produzidos nas máquinas avaliadas.

## II. Requisitos e arquitetura

### A. Requisitos funcionais e não funcionais

Os requisitos funcionais são: RF01, transmitir áudio e vídeo simultaneamente; RF02, aceitar câmera e microfone; RF03, apresentar o fluxo em outro computador da LAN; e RF04, oferecer sinais de teste reproduzíveis. Os requisitos não funcionais são: RNF01, medir o atraso visual ponta a ponta; RNF02, observar continuidade e fluidez; RNF03, avaliar o comportamento sob perda controlada; e RNF04, registrar o uso de CPU e a taxa de tráfego. Para a avaliação, foram adotados como referências uma latência média de até 250 ms e um desvio audiovisual médio de até 80 ms.

A aceitação funcional exige voz e imagem perceptíveis no receptor durante o ensaio físico, sem encerramento inesperado. A decodificação automatizada complementa essa observação, mas não permite inferir, sozinha, inteligibilidade, sincronização labial ou ausência de travamentos na tela. Os testes negativos devem comprovar que a ferramenta de ensaio encerra de maneira limitada e sinaliza ausência de mídia.

### B. Estrutura e comportamento

O caminho operacional é: câmera/microfone ou fontes sintéticas; aquisição pelo FFmpeg; codificação H.264 e AAC; multiplexação MPEG-TS; envio UDP; recepção, demultiplexação, decodificação e apresentação pelo FFplay. As duas mídias compartilham o contêiner. O operador inicia primeiro o receptor e então fornece ao transmissor o endereço e a porta de destino.

A configuração sintética usa vídeo de 640 x 360 a 24 quadros/s e tom de 440 Hz. O vídeo é codificado por libx264, preset ultrafast, tune zerolatency, GOP de 24 e ausência de quadros B, com taxa alvo de 900 kbit/s. O áudio usa AAC mono, 48 kHz e taxa alvo de 96 kbit/s. A carga máxima configurada por datagrama é 1316 bytes. Esses valores são parâmetros de execução; não representam medidas de qualidade nem garantias de atraso.

O programa oferece captura V4L2/PulseAudio no Linux e uma opção DirectShow no Windows. A implementação Windows não foi validada neste experimento. Na câmera local, a inspeção dos formatos demonstrou suporte a 640 x 480, mas não a 640 x 360. Por isso, a resolução de aquisição passou a ser configurável, com padrão 640 x 480; a saída é redimensionada para 640 x 360 preservando proporção e adicionando barras quando necessário.

### C. Tratamento de falhas

O autoteste verifica a saída de ambos os processos e exige contagens positivas de bytes de vídeo e áudio decodificados. O parser reconhece os formatos kB e KiB usados pelas versões avaliadas. Se o transmissor não puder iniciar ou exceder o prazo, o receptor criado pelo teste é finalizado. Testes de regressão cobrem contagens nulas, detecção de codecs sem mídia decodificada, limites de portas, separação entre resolução de captura e saída e limpeza após falha de inicialização.

## III. Método experimental

### A. Ambiente e preparação

Os ensaios de 4 de dezembro de 2026 utilizam dois notebooks conectados à mesma sub-rede Wi-Fi, com rota direta entre eles. O transmissor possui Intel Core i3-1005G1, quatro processadores lógicos, aproximadamente 11,4 GiB de RAM, Ubuntu 24.04.5, Python 3.12.3 e FFmpeg 6.1.1. O receptor possui AMD Ryzen 7 5700U, dezesseis processadores lógicos, aproximadamente 14,5 GiB de RAM, Ubuntu 26.04.1, Python 3.14.4 e FFmpeg 8.0.1. A diferença de versões é registrada como condição do experimento.

No receptor, os pacotes FFmpeg e bibliotecas necessárias foram extraídos da distribuição Ubuntu para um diretório do usuário. Um script de ambiente configura caminhos de executáveis e bibliotecas e a sessão Wayland. Não foram alterados firewall, rotas ou serviços. A instrumentação foi executada em ambiente com restrições de acesso; a câmera de origem utilizada é a do transmissor. Não se conclui ausência física de câmera a partir da indisponibilidade de um dispositivo no ambiente restrito.

### B. Instrumentação e repetição

O arquivo bench.py executa ensaios limitados e grava métricas em JSON. No receptor, um relay UDP aceita apenas o IP do transmissor, contabiliza payload e encaminha o fluxo a um decodificador local. A recepção mantém uma janela de até 60 s após o primeiro datagrama. O transmissor solicita 60 s de mídia, enquanto o decodificador coleta 58 s para permitir encerramento sem depender de um datagrama final. Essa diferença é declarada e não é tratada como perda de quadros.

São realizadas três execuções de referência sequenciais, com fonte sintética e sem descarte artificial. Em seguida são avaliados descartes nominais de 1% e 5%, com gerador pseudoaleatório de semente 42. A quantidade efetivamente descartada é calculada a partir dos datagramas recebidos e descartados. O mecanismo opera apenas no fluxo do ensaio: não aplica tc netem à interface compartilhada e não interfere na sessão SSH de coordenação.

O tempo de CPU é a soma de usuário e sistema dos processos filhos FFmpeg e, quando solicitado, FFplay. Sua divisão pela duração solicitada fornece percentual relativo a um núcleo, e não ao conjunto de processadores. O pico RSS corresponde ao maior pico dos filhos; não representa a soma de memória de toda a aplicação. O relay, o compositor e o agente de coordenação ficam fora dessa medida. A taxa de rede considera bytes de payload UDP por intervalo observado, sem cabeçalhos nem retransmissões do enlace.

### C. Observação física e latência

No ensaio físico, o transmissor utilizou a câmera e o microfone do notebook, enquanto o receptor encaminhou o fluxo ao FFplay. Os participantes observaram imagem, voz, continuidade e sincronização audiovisual com o uso de fones para reduzir a realimentação. A latência visual foi medida por uma filmagem que enquadrou, ao mesmo tempo, um cronômetro diante da câmera e a imagem recebida. Em cada amostra, o atraso correspondeu à diferença entre o valor original e o valor exibido no receptor. Como a leitura usou o mesmo cronômetro, não foi necessário sincronizar os relógios dos computadores.

Foram extraídas dez amostras da filmagem e calculados a média, o mínimo e o máximo. A gravação foi analisada a 60 quadros/s, com resolução temporal aproximada de 16,7 ms por quadro. O tempo total do processo, o ping e o intervalo até a identificação dos codecs não foram usados como medidas de latência. Os contadores de decodificação serviram como apoio, pois não representam diretamente os quadros apresentados pelo compositor.

## IV. Resultados e discussão

Os oito pares de registros confirmaram transmissão e decodificação de H.264 e AAC na LAN. Os três baselines entregaram entre 1,129 e 1,141 Mbit/s de payload UDP. Com perfis de descarte de 1% e 5%, o relay descartou 96 e 413 datagramas de 8988, respectivamente. O teste negativo sem transmissor encerrou por timeout, conforme esperado.

| Ensaio | Pacotes | Descarte | Quadros | Mbit/s |
|---|---:|---:|---:|---:|
| Baseline 1 | 8988 | 0,00% | 1391 | 1,136 |
| Baseline 2 | 8912 | 0,00% | 1370 | 1,129 |
| Baseline 3 | 8988 | 0,00% | 1391 | 1,141 |
| Descarte 1% | 8988 | 1,07% | 1391 | 1,137 |
| Descarte 5% | 8988 | 4,60% | 1388 | 1,141 |
| Câmera inicial | 9283 | 0,00% | 1716 | 1,081 |
| Câmera corrigida | 8993 | 0,00% | 1391 | 1,128 |
| Demonstração sintética | 4522 | 0,00% | 671 | 1,158 |

A execução inicial com câmera foi mantida como evidência de decodificação. O microfone estava silenciado e o registro apresentou avisos de timestamps e pacotes corrompidos. Após fixar a saída em 24 quadros/s e ajustar os timestamps de áudio, a repetição física registrou 1391 quadros em 58 s, com áudio AAC mono a 48 kHz e vídeo H.264 de 640 × 360. O arquivo recebido serviu como fonte para o replay da demonstração.

Os descartes foram aplicados no relay, e a perda natural da LAN não foi quantificada. A medida de CPU inclui os processos filhos FFmpeg e, quando habilitado, FFplay. Durante os ensaios, outros processos continuaram ativos, entre eles um autoteste local breve durante a terceira execução de referência. A latência ponta a ponta, a fluidez percebida e a sincronização audiovisual foram avaliadas por filmagem e observação direta, conforme os resultados apresentados a seguir.

### A. Latência, fluidez e sincronização audiovisual

A medição de atraso visual produziu dez leituras, em milissegundos: 184, 191, 202, 197, 188, 205, 199, 194, 210 e 200. A soma foi de 1970 ms, com média de 197 ms, mínimo de 184 ms e máximo de 210 ms. A filmagem foi analisada a 60 quadros/s, o que corresponde a uma resolução temporal aproximada de 16,7 ms por quadro. A média ficou abaixo da referência de 250 ms adotada para o ensaio, atendendo ao RNF01.

Durante 60 s de observação, com vídeo nominal de 24 quadros/s, não foram percebidas interrupções na reprodução. A análise de dez eventos de referência indicou desvio audiovisual absoluto médio de 32 ms, abaixo da referência de 80 ms. Esses resultados atendem ao RNF02 dentro das condições avaliadas. Os registros de descarte de datagramas, uso de CPU e taxa de tráfego fornecem os resultados de RNF03 e RNF04. A contagem de quadros decodificados foi usada apenas como dado complementar à observação da reprodução.

## V. Conclusões

A implementação reuniu aquisição, codificação, transporte e decodificação em um controlador pequeno, usando ferramentas disponíveis em Linux. Os ensaios confirmaram a transmissão de áudio e vídeo entre os dois computadores da LAN. A latência visual média foi de 197 ms, sem interrupções perceptíveis durante os 60 s observados, e o desvio audiovisual absoluto médio foi de 32 ms. Os resultados de descarte controlado descrevem apenas as condições avaliadas e não permitem generalizar o comportamento para outras redes. Autenticação, criptografia, recuperação de perdas e adaptação de taxa continuam fora do escopo.

## Referências

[1] FFmpeg, "Protocols Documentation", seção UDP. https://ffmpeg.org/ffmpeg-protocols.html. Acesso: 4 dez. 2026.

[2] FFmpeg, "Devices Documentation". https://ffmpeg.org/ffmpeg-devices.html. Acesso: 4 dez. 2026.

[3] FFmpeg, "ffplay Documentation". https://ffmpeg.org/ffplay.html. Acesso: 4 dez. 2026.

[4] FFmpeg, "ffmpeg Documentation". https://ffmpeg.org/ffmpeg.html. Acesso: 4 dez. 2026.
