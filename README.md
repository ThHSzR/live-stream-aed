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
| RF01 | Enviar vídeo e áudio simultaneamente | Autoteste e inspeção no receptor | Decodificação local verificada |
| RF02 | Aceitar câmera e microfone | Execução com equipamentos físicos | Pendente |
| RF03 | Exibir o fluxo em outro computador da LAN | Teste em dois computadores | Pendente |
| RF04 | Oferecer fontes sintéticas reproduzíveis | `selftest` em loopback | Verificado localmente |
| RNF01 | Medir atraso ponta a ponta | Filmagem simultânea de relógio e tela; diferença de quadros | Pendente |
| RNF02 | Medir fluidez de vídeo e interrupções | Gravação de 60 s; contar quadros e travamentos | Pendente |
| RNF03 | Verificar integridade sob perda controlada | Em Linux, aplicar perfil `tc netem` documentado, comparar | Pendente |
| RNF04 | Documentar consumo de CPU e taxa de rede | Monitor do SO durante 60 s | Pendente |

**Critério de aceitação proposto (a confirmar com o grupo):** vídeo e voz perceptíveis em ambos os computadores por 60 s, sem encerramento inesperado; registrar a média, mínimo e máximo do atraso medido, sem presumir um limite que a disciplina não especificou.

## Fontes técnicas

- [FFmpeg: protocolos UDP](https://ffmpeg.org/ffmpeg-protocols.html)
- [FFmpeg: dispositivos de captura](https://ffmpeg.org/ffmpeg-devices.html)
- [FFplay: documentação](https://ffmpeg.org/ffplay.html)
- [FFmpeg: documentação geral](https://ffmpeg.org/ffmpeg.html)

Essas fontes descrevem as ferramentas; os requisitos acadêmicos foram transcritos do enunciado fornecido para esta atividade.
