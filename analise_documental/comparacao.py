import re

from rapidfuzz import fuzz

from analise_documental.especificacao import Especificacao
from analise_documental.modelos import (
    PADRAO_ALTERNATIVE,
    PADRAO_VARIANT,
    Documento,
    GrupoAlternativas,
    ResultadoComparacao,
    ResultadoSecao,
    Secao,
    TipoSecao,
)

PADRAO_PLACEHOLDER = re.compile(r"\[([^\]]+)\]")

INCONSISTENCIA_NUMERACAO_INCORRETA = "NUMERACAO_INCORRETA"
INCONSISTENCIA_DUPLICADA = "DUPLICADA"


def _primeiro_paragrafo(texto: str) -> str:
    if not texto:
        return ""
    paragrafos = texto.split("\n\n")
    primeiro = paragrafos[0].strip()
    primeiro = re.sub(r"\n", " ", primeiro)
    primeiro = re.sub(r" +", " ", primeiro)
    return primeiro.strip()


def _agrupar_por_id(secoes: list[Secao]) -> dict[str, list[Secao]]:
    agrupado: dict[str, list[Secao]] = {}
    for s in secoes:
        agrupado.setdefault(s.identificador, []).append(s)
    return agrupado


def _construir_mapa_titulos(secoes_modelo: dict[str, Secao]) -> dict[str, str]:
    mapa: dict[str, str] = {}
    for sid, s in secoes_modelo.items():
        texto = s.texto.strip() if s.texto else ""
        if texto:
            mapa[texto.lower()] = sid
    return mapa


def _encontrar_secao_correta(
    opcoes: list[Secao],
    sid: str,
    s_modelo: Secao | None,
    mapa_titulos: dict[str, str],
) -> tuple[Secao | None, str | None]:
    if len(opcoes) == 1:
        return opcoes[0], None

    if s_modelo and s_modelo.texto:
        texto_modelo = s_modelo.texto.strip().lower()
        for s in opcoes:
            if s.titulo.strip().lower() == texto_modelo:
                return s, None

    for s in opcoes:
        titulo_lower = s.titulo.strip().lower()
        if titulo_lower in mapa_titulos:
            sid_esperado = mapa_titulos[titulo_lower]
            if sid_esperado != sid:
                return s, INCONSISTENCIA_NUMERACAO_INCORRETA

    return opcoes[0], None


