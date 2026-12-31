from functools import lru_cache
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from app.config import settings

@lru_cache                       #load the model only once
def get_embeddings():
    return HuggingFaceEmbeddings(model_name=settings.embedding_model,
                                 encode_kwargs={"normalize_embeddings": True})

def open_store():
    return Chroma(collection_name="documents_rh", embedding_function=get_embeddings(),
                  persist_directory=str(settings.chroma_dir),
                  collection_metadata={"hnsw:space": "cosine"})

def build_index(chunks):
    open_store().delete_collection()      #empty it first: no duplicates
    store = open_store()
    store.add_documents(chunks)
    return store

def count_chunks():
    if not settings.chroma_dir.exists():
        return 0
    return len(open_store().get(include=[])["ids"])