from src.controllers import validators
from src.middlewares import auth
from src.models import pedido_model
from src.services import notificacao_service


def criar():
    usuario_id, quantidades = validators.validate_order(validators.json_body())
    auth.ensure_owner_or_admin(usuario_id)
    resultado = pedido_model.criar(usuario_id, quantidades)
    notificacao_service.pedido_criado(resultado["pedido_id"], usuario_id)
    return resultado


def listar_todos():
    return pedido_model.listar_todos()


def listar_por_usuario(usuario_id):
    auth.ensure_owner_or_admin(usuario_id)
    return pedido_model.listar_por_usuario(usuario_id)


def atualizar_status(pedido_id):
    novo_status = validators.validate_status(validators.json_body())
    pedido_model.alterar_status(pedido_id, novo_status)
    notificacao_service.status_alterado(pedido_id, novo_status)
