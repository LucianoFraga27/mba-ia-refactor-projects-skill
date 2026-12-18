from flask import Blueprint, jsonify

from src.controllers import produto_controller as controller
from src.middlewares.auth import admin_required

bp = Blueprint("produtos", __name__)


@bp.get("/produtos")
def listar():
    return jsonify({"dados": controller.listar(), "sucesso": True}), 200


@bp.get("/produtos/busca")
def buscar():
    resultados = controller.buscar()
    return jsonify({"dados": resultados, "total": len(resultados), "sucesso": True}), 200


@bp.get("/produtos/<int:produto_id>")
def buscar_por_id(produto_id):
    return jsonify({"dados": controller.buscar_por_id(produto_id), "sucesso": True}), 200


@bp.post("/produtos")
@admin_required
def criar():
    produto_id = controller.criar()
    return jsonify({"dados": {"id": produto_id}, "sucesso": True, "mensagem": "Produto criado"}), 201


@bp.put("/produtos/<int:produto_id>")
@admin_required
def atualizar(produto_id):
    controller.atualizar(produto_id)
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200


@bp.delete("/produtos/<int:produto_id>")
@admin_required
def deletar(produto_id):
    controller.deletar(produto_id)
    return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200
