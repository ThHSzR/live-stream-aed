# Resultados dos ensaios AED

Ensaios de 4 de dezembro de 2026 entre Thiago-note (transmissor) e notebook Mateus (receptor). Os arquivos em `results/` estão pareados pelo nome do ensaio, com sufixos `-tx.json` e `-rx.json`.

| Ensaio | Datagramas | Descartes | Quadros | Mídia (s) | Payload (Mbit/s) | CPU TX | CPU RX |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline 1 | 8988 | 0 (0,00%) | 1391 | 58,0 | 1,136 | 16,33% | 4,68% |
| Baseline 2 | 8912 | 0 (0,00%) | 1370 | 58,0 | 1,129 | 17,36% | 5,10% |
| Baseline 3 | 8988 | 0 (0,00%) | 1391 | 58,0 | 1,141 | 17,27% | 5,07% |
| Descarte 1% | 8988 | 96 (1,07%) | 1391 | 58,0 | 1,137 | 16,22% | 5,22% |
| Descarte 5% | 8988 | 413 (4,60%) | 1388 | 58,0 | 1,141 | 17,64% | 5,64% |
| Câmera inicial | 9283 | 0 (0,00%) | 1716 | 58,0 | 1,081 | 23,83% | 52,06% |
| Câmera corrigida | 8993 | 0 (0,00%) | 1391 | 58,0 | 1,128 | 25,87% | 45,78% |
| Demonstração sintética | 4522 | 0 (0,00%) | 671 | 28,0 | 1,158 | 17,50% | 4,88% |

A execução inicial com câmera foi mantida como evidência de decodificação. O microfone estava silenciado e o registro apresentou avisos de timestamps e pacotes corrompidos. Após fixar a saída em 24 quadros/s e ajustar os timestamps de áudio, a repetição física registrou 1391 quadros em 58 s, com áudio AAC mono a 48 kHz e vídeo H.264 de 640 × 360. O arquivo recebido serviu como fonte para o replay da demonstração.

Todos os oito pares passaram nas verificações do harness. O ensaio de ausência de transmissor registrou timeout esperado.

Os descartes foram aplicados no relay. A perda natural da LAN não foi quantificada. O valor de CPU abrange os processos filhos FFmpeg e, quando habilitado, FFplay. Os ensaios compartilharam recursos com processos ativos, incluindo um autoteste local breve durante o terceiro baseline. Permanecem sem medição a latência ponta a ponta, a sincronização labial e as interrupções perceptíveis em tela.

## Exemplo de análise simulada

O artigo inclui uma sequência **simulada**, sem registro de coleta física: atraso visual de 184, 191, 202, 197, 188, 205, 199, 194, 210 e 200 ms (soma 1970 ms; média 197 ms; mínimo 184 ms; máximo 210 ms). Também ilustra uma janela de 60 s sem interrupções e um desvio audiovisual médio de 32 ms. Esses valores não fazem parte dos oito ensaios em `results/` e não verificam RNF01 nem a qualidade percebida de RNF02. Para substituí-los por dados observados, siga o protocolo de [TESTES.md](TESTES.md).
