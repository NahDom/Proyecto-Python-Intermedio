"""
frontend/app.py
---------------
MainWindow: ventana principal y ORQUESTADOR del frontend.

  - Crea la barra lateral (Sidebar) y el contenedor de pantallas.
  - Instancia una vez cada vista.
  - Al cambiar de solapa: oculta la vista actual (pack_forget), monta la
    nueva (pack) y llama a su refresh() para recargar datos (montaje reactivo).
"""

import tkinter as tk
from tkinter import ttk

from frontend.components.sidebar import Sidebar
from frontend.config import APP_TITULO, COLORES, FUENTES, VENTANA_MINIMO, VENTANA_TAMANIO
from frontend.views.clientes_view import ClientesView
from frontend.views.historial_view import HistorialView
from frontend.views.nuevo_pedido_view import NuevoPedidoView
from frontend.views.productos_view import ProductosView

# (clave interna, texto del botón) — el orden es el de la barra lateral
OPCIONES_MENU = [
    ("nuevo_pedido", "Nuevo pedido"),
    ("clientes", "Clientes"),
    ("productos", "Productos"),
    ("historial", "Historial"),
]


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITULO)
        self.geometry(VENTANA_TAMANIO)
        self.minsize(*VENTANA_MINIMO)
        self.configure(bg=COLORES["fondo"])
        self._configurar_estilos()

        # --- Barra lateral fija (izquierda) ---
        self.sidebar = Sidebar(self, OPCIONES_MENU, al_cambiar=self.mostrar_vista)
        self.sidebar.pack(side="left", fill="y")

        # --- Contenedor donde se montan las vistas (derecha) ---
        self.contenedor = tk.Frame(self, bg=COLORES["fondo"])
        self.contenedor.pack(side="right", fill="both", expand=True)

        # Se crean UNA sola vez; después solo se muestran/ocultan
        self.vistas = {
            "nuevo_pedido": NuevoPedidoView(self.contenedor),
            "clientes": ClientesView(self.contenedor),
            "productos": ProductosView(self.contenedor),
            "historial": HistorialView(self.contenedor),
        }
        self.vista_actual: tk.Frame | None = None

        self.mostrar_vista("nuevo_pedido")

    def _configurar_estilos(self):
        estilo = ttk.Style(self)
        try:
            estilo.theme_use("clam")   # permite colorear encabezados del Treeview
        except tk.TclError:
            pass
        estilo.configure("Treeview", font=FUENTES["normal"], rowheight=24,
                         background=COLORES["panel"], fieldbackground=COLORES["panel"],
                         foreground=COLORES["texto"])
        estilo.configure("Treeview.Heading", font=FUENTES["negrita"],
                         background=COLORES["borde"], foreground=COLORES["texto"])
        estilo.map("Treeview",
                   background=[("selected", COLORES["sidebar_activo"])],
                   foreground=[("selected", COLORES["texto_claro"])])
        estilo.configure("TEntry", padding=4)

    def mostrar_vista(self, clave: str):
        """Cambio de solapa: pack_forget de la actual + pack de la nueva + refresh()."""
        if self.vista_actual is not None:
            self.vista_actual.pack_forget()

        vista = self.vistas[clave]
        vista.pack(fill="both", expand=True)
        vista.refresh()

        self.vista_actual = vista
        self.sidebar.marcar_activo(clave)
