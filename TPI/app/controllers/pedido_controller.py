"""
app/controllers/pedido_controller.py
------------------------------------
Corazón del TPI: registrar un pedido mayorista de forma ATÓMICA (ACID).

Reglas de negocio propias:
  1. Un cliente inactivo no puede realizar pedidos .................. 400
  2. No se puede pedir más que el stock disponible (y se descuenta
     dentro de la MISMA transacción) .................................. 400 + rollback
  3. Mínimo mayorista: al menos 3 bultos/unidades por línea ......... 400
  4. El mismo producto no puede repetirse en un pedido .............. 400
"""

import sqlite3
from datetime import datetime

from app.controllers.exceptions import NoEncontradoError, ReglaNegocioError
from app.database import get_connection
from app.models import cliente_model, pedido_model, producto_model
from app.views.pedido_schema import PedidoCreate

MINIMO_MAYORISTA = 3  # regla 3


# ------------------------------- Lectura -----------------------------------

def _armar_pedido(conn: sqlite3.Connection, pedido_id: int) -> dict:
    """Junta cabecera + detalle en un solo diccionario."""
    cabecera = pedido_model.obtener_por_id(conn, pedido_id)
    if cabecera is None:
        raise NoEncontradoError(f"No existe el pedido con ID {pedido_id}.")
    pedido = dict(cabecera)
    pedido["items"] = [dict(fila) for fila in pedido_model.obtener_detalle(conn, pedido_id)]
    return pedido


def listar_pedidos() -> list[dict]:
    conn = get_connection()
    try:
        return [dict(fila) for fila in pedido_model.listar(conn)]
    finally:
        conn.close()


def obtener_pedido(pedido_id: int) -> dict:
    conn = get_connection()
    try:
        return _armar_pedido(conn, pedido_id)
    finally:
        conn.close()


# --------------------------- Operación transaccional -----------------------

def _validar_items(datos: PedidoCreate) -> None:
    """Reglas que se pueden chequear sin tocar la base (3 y 4)."""
    # Regla 4: productos repetidos
    ids = [item.producto_id for item in datos.items]
    if len(ids) != len(set(ids)):
        raise ReglaNegocioError(
            "El mismo producto no puede repetirse dentro de un pedido. "
            "Sumá las cantidades en una sola línea."
        )

    # Regla 3: mínimo mayorista por línea
    for item in datos.items:
        if item.cantidad < MINIMO_MAYORISTA:
            raise ReglaNegocioError(
                f"Mínimo mayorista: cada producto debe pedirse de a al menos "
                f"{MINIMO_MAYORISTA} bultos/unidades (producto ID {item.producto_id}: "
                f"pediste {item.cantidad})."
            )


def crear_pedido(datos: PedidoCreate) -> dict:
    """Crea cabecera + detalle y descuenta stock en UNA sola transacción.

    Si cualquier paso falla (stock insuficiente en el 3er producto, por
    ejemplo), `conn.rollback()` deshace TODO: no queda la cabecera, ni las
    líneas anteriores, ni los descuentos de stock ya hechos.
    """
    # Reglas 3 y 4 antes de abrir la transacción (no tocan la base)
    _validar_items(datos)

    conn = get_connection()
    try:
        # BEGIN IMMEDIATE toma el bloqueo de escritura desde el inicio:
        # nadie más puede modificar el stock mientras armamos el pedido.
        conn.execute("BEGIN IMMEDIATE")

        # --- Cliente: existe (404) y está activo (regla 1 -> 400) ---
        cliente = cliente_model.obtener_por_id(conn, datos.cliente_id)
        if cliente is None:
            raise NoEncontradoError(f"No existe el cliente con ID {datos.cliente_id}.")
        if cliente["estado"] != "activo":
            raise ReglaNegocioError(
                f"El cliente '{cliente['razon_social']}' está INACTIVO "
                f"(cuenta suspendida o dada de baja) y no puede realizar pedidos."
            )

        # --- Cabecera (el total se calcula abajo) ---
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        pedido_id = pedido_model.crear_cabecera(conn, datos.cliente_id, fecha, 0)

        # --- Detalle + validación y descuento de stock (regla 2) ---
        total = 0.0
        for item in datos.items:
            producto = producto_model.obtener_por_id(conn, item.producto_id)
            if producto is None:
                raise NoEncontradoError(f"No existe el producto con ID {item.producto_id}.")

            if item.cantidad > producto["stock"]:
                raise ReglaNegocioError(
                    f"Stock insuficiente para '{producto['nombre']}': "
                    f"disponible {producto['stock']}, pedido {item.cantidad}. "
                    f"No se registró ningún cambio."
                )

            filas = producto_model.descontar_stock(conn, item.producto_id, item.cantidad)
            if filas == 0:  # seguro extra (ver producto_model.descontar_stock)
                raise ReglaNegocioError(
                    f"No se pudo descontar el stock de '{producto['nombre']}'."
                )

            pedido_model.crear_detalle(
                conn, pedido_id, item.producto_id, item.cantidad, producto["precio"]
            )
            total += item.cantidad * producto["precio"]

        pedido_model.actualizar_total(conn, pedido_id, round(total, 2))

        conn.commit()  # recién acá se confirma TODO junto
        return _armar_pedido(conn, pedido_id)

    except sqlite3.IntegrityError as error:
        # Ej.: se violó UNIQUE(pedido_id, producto_id) o algún CHECK
        conn.rollback()
        raise ReglaNegocioError(f"Error de integridad en la base de datos: {error}")
    except Exception:
        # NoEncontradoError, ReglaNegocioError o cualquier error inesperado
        conn.rollback()
        raise
    finally:
        conn.close()
