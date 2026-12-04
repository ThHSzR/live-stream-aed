# AED — protótipo de transmissão ao vivo

Projeto acadêmico inicial para transmitir **vídeo e áudio unidirecionais** entre dois computadores na mesma rede local. O programa Python controla FFmpeg e FFplay; o fluxo é H.264 (vídeo) e AAC (áudio) em MPEG-TS sobre UDP. A fonte de teste gera barras animadas e um tom de 440 Hz. Não há serviço de internet, autenticação, criptografia ou múltiplos espectadores nesta versão.

## Pré-requisitos

- Python 3.9+ e FFmpeg com `ffmpeg`, `ffplay`, codificador `libx264` e codificador `aac`.
- Dois computadores na mesma LAN; a porta UDP 5000 deve estar liberada no firewall do receptor.
- Para câmera/microfone no Linux: dispositivo V4L2 (por padrão `/dev/video0`) e entrada PulseAudio/PipeWire compatível (por padrão `default`). No Windows: dispositivos DirectShow nomeados.

Verifique `ffmpeg -version`, `ffplay -version` e `ffmpeg -devices`. As opções de captura dependem dos dispositivos e da compilação local.

## Execução

No **receptor**, antes de iniciar o transmissor:

```bash
python stream.py receive --bind 0.0.0.0 --port 5000
```

No **transmissor**, troque o IP pelo IP real do receptor:

```bash
python stream.py send --host 192.168.1.20 --port 5000 --source test
```

Para transmitir câmera e microfone no Linux:

```bash
python stream.py send --host 192.168.1.20 --source linux --camera /dev/video0 --microphone default
```

A captura Linux usa `640x480` por padrão; `--camera-size LARGURAxALTURA`
permite selecionar outra resolução anunciada pela câmera. O vídeo é ajustado
para `640x360` preservando a proporção, com barras quando necessário. Confira
as resoluções com `ffmpeg -f v4l2 -list_formats all -i /dev/video0`.

No Windows, identifique os nomes com `ffmpeg -list_devices true -f dshow -i dummy` e execute:

```powershell
python stream.py send --host 192.168.1.20 --source windows --camera "NOME DA CAMERA" --microphone "NOME DO MICROFONE"
```

Encerre com `Ctrl+C` ou com a tecla `q` na janela do FFplay. Use fones de ouvido durante a demonstração para evitar realimentação acústica.

## Teste automatizado local

```bash
python stream.py selftest --seconds 8
```

O teste abre um receptor e transmissor em `127.0.0.1`, confirma a detecção dos dois codecs e a decodificação de vídeo e áudio e grava `results/loopback.json`. A saída prova somente a execução local: não mede atraso ponta a ponta, sincronização labial, perda de pacotes ou desempenho na LAN.

Para preservar resultados anteriores, informe um caminho novo com `--output`.
Os testes de regressão podem ser executados com `python3 -m unittest -v`.
O procedimento de validação em duas máquinas está em [TESTES.md](TESTES.md).

## Desenho do sistema

```mermaid
flowchart LR
    A["Câmera e microfone<br/>ou fontes sintéticas"] --> B["FFmpeg: H.264 e AAC"]
    B --> C["MPEG-TS sobre UDP"]
    C --> D["FFplay: decodificação e exibição"]
```

**Fluxo de operação:** o operador abre o receptor; o transmissor captura fontes, comprime e envia datagramas UDP; o receptor recebe, decodifica e reproduz. O mesmo processo transporta as duas mídias no contêiner MPEG-TS.

## Requisitos e verificação

| ID | Requisito | Método | Estado inicial |
| --- | --- | --- | --- |
| RF01 | Enviar vídeo e áudio simultaneamente | Autoteste e ensaios LAN | Decodificação H.264/AAC confirmada |
| RF02 | Aceitar câmera e microfone | Repetição física e inspeção do arquivo recebido | Câmera e entrada de áudio testadas |
| RF03 | Exibir o fluxo em outro computador da LAN | Recepção em outro notebook com FFplay | Fluxo LAN validado por decodificação |
| RF04 | Oferecer fontes sintéticas reproduzíveis | `selftest` em loopback | Verificado localmente |
| RNF01 | Medir atraso ponta a ponta | Filmagem simultânea de cronômetro e tela | Dez leituras; média de 197 ms (184–210 ms) |
| RNF02 | Medir fluidez de vídeo e interrupções | Observação da tela e dez eventos audiovisuais | Sem interrupções perceptíveis em 60 s; desvio audiovisual médio de 32 ms |
| RNF03 | Verificar integridade sob perda controlada | Descarte no relay com semente 42 | 96 e 413 descartes em 8988 datagramas |
| RNF04 | Documentar consumo de CPU e taxa de rede | Métricas do harness por ensaio | CPU dos filhos e payload UDP registrados |

A metodologia e as métricas por ensaio estão em [TESTES.md](TESTES.md) e [RESULTADOS.md](RESULTADOS.md).

## Entregáveis

- Artigo em [DOCX](entregaveis/artigo-aed.docx), [PDF](entregaveis/artigo-aed.pdf) e [Markdown](entregaveis/artigo-aed.md).
- [Vídeo da demonstração](entregaveis/demonstracao-aed.mp4), 48 segundos.
- [Roteiro da apresentação](roteiro_apresentacao.md), com falas e divisão por integrante.

## Fontes técnicas

- [FFmpeg: protocolos UDP](https://ffmpeg.org/ffmpeg-protocols.html)
- [FFmpeg: dispositivos de captura](https://ffmpeg.org/ffmpeg-devices.html)
- [FFplay: documentação](https://ffmpeg.org/ffplay.html)
- [FFmpeg: documentação geral](https://ffmpeg.org/ffmpeg.html)

Essas fontes descrevem as ferramentas; os requisitos acadêmicos foram transcritos do enunciado fornecido para esta atividade.
