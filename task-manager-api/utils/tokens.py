from flask import current_app
from itsdangerous import BadSignature, URLSafeTimedSerializer

_SALT = 'auth-token'


def _serializer():
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'], salt=_SALT)


def issue_token(user_id):
    return _serializer().dumps({'id': user_id})


def read_token(token):
    """Returns the user id stored in a valid, unexpired token, or None."""
    try:
        payload = _serializer().loads(token, max_age=current_app.config['TOKEN_MAX_AGE'])
    except BadSignature:
        return None
    return payload.get('id') if isinstance(payload, dict) else None
