"""
Vista de horarios según el rol de la sesión.

- Administrador: ve TODAS las asignaciones, con buscador, filtros y acciones
  de gestión (eliminar asignación, guardar JSON).
- Docente: ve únicamente las asignaciones de su usuario vinculado.
- Estudiante: ve únicamente las asignaciones de su paralelo.

La vista no contiene lógica de negocio: pide los datos al gestor (filtrados
por rol vía ``set_sesion``) y los presenta en tabla con resumen superior.
"""
import tkinter as tk
from tkinter import ttk, messagebox
from controladores.eventos import Observador
from vistas.componentes import tarjeta_kpi, pintar_filas_alternas
from config import (COLOR_PRIMARIO, COLOR_SUPERFICIE, COLOR_TEXTO_SUAVE,
                    COLOR_BORDE)


class VisualizacionTab(ttk.Frame, Observador):
    def __init__(self, padre, gestor):
        ttk.Frame.__init__(self, padre)
        Observador.__init__(self)
        self.gestor = gestor
        self._sesion = None
        self._asignaciones_visibles = []   # DTOs en el orden mostrado (para eliminar)
        self.gestor.adjuntar(self)
        self._construir()

    # ---------- construcción ----------
    def _construir(self):
        self.configure(style="TFrame")

        encabezado = tk.Frame(self, bg=COLOR_SUPERFICIE, highlightbackground=COLOR_BORDE,
                              highlightthickness=1, bd=0)
        encabezado.pack(fill="x", padx=18, pady=(18, 0), ipady=12)
        self.lbl_titulo = tk.Label(encabezado, text="Horarios", font=("Segoe UI", 17, "bold"),
                                   fg=COLOR_PRIMARIO, bg=COLOR_SUPERFICIE)
        self.lbl_titulo.pack(side="left", padx=16)
        self.lbl_subtitulo = tk.Label(encabezado, text="", font=("Segoe UI", 10),
                                      fg=COLOR_TEXTO_SUAVE, bg=COLOR_SUPERFICIE)
        self.lbl_subtitulo.pack(side="left", padx=(8, 0))

        # Buscador (solo visible/funcional según rol; el admin filtra libremente)
        buscador = tk.Frame(encabezado, bg=COLOR_SUPERFICIE)
        buscador.pack(side="right", padx=16)
        tk.Label(buscador, text="Buscar:", font=("Segoe UI", 9, "bold"),
                 fg=COLOR_TEXTO_SUAVE, bg=COLOR_SUPERFICIE).pack(side="left", padx=(0, 6))
        self.entry_buscar = ttk.Entry(buscador, width=26)
        self.entry_buscar.pack(side="left")
        self.entry_buscar.bind("<KeyRelease>", lambda _e: self.actualizar_listas())

        # Indicadores
        fila_kpi = tk.Frame(self, bg="#eef1f5")
        fila_kpi.pack(fill="x", padx=18, pady=(12, 0))
        self.kpi_total = tarjeta_kpi(fila_kpi, "Horarios visibles", 0, "según su sesión")
        self.kpi_total.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.kpi_docentes = tarjeta_kpi(fila_kpi, "Docentes", 0)
        self.kpi_docentes.pack(side="left", fill="x", expand=True, padx=8)
        self.kpi_aulas = tarjeta_kpi(fila_kpi, "Aulas ocupadas", 0)
        self.kpi_aulas.pack(side="left", fill="x", expand=True, padx=8)
        self.kpi_estudiantes = tarjeta_kpi(fila_kpi, "Estudiantes", 0, "total asignado")
        self.kpi_estudiantes.pack(side="left", fill="x", expand=True, padx=(8, 0))

        # Tabla
        contenedor = tk.Frame(self, bg=COLOR_SUPERFICIE, highlightbackground=COLOR_BORDE,
                              highlightthickness=1)
        contenedor.pack(fill="both", expand=True, padx=18, pady=12)
        contenedor.grid_columnconfigure(0, weight=1)
        contenedor.grid_rowconfigure(0, weight=1)

        columnas = ("docente", "materia", "paralelo", "aula", "franja", "cantidad")
        self.tree = ttk.Treeview(contenedor, columns=columnas, show="headings",
                                 selectmode="browse", height=12)
        encabezados = {"docente": "Docente", "materia": "Materia", "paralelo": "Paralelo",
                       "aula": "Aula", "franja": "Día y horario", "cantidad": "Estudiantes"}
        anchos = {"docente": 210, "materia": 200, "paralelo": 120, "aula": 160,
                  "franja": 190, "cantidad": 110}
        for col in columnas:
            self.tree.heading(col, text=encabezados[col])
            self.tree.column(col, width=anchos[col], anchor="w" if col != "cantidad" else "center")
        scroll_y = ttk.Scrollbar(contenedor, orient="vertical", command=self.tree.yview)
        scroll_x = ttk.Scrollbar(contenedor, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")
        self.tree.bind("<<TreeviewSelect>>", lambda _e: self._mostrar_detalle())

        # Detalle de la fila seleccionada
        self.lbl_detalle = tk.Label(self, text="Seleccione una fila para ver el detalle.",
                                    font=("Segoe UI", 9), fg=COLOR_TEXTO_SUAVE,
                                    bg="#eef1f5", anchor="w")
        self.lbl_detalle.pack(fill="x", padx=18, pady=(0, 6))

        # Acciones (eliminar/guardar solo se habilitan al administrador)
        acciones = tk.Frame(self, bg="#eef1f5")
        acciones.pack(fill="x", padx=18, pady=(0, 16))
        ttk.Button(acciones, text="Actualizar", command=self.actualizar_listas).pack(side="left", padx=(0, 8))
        self.btn_guardar = ttk.Button(acciones, text="Guardar JSON", command=self.guardar)
        self.btn_guardar.pack(side="left", padx=8)
        self.btn_eliminar = ttk.Button(acciones, text="Eliminar asignación seleccionada",
                                       command=self.eliminar_seleccionada)
        self.btn_eliminar.pack(side="left", padx=8)
        self.lbl_vacio = tk.Label(acciones, text="", font=("Segoe UI", 9, "italic"),
                                  fg=COLOR_TEXTO_SUAVE, bg="#eef1f5")
        self.lbl_vacio.pack(side="left", padx=10)

    # ---------- sesión / filtrado por rol ----------
    def set_sesion(self, sesion):
        self._sesion = sesion
        if sesion is None or sesion.es_admin:
            self.lbl_titulo.config(text="Todos los horarios")
            self.lbl_subtitulo.config(text="Vista del administrador · acceso completo")
            self.btn_guardar.config(state="normal")
            self.btn_eliminar.config(state="normal")
        elif sesion.es_docente:
            self.lbl_titulo.config(text="Mi horario")
            self.lbl_subtitulo.config(
                text=f"Docente: {sesion.docente_nombre or sesion.nombre_visible} "
                     f"· solo se muestran sus clases")
            self.btn_guardar.config(state="disabled")
            self.btn_eliminar.config(state="disabled")
        elif sesion.es_estudiante:
            self.lbl_titulo.config(text="Horario de mi paralelo")
            self.lbl_subtitulo.config(
                text=f"Paralelo: {sesion.paralelo or '—'} · solo se muestran sus clases")
            self.btn_guardar.config(state="disabled")
            self.btn_eliminar.config(state="disabled")
        self.actualizar_listas()

    def _asignaciones_segun_rol(self):
        sesion = self._sesion
        if sesion is None or sesion.es_admin:
            return list(self.gestor.obtener_asignaciones())
        if sesion.es_docente:
            return self.gestor.obtener_asignaciones_por_docente(sesion.docente_nombre or "")
        if sesion.es_estudiante:
            return self.gestor.obtener_asignaciones_por_paralelo(sesion.paralelo or "")
        return []

    # --- Patrón Observador ---
    def actualizar(self, evento, datos=None):
        self.actualizar_listas()

    def actualizar_listas(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        texto = (self.entry_buscar.get() or "").strip().lower()
        todas = self._asignaciones_segun_rol()
        visibles = [a for a in todas
                    if not texto or texto in a.detalle.lower()] if texto else todas
        self._asignaciones_visibles = visibles

        for a in visibles:
            self.tree.insert("", "end", values=(
                a.docente, a.materia or "General", a.paralelo or "N/A",
                a.aula, a.franja or "Sin franja", a.cantidad_estudiantes))
        pintar_filas_alternas(self.tree)

        self.kpi_total._lbl_valor.config(text=str(len(visibles)))
        self.kpi_docentes._lbl_valor.config(
            text=str(len({a.docente for a in visibles})))
        self.kpi_aulas._lbl_valor.config(
            text=str(len({a.aula for a in visibles})))
        self.kpi_estudiantes._lbl_valor.config(
            text=str(sum(a.cantidad_estudiantes or 0 for a in visibles)))

        if not visibles:
            if self._sesion and self._sesion.es_docente:
                msg = "Aún no tiene clases asignadas. Su horario aparecerá aquí cuando el administrador lo registre."
            elif self._sesion and self._sesion.es_estudiante:
                msg = "Aún no hay horarios para su paralelo."
            else:
                msg = "No hay horarios registrados. Regístrelos desde «Generar horarios»."
            self.lbl_vacio.config(text=msg)
        else:
            self.lbl_vacio.config(text="")
        self.lbl_detalle.config(text="Seleccione una fila para ver el detalle.")

    def _mostrar_detalle(self):
        sel = self.tree.selection()
        if not sel:
            return
        idx = self.tree.index(sel[0])
        if 0 <= idx < len(self._asignaciones_visibles):
            self.lbl_detalle.config(
                text=self._asignaciones_visibles[idx].detalle)

    # ---------- acciones admin ----------
    def eliminar_seleccionada(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Sin selección", "Seleccione primero una asignación de la tabla.")
            return
        idx_visible = self.tree.index(sel[0])
        if not (0 <= idx_visible < len(self._asignaciones_visibles)):
            return
        dto = self._asignaciones_visibles[idx_visible]
        # Índice real en la lista global del gestor (la búsqueda puede filtrar)
        global_idx = None
        for i, a in enumerate(self.gestor.obtener_asignaciones()):
            if a.detalle == dto.detalle:
                global_idx = i
                break
        if global_idx is None:
            messagebox.showerror("Error", "No se pudo ubicar la asignación seleccionada.")
            return
        if not messagebox.askyesno("Confirmar eliminación",
                                   f"¿Eliminar esta asignación?\n\n{dto.detalle}"):
            return
        if self.gestor.eliminar_asignacion(global_idx):
            messagebox.showinfo("Eliminada", "La asignación fue eliminada correctamente.")
        else:
            messagebox.showerror("Error", "No se pudo eliminar la asignación.")

    def guardar(self):
        try:
            self.gestor.guardar()
            messagebox.showinfo("Guardado", "Datos guardados correctamente en JSON.")
        except OSError as e:
            messagebox.showerror("Error", f"No se pudo guardar: {e}")
