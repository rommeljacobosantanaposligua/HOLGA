"""
Entidad de dominio que representa un paralelo (grupo de estudiantes).

PRINCIPIO SRP: gestiona la relación paralelo-materias y el total de horas.
"""
from modelos.entidad_base import IEntidadAcademica


class Paralelo(IEntidadAcademica):
    """Modelo de un paralelo con sus materias asignadas."""

    def __init__(self, nombre: str):
        self.__nombre = nombre
        self.__materias_asignadas = []

    @property
    def nombre(self) -> str:
        return self.__nombre

    @property
    def materias(self) -> list:
        return list(self.__materias_asignadas)

    def agregar_materia(self, materia) -> bool:
        if materia not in self.__materias_asignadas:
            self.__materias_asignadas.append(materia)
            return True
        return False

    def obtener_total_horas(self) -> int:
        return sum(materia.carga_horaria for materia in self.__materias_asignadas)

    def mostrar_info(self) -> str:
        return (f"Paralelo: {self.__nombre} | Materias: {len(self.__materias_asignadas)} | "
                f"Horas: {self.obtener_total_horas()}h")

    def to_dict(self) -> dict:
        return {"tipo": "Paralelo", "nombre": self.__nombre}

    def __eq__(self, otro) -> bool:
        if not isinstance(otro, Paralelo):
            return NotImplemented
        return self.__nombre == otro.nombre

    def __hash__(self) -> int:
        return hash(self.__nombre)
