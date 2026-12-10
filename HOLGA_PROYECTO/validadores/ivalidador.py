"""
Interfaz de estrategia para validadores de asignación.

PRINCIPIO ISP (Interface Segregation Principle):
    Interfaz pequeña y cohesiva: un solo método validar(). Los clientes no
    dependen de métodos que no usan.

PATRÓN ESTRATEGIA:
    Define una familia de algoritmos de validación (capacidad, conflicto) que
    pueden intercambiarse en tiempo de ejecución.
"""
from abc import ABC, abstractmethod


class IValidador(ABC):
    """Contrato de validación de una asignación de clase."""

    @abstractmethod
    def validar(self, asignaciones, docente, aula, cantidad, franja) -> bool:
        """Valida si la asignación cumple la regla. Devuelve True si es válida."""
        ...
