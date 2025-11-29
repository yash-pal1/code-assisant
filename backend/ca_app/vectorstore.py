import chromadb
from chromadb.config import Settings as ChromaSettings
from backend.ca_app.config import get_settings

settings = get_settings()

client = chromadb.Client(
    ChromaSettings(
        persist_directory=settings.chroma_dir
    )
)

COLLECTION_NAME = "code_chunks"


def get_collection():
    return client.get_or_create_collection(COLLECTION_NAME)


def add_documents(ids, docs, embeds, metas):
    col = get_collection()

    col.add(
        ids=ids,
        documents=docs,
        embeddings=embeds,
        metadatas=metas,
    )


def query_documents(query_embedding, top_k=5, filters=None):
    col = get_collection()

    where_filter = filters if filters else None

    res = col.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where=where_filter,
    )

    docs = res.get("documents", [[]])[0]
    metas = res.get("metadatas", [[]])[0]
    return list(zip(docs, metas))
