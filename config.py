import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    PROJECT_NAME: str = "SmartOils API"
    PROJECT_VERSION: str = "1.0.0"
    
    # Database settings (for future SQL database)
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./smart_oils.db")
    
    # JWT Settings
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-here")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

settings = Settings()