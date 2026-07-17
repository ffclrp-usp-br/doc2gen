from pathlib import Path


def _filtrar_headers_footers(
    paginas: list[str],
    min_paginas: int = 3,
    min_tamanho: int = 10,
) -> list[str]:
    if len(paginas) < min_paginas:
        return paginas

    linhas_por_pagina: list[list[str]] = []
    contagem: dict[str, int] = {}

    for texto in paginas:
        linhas = [l.strip() for l in texto.split("\n") if l.strip()]
        linhas_por_pagina.append(linhas)
        for l in linhas:
            if len(l) >= min_tamanho:
                contagem[l] = contagem.get(l, 0) + 1

    repetidas = {l for l, c in contagem.items() if c >= min_paginas}

    resultado = []
    for linhas in linhas_por_pagina:
        filtradas = [l for l in linhas if l not in repetidas]
        resultado.append("\n".join(filtradas))

    return resultado


def ler_pdf(caminho: str | Path) -> str:
    import pdfplumber

    caminho = Path(caminho)
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")

    try:
        textos = []
        with pdfplumber.open(str(caminho)) as pdf:
            for pagina in pdf.pages:
                texto_pagina = pagina.extract_text()
                if texto_pagina:
                    textos.append(texto_pagina)
    except Exception as e:
        raise ValueError(f"Erro ao ler PDF: {e}")

    textos = _filtrar_headers_footers(textos)

    texto = "\n".join(textos)

    if not texto.strip():
        raise ValueError("O arquivo PDF não contém texto extraível.")

    return texto
