from functools import wraps

from flask import g, request

from database import db
from models.user import User
from utils.errors import Forbidden, Unauthorized
from utils.tokens import read_token


def _authenticate():
    scheme, _, token = request.headers.get('Authorization', '').partition(' ')
    user_id = read_token(token) if scheme.lower() == 'bearer' and token else None
    user = db.session.get(User, user_id) if user_id else None
    if not user or not user.active:
        raise Unauthorized('Token ausente ou inválido')
    g.user = user


def login_required(view):
    @wraps(view)
    def protected(*args, **kwargs):
        _authenticate()
        return view(*args, **kwargs)
    return protected


def admin_required(view):
    @wraps(view)
    def protected(*args, **kwargs):
        _authenticate()
        if not g.user.is_admin():
            raise Forbidden('Acesso negado')
        return view(*args, **kwargs)
    return protected
