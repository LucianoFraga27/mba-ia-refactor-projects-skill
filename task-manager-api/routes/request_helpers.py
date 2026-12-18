from flask import request

from utils.errors import AppError


def json_body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        raise AppError('Dados inválidos')
    return data
