"""Application configuration loaded from environment variables."""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class Settings:
    PROJECT_NAME: str = "EduBridge AI"
    VERSION: str = "2.0.0"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./edubridge.db")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "edubridge-ai-dev-secret-key-change-me")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", str(60 * 24)))
    CORS_ORIGINS: list[str] = [
        o.strip()
        for o in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
        if o.strip()
    ]
    UPLOAD_DIR: Path = Path(os.getenv("UPLOAD_DIR", str(BASE_DIR / "uploads" / "resumes")))
    MAX_RESUME_SIZE_BYTES: int = int(os.getenv("MAX_RESUME_SIZE_MB", "5")) * 1024 * 1024
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.2:3b")

    # Jobs module (all optional: with no keys the Remotive feed + admin listings still work)
    ADZUNA_APP_ID: str = os.getenv("ADZUNA_APP_ID", "")
    ADZUNA_APP_KEY: str = os.getenv("ADZUNA_APP_KEY", "")
    ADZUNA_COUNTRY: str = os.getenv("ADZUNA_COUNTRY", "in")
    JOB_SYNC_TTL_HOURS: float = float(os.getenv("JOB_SYNC_TTL_HOURS", "6"))
    JOB_MAX_AGE_DAYS: int = int(os.getenv("JOB_MAX_AGE_DAYS", "45"))
    JOB_REMOTE_REGIONS: list[str] = [
        r.strip().lower()
        for r in os.getenv("JOB_REMOTE_REGIONS", "worldwide,anywhere,india,apac,asia").split(",")
        if r.strip()
    ]


settings = Settings()
