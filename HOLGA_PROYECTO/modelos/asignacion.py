"""
Objeto de dominio que representa una asignación de clase completa.

PRINCIPIO SRP: única responsabilidad, representar una asignación (docente, aula,
materia, paralelo, franja, cantidad) y su detalle legible.
"""
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class Asignacion:
    docente_nombre: str
    aula_nombre: str
    cantidad_estudiantes: int
    materia_nombre: Optional[str]
    paralelo_nombre: Optional[str]
    franja: Optional[dict]
    detalle: str

    def to_dict(self) -> dict:
        return asdict(self)
