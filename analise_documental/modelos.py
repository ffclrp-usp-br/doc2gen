from dataclasses import dataclass, field
import re


def clause_id_para_secao(clause_id: str) -> str:
    return clause_id.removeprefix("clause_").replace("_", ".")


PADRAO_ALTERNATIVE = re.compile(
    r":::alternative\s+id=(\S+)\s*\n(?:.*?\n)*?(.*?)(?=:::alternative|:::\s*$|\Z)",
    re.MULTILINE | re.DOTALL,
)

PADRAO_VARIANT = re.compile(
    r":::variant\s+(\S+)\s*\n(.*?)(?=:::|\Z)",
    re.DOTALL,
)


@dataclass
class Secao:
    identificador: str
    titulo: str
    texto: str


@dataclass
class Alternativa:
    id: str
    secoes: list[Secao] = field(default_factory=list)


@dataclass
class GrupoAlternativas:
    id: str
    tipo: str = "alternatives"
    alternativas: list[Alternativa] = field(default_factory=list)


@dataclass
class Documento:
    nome: str
    secoes: list[Secao] = field(default_factory=list)
    grupos: list[GrupoAlternativas] = field(default_factory=list)


class TipoSecao:
    IGUAL = "IGUAL"
    ALTERADA = "ALTERADA"
    AUSENTE = "AUSENTE"
    NOVA = "NOVA"
    PREENCHIDA = "PREENCHIDA"
    SUPRIMIDA = "SUPRIMIDA"


@dataclass
class ResultadoSecao:
    tipo: str
    identificador: str | None = None
    titulo_modelo: str | None = None
    titulo_minuta: str | None = None
    similaridade: float | None = None
    numero_modelo: int | None = None
    numero_minuta: int | None = None
    ocorrencia: str | None = None
    tipo_validacao: str | None = None
    texto_modelo: str | None = None
    texto_minuta: str | None = None
    placeholders: list[str] = field(default_factory=list)
    inconsistencia: str | None = None
    variant_selecionada: str | None = None
    grupo_id: str | None = None
    alternativa_selecionada: str | None = None


@dataclass
class ResultadoComparacao:
    nome_modelo: str
    nome_minuta: str
    total_secoes_modelo: int
    total_secoes_minuta: int
    secoes: list[ResultadoSecao] = field(default_factory=list)
