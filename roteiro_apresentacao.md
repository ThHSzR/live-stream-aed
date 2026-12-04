# Roteiro da apresentação AED

**Tempo sugerido:** 6 minutos, incluindo o vídeo de 48 segundos. A divisão abaixo é uma proposta para o ensaio.

| Tempo | Responsável | O que mostrar |
|---|---|---|
| 0:00–0:45 | Mateus | Objetivo e identificação da equipe |
| 0:45–2:00 | Thiago | Caminho do áudio e do vídeo entre os notebooks |
| 2:00–3:30 | Matheus | Método e resultados dos ensaios |
| 3:30–4:30 | Mateus | Vídeo com os dois replays |
| 4:30–6:00 | Todos | Interpretação, limitações e conclusão |

## 1. Abertura — Mateus

> Nosso projeto transmite áudio e vídeo de um notebook para outro na mesma rede Wi-Fi. A ideia foi montar o caminho completo: sair de uma fonte sintética ou da câmera e do microfone, atravessar a rede e chegar a um receptor que consegue decodificar e reproduzir o fluxo.
>
> Neste trabalho, um notebook transmite e o outro recebe. O Thiago vai explicar como esse caminho funciona e onde entram o Python, o FFmpeg e o FFplay.

## 2. Arquitetura — Thiago

*Mostre a sequência da fonte ao receptor. Use o fluxograma do README.*

> O Python recebe as opções de execução e inicia os processos. No transmissor, o FFmpeg pega o vídeo e o áudio, comprime o vídeo com H.264 e o áudio com AAC e reúne os dois no contêiner MPEG-TS. Os datagramas UDP levam esse fluxo pela rede até o outro notebook. Na recepção, o FFplay pode abrir o fluxo para reprodução.
>
> Escolhemos UDP para manter o transporte simples. O transmissor continua enviando mesmo quando um datagrama se perde. O protocolo não retransmite o que faltou, e isso pode aparecer como artefato, corte de áudio ou quadro que o receptor não consegue recuperar. O Matheus vai mostrar como testamos esse comportamento.

## 3. Método e resultados — Matheus

*Mostre [RESULTADOS.md](RESULTADOS.md). Destaque três baselines, as duas taxas de descarte e a linha de câmera corrigida.*

> Primeiro fizemos o autoteste em loopback para verificar se as duas mídias eram decodificadas. Depois repetimos o teste entre dois notebooks, em três rodadas de referência. Nessas rodadas, a taxa de payload UDP ficou entre 1,129 e 1,141 megabit por segundo.
>
> Para testar a reação ao descarte, usamos um relay no receptor. Com os perfis de 1% e 5%, ele descartou 96 e 413 dos 8.988 datagramas, respectivamente. Os dois ensaios ainda decodificaram áudio e vídeo. Esses percentuais são os descartes provocados pelo teste. A perda natural do Wi-Fi ficou sem medição.
>
> No primeiro teste de câmera, o microfone estava silenciado. Depois de corrigir os timestamps do áudio e normalizar a saída para 24 quadros por segundo, repetimos o ensaio físico. O receptor registrou 1.391 quadros em 58 segundos de mídia decodificada. É esse segundo ensaio que aparece na demonstração.

## 4. Demonstração — Mateus

> Agora vamos exibir 48 segundos de demonstração. O primeiro trecho reproduz a fonte sintética que chegou ao receptor. O segundo reproduz a gravação do ensaio com câmera e microfone.

*Abra o [vídeo da demonstração](entregaveis/demonstracao-aed.mp4), deixe tocar os dois trechos e volte à tabela de resultados quando terminar.*

## 5. Fechamento — todos

- **Mateus** — “A validação cobriu o caminho completo entre os dois notebooks. O teste sem transmissor também verificou que o receptor encerra por timeout quando nenhum fluxo chega.”
- **Thiago** — “Os logs mostram codecs e quadros decodificados. Para medir o atraso visual, filmamos o mesmo cronômetro na origem e na tela receptora, no mesmo enquadramento, e comparamos dez leituras.”
- **Matheus** — “A latência visual média foi de 197 ms. Em 60 segundos não percebemos interrupções, e o desvio audiovisual absoluto médio de dez eventos foi de 32 ms. Esses resultados descrevem as condições do ensaio físico.”

## Respostas para a arguição

**Por que um teste em loopback e outro na LAN?** O loopback verifica rapidamente a geração, o transporte local e a decodificação. A LAN exercita o mesmo fluxo entre máquinas distintas, passando pela interface Wi-Fi.

**Por que os ensaios de 60 segundos reportam 58 segundos de mídia?** O transmissor foi configurado para 60 segundos, e o decodificador foi limitado a 58 para encerrar com margem. A diferença foi planejada. Os logs não demonstram perda de dois segundos de mídia.

**Como foi medida a latência?** Uma filmagem a 60 quadros/s mostrou ao mesmo tempo o cronômetro diante da câmera e sua imagem recebida. A diferença entre as leituras em dez amostras resultou em média de 197 ms, mínimo de 184 ms e máximo de 210 ms. A resolução temporal aproximada foi de 16,7 ms por quadro.

**O que o teste com 5% de descarte comprova?** O relay removeu 413 datagramas, cerca de 4,60% daquele fluxo. O decodificador ainda produziu imagem e áudio. Para afirmar qualidade percebida, seria preciso avaliar a reprodução.

**O que significa a CPU do receptor no ensaio físico?** O indicador inclui FFmpeg e FFplay e usa um núcleo como referência. O valor do ensaio corrigido foi 45,78%. O relay Python, o compositor e os demais processos ficam fora dessa medida.

## Antes de apresentar

- Abra o vídeo localmente e teste a saída de áudio da sala.
- Deixe o [README](README.md), os [resultados](RESULTADOS.md) e o [artigo](entregaveis/artigo-aed.pdf) abertos para consulta.
- Ensaiem as passagens de fala e confirmem se os seis minutos cabem no tempo concedido.
