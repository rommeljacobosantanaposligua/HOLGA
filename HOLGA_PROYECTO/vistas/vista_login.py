"""
Pantalla de inicio de sesión de HOLGA.

Diseño formal institucional en dos paneles: identidad ULEAM a la izquierda
y tarjeta de acceso a la derecha. El usuario elige el tipo de acceso
(Administrador / Docente / Estudiante) y la vista delega la validación
al ServicioAutenticacion; al ingresar entrega la Sesion a la ventana principal.
"""
import tkinter as tk
from tkinter import ttk

from config import (COLOR_PRIMARIO, COLOR_SECUNDARIO, COLOR_ACENTO,
                    COLOR_SUPERFICIE, COLOR_TEXTO, COLOR_TEXTO_SUAVE,
                    COLOR_TEXTO_CLARO, COLOR_BORDE)
from controladores.autenticacion import (
    ROL_ADMINISTRADOR, ROL_DOCENTE, ROL_ESTUDIANTE,
)
from vistas.componentes import etiqueta_logo

_TIPOS_ACCESO = [
    (ROL_ADMINISTRADOR, "Administrador", "Acceso total al sistema"),
    (ROL_DOCENTE, "Docente", "Ver mi horario asignado"),
    (ROL_ESTUDIANTE, "Estudiante", "Ver horario de mi paralelo"),
]

_CREDS_DEMO = (
    "Administrador:  admin  /  admin123\n"
    "Docente:  docente  /  docente123   (Jarold Ormaza)\n"
    "Estudiante:  estudiante  /  estudiante123   (Paralelo A)"
)


