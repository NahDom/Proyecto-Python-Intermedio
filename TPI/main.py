"""
main.py
-------
Punto de entrada del BACKEND. Levanta la API con Uvicorn.

    python main.py
    -> Documentación interactiva: http://127.0.0.1:8000/docs
"""

from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.controllers.exceptions import NoEncontradoError, ReglaNegocioError
from app.database import init_db
from app.routes import cliente_routes, pedido_routes, producto_routes


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Se ejecuta una vez al arrancar: crea tablas y carga el seed si hace falta."""
    init_db()
    yield


# Nota: esta variable se llama `api` para no confundirla con el paquete `app/`.
api = FastAPI(
    title="Mayorista Sin TACC — API",
    description="TPI Tecno3F: gestión de clientes, productos y pedidos mayoristas libres de gluten.",
    version="1.0.0",
    lifespan=lifespan,
)

api.include_router(cliente_routes.router)
api.include_router(producto_routes.router)
api.include_router(pedido_routes.router)


# ---------------------------------------------------------------------------
# Traducción de errores a códigos HTTP semánticos
# ---------------------------------------------------------------------------

@api.exception_handler(NoEncontradoError)
async def manejar_no_encontrado(_request: Request, exc: NoEncontradoError):
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"detail": str(exc)})


@api.exception_handler(ReglaNegocioError)
async def manejar_regla_negocio(_request: Request, exc: ReglaNegocioError):
    return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"detail": str(exc)})


@api.exception_handler(RequestValidationError)
async def manejar_validacion(_request: Request, exc: RequestValidationError):
    """Por defecto FastAPI responde 422 cuando Pydantic rechaza un dato.
    La consigna pide 200/201/400/404, así que lo convertimos en 400
    con un mensaje legible (ej: 'body → cuit: String should match pattern...')."""
    mensajes = []
    for error in exc.errors():
        campo = " → ".join(str(parte) for parte in error.get("loc", []))
        mensajes.append(f"{campo}: {error.get('msg', 'dato inválido')}")
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": "Datos inválidos. " + " | ".join(mensajes)},
    )


@api.get("/", tags=["Inicio"])
def inicio():
    return {"mensaje": "API Mayorista Sin TACC funcionando. Ver /docs"}


if __name__ == "__main__":
    # "main:api" = archivo main.py, variable api. reload=True reinicia al guardar cambios.
    uvicorn.run("main:api", host="127.0.0.1", port=8000, reload=True)
