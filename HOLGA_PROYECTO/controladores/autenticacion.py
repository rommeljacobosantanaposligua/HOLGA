"""
Servicio de autenticación y sesiones por rol de HOLGA.

Roles:
    - ADMINISTRADOR: acceso total (registrar, asignar, ver todo, usuarios).
    - DOCENTE: solo visualiza los horarios del docente vinculado a su usuario.
    - ESTUDIANTE: solo visualiza los horarios de su paralelo.

Las contraseñas se almacenan con hash SHA-256 (nunca en texto plano) en
``usuarios_holga.json``. Si el archivo no existe se crean los usuarios demo:

    admin       / admin123       (Administrador)
    docente     / docente123     (Docente vinculado a "Jarold Ormaza")
    estudiante  / estudiante123  (Estudiante del Paralelo "A")
"""
import hashlib
import json
import os
import re
import unicodedata
from dataclasses import dataclass, field
from typing import List, Optional

ROL_ADMINISTRADOR = "Administrador"
ROL_DOCENTE = "Docente"
ROL_ESTUDIANTE = "Estudiante"
ROLES = (ROL_ADMINISTRADOR, ROL_DOCENTE, ROL_ESTUDIANTE)

CLAVE_DOCENTE_DEMO = "docente123"
CLAVE_ESTUDIANTE_DEMO = "estudiante123"


def _hash(clave: str) -> str:
    return hashlib.sha256(clave.encode("utf-8")).hexdigest()


def _normalizar(texto: str) -> str:
    """Compara sin mayúsculas ni tildes: 'jarold ormaza' == 'Jarold Ormaza'."""
    texto = unicodedata.normalize("NFKD", (texto or "").strip().lower())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", texto)


def _slug(texto: str) -> str:
    return re.sub(r"[^a-z0-9]+", ".", _normalizar(texto)).strip(".")


@dataclass
class Usuario:
    usuario: str
    clave_hash: str
    rol: str
    nombre_visible: str
    docente_nombre: Optional[str] = None   # vínculo si rol == Docente
    paralelo: Optional[str] = None         # vínculo si rol == Estudiante

    def verificar_clave(self, clave: str) -> bool:
        return _hash(clave or "") == self.clave_hash

    @property
    def vinculo(self) -> str:
        if self.rol == ROL_DOCENTE:
            return self.docente_nombre or "—"
        if self.rol == ROL_ESTUDIANTE:
            return f"Paralelo {self.paralelo}" if self.paralelo else "—"
        return "Acceso total"


@dataclass
class Sesion:
    usuario: str
    rol: str
    nombre_visible: str
    docente_nombre: Optional[str] = None
    paralelo: Optional[str] = None

    @property
    def es_admin(self) -> bool:
        return self.rol == ROL_ADMINISTRADOR

    @property
    def es_docente(self) -> bool:
        return self.rol == ROL_DOCENTE

    @property
    def es_estudiante(self) -> bool:
        return self.rol == ROL_ESTUDIANTE


@dataclass
class ResultadoLogin:
    ok: bool
    mensaje: str
    sesion: Optional[Sesion] = None


