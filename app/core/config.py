from pathlib import Path
from secrets import token_urlsafe

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    upload_dir: Path = Path("uploads")
    app_secret_key: str = Field(
        default_factory=lambda: token_urlsafe(48), min_length=32
    )
    access_token_expire_minutes: int = Field(default=30, gt=0)
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str = "sqlite+aiosqlite:///./app.db"


settings = Settings()
