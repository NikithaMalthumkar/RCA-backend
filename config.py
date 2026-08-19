from enum import Enum

from pydantic_settings import BaseSettings, SettingsConfigDict


class AgentType(str, Enum):
    PARSER = "parser"
    COLLECTOR = "collector"
    HYPOTHESIS = "hypothesis"
    ROOT_CAUSE = "root_cause"
    EVIDENCE = "evidence"
    RECOMMENDATION = "recommendation"
    VALIDATOR = "validator"
    REPORT = "report"


class Settings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # LLM Provider
    LLM_PROVIDER: str = "openrouter"

    # OpenRouter
    OPENROUTER_API_KEY: str

    # Default model
    MODEL_NAME: str = "openai/gpt-oss-20b:free"

    # ============================================================
    # Per-agent models
    # ============================================================

    # Simple extraction / structured classification
    PARSER_MODEL: str = "openai/gpt-oss-20b:free"

    # Collector will eventually use Azure SDK / REST APIs.
    # No LLM model is required for the actual Azure collection.
    COLLECTOR_MODEL: str = "google/gemma-4-26b-a4b-it:free"

    # Reasoning-heavy RCA tasks
    HYPOTHESIS_MODEL: str = "nvidia/nemotron-3-super-120b-a12b:free"
    VALIDATOR_MODEL: str = "nvidia/nemotron-3-super-120b-a12b:free"
    ROOT_CAUSE_MODEL: str = "nvidia/nemotron-3-ultra-550b-a55b:free"

    # Concise structured-output tasks
    EVIDENCE_MODEL: str = "openai/gpt-oss-20b:free"
    RECOMMENDATION_MODEL: str = "openai/gpt-oss-20b:free"
    REPORT_MODEL: str = "openai/gpt-oss-20b:free"


settings = Settings()


MODEL_CONFIG = {

    AgentType.PARSER: {
        "model": settings.PARSER_MODEL,
    },

    AgentType.COLLECTOR: {
        "model": settings.COLLECTOR_MODEL,
    },

    AgentType.HYPOTHESIS: {
        "model": settings.HYPOTHESIS_MODEL,
    },

    AgentType.ROOT_CAUSE: {
        "model": settings.ROOT_CAUSE_MODEL,
    },

    AgentType.EVIDENCE: {
        "model": settings.EVIDENCE_MODEL,
    },

    AgentType.RECOMMENDATION: {
        "model": settings.RECOMMENDATION_MODEL,
    },

    AgentType.VALIDATOR: {
        "model": settings.VALIDATOR_MODEL,
    },

    AgentType.REPORT: {
        "model": settings.REPORT_MODEL,
    },
}