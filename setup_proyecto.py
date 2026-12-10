"""
setup_proyecto.py
=================
Genera la estructura completa del proyecto HOLGA refactorizado
con arquitectura por capas + patrones de diseño aplicados.

Uso:
    python setup_proyecto.py                # crea ./holga_refactor/
    python setup_proyecto.py mi_carpeta     # crea ./mi_carpeta/

Al final te indica cómo ejecutar los tests y la app.
"""

import os
import sys

FILES = {}

# =============================================================
# DOMINIO
# =============================================================

FILES["dominio/__init__.py"] = r'''
from .value_objects.hora import Hora
from .value_objects.franja_horaria import FranjaHoraria
from .entidades.aula import Aula
from .entidades.docente import Docente
from .entidades.materia import Materia
from .entidades.paralelo import Paralelo
from .entidades.asignacion import Asignacion
from .excepciones import DominioError, HoraInvalidaError, FranjaInvalidaError

__all__ = [
    "Hora", "FranjaHoraria", "Aula", "Docente", "Materia", "Paralelo",
    "Asignacion", "DominioError", "HoraInvalidaError", "FranjaInvalidaError",
]
'''

FILES["dominio/excepciones.py"] = r'''
class DominioError(Exception):
    """Base para errores de reglas de negocio."""


class HoraInvalidaError(DominioError):
    pass


class FranjaInvalidaError(DominioError):
    pass
'''

FILES["dominio/value_objects/__init__.py"] = r'''
# Paquete de Value Objects del dominio.
'''

FILES["dominio/value_objects/hora.py"] = r'''
from dataclasses import dataclass
from ..excepciones import HoraInvalidaError


@dataclass(frozen=True, order=True)
class Hora:
    """Value Object: hora entera en [0, 23]. Comparable y ordenable."""
    valor: int

    def __post_init__(self):
        if not (0 <= self.valor <= 23):
            raise HoraInvalidaError(f"Hora invalida: {self.valor} (debe ser 0-23)")

    def __str__(self):
        return str(self.valor)
'''

FILES["dominio/value_objects/franja_horaria.py"] = r'''
from .hora import Hora
from ..excepciones import FranjaInvalidaError


class FranjaHoraria:
    __slots__ = ("_dia", "_inicio", "_fin")

    def __init__(self, dia, inicio, fin):
        self._dia = str(dia).strip()
        if not self._dia:
            raise FranjaInvalidaError("Dia no puede estar vacio")
        self._inicio = inicio if isinstance(inicio, Hora) else Hora(int(inicio))
        self._fin = fin if isinstance(fin, Hora) else Hora(int(fin))
        if self._inicio >= self._fin:
            raise FranjaInvalidaError(
                f"Inicio ({self._inicio}) debe ser menor que fin ({self._fin})"
            )

    @property
    def dia(self):
        return self._dia

    @property
    def inicio(self):
        return self._inicio

    @property
    def fin(self):
        return self._fin

    def duracion_horas(self):
        return self._fin.valor - self._inicio.valor

    def se_solapa_con(self, otra):
        """Interseccion semi-abierta [inicio, fin). Adyacentes NO se solapan."""
        if self._dia.lower() != otra.dia.lower():
            return False
        return self._inicio < otra.fin and otra.inicio < self._fin

    def mostrar_info(self):
        return f"Horario: {self._dia} de {self._inicio} a {self._fin}"

    def __eq__(self, otra):
        if not isinstance(otra, FranjaHoraria):
            return NotImplemented
        return (self._dia.lower(), self._inicio, self._fin) == \
               (otra._dia.lower(), otra._inicio, otra._fin)

    def __hash__(self):
        return hash((self._dia.lower(), self._inicio, self._fin))

    def __repr__(self):
        return f"FranjaHoraria({self._dia!r}, {self._inicio}, {self._fin})"
'''

FILES["dominio/entidades/__init__.py"] = r'''
# Paquete de Entidades del dominio.
'''

FILES["dominio/entidades/aula.py"] = r'''
class Aula:
    def __init__(self, nombre, capacidad):
        if capacidad <= 0:
            raise ValueError("Capacidad del aula debe ser > 0")
        self._nombre = str(nombre).strip()
        self._capacidad = int(capacidad)

    @property
    def nombre(self):
        return self._nombre

    @property
    def capacidad(self):
        return self._capacidad

    def mostrar_info(self):
        return f"Aula: {self._nombre} (Cap: {self._capacidad})"

    def __repr__(self):
        return f"Aula({self._nombre!r}, {self._capacidad})"
'''

FILES["dominio/entidades/docente.py"] = r'''
class Docente:
    _total_docentes = 0

    def __init__(self, nombre, disponibilidad_horas):
        if disponibilidad_horas <= 0:
            raise ValueError("Disponibilidad debe ser > 0")
        self._nombre = str(nombre).strip()
        self._disponibilidad_horas = int(disponibilidad_horas)
        Docente._total_docentes += 1

    @property
    def nombre(self):
        return self._nombre

    @property
    def disponibilidad_horas(self):
        return self._disponibilidad_horas

    @classmethod
    def obtener_total_docentes(cls):
        return cls._total_docentes

    def mostrar_info(self):
        return f"Docente: {self._nombre} | Disponibilidad: {self._disponibilidad_horas}h"

    def __repr__(self):
        return f"Docente({self._nombre!r}, {self._disponibilidad_horas})"
'''

