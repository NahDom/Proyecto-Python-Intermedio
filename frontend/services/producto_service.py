"""
frontend/services/producto_service.py
-------------------------------------
Consumo de los endpoints /productos.
"""

from frontend.services import api_client


def listar() -> list[dict]:
    return api_client.get("/productos")


def obtener(producto_id: int) -> dict:
    """Se usa para refrescar el stock 'en tiempo real' del producto elegido."""
    return api_client.get(f"/productos/{producto_id}")


def buscar_por_nombre(texto: str) -> list[dict]:
    """PAUTA DESAFÍO B -> GET /productos/search?nombre=..."""
    return api_client.get("/productos/search", params={"nombre": texto})


def crear(datos: dict) -> dict:
    return api_client.post("/productos", datos)


def actualizar(producto_id: int, datos: dict) -> dict:
    return api_client.put(f"/productos/{producto_id}", datos)


def eliminar(producto_id: int) -> dict:
    return api_client.delete(f"/productos/{producto_id}")
