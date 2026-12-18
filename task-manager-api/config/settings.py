import logging
import os
import secrets

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


def _flag(name, default='false'):
    return os.environ.get(name, default).lower() == 'true'


def _secret_key():
    key = os.environ.get('SECRET_KEY')
    if key:
        return key
    logger.warning('SECRET_KEY is not set: using a random key, issued tokens stop working on restart')
    return secrets.token_hex(32)


class Settings:
    SECRET_KEY = _secret_key()
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///tasks.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    HOST = os.environ.get('HOST', '127.0.0.1')
    PORT = int(os.environ.get('PORT', '5000'))
    DEBUG = _flag('DEBUG')

    CORS_ORIGINS = [o.strip() for o in os.environ.get('CORS_ORIGINS', '').split(',') if o.strip()]
    TOKEN_MAX_AGE = int(os.environ.get('TOKEN_MAX_AGE', '28800'))

    SMTP_HOST = os.environ.get('SMTP_HOST', 'smtp.gmail.com')
    SMTP_PORT = int(os.environ.get('SMTP_PORT', '587'))
    SMTP_USER = os.environ.get('SMTP_USER', '')
    SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD', '')
