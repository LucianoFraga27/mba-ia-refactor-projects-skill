import logging

from sqlalchemy.orm import selectinload

from database import db
from models.task import Task
from models.user import User
from utils.constants import DEFAULT_ROLE
from utils.errors import AppError, Conflict, Forbidden, NotFound
from utils.validators import (
    validate_email, validate_name, validate_password, validate_role,
)

logger = logging.getLogger(__name__)


def _find(user_id):
    user = db.session.get(User, user_id)
    if not user:
        raise NotFound('Usuário não encontrado')
    return user


def _require_self_or_admin(actor, user_id):
    if actor.id != user_id and not actor.is_admin():
        raise Forbidden('Acesso negado')


def list_users(actor):
    if not actor.is_admin():
        raise Forbidden('Acesso negado')
    users = db.session.scalars(db.select(User).options(selectinload(User.tasks))).all()
    return [{**user.to_dict(), 'task_count': len(user.tasks)} for user in users]


def get_user(user_id, actor):
    _require_self_or_admin(actor, user_id)
    user = _find(user_id)
    data = user.to_dict()
    data['tasks'] = [t.to_dict() for t in Task.query.filter_by(user_id=user_id).all()]
    return data


def create_user(data):
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')

    validate_name(name)
    if not email:
        raise AppError('Email é obrigatório')
    if not password:
        raise AppError('Senha é obrigatória')
    validate_email(email)
    validate_password(password, 'Senha deve ter no mínimo 4 caracteres')

    if User.query.filter_by(email=email).first():
        raise Conflict('Email já cadastrado')

    # public sign-up: the role is never taken from the request
    user = User(name=name, email=email, role=DEFAULT_ROLE)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    logger.info('user created user_id=%s', user.id)
    return user.to_dict()


def update_user(user_id, data, actor):
    _require_self_or_admin(actor, user_id)
    user = _find(user_id)

    if ('role' in data or 'active' in data) and not actor.is_admin():
        raise Forbidden('Acesso negado')

    if 'name' in data:
        user.name = validate_name(data['name'])

    if 'email' in data:
        validate_email(data['email'])
        existing = User.query.filter_by(email=data['email']).first()
        if existing and existing.id != user_id:
            raise Conflict('Email já cadastrado')
        user.email = data['email']

    if 'password' in data:
        user.set_password(validate_password(data['password'], 'Senha muito curta'))

    if 'role' in data:
        user.role = validate_role(data['role'])

    if 'active' in data:
        user.active = bool(data['active'])

    db.session.commit()
    return user.to_dict()


def delete_user(user_id):
    user = _find(user_id)
    Task.query.filter_by(user_id=user_id).delete()
    db.session.delete(user)
    db.session.commit()
    logger.info('user deleted user_id=%s', user_id)
    return {'message': 'Usuário deletado com sucesso'}


def list_user_tasks(user_id, actor):
    _require_self_or_admin(actor, user_id)
    _find(user_id)
    return [t.to_summary_dict() for t in Task.query.filter_by(user_id=user_id).all()]
