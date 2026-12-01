"""
frontend/views/historial_view.py
--------------------------------
Historial de pedidos: arriba las cabeceras, abajo el detalle del pedido seleccionado.
"""

import tkinter as tk

from frontend.components.cards import Card, Encabezado, MensajeLabel, TablaDatos, formatear_pesos
from frontend.config import COLORES, FUENTES
from frontend.services import pedido_service
from frontend.services.api_client import ApiError

FORMATO = {"total": formatear_pesos, "precio_unitario": formatear_pesos,
           "subtotal": formatear_pesos}


class HistorialView(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=COLORES["fondo"])

        Encabezado(self, "Historial de pedidos",
                   "Seleccioná un pedido para ver su detalle."
                   ).pack(fill="x", padx=20, pady=(16, 10))

        cuerpo = tk.Frame(self, bg=COLORES["fondo"])
        cuerpo.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        cuerpo.columnconfigure(0, weight=1)
        cuerpo.rowconfigure(0, weight=1)
        cuerpo.rowconfigure(1, weight=1)

        # --- Cabeceras ---
        card_pedidos = Card(cuerpo, "Pedidos registrados")
        card_pedidos.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        self.tabla_pedidos = TablaDatos(
            card_pedidos.cuerpo,
            columnas=[("id", "N° pedido", 80, "center"), ("fecha", "Fecha", 150, "center"),
                      ("razon_social", "Cliente", 260), ("cuit", "CUIT", 120, "center"),
                      ("total", "Total", 130, "e")],
            alto=8,
            al_seleccionar=self._al_seleccionar,
        )
        self.tabla_pedidos.pack(fill="both", expand=True)
        self.mensaje = MensajeLabel(card_pedidos.cuerpo)
        self.mensaje.pack(fill="x", pady=(6, 0))

        # --- Detalle ---
        card_detalle = Card(cuerpo, "Detalle del pedido seleccionado")
        card_detalle.grid(row=1, column=0, sticky="nsew")
        self.lbl_cabecera = tk.Label(card_detalle.cuerpo, text="—", font=FUENTES["negrita"],
                                     bg=COLORES["panel"], fg=COLORES["texto"], anchor="w")
        self.lbl_cabecera.pack(fill="x", pady=(0, 6))
        self.tabla_detalle = TablaDatos(
            card_detalle.cuerpo,
            columnas=[("producto_id", "ID", 50, "center"), ("nombre", "Producto", 300),
                      ("marca", "Marca", 120), ("cantidad", "Cantidad", 80, "center"),
                      ("precio_unitario", "P. unitario", 120, "e"),
                      ("subtotal", "Subtotal", 120, "e")],
            alto=6,
        )
        self.tabla_detalle.pack(fill="both", expand=True)

    # ------------------------------------------------------------------ #
    def refresh(self):
        self.mensaje.limpiar()
        self._limpiar_detalle()
        try:
            pedidos = pedido_service.listar()
        except ApiError as error:
            self.tabla_pedidos.limpiar()
            self.mensaje.error(error.mensaje)
            return

        self.tabla_pedidos.cargar(pedidos, FORMATO)
        if not pedidos:
            self.mensaje.info("Todavía no hay pedidos registrados.")

    def _limpiar_detalle(self):
        self.lbl_cabecera.config(text="—")
        self.tabla_detalle.limpiar()

    def _al_seleccionar(self, fila: dict | None):
        if fila is None:
            return
        try:
            pedido = pedido_service.obtener(fila["id"])
        except ApiError as error:
            self._limpiar_detalle()
            self.mensaje.error(error.mensaje)
            return

        self.lbl_cabecera.config(
            text=f"Pedido #{pedido['id']} · {pedido['fecha']} · {pedido['razon_social']} "
                 f"(CUIT {pedido['cuit']}) · Total {formatear_pesos(pedido['total'])}")
        self.tabla_detalle.cargar(pedido["items"], FORMATO)
