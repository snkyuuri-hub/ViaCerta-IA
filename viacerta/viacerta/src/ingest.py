
import json
import chromadb
from pathlib import Path
from embeddings import TfidfEmbeddingFunction

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "ctb_completo.json"
DB_PATH = BASE_DIR / "chroma_db"

COLLECTION_NAME = "regras_transito"


def ingest():

    with open(DATA_PATH, "r", encoding="utf-8") as arquivo:
        artigos = json.load(arquivo)

    documentos = [
        artigo["texto"] for artigo in artigos
    ]

    identificadores = [
        str(i) for i in range(len(artigos))
    ]

    metadados = [
        {
            "documento": artigo["documento"],
            "artigo": artigo["artigo"],
            "tema": artigo["tema"],
            "fonte": artigo["fonte"],
            "data_extracao": artigo["data_extracao"]
        }
        for artigo in artigos
    ]

    embedder = TfidfEmbeddingFunction()
    embedder.fit(documentos)

    client = chromadb.PersistentClient(
        path=str(DB_PATH)
    )

    colecoes = client.list_collections()

    nomes = [
        c if isinstance(c, str) else c.name
        for c in colecoes
    ]

    if COLLECTION_NAME in nomes:
        client.delete_collection(COLLECTION_NAME)

    collection = client.create_collection(
        name=COLLECTION_NAME,
        embedding_function=embedder
    )

    collection.add(
        ids=identificadores,
        documents=documentos,
        metadatas=metadados
    )

    print(
        f"✅ {collection.count()} artigos "
        f"indexados em {DB_PATH}"
    )


if __name__ == "__main__":
    ingest()
