"""
frontend/components/sidebar.py
------------------------------
Barra lateral FIJA para cambiar de pantalla.
No sabe nada de las vistas: solo avisa qué opción se tocó mediante `al_cambiar(clave)`.
"""

import tkinter as tk

from frontend.config import COLORES, FUENTES


class Sidebar(tk.Frame):
    def __init__(self, master, opciones: list[tuple[str, str]], al_cambiar, ancho: int = 220):
        super().__init__(master, bg=COLORES["sidebar"], width=ancho)
        self.pack_propagate(False)   # mantiene el ancho fijo aunque el contenido sea chico
        self.al_cambiar = al_cambiar
        self._activo: str | None = None
        self._botones: dict[str, tk.Button] = {}

        # --- Marca ---
        tk.Label(self, text="Mayorista", font=("Segoe UI", 16, "bold"),
                 bg=COLORES["sidebar"], fg=COLORES["texto_claro"]).pack(pady=(24, 0))
        tk.Label(self, text="SIN TACC", font=("Segoe UI", 11, "bold"),
                 bg=COLORES["sidebar"], fg=COLORES["sidebar_activo"]).pack(pady=(0, 24))

        # --- Botones de navegación ---
        for clave, texto in opciones:
            boton = tk.Button(
                self, text=f"  {texto}", anchor="w", font=FUENTES["sidebar"],
                bg=COLORES["sidebar"], fg=COLORES["texto_claro"],
                activebackground=COLORES["sidebar_hover"],
                activeforeground=COLORES["texto_claro"],
                relief="flat", bd=0, padx=16, pady=10, cursor="hand2",
                command=lambda c=clave: self.al_cambiar(c),
            )
            boton.pack(fill="x")
            boton.bind("<Enter>", lambda _e, c=clave: self._hover(c, True))
            boton.bind("<Leave>", lambda _e, c=clave: self._hover(c, False))
            self._botones[clave] = boton

        # --- Pie ---
        tk.Label(self, text="TPI Tecno3F · 2026", font=FUENTES["chica"],
                 bg=COLORES["sidebar"], fg=COLORES["borde"]).pack(side="bottom", pady=12)

    def _hover(self, clave: str, encima: bool):
        if clave == self._activo:
            return
        color = COLORES["sidebar_hover"] if encima else COLORES["sidebar"]
        self._botones[clave].config(bg=color)

    def marcar_activo(self, clave: str):
        """Resalta la opción de la pantalla que se está mostrando."""
        self._activo = clave
        for c, boton in self._botones.items():
            boton.config(bg=COLORES["sidebar_activo"] if c == clave else COLORES["sidebar"])
