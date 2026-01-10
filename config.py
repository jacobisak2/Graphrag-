"""Configuration management for GraphRAG system."""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Memgraph Configuration
    memgraph_host: str = "localhost"
    memgraph_port: int = 7687
    memgraph_username: str = ""
    memgraph_password: str = ""

    # Pinecone Configuration
    pinecone_api_key: str
    pinecone_environment: str = "us-east-1-aws"
    pinecone_index_name: str = "graphrag-embeddings"

    # LLM Provider Configuration
    llm_provider: str = "groq"  # Options: "groq" or "openrouter"

    # Groq Configuration
    groq_api_key: str = ""
    groq_model: str = "mixtral-8x7b-32768"

    # OpenRouter Configuration
    openrouter_api_key: str = ""
    openrouter_model: str = "anthropic/claude-3.5-sonnet"  # Default model
    openrouter_base_url: str = "https://openrouter.ai/api/v1"

    # Embedding Configuration
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dimension: int = 384
    chunk_size: int = 512
    chunk_overlap: int = 50

    # OpenAI (optional)
    openai_api_key: Optional[str] = None

    # Web Scraping Configuration
    scraping_max_depth: int = 3
    scraping_max_pages: int = 100
    scraping_delay: float = 1.0
    user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

    # Processing Configuration
    batch_size: int = 32
    max_workers: int = 4

    # Logging
    log_level: str = "INFO"
    log_file: str = "graphrag.log"

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