def comparar_com_especificacao(
    minuta: Documento,
    spec: Especificacao,
    modelo: Documento | None = None,
    threshold: int = 40,
) -> ResultadoComparacao:
    secoes_minuta = _agrupar_por_id(minuta.secoes)
    secoes_modelo = {s.identificador: s for s in modelo.secoes} if modelo else {}
    spec_ids = set(spec.all_clause_ids)
    mapa_titulos = _construir_mapa_titulos(secoes_modelo) if modelo else {}

    secoes_resultado: list[ResultadoSecao] = []
    secoes_utilizadas: set[int] = set()

    THRESHOLD_CONTEUDO = 60

    grupos_processados = set()
    ids_grupo = set()

    for grupo in modelo.grupos if modelo else []:
        grupos_processados.add(grupo.id)
        for alt in grupo.alternativas:
            for s in alt.secoes:
                ids_grupo.add(s.identificador)

        resultados_grupo = _processar_grupo(
            grupo,
            minuta,
            modelo,
            spec,
            secoes_minuta,
            secoes_modelo,
            secoes_utilizadas,
            mapa_titulos,
            THRESHOLD_CONTEUDO,
        )
        secoes_resultado.extend(resultados_grupo)

    flat_clauses = []
    for clause in spec.clauses:
        flat_clauses.extend(clause.flatten())

    for clause in flat_clauses:
        sid = clause.section_id

        if sid in ids_grupo:
            continue

        opcoes = secoes_minuta.get(sid, [])

        s_modelo = secoes_modelo.get(sid) if modelo else None
        texto_mod_full = s_modelo.texto if s_modelo else None
        texto_mod = _primeiro_paragrafo(texto_mod_full) if texto_mod_full else None

        variants = []
        if clause.validation.type == "alternatives" and texto_mod_full:
            variants = _parsear_variants(texto_mod_full)
            if variants and texto_mod and texto_mod.startswith(":::"):
                texto_mod = _primeiro_paragrafo(variants[0][1])

        s_minuta = None
        inconsistencia = None
        encontrado_por_id = False

        if opcoes:
            encontrado_por_id = True
            s_minuta, inconsistencia = _encontrar_secao_correta(
                opcoes, sid, s_modelo, mapa_titulos
            )

            if s_minuta:
                texto_min_tmp = _primeiro_paragrafo(s_minuta.texto)
                if texto_mod and texto_min_tmp:
                    sim_id = float(fuzz.ratio(texto_mod, texto_min_tmp))
                    if sim_id < THRESHOLD_CONTEUDO:
                        s_conteudo, sim_conteudo = _encontrar_melhor_por_conteudo(
                            texto_mod, minuta.secoes, secoes_utilizadas
                        )
                        if s_conteudo and sim_conteudo > sim_id:
                            s_minuta = s_conteudo
                            inconsistencia = None
                        elif variants:
                            melhor_variant_s_minuta = None
                            melhor_variant_sim = sim_id
                            for nome, conteudo_variant in variants:
                                texto_var_pp = _primeiro_paragrafo(conteudo_variant)
                                if not texto_var_pp:
                                    continue
                                s_conteudo, sim_conteudo = _encontrar_melhor_por_conteudo(
                                    texto_var_pp, minuta.secoes, secoes_utilizadas
                                )
                                if s_conteudo and sim_conteudo > melhor_variant_sim:
                                    melhor_variant_s_minuta = s_conteudo
                                    melhor_variant_sim = sim_conteudo
                            if melhor_variant_s_minuta:
                                s_minuta = melhor_variant_s_minuta
                                inconsistencia = None

        if s_minuta is None:
            s_conteudo, sim_conteudo = _encontrar_melhor_por_conteudo(
                texto_mod, minuta.secoes, secoes_utilizadas
            )
            if s_conteudo:
                s_minuta = s_conteudo
                inconsistencia = None

        if s_minuta is None and variants:
            for nome, conteudo_variant in variants:
                texto_var_pp = _primeiro_paragrafo(conteudo_variant)
                if not texto_var_pp:
                    continue
                s_conteudo, sim_conteudo = _encontrar_melhor_por_conteudo(
                    texto_var_pp, minuta.secoes, secoes_utilizadas
                )
                if s_conteudo:
                    s_minuta = s_conteudo
                    inconsistencia = None
                    break

        if s_minuta is None:
            if clause.occurrence == "required":
                secoes_resultado.append(
                    ResultadoSecao(
                        tipo=TipoSecao.AUSENTE,
                        identificador=sid,
                        ocorrencia=clause.occurrence,
                        tipo_validacao=clause.validation.type,
                    )
                )
            elif clause.occurrence == "optional":
                secoes_resultado.append(
                    ResultadoSecao(
                        tipo=TipoSecao.SUPRIMIDA,
                        identificador=sid,
                        ocorrencia=clause.occurrence,
                        tipo_validacao=clause.validation.type,
                    )
                )
            continue

        s_modelo = secoes_modelo.get(sid) if modelo else None
        texto_mod_full = s_modelo.texto if s_modelo else None

        if not (variants and texto_mod and not texto_mod.startswith(":::")):
            texto_mod = _primeiro_paragrafo(texto_mod_full) if texto_mod_full else None

        texto_min_full = s_minuta.texto
        texto_min = _primeiro_paragrafo(texto_min_full) if texto_min_full else None

        variant_selecionada = None

        if variants:
            tipo, similaridade, variant_selecionada = _comparar_alternatives(
                texto_min, variants, clause.validation.type
            )
            if variant_selecionada:
                for nome, conteudo in variants:
                    if nome == variant_selecionada:
                        texto_mod = _primeiro_paragrafo(conteudo)
                        break
        else:
            if texto_mod and texto_min:
                similaridade = float(fuzz.ratio(texto_mod, texto_min))
            elif not texto_mod and not texto_min:
                similaridade = 100.0
            elif texto_mod and not texto_min:
                if texto_mod.strip() == s_minuta.titulo.strip():
                    similaridade = 100.0
                else:
                    similaridade = 0.0
            else:
                similaridade = 0.0

        if similaridade < THRESHOLD_CONTEUDO and inconsistencia is None:
            if clause.occurrence == "optional":
                secoes_resultado.append(
                    ResultadoSecao(
                        tipo=TipoSecao.SUPRIMIDA,
                        identificador=sid,
                        ocorrencia=clause.occurrence,
                        tipo_validacao=clause.validation.type,
                    )
                )
            elif encontrado_por_id:
                secoes_resultado.append(
                    ResultadoSecao(
                        tipo=TipoSecao.ALTERADA,
                        identificador=sid,
                        titulo_minuta=s_minuta.titulo,
                        similaridade=similaridade,
                        ocorrencia=clause.occurrence,
                        tipo_validacao=clause.validation.type,
                        texto_modelo=texto_mod,
                        texto_minuta=texto_min,
                    )
                )
            else:
                secoes_resultado.append(
                    ResultadoSecao(
                        tipo=TipoSecao.AUSENTE,
                        identificador=sid,
                        ocorrencia=clause.occurrence,
                        tipo_validacao=clause.validation.type,
                    )
                )
            continue

        secoes_utilizadas.add(id(s_minuta))

        placeholders = PADRAO_PLACEHOLDER.findall(texto_mod) if texto_mod else []

        if variant_selecionada is None:
            if similaridade >= 98:
                tipo = TipoSecao.IGUAL
            else:
                eh_preenchida, similaridade_preenchida = _eh_preenchida(
                    texto_mod, texto_min, placeholders, clause.validation.type
                )
                if eh_preenchida:
                    tipo = TipoSecao.PREENCHIDA
                    similaridade = similaridade_preenchida
                else:
                    tipo = TipoSecao.ALTERADA

        if len(opcoes) > 1 and inconsistencia is None:
            inconsistencia = INCONSISTENCIA_DUPLICADA

        secoes_resultado.append(
            ResultadoSecao(
                tipo=tipo,
                identificador=sid,
                titulo_minuta=s_minuta.titulo,
                similaridade=similaridade,
                ocorrencia=clause.occurrence,
                tipo_validacao=clause.validation.type,
                texto_modelo=texto_mod,
                texto_minuta=texto_min,
                placeholders=placeholders,
                inconsistencia=inconsistencia,
                variant_selecionada=variant_selecionada,
            )
        )

    for s_minuta in minuta.secoes:
        if id(s_minuta) in secoes_utilizadas:
            continue
        if s_minuta.identificador not in spec_ids and s_minuta.identificador not in ids_grupo:
            secoes_resultado.append(
                ResultadoSecao(
                    tipo=TipoSecao.NOVA,
                    identificador=s_minuta.identificador,
                    titulo_minuta=s_minuta.titulo,
                )
            )
        else:
            titulo_lower = s_minuta.titulo.strip().lower()
            if titulo_lower in mapa_titulos:
                sid_correto = mapa_titulos[titulo_lower]
                if sid_correto != s_minuta.identificador:
                    secoes_resultado.append(
                        ResultadoSecao(
                            tipo=TipoSecao.NOVA,
                            identificador=sid_correto,
                            titulo_minuta=s_minuta.titulo,
                            inconsistencia=INCONSISTENCIA_NUMERACAO_INCORRETA,
                        )
                    )

    secoes_resultado.sort(
        key=lambda s: _ordenar_identificador(s.identificador or "")
    )

    nome_modelo = modelo.nome if modelo else spec.document.id
    total_modelo = len(secoes_modelo) if modelo else len(spec.all_clause_ids)

    return ResultadoComparacao(
        nome_modelo=nome_modelo,
        nome_minuta=minuta.nome,
        total_secoes_modelo=total_modelo,
        total_secoes_minuta=len(minuta.secoes),
        secoes=secoes_resultado,
    )


