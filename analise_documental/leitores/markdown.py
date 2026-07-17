import re
from pathlib import Path

from analise_documental.modelos import (
    PADRAO_ALTERNATIVE,
    Alternativa,
    Documento,
    GrupoAlternativas,
    Secao,
    clause_id_para_secao,
)
from analise_documental.normalizacao import normalizar_comparacao


def ler_markdown(caminho: str | Path) -> Documento:
    caminho = Path(caminho)
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")

    texto = caminho.read_text(encoding="utf-8")
    if not texto.strip():
        raise ValueError("O arquivo markdown está vazio.")

    blocos = _parsear_blocos_frontmatter(texto)

    secoes = []
    grupos = []

    for bloco in blocos:
        clause_id = bloco["id"]
        bloco_type = bloco.get("type")
        texto_limpo = bloco.get("texto", "").strip()

        if bloco_type == "alternatives" or clause_id.startswith("group_"):
            grupo = _parsear_grupo(clause_id, texto_limpo)
            grupos.append(grupo)
        else:
            section_id = clause_id_para_secao(clause_id)
            secoes.append(
                Secao(
                    identificador=section_id,
                    titulo=clause_id,
                    texto=normalizar_comparacao(texto_limpo),
                )
            )

    return Documento(nome=caminho.name, secoes=secoes, grupos=grupos)


def _parsear_grupo(grupo_id: str, texto: str) -> GrupoAlternativas:
    alternativas = []

    for match in PADRAO_ALTERNATIVE.finditer(texto):
        alt_id = match.group(1).strip()
        conteudo = match.group(2).strip()

        secoes = _parsear_secoes_do_grupo(conteudo)
        alternativas.append(
            Alternativa(id=alt_id, secoes=secoes)
        )

    return GrupoAlternativas(id=grupo_id, alternativas=alternativas)


def _parsear_secoes_do_grupo(texto: str) -> list[Secao]:
    secoes = []

    padrao_clause = re.compile(
        r":::clause\s+id=(\S+)\s*\n(.*?)(?=:::clause|:::|\Z)",
        re.DOTALL,
    )

    for match in padrao_clause.finditer(texto):
        clause_id = match.group(1).strip()
        conteudo = match.group(2).strip()

        section_id = clause_id_para_secao(clause_id)
        secoes.append(
            Secao(
                identificador=section_id,
                titulo=clause_id,
                texto=conteudo,
            )
        )

    return secoes


def _parsear_blocos_frontmatter(texto: str) -> list[dict]:
    blocos = []
    padrao = re.compile(
        r"^---\s*\nid:\s*(\S+)\s*\n(?:type:\s*(\S+)\s*\n)?---\s*\n(.*?)(?=^---\s*$|\Z)",
        re.MULTILINE | re.DOTALL,
    )

    for match in padrao.finditer(texto):
        clause_id = match.group(1)
        bloco_type = match.group(2)
        conteudo = match.group(3).strip()

        bloco = {"id": clause_id, "texto": conteudo}
        if bloco_type:
            bloco["type"] = bloco_type

        blocos.append(bloco)

    return blocos
