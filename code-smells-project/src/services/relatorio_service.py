from src.config.constants import DISCOUNT_TIERS
from src.models import pedido_model


def discount_for(revenue):
    return next((revenue * rate for floor, rate in DISCOUNT_TIERS if revenue > floor), 0)


def relatorio_vendas():
    resumo = pedido_model.resumo_vendas()
    faturamento = resumo["faturamento"]
    desconto = discount_for(faturamento)
    por_status = resumo["por_status"]
    validos = resumo["pedidos_validos"]
    return {
        "total_pedidos": resumo["total_pedidos"],
        "faturamento_bruto": round(faturamento, 2),
        "desconto_aplicavel": round(desconto, 2),
        "faturamento_liquido": round(faturamento - desconto, 2),
        "pedidos_pendentes": por_status.get("pendente", 0),
        "pedidos_aprovados": por_status.get("aprovado", 0),
        "pedidos_cancelados": por_status.get("cancelado", 0),
        "ticket_medio": round(faturamento / validos, 2) if validos > 0 else 0,
    }
