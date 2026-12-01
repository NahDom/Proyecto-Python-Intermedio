"""
frontend/views/clientes_view.py
-------------------------------
ABM de clientes mayoristas: listado + formulario (alta, modificación, baja).
"""

import tkinter as tk
from tkinter import messagebox

from frontend.components.cards import Card, Encabezado, MensajeLabel, TablaDatos
from frontend.components.forms import FormularioEntidad, crear_boton
from frontend.config import COLORES
from frontend.services import cliente_service
from frontend.services.api_client import ApiError


class ClientesView(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=COLORES["fondo"])
        self.cliente_id_seleccionado: int | None = None

        Encabezado(self, "Clientes mayoristas",
                   "Dietéticas, almacenes y comercios que compran por bulto."
                   ).pack(fill="x", padx=20, pady=(16, 10))

        cuerpo = tk.Frame(self, bg=COLORES["fondo"])
        cuerpo.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        cuerpo.columnconfigure(0, weight=3)
        cuerpo.columnconfigure(1, weight=2)
        cuerpo.rowconfigure(0, weight=1)

        # --- Listado ---
        card_listado = Card(cuerpo, "Listado")
        card_listado.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.tabla = TablaDatos(
            card_listado.cuerpo,
            columnas=[
                ("id", "ID", 45, "center"),
                ("cuit", "CUIT", 110, "center"),
                ("razon_social", "Razón social", 210),
                ("email", "Email", 210),
                ("estado", "Estado", 80, "center"),
            ],
            alto=18,
            al_seleccionar=self._al_seleccionar,
        )
        self.tabla.pack(fill="both", expand=True)

        # --- Formulario ---
        card_form = Card(cuerpo, "Datos del cliente")
        card_form.grid(row=0, column=1, sticky="nsew")
        self.form = FormularioEntidad(card_form.cuerpo, campos=[
            {"clave": "cuit", "etiqueta": "CUIT"},
            {"clave": "razon_social", "etiqueta": "Razón social"},
            {"clave": "email", "etiqueta": "Email"},
            {"clave": "estado", "etiqueta": "Estado", "tipo": "opciones",
             "opciones": ["activo", "inactivo"]},
        ])
        self.form.pack(fill="x")
        tk.Label(card_form.cuerpo, text="CUIT: 11 dígitos, sin guiones.",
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
        """Se llama al entrar a la solapa: recarga datos desde la API."""
        self._nuevo()
        self.mensaje.limpiar()
        self._cargar_tabla()

    def _cargar_tabla(self):
        try:
            self.tabla.cargar(cliente_service.listar())
        except ApiError as error:
            self.tabla.limpiar()
            self.mensaje.error(error.mensaje)

    # ------------------------------------------------------------------ #
    def _al_seleccionar(self, fila: dict | None):
        if fila is None:
            return
        self.cliente_id_seleccionado = fila["id"]
        self.form.set_valores(fila)
        self.mensaje.info(f"Editando cliente ID {fila['id']}. Modificá y tocá 'Guardar'.")

    def _nuevo(self):
        self.cliente_id_seleccionado = None
        self.tabla.quitar_seleccion()
        self.form.limpiar()
        self.mensaje.limpiar()
        self.form.foco()

    def _guardar(self):
        valores = self.form.get_valores()
        datos = {
            "cuit": valores["cuit"],
            "razon_social": valores["razon_social"],
            "email": valores["email"] or None,
            "estado": valores["estado"],
        }
        try:
            if self.cliente_id_seleccionado is None:
                cliente = cliente_service.crear(datos)
                texto = f"Cliente '{cliente['razon_social']}' creado con ID {cliente['id']}."
            else:
                cliente = cliente_service.actualizar(self.cliente_id_seleccionado, datos)
                texto = f"Cliente ID {cliente['id']} actualizado."
        except ApiError as error:
            self.mensaje.error(error.mensaje)
            return

        self._nuevo()
        self._cargar_tabla()
        self.mensaje.exito(texto)

    def _eliminar(self):
        if self.cliente_id_seleccionado is None:
            self.mensaje.advertencia("Seleccioná un cliente del listado para eliminarlo.")
            return
        if not messagebox.askyesno("Confirmar", "¿Eliminar el cliente seleccionado?"):
            return
        try:
            respuesta = cliente_service.eliminar(self.cliente_id_seleccionado)
        except ApiError as error:
            self.mensaje.error(error.mensaje)
            return

        self._nuevo()
        self._cargar_tabla()
        self.mensaje.exito(respuesta["mensaje"])
