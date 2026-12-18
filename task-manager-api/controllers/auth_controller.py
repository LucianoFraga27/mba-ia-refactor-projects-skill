import logging

from database import db
from models.user import User
from utils.errors import AppError, Forbidden, Unauthorized
from utils.tokens import issue_token

logger = logging.getLogger(__name__)


def login(data):
    email = data.get('email')
    password = data.get('password')
    if not email or not password:
        raise AppError('Email e senha são obrigatórios')
    if not isinstance(email, str) or not isinstance(password, str):
        raise AppError('Credenciais inválidas')

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        raise Unauthorized('Credenciais inválidas')
    if not user.active:
        raise Forbidden('Usuário inativo')

    db.session.commit()  # persists a password hash upgraded by check_password
    logger.info('login ok user_id=%s', user.id)
    return {
        'message': 'Login realizado com sucesso',
        'user': user.to_dict(),
        'token': issue_token(user.id),
    }
