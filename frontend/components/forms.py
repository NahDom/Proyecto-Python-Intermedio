"""
frontend/components/forms.py
----------------------------
Componentes de ENTRADA de datos:
  - crear_boton():      botón con estilo (primario, secundario, peligro)
  - BarraBusqueda:      Entry + botón "Buscar" + tecla Enter  (PAUTA DESAFÍO A y B)
  - FormularioEntidad:  formulario genérico armado a partir de una lista de campos
"""

import tkinter as tk
from tkinter import ttk

from frontend.config import COLORES, FUENTES

_ESTILOS_BOTON = {
    "primario": {"bg": COLORES["primario"], "fg": COLORES["texto_claro"]},
    "secundario": {"bg": COLORES["borde"], "fg": COLORES["texto"]},
    "peligro": {"bg": COLORES["error"], "fg": COLORES["texto_claro"]},
}


def crear_boton(master, texto: str, comando, estilo: str = "primario") -> tk.Button:
    colores = _ESTILOS_BOTON.get(estilo, _ESTILOS_BOTON["primario"])
    return tk.Button(
        master, text=texto, command=comando, font=FUENTES["negrita"],
        bg=colores["bg"], fg=colores["fg"],
        activebackground=colores["bg"], activeforeground=colores["fg"],
        relief="flat", bd=0, padx=14, pady=6, cursor="hand2",
    )


class BarraBusqueda(tk.Frame):
    """Campo de búsqueda + botón. Reemplaza a los desplegables (Pauta Desafío).

    `al_buscar(texto)` se ejecuta al tocar "Buscar" o al presionar Enter.
    """

    def __init__(self, master, etiqueta: str, al_buscar, ancho: int = 30,
                 texto_boton: str = "Buscar"):
        super().__init__(master, bg=master["bg"])
        self.al_buscar = al_buscar

        tk.Label(self, text=etiqueta, font=FUENTES["normal"], bg=self["bg"],
                 fg=COLORES["texto"]).pack(side="left", padx=(0, 8))

        self.entry = ttk.Entry(self, width=ancho, font=FUENTES["normal"])
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Return>", self._disparar)       # Enter = Buscar
        self.entry.bind("<KP_Enter>", self._disparar)     # Enter del teclado numérico

        crear_boton(self, texto_boton, self._disparar).pack(side="left", padx=(8, 0))

    def _disparar(self, _evento=None):
        self.al_buscar(self.entry.get().strip())

    def get(self) -> str:
        return self.entry.get().strip()

    def limpiar(self):
        self.entry.delete(0, tk.END)

    def foco(self):
        self.entry.focus_set()


class FormularioEntidad(tk.Frame):
    """Formulario genérico.

    campos = [
        {"clave": "cuit", "etiqueta": "CUIT"},                       # texto
        {"clave": "estado", "etiqueta": "Estado",
         "tipo": "opciones", "opciones": ["activo", "inactivo"]},    # radiobuttons
    ]
    Para el campo "opciones" usamos Radiobuttons (2 valores fijos), no un
    desplegable de entidades, así respetamos la Pauta Desafío.
    """

    def __init__(self, master, campos: list[dict], ancho: int = 32):
        super().__init__(master, bg=master["bg"])
        self._campos = campos
        self._widgets: dict[str, ttk.Entry] = {}
        self._variables: dict[str, tk.StringVar] = {}

        for fila, campo in enumerate(campos):
            clave = campo["clave"]
            tk.Label(self, text=campo["etiqueta"], font=FUENTES["negrita"], bg=self["bg"],
                     fg=COLORES["texto_suave"]).grid(row=fila, column=0, sticky="w", pady=4)

            if campo.get("tipo") == "opciones":
                variable = tk.StringVar(value=campo["opciones"][0])
                contenedor = tk.Frame(self, bg=self["bg"])
                for opcion in campo["opciones"]:
                    tk.Radiobutton(contenedor, text=opcion.capitalize(), value=opcion,
                                   variable=variable, font=FUENTES["normal"],
                                   bg=self["bg"], activebackground=self["bg"]
                                   ).pack(side="left", padx=(0, 10))
                contenedor.grid(row=fila, column=1, sticky="w", padx=(10, 0))
                self._variables[clave] = variable
            else:
                entry = ttk.Entry(self, width=ancho, font=FUENTES["normal"])
                entry.grid(row=fila, column=1, sticky="ew", padx=(10, 0), pady=4)
                self._widgets[clave] = entry

            if campo.get("ayuda"):
                tk.Label(self, text=campo["ayuda"], font=FUENTES["chica"], bg=self["bg"],
                         fg=COLORES["texto_suave"]).grid(row=fila, column=2, sticky="w", padx=6)

        self.columnconfigure(1, weight=1)

    def get_valores(self) -> dict[str, str]:
        valores = {clave: entry.get().strip() for clave, entry in self._widgets.items()}
        valores.update({clave: var.get() for clave, var in self._variables.items()})
        return valores

    def set_valores(self, datos: dict):
        for clave, entry in self._widgets.items():
            entry.delete(0, tk.END)
            valor = datos.get(clave)
            entry.insert(0, "" if valor is None else str(valor))
        for clave, variable in self._variables.items():
            if datos.get(clave) is not None:
                variable.set(datos[clave])

    def limpiar(self):
        for entry in self._widgets.values():
            entry.delete(0, tk.END)
        for campo in self._campos:
            if campo.get("tipo") == "opciones":
                self._variables[campo["clave"]].set(campo["opciones"][0])

    def foco(self):
        if self._widgets:
            next(iter(self._widgets.values())).focus_set()
