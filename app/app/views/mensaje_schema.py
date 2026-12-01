"""
app/views/mensaje_schema.py
---------------------------
Schema común para respuestas de texto simples (por ejemplo, DELETE).
"""

from pydantic import BaseModel


class MensajeOut(BaseModel):
    mensaje: str