class PantallaLogin(tk.Frame):
    def __init__(self, padre, servicio_auth, nombres_docentes, nombres_paralelos, al_ingresar):
        super().__init__(padre, bg=COLOR_SUPERFICIE)
        self.servicio_auth = servicio_auth
        self._nombres_docentes = nombres_docentes      # callables -> listas actuales
        self._nombres_paralelos = nombres_paralelos
        self.al_ingresar = al_ingresar
        self.rol_seleccionado = tk.StringVar(value=ROL_ADMINISTRADOR)
        self._botones_rol = {}
        self._construir()

    # ---------- construcción ----------
    def _construir(self):
        self.columnconfigure(0, weight=5)
        self.columnconfigure(1, weight=6)
        self.rowconfigure(0, weight=1)

        self._panel_institucional()
        self._panel_acceso()

    def _panel_institucional(self):
        panel = tk.Frame(self, bg=COLOR_PRIMARIO)
        panel.grid(row=0, column=0, sticky="nsew")

        # Tarjeta blanca con el logo ULEAM
        tarjeta_logo = tk.Frame(panel, bg=COLOR_SUPERFICIE)
        tarjeta_logo.pack(pady=(64, 22), padx=54, fill="x")
        logo = etiqueta_logo(tarjeta_logo, ancho=270, fondo=COLOR_SUPERFICIE)
        logo.pack(pady=16, padx=20)

        tk.Label(panel, text="SISTEMA HOLGA", font=("Segoe UI", 26, "bold"),
                 fg=COLOR_TEXTO_CLARO, bg=COLOR_PRIMARIO).pack(padx=40)
        tk.Label(panel, text="Gestión de Horarios Académicos",
                 font=("Segoe UI", 13), fg="#aed6f1", bg=COLOR_PRIMARIO).pack(pady=(2, 18), padx=40)

        franja = tk.Frame(panel, bg=COLOR_ACENTO, height=3, width=64)
        franja.pack(pady=(0, 18))
        franja.pack_propagate(False)

        tk.Label(panel,
                 text="Universidad Laica Eloy Alfaro de Manabí\n"
                      "Plataforma institucional para la planificación y\n"
                      "consulta de horarios académicos.",
                 font=("Segoe UI", 10), fg="#d6eaf8", bg=COLOR_PRIMARIO,
                 justify="center").pack(padx=54)

        tk.Label(panel, text="Acceso restringido al personal y estudiantes autorizados.",
                 font=("Segoe UI", 8, "italic"), fg="#85c1e9",
                 bg=COLOR_PRIMARIO).pack(side="bottom", pady=22, padx=40)

    def _panel_acceso(self):
        panel = tk.Frame(self, bg=COLOR_SUPERFICIE)
        panel.grid(row=0, column=1, sticky="nsew")
        panel.columnconfigure(0, weight=1)

        contenido = tk.Frame(panel, bg=COLOR_SUPERFICIE)
        contenido.pack(fill="both", expand=True, padx=64, pady=48)

        tk.Label(contenido, text="Iniciar sesión", font=("Segoe UI", 24, "bold"),
                 fg=COLOR_PRIMARIO, bg=COLOR_SUPERFICIE).pack(anchor="w")
        tk.Label(contenido, text="Seleccione el tipo de acceso e ingrese sus credenciales.",
                 font=("Segoe UI", 10), fg=COLOR_TEXTO_SUAVE,
                 bg=COLOR_SUPERFICIE).pack(anchor="w", pady=(2, 20))

        tk.Label(contenido, text="TIPO DE ACCESO", font=("Segoe UI", 9, "bold"),
                 fg=COLOR_TEXTO_SUAVE, bg=COLOR_SUPERFICIE).pack(anchor="w", pady=(0, 8))
        fila_roles = tk.Frame(contenido, bg=COLOR_SUPERFICIE)
        fila_roles.pack(fill="x", pady=(0, 22))
        for i, (rol, titulo, detalle) in enumerate(_TIPOS_ACCESO):
            fila_roles.columnconfigure(i, weight=1)
            btn = tk.Button(
                fila_roles, text=f"{titulo}\n{detalle}", font=("Segoe UI", 9, "bold"),
                justify="center", cursor="hand2", bd=1, relief="solid",
                highlightthickness=1, padx=6, pady=10,
                command=lambda r=rol: self.seleccionar_rol(r))
            btn.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 4, 0))
            self._botones_rol[rol] = btn
        self.seleccionar_rol(self.rol_seleccionado.get())

        tk.Label(contenido, text="Usuario", font=("Segoe UI", 10, "bold"),
                 fg=COLOR_TEXTO, bg=COLOR_SUPERFICIE).pack(anchor="w")
        self.entry_usuario = tk.Entry(
            contenido, font=("Segoe UI", 11), bd=1, relief="solid",
            highlightbackground=COLOR_BORDE, highlightcolor=COLOR_SECUNDARIO,
            highlightthickness=1)
        self.entry_usuario.pack(fill="x", pady=(4, 14), ipady=6)
        self.entry_usuario.focus_set()

        tk.Label(contenido, text="Contraseña", font=("Segoe UI", 10, "bold"),
                 fg=COLOR_TEXTO, bg=COLOR_SUPERFICIE).pack(anchor="w")
        fila_clave = tk.Frame(contenido, bg=COLOR_SUPERFICIE)
        fila_clave.pack(fill="x", pady=(4, 6))
        self.entry_clave = tk.Entry(
            fila_clave, font=("Segoe UI", 11), bd=1, relief="solid", show="•",
            highlightbackground=COLOR_BORDE, highlightcolor=COLOR_SECUNDARIO,
            highlightthickness=1)
        self.entry_clave.pack(side="left", fill="x", expand=True, ipady=6)
        self.btn_mostrar = tk.Button(
            fila_clave, text="Mostrar", font=("Segoe UI", 9, "bold"), cursor="hand2",
            fg=COLOR_PRIMARIO, bg=COLOR_SUPERFICIE, bd=1, relief="solid",
            highlightbackground=COLOR_BORDE, command=self._alternar_clave)
        self.btn_mostrar.pack(side="left", padx=(8, 0), ipady=4)

        self.lbl_error = tk.Label(contenido, text="", font=("Segoe UI", 9),
                                  fg=COLOR_ACENTO, bg=COLOR_SUPERFICIE,
                                  justify="left", anchor="w")
        self.lbl_error.pack(fill="x", pady=(2, 10))

        ttk.Button(contenido, text="Ingresar al sistema  →", style="Primario.TButton",
                   command=self.intentar_ingresar).pack(fill="x", ipady=2)

        # Ayuda de credenciales demo
        caja = tk.Frame(contenido, bg="#eef2f7", bd=1, relief="solid",
                        highlightbackground=COLOR_BORDE, highlightthickness=1)
        caja.pack(fill="x", side="bottom", pady=(18, 0))
        tk.Label(caja, text="CUENTAS DEMOSTRACIÓN", font=("Segoe UI", 8, "bold"),
                 fg=COLOR_PRIMARIO, bg="#eef2f7").pack(anchor="w", padx=12, pady=(8, 2))
        tk.Label(caja, text=_CREDS_DEMO, font=("Consolas", 9), fg=COLOR_TEXTO,
                 bg="#eef2f7", justify="left").pack(anchor="w", padx=12, pady=(0, 8))

        # Enter inicia sesión desde cualquier campo
        self.entry_usuario.bind("<Return>", lambda _e: self.intentar_ingresar())
        self.entry_clave.bind("<Return>", lambda _e: self.intentar_ingresar())

    # ---------- comportamiento ----------
    def seleccionar_rol(self, rol: str):
        self.rol_seleccionado.set(rol)
        for nombre, btn in self._botones_rol.items():
            if nombre == rol:
                btn.configure(bg=COLOR_PRIMARIO, fg=COLOR_TEXTO_CLARO,
                              activebackground=COLOR_SECUNDARIO,
                              activeforeground=COLOR_TEXTO_CLARO,
                              highlightbackground=COLOR_PRIMARIO)
            else:
                btn.configure(bg=COLOR_SUPERFICIE, fg=COLOR_PRIMARIO,
                              activebackground="#eaf0f6",
                              activeforeground=COLOR_PRIMARIO,
                              highlightbackground=COLOR_BORDE)
        if hasattr(self, "lbl_error"):
            self.lbl_error.config(text="")
        if hasattr(self, "entry_usuario"):
            self.entry_usuario.focus_set()

    def _alternar_clave(self):
        if self.entry_clave.cget("show"):
            self.entry_clave.config(show="")
            self.btn_mostrar.config(text="Ocultar")
        else:
            self.entry_clave.config(show="•")
            self.btn_mostrar.config(text="Mostrar")

    def intentar_ingresar(self):
        resultado = self.servicio_auth.autenticar(
            rol=self.rol_seleccionado.get(),
            usuario=self.entry_usuario.get(),
            clave=self.entry_clave.get(),
            nombres_docentes=self._nombres_docentes() if callable(self._nombres_docentes) else [],
            nombres_paralelos=self._nombres_paralelos() if callable(self._nombres_paralelos) else [],
        )
        if not resultado.ok:
            self.lbl_error.config(text=f"⚠  {resultado.mensaje}")
            self.entry_clave.delete(0, tk.END)
            self.entry_clave.focus_set()
            return
        self.al_ingresar(resultado.sesion)
