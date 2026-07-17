from pathlib import Path


def ler_docx(caminho: str | Path) -> str:
    from docx import Document

    caminho = Path(caminho)
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")

    try:
        doc = Document(str(caminho))
    except Exception as e:
        raise ValueError(f"Arquivo DOCX inválido: {e}")

    paragrafos = [p.text for p in doc.paragraphs]
    texto = "\n".join(paragrafos)

    if not texto.strip():
        raise ValueError("O arquivo DOCX não contém texto.")

    return texto
