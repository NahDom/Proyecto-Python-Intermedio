"""
frontend/services/api_client.py
-------------------------------
Cliente HTTP genérico. Centraliza:
  - la URL base y el timeout,
  - la conversión de errores HTTP (400/404) y de conexión en `ApiError`,
para que las vistas solo tengan que hacer `try ... except ApiError`.
"""

import requests

from frontend.config import API_BASE_URL, TIMEOUT_SEGUNDOS


class ApiError(Exception):
    """Error al consumir la API. Guarda el mensaje del backend y el código HTTP."""

    def __init__(self, mensaje: str, status_code: int | None = None):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.status_code = status_code  # None = no hubo respuesta (servidor caído)


def _request(metodo: str, ruta: str, **kwargs):
    url = f"{API_BASE_URL}{ruta}"
    try:
        respuesta = requests.request(metodo, url, timeout=TIMEOUT_SEGUNDOS, **kwargs)
    except requests.exceptions.ConnectionError:
        raise ApiError("No se pudo conectar con el servidor. ¿Está corriendo 'python main.py'?")
    except requests.exceptions.Timeout:
        raise ApiError("El servidor tardó demasiado en responder.")
    except requests.exceptions.RequestException as error:
        raise ApiError(f"Error de comunicación: {error}")

    if respuesta.status_code >= 400:
        # El backend siempre responde {"detail": "mensaje"} en los errores
        try:
            detalle = respuesta.json().get("detail", respuesta.text)
        except ValueError:
            detalle = respuesta.text
        raise ApiError(str(detalle), respuesta.status_code)

    return respuesta.json()


def get(ruta: str, params: dict | None = None):
    return _request("GET", ruta, params=params)


def post(ruta: str, datos: dict):
    return _request("POST", ruta, json=datos)


def put(ruta: str, datos: dict):
    return _request("PUT", ruta, json=datos)


def delete(ruta: str):
    return _request("DELETE", ruta)
