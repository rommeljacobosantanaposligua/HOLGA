"""
Entidad de dominio que representa una materia.

PRINCIPIO SRP: modela solo los datos de una materia.
PRINCIPIO OCP (Open/Closed Principle): la validación de carga horaria está
encapsulada en el setter; se puede extender sin modificar el resto de la clase.
"""
from modelos.entidad_base import IEntidadAcademica


class Materia(IEntidadAcademica):
    """Modelo de una materia académica."""

    def __init__(self, nombre: str, carga_horaria: int, nivel: int = 1):
        self.__nombre = nombre
        self.carga_horaria = carga_horaria  # usa el setter con validación
        self.__nivel = nivel

    @property
    def nombre(self) -> str:
        return self.__nombre

    @property
    def carga_horaria(self) -> int:
        return self.__carga_horaria

    @carga_horaria.setter
    def carga_horaria(self, horas: int):
        if horas <= 0:
            raise ValueError("La carga horaria debe ser mayor a 0.")
        self.__carga_horaria = horas

    @property
    def nivel(self) -> int:
        return self.__nivel

    def mostrar_info(self) -> str:
        return f"Materia: {self.__nombre} | Nivel: {self.__nivel} | Carga: {self.__carga_horaria}h"

    def to_dict(self) -> dict:
        return {
            "tipo": "Materia",
            "nombre": self.__nombre,
            "carga": self.__carga_horaria,
            "nivel": self.__nivel,
        }

    def __eq__(self, otro) -> bool:
        if not isinstance(otro, Materia):
            return NotImplemented
        return self.__nombre == otro.nombre

    def __hash__(self) -> int:
        return hash(self.__nombre)
