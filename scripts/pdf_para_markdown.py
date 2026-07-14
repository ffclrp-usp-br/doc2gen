#!/usr/bin/env python
"""
Converte um PDF para Markdown com normalização de conteúdo.

Uso:
    python scripts/pdf_para_markdown.py input.pdf
    python scripts/pdf_para_markdown.py input.pdf -o output.md
"""
import argparse
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))

from analise_documental.leitores.pdf import ler_pdf


def _normalizar_espacos(texto: str) -> str:
    texto = texto.replace("\r\n", "\n").replace("\r", "\n")
    texto = re.sub(r"[ \t]+", " ", texto)
    texto = re.sub(r" +\n", "\n", texto)
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    return texto


def _remover_artefatos_pagina(texto: str) -> str:
    padroes = [
        r"^Página\s+\d+\s*\|\s*\d+\s*$",
        r"^Pagina\s+\d+\s*\|\s*\d+\s*$",
        r"^Page\s+\d+\s+of\s+\d+\s*$",
        r"^-\s*Página\s+\d+\s*-\s*$",
        r"^\d+\s*\|\s*\d+$",
    ]
    linhas = texto.split("\n")
    linhas_filtradas = []
    for linha in linhas:
        linha_strip = linha.strip()
        skip = False
        for padrao in padroes:
            if re.match(padrao, linha_strip, re.IGNORECASE):
                skip = True
                break
        if not skip:
            linhas_filtradas.append(linha)
    return "\n".join(linhas_filtradas)


def _normalizar_caracteres(texto: str) -> str:
    texto = unicodedata.normalize("NFC", texto)
    texto = texto.replace("\u00A0", " ")
    texto = texto.replace("\u200B", "")
    texto = texto.replace("\uFEFF", "")
    return texto


def _remover_linhas_repetidas(texto: str) -> str:
    linhas = texto.split("\n")
    if len(linhas) < 10:
        return texto

    contagem: dict[str, int] = {}
    for linha in linhas:
        stripped = linha.strip()
        if stripped and len(stripped) > 20:
            contagem[stripped] = contagem.get(stripped, 0) + 1

    repetidas = {l for l, c in contagem.items() if c >= 3}

    linhas_filtradas = []
    vistas: set[str] = set()
    for linha in linhas:
        stripped = linha.strip()
        if stripped in repetidas:
            if stripped not in vistas:
                vistas.add(stripped)
                linhas_filtradas.append(linha)
        else:
            linhas_filtradas.append(linha)
    return "\n".join(linhas_filtradas)


def normalizar_pdf(texto: str) -> str:
    texto = _normalizar_espacos(texto)
    texto = _remover_artefatos_pagina(texto)
    texto = _normalizar_caracteres(texto)
    texto = _remover_linhas_repetidas(texto)
    return texto.strip()


def _detectar_secao(linha: str) -> tuple[str, str] | None:
    linha = linha.strip()
    if not linha:
        return None

    match_num = re.match(r"^(\d+(?:\.\d+)*)\.\s+(.+)", linha)
    if match_num:
        numeracao = match_num.group(1)
        titulo = match_num.group(2).strip()
        clause_id = "clause_" + numeracao.replace(".", "_")
        return (clause_id, titulo)

    return None


def pdf_para_estruturado(texto: str) -> str:
    linhas = texto.split("\n")
    blocos: list[dict] = []
    bloco_atual: dict | None = None

    for linha in linhas:
        secao = _detectar_secao(linha)
        if secao:
            clause_id, titulo = secao
            if bloco_atual is not None:
                blocos.append(bloco_atual)
            bloco_atual = {
                "id": clause_id,
                "texto": titulo,
            }
        elif bloco_atual is not None:
            stripped = linha.strip()
            if stripped:
                bloco_atual["texto"] += " " + stripped

    if bloco_atual is not None:
        blocos.append(bloco_atual)

    agrupados: list[dict] = []
    for bloco in blocos:
        if agrupados and agrupados[-1]["id"] == bloco["id"]:
            agrupados[-1]["variants"].append(bloco["texto"])
        else:
            agrupados.append({
                "id": bloco["id"],
                "variants": [bloco["texto"]],
            })

    saida: list[str] = []
    for bloco in agrupados:
        saida.append("---")
        saida.append(f"id: {bloco['id']}")
        saida.append("---")
        saida.append("")

        if len(bloco["variants"]) == 1:
            saida.append(bloco["variants"][0])
        else:
            for i, texto_variant in enumerate(bloco["variants"], start=1):
                saida.append(f":::variant variant_{i}")
                saida.append("")
                saida.append(texto_variant)
                saida.append("")
                saida.append(":::")
                saida.append("")

    return "\n".join(saida)


def main():
    parser = argparse.ArgumentParser(
        description="Converte um PDF para Markdown"
    )
    parser.add_argument("arquivo", help="Caminho do PDF de entrada")
    parser.add_argument(
        "-o", "--output",
        help="Caminho do arquivo de saída (padrão: <nome>.md)",
        default=None,
    )
    args = parser.parse_args()

    entrada = Path(args.arquivo)
    if not entrada.exists():
        print(f"Erro: arquivo não encontrado: {entrada}", file=sys.stderr)
        sys.exit(1)

    if args.output:
        saida = Path(args.output)
    else:
        saida = entrada.with_suffix(".md")

    try:
        print(f"Lendo PDF: {entrada}")
        texto_bruto = ler_pdf(entrada)
        print(f"  {len(texto_bruto)} caracteres extraídos")

        print("Normalizando conteúdo...")
        texto = normalizar_pdf(texto_bruto)
        print(f"  {len(texto)} caracteres após normalização")

        print("Convertendo para Markdown...")
        markdown = pdf_para_estruturado(texto)

        saida.parent.mkdir(parents=True, exist_ok=True)
        saida.write_text(markdown, encoding="utf-8")

        print(f"Criado: {saida}")

    except FileNotFoundError as e:
        print(f"Erro: {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"Erro: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Erro inesperado: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
