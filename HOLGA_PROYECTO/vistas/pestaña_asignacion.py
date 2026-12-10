"""
Pestaña para asignar clases y generar horarios.

PATRÓN MVC (Vista): captura la selección de entidades para una asignación.
PRINCIPIO SRP: solo captura y muestra resultados, delega la lógica al gestor.
PRINCIPIO DIP: depende del gestor inyectado.
PATRÓN OBSERVADOR: refresca comboboxes al recibir notificaciones.
"""
import tkinter as tk
from tkinter import ttk, messagebox
from controladores.eventos import Observador


class AsignacionTab(ttk.Frame, Observador):
    def __init__(self, padre, gestor):
        ttk.Frame.__init__(self, padre)
        Observador.__init__(self)
        self.gestor = gestor
        self.gestor.adjuntar(self)
        self.configurar_formulario()

    def configurar_formulario(self):
        frame = ttk.LabelFrame(self, text="Asignar Clase (Generar Horario)")
        frame.pack(pady=12, padx=12, fill="both", expand=True)

        filas = [
            ("Docente:", "combo_docente"),
            ("Aula:", "combo_aula"),
            ("Materia:", "combo_materia"),
            ("Paralelo:", "combo_paralelo"),
            ("Franja:", "combo_franja"),
        ]
        self.combos = {}
        for i, (label, nombre) in enumerate(filas):
            ttk.Label(frame, text=label).grid(row=i, column=0, padx=6, pady=8, sticky="e")
            cb = ttk.Combobox(frame, state="readonly", width=34)
            cb.grid(row=i, column=1, padx=6, pady=8, sticky="w")
            self.combos[nombre] = cb

        ttk.Label(frame, text="Cant. Estudiantes:").grid(row=5, column=0, padx=6, pady=8, sticky="e")
        self.entry_cantidad = ttk.Entry(frame, width=10)
        self.entry_cantidad.grid(row=5, column=1, padx=6, pady=8, sticky="w")

        ttk.Button(frame, text="Asignar Clase", style="Primario.TButton", command=self.ejecutar_asignacion).grid(row=6, column=0, columnspan=2, pady=16)

    # --- Patrón Observador ---

    def actualizar(self, evento, datos=None):
        self.actualizar_listas()

    def actualizar_listas(self):
        docentes = [d.nombre for d in self.gestor.obtener_docentes()]
        aulas = [a.nombre for a in self.gestor.obtener_aulas()]
        materias = [m.nombre for m in self.gestor.obtener_materias()]
        paralelos = [p.nombre for p in self.gestor.obtener_paralelos()]
        franjas = [f"{f.dia} {f.hora_inicio}-{f.hora_fin}" for f in self.gestor.obtener_franjas()]
        self.combos["combo_docente"]["values"] = docentes
        self.combos["combo_aula"]["values"] = aulas
        self.combos["combo_materia"]["values"] = materias
        self.combos["combo_paralelo"]["values"] = paralelos
        self.combos["combo_franja"]["values"] = franjas

    def ejecutar_asignacion(self):
        try:
            docente_nombre = self.combos["combo_docente"].get()
            aula_nombre = self.combos["combo_aula"].get()
            materia_nombre = self.combos["combo_materia"].get()
            paralelo_nombre = self.combos["combo_paralelo"].get()
            franja_str = self.combos["combo_franja"].get()
            cantidad_str = self.entry_cantidad.get().strip()
        except Exception:
            messagebox.showerror("Error", "Complete todos los campos.")
            return

        if not all([docente_nombre, aula_nombre, materia_nombre, paralelo_nombre, franja_str, cantidad_str]):
            messagebox.showerror("Error", "Complete todos los campos requeridos.")
            return

        try:
            cantidad = int(cantidad_str)
        except ValueError:
            messagebox.showerror("Error", "La cantidad de estudiantes debe ser un número válido.")
            return

        docente = self.gestor.obtener_docente_por_nombre(docente_nombre)
        aula = self.gestor.obtener_aula_por_nombre(aula_nombre)
        materia = self.gestor.obtener_materia_por_nombre(materia_nombre)
        paralelo = self.gestor.obtener_paralelo_por_nombre(paralelo_nombre)
        if not all([docente, aula, materia, paralelo]):
            messagebox.showerror("Error", "Seleccione entidades válidas.")
            return

        try:
            dia, tiempo = franja_str.split(" ")
            inicio, fin = tiempo.split("-")
        except ValueError:
            messagebox.showerror("Error", "Formato de franja inválido.")
            return

        franja = self.gestor.obtener_franja_por_clave(dia, inicio, fin)
        if franja is None:
            messagebox.showerror("Error", "Seleccione una franja horaria válida.")
            return

        exito, mensaje = self.gestor.asignar_clase(docente, aula, cantidad, materia, paralelo, franja)
        if exito:
            messagebox.showinfo("Asignación", mensaje)
            self.entry_cantidad.delete(0, tk.END)
        else:
            messagebox.showerror("Conflicto", mensaje)
