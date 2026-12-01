"""
frontend/services/cliente_service.py
------------------------------------
Consumo de los endpoints /clientes.
"""

from frontend.services import api_client


def listar() -> list[dict]:
    return api_client.get("/clientes")


def buscar_por_cuit(cuit: str) -> dict:
    """PAUTA DESAFÍO A -> GET /clientes/search?cuit=...
    `params` arma el query string de forma segura (no concatenamos a mano)."""
    return api_client.get("/clientes/search", params={"cuit": cuit})


def crear(datos: dict) -> dict:
    return api_client.post("/clientes", datos)


def actualizar(cliente_id: int, datos: dict) -> dict:
    return api_client.put(f"/clientes/{cliente_id}", datos)


def eliminar(cliente_id: int) -> dict:
    return api_client.delete(f"/clientes/{cliente_id}")
