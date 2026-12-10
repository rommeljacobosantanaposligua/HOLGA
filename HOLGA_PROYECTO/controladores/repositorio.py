"""
Repositorio de datos con abstracción de persistencia.

PATRÓN REPOSITORIO:
    Abstrae el acceso a datos. El resto de la aplicación no sabe si los datos
    se guardan en JSON, SQL o memoria.
PRINCIPIO DIP (Dependency Inversion Principle):
    GestorHorarios depende de la interfaz IRepositorio, no de una implementación
    concreta. Se inyecta la implementación por el constructor.
PRINCIPIO SRP: el repositorio solo se encarga de leer/escribir datos.
"""
import json
import os
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class IRepositorio(ABC):
    """Interfaz de persistencia (ISP)."""

    @abstractmethod
    def guardar(self, asignaciones: List[Dict[str, Any]], entidades: Optional[Dict[str, Any]] = None):
        ...

    @abstractmethod
    def cargar(self) -> Dict[str, Any]:
        ...


class RepositorioDatosJSON(IRepositorio):
    """Implementación de persistencia en archivo JSON."""

    def __init__(self, archivo: str = "datos_holga.json"):
        self.archivo = archivo

    def guardar(self, asignaciones, entidades=None) -> None:
        datos = {
            "asignaciones": [
                {
                    "docente": a["docente_nombre"],
                    "aula": a["aula_nombre"],
                    "cantidad": a["cantidad_estudiantes"],
                    "materia": a["materia_nombre"],
                    "paralelo": a["paralelo_nombre"],
                    "franja": a["franja"],
                    "detalle": a["detalle"],
                }
                for a in asignaciones
            ]
        }
        # Además de las asignaciones se persisten las entidades base
        # (docentes, aulas, materias, paralelos y franjas) para que la
        # sesión del administrador no pierda lo registrado al reiniciar.
        if entidades:
            datos.update(entidades)
        with open(self.archivo, "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=4, ensure_ascii=False)

    def cargar(self) -> Dict[str, Any]:
        if os.path.exists(self.archivo):
            with open(self.archivo, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"asignaciones": []}
