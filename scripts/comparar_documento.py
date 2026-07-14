#!/usr/bin/env python
"""
Script para verificação de minutas de documentos administrativos.

Uso:
    python scripts/comparar_documento.py minuta.pdf spec.yaml
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))

from analise_documental.comparacao import comparar_com_especificacao
from analise_documental.especificacao import carregar_especificacao
from analise_documental.leitores.markdown import ler_markdown
from analise_documental.leitores.pdf import ler_pdf
from analise_documental.normalizacao import normalizar
from analise_documental.parser.secoes import parsear_secoes
from analise_documental.relatorio import gerar_relatorio_especificacao


def main():
    if len(sys.argv) != 3:
        print("Uso: python scripts/comparar_documento.py <minuta.pdf> <spec.yaml>")
        sys.exit(1)

    caminho_minuta = sys.argv[1]
    caminho_spec = sys.argv[2]

    if not Path(caminho_minuta).exists():
        print(f"Erro: arquivo não encontrado: {caminho_minuta}")
        sys.exit(1)

    if not Path(caminho_spec).exists():
        print(f"Erro: arquivo não encontrado: {caminho_spec}")
        sys.exit(1)

    try:
        spec = carregar_especificacao(caminho_spec)

        texto_minuta = normalizar(ler_pdf(caminho_minuta))
        doc_minuta = parsear_secoes(
            texto_minuta,
            nome=Path(caminho_minuta).name,
            excluir_titulos=set(spec.document.exclude_sections),
        )

        doc_modelo = None
        if spec.document.model_file:
            dir_spec = Path(caminho_spec).parent
            caminho_modelo = dir_spec / spec.document.model_file
            if caminho_modelo.exists():
                doc_modelo = ler_markdown(caminho_modelo)

        resultado = comparar_com_especificacao(doc_minuta, spec, modelo=doc_modelo)
        relatorio = gerar_relatorio_especificacao(resultado)

        print(relatorio)

    except FileNotFoundError as e:
        print(f"Erro: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"Erro: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Erro inesperado: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