FILES["dominio/entidades/materia.py"] = r'''
class Materia:
    def __init__(self, nombre, carga_horaria, nivel):
        self._nombre = str(nombre).strip()
        self._carga_horaria = None
        self._nivel = int(nivel)
        self.carga_horaria = carga_horaria  # usa el setter (valida)

    @property
    def nombre(self):
        return self._nombre

    @property
    def carga_horaria(self):
        return self._carga_horaria

    @property
    def nivel(self):
        return self._nivel

    @carga_horaria.setter
    def carga_horaria(self, horas):
        if horas <= 0:
            raise ValueError("La carga horaria debe ser mayor a 0")
        self._carga_horaria = int(horas)

    def mostrar_info(self):
        return f"Materia: {self._nombre} | Nivel: {self._nivel} | Carga: {self._carga_horaria}h"

    def __repr__(self):
        return f"Materia({self._nombre!r}, {self._carga_horaria}, {self._nivel})"
'''

FILES["dominio/entidades/paralelo.py"] = r'''
class Paralelo:
    def __init__(self, nombre):
        self._nombre = str(nombre).strip()
        self._materias_asignadas = []

    @property
    def nombre(self):
        return self._nombre

    @property
    def materias(self):
        return list(self._materias_asignadas)

    def agregar_materia(self, materia):
        """Devuelve True si la agrego, False si ya existia."""
        if materia not in self._materias_asignadas:
            self._materias_asignadas.append(materia)
            return True
        return False

    def quitar_materia(self, materia):
        """Para soportar rollback transaccional."""
        if materia in self._materias_asignadas:
            self._materias_asignadas.remove(materia)
            return True
        return False

    def obtener_total_horas(self):
        return sum(m.carga_horaria for m in self._materias_asignadas)

    def mostrar_info(self):
        return (f"Paralelo: {self._nombre} | "
                f"Materias: {len(self._materias_asignadas)} | "
                f"Horas: {self.obtener_total_horas()}h")

    def __repr__(self):
        return f"Paralelo({self._nombre!r})"
'''

FILES["dominio/entidades/asignacion.py"] = r'''
class Asignacion:
    """Entidad que vincula docente + aula + materia + paralelo + franja."""

    def __init__(self, docente, aula, materia, paralelo, franja, cantidad):
        if cantidad <= 0:
            raise ValueError("Cantidad de estudiantes debe ser > 0")
        self.docente = docente
        self.aula = aula
        self.materia = materia
        self.paralelo = paralelo
        self.franja = franja
        self.cantidad = int(cantidad)

    @property
    def detalle(self):
        mat = self.materia.nombre if self.materia else "General"
        par = self.paralelo.nombre if self.paralelo else "N/A"
        return (f"{self.docente.nombre} | {mat} | Paralelo: {par} | "
                f"{self.aula.mostrar_info()} | {self.franja.mostrar_info()}")

    def __repr__(self):
        return f"Asignacion({self.detalle!r})"
'''

# =============================================================
# INFRAESTRUCTURA
# =============================================================

FILES["infraestructura/__init__.py"] = r'''
# Paquete de infraestructura (persistencia, dtos).
'''

FILES["infraestructura/excepciones.py"] = r'''
class PersistenciaError(Exception):
    """Error al leer/escribir el archivo de datos."""
'''

FILES["infraestructura/dtos.py"] = r'''
from dominio import (
    Aula, Docente, Materia, Paralelo, Asignacion, FranjaHoraria
)


# ---------- Aula ----------
def aula_to_dict(a):
    return {"tipo": "Aula", "nombre": a.nombre, "capacidad": a.capacidad}


def aula_from_dict(d):
    return Aula(d["nombre"], d["capacidad"])


# ---------- Docente ----------
def docente_to_dict(doc):
    return {"tipo": "Docente", "nombre": doc.nombre,
            "horas": doc.disponibilidad_horas}


def docente_from_dict(d):
    return Docente(d["nombre"], d["horas"])


# ---------- Materia ----------
def materia_to_dict(m):
    return {"tipo": "Materia", "nombre": m.nombre,
            "carga": m.carga_horaria, "nivel": m.nivel}


def materia_from_dict(d):
    return Materia(d["nombre"], d["carga"], d.get("nivel", 1))


# ---------- Paralelo ----------
def paralelo_to_dict(p):
    return {"tipo": "Paralelo", "nombre": p.nombre}


def paralelo_from_dict(d):
    return Paralelo(d["nombre"])


# ---------- Franja ----------
def franja_to_dict(f):
    return {"tipo": "Franja", "dia": f.dia,
            "inicio": f.inicio.valor, "fin": f.fin.valor}


def franja_from_dict(d):
    return FranjaHoraria(d["dia"], d["inicio"], d["fin"])


# ---------- Asignacion ----------
def asignacion_to_dict(a):
    return {
        "docente": a.docente.nombre,
        "aula": a.aula.nombre,
        "cantidad": a.cantidad,
        "materia": a.materia.nombre if a.materia else None,
        "paralelo": a.paralelo.nombre if a.paralelo else None,
        "franja": franja_to_dict(a.franja),
        "detalle": a.detalle,
    }


def asignacion_from_dict(d, mapa_docentes, mapa_aulas,
                         mapa_materias, mapa_paralelos):
    return Asignacion(
        docente=mapa_docentes[d["docente"]],
        aula=mapa_aulas[d["aula"]],
        materia=mapa_materias.get(d["materia"]) if d.get("materia") else None,
        paralelo=mapa_paralelos.get(d["paralelo"]) if d.get("paralelo") else None,
        franja=franja_from_dict(d["franja"]),
        cantidad=d["cantidad"],
    )
'''

