"""
frontend/components/cards.py
----------------------------
Componentes de PRESENTACIÓN de datos:
  - formatear_pesos(): $18.500,00
  - Encabezado:   título + subtítulo de cada vista
  - Card:         panel blanco con borde y título
  - MensajeLabel: texto de estado con colores (✓ verde, ✗ rojo, ⚠ naranja)
  - FichaDatos:   pares "Etiqueta: valor" (cliente fijado, producto elegido)
  - TablaDatos:   Treeview + scrollbar para listados
"""

import tkinter as tk
from tkinter import ttk

from frontend.config import COLORES, FUENTES


def formatear_pesos(valor) -> str:
    """18500 -> '$18.500,00' (formato argentino)."""
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        return "—"
    texto = f"{numero:,.2f}"  # '18,500.00' (formato inglés)
    return "$" + texto.replace(",", "X").replace(".", ",").replace("X", ".")


class Encabezado(tk.Frame):
    def __init__(self, master, titulo: str, subtitulo: str = ""):
        super().__init__(master, bg=COLORES["fondo"])
        tk.Label(self, text=titulo, font=FUENTES["titulo"], bg=COLORES["fondo"],
                 fg=COLORES["texto"], anchor="w").pack(fill="x")
        if subtitulo:
            tk.Label(self, text=subtitulo, font=FUENTES["normal"], bg=COLORES["fondo"],
                     fg=COLORES["texto_suave"], anchor="w").pack(fill="x")


class Card(tk.Frame):
    """Panel con borde. Los widgets internos se agregan en `self.cuerpo`."""

    def __init__(self, master, titulo: str = ""):
        super().__init__(master, bg=COLORES["panel"],
                         highlightbackground=COLORES["borde"], highlightthickness=1)
        if titulo:
            tk.Label(self, text=titulo, font=FUENTES["subtitulo"], bg=COLORES["panel"],
                     fg=COLORES["texto"], anchor="w").pack(fill="x", padx=12, pady=(10, 4))
        self.cuerpo = tk.Frame(self, bg=COLORES["panel"])
        self.cuerpo.pack(fill="both", expand=True, padx=12, pady=(0, 10))


class MensajeLabel(tk.Label):
    """Etiqueta para dar feedback visual sin ventanas emergentes."""

    def __init__(self, master, wraplength: int = 520):
        super().__init__(master, text="", font=FUENTES["negrita"], bg=master["bg"],
                         anchor="w", justify="left", wraplength=wraplength)

    def exito(self, texto: str):
        self.config(text=f"✓ {texto}", fg=COLORES["exito"])

    def error(self, texto: str):
        self.config(text=f"✗ {texto}", fg=COLORES["error"])

    def advertencia(self, texto: str):
        self.config(text=f"⚠ {texto}", fg=COLORES["advertencia"])

    def info(self, texto: str):
        self.config(text=texto, fg=COLORES["info"])

    def limpiar(self):
        self.config(text="")


class FichaDatos(tk.Frame):
    """Muestra un registro como lista de 'Etiqueta: valor'.

    campos = [("razon_social", "Razón social"), ("id", "ID"), ...]
    """

    def __init__(self, master, campos: list[tuple[str, str]], wraplength: int = 380):
        super().__init__(master, bg=master["bg"])
        self.estado = MensajeLabel(self, wraplength=wraplength + 120)
        self.estado.pack(fill="x", pady=(2, 4))

        grilla = tk.Frame(self, bg=self["bg"])
        grilla.pack(fill="x")
        self._valores: dict[str, tk.Label] = {}
        for fila, (clave, etiqueta) in enumerate(campos):
            tk.Label(grilla, text=f"{etiqueta}:", font=FUENTES["negrita"], bg=self["bg"],
                     fg=COLORES["texto_suave"]).grid(row=fila, column=0, sticky="w", pady=1)
            valor = tk.Label(grilla, text="—", font=FUENTES["normal"], bg=self["bg"],
                             fg=COLORES["texto"], anchor="w", justify="left",
                             wraplength=wraplength)
            valor.grid(row=fila, column=1, sticky="w", padx=(8, 0), pady=1)
            self._valores[clave] = valor

    def mostrar(self, datos: dict, formateadores: dict | None = None):
        formateadores = formateadores or {}
        for clave, etiqueta in self._valores.items():
            valor = datos.get(clave, "—")
            if clave in formateadores:
                valor = formateadores[clave](valor)
            etiqueta.config(text=str(valor), fg=COLORES["texto"])

    def colorear_valor(self, clave: str, color: str):
        self._valores[clave].config(fg=color)

    def limpiar(self):
        for etiqueta in self._valores.values():
            etiqueta.config(text="—", fg=COLORES["texto"])
        self.estado.limpiar()


class TablaDatos(tk.Frame):
    """Tabla (ttk.Treeview) con scrollbar.

    columnas = [(clave, título, ancho, alineación), ...]  alineación: "w", "e" o "center"
    Guarda el diccionario original de cada fila para devolverlo al seleccionar.
    """

    def __init__(self, master, columnas: list[tuple], alto: int = 10,
                 al_seleccionar=None, al_doble_click=None):
        super().__init__(master, bg=master["bg"])
        self._columnas = columnas
        self._filas: dict[str, dict] = {}

        claves = [col[0] for col in columnas]
        self.tree = ttk.Treeview(self, columns=claves, show="headings",
                                 height=alto, selectmode="browse")
        for clave, titulo, ancho, *resto in columnas:
            alineacion = resto[0] if resto else "w"
            self.tree.heading(clave, text=titulo, anchor=alineacion)
            self.tree.column(clave, width=ancho, minwidth=40, anchor=alineacion, stretch=True)

        barra = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=barra.set)
        self.tree.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")

        if al_seleccionar:
            self.tree.bind("<<TreeviewSelect>>", lambda _e: al_seleccionar(self.seleccionado()))
        if al_doble_click:
            self.tree.bind("<Double-1>", lambda _e: al_doble_click(self.seleccionado()))

    def cargar(self, filas: list[dict], formateadores: dict | None = None):
        formateadores = formateadores or {}
        self.limpiar()
        for indice, fila in enumerate(filas):
            valores = []
            for clave, *_ in self._columnas:
                valor = fila.get(clave, "")
                if valor is None:
                    valor = ""
                if clave in formateadores:
                    valor = formateadores[clave](valor)
                valores.append(valor)
            iid = str(indice)
            self.tree.insert("", "end", iid=iid, values=valores)
            self._filas[iid] = fila

    def limpiar(self):
        hijos = self.tree.get_children()
        if hijos:
            self.tree.delete(*hijos)
        self._filas.clear()

    def seleccionado(self) -> dict | None:
        seleccion = self.tree.selection()
        return self._filas.get(seleccion[0]) if seleccion else None

    def quitar_seleccion(self):
        seleccion = self.tree.selection()
        if seleccion:
            self.tree.selection_remove(*seleccion)
