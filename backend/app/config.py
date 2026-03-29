import os
from dotenv import load_dotenv

# Load backend .env FIRST (takes priority)
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'), override=True)


class Settings:
    # Database
    POSTGRES_USER: str = os.getenv("POSTGRES_USER", "postgres")
    POSTGRES_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "Pranet5528")
    POSTGRES_DB: str = os.getenv("POSTGRES_DB", "voicetrace_db")
    POSTGRES_HOST: str = os.getenv("POSTGRES_HOST", "localhost")
    POSTGRES_PORT: str = os.getenv("POSTGRES_PORT", "5432")

    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # Groq
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")

    # App
    SECRET_KEY: str = os.getenv("SECRET_KEY", "voicetrace-secret-key")


settings = Settings()
