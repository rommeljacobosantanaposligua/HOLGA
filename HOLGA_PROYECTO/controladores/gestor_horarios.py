"""
Servicio de aplicación que coordina la generación de horarios.

PRINCIPIO SRP: coordina el caso de uso de asignar clases, delegando
    validación a validadores y persistencia al repositorio.
PRINCIPIO DIP (Dependency Inversion Principle): depende de abstracciones
    (IRepositorio, IValidador), no de implementaciones concretas. Inyección de
    dependencias por constructor.
PATRÓN OBSERVADOR (vía Sujeto): notifica a la vista cuando cambian los datos,
    sin conocerla (desacoplamiento vista-controlador).
PATRÓN ESTRATEGIA: los validadores se inyectan y pueden cambiarse.
PATRÓN FÁBRICA: crea objetos Asignacion a partir de entidades.
"""
from typing import List, Optional, Any

from controladores.dto import AsignacionDTO, DocenteDTO, AulaDTO, MateriaDTO, ParaleloDTO, FranjaDTO
from controladores.eventos import Sujeto, Observador
from controladores.repositorio import IRepositorio
from modelos.asignacion import Asignacion
from modelos.docente import Docente
from modelos.aula import Aula
from modelos.materia import Materia
from modelos.paralelo import Paralelo
from modelos.franja_horaria import FranjaHoraria
from validadores.ivalidador import IValidador


