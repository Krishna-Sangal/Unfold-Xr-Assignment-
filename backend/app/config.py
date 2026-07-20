"""
config.py — Application configuration loaded from environment variables.
Uses pydantic-settings so every setting is typed and validated at startup.
"""

import os
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(__file__), "..", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    groq_api_key: str
    groq_model: str = "openai/gpt-oss-120b"
    groq_api_base: str = "https://api.groq.com/openai/v1"

    # Paths (relative to backend root)
    knowledge_file: str = os.path.join(os.path.dirname(__file__), "..", "knowledge.md")
    work_orders_file: str = os.path.join(os.path.dirname(__file__), "..", "work_orders.json")

    # Agent safety cap
    agent_max_iterations: int = 10


@lru_cache
def get_settings() -> Settings:
    return Settings()