def _remover_placeholders(texto: str) -> str:
    texto_sem = PADRAO_PLACEHOLDER.sub("", texto)
    texto_sem = re.sub(r" +", " ", texto_sem).strip()
    return texto_sem


def _partes_estruturais(texto: str) -> list[str]:
    partes = re.split(r"\[[^\]]+\]", texto)
    return [p.strip() for p in partes if p.strip()]


def _minuta_sem_placeholders(texto_min: str) -> bool:
    return len(PADRAO_PLACEHOLDER.findall(texto_min)) == 0


def _estrutura_mantida(texto_mod: str, texto_min: str) -> bool:
    partes = _partes_estruturais(texto_mod)
    if not partes:
        return True
    texto_min_lower = texto_min.lower()
    pos = 0
    for parte in partes:
        idx = texto_min_lower.find(parte.lower(), pos)
        if idx == -1:
            return False
        pos = idx + len(parte)
    return True


def _eh_preenchida(
    texto_mod: str | None,
    texto_min: str | None,
    placeholders: list[str],
    validation_type: str,
) -> tuple[bool, float]:
    if (
        not placeholders
        or validation_type != "parameterized"
        or not texto_mod
        or not texto_min
    ):
        return False, 0.0

    if not _minuta_sem_placeholders(texto_min):
        return False, 0.0

    if not _estrutura_mantida(texto_mod, texto_min):
        return False, 0.0

    texto_mod_sem_ph = _remover_placeholders(texto_mod)
    similaridade = float(fuzz.ratio(texto_mod_sem_ph, texto_min))
    return True, similaridade


