"""
Pestaña para registrar los parámetros base (docentes, aulas, materias, franjas, paralelos).

PATRÓN MVC (Vista): formulario de captura de datos.
PRINCIPIO SRP: solo captura datos y pide al gestor que los registre.
PRINCIPIO DIP: depende del gestor inyectado.
PATRÓN OBSERVADOR: se actualiza al recibir notificaciones.
"""
import tkinter as tk
from tkinter import ttk, messagebox
from controladores.eventos import Observador


class RegistroTab(ttk.Frame, Observador):
    def __init__(self, padre, gestor, servicio_auth=None):
        ttk.Frame.__init__(self, padre)
        Observador.__init__(self)
        self.gestor = gestor
        self.servicio_auth = servicio_auth
        self.gestor.adjuntar(self)
        self.configurar_formulario()

    def configurar_formulario(self):
        frame = ttk.LabelFrame(self, text="Ingreso de Datos Base")
        frame.pack(pady=12, padx=12, fill="both", expand=True)

        # Docente
        ttk.Label(frame, text="Docente:").grid(row=0, column=0, padx=6, pady=6, sticky="e")
        self.entry_docente_nombre = ttk.Entry(frame, width=28)
        self.entry_docente_nombre.grid(row=0, column=1, padx=6, pady=6, sticky="w")
        ttk.Label(frame, text="Horas disp.:").grid(row=0, column=2, padx=6, pady=6, sticky="e")
        self.entry_docente_horas = ttk.Entry(frame, width=8)
        self.entry_docente_horas.grid(row=0, column=3, padx=6, pady=6, sticky="w")
        ttk.Button(frame, text="Agregar Docente", command=self.agregar_docente).grid(row=0, column=4, padx=8)

        # Aula
        ttk.Label(frame, text="Aula:").grid(row=1, column=0, padx=6, pady=6, sticky="e")
        self.entry_aula_nombre = ttk.Entry(frame, width=28)
        self.entry_aula_nombre.grid(row=1, column=1, padx=6, pady=6, sticky="w")
        ttk.Label(frame, text="Capacidad:").grid(row=1, column=2, padx=6, pady=6, sticky="e")
        self.entry_aula_cap = ttk.Entry(frame, width=8)
        self.entry_aula_cap.grid(row=1, column=3, padx=6, pady=6, sticky="w")
        ttk.Button(frame, text="Agregar Aula", command=self.agregar_aula).grid(row=1, column=4, padx=8)

        # Materia
        ttk.Label(frame, text="Materia:").grid(row=2, column=0, padx=6, pady=6, sticky="e")
        self.entry_materia_nombre = ttk.Entry(frame, width=28)
        self.entry_materia_nombre.grid(row=2, column=1, padx=6, pady=6, sticky="w")
        ttk.Label(frame, text="Carga H:").grid(row=2, column=2, padx=6, pady=6, sticky="e")
        self.entry_materia_horas = ttk.Entry(frame, width=8)
        self.entry_materia_horas.grid(row=2, column=3, padx=6, pady=6, sticky="w")
        ttk.Button(frame, text="Agregar Materia", command=self.agregar_materia).grid(row=2, column=4, padx=8)

        # Franja
        ttk.Label(frame, text="Día:").grid(row=3, column=0, padx=6, pady=6, sticky="e")
        self.entry_franja_dia = ttk.Entry(frame, width=14)
        self.entry_franja_dia.grid(row=3, column=1, padx=6, pady=6, sticky="w")
        ttk.Label(frame, text="Inicio:").grid(row=3, column=2, padx=6, pady=6, sticky="e")
        self.entry_franja_inicio = ttk.Entry(frame, width=10)
        self.entry_franja_inicio.grid(row=3, column=3, padx=6, pady=6, sticky="w")
        ttk.Label(frame, text="Fin:").grid(row=3, column=4, padx=6, pady=6, sticky="e")
        self.entry_franja_fin = ttk.Entry(frame, width=10)
        self.entry_franja_fin.grid(row=3, column=5, padx=6, pady=6, sticky="w")
        ttk.Button(frame, text="Agregar Franja", command=self.agregar_franja).grid(row=3, column=6, padx=8)

        # Paralelo
        ttk.Label(frame, text="Paralelo:").grid(row=4, column=0, padx=6, pady=6, sticky="e")
        self.entry_paralelo_nombre = ttk.Entry(frame, width=28)
        self.entry_paralelo_nombre.grid(row=4, column=1, padx=6, pady=6, sticky="w")
        ttk.Button(frame, text="Agregar Paralelo", command=self.agregar_paralelo).grid(row=4, column=4, padx=8)

        ttk.Button(frame, text="Guardar en JSON", command=self.guardar_datos).grid(row=5, column=0, columnspan=7, pady=16)

    # --- Patrón Observador ---

    def actualizar(self, evento, datos=None):
        self.actualizar_listas()

    def actualizar_listas(self):
        # Las listas de combobox se gestionan en la pestaña de asignación.
        pass

    def _obtener_entero(self, entrada, campo):
        try:
            return int(entrada.get())
        except ValueError:
            messagebox.showerror("Error", f"{campo} debe ser un número entero.")
            return None

    def agregar_docente(self):
        nombre = self.entry_docente_nombre.get().strip()
        horas = self._obtener_entero(self.entry_docente_horas, "Horas")
        if not nombre or horas is None:
            return
        try:
            exito, msg = self.gestor.registrar_docente(nombre, horas)
            if exito:
                if self.servicio_auth is not None:
                    msg += "\n" + self.servicio_auth.asegurar_usuario_docente(nombre)
                messagebox.showinfo("Éxito", msg)
                self.entry_docente_nombre.delete(0, tk.END)
                self.entry_docente_horas.delete(0, tk.END)
            else:
                messagebox.showerror("Error", msg)
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def agregar_aula(self):
        nombre = self.entry_aula_nombre.get().strip()
        cap = self._obtener_entero(self.entry_aula_cap, "Capacidad")
        if not nombre or cap is None:
            return
        try:
            exito, msg = self.gestor.registrar_aula(nombre, cap)
            if exito:
                messagebox.showinfo("Éxito", msg)
                self.entry_aula_nombre.delete(0, tk.END)
                self.entry_aula_cap.delete(0, tk.END)
            else:
                messagebox.showerror("Error", msg)
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def agregar_materia(self):
        nombre = self.entry_materia_nombre.get().strip()
        horas = self._obtener_entero(self.entry_materia_horas, "Carga horaria")
        if not nombre or horas is None:
            return
        try:
            exito, msg = self.gestor.registrar_materia(nombre, horas)
            if exito:
                messagebox.showinfo("Éxito", msg)
                self.entry_materia_nombre.delete(0, tk.END)
                self.entry_materia_horas.delete(0, tk.END)
            else:
                messagebox.showerror("Error", msg)
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def agregar_franja(self):
        dia = self.entry_franja_dia.get().strip()
        inicio = self.entry_franja_inicio.get().strip()
        fin = self.entry_franja_fin.get().strip()
        if not (dia and inicio and fin):
            messagebox.showerror("Error", "Complete todos los campos de la franja.")
            return
        exito, msg = self.gestor.registrar_franja(dia, inicio, fin)
        if exito:
            messagebox.showinfo("Éxito", msg)
            self.entry_franja_dia.delete(0, tk.END)
            self.entry_franja_inicio.delete(0, tk.END)
            self.entry_franja_fin.delete(0, tk.END)
        else:
            messagebox.showerror("Error", msg)

    def agregar_paralelo(self):
        nombre = self.entry_paralelo_nombre.get().strip()
        if not nombre:
            messagebox.showerror("Error", "Ingrese un nombre para el paralelo.")
            return
        exito, msg = self.gestor.registrar_paralelo(nombre)
        if exito:
            if self.servicio_auth is not None:
                msg += "\n" + self.servicio_auth.asegurar_usuario_estudiante(nombre)
            messagebox.showinfo("Éxito", msg)
            self.entry_paralelo_nombre.delete(0, tk.END)
        else:
            messagebox.showerror("Error", msg)

    def guardar_datos(self):
        try:
            self.gestor.guardar()
            messagebox.showinfo("Guardado", "Datos guardados correctamente en JSON.")
        except OSError as e:
            messagebox.showerror("Error", f"No se pudo guardar: {e}")
