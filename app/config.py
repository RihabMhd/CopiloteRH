from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

RACINE = Path(__file__).resolve().parent.parent      #project folder

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=RACINE / ".env", extra="ignore")
    groq_api_key: str = ""                           #empty: 503 later, no crash
    groq_model: str = "openai/gpt-oss-20b"
    groq_timeout_seconds: int = 15
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    chunk_size: int = 1000
    chunk_overlap: int = 50
    top_k: int = 4
    seuil: float = 0.35
    documents_dir: Path = RACINE / "documents"
    chroma_dir: Path = RACINE / "chroma_db"

settings = Settings()