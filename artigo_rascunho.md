> Rascunho histórico. Os resultados consolidados estão em [RESULTADOS.md](RESULTADOS.md). Consulte também o [artigo final](entregaveis/artigo-aed.md).

# Projeto e implementação de um protótipo para transmissão ao vivo de áudio e vídeo em rede local

**Autores:** [nomes dos integrantes]  
**Instituição:** PUC Goiás — Engenharia de Computação  
**Formato final:** IEEE ou SBC, no máximo seis páginas. Este é um rascunho de conteúdo, ainda não diagramado para submissão.

## Resumo

Este trabalho apresenta o projeto inicial de um protótipo unidirecional para transmissão ao vivo de áudio e vídeo entre dois computadores de uma rede local. A aplicação usa FFmpeg para capturar fontes reais ou sintéticas, codificar vídeo em H.264 e áudio em AAC e transportá-los em MPEG-TS sobre UDP. O receptor usa FFplay para decodificar e reproduzir o fluxo. Um teste automatizado em loopback verificou a detecção e decodificação de ambas as mídias; testes entre computadores, de atraso e de consumo de recursos ainda serão executados. O estudo delimita requisitos, procedimento experimental e limitações para a avaliação posterior.

**Palavras-chave:** transmissão ao vivo; áudio e vídeo; UDP; FFmpeg; rede local.

## I. Introdução

Uma transmissão em tempo real combina aquisição, compressão, transporte, decodificação e apresentação de mídia. A atividade proposta solicita requisitos, descrição estrutural e comportamental, implementação e verificação, com atenção aos requisitos não funcionais. Foi escolhido um cenário de demonstração unidirecional entre dois computadores na mesma LAN. FFmpeg foi escolhido por disponibilizar captura, codificação e transporte em linha de comando; FFplay fornece a reprodução. A documentação dos protocolos e dispositivos utilizados está nas referências [1]–[3]. O objetivo é verificar se o protótipo entrega vídeo e áudio e produzir medidas reproduzíveis de desempenho, sem pressupor que o teste em uma máquina equivale a um teste de rede.

## II. Materiais e Métodos

### A. Requisitos e arquitetura

RF01: transmitir áudio e vídeo simultaneamente; RF02: aceitar câmera e microfone; RF03: reproduzir em outro computador da LAN; RF04: oferecer fonte sintética. RNF01: caracterizar atraso ponta a ponta; RNF02: registrar fluidez e interrupções; RNF03: avaliar comportamento sob perda controlada; RNF04: registrar CPU e tráfego. O transmissor captura duas fontes, codifica H.264 e AAC, multiplexa MPEG-TS e envia via UDP. O receptor recebe o fluxo e reproduz ambas as mídias. O código e a matriz de rastreabilidade estão no pacote do projeto.

### B. Implementação

O controlador `stream.py`, escrito em Python, monta os comandos dos subprocessos. Uma fonte `testsrc2` produz vídeo a 640 × 360 e 24 quadros/s; a fonte `sine` produz áudio de 440 Hz e 48 kHz. Os parâmetros de saída são H.264 com `libx264`, `preset=ultrafast`, `tune=zerolatency`, GOP de 24 quadros e taxa alvo de 900 kbit/s; AAC mono com taxa alvo de 96 kbit/s. O contêiner MPEG-TS é enviado por UDP em datagramas com carga configurada de 1316 bytes. Essas são **configurações do protótipo**, não medidas de qualidade nem garantia de atraso [1], [4].

### C. Protocolo experimental

1. Registrar versões de Python, FFmpeg e sistema operacional, especificações de CPU, câmera e rede dos dois computadores.
2. Executar `python stream.py selftest --seconds 8` e guardar o JSON produzido.
3. No receptor, abrir `receive`; no transmissor, abrir `send --source test` e repetir com câmera/microfone. Gravar a tela e o áudio por 60 s. Registrar falhas, ausência de mídia e tempo de início.
4. Para estimar o atraso, filmar no mesmo vídeo um cronômetro visível na fonte e a tela de recepção. Para cada uma de pelo menos dez amostras, calcular `atraso = tempo visto no receptor − tempo observado na fonte`, documentando taxa de quadros da filmagem e incerteza de leitura. Relatar média, mínimo e máximo. O teste sintético sem relógio visível não serve para esta medida.
5. Registrar uso de CPU e taxa de rede durante a execução. Repetir em pelo menos três execuções sob condições semelhantes, relatando método de coleta e valores individuais.
6. Se houver ambiente Linux apropriado e autorização sobre a interface, aplicar perda artificial de pacotes com `tc netem` e repetir, sempre removendo a regra depois. Registrar o comando exato e a interface usada.

## III. Resultados

O teste automatizado inicial foi executado no mesmo ambiente em 24/11/2026 com FFmpeg 7.1.5. Durante uma execução sintética de seis segundos via `127.0.0.1`, transmissor e receptor encerraram com código zero; o log do receptor identificou vídeo H.264 e áudio AAC e registrou decodificação de ambos. O resultado bruto está em `results/loopback.json`. A duração de parede observada foi de 6,24 s, que inclui inicialização e finalização de subprocessos e **não é atraso de transmissão**. Não há ainda medição de latência, perda, sincronismo audiovisual, consumo de CPU nem teste entre dois equipamentos. Acrescentar tabela com os resultados desses testes após sua execução.

## IV. Conclusões

O protótipo inicial demonstra a viabilidade de enviar e decodificar simultaneamente vídeo e áudio sintéticos no mesmo computador. Essa verificação não estabelece o comportamento em uma LAN real. Os próximos experimentos devem verificar captura física, reprodução remota e requisitos não funcionais com método e dados registrados. Por empregar UDP sem segurança ou controle de acesso, a versão atual se destina à demonstração em rede local controlada.

## Referências

[1] FFmpeg, “Protocols Documentation,” seção UDP. Disponível em: https://ffmpeg.org/ffmpeg-protocols.html. Acesso em: 24 nov. 2026.  
[2] FFmpeg, “Devices Documentation.” Disponível em: https://ffmpeg.org/ffmpeg-devices.html. Acesso em: 24 nov. 2026.  
[3] FFmpeg, “ffplay Documentation.” Disponível em: https://ffmpeg.org/ffplay.html. Acesso em: 24 nov. 2026.  
[4] FFmpeg, “ffmpeg Documentation.” Disponível em: https://ffmpeg.org/ffmpeg.html. Acesso em: 24 nov. 2026.
