"""
app/models/producto_model.py
----------------------------
SQL de la tabla `productos` (Entidad Primaria B).
"""

import sqlite3


def listar(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    return conn.execute(
        "SELECT id, nombre, marca, precio, stock FROM productos ORDER BY nombre"
    ).fetchall()


def obtener_por_id(conn: sqlite3.Connection, producto_id: int) -> sqlite3.Row | None:
    return conn.execute(
        "SELECT id, nombre, marca, precio, stock FROM productos WHERE id = ?", (producto_id,)
    ).fetchone()


def buscar_por_nombre(conn: sqlite3.Connection, texto: str) -> list[sqlite3.Row]:
    """Búsqueda PARCIAL (Pauta Desafío B) con LIKE %texto%.

    Los comodines % se agregan al VALOR que pasamos al `?`, no se concatenan
    en el SQL: así seguimos usando sentencia preparada.
    En SQLite, LIKE no distingue mayúsculas/minúsculas para letras ASCII
    ("premezcla" encuentra "Premezcla").
    """
    patron = f"%{texto}%"
    return conn.execute(
        "SELECT id, nombre, marca, precio, stock FROM productos WHERE nombre LIKE ? ORDER BY nombre",
        (patron,),
    ).fetchall()


def crear(conn: sqlite3.Connection, nombre: str, marca: str,
          precio: float, stock: int) -> int:
    cursor = conn.execute(
        "INSERT INTO productos (nombre, marca, precio, stock) VALUES (?, ?, ?, ?)",
        (nombre, marca, precio, stock),
    )
    return cursor.lastrowid


def actualizar(conn: sqlite3.Connection, producto_id: int, nombre: str,
               marca: str, precio: float, stock: int) -> int:
    cursor = conn.execute(
        """UPDATE productos
              SET nombre = ?, marca = ?, precio = ?, stock = ?
            WHERE id = ?""",
        (nombre, marca, precio, stock, producto_id),
    )
    return cursor.rowcount


def eliminar(conn: sqlite3.Connection, producto_id: int) -> int:
    cursor = conn.execute("DELETE FROM productos WHERE id = ?", (producto_id,))
    return cursor.rowcount


def descontar_stock(conn: sqlite3.Connection, producto_id: int, cantidad: int) -> int:
    """Resta `cantidad` al stock SOLO si alcanza.

    La condición `AND stock >= ?` es un seguro extra: si el stock no alcanza,
    el UPDATE no modifica ninguna fila (rowcount = 0) y el controller hace rollback.
    """
    cursor = conn.execute(
        "UPDATE productos SET stock = stock - ? WHERE id = ? AND stock >= ?",
        (cantidad, producto_id, cantidad),
    )
    return cursor.rowcount
