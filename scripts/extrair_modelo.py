#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))

from analise_documental.extracao.exportador_json import exportar_json
from analise_documental.extracao.leitor_pdf import ler_pdf
from analise_documental.extracao.normalizacao import normalizar
from analise_documental.extracao.parser_documento import parsear_documento


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Extrai estrutura de modelo oficial PDF para JSON"
    )
    parser.add_argument("arquivo", help="Caminho do PDF de entrada")
    parser.add_argument(
        "-o", "--output",
        help="Caminho do JSON de saída (padrão: <nome>.json)",
        default=None,
    )
    args = parser.parse_args()

    entrada = Path(args.arquivo)

    if args.output:
        saida = Path(args.output)
    else:
        saida = entrada.with_suffix(".json")

    try:
        print(f"Lendo PDF: {entrada}")
        texto_bruto, paginas = ler_pdf(entrada)
        print(f"  {paginas} página(s), {len(texto_bruto)} caracteres")

        print("Normalizando texto...")
        texto = normalizar(texto_bruto)

        print("Extraindo estrutura...")
        documento = parsear_documento(texto, nome=entrada.name, paginas=paginas)

        print(f"  {len(documento.secoes)} seção(ões) encontrada(s)")

        for s in documento.secoes:
            print(f"    {s.identificador}: [{s.tipo.value}] {s.titulo[:60]}")

        print(f"Exportando JSON: {saida}")
        exportar_json(documento, saida)

        print("Concluído!")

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
