"""
app/views/cliente_schema.py
---------------------------
Schemas de entrada/salida para clientes mayoristas.
"""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ClienteBase(BaseModel):
    # Quita espacios al principio y al final de todos los textos
    model_config = ConfigDict(str_strip_whitespace=True)

    cuit: str = Field(
        ...,
        pattern=r"^[0-9]{11}$",
        description="CUIT sin guiones (11 dígitos)",
        examples=["30712345678"],
    )
    razon_social: str = Field(..., min_length=2, max_length=120,
                              examples=["Dietética Raíces Naturales"])
    email: str | None = Field(
        default=None,
        max_length=120,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",   # validación simple: algo@algo.algo
        examples=["ventas@raicesnaturales.com.ar"],
    )
    estado: Literal["activo", "inactivo"] = "activo"

    @field_validator("cuit", mode="before")
    @classmethod
    def limpiar_cuit(cls, valor):
        """Si escriben '30-71234567-8' lo dejamos como '30712345678'."""
        if isinstance(valor, str):
            return valor.replace("-", "").replace(" ", "")
        return valor

    @field_validator("email", mode="before")
    @classmethod
    def email_vacio_a_none(cls, valor):
        """Un email vacío ("") se guarda como NULL en vez de fallar la validación."""
        if isinstance(valor, str) and valor.strip() == "":
            return None
        return valor


class ClienteCreate(ClienteBase):
    """Body para POST /clientes y PUT /clientes/{id}."""


class ClienteOut(ClienteBase):
    """Lo que devuelve la API (incluye el id generado por la base)."""
    id: int
