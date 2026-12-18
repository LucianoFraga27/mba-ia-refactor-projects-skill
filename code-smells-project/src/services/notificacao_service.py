import logging

logger = logging.getLogger(__name__)


def pedido_criado(pedido_id, usuario_id):
    logger.info("order created: pedido=%s usuario=%s (email/sms/push would be sent here)", pedido_id, usuario_id)


def status_alterado(pedido_id, novo_status):
    logger.info("order status changed: pedido=%s status=%s", pedido_id, novo_status)
