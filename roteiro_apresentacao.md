# Roteiro de apresentação — AED Live Streaming

**Tempo de ensaio:** cerca de 6 minutos, incluindo o [vídeo de 48 segundos](entregaveis/demonstracao-aed.mp4). Ajustem ao tempo concedido pelo professor. Os três integrantes devem saber explicar o projeto inteiro, pois a arguição é individual.

| Tempo | Quem fala | Na tela |
| --- | --- | --- |
| 0:00–0:45 | Mateus | Título, objetivo e dois notebooks |
| 0:45–1:50 | Thiago | Arquitetura no README e comandos |
| 1:50–3:15 | Matheus | Método e tabela de resultados |
| 3:15–4:05 | Mateus | Vídeo da demonstração |
| 4:05–5:15 | Thiago | Latência e sincronização |
| 5:15–6:00 | Mateus | Conclusões e limites |

## 1. Abertura — Mateus

> Bom dia. Somos Mateus, Thiago e Matheus. Nosso projeto é um protótipo de transmissão ao vivo de áudio e vídeo entre dois notebooks na mesma rede Wi-Fi. Um computador transmite; o outro recebe e reproduz. Queríamos verificar o caminho completo da mídia, desde a câmera e o microfone até a imagem e o som no receptor. Também avaliamos o sistema em testes repetidos, com descarte controlado de pacotes e medições de atraso e sincronização.

## 2. Como o protótipo funciona — Thiago

*Mostre o fluxograma e os comandos de envio e recepção no [README](README.md).*

> O programa Python recebe os parâmetros e inicia as ferramentas de mídia. No transmissor, o FFmpeg captura vídeo e áudio, codifica vídeo em H.264 e áudio em AAC, reúne os dois em MPEG-TS e envia o fluxo por UDP. No outro notebook, o FFplay recebe, decodifica e reproduz. Para os testes, também podemos gerar barras animadas e um tom de áudio; assim repetimos o mesmo cenário sem depender da câmera.
>
> Escolhemos UDP porque ele permite enviar os dados continuamente, com pouca lógica de transporte no protótipo. Se um datagrama se perde, o UDP não o retransmite. Por isso testamos a decodificação sob descarte controlado. O sistema é unidirecional e funciona na rede local; autenticação, criptografia e transmissão pela internet ficaram fora do escopo.

## 3. Como testamos — Matheus

*Mostre [RESULTADOS.md](RESULTADOS.md): três ensaios de referência, descarte e câmera corrigida.*

> Começamos com testes automatizados e um autoteste na própria máquina. Depois executamos os ensaios entre os dois notebooks. Fizemos três transmissões de referência com sinais de teste. O receptor confirmou a decodificação de áudio e vídeo, e a taxa de payload UDP ficou entre 1,129 e 1,141 megabit por segundo.
>
> Para avaliar a perda de dados, colocamos um relay no receptor. Ele descartou 96 de 8.988 datagramas no perfil nominal de 1% e 413 de 8.988 no perfil de 5%. Mesmo nesses ensaios, o receptor decodificou as duas mídias. Isso mostra o resultado desses testes específicos; não mede a perda natural do Wi-Fi nem garante a mesma qualidade em outra rede.
>
> Também testamos câmera e microfone reais. Na primeira tentativa, o microfone estava silenciado e apareceram avisos de timestamps. Corrigimos a configuração e repetimos. No ensaio corrigido, o receptor registrou 1.391 quadros em 58 segundos de mídia decodificada. Esse número é do decodificador; a reprodução foi avaliada separadamente, por observação.

## 4. Demonstração — Mateus

> Agora vamos mostrar o vídeo. Ele traz um trecho do sinal de teste recebido na LAN e um trecho do ensaio corrigido com câmera e microfone.

*Reproduza o [vídeo](entregaveis/demonstracao-aed.mp4) completo. Depois, volte às medidas do artigo ou de [RESULTADOS.md](RESULTADOS.md).*

## 5. Latência e qualidade percebida — Thiago

> Para medir a latência visual, filmamos no mesmo enquadramento um cronômetro diante da câmera e a imagem desse cronômetro na tela receptora. Em dez leituras, subtraímos o valor exibido no receptor do valor original. O atraso médio foi de 197 milissegundos, com mínimo de 184 e máximo de 210. A gravação foi analisada a 60 quadros por segundo, com resolução temporal aproximada de 16,7 milissegundos por quadro. A média ficou abaixo da referência de 250 milissegundos adotada para este ensaio.
>
> Em 60 segundos de observação, não percebemos interrupções na reprodução. Em dez eventos de referência, o desvio audiovisual absoluto médio foi de 32 milissegundos, abaixo da referência de 80. Essas medidas vieram da filmagem e da observação física; os arquivos JSON registram decodificação, descarte, CPU e tráfego, mas não substituem a avaliação visual.

## 6. Conclusão — Mateus

> Conseguimos transmitir e reproduzir áudio e vídeo entre dois notebooks e verificar os requisitos definidos para o protótipo nas condições testadas. O projeto também mostrou a diferença entre detectar codecs, decodificar mídia e avaliar o que uma pessoa realmente vê e ouve. Nossos números descrevem este ensaio na rede local; não são uma promessa de desempenho em outras redes. Obrigado. Estamos prontos para as perguntas.

## Perguntas para cada integrante ensaiar

**Qual a função de H.264, AAC, MPEG-TS e UDP?** H.264 comprime o vídeo; AAC comprime o áudio; MPEG-TS reúne as duas mídias em um fluxo; UDP transporta os datagramas pela rede.

**Por que o autoteste em loopback não basta?** Ele verifica geração e decodificação na mesma máquina. O ensaio na LAN inclui dois equipamentos e a rede Wi-Fi.

**Como foi calculada a latência e qual é a precisão da leitura?** Foram comparados, em dez quadros, o cronômetro original e sua imagem recebida no mesmo enquadramento. A filmagem a 60 quadros/s dá resolução temporal aproximada de 16,7 ms por quadro.

**O que significa o ensaio de 5% de descarte?** O relay descartou 413 de 8.988 datagramas, ou 4,60% naquele fluxo. Áudio e vídeo continuaram sendo decodificados. Isso não mede perda natural da LAN nem comprova ausência de artefatos visuais.

**Por que aparecem 58 segundos nos registros e 60 segundos na observação?** O decodificador dos ensaios instrumentados foi limitado a 58 s para encerrar com margem; a observação física da reprodução durou 60 s. São procedimentos diferentes.

**Onde estão os dados da latência?** As dez leituras e o método estão no artigo e em [RESULTADOS.md](RESULTADOS.md). A filmagem bruta e os registros dos eventos audiovisuais não fazem parte do repositório; mantenham-nos disponíveis para a arguição.

## Preparação antes de apresentar

- Ensaiem com cronômetro e ajustem a fala ao tempo concedido.
- Testem o vídeo e o áudio no equipamento da sala.
- Deixem o [artigo](entregaveis/artigo-aed.pdf), os resultados e os comandos de execução abertos.
- Tenham a filmagem das medidas acessível caso o professor peça a evidência.
