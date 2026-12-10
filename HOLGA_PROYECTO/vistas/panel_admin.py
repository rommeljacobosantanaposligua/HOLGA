"""
Panel general del administrador y listado de usuarios.

Solo el administrador ve estas secciones: el panel resumen muestra los
indicadores del sistema y las últimas asignaciones; la vista de usuarios
lista las cuentas de acceso por rol (sin contraseñas).
"""
import tkinter as tk
from tkinter import ttk
from controladores.eventos import Observador
from vistas.componentes import tarjeta_kpi, pintar_filas_alternas
from config import COLOR_PRIMARIO, COLOR_SUPERFICIE, COLOR_TEXTO_SUAVE, COLOR_BORDE


class PanelAdminTab(ttk.Frame, Observador):
    def __init__(self, padre, gestor):
        ttk.Frame.__init__(self, padre)
        Observador.__init__(self)
        self.gestor = gestor
        self.gestor.adjuntar(self)
        self._construir()

    def _construir(self):
        titulo = tk.Label(self, text="Panel general", font=("Segoe UI", 18, "bold"),
                          fg=COLOR_PRIMARIO, bg="#eef1f5")
        titulo.pack(anchor="w", padx=18, pady=(18, 2))
        tk.Label(self, text="Resumen institucional del sistema HOLGA · Universidad Laica Eloy Alfaro de Manabí",
                 font=("Segoe UI", 10), fg=COLOR_TEXTO_SUAVE, bg="#eef1f5").pack(anchor="w", padx=18)

        fila1 = tk.Frame(self, bg="#eef1f5")
        fila1.pack(fill="x", padx=18, pady=(16, 0))
        self.kpi_asig = tarjeta_kpi(fila1, "Horarios asignados", 0, "asignaciones activas")
        self.kpi_asig.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.kpi_doc = tarjeta_kpi(fila1, "Docentes registrados", 0)
        self.kpi_doc.pack(side="left", fill="x", expand=True, padx=8)
        self.kpi_aulas = tarjeta_kpi(fila1, "Aulas registradas", 0)
        self.kpi_aulas.pack(side="left", fill="x", expand=True, padx=8)
        self.kpi_mat = tarjeta_kpi(fila1, "Materias registradas", 0)
        self.kpi_mat.pack(side="left", fill="x", expand=True, padx=(8, 0))

        fila2 = tk.Frame(self, bg="#eef1f5")
        fila2.pack(fill="x", padx=18, pady=(10, 12))
        self.kpi_par = tarjeta_kpi(fila2, "Paralelos registrados", 0)
        self.kpi_par.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.kpi_fran = tarjeta_kpi(fila2, "Franjas horarias", 0)
        self.kpi_fran.pack(side="left", fill="x", expand=True, padx=8)
        self.kpi_est = tarjeta_kpi(fila2, "Estudiantes asignados", 0, "suma por horario")
        self.kpi_est.pack(side="left", fill="x", expand=True, padx=8)
        tarjeta_kpi(fila2, "Acceso", "Total", "administrador").pack(
            side="left", fill="x", expand=True, padx=(8, 0))

        caja = tk.Frame(self, bg=COLOR_SUPERFICIE, highlightbackground=COLOR_BORDE,
                        highlightthickness=1)
        caja.pack(fill="both", expand=True, padx=18, pady=(0, 18))
        tk.Label(caja, text="ÚLTIMAS ASIGNACIONES REGISTRADAS", font=("Segoe UI", 9, "bold"),
                 fg=COLOR_PRIMARIO, bg=COLOR_SUPERFICIE).pack(anchor="w", padx=14, pady=(10, 6))

        columnas = ("docente", "materia", "paralelo", "aula", "franja")
        self.tree = ttk.Treeview(caja, columns=columnas, show="headings", height=8)
        for col, titulo_col, ancho in [("docente", "Docente", 220), ("materia", "Materia", 200),
                                       ("paralelo", "Paralelo", 120), ("aula", "Aula", 170),
                                       ("franja", "Día y horario", 200)]:
            self.tree.heading(col, text=titulo_col)
            self.tree.column(col, width=ancho, anchor="w")
        scroll = ttk.Scrollbar(caja, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(14, 0), pady=(0, 12))
        scroll.pack(side="right", fill="y", padx=(0, 8), pady=(0, 12))

    def actualizar(self, evento, datos=None):
        self.actualizar_listas()

    def actualizar_listas(self):
        asignaciones = self.gestor.obtener_asignaciones()
        self.kpi_asig._lbl_valor.config(text=str(len(asignaciones)))
        self.kpi_doc._lbl_valor.config(text=str(len(self.gestor.obtener_docentes())))
        self.kpi_aulas._lbl_valor.config(text=str(len(self.gestor.obtener_aulas())))
        self.kpi_mat._lbl_valor.config(text=str(len(self.gestor.obtener_materias())))
        self.kpi_par._lbl_valor.config(text=str(len(self.gestor.obtener_paralelos())))
        self.kpi_fran._lbl_valor.config(text=str(len(self.gestor.obtener_franjas())))
        self.kpi_est._lbl_valor.config(
            text=str(sum(a.cantidad_estudiantes or 0 for a in asignaciones)))

        for item in self.tree.get_children():
            self.tree.delete(item)
        for a in asignaciones[-8:]:
            self.tree.insert("", "end", values=(
                a.docente, a.materia or "General", a.paralelo or "N/A",
                a.aula, a.franja or "Sin franja"))
        pintar_filas_alternas(self.tree)