FILES["infraestructura/repositorio_json.py"] = r'''
import json
import os
from .excepciones import PersistenciaError
from .dtos import (
    aula_to_dict, aula_from_dict,
    docente_to_dict, docente_from_dict,
    materia_to_dict, materia_from_dict,
    paralelo_to_dict, paralelo_from_dict,
    franja_to_dict, franja_from_dict,
    asignacion_to_dict, asignacion_from_dict,
)
from dominio import (
    Aula, Docente, Materia, Paralelo, FranjaHoraria, Asignacion
)

CAMPOS = ("docentes", "aulas", "materias", "paralelos",
          "franjas", "asignaciones")


class RepositorioJSON:
    def __init__(self, archivo="datos_holga.json"):
        self.archivo = archivo

    # ---------- Guardar ----------
    def guardar(self, estado):
        datos = {
            "docentes":     [docente_to_dict(d) for d in estado.docentes],
            "aulas":        [aula_to_dict(a) for a in estado.aulas],
            "materias":     [materia_to_dict(m) for m in estado.materias],
            "paralelos":    [paralelo_to_dict(p) for p in estado.paralelos],
            "franjas":      [franja_to_dict(f) for f in estado.franjas],
            "asignaciones": [asignacion_to_dict(x) for x in estado.asignaciones],
        }
        try:
            with open(self.archivo, "w", encoding="utf-8") as f:
                json.dump(datos, f, indent=4, ensure_ascii=False)
        except OSError as e:
            raise PersistenciaError(f"No se pudo guardar: {e}") from e

    # ---------- Cargar ----------
    def cargar(self):
        if not os.path.exists(self.archivo):
            return {k: [] for k in CAMPOS}
        try:
            with open(self.archivo, encoding="utf-8") as f:
                datos = json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            raise PersistenciaError(f"No se pudo cargar: {e}") from e

        if all(k in datos for k in ("docentes", "aulas", "materias", "paralelos")):
            return self._parse_nuevo(datos)
        return self._migrar_antiguo(datos)

    # ---------- Parsers ----------
    def _parse_nuevo(self, datos):
        docentes  = [docente_from_dict(x) for x in datos.get("docentes", [])]
        aulas     = [aula_from_dict(x)    for x in datos.get("aulas", [])]
        materias  = [materia_from_dict(x) for x in datos.get("materias", [])]
        paralelos = [paralelo_from_dict(x) for x in datos.get("paralelos", [])]
        franjas   = [franja_from_dict(x)  for x in datos.get("franjas", [])]

        m_doc = {d.nombre: d for d in docentes}
        m_aul = {a.nombre: a for a in aulas}
        m_mat = {m.nombre: m for m in materias}
        m_par = {p.nombre: p for p in paralelos}

        asignaciones = []
        for d in datos.get("asignaciones", []):
            try:
                asig = asignacion_from_dict(d, m_doc, m_aul, m_mat, m_par)
            except (KeyError, ValueError) as e:
                print(f"[repo] Asignacion omitida: {e}")
                continue
            if asig.paralelo and asig.materia:
                asig.paralelo.agregar_materia(asig.materia)
            asignaciones.append(asig)

        return {
            "docentes": docentes, "aulas": aulas, "materias": materias,
            "paralelos": paralelos, "franjas": franjas,
            "asignaciones": asignaciones,
        }

    def _migrar_antiguo(self, datos):
        """Best-effort desde formato antiguo (solo asignaciones)."""
        print("[repo] Formato antiguo detectado. Migrando (informativo).")

        docentes_map, aulas_map = {}, {}
        materias_map, paralelos_map = {}, {}
        franjas_set = set()
        asignaciones_raw = datos.get("asignaciones", [])

        for a in asignaciones_raw:
            if a.get("docente") and a["docente"] not in docentes_map:
                docentes_map[a["docente"]] = Docente(a["docente"], 40)
            if a.get("aula") and a["aula"] not in aulas_map:
                aulas_map[a["aula"]] = Aula(a["aula"], a.get("cantidad", 1))
            if a.get("materia") and a["materia"] not in materias_map:
                materias_map[a["materia"]] = Materia(a["materia"], 1, 1)
            if a.get("paralelo") and a["paralelo"] not in paralelos_map:
                paralelos_map[a["paralelo"]] = Paralelo(a["paralelo"])
            if a.get("franja"):
                franjas_set.add((str(a["franja"]["dia"]),
                                 str(a["franja"]["inicio"]),
                                 str(a["franja"]["fin"])))

        franjas = [FranjaHoraria(d, i, f) for (d, i, f) in franjas_set]
        fr_map = {(f.dia, str(f.inicio), str(f.fin)): f for f in franjas}

        asignaciones = []
        for a in asignaciones_raw:
            if not a.get("franja"):
                continue
            fr_key = (str(a["franja"]["dia"]),
                      str(a["franja"]["inicio"]),
                      str(a["franja"]["fin"]))
            asig = Asignacion(
                docente=docentes_map[a["docente"]],
                aula=aulas_map[a["aula"]],
                materia=materias_map.get(a.get("materia")),
                paralelo=paralelos_map.get(a.get("paralelo")),
                franja=fr_map[fr_key],
                cantidad=a.get("cantidad", 1),
            )
            if asig.paralelo and asig.materia:
                asig.paralelo.agregar_materia(asig.materia)
            asignaciones.append(asig)

        return {
            "docentes": list(docentes_map.values()),
            "aulas": list(aulas_map.values()),
            "materias": list(materias_map.values()),
            "paralelos": list(paralelos_map.values()),
            "franjas": franjas,
            "asignaciones": asignaciones,
        }
'''

