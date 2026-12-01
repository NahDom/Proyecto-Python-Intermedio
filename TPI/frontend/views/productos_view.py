"""
frontend/views/productos_view.py
--------------------------------
ABM de productos Sin TACC: listado + formulario (alta, modificación, baja).
"""

import tkinter as tk
from tkinter import messagebox

from frontend.components.cards import Card, Encabezado, MensajeLabel, TablaDatos, formatear_pesos
from frontend.components.forms import FormularioEntidad, crear_boton
from frontend.config import COLORES
from frontend.services import producto_service
from frontend.services.api_client import ApiError


def _numero_para_editar(valor) -> str:
    """18500.0 -> '18500'  |  18500.5 -> '18500.5' (para cargar en el formulario)."""
    numero = float(valor)
    return str(int(numero)) if numero.is_integer() else str(numero)


class ProductosView(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=COLORES["fondo"])
        self.producto_id_seleccionado: int | None = None

        Encabezado(self, "Productos Sin TACC",
                   "Catálogo mayorista. El stock son bultos/cajas disponibles en depósito."
                   ).pack(fill="x", padx=20, pady=(16, 10))

        cuerpo = tk.Frame(self, bg=COLORES["fondo"])
        cuerpo.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        cuerpo.columnconfigure(0, weight=3)
        cuerpo.columnconfigure(1, weight=2)
        cuerpo.rowconfigure(0, weight=1)

        # --- Listado ---
        card_listado = Card(cuerpo, "Catálogo")
        card_listado.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.tabla = TablaDatos(
            card_listado.cuerpo,
            columnas=[
                ("id", "ID", 45, "center"),
                ("nombre", "Producto", 280),
                ("marca", "Marca", 110),
                ("precio", "Precio mayorista", 120, "e"),
                ("stock", "Stock", 70, "center"),
            ],
            alto=18,
            al_seleccionar=self._al_seleccionar,
        )
        self.tabla.pack(fill="both", expand=True)

        # --- Formulario ---
        card_form = Card(cuerpo, "Datos del producto")
        card_form.grid(row=0, column=1, sticky="nsew")
        self.form = FormularioEntidad(card_form.cuerpo, campos=[
            {"clave": "nombre", "etiqueta": "Nombre"},
            {"clave": "marca", "etiqueta": "Marca"},
            {"clave": "precio", "etiqueta": "Precio ($)"},
            {"clave": "stock", "etiqueta": "Stock (bultos)"},
        ])
        self.form.pack(fill="x")
        tk.Label(card_form.cuerpo,
                 text="Precio sin puntos de miles (ej: 18500 o 18500.50).",
                 bg=COLORES["panel"], fg=COLORES["texto_suave"]).pack(anchor="w", pady=(2, 0))

        botones = tk.Frame(card_form.cuerpo, bg=COLORES["panel"])
        botones.pack(fill="x", pady=12)
        crear_boton(botones, "Nuevo", self._nuevo, "secundario").pack(side="left")
        crear_boton(botones, "Guardar", self._guardar).pack(side="left", padx=6)
        crear_boton(botones, "Eliminar", self._eliminar, "peligro").pack(side="left")

        self.mensaje = MensajeLabel(card_form.cuerpo, wraplength=380)
        self.mensaje.pack(fill="x")

    # ------------------------------------------------------------------ #
    def refresh(self):
        self._nuevo()
        self.mensaje.limpiar()
        self._cargar_tabla()

    def _cargar_tabla(self):
        try:
            self.tabla.cargar(producto_service.listar(), {"precio": formatear_pesos})
        except ApiError as error:
            self.tabla.limpiar()
            self.mensaje.error(error.mensaje)

    # ------------------------------------------------------------------ #
    def _al_seleccionar(self, fila: dict | None):
        if fila is None:
            return
        self.producto_id_seleccionado = fila["id"]
        self.form.set_valores({**fila, "precio": _numero_para_editar(fila["precio"])})
        self.mensaje.info(f"Editando producto ID {fila['id']}. Modificá y tocá 'Guardar'.")

    def _nuevo(self):
        self.producto_id_seleccionado = None
        self.tabla.quitar_seleccion()
        self.form.limpiar()
        self.mensaje.limpiar()
        self.form.foco()

    def _guardar(self):
        valores = self.form.get_valores()
        # Conversión de texto a número en el frontend (el backend vuelve a validar)
        try:
            precio = float(valores["precio"].replace(",", "."))
            stock = int(valores["stock"])
        except ValueError:
            self.mensaje.error("El precio debe ser numérico y el stock un número entero.")
            return

        datos = {"nombre": valores["nombre"], "marca": valores["marca"],
                 "precio": precio, "stock": stock}
        try:
            if self.producto_id_seleccionado is None:
                producto = producto_service.crear(datos)
                texto = f"Producto '{producto['nombre']}' creado con ID {producto['id']}."
            else:
                producto = producto_service.actualizar(self.producto_id_seleccionado, datos)
                texto = f"Producto ID {producto['id']} actualizado."
        except ApiError as error:
            self.mensaje.error(error.mensaje)
            return

        self._nuevo()
        self._cargar_tabla()
        self.mensaje.exito(texto)

    def _eliminar(self):
        if self.producto_id_seleccionado is None:
            self.mensaje.advertencia("Seleccioná un producto del catálogo para eliminarlo.")
            return
        if not messagebox.askyesno("Confirmar", "¿Eliminar el producto seleccionado?"):
            return
        try:
            respuesta = producto_service.eliminar(self.producto_id_seleccionado)
        except ApiError as error:
            self.mensaje.error(error.mensaje)
            return

        self._nuevo()
        self._cargar_tabla()
        self.mensaje.exito(respuesta["mensaje"])
