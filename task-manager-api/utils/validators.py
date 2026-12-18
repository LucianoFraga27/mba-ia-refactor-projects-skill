import re
from datetime import datetime

from utils.constants import (
    DATE_FORMAT, MAX_PRIORITY, MAX_TITLE_LENGTH, MIN_PASSWORD_LENGTH, MIN_PRIORITY,
    MIN_TITLE_LENGTH, VALID_ROLES, VALID_STATUSES,
)
from utils.errors import AppError

EMAIL_RE = re.compile(r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$')


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def parse_int_arg(value, label):
    try:
        return int(value)
    except (TypeError, ValueError):
        raise AppError(f'{label} inválido')


def validate_title(title):
    if not isinstance(title, str):
        raise AppError('Título inválido')
    if len(title) < MIN_TITLE_LENGTH:
        raise AppError('Título muito curto')
    if len(title) > MAX_TITLE_LENGTH:
        raise AppError('Título muito longo')
    return title


def validate_due_date(value):
    if not value:
        return None
    try:
        return datetime.strptime(value, DATE_FORMAT)
    except (TypeError, ValueError):
        raise AppError('Formato de data inválido. Use YYYY-MM-DD')


def validate_tags(tags):
    if tags is None or isinstance(tags, str):
        return tags
    if isinstance(tags, list) and all(isinstance(t, str) for t in tags):
        return ','.join(tags)
    raise AppError('Tags inválidas')


def validate_task_fields(data, creating=False):
    """Validates the task fields present in `data`; create and update share it."""
    if creating and not data.get('title'):
        raise AppError('Título é obrigatório')

    fields = {}
    if 'title' in data:
        fields['title'] = validate_title(data['title'])

    if 'description' in data:
        if data['description'] is not None and not isinstance(data['description'], str):
            raise AppError('Descrição inválida')
        fields['description'] = data['description']

    if 'status' in data:
        if data['status'] not in VALID_STATUSES:
            raise AppError('Status inválido')
        fields['status'] = data['status']

    if 'priority' in data:
        if not _is_int(data['priority']):
            raise AppError('Prioridade inválida')
        if not MIN_PRIORITY <= data['priority'] <= MAX_PRIORITY:
            raise AppError('Prioridade deve ser entre 1 e 5')
        fields['priority'] = data['priority']

    for key in ('user_id', 'category_id'):
        if key in data:
            value = data[key]
            if value is not None and not _is_int(value):
                raise AppError(f'{key} inválido')
            fields[key] = value or None

    if 'due_date' in data:
        fields['due_date'] = validate_due_date(data['due_date'])

    if 'tags' in data:
        fields['tags'] = validate_tags(data['tags'])

    return fields


def validate_email(email):
    if not isinstance(email, str) or not EMAIL_RE.match(email):
        raise AppError('Email inválido')
    return email


def validate_password(password, message):
    if not isinstance(password, str) or len(password) < MIN_PASSWORD_LENGTH:
        raise AppError(message)
    return password


def validate_role(role):
    if role not in VALID_ROLES:
        raise AppError('Role inválido')
    return role


def validate_name(name):
    if not isinstance(name, str) or not name.strip():
        raise AppError('Nome é obrigatório')
    return name


def validate_category_fields(data):
    fields = {}
    for key in ('name', 'description', 'color'):
        if key in data:
            if data[key] is not None and not isinstance(data[key], str):
                raise AppError(f'{key} inválido')
            fields[key] = data[key]
    if 'name' in fields and not fields['name']:
        raise AppError('Nome é obrigatório')
    return fields
