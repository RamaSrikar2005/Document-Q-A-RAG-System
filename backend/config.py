"""Configuration management for the RAG system."""
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Configuration - supports both OpenAI and Google Gemini
    llm_provider: str = "gemini"  # Options: "openai" or "gemini"
    
    # OpenAI Configuration (if using OpenAI)
    openai_api_key: str = ""
    
    # Google Gemini Configuration (if using Gemini)
    google_api_key: str = ""
    
    # Vector Database
    vector_db: str = "faiss"  # Options: "faiss" or "chromadb"
    
    # LLM Configuration
    llm_model: str = "gemini-1.5-flash"  # For Gemini: gemini-1.5-flash or gemini-1.5-pro
    embedding_model: str = "local"  # Use "local" for free local embeddings, or API model name
    
    # Chunking Configuration
    chunk_size: int = 1000
    chunk_overlap: int = 200
    
    # Retrieval Configuration
    top_k_results: int = 4
    
    # Storage Paths
    upload_dir: Path = Path("./data/uploads")
    vector_store_dir: Path = Path("./data/vector_store")
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create directories if they don't exist
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.vector_store_dir.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()
