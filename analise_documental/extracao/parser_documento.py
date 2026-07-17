import re

from analise_documental.extracao.modelos import (
    Alternativa,
    DocumentoExtracao,
    SecaoExtracao,
    TipoSecao,
)

PADRAO_SECAO = re.compile(
    r"^(\d+(?:\.\d+)*)\.\s*([A-ZÁÉÍÓÚÂÊÔÃÕÇa-záéíóúâêôãõç].+)",
    re.IGNORECASE,
)

PADRAO_PLACEHOLDER = re.compile(r"\[([^\]]+)\]")

PADRAO_CONDICIONAL = re.compile(
    r"^\[(INCLUIR|EXCLUIR|CASO|SE|OBS)",
    re.IGNORECASE,
)


def _extrair_placeholders(texto: str) -> list[str]:
    return PADRAO_PLACEHOLDER.findall(texto)


def _detectar_tipo(linha: str, proximas_linhas: list[str]) -> TipoSecao:
    if PADRAO_CONDICIONAL.match(linha):
        return TipoSecao.CONDICIONAL

    idx_ou = _buscar_ou(proximas_linhas)
    if idx_ou is not None:
        return TipoSecao.ALTERNATIVA

    return TipoSecao.OBRIGATORIA


def _buscar_ou(linhas: list[str]) -> int | None:
    for i, linha in enumerate(linhas):
        if linha.strip() == "OU":
            return i
    return None


def _extrair_alternativas(bloco: str) -> list[Alternativa]:
    partes = re.split(r"\nOU\n", bloco, flags=re.IGNORECASE)
    alternativas = []

    for i, parte in enumerate(partes):
        parte = parte.strip()
        if not parte:
            continue

        linhas = parte.split("\n")
        titulo = linhas[0].strip() if linhas else f"Alternativa {i + 1}"
        texto = "\n".join(linhas[1:]).strip() if len(linhas) > 1 else parte

        alternativas.append(Alternativa(titulo=titulo, texto=texto))

    return alternativas


def _extrair_observacoes(texto: str) -> tuple[str, list[str]]:
    observacoes = []
    linhas_normais = []

    for linha in texto.split("\n"):
        if PADRAO_CONDICIONAL.match(linha):
            observacoes.append(linha.strip())
        else:
            linhas_normais.append(linha)

    return "\n".join(linhas_normais), observacoes


def parsear_documento(texto: str, nome: str = "", paginas: int = 0) -> DocumentoExtracao:
    linhas = texto.split("\n")
    titulos: list[tuple[int, str, str]] = []

    for i, linha in enumerate(linhas):
        linha_strip = linha.strip()
        if not linha_strip:
            continue

        match = PADRAO_SECAO.match(linha_strip)
        if match:
            identificador = match.group(1)
            titulo = match.group(2).strip()
            titulos.append((i, identificador, titulo))

    if not titulos:
        secao = SecaoExtracao(
            identificador="COMPLETO",
            titulo="Documento completo",
            texto=texto,
        )
        return DocumentoExtracao(nome=nome, paginas=paginas, secoes=[secao])

    secoes: list[SecaoExtracao] = []

    for idx, (i, identificador, titulo) in enumerate(titulos):
        inicio = i + 1
        fim = titulos[idx + 1][0] if idx + 1 < len(titulos) else len(linhas)
        bloco = "\n".join(linhas[inicio:fim]).strip()

        bloco_limpo, observacoes = _extrair_observacoes(bloco)

        placeholders = _extrair_placeholders(bloco_limpo)

        idx_ou = _buscar_ou(bloco_limpo.split("\n"))
        if idx_ou is not None:
            tipo = TipoSecao.ALTERNATIVA
            alternativas = _extrair_alternativas(bloco_limpo)
            texto_secao = bloco_limpo
        elif PADRAO_CONDICIONAL.match(bloco_limpo.split("\n")[0] if bloco_limpo else ""):
            tipo = TipoSecao.CONDICIONAL
            alternativas = []
            texto_secao = bloco_limpo
        else:
            tipo = TipoSecao.OBRIGATORIA
            alternativas = []
            texto_secao = bloco_limpo

        secao = SecaoExtracao(
            identificador=identificador,
            titulo=titulo,
            texto=texto_secao,
            tipo=tipo,
            observacoes=observacoes,
            placeholders=placeholders,
            alternativas=alternativas,
        )
        secoes.append(secao)

    return DocumentoExtracao(nome=nome, paginas=paginas, secoes=secoes)
