from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    docs_dir: str = "data/sample"
    qdrant_url: str = "http://localhost:6333"
    collection: str = "docs"
    model_url: str = "http://localhost:11434/v1"
    model_key: str = "ollama"
    embed_model: str = "qwen3-embedding:0.6b"
    llm_model: str = "gemma4:12b"
    min_score: float = 0.45  # uncalibrated: see docs/spikes.md
    api_key: str = ""  # empty disables auth (local use only)
    rate_limit: int = 60  # requests per minute, per process