# =============================================================
# APLICACION
# =============================================================

FILES["aplicacion/__init__.py"] = r'''
# Paquete de aplicacion (casos de uso y validadores).
'''

FILES["aplicacion/estado_app.py"] = r'''
class EstadoApp:
    """Fuente unica de verdad del dominio en memoria + Observer."""

    def __init__(self):
        self.docentes = []
        self.aulas = []
        self.materias = []
        self.paralelos = []
        self.franjas = []
        self.asignaciones = []
        self._suscriptores = []

    def suscribir(self, callback):
        self._suscriptores.append(callback)

    def notificar(self):
        for cb in self._suscriptores:
            try:
                cb(self)
            except Exception as e:
                print(f"[estado] Error en suscriptor {cb}: {e}")

    def cargar_desde(self, datos):
        for k in ("docentes", "aulas", "materias", "paralelos",
                  "franjas", "asignaciones"):
            setattr(self, k, datos.get(k, []))
'''

FILES["aplicacion/gestor_horarios.py"] = r'''
from dominio import (
    Aula, Docente, Materia, Paralelo, FranjaHoraria, Asignacion
)
from .estado_app import EstadoApp
from .validadores.base import ContextoAsignacion
from infraestructura.excepciones import PersistenciaError


class GestorHorarios:
    """Servicio de aplicacion: coordina dominio, validadores y repositorio."""

    def __init__(self, repositorio, validador_raiz):
        self.repo = repositorio
        self.validador_raiz = validador_raiz
        self.estado = EstadoApp()
        self._cargar_inicial()

    def _cargar_inicial(self):
        try:
            self.estado.cargar_desde(self.repo.cargar())
        except PersistenciaError as e:
            print(f"[gestor] Carga inicial fallo: {e}. Iniciando vacio.")

    # ---------- Altas ----------
    def agregar_docente(self, nombre, horas):
        try:
            docente = Docente(nombre, horas)
        except ValueError as e:
            return False, str(e)
        self.estado.docentes.append(docente)
        return self._persistir_o_revertir("docentes")

    def agregar_aula(self, nombre, capacidad):
        try:
            aula = Aula(nombre, capacidad)
        except ValueError as e:
            return False, str(e)
        self.estado.aulas.append(aula)
        return self._persistir_o_revertir("aulas")

    def agregar_materia(self, nombre, carga, nivel=1):
        try:
            materia = Materia(nombre, carga, nivel)
        except ValueError as e:
            return False, str(e)
        self.estado.materias.append(materia)
        return self._persistir_o_revertir("materias")

    def agregar_paralelo(self, nombre):
        paralelo = Paralelo(nombre)
        self.estado.paralelos.append(paralelo)
        return self._persistir_o_revertir("paralelos")

    def agregar_franja(self, dia, inicio, fin):
        try:
            franja = FranjaHoraria(dia, inicio, fin)
        except Exception as e:
            return False, str(e)
        if any(f == franja for f in self.estado.franjas):
            return False, "Esa franja ya esta registrada"
        self.estado.franjas.append(franja)
        return self._persistir_o_revertir("franjas")

    # ---------- Caso de uso principal ----------
    def asignar_clase(self, docente, aula, materia, paralelo, franja, cantidad):
        ctx = ContextoAsignacion(
            docente=docente, aula=aula, materia=materia, paralelo=paralelo,
            franja=franja, cantidad=cantidad,
            asignaciones=self.estado.asignaciones,
        )
        ok, msg = self.validador_raiz.validar(ctx)
        if not ok:
            return False, msg

        materia_agregada = (
            paralelo.agregar_materia(materia)
            if paralelo and materia else False
        )
        asignacion = Asignacion(docente, aula, materia, paralelo, franja, cantidad)
        self.estado.asignaciones.append(asignacion)

        try:
            self.repo.guardar(self.estado)
        except PersistenciaError as e:
            self.estado.asignaciones.pop()
            if materia_agregada:
                paralelo.quitar_materia(materia)
            return False, f"Error al persistir: {e}"

        self.estado.notificar()
        return True, "Asignacion exitosa"

    # ---------- Helper de persistencia con rollback ----------
    def _persistir_o_revertir(self, campo):
        try:
            self.repo.guardar(self.estado)
        except PersistenciaError as e:
            getattr(self.estado, campo).pop()
            return False, f"Error al persistir: {e}"
        self.estado.notificar()
        return True, "Agregado correctamente"
'''

