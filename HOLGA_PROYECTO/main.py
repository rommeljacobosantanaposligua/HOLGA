"""
Punto de entrada de la aplicación HOLGA.

Composición (DIP): repositorio JSON + validadores + gestor de horarios +
servicio de autenticación por rol, rutas resueltas junto al proyecto
(independiente de la carpeta desde donde se ejecute).

Si existe ``datos_holga.json`` en la carpeta superior se reutiliza; si el
sistema está vacío se siembran datos demo para poder probar los tres accesos.
"""
import os
import tkinter as tk

from controladores.repositorio import RepositorioDatosJSON
from controladores.autenticacion import ServicioAutenticacion
from validadores.validador_capacidad import ValidadorCapacidad
from validadores.validador_conflicto import ValidadorConflicto
from validadores.validador_compuesto import ValidadorCompuesto
from controladores.gestor_horarios import GestorHorarios
from vistas.interfaz_principal import InterfazHOLGA

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def _ruta_datos() -> str:
    local = os.path.join(BASE_DIR, "datos_holga.json")
    if os.path.exists(local):
        return local
    superior = os.path.join(os.path.dirname(BASE_DIR), "datos_holga.json")
    if os.path.exists(superior):
        return superior
    return local


def main():
    repositorio = RepositorioDatosJSON(_ruta_datos())
    servicio_auth = ServicioAutenticacion(os.path.join(BASE_DIR, "usuarios_holga.json"))
    validadores = [ValidadorCapacidad(), ValidadorConflicto()]
    validador_compuesto = ValidadorCompuesto(validadores)
    gestor = GestorHorarios(repositorio, [validador_compuesto])

    gestor.cargar()
    gestor.cargar_datos_demo()

    app = InterfazHOLGA(gestor, servicio_auth)
    app.mainloop()


if __name__ == "__main__":
    main()
