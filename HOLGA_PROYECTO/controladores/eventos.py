"""
Sistema de eventos simple para el patrón Observador.

PATRÓN OBSERVADOR:
    Permite que la vista se suscriba a cambios del gestor y se actualice
    automáticamente sin que el gestor conozca la vista (desacoplamiento).
"""
from abc import ABC, abstractmethod
from typing import List, Any


class Observador(ABC):
    @abstractmethod
    def actualizar(self, evento: str, datos: Any = None):
        ...


class Sujeto:
    def __init__(self):
        self._observadores: List[Observador] = []

    def adjuntar(self, observador: Observador):
        if observador not in self._observadores:
            self._observadores.append(observador)

    def desadjuntar(self, observador: Observador):
        if observador in self._observadores:
            self._observadores.remove(observador)

    def notificar(self, evento: str, datos: Any = None):
        for observador in list(self._observadores):
            observador.actualizar(evento, datos)
