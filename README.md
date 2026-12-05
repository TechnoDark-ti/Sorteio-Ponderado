# Sorteador Proporcional de Fichas

Aplicação desktop desenvolvida em Python com Flet para realizar sorteios ponderados (baseados na quantidade de fichas/pesos) ou normais (chances iguais) a partir de arquivos JSON.

O projeto conta com empacotamento automatizado via Docker para gerar executáveis portáteis para Linux (.AppImage) e Windows (.exe).

## Funcionalidades

- Importação de JSON: Suporta tanto o formato do weighted-random-picker quanto listas JSON simples.

- Gerador de Template: Botão integrado para baixar um modelo JSON pronto para edição.

### Dois modos de sorteio:

- Ponderado: Utiliza a quantidade de fichas de cada participante como peso probabilístico.

- Normal: Ignora os pesos e dá a mesma chance para todos os participantes.

- Cálculo automático de probabilidades: Exibe a quantidade de fichas e a porcentagem exata de chance de cada participante na lista.

- Validação de dados: Proteção contra arquivos vazios, formatos inválidos ou pesos negativos/zerados.

## Estrutura do Projeto

```bash
sorteador/
├── main.py                  # Código principal da aplicação Flet
├── requirements.txt         # Dependências Python (Flet e PyInstaller)
├── icon.png                 # Opcional (256x256) para o ícone do executável
├── docker/
│   ├── Dockerfile.linux     # Ambiente Debian Bookworm + AppImageTool
│   ├── Dockerfile.windows   # Ambiente Wine + Python para gerar .exe
│   └── build_appimage.sh    # Script de montagem do AppImage
├── docker-compose.yml       # Orquestração dos builds Linux e Windows
└── dist_out/                # Diretório onde os executáveis finais são salvos
```

## Formato do JSON

Você pode clicar no botão "Baixar Template" dentro do aplicativo para gerar um modelo pronto, ou criar manualmente usando um dos dois formatos abaixo:

- 1. Formato `weighted-random-picker` (Padrão do Template)
```json
{
  "items": [
    {"text": "Participante 1", "weight": 3},
    {"text": "Participante 2", "weight": 1},
    {"text": "Participante 3", "weight": 2}
  ]
}
```

- 2. Formato de Lista Simples
```json
[
  {"nome": "Participante 1", "fichas": 3},
  {"nome": "Participante 2", "fichas": 1},
  {"nome": "Participante 3", "fichas": 2}
]
```

## Como Executar Localmente (Desenvolvimento)

### Pré-requisitos

- Python 3.11+

### Passos

- Crie e ative um ambiente virtual:
```python
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# ou .venv\Scripts\activate no Windows
```

- Instale as dependências:
```bash
pip install -r requirements.txt
```

- Execute a aplicação:
```bash
python main.py
```

## Gerando Executáveis com Docker

Os executáveis compilados serão salvos automaticamente na pasta dist_out/.

### Pré-requisitos

- Docker e Docker Compose instalados.

### Build para Linux (.AppImage)
```bash
docker compose build --no-cache build-linux
docker compose run --rm build-linux
```

Para executar o arquivo gerado no Linux:
```bash
chmod +x dist_out/SorteadorProporcional-x86_64.AppImage
./dist_out/SorteadorProporcional-x86_64.AppImage
```

### Build para Windows (.exe)
```bash
docker compose build --no-cache build-windows
docker compose run --rm build-windows
```

O arquivo final estará disponível em `dist_out/SorteadorProporcional.exe`.

## Solução de Problemas Comuns

Aviso IPv4 forwarding is disabled ao rodar o container no Linux:
Caso o container precise de acesso à rede durante a execução, habilite o encaminhamento IPv4 no host:
```bash
sudo sysctl -w net.ipv4.ip_forward=1
```

- Instabilidade no build Windows via Wine:
O empacotamento de binários Windows dentro de containers Linux usa Wine. Caso ocorram falhas específicas de versão do flet-desktop ou PyInstaller, recomenda-se compilar diretamente em uma máquina Windows ou via GitHub Actions (runs-on: windows-latest) executando flet pack main.py.