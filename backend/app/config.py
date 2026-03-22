from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "LifeVault API"
    secret_key: str = "lifevault-dev-secret-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24 * 7
    database_url: str = "sqlite:///./lifevault.db"
    ml_debounce_ms: int = 800

    class Config:
        env_file = ".env"


settings = Settings()
