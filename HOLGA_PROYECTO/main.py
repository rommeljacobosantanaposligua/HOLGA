"""
Punto de entrada de la aplicación HOLGA.

PATRÓN MVC: composición de las capas (modelo, vista, controlador).
PRINCIPIO DIP (Dependency Inversion): se inyectan las dependencias concretas
    (repositorio y validadores) al gestor, sin acoplar al main a implementaciones.
PATRÓN COMPOSICIÓN / FÁBRICA: se ensamblan aquí las piezas de la aplicación.
PATRÓN SINGLETON (implícito): una única instancia del gestor y del repositorio
    coordinan toda la aplicación.
PATRÓN ESTRATEGIA: los validadores se agrupan en un validador compuesto.
"""
import tkinter as tk

from controladores.repositorio import RepositorioDatosJSON
from validadores.validador_capacidad import ValidadorCapacidad
from validadores.validador_conflicto import ValidadorConflicto
from validadores.validador_compuesto import ValidadorCompuesto
from controladores.gestor_horarios import GestorHorarios
from vistas.interfaz_principal import InterfazHOLGA


def main():
    # Inyección de dependencias (DIP): se instancian las implementaciones
    # y se pasan al gestor por su constructor.
    repositorio = RepositorioDatosJSON("datos_holga.json")
    validadores = [ValidadorCapacidad(), ValidadorConflicto()]
    validador_compuesto = ValidadorCompuesto(validadores)
    gestor = GestorHorarios(repositorio, [validador_compuesto])

    app = InterfazHOLGA(gestor)
    app.mainloop()


if __name__ == "__main__":
    main()
