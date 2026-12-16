# Resumidor de vídeos de estudo

Programa de linha de comando em python: cola o link de um vídeo do Youtube, baixa a transcrição e usa a IA gratuita do Gemini para gerar anotações estruturadas de estudo (resumo, pontos principais, o que vale testar e dúvidas para pesquisar).

Projeto pequeno de aprendizado: colocar os estudos de IA em prática, com custo zero e escopo fechado.

## Como rodar

1. Crie e ative um ambiente virtual
2. Instale as dependências:
   1. Você pode instalar com apenas o comando:
      1. `pip install -r requirements.txt`
   2. Ou pode instalar manualmente cada dependências
      1. `pip install youtube-transcript-api` 
      2. `pip install google-genai`
      3. `pip install python-dotenv`
3. Crie um arquivo `.env` com sua chave gratuita do Gemini:
    `GEMINI_API_KEY=sua-chave`
4. Rode: `python main.py "<url-do-video>"`

As anotações são salvas na pasta `anotacoes/`.