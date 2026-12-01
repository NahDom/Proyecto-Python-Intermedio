"""
app/controllers/exceptions.py
-----------------------------
Excepciones propias del dominio.

Los controllers las lanzan y `main.py` las convierte en respuestas HTTP:
  - NoEncontradoError  -> 404 Not Found
  - ReglaNegocioError  -> 400 Bad Request
"""


class NoEncontradoError(Exception):
    """El recurso pedido (cliente, producto o pedido) no existe."""


class ReglaNegocioError(Exception):
    """Se violó una regla de negocio o un dato es inválido."""