class ServicioAutenticacion:
    """Valida credenciales y administra los usuarios del sistema."""

    def __init__(self, archivo: str = "usuarios_holga.json"):
        self.archivo = archivo
        self._usuarios = {}
        self._cargar_o_sembrar()

    # ---------- persistencia ----------
    def _cargar_o_sembrar(self):
        if os.path.exists(self.archivo):
            try:
                with open(self.archivo, encoding="utf-8") as f:
                    datos = json.load(f)
                for d in datos.get("usuarios", []):
                    u = Usuario(
                        usuario=d["usuario"], clave_hash=d["clave_hash"],
                        rol=d["rol"], nombre_visible=d.get("nombre_visible", d["usuario"]),
                        docente_nombre=d.get("docente_nombre"),
                        paralelo=d.get("paralelo"),
                    )
                    self._usuarios[_normalizar(u.usuario)] = u
            except (OSError, json.JSONDecodeError, KeyError):
                self._usuarios = {}
        if not self._usuarios:
            self._sembrar()
            self._guardar()

    def _sembrar(self):
        demos = [
            Usuario("admin", _hash("admin123"), ROL_ADMINISTRADOR, "Administrador del sistema"),
            Usuario("docente", _hash(CLAVE_DOCENTE_DEMO), ROL_DOCENTE, "Jarold Ormaza",
                    docente_nombre="Jarold Ormaza"),
            Usuario("estudiante", _hash(CLAVE_ESTUDIANTE_DEMO), ROL_ESTUDIANTE,
                    "Estudiante — Paralelo A", paralelo="A"),
        ]
        for u in demos:
            self._usuarios[_normalizar(u.usuario)] = u

    def _guardar(self):
        datos = {"usuarios": [
            {"usuario": u.usuario, "clave_hash": u.clave_hash, "rol": u.rol,
             "nombre_visible": u.nombre_visible,
             "docente_nombre": u.docente_nombre, "paralelo": u.paralelo}
            for u in sorted(self._usuarios.values(), key=lambda x: (x.rol, x.usuario))
        ]}
        with open(self.archivo, "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=4, ensure_ascii=False)

    # ---------- consultas ----------
    def obtener_usuarios(self) -> List[Usuario]:
        return sorted(self._usuarios.values(), key=lambda x: (x.rol, x.usuario))

    # ---------- autenticación ----------
    def autenticar(self, rol: str, usuario: str, clave: str,
                   nombres_docentes=(), nombres_paralelos=()) -> ResultadoLogin:
        """
        Valida usuario/clave contra el rol elegido en la pantalla de login.

        Respaldo para docentes/estudiantes recién registrados por el
        administrador: si el usuario coincide con un docente registrado y la
        clave es la demo de docente (o coincide con un paralelo y la de
        estudiante), se crea la sesión vinculada directamente.
        """
        usuario = (usuario or "").strip()
        if not usuario or not (clave or ""):
            return ResultadoLogin(False, "Ingrese su usuario y contraseña.")
        if rol not in ROLES:
            return ResultadoLogin(False, "Seleccione un tipo de acceso válido.")

        u = self._usuarios.get(_normalizar(usuario))
        if u is not None:
            if u.rol != rol:
                return ResultadoLogin(
                    False,
                    f"El usuario «{u.usuario}» está registrado como {u.rol}, "
                    f"no como {rol}. Seleccione el acceso correcto.")
            if not u.verificar_clave(clave):
                return ResultadoLogin(False, "Contraseña incorrecta. Inténtelo de nuevo.")
            return ResultadoLogin(True, "Sesión iniciada.", Sesion(
                usuario=u.usuario, rol=u.rol, nombre_visible=u.nombre_visible,
                docente_nombre=u.docente_nombre, paralelo=u.paralelo))

        # Docente registrado por el administrador (usuario = nombre del docente)
        if rol == ROL_DOCENTE and clave == CLAVE_DOCENTE_DEMO:
            for nombre in nombres_docentes:
                if _normalizar(nombre) == _normalizar(usuario):
                    return ResultadoLogin(True, "Sesión iniciada.", Sesion(
                        usuario=usuario, rol=rol, nombre_visible=nombre,
                        docente_nombre=nombre))
        # Estudiante cuyo paralelo fue registrado (usuario = nombre del paralelo)
        if rol == ROL_ESTUDIANTE and clave == CLAVE_ESTUDIANTE_DEMO:
            for nombre in nombres_paralelos:
                if _normalizar(nombre) == _normalizar(usuario):
                    return ResultadoLogin(True, "Sesión iniciada.", Sesion(
                        usuario=usuario, rol=rol,
                        nombre_visible=f"Estudiante — Paralelo {nombre}",
                        paralelo=nombre))

        return ResultadoLogin(False, "Usuario o contraseña incorrectos para el acceso "
                                     f"como {rol}. Verifique los datos demo en pantalla.")

    # ---------- altas automáticas desde el panel del administrador ----------
    def asegurar_usuario_docente(self, nombre_docente: str) -> str:
        """Crea (si no existe) el usuario de un docente recién registrado."""
        slug = _slug(nombre_docente)
        usuario = f"docente.{slug}" if slug else "docente"
        clave_asignada = usuario if _normalizar(usuario) in self._usuarios else None
        if clave_asignada is None:
            self._usuarios[_normalizar(usuario)] = Usuario(
                usuario, _hash(CLAVE_DOCENTE_DEMO), ROL_DOCENTE,
                nombre_docente, docente_nombre=nombre_docente)
            self._guardar()
            return f"Usuario docente creado: {usuario} / {CLAVE_DOCENTE_DEMO}"
        return f"El docente ya tenía usuario: {usuario}"

    def asegurar_usuario_estudiante(self, nombre_paralelo: str) -> str:
        """Crea (si no existe) el usuario de estudiante de un paralelo nuevo."""
        slug = _slug(nombre_paralelo)
        usuario = f"estudiante.{slug}" if slug else "estudiante"
        if _normalizar(usuario) in self._usuarios:
            return f"El paralelo {nombre_paralelo} ya tenía usuario: {usuario}"
        self._usuarios[_normalizar(usuario)] = Usuario(
            usuario, _hash(CLAVE_ESTUDIANTE_DEMO), ROL_ESTUDIANTE,
            f"Estudiante — Paralelo {nombre_paralelo}", paralelo=nombre_paralelo)
        self._guardar()
        return f"Usuario estudiante creado: {usuario} / {CLAVE_ESTUDIANTE_DEMO}"
