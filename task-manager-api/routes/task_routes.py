from flask import Blueprint, g, jsonify, request

from controllers import task_controller
from middlewares.auth import login_required
from routes.request_helpers import json_body

task_bp = Blueprint('tasks', __name__)


@task_bp.route('/tasks', methods=['GET'])
@login_required
def get_tasks():
    return jsonify(task_controller.list_tasks()), 200


@task_bp.route('/tasks/<int:task_id>', methods=['GET'])
@login_required
def get_task(task_id):
    return jsonify(task_controller.get_task(task_id)), 200


@task_bp.route('/tasks', methods=['POST'])
@login_required
def create_task():
    return jsonify(task_controller.create_task(json_body(), g.user)), 201


@task_bp.route('/tasks/<int:task_id>', methods=['PUT'])
@login_required
def update_task(task_id):
    return jsonify(task_controller.update_task(task_id, json_body(), g.user)), 200


@task_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
@login_required
def delete_task(task_id):
    return jsonify(task_controller.delete_task(task_id)), 200


@task_bp.route('/tasks/search', methods=['GET'])
@login_required
def search_tasks():
    return jsonify(task_controller.search_tasks(request.args)), 200


@task_bp.route('/tasks/stats', methods=['GET'])
@login_required
def task_stats():
    return jsonify(task_controller.task_stats()), 200
