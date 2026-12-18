import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

logger = logging.getLogger(__name__)


class AppError(Exception):
    status = 400


class NotFound(AppError):
    status = 404


class Unauthorized(AppError):
    status = 401


class Forbidden(AppError):
    status = 403


class Conflict(AppError):
    status = 409


def _body(message):
    return jsonify({"erro": message, "sucesso": False})


def register(app):
    @app.errorhandler(AppError)
    def known(error):
        return _body(str(error)), error.status

    @app.errorhandler(HTTPException)
    def http(error):
        return _body(error.description), error.code

    @app.errorhandler(Exception)
    def unexpected(error):
        logger.exception("unhandled error")
        return _body("Erro interno"), 500
