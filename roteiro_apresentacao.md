# Roteiro breve da apresentação — AED Live Streaming

**Duração estimada:** 3 minutos, incluindo o vídeo de 48 segundos. Deixem o código, dois terminais e o vídeo abertos antes de começar.

## 1. Mostrar o código — Thiago (40 s)

Abra `stream.py` nas funções `sender` e `receiver`.

> “O Python inicia o FFmpeg para capturar e enviar áudio e vídeo. O vídeo é codificado em H.264, o áudio em AAC, e ambos seguem em MPEG-TS por UDP. No outro notebook, o FFplay recebe e reproduz.”

## 2. Mostrar rodando — Matheus (50 s)

No **receptor**, execute primeiro:

```bash
python stream.py receive --bind 0.0.0.0 --port 5000
```

No **transmissor**, use o IP real do receptor:

```bash
python stream.py send --host IP_DO_RECEPTOR --port 5000 --source test
```

Aponte para a imagem em movimento e deixe o áudio ser ouvido.

> “O sinal de teste permite repetir a demonstração sem depender da câmera. Aqui vemos áudio e vídeo chegando ao segundo notebook.”

Encerre os processos com `Ctrl+C` antes de passar o vídeo.

## 3. Mostrar o vídeo — Mateus (50 s)

> “Agora vamos mostrar um trecho do fluxo recebido e o ensaio com câmera e microfone reais.”

Reproduza o [vídeo de 48 segundos](entregaveis/demonstracao-aed.mp4) completo.

## 4. Resultado e encerramento — Mateus (30 s)

> “No ensaio físico, medimos latência visual média de 197 ms e desvio audiovisual médio de 32 ms. O protótipo cumpriu o objetivo de transmitir áudio e vídeo entre dois notebooks na rede local. Obrigado; estamos prontos para as perguntas.”

**Antes de apresentar:** testem a conexão entre os notebooks, o IP do receptor, o áudio da sala e a reprodução do vídeo. O receptor deve estar pronto antes do transmissor.
