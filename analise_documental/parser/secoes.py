import re

from analise_documental.modelos import Documento, Secao

PADRAO_NUMERACAO = re.compile(
    r"^(\d+(?:\.\d+)*)\.\s*([A-ZÁÉÍÓÚÂÊÔÃÕÇa-záéíóúâêôãõç].+)",
    re.IGNORECASE,
)

PADRAO_CAPS = re.compile(
    r"^([A-ZÁÉÍÓÚÂÊÔÃÕÇ][A-ZÁÉÍÓÚÂÊÔÃÕÇ\s\-]{5,})$",
)

PADRAO_TITULO_STANDALONE = re.compile(
    r"^([A-ZÁÉÍÓÚÂÊÔÃÕÇ][a-záéíóúâêôãõç]+)$",
)


def parsear_secoes(
    texto: str,
    nome: str = "",
    excluir_titulos: set[str] | None = None,
) -> Documento:
    linhas = texto.split("\n")

    titulos_numerados: list[tuple[int, str, str]] = []
    titulos_caps: list[tuple[int, str, str]] = []
    linhas_excluidas: set[int] = set()

    titulos_excluidos = {t.lower() for t in excluir_titulos} if excluir_titulos else set()

    for i, linha in enumerate(linhas):
        linha_strip = linha.strip()
        if not linha_strip:
            continue

        match_num = PADRAO_NUMERACAO.match(linha_strip)
        if match_num:
            identificador = match_num.group(1)
            titulo = match_num.group(2).strip()
            if titulo.lower() in titulos_excluidos:
                linhas_excluidas.add(i)
            else:
                titulos_numerados.append((i, identificador, titulo))
            continue

        match_caps = PADRAO_CAPS.match(linha_strip)
        if match_caps:
            titulo = linha_strip
            if titulo.lower() in titulos_excluidos:
                linhas_excluidas.add(i)
            else:
                titulos_caps.append((i, titulo, titulo))
            continue

        match_standalone = PADRAO_TITULO_STANDALONE.match(linha_strip)
        if match_standalone:
            titulo = linha_strip
            if titulo.lower() in titulos_excluidos:
                linhas_excluidas.add(i)
            else:
                titulos_caps.append((i, titulo, titulo))
            continue

        if titulos_excluidos and linha_strip.lower() in titulos_excluidos:
            linhas_excluidas.add(i)

    if titulos_numerados:
        titulos_indices = list(titulos_numerados)
    elif titulos_caps:
        titulos_indices = [(i, str(idx + 1), titulo) for idx, (i, _, titulo) in enumerate(titulos_caps)]
    else:
        texto_completo = "\n".join(linhas)
        secao = Secao(identificador="COMPLETO", titulo="Documento completo", texto=texto_completo)
        return Documento(nome=nome, secoes=[secao])

    secoes = []
    for idx, (i, identificador, titulo) in enumerate(titulos_indices):
        inicio = i + 1
        fim = titulos_indices[idx + 1][0] if idx + 1 < len(titulos_indices) else len(linhas)
        linhas_secao = [
            linha for j, linha in enumerate(linhas[inicio:fim])
            if (inicio + j) not in linhas_excluidas
        ]
        texto_secao = "\n".join(linhas_secao).strip()
        texto_completo = (titulo + " " + texto_secao).strip()
        secoes.append(Secao(identificador=identificador, titulo="", texto=texto_completo))

    return Documento(nome=nome, secoes=secoes)
