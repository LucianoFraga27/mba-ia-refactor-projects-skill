from flask import Blueprint, jsonify

from src.controllers import admin_controller, health_controller, relatorio_controller
from src.middlewares.auth import admin_required

bp = Blueprint("sistema", __name__)


@bp.get("/relatorios/vendas")
@admin_required
def relatorio_vendas():
    return jsonify({"dados": relatorio_controller.vendas(), "sucesso": True}), 200


@bp.get("/health")
def health_check():
    return jsonify(health_controller.status()), 200


@bp.get("/")
def index():
    return jsonify({
        "mensagem": "Bem-vindo à API da Loja",
        "versao": "1.0.0",
        "endpoints": {
            "produtos": "/produtos",
            "usuarios": "/usuarios",
            "pedidos": "/pedidos",
            "login": "/login",
            "relatorios": "/relatorios/vendas",
            "health": "/health",
        },
    })


@bp.post("/admin/reset-db")
@admin_required
def reset_database():
    admin_controller.reset_database()
    return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200
