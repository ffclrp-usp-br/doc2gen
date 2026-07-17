from analise_documental.modelos import ResultadoComparacao, ResultadoSecao, TipoSecao


def _truncar(texto: str, limite: int = 250) -> str:
    if not texto:
        return ""
    texto_limpo = " ".join(texto.split())
    if len(texto_limpo) <= limite:
        return texto_limpo
    return texto_limpo[:limite] + "..."


def _formatar_inconsistencia(sec: ResultadoSecao) -> str:
    if not sec.inconsistencia:
        return ""
    if sec.inconsistencia == "NUMERACAO_INCORRETA":
        return f"  INCONSISTENCIA: Numeracao incorreta (secao deveria ter outro numero)"
    if sec.inconsistencia == "DUPLICADA":
        return f"  INCONSISTENCIA: Multiplas secoes com mesmo numero"
    return f"  INCONSISTENCIA: {sec.inconsistencia}"


def gerar_relatorio_especificacao(resultado: ResultadoComparacao) -> str:
    linhas = []

    linhas.append(f"Especificacao: {resultado.nome_modelo}")
    linhas.append(f"Minuta: {resultado.nome_minuta}")
    linhas.append("")
    linhas.append("-" * 60)

    for sec in resultado.secoes:

        ''' '''
        if not sec.identificador.startswith("1"):
            continue
        

        ocorrencia = f" ({sec.ocorrencia})" if sec.ocorrencia else ""
        tipo_val = f", {sec.tipo_validacao}" if sec.tipo_validacao else ""

        if sec.tipo == TipoSecao.IGUAL:
            linhas.append(f"{sec.identificador}: OK")
            linhas.append("-" * 60)
            continue
        elif sec.tipo == TipoSecao.NOVA:
            linhas.append(f"{sec.identificador}: NOVA")
        elif sec.tipo == TipoSecao.ALTERADA:
            sim = f", {sec.similaridade:.1f}%" if sec.similaridade is not None else ""
            linhas.append(f"{sec.identificador}: ALTERADA{sim} SIMILARIDADE")
        elif sec.tipo == TipoSecao.PREENCHIDA:
            sim = f", {sec.similaridade:.1f}%" if sec.similaridade is not None else ""
            linhas.append(f"{sec.identificador}: PREENCHIDA{sim} SIMILARIDADE")
        elif sec.tipo == TipoSecao.AUSENTE:
            linhas.append(f"{sec.identificador}: AUSENTE")
        elif sec.tipo == TipoSecao.SUPRIMIDA:
            linhas.append(f"{sec.identificador}: SUPRIMIDA (opcional não utilizada)")
        elif sec.tipo == TipoSecao.NOVA:
            linhas.append(f"{sec.identificador}: NOVA")

        '''
        if sec.inconsistencia:
            linhas.append(_formatar_inconsistencia(sec))

        if sec.variant_selecionada:
            linhas.append(f"  Variante: {sec.variant_selecionada}")

        if sec.alternativa_selecionada:
            linhas.append(f"  Alternativa: {sec.alternativa_selecionada}")

        if sec.grupo_id:
            linhas.append(f"  Grupo: {sec.grupo_id}")

        if sec.placeholders:
            linhas.append(f"  Placeholders: {', '.join(sec.placeholders)}")

        if sec.texto_modelo and sec.tipo != TipoSecao.NOVA:
            linhas.append(f"  Modelo: {_truncar(sec.texto_modelo)}")
        
        if sec.texto_minuta and sec.tipo != TipoSecao.AUSENTE:
            linhas.append(f"  Minuta: {_truncar(sec.texto_minuta)}")
        '''
        linhas.append("-" * 60)

    obrig = sum(1 for s in resultado.secoes if s.ocorrencia == "required")
    opcional = sum(1 for s in resultado.secoes if s.ocorrencia == "optional")
    presentes = sum(1 for s in resultado.secoes if s.tipo in (TipoSecao.IGUAL, TipoSecao.ALTERADA, TipoSecao.PREENCHIDA))
    ausentes = sum(1 for s in resultado.secoes if s.tipo == TipoSecao.AUSENTE)
    suprimidas = sum(1 for s in resultado.secoes if s.tipo == TipoSecao.SUPRIMIDA)
    novas = sum(1 for s in resultado.secoes if s.tipo == TipoSecao.NOVA)
    inconsistencias = sum(1 for s in resultado.secoes if s.inconsistencia)

    linhas.append("")
    linhas.append("RESUMO:")
    linhas.append(f"  Obrigatorias: {obrig}")
    linhas.append(f"  Opcionais: {opcional}")
    linhas.append(f"  Presentes: {presentes}")
    linhas.append(f"  Ausentes: {ausentes}")
    linhas.append(f"  Suprimidas (opcionais): {suprimidas}")
    linhas.append(f"  Novas (fora da spec): {novas}")
    if inconsistencias:
        linhas.append(f"  Inconsistencias: {inconsistencias}")

    return "\n".join(linhas)
