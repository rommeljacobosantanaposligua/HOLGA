"""
Ventana principal de HOLGA con inicio de sesión por rol.

Flujo: se muestra primero la pantalla de login (Administrador / Docente /
Estudiante). Al ingresar se construye una sesión distinta por rol:
  - Administrador: panel general, registro, asignación, todos los horarios
    y usuarios (acceso total).
  - Docente: únicamente «Mi horario» (sus asignaciones).
  - Estudiante: únicamente el horario de su paralelo.
El botón «Cerrar sesión» vuelve a la pantalla de login.

PATRÓN OBSERVADOR: la ventana se suscribe al gestor y refresca las secciones.
PRINCIPIO SRP: solo presentación; delega la lógica al gestor y a la
autenticación inyectados.
"""
import tkinter as tk

from config import (ANCHO_VENTANA, ALTO_VENTANA, ANCHO_MINIMO, ALTO_MINIMO,
                    ANCHO_LOGIN, ALTO_LOGIN, COLOR_PRIMARIO, COLOR_SECUNDARIO,
                    COLOR_ACENTO, COLOR_FONDO, COLOR_SUPERFICIE,
                    COLOR_TEXTO, COLOR_TEXTO_SUAVE, COLOR_TEXTO_CLARO)
from vistas.componentes import aplicar_tema_estilo, etiqueta_logo, cargar_logo
from vistas.vista_login import PantallaLogin
from controladores.autenticacion import ServicioAutenticacion
from controladores.eventos import Observador

_TITULOS = {
    "panel": ("Panel general", "Resumen institucional del sistema"),
    "registro": ("Registrar parámetros", "Docentes · Aulas · Materias · Paralelos · Franjas"),
    "asignacion": ("Generar horarios", "Asignar una clase validando capacidad y conflictos"),
    "horarios": ("Horarios", "Consulta de asignaciones según su sesión"),
    "usuarios": ("Usuarios y accesos", "Cuentas de inicio de sesión por rol"),
}


