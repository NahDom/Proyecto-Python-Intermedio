"""
frontend/views/nuevo_pedido_view.py
-----------------------------------
Pantalla principal del TPI: registrar un pedido mayorista.

PAUTA DESAFÍO (sin desplegables con listas completas):
  A) Cliente: búsqueda UNÍVOCA por CUIT  -> GET /clientes/search?cuit=...
     Si existe se "fija" y se muestra Razón social, ID y Estado con ✓ verde.
     Si no existe se advierte en pantalla sin romper la app.
  B) Producto: búsqueda PARCIAL por nombre -> GET /productos/search?nombre=...
     1 resultado  -> se selecciona directo.
     Varios       -> se muestra un listado SOLO con las coincidencias para elegir.
     Antes de habilitar la cantidad se muestran ID, marca, precio y stock REAL
     (se vuelve a consultar GET /productos/{id} al seleccionar).

Criterio de validación: el frontend AVISA (mínimo mayorista, stock), pero
quien DECIDE es el backend. Así se pueden demostrar desde la GUI las reglas
de negocio y el rollback.
"""

import tkinter as tk
from tkinter import ttk

from frontend.components.cards import (
    Card, Encabezado, FichaDatos, MensajeLabel, TablaDatos, formatear_pesos,
)
from frontend.components.forms import BarraBusqueda, crear_boton
from frontend.config import COLORES, FUENTES, MINIMO_MAYORISTA
from frontend.services import cliente_service, pedido_service, producto_service
from frontend.services.api_client import ApiError

FORMATO_PRECIOS = {"precio": formatear_pesos, "precio_unitario": formatear_pesos,
                   "subtotal": formatear_pesos}


