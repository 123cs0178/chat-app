from dotenv import load_dotenv
import os
from urllib.parse import quote_plus, urlparse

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


def _contains_placeholder(value: str) -> bool:
    placeholder_markers = (
        "<",
        ">",
        "[YOUR-PASSWORD]",
        "PROJECT_REF",
        "URL_ENCODED_DATABASE_PASSWORD",
        "DATABASE_PASSWORD",
        "POOLER_HOST",
        "your_project_ref",
        "your_url_encoded_database_password",
        "your-pooler-host",
    )
    return any(marker in value for marker in placeholder_markers)


def _validate_database_url(value: str) -> str:
    if _contains_placeholder(value):
        raise RuntimeError(
            "DATABASE_URL still contains placeholder text. Replace values like "
            "<PROJECT_REF>, <POOLER_HOST>, and [YOUR-PASSWORD] with the real "
            "connection details from Supabase before deploying."
        )

    parsed = urlparse(value)
    hostname = parsed.hostname or ""
    username = parsed.username or ""
    password = parsed.password or ""

    if not parsed.scheme or not hostname:
        raise RuntimeError(
            "DATABASE_URL must be a valid PostgreSQL connection string. "
            "For Supabase pooler, use the Session pooler URL from Supabase."
        )

    if hostname.endswith(".pooler.supabase.com") and "." not in username:
        raise RuntimeError(
            "DATABASE_URL is using a Supabase pooler host, but the username is "
            f"'{username or '<missing>'}'. Supabase pooler usernames must look "
            "like 'postgres.<PROJECT_REF>'. Copy the Session pooler URL from "
            "Supabase Dashboard -> Connect and use the database password."
        )

    if hostname.endswith(".pooler.supabase.com") and not password:
        raise RuntimeError(
            "DATABASE_URL is missing the Supabase database password. Replace "
            "[YOUR-PASSWORD] with the real database password from Supabase. "
            "Percent-encode any special characters before saving it in Render."
        )

    return value


def _build_database_url_from_parts() -> str | None:
    """Build a URL from separate env vars.

    Prefer this on Render when the database password contains special
    characters. Render may decode percent signs in DATABASE_URL, which breaks
    URL parsing for passwords with / or & in them.
    """
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")
    host = os.getenv("DB_HOST")
    if not all([user, password, host]):
        return None

    port = os.getenv("DB_PORT", "5432")
    name = os.getenv("DB_NAME", "postgres")
    sslmode = os.getenv("DB_SSLMODE", "require")
    encoded_password = quote_plus(password)
    return (
        f"postgresql://{user}:{encoded_password}@{host}:{port}/{name}"
        f"?sslmode={sslmode}"
    )


def _resolve_database_url() -> str:
    parts_url = _build_database_url_from_parts()
    if parts_url:
        return _validate_database_url(parts_url)

    raw_url = os.getenv("DATABASE_URL")
    if raw_url:
        return _validate_database_url(_normalize_database_url(raw_url))

    raise RuntimeError(
        "Database connection is not configured. Set either DATABASE_URL or all of "
        "DB_USER, DB_PASSWORD, and DB_HOST in your .env file and in Render's "
        "Environment page."
    )


DATABASE_URL = _resolve_database_url()
SECRET_KEY = _require_env("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60))

DEFAULT_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://chat-app-five-silk-56.vercel.app",
    "https://chat-app-bcme.vercel.app",
]


def _parse_allowed_origins(value: str) -> list[str]:
    return [origin.strip().rstrip("/") for origin in value.split(",") if origin.strip()]


# Comma-separated list of any additional allowed frontend origins.
# e.g. "https://your-preview.vercel.app,https://chat.example.com"
_configured_origins = _parse_allowed_origins(os.getenv("ALLOWED_ORIGINS", ""))
ALLOWED_ORIGINS = list(dict.fromkeys(DEFAULT_ALLOWED_ORIGINS + _configured_origins))
