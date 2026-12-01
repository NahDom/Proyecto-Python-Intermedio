"""
CONTROLLERS: lógica y reglas de negocio.

Abren la conexión, llaman a los models, deciden commit/rollback y lanzan
excepciones propias (ver exceptions.py) que main.py traduce a códigos HTTP.
Así los controllers no dependen de FastAPI.
"""