def _parsear_variants(texto_modelo: str) -> list[tuple[str, str]]:
    variants = []

    for match in PADRAO_VARIANT.finditer(texto_modelo):
        nome = match.group(1).strip()
        conteudo = match.group(2).strip()
        if conteudo:
            variants.append((nome, conteudo))

    if not variants:
        for match in PADRAO_ALTERNATIVE.finditer(texto_modelo):
            nome = match.group(1).strip()
            conteudo = match.group(2).strip()
            conteudo = re.sub(r":::clause\s+id=\S+\s*\n?", "", conteudo)
            conteudo = re.sub(r":::\s*\n?", "", conteudo)
            conteudo = conteudo.strip()
            if conteudo:
                variants.append((nome, conteudo))

    return variants


def _comparar_alternatives(
    texto_min: str | None,
    variants: list[tuple[str, str]],
    validation_type: str,
) -> tuple[str, float, str | None]:
    if not variants or not texto_min:
        return TipoSecao.ALTERADA, 0.0, None

    melhor_tipo = TipoSecao.ALTERADA
    melhor_similaridade = 0.0
    melhor_variant = None

    for nome, texto_variant in variants:
        texto_var_pp = _primeiro_paragrafo(texto_variant)
        if not texto_var_pp:
            continue

        placeholders_var = PADRAO_PLACEHOLDER.findall(texto_var_pp)

        if placeholders_var and validation_type == "parameterized":
            eh_ph, sim_ph = _eh_preenchida(
                texto_var_pp, texto_min, placeholders_var, validation_type
            )
            if eh_ph:
                if sim_ph > melhor_similaridade:
                    melhor_tipo = TipoSecao.PREENCHIDA
                    melhor_similaridade = sim_ph
                    melhor_variant = nome
                continue

        sim = float(fuzz.ratio(texto_var_pp, texto_min))
        if sim >= 100:
            if TipoSecao.IGUAL != melhor_tipo or sim > melhor_similaridade:
                melhor_tipo = TipoSecao.IGUAL
                melhor_similaridade = sim
                melhor_variant = nome
        elif sim > melhor_similaridade:
            melhor_tipo = TipoSecao.ALTERADA
            melhor_similaridade = sim
            melhor_variant = nome

    return melhor_tipo, melhor_similaridade, melhor_variant


