from flask import Blueprint, jsonify

from controllers import auth_controller
from routes.request_helpers import json_body

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['POST'])
def login():
    return jsonify(auth_controller.login(json_body())), 200
