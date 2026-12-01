"""
app/models/pedido_model.py
--------------------------
SQL de `pedidos` (Cabecera Transaccional) y `detalle_pedido` (Detalle).
"""

import sqlite3


# ----------------------------- Escritura -----------------------------------

def crear_cabecera(conn: sqlite3.Connection, cliente_id: int,
                   fecha: str, total: float = 0) -> int:
    cursor = conn.execute(
        "INSERT INTO pedidos (cliente_id, fecha, total) VALUES (?, ?, ?)",
        (cliente_id, fecha, total),
    )
    return cursor.lastrowid


def crear_detalle(conn: sqlite3.Connection, pedido_id: int, producto_id: int,
                  cantidad: int, precio_unitario: float) -> int:
    """Guarda una línea del pedido.

    Se guarda el precio_unitario del MOMENTO de la venta: si mañana cambia el
    precio del producto, el historial no se altera.
    """
    cursor = conn.execute(
        """INSERT INTO detalle_pedido (pedido_id, producto_id, cantidad, precio_unitario)
           VALUES (?, ?, ?, ?)""",
        (pedido_id, producto_id, cantidad, precio_unitario),
    )
    return cursor.lastrowid


def actualizar_total(conn: sqlite3.Connection, pedido_id: int, total: float) -> None:
    conn.execute("UPDATE pedidos SET total = ? WHERE id = ?", (total, pedido_id))


# ------------------------------ Lectura ------------------------------------

SQL_CABECERA = """
    SELECT p.id, p.cliente_id, c.razon_social, c.cuit, p.fecha, p.total
      FROM pedidos p
      JOIN clientes c ON c.id = p.cliente_id
"""


def listar(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    """Historial: pedidos más recientes primero."""
    return conn.execute(SQL_CABECERA + " ORDER BY p.id DESC").fetchall()


def obtener_por_id(conn: sqlite3.Connection, pedido_id: int) -> sqlite3.Row | None:
    return conn.execute(SQL_CABECERA + " WHERE p.id = ?", (pedido_id,)).fetchone()


def obtener_detalle(conn: sqlite3.Connection, pedido_id: int) -> list[sqlite3.Row]:
    return conn.execute(
        """SELECT d.producto_id, pr.nombre, pr.marca, d.cantidad, d.precio_unitario,
                  (d.cantidad * d.precio_unitario) AS subtotal
             FROM detalle_pedido d
             JOIN productos pr ON pr.id = d.producto_id
            WHERE d.pedido_id = ?
            ORDER BY d.id""",
        (pedido_id,),
    ).fetchall()