class UsuariosTab(ttk.Frame, Observador):
    """Listado de cuentas de acceso (solo administrador)."""

    def __init__(self, padre, servicio_auth):
        ttk.Frame.__init__(self, padre)
        self.servicio_auth = servicio_auth
        self._construir()

    def _construir(self):
        titulo = tk.Label(self, text="Usuarios y accesos", font=("Segoe UI", 18, "bold"),
                          fg=COLOR_PRIMARIO, bg="#eef1f5")
        titulo.pack(anchor="w", padx=18, pady=(18, 2))
        tk.Label(self, text="Cuentas de inicio de sesión por rol. Al registrar un docente o un paralelo "
                            "desde «Registrar parámetros» se crea su usuario automáticamente.",
                 font=("Segoe UI", 10), fg=COLOR_TEXTO_SUAVE, bg="#eef1f5").pack(anchor="w", padx=18)

        caja = tk.Frame(self, bg=COLOR_SUPERFICIE, highlightbackground=COLOR_BORDE,
                        highlightthickness=1)
        caja.pack(fill="both", expand=True, padx=18, pady=(16, 8))
        columnas = ("usuario", "nombre", "rol", "vinculo")
        self.tree = ttk.Treeview(caja, columns=columnas, show="headings")
        for col, titulo_col, ancho in [("usuario", "Usuario", 220), ("nombre", "Nombre visible", 300),
                                       ("rol", "Tipo de acceso", 180), ("vinculo", "Vinculación / alcance", 300)]:
            self.tree.heading(col, text=titulo_col)
            self.tree.column(col, width=ancho, anchor="w")
        scroll = ttk.Scrollbar(caja, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(14, 0), pady=12)
        scroll.pack(side="right", fill="y", padx=(0, 8), pady=12)

        ttk.Button(self, text="Actualizar lista", command=self.actualizar_listas).pack(
            anchor="w", padx=18, pady=(2, 16))

    def actualizar(self, evento, datos=None):
        self.actualizar_listas()

    def actualizar_listas(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for u in self.servicio_auth.obtener_usuarios():
            self.tree.insert("", "end", values=(u.usuario, u.nombre_visible, u.rol, u.vinculo))
        pintar_filas_alternas(self.tree)
