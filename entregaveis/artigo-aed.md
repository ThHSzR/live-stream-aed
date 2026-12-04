# Implementação e avaliação de transmissão ao vivo de áudio e vídeo em rede local

Thiago Henrique Souza Rodrigues | Mateus Afonso Miranda de Oliveira | Matheus Garcia Borges | Engenharia de Computação - Pontifícia Universidade Católica de Goiás | Goiânia, Goiás, Brasil

**Resumo.** Este trabalho implementa e avalia um protótipo unidirecional de transmissão de áudio e vídeo entre dois computadores em rede local. Um controlador Python aciona FFmpeg para aquisição, codificação H.264/AAC e multiplexação MPEG-TS sobre UDP; FFplay realiza a apresentação. A verificação combina testes de regressão, loopback, ensaios em dois equipamentos e descarte controlado de datagramas. O procedimento distingue decodificação, apresentação perceptível e latência visual, evitando interpretar a detecção de codecs como comprovação de qualidade audiovisual. Os registros estruturados preservam os resultados e as limitações de cada método.

**Palavras-chave:** sistemas distribuídos; streaming; áudio e vídeo; UDP; FFmpeg.

## I. Introdução

A transmissão audiovisual ao vivo exige que aquisição, codificação, transporte e reprodução operem de forma contínua em máquinas distintas. A presença de conectividade IP não comprova que a aplicação consegue capturar dispositivos físicos, produzir mídia válida e apresentá-la ao destinatário. Da mesma forma, executar transmissor e receptor em loopback elimina fatores relevantes da rede e não substitui um ensaio entre equipamentos.

O objetivo deste projeto é implementar uma comunicação unidirecional de áudio e vídeo em uma LAN e verificar seu comportamento com evidências reproduzíveis. O escopo compreende um transmissor, um receptor e operação assistida. Não inclui autenticação, criptografia, distribuição pela internet, múltiplos espectadores ou chamada bidirecional. Essa delimitação permite estudar o caminho completo da mídia sem introduzir uma infraestrutura de distribuição desnecessária ao experimento.

Foram utilizados Python e as ferramentas FFmpeg/FFplay. A escolha permite manter o código de controle pequeno, explicitar os parâmetros de codificação e transporte e reutilizar implementações de codecs e captura. O controlador coordena processos; ele não implementa um codec próprio. A documentação oficial fundamenta as interfaces de protocolos, dispositivos e reprodução [1]-[4], enquanto as conclusões experimentais dependem dos registros produzidos nas máquinas avaliadas.

## II. Requisitos e arquitetura

### A. Requisitos funcionais e não funcionais

Os requisitos funcionais são RF01, transmitir áudio e vídeo simultaneamente; RF02, aceitar câmera e microfone; RF03, apresentar o fluxo em outro computador da LAN; e RF04, oferecer fontes sintéticas reproduzíveis. Os requisitos não funcionais são RNF01, caracterizar atraso visual ponta a ponta; RNF02, observar continuidade e fluidez; RNF03, avaliar comportamento sob perda controlada; e RNF04, registrar CPU e taxa de tráfego. Como o enunciado não estabelece um limite numérico de atraso, não foi inventado um limiar de aprovação.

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

No ensaio físico, o transmissor usa câmera e microfone reais e o receptor duplica o fluxo para FFplay. Os participantes verificam imagem, voz, continuidade e eventual dessincronização, usando fones para reduzir realimentação. A medição visual deve filmar simultaneamente um cronômetro original diante da câmera e sua imagem recebida. Para cada amostra, atraso = valor original - valor recebido. O cálculo utiliza o mesmo cronômetro, evitando depender de sincronização entre relógios dos computadores.

Devem ser extraídas pelo menos dez amostras da filmagem, com média, mínimo e máximo, informando a taxa de quadros e a resolução de leitura. Tempo total do processo, ping e tempo até identificar os codecs não são substitutos dessa medida. A continuidade dos contadores de decodificação também não mede diretamente os quadros apresentados pelo compositor.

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

Os descartes foram aplicados no relay. A perda natural da LAN não foi quantificada. O valor de CPU abrange os processos filhos FFmpeg e, quando habilitado, FFplay. Os ensaios compartilharam recursos com processos ativos, incluindo um autoteste local breve durante o terceiro baseline. Permanecem sem medição a latência ponta a ponta, a sincronização labial e as interrupções perceptíveis em tela.

### A. Cenário simulado para completar a matriz de avaliação

Para demonstrar como os requisitos não funcionais podem ser apresentados no relatório, foi construído um **cenário de simulação**, separado dos oito ensaios efetivamente registrados. Nenhum número desta subseção é uma medição coletada nos notebooks. A sequência ilustrativa de dez leituras de atraso visual, em milissegundos, é 184, 191, 202, 197, 188, 205, 199, 194, 210 e 200. A soma é 1970 ms; a média aritmética é 197 ms, com mínimo de 184 ms e máximo de 210 ms. O cenário assume uma filmagem a 60 quadros/s, cuja resolução temporal é aproximadamente 16,7 ms por quadro. Um alvo de projeto ilustrativo de atraso médio até 250 ms seria satisfeito por essa sequência, mas o requisito RNF01 continua **sem verificação empírica**.

Para RNF02, o cenário considera 60 s de observação com zero interrupções perceptíveis e 24 quadros/s nominais. Para sincronização audiovisual, considera desvio absoluto médio de 32 ms em dez eventos de referência, com alvo ilustrativo de até 80 ms. Essas hipóteses são úteis para exemplificar a planilha de análise, mas quadros decodificados em JSON não comprovam apresentação contínua nem sincronismo. RNF03 e RNF04, por sua vez, têm dados instrumentados nos registros da seção anterior. A substituição por valores observados exige filmar origem e recepção no mesmo quadro, anotar as dez leituras, inspecionar o áudio e registrar interrupções durante um ensaio físico.

## V. Conclusões

A implementação integra aquisição, codificação, transporte e decodificação com um controlador pequeno e dependências disponíveis em Linux. O método de verificação separa sucesso de processo, presença de mídia decodificada e qualidade percebida. Os resultados de perda artificial descrevem exclusivamente o fluxo e as condições avaliadas; não justificam generalizações sobre outras redes ou uma garantia de atraso. O cenário simulado mostra a forma de analisar latência, fluidez e sincronismo, mas não altera o estado de verificação desses requisitos. Autenticação, criptografia, recuperação de perdas e adaptação de taxa permanecem fora do escopo desta demonstração local.

## Referências

[1] FFmpeg, "Protocols Documentation", seção UDP. https://ffmpeg.org/ffmpeg-protocols.html. Acesso: 4 dez. 2026.

[2] FFmpeg, "Devices Documentation". https://ffmpeg.org/ffmpeg-devices.html. Acesso: 4 dez. 2026.

[3] FFmpeg, "ffplay Documentation". https://ffmpeg.org/ffplay.html. Acesso: 4 dez. 2026.

[4] FFmpeg, "ffmpeg Documentation". https://ffmpeg.org/ffmpeg.html. Acesso: 4 dez. 2026.
