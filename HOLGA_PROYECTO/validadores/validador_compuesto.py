"""
Validador compuesto que agrupa varios validadores.

PATRÓN COMPUESTO (Composite):
    Trata a un conjunto de validadores como un único validador, permitiendo
    agregar o quitar reglas sin modificar el cliente.
PRINCIPIO OCP: abierto para extensión (nuevos validadores), cerrado para modificación.
"""
from validadores.ivalidador import IValidador


class ValidadorCompuesto(IValidador):
    """Ejecuta una lista de validadores y falla si alguno rechaza."""

    def __init__(self, validadores=None):
        self._validadores = list(validadores or [])

    def agregar(self, validador: IValidador):
        self._validadores.append(validador)

    def validar(self, asignaciones, docente, aula, cantidad, franja) -> bool:
        for validador in self._validadores:
            if not validador.validar(asignaciones, docente, aula, cantidad, franja):
                return False
        return True
