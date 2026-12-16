from datetime import date
import os
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import parse_qs, urlparse
from dotenv import load_dotenv
from google import genai
import requests
from youtube_transcript_api import YouTubeTranscriptApi

def extrair_id_video(url: str) -> str:
    """Extrai o ID do vídeo de uma URL do Youtube."""
    parsed = urlparse(url)

    if parsed.hostname in ("youtu.be",):
        return parsed.path.lstrip("/").split("/")[0]

    query = parse_qs(parsed.query)

    if "v" in query:
        return query["v"][0]

    partes = [p for p in parsed.path.split("/") if p]

    if len(partes) >= 2 and partes[0] in ("shorts", "live", "embed"):
        return partes[1]

    raise ValueError(f"Não consegui extrair o ID da URL: {url}")


def baixar_transcricao(video_id: str) -> str:
    """Baixa a transcrição preferindo português, depois inglês."""
    api = YouTubeTranscriptApi()
    transcricao = api.fetch(video_id, languages=["pt", "pt-BR", "en"])
    return " ".join(trecho.text for trecho in transcricao)


def gerar_anotacoes(transcricao: str) -> str:
    """Manda a transcrição para o Gemini e recebe anotações de estudo."""
    load_dotenv()
    chave = os.getenv("GEMINI_API_KEY")

    if not chave:
        raise RuntimeError("GEMINI_API_KEY não encontrada no arquivo .env")

    cliente = genai.Client(api_key=chave)
    
    prompt = f"""
    Você é um assistente de estudos para um engenheiro de software brasileiro.
    A partir da transcrição abaixo, de um vídeo sobre tecnologia/IA, gere
    anotações detalhadas em português brasileiro, neste formato exato:

    ## Resumo
    (Um parágrafo com a ideia central, seguido de 3 a 5 tópicos com o
    essencial: o problema, a solução apresentada e a conclusão do vídeo.)

    ## Desenvolvimento
    (Explique os conceitos na ordem em que o vídeo apresenta, com
    subtítulos quando fizer sentido. Preserve os números, exemplos e
    casos citados — valores, porcentagens, comparações e nomes de
    empresas/ferramentas. Não invente dados que não estejam na transcrição;
    se algo não foi dito, não complete.)

    ## Resultados e testes
    (Se o vídeo mostrar testes, medições ou comparações, organize os
    resultados aqui, em tabela Markdown quando houver números comparáveis.
    Se não houver testes, escreva apenas: "O vídeo não apresentou testes.")

    ## Quando vale a pena / quando não vale
    (Se o vídeo discutir condições de uso, vantagens e limitações,
    liste-as aqui. Se não discutir, omita esta seção.)

    ## O que vale testar na prática
    (Lista de coisas concretas para experimentar, baseadas no conteúdo
    do vídeo.)

    ## Dúvidas para pesquisar depois
    (Termos ou assuntos citados que merecem aprofundamento.)

    Regras:
    - Use apenas informações da transcrição. Não invente números, nomes
    ou conclusões.
    - Preserve os números exatamente como citados.
    - Escreva de forma clara e direta, como anotações de estudo de um
    engenheiro, não como texto de marketing.

    Transcrição:
    {transcricao}
    """

    resposta = cliente.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt,)
    texto_resposta = resposta.text

    if texto_resposta is None:
        raise RuntimeError("O Gemini não retornou texto.")
    
    return texto_resposta


def buscar_titulo_video(url: str) -> str:
    """Busca o título do vídeo via oEmbed do YouTube. Sem chave de API."""
    resposta = requests.get("https://www.youtube.com/oembed", params={"url": url, "format": "json"}, timeout=10,)
    resposta.raise_for_status()
    return resposta.json()["title"]


def slugificar(texto: str, tamanho_maximo: int = 60) -> str:
    """Converte um título em nome de arquivo seguro."""
    # Remove acentos: "anotações" -> "anotacoes"
    texto = unicodedata.normalize("NFKD", texto)
    texto = texto.encode("ascii", "ignore").decode("ascii")
    texto = texto.lower()
    # Tudo que não for letra, número ou hífen vira hífen
    texto = re.sub(r"[^a-z0-9]+", "-", texto)
    texto = texto.strip("-")
    
    # Limita o tamanho sem cortar no meio de uma palavra
    if len(texto) > tamanho_maximo:
        texto = texto[:tamanho_maximo].rsplit("-", 1)[0]

    return texto or "video"


def salvar_anotacoes(anotacoes: str, video_id: str, titulo: str) -> Path:
    """Salva as anotações em anotacoes/AAAA-MM-DD-<slug-do-titulo>-<id-do-video>.md."""
    pasta = Path("anotacoes")
    pasta.mkdir(exist_ok=True)
    nome = f"{date.today().isoformat()}-{slugificar(titulo)}-{video_id}.md"
    caminho = pasta / nome
    caminho.write_text(anotacoes, encoding="utf-8")
    return caminho


def main() -> None:
    if len(sys.argv) < 2:
        print("Uso: python main.py <url-do-video>")
        sys.exit(1)

    url = sys.argv[1]

    try:
        video_id = extrair_id_video(url)
        texto = baixar_transcricao(video_id)
    except Exception as erro:
        print(f"Não consegui baixar a transcrição: {erro}")
        print("Confira se o link está certo e se o vídeo tem legendas.")
        sys.exit(1)

    print("Gerando anotações com IA, aguarde...")
    anotacoes = gerar_anotacoes(texto)

    try:
        titulo = buscar_titulo_video(url)
    except Exception:
        titulo = "video-sem-titulo"

    cabecalho = f"# {titulo}\n\nFonte: {url}\n\n"
    caminho = salvar_anotacoes(cabecalho + anotacoes, video_id, titulo)
    print(f"Anotações salvas em: {caminho}")

if __name__ == "__main__":
    main()