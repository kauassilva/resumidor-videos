# Resumidor de vídeos de estudo

Ferramenta de linha de comando que transforma a transcrição de um vídeo do YouTube em anotações de estudo em português. O programa busca as legendas, envia a transcrição ao Gemini e salva o resultado como um arquivo Markdown.

## O que ele faz

1. Recebe o link de um vídeo do YouTube.
2. Tenta obter a transcrição em português, português do Brasil ou inglês.
3. Usa o Gemini para criar um resumo e material de apoio ao estudo.
4. Salva as anotações em `anotacoes/`, com o título e o link do vídeo.

As anotações incluem:

- Resumo
- Pontos principais
- O que vale testar na prática
- Dúvidas para pesquisar depois

## Requisitos

- Python instalado
- Uma chave de API do Gemini
- Um vídeo do YouTube com transcrição/legendas disponíveis

## Instalação

Clone o repositório e entre na pasta do projeto. É recomendado criar um ambiente virtual para manter as dependências isoladas.

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### macOS ou Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuração da chave do Gemini

Crie um arquivo chamado `.env` na raiz do projeto e adicione sua chave:

```env
GEMINI_API_KEY=sua-chave-do-gemini
```

Mantenha esse arquivo privado: não compartilhe nem envie sua chave ao GitHub. O `.env` já está listado no `.gitignore`.

## Como usar

Passe a URL do vídeo como argumento:

```bash
python main.py "https://www.youtube.com/watch?v=VIDEO_ID"
```

Também são aceitos links `youtu.be` e URLs do YouTube nos formatos `/shorts/`, `/live/` e `/embed/`.

Ao terminar, o programa informa o caminho do arquivo criado. As anotações são salvas em `anotacoes/` com um nome semelhante a:

```text
2026-12-16-titulo-do-video-VIDEO_ID.md
```

A pasta é criada automaticamente se ainda não existir.

## Observações

- O vídeo precisa ter legendas/transcrição acessíveis. O programa tenta os idiomas `pt`, `pt-BR` e `en`.
- A transcrição é enviada ao Gemini para gerar as anotações. O uso da API está sujeito à disponibilidade, aos limites e às condições vigentes do serviço.
- O título é obtido pelo serviço oEmbed do YouTube. Se não estiver disponível, o programa continua usando um título genérico.
- Os arquivos gerados ficam locais na pasta `anotacoes/`, que não é incluída no Git.
