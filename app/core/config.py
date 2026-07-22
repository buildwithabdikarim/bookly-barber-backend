from functools import lru_cache
from pydantic_settings import BaseSettings,SettingsConfigDict

class Settings(BaseSettings):
    # App
    app_name:str
    app_env: str
    app_debug:bool
    api_prefix:str

    # Server
    host:str
    port:int

    # Database
    database_url:str

    # JWT
    secret_key:str
    algorithm:str
    access_token_expire_minutes:str
    refresh_token_expire_days:str

    # Configuration
    model_config = SettingsConfigDict(
        env_file = ".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )

@lru_cache
def get_settings() -> Settings():
    return Settings()