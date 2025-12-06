from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5434/devices"
    server_port: int = 8082
    monolith_url: str = "http://localhost:8080"

    class Config:
        env_file = ".env"


settings = Settings()

