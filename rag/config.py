from __future__ import annotations

import redis as redis_lib
from openai import AsyncOpenAI
import chromadb
from chromadb.config import Settings as ChromaSettings
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")

    google_api_key: SecretStr
    redis_url: str = "redis://localhost:6379"
    openai_model: str = "gemini-3-flash-preview"
    embedding_model: str = "gemini-embedding-001"
    chunk_size: int = 500
    chunk_overlap: int = 50
    cache_threshold: float = 0.85
    rate_limit_minute: int = 10
    rate_limit_hour: int = 100


_settings: Settings | None = None
_redis: redis_lib.Redis | None = None

_openai: AsyncOpenAI | None = None
_chroma_client = None
_chroma_collection = None


def get_settings() -> Settings:
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


def get_redis() -> redis_lib.Redis:
    global _redis
    if _redis is None:
        _redis = redis_lib.from_url(get_settings().redis_url, decode_responses=True)
    return _redis


def get_openai() -> AsyncOpenAI:
    global _openai
    if _openai is None:
        _openai = AsyncOpenAI(
            base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
            api_key=get_settings().google_api_key.get_secret_value()
        )
    return _openai


def get_chroma_client(persist_directory: str = ".chroma_db"):
    global _chroma_client, _chroma_collection
    if _chroma_client is None:
        _chroma_client = chromadb.Client(ChromaSettings(persist_directory=persist_directory))
        _chroma_collection = _chroma_client.get_or_create_collection("rag_chunks")
    return _chroma_client, _chroma_collection
