"""
Validador de capacidad del aula.

PRINCIPIO SRP: solo valida que la capacidad del aula sea suficiente.
PRINCIPIO OCP (Open/Closed Principle): para agregar una nueva regla de validación
no se modifica esta clase, se crea una nueva clase que implemente IValidador.
PATRÓN ESTRATEGIA: algoritmo de validación intercambiable.
"""
from validadores.ivalidador import IValidador


class ValidadorCapacidad(IValidador):
    """Valida que la cantidad de estudiantes no exceda la capacidad del aula."""

    def validar(self, asignaciones, docente, aula, cantidad, franja) -> bool:
        return aula is not None and aula.capacidad >= cantidad
