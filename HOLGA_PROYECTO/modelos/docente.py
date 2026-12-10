"""
Entidad de dominio que representa un docente.

PRINCIPIO SRP: solo gestiona los datos del docente (nombre y disponibilidad).
PRINCIPIO LSP: substitutable por IEntidadAcademica.
"""
from modelos.entidad_base import IEntidadAcademica


class Docente(IEntidadAcademica):
    _total_docentes = 0

    def __init__(self, nombre: str, disponibilidad_horas: int):
        self.__nombre = nombre
        self.__disponibilidad_horas = disponibilidad_horas
        Docente._total_docentes += 1

    @property
    def nombre(self) -> str:
        return self.__nombre

    @nombre.setter
    def nombre(self, nuevo_nombre: str):
        if not nuevo_nombre or not nuevo_nombre.strip():
            raise ValueError("El nombre del docente no puede estar vacío.")
        self.__nombre = nuevo_nombre.strip()

    @property
    def disponibilidad_horas(self) -> int:
        return self.__disponibilidad_horas

    @disponibilidad_horas.setter
    def disponibilidad_horas(self, horas: int):
        if horas < 0:
            raise ValueError("La disponibilidad no puede ser negativa.")
        self.__disponibilidad_horas = horas

    @classmethod
    def obtener_total_docentes(cls) -> int:
        return cls._total_docentes

    def mostrar_info(self) -> str:
        return f"Docente: {self.__nombre} | Disponibilidad: {self.__disponibilidad_horas}h"

    def to_dict(self) -> dict:
        return {"tipo": "Docente", "nombre": self.__nombre, "horas": self.__disponibilidad_horas}

    def __eq__(self, otro) -> bool:
        if not isinstance(otro, Docente):
            return NotImplemented
        return self.__nombre == otro.nombre

    def __hash__(self) -> int:
        return hash(self.__nombre)
