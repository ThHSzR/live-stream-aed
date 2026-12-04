# Roteiro do vídeo de até dois minutos

Tempo total alvo: 1 min 40 s; captar a tela dos dois computadores e o áudio de saída. Cada integrante deve saber explicar as escolhas técnicas, pois há arguição individual.

| Tempo | Cena | Evidência |
| --- | --- | --- |
| 0:00–0:15 | Apresentar dois computadores e IPs da LAN (ocultar dados privados) | Ambiente de teste |
| 0:15–0:30 | Mostrar `receive` no receptor e `send --source test` no transmissor | Início e comando |
| 0:30–0:50 | Mostrar imagem animada e áudio no receptor | RF01, RF03, RF04 |
| 0:50–1:15 | Alternar para câmera e microfone reais; falar uma frase | RF02 e sincronismo perceptivo |
| 1:15–1:40 | Mostrar registro das medidas e resultado, com método resumido | RNF01–RNF04, quando executados |

Se um requisito falhar, registrar o ocorrido com transparência. Não afirmar latência ou perda numérica sem medição. Editar o vídeo após os testes reais.

## Perguntas prováveis na arguição

1. O que fazem codificador, contêiner e protocolo de transporte nesta arquitetura?
2. Por que o teste em loopback não comprova o desempenho na LAN?
3. Como foi obtida a medida de atraso e qual sua incerteza?
4. O que acontece se datagramas UDP forem perdidos e qual a limitação de segurança do protótipo?

## Vídeo produzido

A demonstração de 48 segundos integra a entrega local em `output/video/demonstracao-aed.mp4`.

| Intervalo | Conteúdo |
|---|---|
| 00–07 s | Título e autoria |
| 07–15 s | Arquitetura da transmissão |
| 15–23 s | Replay do fluxo sintético recebido na LAN |
| 23–38 s | Replay do ensaio físico corrigido, com câmera e microfone |
| 38–48 s | Resultados e limites de medição |

Os trechos são gravações do fluxo recebido. A demonstração deixa a medição de latência e a avaliação da sincronização labial em aberto.
