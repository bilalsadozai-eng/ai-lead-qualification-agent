from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Lead Qualification & Automation Agent"
    app_env: str = "development"
    debug: bool = True
    business_profile: str = "general_service"

    database_url: str = "sqlite:///./leads.db"

    llm_provider: str = "gemini"
    llm_model: str = "gemini-2.5-flash"
    llm_api_key: str = ""

    n8n_webhook_url: str = "http://localhost:5678/webhook-test/new-lead"
    n8n_webhook_enabled: bool = True
    n8n_timeout_seconds: float = 5.0
    n8n_max_retries: int = 3

    max_inquiry_length: int = 1500
    rate_limit_per_minute: int = 10

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
