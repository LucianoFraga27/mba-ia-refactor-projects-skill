from flask import request

from src.controllers import validators
from src.middlewares.error_handler import NotFound
from src.models import produto_model


def listar():
    return produto_model.listar()


def buscar_por_id(produto_id):
    produto = produto_model.buscar_por_id(produto_id)
    if produto is None:
        raise NotFound("Produto não encontrado")
    return produto


def buscar():
    termo = request.args.get("q", "")
    categoria = request.args.get("categoria")
    preco_min = validators.parse_price_filter(request.args.get("preco_min"))
    preco_max = validators.parse_price_filter(request.args.get("preco_max"))
    return produto_model.buscar(termo, categoria, preco_min, preco_max)


def criar():
    campos = validators.validate_product(validators.json_body())
    return produto_model.criar(*campos)


def atualizar(produto_id):
    buscar_por_id(produto_id)
    campos = validators.validate_product(validators.json_body())
    produto_model.atualizar(produto_id, *campos)


def deletar(produto_id):
    buscar_por_id(produto_id)
    produto_model.deletar(produto_id)
