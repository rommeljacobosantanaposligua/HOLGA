"""
Ventana principal de la aplicación HOLGA.

PATRÓN MVC (Vista): capa de presentación. No contiene lógica de negocio;
solo captura entradas del usuario y muestra resultados.
PATRÓN OBSERVADOR: la ventana se suscribe al gestor para reflejarse ante cambios.
PRINCIPIO SRP: solo se encarga de la presentación y delega la lógica al gestor.
PRINCIPIO DIP: depende del gestor (inyectado), no crea sus propias dependencias.
"""
import tkinter as tk
from tkinter import ttk, messagebox
from config import (ANCHO_VENTANA, ALTO_VENTANA, ANCHO_MINIMO, ALTO_MINIMO,
                    COLOR_PRIMARIO, COLOR_FONDO, COLOR_SUPERFICIE, COLOR_TEXTO,
                    COLOR_TEXTO_CLARO)
from vistas.componentes import aplicar_tema_estilo
from controladores.eventos import Observador


class InterfazHOLGA(tk.Tk, Observador):
    """Ventana principal. Hereda Observador para recibir notificaciones del gestor."""

    def __init__(self, gestor):
        tk.Tk.__init__(self)
        self.gestor = gestor
        self.title("Sistema HOLGA - Gestión de Horarios Académicos")
        self.geometry(f"{ANCHO_VENTANA}x{ALTO_VENTANA}")
        self.minsize(ANCHO_MINIMO, ALTO_MINIMO)
        self.configure(bg=COLOR_FONDO)

        aplicar_tema_estilo(ttk.Style())

        # Suscripción al gestor (patrón Observador)
        self.gestor.adjuntar(self)

        self._construir_interfaz()
        self.actualizar("inicial", None)

    def _construir_interfaz(self):
        contenedor = ttk.Frame(self)
        contenedor.pack(fill="both", expand=True, padx=12, pady=12)

        titulo = tk.Label(contenedor, text="SISTEMA HOLGA - Gestión de Horarios Académicos",
                          font=("Segoe UI", 16, "bold"), fg=COLOR_PRIMARIO, bg=COLOR_FONDO)
        titulo.pack(pady=(0, 12))

        self.notebook = ttk.Notebook(contenedor)
        self.notebook.pack(fill="both", expand=True)

        from vistas.pestaña_registro import RegistroTab
        from vistas.pestaña_asignacion import AsignacionTab
        from vistas.pestaña_visualizacion import VisualizacionTab

        self.tab_registro = RegistroTab(self.notebook, self.gestor)
        self.tab_asignacion = AsignacionTab(self.notebook, self.gestor)
        self.tab_visualizacion = VisualizacionTab(self.notebook, self.gestor)

        self.notebook.add(self.tab_registro, text="   1. Registrar Parámetros   ")
        self.notebook.add(self.tab_asignacion, text="   2. Generar Horarios   ")
        self.notebook.add(self.tab_visualizacion, text="   3. Ver Horarios   ")

        # Barra de estado
        self.lbl_estado = tk.Label(contenedor, text="Listo", bd=1, relief="sunken",
                                   anchor="w", font=("Segoe UI", 9), fg=COLOR_TEXTO,
                                   bg=COLOR_SUPERFICIE)
        self.lbl_estado.pack(fill="x", pady=(8, 0))

    # --- Patrón Observador ---

    def actualizar(self, evento: str, datos=None):
        """Se ejecuta cuando el gestor notifica un cambio."""
        self.tab_registro.actualizar_listas()
        self.tab_asignacion.actualizar_listas()
        self.tab_visualizacion.actualizar_listas()
        if evento in ("asignacion_creada", "datos_cargados"):
            self.lbl_estado.config(text="Horario actualizado.")
        elif evento == "inicial":
            self.lbl_estado.config(text="Listo. Registre docentes, aulas y franjas para comenzar.")