def _encontrar_melhor_por_conteudo(
    texto_mod: str | None,
    secoes_minuta: list[Secao],
    secoes_utilizadas: set[int],
    threshold: float = 40.0,
) -> tuple[Secao | None, float]:
    if not texto_mod:
        return None, 0.0

    melhor = None
    melhor_sim = 0.0

    for s in secoes_minuta:
        if id(s) in secoes_utilizadas:
            continue
        texto_min = _primeiro_paragrafo(s.texto)
        if not texto_min:
            continue
        sim = float(fuzz.ratio(texto_mod, texto_min))
        if sim > melhor_sim:
            melhor_sim = sim
            melhor = s

    if melhor_sim >= threshold:
        return melhor, melhor_sim
    return None, 0.0


def _ordenar_identificador(identificador: str) -> tuple[int, ...]:
    partes = identificador.split(".")
    resultado = []
    for p in partes:
        try:
            resultado.append(int(p))
        except ValueError:
            resultado.append(0)
    return tuple(resultado)


def _calcular_similaridade_grupo(
    grupo: GrupoAlternativas,
    secoes_minuta: dict[str, list[Secao]],
    secoes_utilizadas: set[int],
    todas_secoes_minuta: list[Secao] | None = None,
) -> tuple[str | None, float]:
    melhor_alternativa = None
    melhor_similaridade = 0.0

    for alt in grupo.alternativas:
        similaridade_total = 0.0
        count = 0
        todas_encontradas = True

        for s_grupo in alt.secoes:
            opcoes = secoes_minuta.get(s_grupo.identificador, [])
            opcoes_disponiveis = [o for o in opcoes if id(o) not in secoes_utilizadas]

            texto_grupo_pp = _primeiro_paragrafo(s_grupo.texto)
            melhor_sim = 0.0
            encontrou = False

            if opcoes_disponiveis:
                for s_minuta in opcoes_disponiveis:
                    texto_min_pp = _primeiro_paragrafo(s_minuta.texto)
                    if texto_grupo_pp and texto_min_pp:
                        sim = float(fuzz.ratio(texto_grupo_pp, texto_min_pp))
                        if sim > melhor_sim:
                            melhor_sim = sim
                encontrou = True

                if melhor_sim < 60 and todas_secoes_minuta and texto_grupo_pp:
                    s_conteudo, sim_conteudo = _encontrar_melhor_por_conteudo(
                        texto_grupo_pp, todas_secoes_minuta, secoes_utilizadas
                    )
                    if s_conteudo and sim_conteudo > melhor_sim:
                        melhor_sim = sim_conteudo

            elif todas_secoes_minuta and texto_grupo_pp:
                s_conteudo, sim_conteudo = _encontrar_melhor_por_conteudo(
                    texto_grupo_pp, todas_secoes_minuta, secoes_utilizadas
                )
                if s_conteudo and sim_conteudo > 40:
                    melhor_sim = sim_conteudo
                    encontrou = True

            if not encontrou:
                todas_encontradas = False
                break

            similaridade_total += melhor_sim
            count += 1

        if not todas_encontradas or count == 0:
            continue

        media = similaridade_total / count
        if media > melhor_similaridade:
            melhor_similaridade = media
            melhor_alternativa = alt.id

    return melhor_alternativa, melhor_similaridade


