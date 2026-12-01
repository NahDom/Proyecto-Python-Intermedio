"""
frontend/services/pedido_service.py
-----------------------------------
Consumo de los endpoints /pedidos.
"""

from frontend.services import api_client


def listar() -> list[dict]:
    return api_client.get("/pedidos")


def obtener(pedido_id: int) -> dict:
    return api_client.get(f"/pedidos/{pedido_id}")


def crear(cliente_id: int, items: list[dict]) -> dict:
    """items = [{"producto_id": 1, "cantidad": 5}, ...]"""
    return api_client.post("/pedidos", {"cliente_id": cliente_id, "items": items})
