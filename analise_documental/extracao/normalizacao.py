import re


def normalizar(texto: str) -> str:
    texto = texto.replace("\r\n", "\n").replace("\r", "\n")

    texto = re.sub(r"[ \t]+", " ", texto)

    texto = re.sub(r"\n{3,}", "\n\n", texto)

    linhas = [linha.strip() for linha in texto.split("\n")]
    texto = "\n".join(linhas)

    return texto.strip()
