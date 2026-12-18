from flask import Blueprint, g, jsonify

from controllers import user_controller
from middlewares.auth import admin_required, login_required
from routes.request_helpers import json_body

user_bp = Blueprint('users', __name__)


@user_bp.route('/users', methods=['GET'])
@login_required
def get_users():
    return jsonify(user_controller.list_users(g.user)), 200


@user_bp.route('/users/<int:user_id>', methods=['GET'])
@login_required
def get_user(user_id):
    return jsonify(user_controller.get_user(user_id, g.user)), 200


@user_bp.route('/users', methods=['POST'])
def create_user():
    return jsonify(user_controller.create_user(json_body())), 201


@user_bp.route('/users/<int:user_id>', methods=['PUT'])
@login_required
def update_user(user_id):
    return jsonify(user_controller.update_user(user_id, json_body(), g.user)), 200


@user_bp.route('/users/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(user_id):
    return jsonify(user_controller.delete_user(user_id)), 200


@user_bp.route('/users/<int:user_id>/tasks', methods=['GET'])
@login_required
def get_user_tasks(user_id):
    return jsonify(user_controller.list_user_tasks(user_id, g.user)), 200
