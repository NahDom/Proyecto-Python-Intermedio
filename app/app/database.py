"""
app/database.py
---------------
Capa de acceso a la base de datos (SQLite nativo, SIN ORM).

Responsabilidades:
  1. Abrir conexiones configuradas como pide la consigna:
       - PRAGMA foreign_keys = ON  -> SQLite respeta las claves foráneas
       - row_factory = sqlite3.Row -> cada fila se lee como diccionario (fila["nombre"])
  2. Crear las 4 tablas si no existen (init_db).
  3. Cargar los datos de prueba (seed) SOLO si las tablas están vacías.
"""

import sqlite3
from pathlib import Path

# El archivo .db queda en la raíz del proyecto (TPI/mayorista_sin_tacc.db).
# Path(__file__) = TPI/app/database.py -> .parent = app/ -> .parent = TPI/
DB_PATH = Path(__file__).resolve().parent.parent / "mayorista_sin_tacc.db"


def get_connection() -> sqlite3.Connection:
    """Devuelve una conexión NUEVA y lista para usar.

    Abrimos una conexión por operación (y la cerramos al terminar) para no
    compartir la misma conexión entre los hilos que usa FastAPI.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row            # filas accesibles por nombre de columna
    conn.execute("PRAGMA foreign_keys = ON;")  # SQLite lo trae APAGADO por defecto
    return conn


# ---------------------------------------------------------------------------
# Esquema: 2 entidades primarias + cabecera + detalle (N a M descompuesta)
# ---------------------------------------------------------------------------
SQL_CREAR_TABLAS = """
CREATE TABLE IF NOT EXISTS clientes (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    cuit          TEXT    NOT NULL UNIQUE CHECK (length(cuit) = 11),
    razon_social  TEXT    NOT NULL,
    email         TEXT,
    estado        TEXT    NOT NULL DEFAULT 'activo'
                          CHECK (estado IN ('activo', 'inactivo'))
);

CREATE TABLE IF NOT EXISTS productos (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre  TEXT    NOT NULL,
    marca   TEXT    NOT NULL,
    precio  REAL    NOT NULL CHECK (precio >= 0),
    stock   INTEGER NOT NULL CHECK (stock >= 0)
);

CREATE TABLE IF NOT EXISTS pedidos (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_id  INTEGER NOT NULL,
    fecha       TEXT    NOT NULL,
    total       REAL    NOT NULL DEFAULT 0 CHECK (total >= 0),
    FOREIGN KEY (cliente_id) REFERENCES clientes(id)
);

CREATE TABLE IF NOT EXISTS detalle_pedido (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    pedido_id        INTEGER NOT NULL,
    producto_id      INTEGER NOT NULL,
    cantidad         INTEGER NOT NULL CHECK (cantidad > 0),
    precio_unitario  REAL    NOT NULL CHECK (precio_unitario >= 0),
    FOREIGN KEY (pedido_id)   REFERENCES pedidos(id) ON DELETE CASCADE,
    FOREIGN KEY (producto_id) REFERENCES productos(id),
    UNIQUE (pedido_id, producto_id)   -- regla 4 también a nivel base de datos
);
"""

# ---------------------------------------------------------------------------
# Datos de prueba (seed)
# ---------------------------------------------------------------------------
CLIENTES_SEED = [
    # (cuit, razon_social, email, estado)
    ("30712345678", "Dietética Raíces Naturales", "ventas@raicesnaturales.com.ar", "activo"),
    ("27345678901", "Almacén Celíaco del Norte", "compras@celiacodelnorte.com.ar", "activo"),
    ("30799888776", "Mercado Saludable Sur", "admin@saludablesur.com.ar", "inactivo"),
]

PRODUCTOS_SEED = [
    # (nombre, marca, precio, stock)
    ("Premezcla Universal Sin TACC x 5kg", "Santa María", 18500, 25),
    ("Premezcla para Pizza Sin TACC x 5kg", "Kapac", 16200, 4),
    ("Fideos de Arroz Tirabuzón (Caja x 12)", "Gallo", 22000, 15),
    ("Galletitas de Vainilla Sin TACC (Caja x 24)", "Smams", 28400, 10),
    ("Alfajores de Maicena Sin TACC (Caja x 12)", "Celienergy", 19800, 0),
]


# Consultas fijas para saber si una tabla está vacía. Los nombres de tabla no
# pueden ir con '?' (los placeholders solo sirven para VALORES), por eso cada
# consulta está escrita completa y no se arma concatenando texto.
SQL_CONTAR = {
    "clientes": "SELECT COUNT(*) AS cantidad FROM clientes",
    "productos": "SELECT COUNT(*) AS cantidad FROM productos",
}


def _tabla_vacia(conn: sqlite3.Connection, tabla: str) -> bool:
    """True si la tabla no tiene filas."""
    fila = conn.execute(SQL_CONTAR[tabla]).fetchone()
    return fila["cantidad"] == 0


def init_db() -> None:
    """Crea las tablas y carga el seed. Se llama una vez al levantar el servidor."""
    conn = get_connection()
    try:
        conn.executescript(SQL_CREAR_TABLAS)

        if _tabla_vacia(conn, "clientes"):
            conn.executemany(
                "INSERT INTO clientes (cuit, razon_social, email, estado) VALUES (?, ?, ?, ?)",
                CLIENTES_SEED,
            )

        if _tabla_vacia(conn, "productos"):
            conn.executemany(
                "INSERT INTO productos (nombre, marca, precio, stock) VALUES (?, ?, ?, ?)",
                PRODUCTOS_SEED,
            )

        conn.commit()
    except sqlite3.Error:
        conn.rollback()
        raise
    finally:
        conn.close()
