from functools import wraps

from flask import current_app, g, request
from itsdangerous import BadSignature, URLSafeTimedSerializer

from src.config.constants import ROLE_ADMIN
from src.middlewares.error_handler import Forbidden, Unauthorized

TOKEN_SALT = "auth-token"


def _serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt=TOKEN_SALT)


def issue_token(user):
    return _serializer().dumps({"id": user["id"], "tipo": user["tipo"]})


def _current_user():
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        raise Unauthorized("Autenticação necessária")
    try:
        return _serializer().loads(header[len("Bearer "):], max_age=current_app.config["TOKEN_TTL_SECONDS"])
    except BadSignature:
        raise Unauthorized("Token inválido ou expirado")


def login_required(view):
    @wraps(view)
    def protected(*args, **kwargs):
        g.user = _current_user()
        return view(*args, **kwargs)

    return protected


def admin_required(view):
    @wraps(view)
    def protected(*args, **kwargs):
        g.user = _current_user()
        if g.user["tipo"] != ROLE_ADMIN:
            raise Forbidden("Acesso restrito a administradores")
        return view(*args, **kwargs)

    return protected


def ensure_owner_or_admin(user_id):
    if g.user["tipo"] != ROLE_ADMIN and g.user["id"] != user_id:
        raise Forbidden("Acesso negado")
