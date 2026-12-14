# Roteiro breve da apresentação — AED Live Streaming

**Duração estimada:** 3 a 4 minutos. Deixem o código e os terminais dos dois notebooks abertos antes de começar. O receptor deve ser iniciado antes de cada transmissão.

## 1. Mostrar o código — Thiago (40 s)

Abra `stream.py` nas funções `sender` e `receiver`.

> “O Python inicia o FFmpeg para capturar e enviar áudio e vídeo. O vídeo é codificado em H.264, o áudio em AAC, e ambos seguem em MPEG-TS por UDP. No outro notebook, o FFplay recebe e reproduz.”

## 2. Testar a fonte sintética — Matheus (50 s)

No **receptor**, execute primeiro:

```bash
python stream.py receive --bind 0.0.0.0 --port 5000
```

No **transmissor**, use o IP real do receptor:

```bash
python stream.py send --host IP_DO_RECEPTOR --port 5000 --source test
```

Aponte para as barras animadas no receptor e deixe o tom de teste ser ouvido.

> “Primeiro usamos uma fonte sintética: barras animadas e um tom de 440 Hz. Ela permite repetir o teste sem depender da câmera ou do microfone. Aqui vemos imagem e som chegando ao segundo notebook.”

Encerre o transmissor e o receptor com `Ctrl+C` antes do teste físico.

## 3. Testar câmera e microfone reais — Thiago e Mateus (70 s)

Reinicie o **receptor**:

```bash
python stream.py receive --bind 0.0.0.0 --port 5000
```

No **transmissor Linux**, use o IP real do receptor:

```bash
python stream.py send --host IP_DO_RECEPTOR --port 5000 --source linux --camera /dev/video0 --microphone default
```

Thiago aponta a câmera para alguém da equipe; Mateus fala uma frase curta no microfone. Mostrem a imagem e deixem o áudio ser ouvido no receptor. Usem fones para evitar microfonia.

> “Agora a fonte é física. O FFmpeg captura a câmera e o microfone deste notebook e envia as duas mídias ao receptor ao vivo.”

Encerre os processos com `Ctrl+C` depois que imagem e voz estiverem claras.

## 4. Resultado e encerramento — Mateus (30 s)

> “No ensaio físico, medimos latência visual média de 197 ms e desvio audiovisual médio de 32 ms. O protótipo cumpriu o objetivo de transmitir áudio e vídeo entre dois notebooks na rede local. Obrigado; estamos prontos para as perguntas.”

**Antes de apresentar:** confirmem o IP do receptor, a conectividade entre os notebooks, os nomes dos dispositivos de câmera e microfone e o áudio da sala. Façam uma execução completa dos dois testes antes da apresentação.