FILES["aplicacion/validadores/__init__.py"] = r'''
# Paquete de validadores (Chain of Responsibility).
'''

FILES["aplicacion/validadores/base.py"] = r'''
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class ContextoAsignacion:
    docente: object
    aula: object
    materia: object
    paralelo: object
    franja: object
    cantidad: int
    asignaciones: list


class ValidadorBase(ABC):
    """Chain of Responsibility: cada eslabon puede cortocircuitar el flujo."""

    def __init__(self):
        self._siguiente = None

    def set_siguiente(self, siguiente):
        self._siguiente = siguiente
        return siguiente  # encadenamiento fluido

    def validar(self, ctx):
        ok, msg = self._validar(ctx)
        if not ok:
            return False, msg
        if self._siguiente:
            return self._siguiente.validar(ctx)
        return True, "OK"

    @abstractmethod
    def _validar(self, ctx):
        ...
'''

FILES["aplicacion/validadores/capacidad.py"] = r'''
from .base import ValidadorBase


class ValidadorCapacidad(ValidadorBase):
    def _validar(self, ctx):
        if ctx.aula.capacidad < ctx.cantidad:
            return False, (f"Aula {ctx.aula.nombre} (cap {ctx.aula.capacidad}) "
                           f"insuficiente para {ctx.cantidad} estudiantes")
        return True, ""
'''

FILES["aplicacion/validadores/disponibilidad.py"] = r'''
from .base import ValidadorBase


class ValidadorDisponibilidadDocente(ValidadorBase):
    def _validar(self, ctx):
        horas_usadas = sum(
            a.franja.duracion_horas()
            for a in ctx.asignaciones
            if a.docente.nombre == ctx.docente.nombre
        )
        requeridas = ctx.franja.duracion_horas()
        total = horas_usadas + requeridas
        if total > ctx.docente.disponibilidad_horas:
            return False, (f"Docente {ctx.docente.nombre} excede disponibilidad "
                           f"({total}h > {ctx.docente.disponibilidad_horas}h)")
        return True, ""
'''

FILES["aplicacion/validadores/conflicto.py"] = r'''
from .base import ValidadorBase


class ValidadorConflicto(ValidadorBase):
    def _validar(self, ctx):
        for a in ctx.asignaciones:
            if not a.franja.se_solapa_con(ctx.franja):
                continue
            if a.docente.nombre == ctx.docente.nombre:
                return False, (f"Docente {ctx.docente.nombre} ya tiene clase "
                               f"en esa franja")
            if a.aula.nombre == ctx.aula.nombre:
                return False, f"Aula {ctx.aula.nombre} ocupada en esa franja"
        return True, ""
'''

FILES["aplicacion/validadores/factory.py"] = r'''
from .base import ValidadorBase
from .capacidad import ValidadorCapacidad
from .disponibilidad import ValidadorDisponibilidadDocente
from .conflicto import ValidadorConflicto


def construir_cadena():
    cap = ValidadorCapacidad()
    disp = ValidadorDisponibilidadDocente()
    conf = ValidadorConflicto()
    cap.set_siguiente(disp).set_siguiente(conf)
    return cap
'''

# =============================================================
# PRESENTACION
# =============================================================

FILES["presentacion/__init__.py"] = r'''
# Paquete de presentacion (interfaz grafica).
'''

