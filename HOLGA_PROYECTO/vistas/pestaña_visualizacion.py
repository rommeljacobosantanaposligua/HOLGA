"""
Pestaña para visualizar los horarios asignados en una tabla.

PATRÓN MVC (Vista): presentación de datos en tabla (Treeview).
PRINCIPIO SRP: solo muestra los datos que le proporciona el gestor.
PRINCIPIO DIP: depende del gestor inyectado.
PATRÓN OBSERVADOR: refresca la tabla al recibir notificaciones.
"""
import tkinter as tk
from tkinter import ttk
from controladores.eventos import Observador


class VisualizacionTab(ttk.Frame, Observador):
    def __init__(self, padre, gestor):
        ttk.Frame.__init__(self, padre)
        Observador.__init__(self)
        self.gestor = gestor
        self.gestor.adjuntar(self)
        self.configurar_tabla()

    def configurar_tabla(self):
        contenedor = ttk.Frame(self)
        contenedor.pack(fill="both", expand=True, padx=10, pady=10)

        columnas = ("docente", "materia", "paralelo", "aula", "franja", "cantidad", "detalle")
        self.tree = ttk.Treeview(contenedor, columns=columnas, show="headings", selectmode="browse")
        encabezados = {
            "docente": "Docente",
            "materia": "Materia",
            "paralelo": "Paralelo",
            "aula": "Aula",
            "franja": "Franja Horaria",
            "cantidad": "Estudiantes",
            "detalle": "Detalle",
        }
        anchos = {"docente": 140, "materia": 150, "paralelo": 110, "aula": 130,
                  "franja": 150, "cantidad": 90, "detalle": 300}
        for col in columnas:
            self.tree.heading(col, text=encabezados[col])
            self.tree.column(col, width=anchos[col], anchor="w")

        scroll_y = ttk.Scrollbar(contenedor, orient="vertical", command=self.tree.yview)
        scroll_x = ttk.Scrollbar(contenedor, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")
        contenedor.grid_rowconfigure(0, weight=1)
        contenedor.grid_columnconfigure(0, weight=1)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill="x", padx=10, pady=6)
        ttk.Button(btn_frame, text="🔄 Actualizar", command=self.actualizar_listas).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="💾 Guardar JSON", command=self.guardar).pack(side="left", padx=4)

    # --- Patrón Observador ---

    def actualizar(self, evento, datos=None):
        self.actualizar_listas()

    def actualizar_listas(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        asignaciones = self.gestor.obtener_asignaciones()
        if not asignaciones:
            return
        for a in asignaciones:
            franja_txt = a.franja if a.franja else "Sin franja"
            self.tree.insert("", "end", values=(
                a.docente, a.materia or "General", a.paralelo or "N/A",
                a.aula, franja_txt, a.cantidad_estudiantes, a.detalle
            ))

    def guardar(self):
        self.gestor.guardar()
