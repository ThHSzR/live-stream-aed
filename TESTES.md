# Validação reproduzível

## Escopo e ambiente

O protótipo é unidirecional. Basta que um computador capture/transmita e outro
receba/reproduza; uma chamada bidirecional não é requisito. Os experimentos de
04/12/2026 usam dois computadores reais na mesma sub-rede Wi-Fi. Os IPs são
parâmetros locais, não endpoints públicos.

`stream.py` usa somente a biblioteca padrão Python e FFmpeg/FFplay.
`bench.py` é um instrumento Linux de teste, não um servidor de produção. Ele
introduz um relay local no receptor para contar bytes e, opcionalmente, descartar
datagramas. Não modifica qdisc, firewall, rotas, DNS ou serviços.

## Execução

No receptor, escolha portas livres, um arquivo de saída novo e o IP local real:

```bash
python3 bench.py receive --bind IP_RECEPTOR --peer IP_TRANSMISSOR \
  --port 5020 --decoder-port 15020 --seconds 60 --wait 120 \
  --output results/ensaio-1-rx.json
```

Após `READY`, no transmissor:

```bash
python3 bench.py send --host IP_RECEPTOR --port 5020 --seconds 60 \
  --output results/ensaio-1-tx.json
```

Repita três vezes, sequencialmente, com nomes diferentes. No receptor, adicione
`--loss 0.01` ou `--loss 0.05` para os ensaios de descarte controlado. A semente
42 torna a sequência aleatória reproduzível para uma mesma sequência de pacotes.
No transmissor, `--source linux` usa câmera e microfone; no receptor, `--view`
duplica os datagramas também para o FFplay. Use fones na recepção para evitar
realimentação. O volume inicial do FFplay de teste é 30%.

## Interpretação das medidas

- O transmissor solicita 60 s de mídia. O decodificador coleta 58 s para deixar
  margem ao encerramento; o relay mantém uma janela de até 60 s após o primeiro
  datagrama. Esses intervalos não são latência ponta a ponta.
- `pass` confirma término e decodificação positiva de ambas as mídias. Não
  significa imagem sem artefatos: consulte os logs e a observação humana.
- `frames_decoded` e `media_seconds` medem saída do decodificador, não frames
  realmente apresentados pelo compositor nem travamentos percebidos.
- CPU é tempo de usuário+sistema dos filhos FFmpeg/FFplay, dividido pela duração
  solicitada. 100% equivale a um núcleo. Não inclui o relay Python, o compositor,
  o sistema inteiro nem o agente. Pico RSS refere-se aos filhos, não à soma deles.
- `udp_payload_mbps` conta somente payload UDP recebido, sem cabeçalhos IP/UDP,
  Wi-Fi, retransmissões de enlace ou outros fluxos da interface.
- Descarte no relay é perda artificial conhecida. Não mede a perda natural
  da rede: MPEG-TS/UDP não fornece a este instrumento um contador de sequência
  global por datagrama. Erros de continuidade do demultiplexador são evidências
  de descontinuidade, não uma medida direta de percentual de perda da LAN.
- Arquivos `.progress` preservam a evolução dos contadores. Arquivos `.log`
  registram diagnóstico e não são adicionados ao Git automaticamente.

## Validação humana e latência

Observe imagem e áudio durante o ensaio físico. Registre duração, interrupções,
inteligibilidade da fala e eventual dessincronização. Isto deve ser identificado
como observação humana, não como avaliação automatizada.

Para latência visual, coloque um cronômetro com milissegundos diante da câmera
transmissora. Filme simultaneamente o cronômetro original e sua imagem na tela
receptora com uma terceira câmera. Em pelo menos dez quadros espaçados, leia
ambos os valores e calcule:

`atraso_ms = cronômetro_original_ms - cronômetro_na_recepção_ms`

Reporte amostras, média, mínimo, máximo, taxa de quadros da filmagem e resolução
de leitura. Não subtraia relógios de computadores diferentes sem sincronização.
Não use ping, tempo de inicialização ou duração total do teste como latência de
áudio/vídeo. A filmagem e a avaliação perceptiva são necessárias para concluir
esses requisitos.

## Falhas e limpeza

O receptor tem prazo para o primeiro pacote e prazo máximo por ensaio. A ausência
de transmissor deve produzir `timed_out=true`, `pass=false` e saída 1. Isso é o
resultado esperado no teste negativo. Somente os processos criados pelo próprio
ensaio são finalizados. Resultados existentes não são sobrescritos pelo harness.

Não registre matrícula, credenciais ou imagens de pessoas no repositório público
sem necessidade. Os resultados quantitativos não contêm gravação da câmera ou
do microfone. A identificação acadêmica pode ficar no PDF de entrega local.
