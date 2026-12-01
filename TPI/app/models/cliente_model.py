"""
app/models/cliente_model.py
---------------------------
SQL de la tabla `clientes` (Entidad Primaria A).
Todas las consultas usan `?` para evitar inyección SQL.
"""

import sqlite3


def listar(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    return conn.execute(
        "SELECT id, cuit, razon_social, email, estado FROM clientes ORDER BY razon_social"
    ).fetchall()


def obtener_por_id(conn: sqlite3.Connection, cliente_id: int) -> sqlite3.Row | None:
    return conn.execute(
        "SELECT id, cuit, razon_social, email, estado FROM clientes WHERE id = ?", (cliente_id,)
    ).fetchone()


def obtener_por_cuit(conn: sqlite3.Connection, cuit: str) -> sqlite3.Row | None:
    """Búsqueda UNÍVOCA (Pauta Desafío A): el CUIT es UNIQUE, devuelve 1 o ninguno."""
    return conn.execute(
        "SELECT id, cuit, razon_social, email, estado FROM clientes WHERE cuit = ?", (cuit,)
    ).fetchone()


def crear(conn: sqlite3.Connection, cuit: str, razon_social: str,
          email: str | None, estado: str) -> int:
    cursor = conn.execute(
        "INSERT INTO clientes (cuit, razon_social, email, estado) VALUES (?, ?, ?, ?)",
        (cuit, razon_social, email, estado),
    )
    return cursor.lastrowid  # id generado por AUTOINCREMENT


def actualizar(conn: sqlite3.Connection, cliente_id: int, cuit: str,
               razon_social: str, email: str | None, estado: str) -> int:
    cursor = conn.execute(
        """UPDATE clientes
              SET cuit = ?, razon_social = ?, email = ?, estado = ?
            WHERE id = ?""",
        (cuit, razon_social, email, estado, cliente_id),
    )
    return cursor.rowcount  # filas afectadas (0 = no existía)


def eliminar(conn: sqlite3.Connection, cliente_id: int) -> int:
    cursor = conn.execute("DELETE FROM clientes WHERE id = ?", (cliente_id,))
    return cursor.rowcount