class NuevoPedidoView(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=COLORES["fondo"])

        # Estado de la pantalla
        self.cliente: dict | None = None     # cliente "fijado" (Pauta A)
        self.producto: dict | None = None    # producto elegido (Pauta B)
        self.items: list[dict] = []          # líneas del pedido en armado

        Encabezado(self, "Nuevo pedido mayorista",
                   "1) Fijá el cliente por CUIT · 2) Buscá productos por nombre · "
                   "3) Confirmá el pedido").pack(fill="x", padx=20, pady=(16, 10))

        cuerpo = tk.Frame(self, bg=COLORES["fondo"])
        cuerpo.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        cuerpo.columnconfigure(0, weight=1, uniform="col")
        cuerpo.columnconfigure(1, weight=1, uniform="col")
        cuerpo.rowconfigure(0, weight=1)

        izquierda = tk.Frame(cuerpo, bg=COLORES["fondo"])
        izquierda.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        derecha = tk.Frame(cuerpo, bg=COLORES["fondo"])
        derecha.grid(row=0, column=1, sticky="nsew")

        self._armar_seccion_cliente(izquierda)
        self._armar_seccion_producto(izquierda)
        self._armar_seccion_detalle(derecha)

    # ================================================================== #
    #  Construcción de la interfaz
    # ================================================================== #
    def _armar_seccion_cliente(self, master):
        card = Card(master, "1 · Cliente (búsqueda unívoca por CUIT)")
        card.pack(fill="x", pady=(0, 10))

        self.barra_cliente = BarraBusqueda(card.cuerpo, "CUIT:", self._buscar_cliente, ancho=20)
        self.barra_cliente.pack(fill="x", pady=(0, 2))
        tk.Label(card.cuerpo, text="11 dígitos, sin guiones. Ej: 30712345678",
                 font=FUENTES["chica"], bg=COLORES["panel"],
                 fg=COLORES["texto_suave"]).pack(anchor="w")

        self.ficha_cliente = FichaDatos(card.cuerpo, [
            ("razon_social", "Razón social"),
            ("id", "ID"),
            ("estado", "Estado"),
        ])
        self.ficha_cliente.pack(fill="x", pady=(4, 0))

    def _armar_seccion_producto(self, master):
        card = Card(master, "2 · Producto (búsqueda parcial por nombre)")
        card.pack(fill="both", expand=True)

        self.barra_producto = BarraBusqueda(card.cuerpo, "Nombre:", self._buscar_productos)
        self.barra_producto.pack(fill="x")

        # Listado de coincidencias (solo visible cuando hay VARIOS resultados)
        self.frame_resultados = tk.Frame(card.cuerpo, bg=COLORES["panel"])
        self.lbl_resultados = tk.Label(self.frame_resultados, text="", font=FUENTES["chica"],
                                       bg=COLORES["panel"], fg=COLORES["info"], anchor="w")
        self.lbl_resultados.pack(fill="x", pady=(6, 2))
        self.tabla_resultados = TablaDatos(
            self.frame_resultados,
            columnas=[("id", "ID", 40, "center"), ("nombre", "Producto", 250),
                      ("marca", "Marca", 90), ("precio", "Precio", 95, "e"),
                      ("stock", "Stock", 55, "center")],
            alto=3,
            al_doble_click=self._elegir_de_resultados,
        )
        self.tabla_resultados.pack(fill="x")
        crear_boton(self.frame_resultados, "Seleccionar", self._elegir_de_resultados,
                    "secundario").pack(anchor="e", pady=(4, 0))

        # Ficha del producto elegido
        self.ficha_producto = FichaDatos(card.cuerpo, [
            ("id", "ID"),
            ("nombre", "Producto"),
            ("marca", "Marca"),
            ("precio", "Precio mayorista"),
            ("stock", "Stock disponible"),
        ])
        self.ficha_producto.pack(fill="x", pady=(6, 0))

        # Cantidad + Agregar (deshabilitados hasta elegir un producto)
        fila = tk.Frame(card.cuerpo, bg=COLORES["panel"])
        fila.pack(fill="x", pady=(8, 0))
        tk.Label(fila, text="Cantidad (bultos):", font=FUENTES["normal"],
                 bg=COLORES["panel"]).pack(side="left")
        self.entry_cantidad = ttk.Entry(fila, width=8, font=FUENTES["normal"])
        self.entry_cantidad.pack(side="left", padx=8)
        self.entry_cantidad.bind("<Return>", lambda _e: self._agregar_item())
        self.btn_agregar = crear_boton(fila, "Agregar al pedido", self._agregar_item)
        self.btn_agregar.pack(side="left")
        tk.Label(card.cuerpo, text=f"Mínimo mayorista: {MINIMO_MAYORISTA} bultos por producto.",
                 font=FUENTES["chica"], bg=COLORES["panel"],
                 fg=COLORES["texto_suave"]).pack(anchor="w", pady=(4, 0))

        self._habilitar_cantidad(False)

    def _armar_seccion_detalle(self, master):
        card = Card(master, "3 · Detalle del pedido")
        card.pack(fill="both", expand=True)

        self.tabla_detalle = TablaDatos(
            card.cuerpo,
            columnas=[("producto_id", "ID", 40, "center"), ("nombre", "Producto", 220),
                      ("cantidad", "Cant.", 50, "center"),
                      ("precio_unitario", "P. unitario", 95, "e"),
                      ("subtotal", "Subtotal", 100, "e")],
            alto=12,
        )
        self.tabla_detalle.pack(fill="both", expand=True)

        botones = tk.Frame(card.cuerpo, bg=COLORES["panel"])
        botones.pack(fill="x", pady=8)
        crear_boton(botones, "Quitar ítem", self._quitar_item, "secundario").pack(side="left")
        crear_boton(botones, "Vaciar", self._vaciar, "secundario").pack(side="left", padx=6)

        self.lbl_total = tk.Label(card.cuerpo, text="Total: $0,00", font=FUENTES["titulo"],
                                  bg=COLORES["panel"], fg=COLORES["texto"], anchor="e")
        self.lbl_total.pack(fill="x")

        crear_boton(card.cuerpo, "Confirmar pedido", self._confirmar_pedido
                    ).pack(fill="x", pady=(8, 6), ipady=4)

        self.mensaje_pedido = MensajeLabel(card.cuerpo, wraplength=480)
        self.mensaje_pedido.pack(fill="x")

    # ================================================================== #
    #  refresh(): se llama cada vez que se entra a esta solapa
    # ================================================================== #
    def refresh(self):
        """Mantiene el pedido en armado pero vuelve a consultar al servidor
        el cliente fijado y el producto elegido (por si cambiaron en otra solapa)."""
        if self.cliente is not None:
            self._buscar_cliente(self.cliente["cuit"])
        if self.producto is not None:
            self._seleccionar_producto(self.producto)

    # ================================================================== #
    #  PAUTA DESAFÍO A — Cliente por CUIT
    # ================================================================== #
    def _buscar_cliente(self, cuit: str):
        self.cliente = None
        self.ficha_cliente.limpiar()

        if not cuit:
            self.ficha_cliente.estado.advertencia("Ingresá un CUIT para buscar.")
            return

        try:
            cliente = cliente_service.buscar_por_cuit(cuit)
        except ApiError as error:
            if error.status_code == 404:
                self.ficha_cliente.estado.advertencia(f"{error.mensaje} Verificá el número.")
            else:
                self.ficha_cliente.estado.error(error.mensaje)
            return

        # Cliente encontrado -> queda "fijado" para el pedido
        self.cliente = cliente
        self.ficha_cliente.mostrar(cliente, {"estado": str.upper})
        if cliente["estado"] == "activo":
            self.ficha_cliente.estado.exito("Cliente encontrado y fijado para este pedido.")
            self.ficha_cliente.colorear_valor("estado", COLORES["exito"])
        else:
            self.ficha_cliente.estado.advertencia(
                "Cliente fijado, pero su cuenta está INACTIVA: "
                "el servidor rechazará el pedido (regla 1).")
            self.ficha_cliente.colorear_valor("estado", COLORES["error"])

    # ================================================================== #
    #  PAUTA DESAFÍO B — Producto por nombre parcial
    # ================================================================== #
    def _buscar_productos(self, texto: str):
        self._ocultar_resultados()
        self._deseleccionar_producto()

        if not texto:
            self.ficha_producto.estado.advertencia("Escribí parte del nombre para buscar.")
            return

        try:
            resultados = producto_service.buscar_por_nombre(texto)
        except ApiError as error:
            self.ficha_producto.estado.error(error.mensaje)
            return

        if len(resultados) == 0:
            self.ficha_producto.estado.advertencia(
                f"No se encontraron productos que contengan '{texto}'.")
        elif len(resultados) == 1:
            self._seleccionar_producto(resultados[0])        # selección directa
        else:
            self._mostrar_resultados(resultados)             # listado para elegir

    def _mostrar_resultados(self, resultados: list[dict]):
        self.lbl_resultados.config(
            text=f"Se encontraron {len(resultados)} productos. "
                 f"Elegí uno (doble clic o 'Seleccionar'):")
        self.tabla_resultados.cargar(resultados, FORMATO_PRECIOS)
        self.frame_resultados.pack(fill="x", before=self.ficha_producto)

    def _ocultar_resultados(self):
        self.tabla_resultados.limpiar()
        self.frame_resultados.pack_forget()

    def _elegir_de_resultados(self, fila: dict | None = None):
        fila = fila or self.tabla_resultados.seleccionado()
        if fila is None:
            self.ficha_producto.estado.advertencia("Elegí un producto del listado.")
            return
        self._ocultar_resultados()
        self._seleccionar_producto(fila)

    def _seleccionar_producto(self, producto: dict):
        """Vuelve a pedir el producto por ID para mostrar el stock REAL de este momento."""
        try:
            producto = producto_service.obtener(producto["id"])
        except ApiError as error:
            self._deseleccionar_producto()
            self.ficha_producto.estado.error(error.mensaje)
            return

        self.producto = producto
        self.ficha_producto.mostrar(producto, FORMATO_PRECIOS)

        stock = producto["stock"]
        if stock == 0:
            self.ficha_producto.estado.advertencia("Producto SIN STOCK en depósito.")
            self.ficha_producto.colorear_valor("stock", COLORES["error"])
        elif stock < MINIMO_MAYORISTA:
            self.ficha_producto.estado.advertencia(
                f"Stock ({stock}) por debajo del mínimo mayorista de {MINIMO_MAYORISTA}.")
            self.ficha_producto.colorear_valor("stock", COLORES["advertencia"])
        else:
            self.ficha_producto.estado.exito("Producto seleccionado. Ingresá la cantidad.")
            self.ficha_producto.colorear_valor("stock", COLORES["exito"])

        # Recién ahora se permite cargar la cantidad
        self._habilitar_cantidad(True)
        self.entry_cantidad.focus_set()

    def _deseleccionar_producto(self):
        self.producto = None
        self.ficha_producto.limpiar()
        self._habilitar_cantidad(False)

    def _habilitar_cantidad(self, habilitar: bool):
        self.entry_cantidad.config(state="normal")
        self.entry_cantidad.delete(0, tk.END)
        self.entry_cantidad.config(state="normal" if habilitar else "disabled")
        self.btn_agregar.config(state="normal" if habilitar else "disabled")

    # ================================================================== #
    #  Detalle del pedido (carrito)
    # ================================================================== #
    def _agregar_item(self):
        if self.producto is None:
            self.mensaje_pedido.advertencia("Primero buscá y seleccioná un producto.")
            return

        try:
            cantidad = int(self.entry_cantidad.get().strip())
        except ValueError:
            self.mensaje_pedido.error("La cantidad debe ser un número entero.")
            return
        if cantidad <= 0:
            self.mensaje_pedido.error("La cantidad debe ser mayor a 0.")
            return

        # Regla 4 (aviso en el frontend; el backend también la controla)
        if any(item["producto_id"] == self.producto["id"] for item in self.items):
            self.mensaje_pedido.advertencia(
                "Ese producto ya está en el pedido (regla 4). "
                "Quitalo y volvé a agregarlo con la cantidad correcta.")
            return

        precio = self.producto["precio"]
        self.items.append({
            "producto_id": self.producto["id"],
            "nombre": self.producto["nombre"],
            "marca": self.producto["marca"],
            "cantidad": cantidad,
            "precio_unitario": precio,
            "subtotal": cantidad * precio,
        })
        self._refrescar_detalle()

        # Avisos (no bloquean: el servidor es quien valida)
        nombre = self.producto["nombre"]
        if cantidad < MINIMO_MAYORISTA:
            self.mensaje_pedido.advertencia(
                f"Agregado '{nombre}' x {cantidad}, pero el mínimo mayorista es "
                f"{MINIMO_MAYORISTA}: el servidor rechazará el pedido (regla 3).")
        elif cantidad > self.producto["stock"]:
            self.mensaje_pedido.advertencia(
                f"Agregado '{nombre}' x {cantidad}, pero hay {self.producto['stock']} en stock: "
                f"el servidor rechazará el pedido (regla 2).")
        else:
            self.mensaje_pedido.info(f"Agregado: '{nombre}' x {cantidad}.")

        # Listo para buscar el siguiente producto
        self._deseleccionar_producto()
        self.barra_producto.limpiar()
        self.barra_producto.foco()

    def _quitar_item(self):
        fila = self.tabla_detalle.seleccionado()
        if fila is None:
            self.mensaje_pedido.advertencia("Seleccioná una línea del detalle para quitarla.")
            return
        self.items = [i for i in self.items if i["producto_id"] != fila["producto_id"]]
        self._refrescar_detalle()
        self.mensaje_pedido.info(f"Se quitó '{fila['nombre']}'.")

    def _vaciar(self):
        self.items = []
        self._refrescar_detalle()
        self.mensaje_pedido.limpiar()

    def _refrescar_detalle(self):
        self.tabla_detalle.cargar(self.items, FORMATO_PRECIOS)
        total = sum(item["subtotal"] for item in self.items)
        self.lbl_total.config(text=f"Total: {formatear_pesos(total)}")

    # ================================================================== #
    #  Confirmación -> POST /pedidos (transacción atómica en el backend)
    # ================================================================== #
    def _confirmar_pedido(self):
        if self.cliente is None:
            self.mensaje_pedido.advertencia("Primero buscá y fijá un cliente por CUIT.")
            return
        if not self.items:
            self.mensaje_pedido.advertencia("Agregá al menos un producto al pedido.")
            return

        items = [{"producto_id": i["producto_id"], "cantidad": i["cantidad"]}
                 for i in self.items]
        try:
            pedido = pedido_service.crear(self.cliente["id"], items)
        except ApiError as error:
            # 400/404: el backend hizo rollback, no se guardó nada.
            # Dejamos el detalle armado para que el usuario lo corrija.
            self.mensaje_pedido.error(f"Pedido rechazado: {error.mensaje}")
            return

        self._reiniciar()
        self.mensaje_pedido.exito(
            f"Pedido #{pedido['id']} registrado para {pedido['razon_social']}. "
            f"Total: {formatear_pesos(pedido['total'])}.")

    def _reiniciar(self):
        """Deja la pantalla lista para un pedido nuevo."""
        self.cliente = None
        self.barra_cliente.limpiar()
        self.ficha_cliente.limpiar()
        self._ocultar_resultados()
        self._deseleccionar_producto()
        self.barra_producto.limpiar()
        self.items = []
        self._refrescar_detalle()
        self.mensaje_pedido.limpiar()
        self.barra_cliente.foco()
