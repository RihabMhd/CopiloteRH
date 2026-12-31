from app.config import settings
from app.index import build_index, count_chunks
from app.ingestion import make_chunks

if __name__ == "__main__":
    build_index(make_chunks(settings.documents_dir, settings.chunk_size, settings.chunk_overlap))
    print(f"{count_chunks()} chunks indexed")