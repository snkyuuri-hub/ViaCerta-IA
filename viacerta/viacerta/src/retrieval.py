
import re
import chromadb
from embeddings import TfidfEmbeddingFunction
from ingest import DB_PATH, COLLECTION_NAME


def _get_collection():
    client = chromadb.PersistentClient(path=str(DB_PATH))
    embedder = TfidfEmbeddingFunction()

    return client.get_collection(
        name=COLLECTION_NAME,
        embedding_function=embedder
    )


def normalizar_artigo(numero_artigo: str) -> str:

    texto = str(numero_artigo).strip().upper()

    resultado = re.search(
        r"(\d+)\s*[º°]?(?:\s*-\s*([A-Z]+)\b)?",
        texto
    )

    if not resultado:
        return texto

    numero = resultado.group(1)
    complemento = resultado.group(2)

    if complemento:
        return f"Art. {numero}-{complemento}"

    return f"Art. {numero}"


def buscar_regra(
    pergunta: str,
    n_resultados: int = 5
) -> list[dict]:

    collection = _get_collection()

    quantidade = min(
        n_resultados,
        collection.count()
    )

    if quantidade <= 0:
        return []

    resultados = collection.query(
        query_texts=[pergunta],
        n_results=quantidade
    )

    trechos = []

    for texto, meta, distancia in zip(
        resultados["documents"][0],
        resultados["metadatas"][0],
        resultados["distances"][0],
    ):

        trechos.append({
            "trecho": texto,
            "documento": meta["documento"],
            "artigo": meta["artigo"],
            "tema": meta["tema"],
            "fonte": meta.get(
                "fonte",
                "https://www.planalto.gov.br/ccivil_03/leis/l9503compilado.htm"
            ),
            "relevancia": round(
                1 / (1 + distancia), 3
            ),
        })

    return trechos


def buscar_artigo(
    numero_artigo: str
) -> dict | None:

    collection = _get_collection()

    artigo_normalizado = normalizar_artigo(
        numero_artigo
    )

    resultados = collection.get(
        where={"artigo": artigo_normalizado}
    )

    if not resultados["ids"]:
        return None

    meta = resultados["metadatas"][0]

    return {
        "trecho": resultados["documents"][0],
        "documento": meta["documento"],
        "artigo": meta["artigo"],
        "tema": meta["tema"],
        "fonte": meta.get(
            "fonte",
            "https://www.planalto.gov.br/ccivil_03/leis/l9503compilado.htm"
        ),
    }


if __name__ == "__main__":

    pergunta = (
        "É obrigatório usar cinto de segurança "
        "no banco traseiro?"
    )

    print(f"Pergunta: {pergunta}\n")

    for r in buscar_regra(pergunta):

        print(
            f"[{r['relevancia']}] "
            f"{r['artigo']} - {r['tema']}"
        )

    print("\nTESTE DE BUSCA DIRETA:\n")

    for artigo in ["65", "Art. 167", "Art. 167 do CTB"]:

        resultado = buscar_artigo(artigo)

        if resultado:
            print(
                f"{artigo}: encontrado - "
                f"{resultado['artigo']}"
            )
        else:
            print(f"{artigo}: nao encontrado")
