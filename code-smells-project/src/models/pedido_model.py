from src.config.constants import ORDER_TRANSITIONS
from src.database import get_db
from src.middlewares.error_handler import AppError, Conflict, NotFound

ORDERS_QUERY = """
    SELECT p.id, p.usuario_id, p.status, p.total, p.criado_em,
           i.produto_id, i.quantidade, i.preco_unitario, pr.nome AS produto_nome
      FROM pedidos p
      LEFT JOIN itens_pedido i ON i.pedido_id = p.id
      LEFT JOIN produtos pr ON pr.id = i.produto_id
    {where}
     ORDER BY p.id, i.id
"""


def _load(where="", params=()):
    rows = get_db().execute(ORDERS_QUERY.format(where=where), params).fetchall()
    pedidos = {}
    for row in rows:
        pedido = pedidos.setdefault(row["id"], {
            "id": row["id"],
            "usuario_id": row["usuario_id"],
            "status": row["status"],
            "total": row["total"],
            "criado_em": row["criado_em"],
            "itens": [],
        })
        if row["produto_id"] is not None:
            pedido["itens"].append({
                "produto_id": row["produto_id"],
                "produto_nome": row["produto_nome"] or "Desconhecido",
                "quantidade": row["quantidade"],
                "preco_unitario": row["preco_unitario"],
            })
    return list(pedidos.values())


def listar_todos():
    return _load()


def listar_por_usuario(usuario_id):
    return _load("WHERE p.usuario_id = ?", (usuario_id,))


def criar(usuario_id, quantidades):
    """quantidades: {produto_id: quantidade}, already grouped by product."""
    db = get_db()
    with db:
        if db.execute("SELECT 1 FROM usuarios WHERE id = ?", (usuario_id,)).fetchone() is None:
            raise NotFound("Usuário não encontrado")

        produtos = {}
        total = 0
        for produto_id, quantidade in quantidades.items():
            produto = db.execute("SELECT nome, preco, estoque FROM produtos WHERE id = ?", (produto_id,)).fetchone()
            if produto is None:
                raise AppError("Produto " + str(produto_id) + " não encontrado")
            if produto["estoque"] < quantidade:
                raise AppError("Estoque insuficiente para " + produto["nome"])
            produtos[produto_id] = produto
            total += produto["preco"] * quantidade

        pedido_id = db.execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, 'pendente', ?)", (usuario_id, total)
        ).lastrowid

        for produto_id, quantidade in quantidades.items():
            atualizado = db.execute(
                "UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
                (quantidade, produto_id, quantidade),
            )
            if atualizado.rowcount == 0:
                raise AppError("Estoque insuficiente para " + produtos[produto_id]["nome"])
            db.execute(
                "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
                (pedido_id, produto_id, quantidade, produtos[produto_id]["preco"]),
            )
    return {"pedido_id": pedido_id, "total": total}


def alterar_status(pedido_id, novo_status):
    db = get_db()
    with db:
        pedido = db.execute("SELECT status FROM pedidos WHERE id = ?", (pedido_id,)).fetchone()
        if pedido is None:
            raise NotFound("Pedido não encontrado")
        if novo_status not in ORDER_TRANSITIONS[pedido["status"]]:
            raise Conflict("Não é possível mudar de " + pedido["status"] + " para " + novo_status)

        db.execute("UPDATE pedidos SET status = ? WHERE id = ?", (novo_status, pedido_id))
        if novo_status == "cancelado":
            db.execute(
                "UPDATE produtos SET estoque = estoque + "
                "(SELECT COALESCE(SUM(quantidade), 0) FROM itens_pedido "
                "WHERE pedido_id = ? AND itens_pedido.produto_id = produtos.id) "
                "WHERE id IN (SELECT produto_id FROM itens_pedido WHERE pedido_id = ?)",
                (pedido_id, pedido_id),
            )


def resumo_vendas():
    db = get_db()
    total_pedidos = db.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]
    validos, faturamento = db.execute(
        "SELECT COUNT(*), SUM(total) FROM pedidos WHERE status != 'cancelado'"
    ).fetchone()
    por_status = dict(db.execute("SELECT status, COUNT(*) FROM pedidos GROUP BY status").fetchall())
    return {
        "total_pedidos": total_pedidos,
        "pedidos_validos": validos,
        "faturamento": faturamento or 0,
        "por_status": por_status,
    }
