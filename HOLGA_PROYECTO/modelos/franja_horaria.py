"""
Entidad de dominio que representa una franja horaria.

PRINCIPIO SRP: modela una franja (día, hora inicio, hora fin) y su lógica de solapamiento.
"""
from modelos.entidad_base import IEntidadAcademica


class FranjaHoraria(IEntidadAcademica):
    """Modelo de una franja horaria con detección de solapamiento."""

    def __init__(self, dia: str, hora_inicio: str, hora_fin: str):
        self.__dia = dia.strip()
        self.__hora_inicio = hora_inicio.strip()
        self.__hora_fin = hora_fin.strip()

    @property
    def dia(self) -> str:
        return self.__dia

    @property
    def hora_inicio(self) -> str:
        return self.__hora_inicio

    @property
    def hora_fin(self) -> str:
        return self.__hora_fin

    def se_solapa_con(self, otra) -> bool:
        """Determina si esta franja se solapa en el tiempo con otra."""
        if self.__dia.lower() != otra.dia.lower():
            return False
        return not (self.__hora_fin <= otra.hora_inicio or self.__hora_inicio >= otra.hora_fin)

    def mostrar_info(self) -> str:
        return f"Horario: {self.__dia} de {self.__hora_inicio} a {self.__hora_fin}"

    def to_dict(self) -> dict:
        return {
            "tipo": "Franja",
            "dia": self.__dia,
            "inicio": self.__hora_inicio,
            "fin": self.__hora_fin,
        }

    def __eq__(self, otro) -> bool:
        if not isinstance(otro, FranjaHoraria):
            return NotImplemented
        return (self.__dia == otro.dia and self.__hora_inicio == otro.hora_inicio
                and self.__hora_fin == otro.hora_fin)

    def __hash__(self) -> int:
        return hash((self.__dia, self.__hora_inicio, self.__hora_fin))
