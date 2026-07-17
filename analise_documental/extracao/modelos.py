from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class TipoSecao(str, Enum):
    OBRIGATORIA = "obrigatoria"
    CONDICIONAL = "condicional"
    ALTERNATIVA = "alternativa"


@dataclass
class Alternativa:
    titulo: str
    texto: str


@dataclass
class SecaoExtracao:
    identificador: str
    titulo: str
    texto: str
    tipo: TipoSecao = TipoSecao.OBRIGATORIA
    observacoes: list[str] = field(default_factory=list)
    placeholders: list[str] = field(default_factory=list)
    alternativas: list[Alternativa] = field(default_factory=list)
    filhos: list[SecaoExtracao] = field(default_factory=list)


@dataclass
class DocumentoExtracao:
    nome: str
    paginas: int
    secoes: list[SecaoExtracao] = field(default_factory=list)
