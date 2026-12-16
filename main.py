import sys
from urllib.parse import parse_qs, urlparse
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

    print(f"Transcrição do vídeo {video_id} ({len(texto)} caracteres):\n")
    print(texto[:2000]) # mostra só o começo, para conferir

if __name__ == "__main__":
    main()