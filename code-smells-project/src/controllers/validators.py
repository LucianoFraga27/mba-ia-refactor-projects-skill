from flask import request

from src.config.constants import (
    DEFAULT_CATEGORY,
    ORDER_STATUSES,
    PRODUCT_NAME_MAX,
    PRODUCT_NAME_MIN,
    VALID_CATEGORIES,
)
from src.middlewares.error_handler import AppError


def json_body():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict) or not dados:
        raise AppError("Dados inválidos")
    return dados


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def validate_product(dados):
    for field, message in (("nome", "Nome é obrigatório"), ("preco", "Preço é obrigatório"), ("estoque", "Estoque é obrigatório")):
        if field not in dados:
            raise AppError(message)

    nome, preco, estoque = dados["nome"], dados["preco"], dados["estoque"]
    descricao = dados.get("descricao", "")
    categoria = dados.get("categoria", DEFAULT_CATEGORY)

    if not isinstance(nome, str) or not isinstance(descricao, str) or not isinstance(categoria, str):
        raise AppError("Nome, descrição e categoria devem ser texto")
    if not _is_number(preco):
        raise AppError("Preço deve ser um número")
    if not _is_int(estoque):
        raise AppError("Estoque deve ser um inteiro")
    if preco < 0:
        raise AppError("Preço não pode ser negativo")
    if estoque < 0:
        raise AppError("Estoque não pode ser negativo")
    if len(nome) < PRODUCT_NAME_MIN:
        raise AppError("Nome muito curto")
    if len(nome) > PRODUCT_NAME_MAX:
        raise AppError("Nome muito longo")
    if categoria not in VALID_CATEGORIES:
        raise AppError("Categoria inválida. Válidas: " + str(VALID_CATEGORIES))
    return nome, descricao, preco, estoque, categoria


def validate_user(dados):
    nome, email, senha = dados.get("nome", ""), dados.get("email", ""), dados.get("senha", "")
    if not all(isinstance(v, str) and v for v in (nome, email, senha)):
        raise AppError("Nome, email e senha são obrigatórios")
    return nome, email, senha


def validate_login(dados):
    email, senha = dados.get("email", ""), dados.get("senha", "")
    if not all(isinstance(v, str) and v for v in (email, senha)):
        raise AppError("Email e senha são obrigatórios")
    return email, senha


def group_order_items(items):
    """Validates the item list and adds up repeated products: {produto_id: quantidade}."""
    if not isinstance(items, list) or not items:
        raise AppError("Pedido deve ter pelo menos 1 item")
    quantidades = {}
    for item in items:
        if not isinstance(item, dict) or not _is_int(item.get("produto_id")):
            raise AppError("Cada item precisa de um produto_id inteiro")
        quantidade = item.get("quantidade")
        if not _is_int(quantidade) or quantidade <= 0:
            raise AppError("quantidade deve ser um inteiro maior que zero")
        quantidades[item["produto_id"]] = quantidades.get(item["produto_id"], 0) + quantidade
    return quantidades


def validate_order(dados):
    usuario_id = dados.get("usuario_id")
    if not usuario_id:
        raise AppError("Usuario ID é obrigatório")
    if not _is_int(usuario_id):
        raise AppError("Usuario ID deve ser um inteiro")
    return usuario_id, group_order_items(dados.get("itens", []))


def validate_status(dados):
    status = dados.get("status", "")
    if status not in ORDER_STATUSES:
        raise AppError("Status inválido")
    return status


def parse_price_filter(value):
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        raise AppError("Filtro de preço inválido")
