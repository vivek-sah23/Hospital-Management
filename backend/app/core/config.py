"""App settings, read from environment variables (or backend/.env)."""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")


def _env(name: str, default: str) -> str:
    return os.getenv(name, default)


class Settings:
    app_name = "MediCare HMS"
    secret_key = _env("SECRET_KEY", "dev-secret-change-me-please-32-bytes-min")
    access_token_minutes = int(_env("ACCESS_TOKEN_MINUTES", str(60 * 12)))

    database_url = _env("DATABASE_URL", f"sqlite:///{BASE_DIR / 'instance' / 'hospital.db'}")
    redis_url = _env("REDIS_URL", "")  # empty = in-memory cache, jobs run inline
    cache_ttl = int(_env("CACHE_TTL", "300"))

    cors_origins = _env("CORS_ORIGINS", "http://localhost:5173")
    timezone = _env("TIMEZONE", "Asia/Kolkata")
    reminder_hour = int(_env("REMINDER_HOUR", "8"))

    mail_host = _env("MAIL_HOST", "localhost")
    mail_port = int(_env("MAIL_PORT", "1025"))
    mail_username = _env("MAIL_USERNAME", "")
    mail_password = _env("MAIL_PASSWORD", "")
    mail_use_tls = _env("MAIL_USE_TLS", "false").lower() == "true"
    mail_from = _env("MAIL_FROM", "MediCare HMS <no-reply@medicare.local>")
    gchat_webhook_url = _env("GCHAT_WEBHOOK_URL", "")

    export_dir = Path(_env("EXPORT_DIR", str(BASE_DIR / "exports")))
    admin_username = _env("ADMIN_USERNAME", "admin")
    admin_password = _env("ADMIN_PASSWORD", "admin123")

    @property
    def cors_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
