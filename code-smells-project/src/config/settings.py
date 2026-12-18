import logging
import os
import secrets

logger = logging.getLogger(__name__)


def _secret_key():
    key = os.environ.get("SECRET_KEY")
    if key:
        return key
    logger.warning("SECRET_KEY is not set: using a random key, issued tokens stop working on restart")
    return secrets.token_hex(32)


class Settings:
    SECRET_KEY = _secret_key()
    HOST = os.environ.get("HOST", "127.0.0.1")
    PORT = int(os.environ.get("PORT", "5000"))
    DEBUG = os.environ.get("DEBUG", "false").lower() == "true"
    DATABASE_PATH = os.environ.get("DATABASE_PATH", "loja.db")
    CORS_ORIGINS = [o.strip() for o in os.environ.get("CORS_ORIGINS", "").split(",") if o.strip()]
    TOKEN_TTL_SECONDS = int(os.environ.get("TOKEN_TTL_SECONDS", "28800"))
    APP_ENV = os.environ.get("APP_ENV", "producao")
    APP_VERSION = "1.0.0"
