from flask import Blueprint, jsonify

from controllers import category_controller
from middlewares.auth import admin_required, login_required
from routes.request_helpers import json_body

category_bp = Blueprint('categories', __name__)


@category_bp.route('/categories', methods=['GET'])
@login_required
def get_categories():
    return jsonify(category_controller.list_categories()), 200


@category_bp.route('/categories', methods=['POST'])
@login_required
def create_category():
    return jsonify(category_controller.create_category(json_body())), 201


@category_bp.route('/categories/<int:cat_id>', methods=['PUT'])
@login_required
def update_category(cat_id):
    return jsonify(category_controller.update_category(cat_id, json_body())), 200


@category_bp.route('/categories/<int:cat_id>', methods=['DELETE'])
@admin_required
def delete_category(cat_id):
    return jsonify(category_controller.delete_category(cat_id)), 200
