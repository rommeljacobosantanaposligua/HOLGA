"""
Entidad de dominio que representa un aula.

PRINCIPIO SRP (Single Responsibility Principle):
    La clase Aula tiene una única responsabilidad: modelar los datos y el
    comportamiento de un aula (nombre y capacidad). No gestiona persistencia
    ni validación de negocio.

PRINCIPIO LSP (Liskov Substitution Principle):
    Aula es substitutable por IEntidadAcademica en cualquier contexto que
    espere la interfaz.
"""
from modelos.entidad_base import IEntidadAcademica


class Aula(IEntidadAcademica):
    """Modelo de un aula con nombre y capacidad."""

    def __init__(self, nombre: str, capacidad: int):
        self.__nombre = nombre
        self.__capacidad = capacidad

    @property
    def nombre(self) -> str:
        return self.__nombre

    @property
    def capacidad(self) -> int:
        return self.__capacidad

    @capacidad.setter
    def capacidad(self, valor: int):
        if valor <= 0:
            raise ValueError("La capacidad debe ser mayor a 0.")
        self.__capacidad = valor

    def mostrar_info(self) -> str:
        return f"Aula: {self.__nombre} (Capacidad: {self.__capacidad})"

    def to_dict(self) -> dict:
        return {"tipo": "Aula", "nombre": self.__nombre, "capacidad": self.__capacidad}

    def __eq__(self, otro) -> bool:
        if not isinstance(otro, Aula):
            return NotImplemented
        return self.__nombre == otro.nombre and self.__capacidad == otro.capacidad

    def __hash__(self) -> int:
        return hash(self.__nombre)
