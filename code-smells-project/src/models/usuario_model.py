from werkzeug.security import check_password_hash, generate_password_hash

from src.config.constants import ROLE_CUSTOMER
from src.database import get_db
from src.middlewares.error_handler import Conflict

PUBLIC_COLUMNS = "id, nome, email, tipo, criado_em"


def _to_dict(row):
    return {key: row[key] for key in row.keys()}


def listar():
    rows = get_db().execute("SELECT " + PUBLIC_COLUMNS + " FROM usuarios").fetchall()
    return [_to_dict(row) for row in rows]


def buscar_por_id(usuario_id):
    row = get_db().execute("SELECT " + PUBLIC_COLUMNS + " FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    return _to_dict(row) if row else None


def criar(nome, email, senha):
    db = get_db()
    if db.execute("SELECT 1 FROM usuarios WHERE email = ?", (email,)).fetchone():
        raise Conflict("Email já cadastrado")
    with db:
        cursor = db.execute(
            "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
            (nome, email, generate_password_hash(senha), ROLE_CUSTOMER),
        )
    return cursor.lastrowid


def autenticar(email, senha):
    row = get_db().execute("SELECT id, nome, email, tipo, senha FROM usuarios WHERE email = ?", (email,)).fetchone()
    if row is None or not check_password_hash(row["senha"], senha):
        return None
    return {"id": row["id"], "nome": row["nome"], "email": row["email"], "tipo": row["tipo"]}
