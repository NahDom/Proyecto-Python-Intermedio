"""
app/controllers/producto_controller.py
--------------------------------------
Lógica de negocio de productos Sin TACC.
"""

import sqlite3

from app.controllers.exceptions import NoEncontradoError, ReglaNegocioError
from app.database import get_connection
from app.models import producto_model
from app.views.producto_schema import ProductoCreate

# Largo mínimo del texto de búsqueda: evita que con 1 letra se devuelva
# prácticamente todo el catálogo (justo lo que la Pauta Desafío quiere evitar).
MIN_CARACTERES_BUSQUEDA = 2


# ------------------------------- Lectura -----------------------------------

def listar_productos() -> list[dict]:
    conn = get_connection()
    try:
        return [dict(fila) for fila in producto_model.listar(conn)]
    finally:
        conn.close()


def obtener_producto(producto_id: int) -> dict:
    """También lo usa el frontend para refrescar el stock 'en tiempo real'."""
    conn = get_connection()
    try:
        fila = producto_model.obtener_por_id(conn, producto_id)
        if fila is None:
            raise NoEncontradoError(f"No existe el producto con ID {producto_id}.")
        return dict(fila)
    finally:
        conn.close()


def buscar_productos(nombre: str) -> list[dict]:
    """PAUTA DESAFÍO B: búsqueda parcial con LIKE.

    Devuelve una lista (puede estar vacía -> 200 con []). El frontend decide:
    0 resultados = aviso, 1 = selección directa, varios = listado para elegir.
    """
    texto = (nombre or "").strip()
    if len(texto) < MIN_CARACTERES_BUSQUEDA:
        raise ReglaNegocioError(
            f"Escribí al menos {MIN_CARACTERES_BUSQUEDA} caracteres para buscar."
        )
    conn = get_connection()
    try:
        return [dict(fila) for fila in producto_model.buscar_por_nombre(conn, texto)]
    finally:
        conn.close()


# ------------------------------- Escritura ---------------------------------

def crear_producto(datos: ProductoCreate) -> dict:
    conn = get_connection()
    try:
        nuevo_id = producto_model.crear(
            conn, datos.nombre, datos.marca, datos.precio, datos.stock
        )
        conn.commit()
        return dict(producto_model.obtener_por_id(conn, nuevo_id))
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def actualizar_producto(producto_id: int, datos: ProductoCreate) -> dict:
    conn = get_connection()
    try:
        if producto_model.obtener_por_id(conn, producto_id) is None:
            raise NoEncontradoError(f"No existe el producto con ID {producto_id}.")

        producto_model.actualizar(
            conn, producto_id, datos.nombre, datos.marca, datos.precio, datos.stock
        )
        conn.commit()
        return dict(producto_model.obtener_por_id(conn, producto_id))
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def eliminar_producto(producto_id: int) -> dict:
    conn = get_connection()
    try:
        if producto_model.obtener_por_id(conn, producto_id) is None:
            raise NoEncontradoError(f"No existe el producto con ID {producto_id}.")

        producto_model.eliminar(conn, producto_id)
        conn.commit()
        return {"mensaje": f"Producto {producto_id} eliminado correctamente."}
    except sqlite3.IntegrityError:
        conn.rollback()
        raise ReglaNegocioError(
            "No se puede eliminar: el producto figura en pedidos registrados."
        )
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
