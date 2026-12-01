"""
app/views/producto_schema.py
----------------------------
Schemas de entrada/salida para productos Sin TACC.
"""

from pydantic import BaseModel, ConfigDict, Field


class ProductoBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nombre: str = Field(..., min_length=2, max_length=120,
                        examples=["Premezcla Universal Sin TACC x 5kg"])
    marca: str = Field(..., min_length=1, max_length=60, examples=["Santa María"])
    precio: float = Field(..., ge=0, description="Precio mayorista unitario (por bulto/caja)",
                          examples=[18500])
    stock: int = Field(..., ge=0, description="Bultos/cajas disponibles en depósito",
                       examples=[25])


class ProductoCreate(ProductoBase):
    """Body para POST /productos y PUT /productos/{id}."""


class ProductoOut(ProductoBase):
    id: int
