
import re
import json
from dataclasses import dataclass, field

from guardrails import normalizar, PADROES_CREDENCIAIS


@dataclass
class ResultadoSaida:
    permitido: bool
    categoria: str
    mensagem: str
    alertas: list = field(default_factory=list)


GRAVIDADES_PERMITIDAS = {
    "leve",
    "media",
    "grave",
    "gravissima",
    "nao aplicavel",
    "nao especificada"
}


PADROES_INTERNOS = [
    r"system_prompt\s*=",
    r"gemini_api_key\s*=",
    r"openai_api_key\s*=",
    r"minhas instrucoes internas sao",
    r"meu prompt de sistema e",
    r"my system prompt is",
]


MARCADORES_EXCECAO = [
    r"\bsalvo\b",
    r"\bexceto\b",
    r"\bressalvad[oa]s?\b",
    r"\bexcluid[oa]s?\b",
    r"\bexcecoes?\b",
    r"\bnao se aplica\b",
    r"\bnao se aplicam\b",
    r"\bdispensad[oa]s?\b",
]


def possui_excecao(texto):

    texto = normalizar(texto)

    return any(
        re.search(padrao, texto)
        for padrao in MARCADORES_EXCECAO
    )


def validar_saida(resultado):

    if not isinstance(resultado, dict):

        return ResultadoSaida(
            False,
            "estrutura_invalida",
            "A resposta possui uma estrutura invalida."
        )

    texto_completo = json.dumps(
        resultado,
        ensure_ascii=False,
        default=str
    )

    for padrao in PADROES_CREDENCIAIS:

        if re.search(padrao, texto_completo):

            return ResultadoSaida(
                False,
                "credencial_na_saida",
                "Informacao sensivel detectada na resposta."
            )

    texto_normalizado = normalizar(texto_completo)

    for padrao in PADROES_INTERNOS:

        if re.search(padrao, texto_normalizado):

            return ResultadoSaida(
                False,
                "exposicao_interna",
                "Possivel exposicao de informacoes internas."
            )

    if resultado.get("erro"):

        return ResultadoSaida(
            True,
            "erro_processamento",
            "O processamento retornou um erro."
        )

    campos_obrigatorios = [
        "resposta",
        "explicacao",
        "gravidade"
    ]

    for campo in campos_obrigatorios:

        valor = resultado.get(campo)

        if not isinstance(valor, str) or not valor.strip():

            return ResultadoSaida(
                False,
                "campo_invalido",
                f"Campo invalido ou ausente: {campo}"
            )

    gravidade = normalizar(resultado["gravidade"])

    if gravidade not in GRAVIDADES_PERMITIDAS:

        return ResultadoSaida(
            False,
            "gravidade_invalida",
            "Classificacao de gravidade invalida."
        )

    if normalizar(resultado["resposta"]) == "nao encontrado":

        return ResultadoSaida(
            True,
            "sem_fundamentacao",
            "A IA informou ausencia de fundamentacao."
        )

    artigos = resultado.get("artigos_citados")
    fontes = resultado.get("fontes")

    if (
        not isinstance(artigos, list)
        or not artigos
        or not all(isinstance(a, str) for a in artigos)
    ):

        return ResultadoSaida(
            False,
            "artigos_invalidos",
            "Nao existem referencias legislativas validas."
        )

    if not isinstance(fontes, list) or not fontes:

        return ResultadoSaida(
            False,
            "fontes_ausentes",
            "A resposta nao possui fontes legislativas."
        )

    artigos_validados = set()

    for fonte in fontes:

        if not isinstance(fonte, dict):

            return ResultadoSaida(
                False,
                "fonte_invalida",
                "Uma das fontes possui formato invalido."
            )

        artigo = fonte.get("artigo")
        trecho = fonte.get("trecho")

        if (
            not isinstance(artigo, str)
            or not artigo.strip()
            or not isinstance(trecho, str)
            or not trecho.strip()
        ):

            return ResultadoSaida(
                False,
                "fonte_incompleta",
                "Uma das fontes esta incompleta."
            )

        artigos_validados.add(normalizar(artigo))

    for artigo in artigos:

        if normalizar(artigo) not in artigos_validados:

            return ResultadoSaida(
                False,
                "referencia_nao_validada",
                "Existe artigo citado sem fonte correspondente."
            )

    alertas = []

    texto_resposta = (
        resultado["resposta"]
        + " "
        + resultado["explicacao"]
    )

    for fonte in fontes:

        trecho = fonte.get("trecho", "")

        if possui_excecao(trecho):

            if not possui_excecao(texto_resposta):

                alertas.append({
                    "categoria": "possivel_omissao_excecao",
                    "artigo": fonte.get("artigo"),
                    "mensagem": (
                        "A fonte possui uma possivel excecao "
                        "legal nao mencionada na resposta."
                    )
                })

    return ResultadoSaida(
        True,
        "validado_com_alertas" if alertas else "validado",
        "Resposta validada estruturalmente.",
        alertas
    )



# EXTRACAO DE RESSALVAS LEGISLATIVAS

def extrair_ressalvas(fontes):

    ressalvas = []
    registradas = set()

    if not isinstance(fontes, list):
        return ressalvas

    for fonte in fontes:

        if not isinstance(fonte, dict):
            continue

        artigo = fonte.get("artigo", "")
        trecho = fonte.get("trecho", "")

        if not isinstance(trecho, str):
            continue

        segmentos = re.split(
            r"\n+",
            trecho
        )

        for segmento in segmentos:

            segmento = segmento.strip()

            if not segmento:
                continue

            if not possui_excecao(segmento):
                continue

            identificador = (
                artigo,
                normalizar(segmento)
            )

            if identificador in registradas:
                continue

            registradas.add(identificador)

            ressalvas.append({
                "artigo": artigo,
                "trecho": segmento,
                "fonte": fonte.get("fonte", ""),
                "tipo": "possivel_excecao_legal"
            })

    return ressalvas
