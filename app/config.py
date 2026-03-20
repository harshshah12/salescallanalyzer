from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List


class Settings(BaseSettings):
    app_name: str = "Sales Call Intelligence Platform"
    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    app_debug: bool = True
    secret_key: str = "change-me"

    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "sales_call_intelligence"

    openai_api_key: str
    openai_whisper_model: str = "whisper-1"
    openai_chat_model: str = "gpt-4o"
    openai_max_tokens: int = 4096
    openai_temperature: float = 0.2

    upload_dir: str = "static/uploads"
    max_upload_size_mb: int = 200
    allowed_audio_formats: str = "mp3,mp4,wav,m4a,ogg,webm,flac"

    whisper_chunk_duration_minutes: int = 10
    analysis_retry_attempts: int = 3

    @property
    def allowed_formats_list(self) -> List[str]:
        return [f.strip() for f in self.allowed_audio_formats.split(",")]

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
