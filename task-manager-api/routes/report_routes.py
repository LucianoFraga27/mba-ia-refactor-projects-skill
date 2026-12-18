from flask import Blueprint, g, jsonify

from controllers import report_controller
from middlewares.auth import admin_required, login_required

report_bp = Blueprint('reports', __name__)


@report_bp.route('/reports/summary', methods=['GET'])
@admin_required
def summary_report():
    return jsonify(report_controller.summary_report()), 200


@report_bp.route('/reports/user/<int:user_id>', methods=['GET'])
@login_required
def user_report(user_id):
    return jsonify(report_controller.user_report(user_id, g.user)), 200
