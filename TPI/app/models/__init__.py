"""
MODELS: acceso a datos.

Cada función recibe una conexión (`conn`) ya abierta y ejecuta SQL con
sentencias preparadas (`?`). Los models NO hacen commit ni rollback:
eso lo decide el controller, que es quien maneja la transacción.
"""
