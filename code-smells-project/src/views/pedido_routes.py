from flask import Blueprint, jsonify

from src.controllers import pedido_controller as controller
from src.middlewares.auth import admin_required, login_required

bp = Blueprint("pedidos", __name__)


@bp.post("/pedidos")
@login_required
def criar():
    resultado = controller.criar()
    return jsonify({"dados": resultado, "sucesso": True, "mensagem": "Pedido criado com sucesso"}), 201


@bp.get("/pedidos")
@admin_required
def listar_todos():
    return jsonify({"dados": controller.listar_todos(), "sucesso": True}), 200


@bp.get("/pedidos/usuario/<int:usuario_id>")
@login_required
def listar_por_usuario(usuario_id):
    return jsonify({"dados": controller.listar_por_usuario(usuario_id), "sucesso": True}), 200


@bp.put("/pedidos/<int:pedido_id>/status")
@admin_required
def atualizar_status(pedido_id):
    controller.atualizar_status(pedido_id)
    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200
