"""
app/controllers/cliente_controller.py
-------------------------------------
Lógica de negocio de clientes mayoristas.
"""

import re
import sqlite3

from app.controllers.exceptions import NoEncontradoError, ReglaNegocioError
from app.database import get_connection
from app.models import cliente_model
from app.views.cliente_schema import ClienteCreate


def _normalizar_cuit(cuit: str | None) -> str:
    """Saca guiones/espacios y verifica que queden exactamente 11 dígitos."""
    limpio = (cuit or "").replace("-", "").replace(" ", "").strip()
    if not re.fullmatch(r"[0-9]{11}", limpio):
        raise ReglaNegocioError("El CUIT debe tener 11 dígitos numéricos, sin guiones.")
    return limpio


# ------------------------------- Lectura -----------------------------------

def listar_clientes() -> list[dict]:
    conn = get_connection()
    try:
        return [dict(fila) for fila in cliente_model.listar(conn)]
    finally:
        conn.close()


def obtener_cliente(cliente_id: int) -> dict:
    conn = get_connection()
    try:
        fila = cliente_model.obtener_por_id(conn, cliente_id)
        if fila is None:
            raise NoEncontradoError(f"No existe el cliente con ID {cliente_id}.")
        return dict(fila)
    finally:
        conn.close()


def buscar_por_cuit(cuit: str) -> dict:
    """PAUTA DESAFÍO A: búsqueda unívoca por CUIT.

    - CUIT mal formado -> 400
    - CUIT inexistente -> 404 (el frontend lo muestra como advertencia)
    """
    cuit_limpio = _normalizar_cuit(cuit)
    conn = get_connection()
    try:
        fila = cliente_model.obtener_por_cuit(conn, cuit_limpio)
        if fila is None:
            raise NoEncontradoError(f"No existe ningún cliente con CUIT {cuit_limpio}.")
        return dict(fila)
    finally:
        conn.close()


# ------------------------------- Escritura ---------------------------------

def crear_cliente(datos: ClienteCreate) -> dict:
    conn = get_connection()
    try:
        if cliente_model.obtener_por_cuit(conn, datos.cuit) is not None:
            raise ReglaNegocioError(f"Ya existe un cliente con el CUIT {datos.cuit}.")

        nuevo_id = cliente_model.crear(
            conn, datos.cuit, datos.razon_social, datos.email, datos.estado
        )
        conn.commit()
        return dict(cliente_model.obtener_por_id(conn, nuevo_id))
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def actualizar_cliente(cliente_id: int, datos: ClienteCreate) -> dict:
    conn = get_connection()
    try:
        if cliente_model.obtener_por_id(conn, cliente_id) is None:
            raise NoEncontradoError(f"No existe el cliente con ID {cliente_id}.")

        # Si cambia el CUIT, no puede quedar repetido con OTRO cliente
        otro = cliente_model.obtener_por_cuit(conn, datos.cuit)
        if otro is not None and otro["id"] != cliente_id:
            raise ReglaNegocioError(f"El CUIT {datos.cuit} ya pertenece a otro cliente.")

        cliente_model.actualizar(
            conn, cliente_id, datos.cuit, datos.razon_social, datos.email, datos.estado
        )
        conn.commit()
        return dict(cliente_model.obtener_por_id(conn, cliente_id))
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def eliminar_cliente(cliente_id: int) -> dict:
    conn = get_connection()
    try:
        if cliente_model.obtener_por_id(conn, cliente_id) is None:
            raise NoEncontradoError(f"No existe el cliente con ID {cliente_id}.")

        cliente_model.eliminar(conn, cliente_id)
        conn.commit()
        return {"mensaje": f"Cliente {cliente_id} eliminado correctamente."}
    except sqlite3.IntegrityError:
        # Gracias a PRAGMA foreign_keys = ON, SQLite impide borrar un cliente
        # que tiene pedidos asociados (integridad referencial).
        conn.rollback()
        raise ReglaNegocioError(
            "No se puede eliminar: el cliente tiene pedidos registrados. "
            "Si ya no opera, marcalo como 'inactivo'."
        )
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