FILES["presentacion/interfaz_grafica.py"] = r'''
import tkinter as tk
from tkinter import ttk, messagebox


class InterfazHOLGA:
    def __init__(self, root, gestor):
        self.root = root
        self.gestor = gestor
        self.root.title("Sistema HOLGA - Gestion de Horarios")
        self.root.geometry("950x650")
        self.crear_pestanas()

    def crear_pestanas(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab_registro = ttk.Frame(self.notebook)
        self.tab_asignacion = ttk.Frame(self.notebook)
        self.tab_visualizacion = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_registro, text="1. Registrar Parametros")
        self.notebook.add(self.tab_asignacion, text="2. Generar Horarios")
        self.notebook.add(self.tab_visualizacion, text="3. Ver Horarios")

        self.configurar_tab_registro()
        self.configurar_tab_asignacion()
        self.configurar_tab_visualizacion()

    def configurar_tab_registro(self):
        frame = ttk.LabelFrame(self.tab_registro, text="Ingreso de Datos Base")
        frame.pack(pady=20, padx=20, fill="both", expand=True)

        ttk.Label(frame, text="Docente:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.entry_docente_nombre = ttk.Entry(frame)
        self.entry_docente_nombre.grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(frame, text="Horas:").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.entry_docente_horas = ttk.Entry(frame, width=5)
        self.entry_docente_horas.grid(row=0, column=3, padx=5, pady=5)
        ttk.Button(frame, text="Agregar Docente",
                   command=self.agregar_docente).grid(row=0, column=4, padx=10)

        ttk.Label(frame, text="Aula:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.entry_aula_nombre = ttk.Entry(frame)
        self.entry_aula_nombre.grid(row=1, column=1, padx=5, pady=5)
        ttk.Label(frame, text="Capacidad:").grid(row=1, column=2, padx=5, pady=5, sticky="e")
        self.entry_aula_cap = ttk.Entry(frame, width=5)
        self.entry_aula_cap.grid(row=1, column=3, padx=5, pady=5)
        ttk.Button(frame, text="Agregar Aula",
                   command=self.agregar_aula).grid(row=1, column=4, padx=10)

        ttk.Label(frame, text="Materia:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.entry_materia_nombre = ttk.Entry(frame)
        self.entry_materia_nombre.grid(row=2, column=1, padx=5, pady=5)
        ttk.Label(frame, text="Carga H:").grid(row=2, column=2, padx=5, pady=5, sticky="e")
        self.entry_materia_horas = ttk.Entry(frame, width=5)
        self.entry_materia_horas.grid(row=2, column=3, padx=5, pady=5)
        ttk.Button(frame, text="Agregar Materia",
                   command=self.agregar_materia).grid(row=2, column=4, padx=10)

        ttk.Label(frame, text="Dia:").grid(row=3, column=0, padx=5, pady=5, sticky="e")
        self.entry_franja_dia = ttk.Entry(frame)
        self.entry_franja_dia.grid(row=3, column=1, padx=5, pady=5)
        ttk.Label(frame, text="Inicio:").grid(row=3, column=2, padx=5, pady=5, sticky="e")
        self.entry_franja_inicio = ttk.Entry(frame, width=8)
        self.entry_franja_inicio.grid(row=3, column=3, padx=5, pady=5)
        ttk.Label(frame, text="Fin:").grid(row=3, column=4, padx=5, pady=5, sticky="e")
        self.entry_franja_fin = ttk.Entry(frame, width=8)
        self.entry_franja_fin.grid(row=3, column=5, padx=5, pady=5)
        ttk.Button(frame, text="Agregar Franja",
                   command=self.agregar_franja).grid(row=3, column=6, padx=10)

        ttk.Label(frame, text="Paralelo:").grid(row=4, column=0, padx=5, pady=5, sticky="e")
        self.entry_paralelo_nombre = ttk.Entry(frame)
        self.entry_paralelo_nombre.grid(row=4, column=1, padx=5, pady=5)
        ttk.Button(frame, text="Agregar Paralelo",
                   command=self.agregar_paralelo).grid(row=4, column=4, padx=10)

    def configurar_tab_asignacion(self):
        frame = ttk.LabelFrame(self.tab_asignacion,
                               text="Asignar Clase (Generar Horario)")
        frame.pack(pady=20, padx=20, fill="both", expand=True)

        ttk.Label(frame, text="Docente:").grid(row=0, column=0, padx=5, pady=10, sticky="e")
        self.combo_docente = ttk.Combobox(frame, state="readonly", width=30)
        self.combo_docente.grid(row=0, column=1, padx=5, pady=10)

        ttk.Label(frame, text="Aula:").grid(row=1, column=0, padx=5, pady=10, sticky="e")
        self.combo_aula = ttk.Combobox(frame, state="readonly", width=30)
        self.combo_aula.grid(row=1, column=1, padx=5, pady=10)

        ttk.Label(frame, text="Materia:").grid(row=2, column=0, padx=5, pady=10, sticky="e")
        self.combo_materia = ttk.Combobox(frame, state="readonly", width=30)
        self.combo_materia.grid(row=2, column=1, padx=5, pady=10)

        ttk.Label(frame, text="Paralelo:").grid(row=3, column=0, padx=5, pady=10, sticky="e")
        self.combo_paralelo = ttk.Combobox(frame, state="readonly", width=30)
        self.combo_paralelo.grid(row=3, column=1, padx=5, pady=10)

        ttk.Label(frame, text="Franja:").grid(row=4, column=0, padx=5, pady=10, sticky="e")
        self.combo_franja = ttk.Combobox(frame, state="readonly", width=30)
        self.combo_franja.grid(row=4, column=1, padx=5, pady=10)

        ttk.Label(frame, text="Cant. Estudiantes:").grid(row=5, column=0, padx=5, pady=10, sticky="e")
        self.entry_cantidad = ttk.Entry(frame, width=10)
        self.entry_cantidad.grid(row=5, column=1, padx=5, pady=10, sticky="w")

        ttk.Button(frame, text="Asignar Clase",
                   command=self.ejecutar_asignacion).grid(row=6, column=0, columnspan=2, pady=20)

    def configurar_tab_visualizacion(self):
        frame = ttk.Frame(self.tab_visualizacion)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.txt_resultados = tk.Text(frame, height=20, width=100, font=("Consolas", 10))
        self.txt_resultados.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(frame, command=self.txt_resultados.yview)
        scrollbar.pack(side="right", fill="y")
        self.txt_resultados.config(yscrollcommand=scrollbar.set)
        ttk.Button(self.tab_visualizacion, text="Actualizar Lista",
                   command=lambda: self.actualizar_lista_asignaciones()).pack(pady=5)

    # ---------- Observer ----------
    def refrescar_todo(self, estado):
        self._refrescar_combos(estado)
        self.actualizar_lista_asignaciones(estado)

    def _refrescar_combos(self, estado):
        self.combo_docente["values"] = [d.nombre for d in estado.docentes]
        self.combo_aula["values"] = [a.nombre for a in estado.aulas]
        self.combo_materia["values"] = [m.nombre for m in estado.materias]
        self.combo_paralelo["values"] = [p.nombre for p in estado.paralelos]
        self.combo_franja["values"] = [
            f"{f.dia} {f.inicio}-{f.fin}" for f in estado.franjas
        ]

    # ---------- Altas ----------
    def agregar_docente(self):
        nombre = self.entry_docente_nombre.get().strip()
        try:
            horas = int(self.entry_docente_horas.get())
        except ValueError:
            messagebox.showerror("Error", "Horas invalidas")
            return
        ok, msg = self.gestor.agregar_docente(nombre, horas)
        self._feedback(ok, msg, self.entry_docente_nombre, self.entry_docente_horas)

    def agregar_aula(self):
        nombre = self.entry_aula_nombre.get().strip()
        try:
            cap = int(self.entry_aula_cap.get())
        except ValueError:
            messagebox.showerror("Error", "Capacidad invalida")
            return
        ok, msg = self.gestor.agregar_aula(nombre, cap)
        self._feedback(ok, msg, self.entry_aula_nombre, self.entry_aula_cap)

    def agregar_materia(self):
        nombre = self.entry_materia_nombre.get().strip()
        try:
            horas = int(self.entry_materia_horas.get())
        except ValueError:
            messagebox.showerror("Error", "Carga horaria invalida")
            return
        ok, msg = self.gestor.agregar_materia(nombre, horas, nivel=1)
        self._feedback(ok, msg, self.entry_materia_nombre, self.entry_materia_horas)

    def agregar_franja(self):
        dia = self.entry_franja_dia.get().strip()
        inicio = self.entry_franja_inicio.get().strip()
        fin = self.entry_franja_fin.get().strip()
        if not (dia and inicio and fin):
            messagebox.showerror("Error", "Complete todos los campos de la franja")
            return
        ok, msg = self.gestor.agregar_franja(dia, inicio, fin)
        self._feedback(ok, msg, self.entry_franja_dia, self.entry_franja_inicio,
                       self.entry_franja_fin)

    def agregar_paralelo(self):
        nombre = self.entry_paralelo_nombre.get().strip()
        if not nombre:
            messagebox.showerror("Error", "Ingrese un nombre para el paralelo")
            return
        ok, msg = self.gestor.agregar_paralelo(nombre)
        self._feedback(ok, msg, self.entry_paralelo_nombre)

    # ---------- Asignacion ----------
    def ejecutar_asignacion(self):
        try:
            docente = next(d for d in self.gestor.estado.docentes
                           if d.nombre == self.combo_docente.get())
            aula = next(a for a in self.gestor.estado.aulas
                        if a.nombre == self.combo_aula.get())
            materia = next(m for m in self.gestor.estado.materias
                           if m.nombre == self.combo_materia.get())
            paralelo = next(p for p in self.gestor.estado.paralelos
                            if p.nombre == self.combo_paralelo.get())
            franja_str = self.combo_franja.get()
            dia, rango = franja_str.split(" ")
            inicio, fin = rango.split("-")
            franja = next(f for f in self.gestor.estado.franjas
                          if f.dia == dia and str(f.inicio) == inicio
                          and str(f.fin) == fin)
            cantidad = int(self.entry_cantidad.get())
        except (StopIteration, ValueError):
            messagebox.showerror("Error", "Complete todos los campos correctamente")
            return

        ok, msg = self.gestor.asignar_clase(docente, aula, materia,
                                            paralelo, franja, cantidad)
        self._feedback(ok, msg, self.entry_cantidad)

    # ---------- Vista ----------
    def actualizar_lista_asignaciones(self, estado=None):
        if estado is None:
            estado = self.gestor.estado
        self.txt_resultados.delete(1.0, tk.END)
        self.txt_resultados.insert(tk.END, "--- HORARIOS ASIGNADOS ---\n\n")
        if not estado.asignaciones:
            self.txt_resultados.insert(tk.END, "No hay horarios asignados aun.\n")
        for a in estado.asignaciones:
            self.txt_resultados.insert(tk.END, f"OK  {a.detalle}\n")

    @staticmethod
    def _feedback(ok, msg, *entries):
        if ok:
            messagebox.showinfo("OK", msg)
            for e in entries:
                e.delete(0, tk.END)
        else:
            messagebox.showerror("Error", msg)
'''

