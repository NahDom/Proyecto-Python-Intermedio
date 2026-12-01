"""
frontend/config.py
------------------
Configuración central del frontend: URL de la API, ventana, colores y fuentes.
Si cambia el puerto del servidor, se modifica SOLO acá.
"""

# --- Conexión con el backend ---
API_BASE_URL = "http://127.0.0.1:8000"
TIMEOUT_SEGUNDOS = 5

# --- Ventana principal ---
APP_TITULO = "Mayorista Sin TACC — Sistema de Gestión"
VENTANA_TAMANIO = "1200x720"
VENTANA_MINIMO = (1050, 640)

# --- Regla de negocio que mostramos como ayuda en pantalla ---
# (la validación real la hace el backend; esto es solo informativo)
MINIMO_MAYORISTA = 3

# --- Paleta de colores ---
COLORES = {
    "fondo": "#F4F6F3",
    "panel": "#FFFFFF",
    "sidebar": "#2F4F3A",          # verde oscuro
    "sidebar_hover": "#3E6A4D",
    "sidebar_activo": "#7BAE5E",   # verde claro
    "texto": "#1F2A22",
    "texto_suave": "#5B6B60",
    "texto_claro": "#FFFFFF",
    "primario": "#3E8E41",
    "exito": "#2E7D32",
    "error": "#C62828",
    "advertencia": "#E07B00",
    "info": "#1565C0",
    "borde": "#D5DDD7",
}

# --- Tipografías (Segoe UI viene con Windows) ---
FUENTES = {
    "titulo": ("Segoe UI", 18, "bold"),
    "subtitulo": ("Segoe UI", 12, "bold"),
    "normal": ("Segoe UI", 10),
    "negrita": ("Segoe UI", 10, "bold"),
    "chica": ("Segoe UI", 9),
    "sidebar": ("Segoe UI", 11),
}
