import re
import unicodedata

PADROES_PAGE_NUMBER = [
    r"^P\s*[áa]\s*g\s*i\s*n?\s*a\s+\d+\s*\|\s*\d+$",
    r"^\d+\s*\|\s*\d+$",
    r"^Page\s+\d+\s+of\s+\d+$",
    r"^P\s*[áa]\s*g\s*i\s*n?\s*a\s+\d+\s+de\s+\d+$",
    r"^\d+\s+de\s+\d+$",
    r"^-\s*P\s*[áa]\s*g\s*i\s*n?\s*a\s+\d+\s*-\s*$",
]

RE_PAGE_NUMBER = [re.compile(p, re.IGNORECASE) for p in PADROES_PAGE_NUMBER]


def _normalizar_extracao_pdf(texto: str) -> str:
    texto = re.sub(r"(?<=\bP)\s+á\s+g\s+i\s*n?\s*a\b", "ágina", texto)
    texto = re.sub(r"(?<=\bP)\s+a\s+g\s*i\s*n?\s*a\b", "agina", texto)
    texto = re.sub(r"\bno\s+(\d)", r"nº \1", texto)
    texto = re.sub(r"\bn\.o\s+(\d)", r"nº \1", texto)
    return texto


def _remover_page_numbers(texto: str) -> str:
    texto = _normalizar_extracao_pdf(texto)
    linhas = texto.split("\n")
    filtradas = []
    for linha in linhas:
        if any(p.match(linha.strip()) for p in RE_PAGE_NUMBER):
            continue
        filtradas.append(linha)
    return "\n".join(filtradas)


def _normalizar_base(texto: str) -> str:
    texto = unicodedata.normalize("NFKC", texto)
    texto = re.sub(r"º", "o", texto)
    texto = re.sub(r"ª", "a", texto)
    return texto


def normalizar_comparacao(texto: str) -> str:
    if not texto:
        return ""
    texto = _normalizar_base(texto)
    texto = re.sub(r"\s+", " ", texto).strip()
    return texto


def normalizar(texto: str) -> str:
    texto = _normalizar_base(texto)
    texto = texto.replace("\r\n", "\n").replace("\r", "\n")
    texto = re.sub(r"[ \t]+", " ", texto)
    texto = re.sub(r"\n[ \t]*\n", "\n\n", texto)
    linhas = [linha.strip() for linha in texto.split("\n")]
    texto = "\n".join(linhas)
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    texto = _remover_page_numbers(texto)
    return texto.strip()
