# Monitor de Sistema em Python

Utilitário em Python com `psutil` para monitorar uso de **CPU**, **memória RAM**, **partições de disco** e **processos** no Windows, disponível em versão de linha de comando (CLI) e interface gráfica (`tkinter`).

## Funcionalidades

- **Modo CLI (`monitor-de-sistema.py`)**: exibe resumo de CPU, memória RAM, discos e ranking configurável dos maiores processos via `--top`.
- **Modo GUI (`monitor_gui.py`)**: janela com barras de progresso em tempo real, tabela de discos, top 10 processos por consumo de RAM e botão **Pausar / Retomar**.
- **Ambiente isolado com `uv`**: execução via `.venv` sem poluir o Python global.

## Pré-requisitos

- **Python 3.10+** (testado com Python 3.14 e `tkinter` habilitado).
- **`uv`** para gerenciar o ambiente virtual e dependências.

## Instalação

Na pasta do projeto (`D:\monitor-de-sistema`):

```powershell
uv venv
uv pip install -r requirements.txt
