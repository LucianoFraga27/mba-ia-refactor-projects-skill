import logging

from src.database import get_db

logger = logging.getLogger(__name__)

TABLES = ["itens_pedido", "pedidos", "produtos", "usuarios"]


def reset_database():
    db = get_db()
    with db:
        for table in TABLES:
            db.execute("DELETE FROM " + table)
    logger.warning("database reset by admin")
