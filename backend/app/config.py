from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://minioj:minioj123@localhost:5432/minioj"
    REDIS_URL: str = "redis://localhost:6379/0"
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ALGORITHM: str = "HS256"
    JUDGE_IMAGE: str = "mini-oj-judge:latest"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
