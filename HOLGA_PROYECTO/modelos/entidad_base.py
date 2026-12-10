"""
Interfaz base para entidades académicas.

PRINCIPIO ISP (Interface Segregation Principle):
    Interfaz pequeña y específica. Cada entidad implementa solo lo que necesita:
    mostrar_info() y to_dict(). No obliga a implementar métodos irrelevantes.
"""
from abc import ABC, abstractmethod


class IEntidadAcademica(ABC):
    """Contrato que toda entidad académica debe cumplir."""

    @abstractmethod
    def mostrar_info(self) -> str:
        """Devuelve una representación legible de la entidad."""
        ...

    @abstractmethod
    def to_dict(self) -> dict:
        """Convierte la entidad a diccionario para serialización (JSON)."""
        ...
