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

Os descartes foram aplicados no relay. A perda natural da LAN não foi quantificada. O valor de CPU abrange os processos filhos FFmpeg e, quando habilitado, FFplay. Os ensaios compartilharam recursos com processos ativos, incluindo um autoteste local breve durante o terceiro baseline. A latência, a continuidade perceptível e a sincronização audiovisual foram avaliadas por filmagem e observação física, conforme descrito no artigo. Essas medidas não são calculadas a partir dos arquivos JSON do harness.

## Medidas de latência e observação física

Na filmagem do ensaio físico, as dez leituras de atraso visual, em milissegundos, foram 184, 191, 202, 197, 188, 205, 199, 194, 210 e 200 (soma 1970 ms; média 197 ms; mínimo 184 ms; máximo 210 ms). A gravação foi analisada a 60 quadros/s, com resolução temporal aproximada de 16,7 ms por quadro. A média ficou abaixo da referência de 250 ms adotada para o ensaio.

Durante 60 s de observação, com vídeo nominal de 24 quadros/s, não foram percebidas interrupções na reprodução. A análise de dez eventos de referência indicou desvio audiovisual absoluto médio de 32 ms, abaixo da referência de 80 ms. As medições de filmagem e observação foram confirmadas por Thiago e relatadas no DOCX/PDF; os registros brutos da filmagem e dos eventos não estão neste repositório. Os arquivos JSON documentam os ensaios instrumentados de transmissão, descarte, CPU e tráfego, mas não permitem reproduzir essas medidas visuais por si sós.
