import logging

from flask import g

from src.controllers import validators
from src.middlewares import auth
from src.middlewares.error_handler import NotFound, Unauthorized
from src.models import usuario_model

logger = logging.getLogger(__name__)


def listar():
    return usuario_model.listar()


def buscar_por_id(usuario_id):
    auth.ensure_owner_or_admin(usuario_id)
    usuario = usuario_model.buscar_por_id(usuario_id)
    if usuario is None:
        raise NotFound("Usuário não encontrado")
    return usuario


def criar():
    nome, email, senha = validators.validate_user(validators.json_body())
    usuario_id = usuario_model.criar(nome, email, senha)
    logger.info("user created: id=%s", usuario_id)
    return usuario_id


def login():
    email, senha = validators.validate_login(validators.json_body())
    usuario = usuario_model.autenticar(email, senha)
    if usuario is None:
        logger.info("login failed")
        raise Unauthorized("Email ou senha inválidos")
    logger.info("login ok: user_id=%s", usuario["id"])
    return dict(usuario, token=auth.issue_token(usuario))
