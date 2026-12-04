# Video Downloader GUI em Python

Aplicação desktop em Python com interface gráfica (`tkinter`) e motor `yt-dlp` para baixar vídeos ou extrair áudio a partir de links públicos de plataformas como Instagram, X (Twitter) e outros sites compatíveis.

## Funcionalidades

- **Interface gráfica nativa (`tkinter`)**: campo de URL com botão de colagem rápida da área de transferência.
- **Escolha de formato**: download em vídeo (`MP4`) ou extração de áudio (`MP3`).
- **Seleção de pasta de destino**: salva por padrão em `downloads/` ou em qualquer diretório escolhido pelo usuário.
- **Execução assíncrona (`threading`)**: barra de progresso em tempo real e área de logs sem travar a janela durante o download.

## Pré-requisitos

- **Python 3.10+** (compatível com Python 3.13 e 3.14, com `tkinter` habilitado na instalação).
- **FFmpeg** (necessário para conversão de áudio para `MP3` e recomendado para mesclar streams de vídeo/áudio em alta qualidade).

## Instalação e Execução

1. Crie e ative o ambiente virtual:

```bash
python -m venv .venv