# =============================================================
# ENTRYPOINT Y TESTS
# =============================================================

FILES["main.py"] = r'''
import tkinter as tk
from infraestructura.repositorio_json import RepositorioJSON
from aplicacion.gestor_horarios import GestorHorarios
from aplicacion.validadores.factory import construir_cadena
from presentacion.interfaz_grafica import InterfazHOLGA


def main():
    repositorio = RepositorioJSON("datos_holga.json")
    validador_raiz = construir_cadena()
    gestor = GestorHorarios(repositorio, validador_raiz)

    root = tk.Tk()
    app = InterfazHOLGA(root, gestor)

    # Observer: cualquier cambio en el estado refresca la UI
    gestor.estado.suscribir(app.refrescar_todo)

    # Carga inicial visible en la UI
    app.refrescar_todo(gestor.estado)

    root.mainloop()


if __name__ == "__main__":
    main()
'''

FILES["tests/test_franja_horaria.py"] = r'''
import pytest
from dominio import FranjaHoraria, Hora, FranjaInvalidaError, HoraInvalidaError


def test_sin_solape_dias_distintos():
    a = FranjaHoraria("Lunes", 8, 10)
    b = FranjaHoraria("Martes", 8, 10)
    assert not a.se_solapa_con(b)


def test_sin_solape_mismo_dia_adyacentes():
    a = FranjaHoraria("Lunes", 8, 10)
    b = FranjaHoraria("Lunes", 10, 12)  # adyacente: NO se solapan
    assert not a.se_solapa_con(b)


def test_solape_parcial():
    a = FranjaHoraria("Lunes", 8, 12)
    b = FranjaHoraria("Lunes", 10, 14)
    assert a.se_solapa_con(b)
    assert b.se_solapa_con(a)


def test_solape_contencion():
    a = FranjaHoraria("Lunes", 8, 18)
    b = FranjaHoraria("Lunes", 10, 12)
    assert a.se_solapa_con(b)
    assert b.se_solapa_con(a)


def test_horas_string_se_convierten_bien():
    """Bug original: '8' <= '18' es True lexicografico pero 8 < 18 numerico."""
    a = FranjaHoraria("3", "8", "18")
    b = FranjaHoraria("3", "10", "12")
    assert a.se_solapa_con(b)
    assert a.inicio == Hora(8)
    assert a.fin == Hora(18)


def test_inicio_mayor_a_fin_falla():
    with pytest.raises(FranjaInvalidaError):
        FranjaHoraria("Lunes", 18, 8)


def test_hora_invalida_falla():
    with pytest.raises(HoraInvalidaError):
        Hora(25)
    with pytest.raises(HoraInvalidaError):
        Hora(-1)


def test_duracion_horas():
    f = FranjaHoraria("Lunes", 8, 12)
    assert f.duracion_horas() == 4
'''

FILES["tests/conftest.py"] = r'''
import os
import sys

# Asegura que la raiz del proyecto este en sys.path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
'''

FILES["requirements.txt"] = r'''
pytest>=7.0
'''

FILES[".gitignore"] = r'''
__pycache__/
*.pyc
*.pyo
.pytest_cache/
datos_holga.json
'''


# =============================================================
# GENERADOR
# =============================================================

def generar(destino):
    os.makedirs(destino, exist_ok=True)
    print(f"Creando proyecto en: {os.path.abspath(destino)}\n")

    for path, content in FILES.items():
        full = os.path.join(destino, path)
        parent = os.path.dirname(full)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(content.lstrip("\n"))
        print(f"  [OK] {full}")

    print(f"\nListo. {len(FILES)} archivos generados.")
    print("\nSiguientes pasos:")
    print(f"  cd {destino}")
    print("  pip install -r requirements.txt")
    print("  pytest tests/ -v")
    print("  python main.py")


def main():
    destino = sys.argv[1] if len(sys.argv) > 1 else "holga_refactor"
    generar(destino)


if __name__ == "__main__":
    main()