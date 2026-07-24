from dotenv import load_dotenv
import os

load_dotenv()


def _require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(
            f"{name} environment variable is required. "
            "Set it in your local .env file and in Render's Environment page."
        )
    return value


def _normalize_database_url(value: str) -> str:
    value = value.strip()
    if value.startswith("postgres://"):
        return "postgresql://" + value[len("postgres://"):]
    return value


DATABASE_URL = _normalize_database_url(_require_env("DATABASE_URL"))
SECRET_KEY = _require_env("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60))

DEFAULT_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://chat-app-bcme.vercel.app",
]


def _parse_allowed_origins(value: str) -> list[str]:
    return [origin.strip().rstrip("/") for origin in value.split(",") if origin.strip()]


# Comma-separated list of any additional allowed frontend origins.
# e.g. "https://your-preview.vercel.app,https://chat.example.com"
_configured_origins = _parse_allowed_origins(os.getenv("ALLOWED_ORIGINS", ""))
ALLOWED_ORIGINS = list(dict.fromkeys(DEFAULT_ALLOWED_ORIGINS + _configured_origins))
