"""
app/routes/cliente_routes.py
----------------------------
Endpoints de /clientes.

¡OJO con el ORDEN! `/clientes/search` se declara ANTES que
`/clientes/{cliente_id}`. Si fuera al revés, FastAPI intentaría
interpretar la palabra "search" como un cliente_id (entero) y fallaría.
"""

from fastapi import APIRouter, Query, status

from app.controllers import cliente_controller
from app.views.cliente_schema import ClienteCreate, ClienteOut
from app.views.mensaje_schema import MensajeOut

router = APIRouter(prefix="/clientes", tags=["Clientes"])


@router.get("", response_model=list[ClienteOut])
def listar_clientes():
    return cliente_controller.listar_clientes()


@router.get("/search", response_model=ClienteOut)
def buscar_cliente_por_cuit(
    cuit: str = Query(..., description="CUIT sin guiones (11 dígitos)",
                      examples=["30712345678"]),
):
    """PAUTA DESAFÍO A: búsqueda unívoca. 200 si existe, 404 si no, 400 si el CUIT es inválido."""
    return cliente_controller.buscar_por_cuit(cuit)


@router.get("/{cliente_id}", response_model=ClienteOut)
def obtener_cliente(cliente_id: int):
    return cliente_controller.obtener_cliente(cliente_id)


@router.post("", response_model=ClienteOut, status_code=status.HTTP_201_CREATED)
def crear_cliente(datos: ClienteCreate):
    return cliente_controller.crear_cliente(datos)


@router.put("/{cliente_id}", response_model=ClienteOut)
def actualizar_cliente(cliente_id: int, datos: ClienteCreate):
    return cliente_controller.actualizar_cliente(cliente_id, datos)


@router.delete("/{cliente_id}", response_model=MensajeOut)
def eliminar_cliente(cliente_id: int):
    return cliente_controller.eliminar_cliente(cliente_id)
