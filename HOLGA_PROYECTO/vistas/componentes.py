"""
Componentes y helpers de estilo para la interfaz.

PATRÓN FÁBRICA:
    Centraliza la creación y configuración de widgets con el tema de la app,
    evitando repetir estilo en cada vista.
"""
from tkinter import ttk
from config import (COLOR_PRIMARIO, COLOR_SECUNDARIO, COLOR_ACENTO, COLOR_EXITO,
                    COLOR_PELIGRO, COLOR_ADVERTENCIA, COLOR_FONDO, COLOR_SUPERFICIE,
                    COLOR_TEXTO, COLOR_TEXTO_CLARO, COLOR_BORDE)


def aplicar_tema_estilo(estilo: ttk.Style):
    """Configura el tema visual moderno de toda la aplicación."""
    estilo.theme_use("clam")
    estilo.configure("TFrame", background=COLOR_FONDO)
    estilo.configure("TLabel", background=COLOR_FONDO, foreground=COLOR_TEXTO, font=("Segoe UI", 10))
    estilo.configure("TLabelFrame", background=COLOR_SUPERFICIE, foreground=COLOR_PRIMARIO,
                     font=("Segoe UI", 11, "bold"), bordercolor=COLOR_BORDE,
                     lightcolor=COLOR_BORDE, darkcolor=COLOR_BORDE)
    estilo.configure("TLabelFrame.Label", background=COLOR_SUPERFICIE, foreground=COLOR_PRIMARIO)
    estilo.configure("TButton", font=("Segoe UI", 10, "bold"), padding=6,
                     background=COLOR_SUPERFICIE, foreground=COLOR_TEXTO)
    estilo.map("TButton",
               background=[("active", COLOR_ACENTO), ("!disabled", COLOR_SUPERFICIE)],
               foreground=[("!disabled", COLOR_TEXTO), ("disabled", "#95a5a6")])
    estilo.configure("TCombobox", font=("Segoe UI", 10), padding=4,
                     fieldbackground=COLOR_SUPERFICIE, background=COLOR_SUPERFICIE, foreground=COLOR_TEXTO)
    estilo.configure("TEntry", font=("Segoe UI", 10), padding=4,
                     fieldbackground=COLOR_SUPERFICIE, foreground=COLOR_TEXTO)
    estilo.configure("Treeview", font=("Consolas", 10), rowheight=24,
                     background=COLOR_SUPERFICIE, fieldbackground=COLOR_SUPERFICIE, foreground=COLOR_TEXTO,
                     bordercolor=COLOR_BORDE)
    estilo.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                     background=COLOR_PRIMARIO, foreground=COLOR_TEXTO_CLARO, bordercolor=COLOR_BORDE)
    estilo.map("Treeview.Heading", background=[("active", COLOR_SECUNDARIO)])
