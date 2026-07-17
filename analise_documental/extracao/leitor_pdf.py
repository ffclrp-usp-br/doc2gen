from pathlib import Path

import pdfplumber


def ler_pdf(caminho: str | Path) -> tuple[str, int]:
    caminho = Path(caminho)

    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")

    if not caminho.suffix.lower() == ".pdf":
        raise ValueError(f"Arquivo não é PDF: {caminho}")

    with pdfplumber.open(caminho) as pdf:
        paginas = len(pdf.pages)
        textos = []

        for page in pdf.pages:
            texto = page.extract_text()
            if texto:
                textos.append(texto)

    if not textos:
        raise ValueError(f"Nenhum texto extraído do PDF: {caminho}")

    return "\n".join(textos), paginas
