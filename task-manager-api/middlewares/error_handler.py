import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

from database import db
from utils.errors import AppError

logger = logging.getLogger(__name__)


def register(app):
    @app.errorhandler(AppError)
    def known(error):
        return jsonify({'error': str(error)}), error.status

    @app.errorhandler(HTTPException)
    def http(error):
        return jsonify({'error': error.description}), error.code

    @app.errorhandler(Exception)
    def unexpected(error):
        db.session.rollback()
        logger.exception('unhandled error')
        return jsonify({'error': 'Erro interno'}), 500
