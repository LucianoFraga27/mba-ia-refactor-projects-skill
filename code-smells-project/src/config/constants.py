VALID_CATEGORIES = ["informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"]
DEFAULT_CATEGORY = "geral"

ORDER_STATUSES = ["pendente", "aprovado", "enviado", "entregue", "cancelado"]
ORDER_TRANSITIONS = {
    "pendente": {"aprovado", "cancelado"},
    "aprovado": {"enviado", "cancelado"},
    "enviado": {"entregue"},
    "entregue": set(),
    "cancelado": set(),
}

ROLE_ADMIN = "admin"
ROLE_CUSTOMER = "cliente"

PRODUCT_NAME_MIN = 2
PRODUCT_NAME_MAX = 200

DISCOUNT_TIERS = [(10_000, 0.10), (5_000, 0.05), (1_000, 0.02)]