class GestorHorarios(Sujeto):
    """Controlador de la aplicación. Extiende Sujeto para el patrón Observador."""

    def __init__(self, repositorio: IRepositorio, validadores: List[IValidador]):
        super().__init__()
        self._repositorio: IRepositorio = repositorio
        self._validadores: List[IValidador] = list(validadores)
        self._asignaciones: List[Asignacion] = []
        self._docentes: List[Docente] = []
        self._aulas: List[Aula] = []
        self._materias: List[Materia] = []
        self._paralelos: List[Paralelo] = []
        self._franjas: List[FranjaHoraria] = []

    # --- Registro de entidades (SRP: cada método hace una cosa) ---

    def registrar_docente(self, nombre: str, horas: int):
        docente = Docente(nombre, horas)
        self._docentes.append(docente)
        self.notificar("docente_registrado", docente)
        return True, f"Docente {nombre} registrado."

    def registrar_aula(self, nombre: str, capacidad: int):
        aula = Aula(nombre, capacidad)
        self._aulas.append(aula)
        self.notificar("aula_registrada", aula)
        return True, f"Aula {nombre} registrada."

    def registrar_materia(self, nombre: str, carga: int, nivel: int = 1):
        materia = Materia(nombre, carga, nivel)
        self._materias.append(materia)
        self.notificar("materia_registrada", materia)
        return True, f"Materia {nombre} registrada."

    def registrar_paralelo(self, nombre: str):
        paralelo = Paralelo(nombre)
        self._paralelos.append(paralelo)
        self.notificar("paralelo_registrado", paralelo)
        return True, f"Paralelo {nombre} registrado."

    def registrar_franja(self, dia: str, inicio: str, fin: str):
        franja = FranjaHoraria(dia, inicio, fin)
        self._franjas.append(franja)
        self.notificar("franja_registrada", franja)
        return True, f"Franja {dia} {inicio}-{fin} registrada."

    # --- Consultas (DTO para desacoplar la vista del dominio) ---

    def obtener_docentes(self) -> List[DocenteDTO]:
        return [DocenteDTO(d.nombre, d.disponibilidad_horas) for d in self._docentes]

    def obtener_aulas(self) -> List[AulaDTO]:
        return [AulaDTO(a.nombre, a.capacidad) for a in self._aulas]

    def obtener_materias(self) -> List[MateriaDTO]:
        return [MateriaDTO(m.nombre, m.carga_horaria, m.nivel) for m in self._materias]

    def obtener_paralelos(self) -> List[ParaleloDTO]:
        return [ParaleloDTO(p.nombre) for p in self._paralelos]

    def obtener_franjas(self) -> List[FranjaDTO]:
        return [FranjaDTO(f.dia, f.hora_inicio, f.hora_fin) for f in self._franjas]

    def obtener_asignaciones(self) -> List[AsignacionDTO]:
        return [
            AsignacionDTO(
                a.docente_nombre, a.aula_nombre, a.cantidad_estudiantes,
                a.materia_nombre, a.paralelo_nombre,
                (a.franja["dia"] + " " + a.franja["inicio"] + "-" + a.franja["fin"])
                if a.franja else None,
                a.detalle,
            )
            for a in self._asignaciones
        ]

    # --- Búsqueda de entidades reales (dominio) para asignación ---
    # La vista trabaja con nombres (strings) de los combos; aquí se resuelven a
    # objetos de dominio reales antes de llamar al caso de uso.

    def obtener_docente_por_nombre(self, nombre: str):
        return next((d for d in self._docentes if d.nombre == nombre), None)

    def obtener_aula_por_nombre(self, nombre: str):
        return next((a for a in self._aulas if a.nombre == nombre), None)

    def obtener_materia_por_nombre(self, nombre: str):
        return next((m for m in self._materias if m.nombre == nombre), None)

    def obtener_paralelo_por_nombre(self, nombre: str):
        return next((p for p in self._paralelos if p.nombre == nombre), None)

    def obtener_franja_por_clave(self, dia: str, inicio: str, fin: str):
        return next((f for f in self._franjas if f.dia == dia and f.hora_inicio == inicio and f.hora_fin == fin), None)

    # --- Caso de uso principal ---

    def asignar_clase(self, docente, aula, cantidad: int, materia=None, paralelo=None, franja=None):
        """
        Asigna una clase validando reglas de negocio.
        PATRÓN ESTRATEGIA: itera sobre los validadores inyectados.
        """
        for validador in self._validadores:
            if not validador.validar(self._asignaciones, docente, aula, cantidad, franja):
                return False, "Rechazado: Conflicto de capacidad o cruce de horario."

        if paralelo and materia:
            paralelo.agregar_materia(materia)

        detalle = (f"{docente.nombre} | {materia.nombre if materia else 'General'} | "
                   f"Paralelo: {paralelo.nombre if paralelo else 'N/A'} | "
                   f"{aula.mostrar_info()} | "
                   f"{franja.mostrar_info() if franja else 'Sin franja'}")

        asignacion = Asignacion(
            docente_nombre=docente.nombre,
            aula_nombre=aula.nombre,
            cantidad_estudiantes=cantidad,
            materia_nombre=materia.nombre if materia else None,
            paralelo_nombre=paralelo.nombre if paralelo else None,
            franja=franja.to_dict() if franja else None,
            detalle=detalle,
        )
        self._asignaciones.append(asignacion)
        self.notificar("asignacion_creada", asignacion)
        return True, "Asignación exitosa."

    def guardar(self) -> None:
        entidades = {
            "docentes": [d.to_dict() for d in self._docentes],
            "aulas": [a.to_dict() for a in self._aulas],
            "materias": [m.to_dict() for m in self._materias],
            "paralelos": [p.to_dict() for p in self._paralelos],
            "franjas": [f.to_dict() for f in self._franjas],
        }
        self._repositorio.guardar([a.to_dict() for a in self._asignaciones], entidades)

    # --- Filtrado por sesión (docente / estudiante) y gestión del admin ---

    def obtener_asignaciones_por_docente(self, nombre_docente: str) -> List[AsignacionDTO]:
        clave = (nombre_docente or "").strip().lower()
        return [a for a in self.obtener_asignaciones()
                if (a.docente or "").strip().lower() == clave]

    def obtener_asignaciones_por_paralelo(self, nombre_paralelo: str) -> List[AsignacionDTO]:
        clave = (nombre_paralelo or "").strip().lower()
        return [a for a in self.obtener_asignaciones()
                if (a.paralelo or "").strip().lower() == clave]

    def eliminar_asignacion(self, indice: int) -> bool:
        """Elimina la asignación en la posición indicada (solo administrador)."""
        if not (0 <= indice < len(self._asignaciones)):
            return False
        eliminada = self._asignaciones.pop(indice)
        try:
            self.guardar()
        except OSError:
            self._asignaciones.insert(indice, eliminada)
            return False
        self.notificar("asignacion_eliminada", eliminada)
        return True

    def tiene_datos(self) -> bool:
        return bool(self._docentes or self._aulas or self._materias
                    or self._paralelos or self._franjas or self._asignaciones)

    def cargar_datos_demo(self) -> bool:
        """Siembra datos de demostración solo cuando el sistema está vacío."""
        if self.tiene_datos():
            return False
        self.registrar_docente("Jarold Ormaza", 40)
        self.registrar_docente("Maria Fernanda Lopez", 32)
        self.registrar_aula("105", 30)
        self.registrar_aula("104", 28)
        self.registrar_materia("POO", 4, 1)
        self.registrar_materia("Base de Datos", 4, 2)
        self.registrar_paralelo("A")
        self.registrar_paralelo("B")
        self.registrar_franja("Lunes", "8", "10")
        self.registrar_franja("Martes", "10", "12")

        docente1 = self.obtener_docente_por_nombre("Jarold Ormaza")
        aula1 = self.obtener_aula_por_nombre("105")
        materia1 = self.obtener_materia_por_nombre("POO")
        paralelo1 = self.obtener_paralelo_por_nombre("A")
        franja1 = self.obtener_franja_por_clave("Lunes", "8", "10")
        self.asignar_clase(docente1, aula1, 30, materia1, paralelo1, franja1)

        docente2 = self.obtener_docente_por_nombre("Maria Fernanda Lopez")
        aula2 = self.obtener_aula_por_nombre("104")
        materia2 = self.obtener_materia_por_nombre("Base de Datos")
        paralelo2 = self.obtener_paralelo_por_nombre("B")
        franja2 = self.obtener_franja_por_clave("Martes", "10", "12")
        self.asignar_clase(docente2, aula2, 28, materia2, paralelo2, franja2)

        self.guardar()
        return True

    # --- Carga con hidratación de entidades desde el JSON ---

    def _asegurar_docente(self, nombre, horas=40):
        existente = self.obtener_docente_por_nombre(nombre)
        if existente is not None:
            return existente
        docente = Docente(nombre.strip(), int(horas or 40))
        self._docentes.append(docente)
        return docente

    def _asegurar_aula(self, nombre, capacidad=30):
        existente = self.obtener_aula_por_nombre(nombre)
        if existente is not None:
            return existente
        aula = Aula(nombre.strip(), int(capacidad or 30))
        self._aulas.append(aula)
        return aula

    def _asegurar_materia(self, nombre, carga=4, nivel=1):
        existente = self.obtener_materia_por_nombre(nombre)
        if existente is not None:
            return existente
        materia = Materia(nombre.strip(), int(carga or 4), int(nivel or 1))
        self._materias.append(materia)
        return materia

    def _asegurar_paralelo(self, nombre):
        existente = self.obtener_paralelo_por_nombre(nombre)
        if existente is not None:
            return existente
        paralelo = Paralelo(nombre.strip())
        self._paralelos.append(paralelo)
        return paralelo

    def _asegurar_franja(self, dia, inicio, fin):
        existente = self.obtener_franja_por_clave(str(dia), str(inicio), str(fin))
        if existente is not None:
            return existente
        franja = FranjaHoraria(str(dia).strip(), str(inicio).strip(), str(fin).strip())
        self._franjas.append(franja)
        return franja

    def cargar(self) -> None:
        datos = self._repositorio.cargar()
        if not isinstance(datos, dict):
            datos = {}

        for d in datos.get("docentes", []) or []:
            if isinstance(d, dict) and d.get("nombre"):
                self._asegurar_docente(d["nombre"], d.get("horas", 40))
        for a in datos.get("aulas", []) or []:
            if isinstance(a, dict) and a.get("nombre"):
                self._asegurar_aula(a["nombre"], a.get("capacidad", 30))
        for m in datos.get("materias", []) or []:
            if isinstance(m, dict) and m.get("nombre"):
                self._asegurar_materia(m["nombre"], m.get("carga", 4), m.get("nivel", 1))
        for p in datos.get("paralelos", []) or []:
            nombre = p.get("nombre") if isinstance(p, dict) else p
            if nombre:
                self._asegurar_paralelo(str(nombre))
        for f in datos.get("franjas", []) or []:
            if isinstance(f, dict) and f.get("dia"):
                self._asegurar_franja(f["dia"], f.get("inicio", "8"), f.get("fin", "10"))

        for a in datos.get("asignaciones", []) or []:
            if not isinstance(a, dict) or not a.get("docente") or not a.get("aula"):
                continue
            docente = self._asegurar_docente(a["docente"])
            aula = self._asegurar_aula(a["aula"], a.get("cantidad", 30))
            materia = self._asegurar_materia(a["materia"]) if a.get("materia") else None
            paralelo = self._asegurar_paralelo(a["paralelo"]) if a.get("paralelo") else None
            franja_dict = None
            franja = None
            if isinstance(a.get("franja"), dict) and a["franja"].get("dia"):
                franja = self._asegurar_franja(
                    a["franja"]["dia"], a["franja"].get("inicio", "8"),
                    a["franja"].get("fin", "10"))
                franja_dict = franja.to_dict()
            detalle = a.get("detalle") or (
                f"{docente.nombre} | {materia.nombre if materia else 'General'} | "
                f"Paralelo: {paralelo.nombre if paralelo else 'N/A'} | "
                f"{aula.mostrar_info()} | "
                f"{franja.mostrar_info() if franja else 'Sin franja'}")
            self._asignaciones.append(Asignacion(
                docente_nombre=docente.nombre, aula_nombre=aula.nombre,
                cantidad_estudiantes=int(a.get("cantidad", 0) or 0),
                materia_nombre=materia.nombre if materia else None,
                paralelo_nombre=paralelo.nombre if paralelo else None,
                franja=franja_dict, detalle=detalle))
            if paralelo and materia:
                paralelo.agregar_materia(materia)

        self.notificar("datos_cargados", datos)