class InterfazHOLGA(tk.Tk, Observador):
    """Ventana principal. Hereda Observador para recibir notificaciones del gestor."""

    def __init__(self, gestor, servicio_auth=None):
        tk.Tk.__init__(self)
        self.gestor = gestor
        self.servicio_auth = servicio_auth or ServicioAutenticacion()
        self.sesion = None

        self.title("HOLGA · Sistema de Gestión de Horarios — ULEAM")
        self.minsize(ANCHO_MINIMO, ALTO_MINIMO)
        self.configure(bg=COLOR_FONDO)
        aplicar_tema_estilo(self._estilo())
        self._centrar(ANCHO_LOGIN, ALTO_LOGIN)
        try:
            icono = cargar_logo(48)
            if icono is not None:
                self.iconphoto(False, icono)
        except Exception:
            pass

        # Referencias de la sesión activa (se crean al ingresar)
        self._shell = None
        self._login = None
        self._secciones = {}
        self._botones_nav = {}
        self._lbl_titulo_seccion = None
        self._lbl_subtitulo_seccion = None
        self._lbl_estado = None
        self.tab_panel = None
        self.tab_registro = None
        self.tab_asignacion = None
        self.tab_visualizacion = None
        self.tab_usuarios = None
        self._seccion_actual = None

        # Suscripción al gestor (patrón Observador)
        self.gestor.adjuntar(self)
        self._construir_login()

    def _estilo(self):
        from tkinter import ttk
        return ttk.Style(self)

    def _centrar(self, ancho, alto):
        self.geometry(f"{ancho}x{alto}")
        self.update_idletasks()
        x = max(0, (self.winfo_screenwidth() - ancho) // 2)
        y = max(0, (self.winfo_screenheight() - alto) // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

    # =============== pantalla de login ===============
    def _construir_login(self):
        self._limpiar_shell()
        self._centrar(ANCHO_LOGIN, ALTO_LOGIN)
        self._login = PantallaLogin(
            self, self.servicio_auth,
            nombres_docentes=lambda: [d.nombre for d in self.gestor.obtener_docentes()],
            nombres_paralelos=lambda: [p.nombre for p in self.gestor.obtener_paralelos()],
            al_ingresar=self._al_ingresar)
        self._login.pack(fill="both", expand=True)

    def _al_ingresar(self, sesion):
        self.sesion = sesion
        if self._login is not None:
            self._login.destroy()
            self._login = None
        self._centrar(ANCHO_VENTANA, ALTO_VENTANA)
        self._construir_shell()

    def cerrar_sesion(self):
        self.sesion = None
        self._construir_login()

    def _limpiar_shell(self):
        # Desuscribir las pestañas destruidas para que el gestor no las notifique
        for tab in (self.tab_panel, self.tab_registro, self.tab_asignacion,
                    self.tab_visualizacion, self.tab_usuarios):
            if tab is not None:
                try:
                    self.gestor.desadjuntar(tab)
                except Exception:
                    pass
        if self._shell is not None:
            self._shell.destroy()
            self._shell = None
        self._secciones = {}
        self._botones_nav = {}
        self.tab_panel = self.tab_registro = self.tab_asignacion = None
        self.tab_visualizacion = self.tab_usuarios = None
        self._seccion_actual = None

    # =============== shell de la aplicación (post-login) ===============
    def _construir_shell(self):
        from vistas.pestaña_registro import RegistroTab
        from vistas.pestaña_asignacion import AsignacionTab
        from vistas.pestaña_visualizacion import VisualizacionTab
        from vistas.panel_admin import PanelAdminTab, UsuariosTab

        sesion = self.sesion
        self._shell = tk.Frame(self, bg=COLOR_FONDO)
        self._shell.pack(fill="both", expand=True)

        # ---------- sidebar institucional ----------
        sidebar = tk.Frame(self._shell, bg=COLOR_PRIMARIO, width=252)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tarjeta_logo = tk.Frame(sidebar, bg=COLOR_SUPERFICIE)
        tarjeta_logo.pack(padx=18, pady=(20, 10), fill="x")
        etiqueta_logo(tarjeta_logo, ancho=170, fondo=COLOR_SUPERFICIE).pack(pady=10, padx=12)

        tk.Label(sidebar, text="SISTEMA HOLGA", font=("Segoe UI", 15, "bold"),
                 fg=COLOR_TEXTO_CLARO, bg=COLOR_PRIMARIO).pack(pady=(4, 0))
        tk.Label(sidebar, text="Gestión de Horarios Académicos",
                 font=("Segoe UI", 9), fg="#aed6f1", bg=COLOR_PRIMARIO).pack(pady=(0, 14))
        tk.Frame(sidebar, bg=COLOR_ACENTO, height=2, width=52).pack(pady=(0, 16))

        # Chip del usuario de la sesión
        chip = tk.Frame(sidebar, bg=COLOR_SECUNDARIO)
        chip.pack(fill="x", padx=16, pady=(0, 18), ipady=6)
        tk.Label(chip, text=sesion.nombre_visible, font=("Segoe UI", 10, "bold"),
                 fg=COLOR_TEXTO_CLARO, bg=COLOR_SECUNDARIO,
                 wraplength=205, justify="left").pack(anchor="w", padx=12, pady=(6, 0))
        tk.Label(chip, text=sesion.rol.upper(), font=("Segoe UI", 8, "bold"),
                 fg="#f5b041", bg=COLOR_SECUNDARIO).pack(anchor="w", padx=12, pady=(0, 6))

        # ---------- área de contenido ----------
        area = tk.Frame(self._shell, bg=COLOR_FONDO)
        area.pack(side="left", fill="both", expand=True)
        area.grid_rowconfigure(1, weight=1)
        area.grid_columnconfigure(0, weight=1)

        encabezado = tk.Frame(area, bg=COLOR_SUPERFICIE,
                              highlightbackground="#d5dbe1", highlightthickness=1)
        encabezado.grid(row=0, column=0, sticky="ew")
        self._lbl_titulo_seccion = tk.Label(encabezado, text="", font=("Segoe UI", 15, "bold"),
                                            fg=COLOR_PRIMARIO, bg=COLOR_SUPERFICIE)
        self._lbl_titulo_seccion.pack(side="left", padx=18, pady=(12, 0))
        self._lbl_subtitulo_seccion = tk.Label(encabezado, text="", font=("Segoe UI", 9),
                                               fg=COLOR_TEXTO_SUAVE, bg=COLOR_SUPERFICIE)
        self._lbl_subtitulo_seccion.pack(side="left", padx=(10, 0), pady=(14, 0))
        self._lbl_estado = tk.Label(encabezado, text="Listo", font=("Segoe UI", 9),
                                    fg=COLOR_TEXTO_SUAVE, bg=COLOR_SUPERFICIE)
        self._lbl_estado.pack(side="right", padx=18, pady=(14, 0))

        contenedor = tk.Frame(area, bg=COLOR_FONDO)
        contenedor.grid(row=1, column=0, sticky="nsew")
        contenedor.grid_rowconfigure(0, weight=1)
        contenedor.grid_columnconfigure(0, weight=1)

        def registrar_seccion(clave, widget):
            widget.grid(row=0, column=0, sticky="nsew")
            widget.configure(style="TFrame") if hasattr(widget, "configure") else None
            self._secciones[clave] = widget
            return widget

        # La visualización existe para todos los roles (filtrada por sesión)
        self.tab_visualizacion = registrar_seccion(
            "horarios", VisualizacionTab(contenedor, self.gestor))
        self.tab_visualizacion.set_sesion(sesion)

        if sesion.es_admin:
            self.tab_panel = registrar_seccion("panel", PanelAdminTab(contenedor, self.gestor))
            self.tab_registro = registrar_seccion(
                "registro", RegistroTab(contenedor, self.gestor, self.servicio_auth))
            self.tab_asignacion = registrar_seccion(
                "asignacion", AsignacionTab(contenedor, self.gestor))
            self.tab_usuarios = registrar_seccion(
                "usuarios", UsuariosTab(contenedor, self.servicio_auth))
            menu = [("panel", "Panel general"), ("registro", "Registrar parámetros"),
                    ("asignacion", "Generar horarios"), ("horarios", "Ver horarios"),
                    ("usuarios", "Usuarios y accesos")]
            primera = "panel"
            alcance = ("Acceso total: registra parámetros, genera horarios,\n"
                       "consulta todo el sistema y administra usuarios.")
        elif sesion.es_docente:
            menu = [("horarios", "Mi horario")]
            primera = "horarios"
            alcance = (f"Consulta personal: solo se muestran las clases de\n"
                       f"{sesion.docente_nombre or sesion.nombre_visible}.")
        else:
            menu = [("horarios", "Horario de mi paralelo")]
            primera = "horarios"
            alcance = (f"Consulta por grupo: solo se muestran las clases del\n"
                       f"Paralelo {sesion.paralelo or '—'}.")

        for clave, texto in menu:
            btn = tk.Button(sidebar, text=f"  {texto}", font=("Segoe UI", 10, "bold"),
                            anchor="w", cursor="hand2", bd=0, padx=14, pady=10,
                            command=lambda c=clave: self.mostrar_seccion(c))
            btn.pack(fill="x", padx=14, pady=2)
            self._botones_nav[clave] = btn

        tk.Label(sidebar, text=alcance, font=("Segoe UI", 8), fg="#85c1e9",
                 bg=COLOR_PRIMARIO, justify="left", wraplength=210).pack(
                     anchor="w", padx=18, pady=(16, 0))

        tk.Button(sidebar, text="  Cerrar sesión", font=("Segoe UI", 10, "bold"),
                  anchor="w", cursor="hand2", bd=0, padx=14, pady=10,
                  bg=COLOR_SECUNDARIO, fg=COLOR_TEXTO_CLARO,
                  activebackground=COLOR_ACENTO, activeforeground=COLOR_TEXTO_CLARO,
                  command=self.cerrar_sesion).pack(side="bottom", fill="x", padx=14, pady=(0, 8))
        tk.Label(sidebar, text="ULEAM · HOLGA v2.0", font=("Segoe UI", 8),
                 fg="#5d7fa3", bg=COLOR_PRIMARIO).pack(side="bottom", pady=(0, 14))

        self.mostrar_seccion(primera)
        self.actualizar("inicial", None)

    def mostrar_seccion(self, clave):
        if clave not in self._secciones:
            return
        self._seccion_actual = clave
        self._secciones[clave].tkraise()
        titulo, subtitulo = _TITULOS.get(clave, ("", ""))
        # Título de horarios según rol
        if clave == "horarios" and self.sesion is not None:
            if self.sesion.es_docente:
                titulo = "Mi horario"
            elif self.sesion.es_estudiante:
                titulo = "Horario de mi paralelo"
            else:
                titulo = "Todos los horarios"
        if self._lbl_titulo_seccion is not None:
            self._lbl_titulo_seccion.config(text=titulo)
            self._lbl_subtitulo_seccion.config(text=subtitulo)
        for nombre, btn in self._botones_nav.items():
            if nombre == clave:
                btn.configure(bg=COLOR_ACENTO, fg=COLOR_TEXTO_CLARO,
                              activebackground="#922b21", activeforeground=COLOR_TEXTO_CLARO)
            else:
                btn.configure(bg=COLOR_PRIMARIO, fg="#d6eaf8",
                              activebackground=COLOR_SECUNDARIO,
                              activeforeground=COLOR_TEXTO_CLARO)

    # --- Patrón Observador ---
    def actualizar(self, evento: str, datos=None):
        """Se ejecuta cuando el gestor notifica un cambio."""
        for tab in (self.tab_panel, self.tab_registro, self.tab_asignacion,
                    self.tab_visualizacion, self.tab_usuarios):
            if tab is not None:
                try:
                    tab.actualizar_listas()
                except Exception:
                    pass
        if self._lbl_estado is not None:
            if evento in ("asignacion_creada", "asignacion_eliminada", "datos_cargados"):
                self._lbl_estado.config(text="Horario actualizado.")
            elif evento == "inicial":
                self._lbl_estado.config(
                    text="Listo. Registre docentes, aulas y franjas para comenzar.")
