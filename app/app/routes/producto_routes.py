"""
app/routes/producto_routes.py
-----------------------------
Endpoints de /productos. Igual que en clientes, `/search` va antes que `/{producto_id}`.
"""

from fastapi import APIRouter, Query, status

from app.controllers import producto_controller
from app.views.mensaje_schema import MensajeOut
from app.views.producto_schema import ProductoCreate, ProductoOut

router = APIRouter(prefix="/productos", tags=["Productos"])


@router.get("", response_model=list[ProductoOut])
def listar_productos():
    return producto_controller.listar_productos()


@router.get("/search", response_model=list[ProductoOut])
def buscar_productos(
    nombre: str = Query(..., description="Texto parcial del nombre (LIKE %texto%)",
                        examples=["premezcla"]),
):
    """PAUTA DESAFÍO B: búsqueda parcial. Devuelve 0, 1 o varios productos."""
    return producto_controller.buscar_productos(nombre)


@router.get("/{producto_id}", response_model=ProductoOut)
def obtener_producto(producto_id: int):
    return producto_controller.obtener_producto(producto_id)


@router.post("", response_model=ProductoOut, status_code=status.HTTP_201_CREATED)
def crear_producto(datos: ProductoCreate):
    return producto_controller.crear_producto(datos)


@router.put("/{producto_id}", response_model=ProductoOut)
def actualizar_producto(producto_id: int, datos: ProductoCreate):
    return producto_controller.actualizar_producto(producto_id, datos)


@router.delete("/{producto_id}", response_model=MensajeOut)
def eliminar_producto(producto_id: int):
    return producto_controller.eliminar_producto(producto_id)
