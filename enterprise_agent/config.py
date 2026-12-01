import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    router_model: str = os.getenv("ROUTER_MODEL", "gpt-4o-mini")
    answer_model: str = os.getenv("ANSWER_MODEL", "gpt-4o")
    model_provider: str = os.getenv("MODEL_PROVIDER", "openai")
    api_key: str | None = os.getenv("OPENAI_API_KEY")
    base_url: str | None = os.getenv("OPENAI_BASE_URL")
    timeout: float = float(os.getenv("MODEL_TIMEOUT", "30"))
    max_retries: int = int(os.getenv("MODEL_MAX_RETRIES", "2"))


settings = Settings()


def init_models():
    from langchain.chat_models import init_chat_model

    common = {
        "model_provider": settings.model_provider,
        "api_key": settings.api_key,
        "timeout": settings.timeout,
        "max_retries": settings.max_retries,
    }
    if settings.base_url:
        common["base_url"] = settings.base_url
    router = init_chat_model(settings.router_model, temperature=0, **common)
    answer = init_chat_model(settings.answer_model, temperature=0.2, **common)
    return router, answer
