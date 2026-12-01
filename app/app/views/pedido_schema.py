"""
app/views/pedido_schema.py
--------------------------
Schemas del pedido mayorista (cabecera + detalle).

Importante para la defensa: acá solo validamos FORMA (tipos, > 0, al menos
un ítem). Las REGLAS DE NEGOCIO (mínimo mayorista de 3, stock, cliente
inactivo, productos repetidos) se validan en el controller, que es donde
corresponde según MVC.
"""

from pydantic import BaseModel, Field


# ------------------------------- Entrada -----------------------------------

class ItemPedidoIn(BaseModel):
    producto_id: int = Field(..., gt=0, examples=[1])
    cantidad: int = Field(..., gt=0, examples=[5])


class PedidoCreate(BaseModel):
    cliente_id: int = Field(..., gt=0, examples=[1])
    items: list[ItemPedidoIn] = Field(..., min_length=1)


# -------------------------------- Salida -----------------------------------

class DetalleOut(BaseModel):
    producto_id: int
    nombre: str
    marca: str
    cantidad: int
    precio_unitario: float
    subtotal: float


class PedidoOut(BaseModel):
    """Cabecera del pedido (para el listado del historial)."""
    id: int
    cliente_id: int
    razon_social: str
    cuit: str
    fecha: str
    total: float


class PedidoDetalleOut(PedidoOut):
    """Cabecera + líneas de detalle."""
    items: list[DetalleOut]
