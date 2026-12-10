"""
DTO (Data Transfer Objects) para transferir datos entre capas sin acoplar
a las entidades de dominio.

PATRÓN DTO:
    Objetos simples que transportan datos. Evitan exponer el dominio a la vista
    y desacoplan capas (principio DIP).
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class DocenteDTO:
    nombre: str
    disponibilidad_horas: int


@dataclass
class AulaDTO:
    nombre: str
    capacidad: int


@dataclass
class MateriaDTO:
    nombre: str
    carga_horaria: int
    nivel: int = 1


@dataclass
class ParaleloDTO:
    nombre: str


@dataclass
class FranjaDTO:
    dia: str
    hora_inicio: str
    hora_fin: str


@dataclass
class AsignacionDTO:
    docente: str
    aula: str
    cantidad_estudiantes: int
    materia: Optional[str]
    paralelo: Optional[str]
    franja: Optional[str]
    detalle: str
