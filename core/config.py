from typing import Optional, List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    # Bot Settings
    BOT_TOKEN: str
    PREFIX: str = "!"
    DEBUG: bool = False
    
    # Security Settings
    OWNER_IDS: List[int] = Field(default_factory=list)
    GLOBAL_WHITELIST: List[int] = Field(default_factory=list)
    
    # Database Settings
    DATABASE_URL: str = "sqlite+aiosqlite:///nova_shield.db"
    REDIS_URL: Optional[str] = None
    
    # AI API Keys (Optional)
    OPENAI_API_KEY: Optional[str] = None
    PERSPECTIVE_API_KEY: Optional[str] = None
    
    # Detection Thresholds
    SPAM_VELOCITY_THRESHOLD: float = 3.0  # Messages per 5 seconds
    DUPLICATE_THRESHOLD: float = 0.85     # Similarity ratio
    ACCOUNT_AGE_MIN_DAYS: int = 3
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()
