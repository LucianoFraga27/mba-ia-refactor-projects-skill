from flask import current_app

from src.database import get_db


def status():
    db = get_db()
    counts = {
        table: db.execute("SELECT COUNT(*) FROM " + table).fetchone()[0]
        for table in ("produtos", "usuarios", "pedidos")
    }
    return {
        "status": "ok",
        "database": "connected",
        "counts": counts,
        "versao": current_app.config["APP_VERSION"],
        "ambiente": current_app.config["APP_ENV"],
    }
