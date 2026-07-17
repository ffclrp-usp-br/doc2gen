from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from analise_documental.extracao.modelos import DocumentoExtracao


def _limpar_dict(d: dict) -> dict:
    resultado = {}
    for chave, valor in d.items():
        if isinstance(valor, list):
            valor_limpo = [_limpar_dict(item) if isinstance(item, dict) else item for item in valor]
            if valor_limpo:
                resultado[chave] = valor_limpo
        elif isinstance(valor, dict):
            valor_limpo = _limpar_dict(valor)
            if valor_limpo:
                resultado[chave] = valor_limpo
        elif valor is not None and valor != "" and valor != []:
            resultado[chave] = valor
    return resultado


def exportar_json(documento: DocumentoExtracao, caminho: str | Path | None = None) -> str:
    dados = asdict(documento)

    dados_limpos = _limpar_dict(dados)

    json_str = json.dumps(dados_limpos, ensure_ascii=False, indent=4)

    if caminho is not None:
        caminho = Path(caminho)
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(json_str, encoding="utf-8")

    return json_str