def _processar_grupo(
    grupo: GrupoAlternativas,
    minuta: Documento,
    modelo: Documento | None,
    spec: Especificacao,
    secoes_minuta: dict[str, list[Secao]],
    secoes_modelo: dict[str, Secao],
    secoes_utilizadas: set[int],
    mapa_titulos: dict[str, str],
    THRESHOLD_CONTEUDO: int,
) -> list[ResultadoSecao]:
    resultados = []

    melhor_alt_id, melhor_sim = _calcular_similaridade_grupo(
        grupo, secoes_minuta, secoes_utilizadas, minuta.secoes
    )

    if melhor_alt_id is None or melhor_sim < THRESHOLD_CONTEUDO:
        for alt in grupo.alternativas:
            for s_grupo in alt.secoes:
                resultados.append(
                    ResultadoSecao(
                        tipo=TipoSecao.AUSENTE,
                        identificador=s_grupo.identificador,
                        ocorrencia="required",
                        grupo_id=grupo.id,
                    )
                )
        return resultados

    for alt in grupo.alternativas:
        if alt.id != melhor_alt_id:
            continue

        for s_grupo in alt.secoes:
            sid = s_grupo.identificador
            opcoes = secoes_minuta.get(sid, [])
            opcoes_disponiveis = [o for o in opcoes if id(o) not in secoes_utilizadas]

            s_modelo = secoes_modelo.get(sid) if modelo else None
            texto_mod = _primeiro_paragrafo(s_grupo.texto) if s_grupo.texto else None

            s_minuta = None
            inconsistencia = None

            if opcoes_disponiveis:
                s_minuta, inconsistencia = _encontrar_secao_correta(
                    opcoes_disponiveis, sid, s_modelo, mapa_titulos
                )

                if s_minuta and texto_mod:
                    texto_min_tmp = _primeiro_paragrafo(s_minuta.texto)
                    if texto_min_tmp:
                        sim_id = float(fuzz.ratio(texto_mod, texto_min_tmp))
                        if sim_id < 60:
                            s_conteudo, sim_conteudo = _encontrar_melhor_por_conteudo(
                                texto_mod, minuta.secoes, secoes_utilizadas
                            )
                            if s_conteudo and sim_conteudo > sim_id:
                                s_minuta = s_conteudo
                                inconsistencia = None

            if s_minuta is None:
                s_conteudo, sim_conteudo = _encontrar_melhor_por_conteudo(
                    texto_mod, minuta.secoes, secoes_utilizadas
                )
                if s_conteudo:
                    s_minuta = s_conteudo
                    inconsistencia = None

            if s_minuta is None:
                resultados.append(
                    ResultadoSecao(
                        tipo=TipoSecao.AUSENTE,
                        identificador=sid,
                        ocorrencia="required",
                        grupo_id=grupo.id,
                        alternativa_selecionada=melhor_alt_id,
                    )
                )
                continue

            texto_min_full = s_minuta.texto
            texto_min = _primeiro_paragrafo(texto_min_full) if texto_min_full else None

            if texto_mod and texto_min:
                similaridade = float(fuzz.ratio(texto_mod, texto_min))
            elif not texto_mod and not texto_min:
                similaridade = 100.0
            else:
                similaridade = 0.0

            if similaridade < THRESHOLD_CONTEUDO and inconsistencia is None:
                resultados.append(
                    ResultadoSecao(
                        tipo=TipoSecao.AUSENTE,
                        identificador=sid,
                        ocorrencia="required",
                        grupo_id=grupo.id,
                        alternativa_selecionada=melhor_alt_id,
                    )
                )
                continue

            secoes_utilizadas.add(id(s_minuta))

            placeholders = PADRAO_PLACEHOLDER.findall(texto_mod) if texto_mod else []

            if similaridade >= 100:
                tipo = TipoSecao.IGUAL
            else:
                eh_preenchida, similaridade_preenchida = _eh_preenchida(
                    texto_mod, texto_min, placeholders, "exact"
                )
                if eh_preenchida:
                    tipo = TipoSecao.PREENCHIDA
                    similaridade = similaridade_preenchida
                else:
                    tipo = TipoSecao.ALTERADA

            resultados.append(
                ResultadoSecao(
                    tipo=tipo,
                    identificador=sid,
                    titulo_minuta=s_minuta.titulo,
                    similaridade=similaridade,
                    ocorrencia="required",
                    texto_modelo=texto_mod,
                    texto_minuta=texto_min,
                    placeholders=placeholders,
                    inconsistencia=inconsistencia,
                    grupo_id=grupo.id,
                    alternativa_selecionada=melhor_alt_id,
                )
            )

    return resultados
