from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./interview_coach.db"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3"
    LLM_TEMPERATURE: float = 0.3
    FAISS_INDEX_PATH: str = "./faiss_index"
    EMBED_MODEL: str = "nomic-embed-text"
    RAG_TOP_K: int = 3
    SEED_FILE: str = "./app/db/seed_questions.json"
    CORS_ORIGINS: List[str] = ["http://localhost:5173"]
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
