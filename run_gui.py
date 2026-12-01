"""
run_gui.py
----------
Launcher de la app de escritorio. Solo instancia MainWindow y llama a mainloop().
Antes, el servidor tiene que estar corriendo en otra terminal (python main.py).
"""

from frontend.app import MainWindow

if __name__ == "__main__":
    ventana = MainWindow()
    ventana.mainloop()
