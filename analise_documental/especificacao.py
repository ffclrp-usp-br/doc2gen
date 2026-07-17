from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

from analise_documental.modelos import clause_id_para_secao


@dataclass
class ValidationSpec:
    type: str = "exact"
    variants: str | None = None
    placeholder_detection: str | None = None


@dataclass
class ClauseSpec:
    id: str
    occurrence: str = "required"
    validation: ValidationSpec = field(default_factory=ValidationSpec)
    children: list[ClauseSpec] = field(default_factory=list)

    @property
    def section_id(self) -> str:
        return clause_id_para_secao(self.id)

    def all_ids(self) -> list[str]:
        ids = [self.section_id]
        for child in self.children:
            ids.extend(child.all_ids())
        return ids

    def flatten(self) -> list[ClauseSpec]:
        result = [self]
        for child in self.children:
            result.extend(child.flatten())
        return result


@dataclass
class DocumentSpec:
    id: str
    model_file: str | None = None
    exclude_sections: list[str] = field(default_factory=list)


@dataclass
class Especificacao:
    version: int
    document: DocumentSpec
    clauses: list[ClauseSpec]
    variants: dict[str, list[dict]] = field(default_factory=dict)

    @property
    def all_clause_ids(self) -> list[str]:
        ids: list[str] = []
        for clause in self.clauses:
            ids.extend(clause.all_ids())
        return ids

    def find_clause_by_section_id(self, section_id: str) -> ClauseSpec | None:
        flat = []
        for clause in self.clauses:
            flat.extend(clause.flatten())
        for c in flat:
            if c.section_id == section_id:
                return c
        return None


def _parse_validation(data: dict | None) -> ValidationSpec:
    if not data:
        return ValidationSpec()
    return ValidationSpec(
        type=data.get("type", "exact"),
        variants=data.get("variants"),
        placeholder_detection=data.get("placeholder_detection"),
    )


def _parse_clause(data: dict) -> ClauseSpec:
    children_data = data.get("children", []) or []
    return ClauseSpec(
        id=data["id"],
        occurrence=data.get("occurrence", "required"),
        validation=_parse_validation(data.get("validation")),
        children=[_parse_clause(c) for c in children_data],
    )


def carregar_especificacao(caminho: str | Path) -> Especificacao:
    caminho = Path(caminho)
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")

    with open(caminho, encoding="utf-8") as f:
        dados = yaml.safe_load(f)

    document_data = dados.get("document", {})
    document = DocumentSpec(
        id=document_data.get("id", ""),
        model_file=document_data.get("model_file"),
        exclude_sections=document_data.get("exclude_sections", []),
    )

    clauses = [_parse_clause(c) for c in dados.get("clauses", [])]

    return Especificacao(
        version=dados.get("version", 1),
        document=document,
        clauses=clauses,
        variants=dados.get("variants", {}),
    )
