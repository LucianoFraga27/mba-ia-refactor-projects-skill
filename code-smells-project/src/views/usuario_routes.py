from flask import Blueprint, jsonify

from src.controllers import usuario_controller as controller
from src.middlewares.auth import admin_required, login_required

bp = Blueprint("usuarios", __name__)


@bp.get("/usuarios")
@admin_required
def listar():
    return jsonify({"dados": controller.listar(), "sucesso": True}), 200


@bp.get("/usuarios/<int:usuario_id>")
@login_required
def buscar_por_id(usuario_id):
    return jsonify({"dados": controller.buscar_por_id(usuario_id), "sucesso": True}), 200


@bp.post("/usuarios")
def criar():
    return jsonify({"dados": {"id": controller.criar()}, "sucesso": True}), 201


@bp.post("/login")
def login():
    return jsonify({"dados": controller.login(), "sucesso": True, "mensagem": "Login OK"}), 200
