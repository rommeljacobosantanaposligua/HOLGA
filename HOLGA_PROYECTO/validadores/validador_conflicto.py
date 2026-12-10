"""
Validador de conflictos de horario (docente y aula).

PRINCIPIO SRP: solo valida cruces de horario para docente y aula.
PATRÓN ESTRATEGIA: algoritmo de validación de conflictos.
"""
from validadores.ivalidador import IValidador


class ValidadorConflicto(IValidador):
    """Valida que no exista solapamiento de horario para el docente o el aula."""

    def validar(self, asignaciones, docente, aula, cantidad, franja) -> bool:
        if not franja:
            return True
        for asig in asignaciones:
            if asig.franja is None:
                continue
            # asig.franja es un dict serializado ({dia, inicio, fin}); comparamos
            # contra la franja real (FranjaHoraria) sin reconstruir objetos.
            if asig.franja.get("dia", "").lower() != franja.dia.lower():
                continue
            solapamiento = not (franja.hora_fin <= asig.franja.get("inicio")
                                or franja.hora_inicio >= asig.franja.get("fin"))
            if not solapamiento:
                continue
            if asig.docente_nombre == docente.nombre:
                return False
            if asig.aula_nombre == aula.nombre:
                return False
        return True
