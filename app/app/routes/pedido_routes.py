"""
app/routes/pedido_routes.py
---------------------------
Endpoints de /pedidos (operación transaccional principal).
"""

from fastapi import APIRouter, status

from app.controllers import pedido_controller
from app.views.pedido_schema import PedidoCreate, PedidoDetalleOut, PedidoOut

router = APIRouter(prefix="/pedidos", tags=["Pedidos"])


@router.get("", response_model=list[PedidoOut])
def listar_pedidos():
    return pedido_controller.listar_pedidos()


@router.get("/{pedido_id}", response_model=PedidoDetalleOut)
def obtener_pedido(pedido_id: int):
    return pedido_controller.obtener_pedido(pedido_id)


@router.post("", response_model=PedidoDetalleOut, status_code=status.HTTP_201_CREATED)
def crear_pedido(datos: PedidoCreate):
    """Crea cabecera + detalle y descuenta stock en una única transacción.

    201 si se registró; 400 si se viola una regla de negocio (con rollback);
    404 si el cliente o algún producto no existe.
    """
    return pedido_controller.crear_pedido(datos)
