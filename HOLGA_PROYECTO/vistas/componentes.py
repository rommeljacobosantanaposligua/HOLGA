"""
Componentes y helpers de estilo para la interfaz moderna/formal.

Centraliza el tema ttk (botones primarios, tarjetas, tablas con filas
alternas) y la carga del logo ULEAM con Pillow cuando está disponible,
con respaldo a tk.PhotoImage (subsample) si Pillow no está instalado.
"""
import os
import tkinter as tk
from tkinter import ttk

from config import (
    COLOR_PRIMARIO, COLOR_SECUNDARIO, COLOR_ACENTO, COLOR_ACENTO_HOVER,
    COLOR_FONDO, COLOR_SUPERFICIE, COLOR_SUPERFICIE_ALT, COLOR_TEXTO,
    COLOR_TEXTO_SUAVE, COLOR_TEXTO_CLARO, COLOR_BORDE, obtener_ruta_logo,
)


def aplicar_tema_estilo(estilo: ttk.Style):
    """Configura el tema visual institucional de toda la aplicación."""
    estilo.theme_use("clam")

    estilo.configure("TFrame", background=COLOR_FONDO)
    estilo.configure("Superficie.TFrame", background=COLOR_SUPERFICIE)
    estilo.configure("Sidebar.TFrame", background=COLOR_PRIMARIO)

    estilo.configure("TLabel", background=COLOR_FONDO, foreground=COLOR_TEXTO,
                     font=("Segoe UI", 10))
    estilo.configure("Superficie.TLabel", background=COLOR_SUPERFICIE,
                     foreground=COLOR_TEXTO, font=("Segoe UI", 10))
    estilo.configure("Suave.TLabel", background=COLOR_SUPERFICIE,
                     foreground=COLOR_TEXTO_SUAVE, font=("Segoe UI", 9))
    estilo.configure("Sidebar.TLabel", background=COLOR_PRIMARIO,
                     foreground=COLOR_TEXTO_CLARO, font=("Segoe UI", 10))

    estilo.configure("TLabelFrame", background=COLOR_SUPERFICIE,
                     foreground=COLOR_PRIMARIO, font=("Segoe UI", 11, "bold"),
                     bordercolor=COLOR_BORDE, lightcolor=COLOR_BORDE,
                     darkcolor=COLOR_BORDE, relief="solid", borderwidth=1)
    estilo.configure("TLabelFrame.Label", background=COLOR_SUPERFICIE,
                     foreground=COLOR_PRIMARIO)

    estilo.configure("TButton", font=("Segoe UI", 10, "bold"), padding=(14, 7),
                     background=COLOR_SUPERFICIE, foreground=COLOR_PRIMARIO,
                     bordercolor=COLOR_BORDE, focusthickness=0)
    estilo.map("TButton",
               background=[("active", "#eaf0f6"), ("!disabled", COLOR_SUPERFICIE)],
               foreground=[("!disabled", COLOR_PRIMARIO), ("disabled", "#95a5a6")])

    estilo.configure("Primario.TButton", font=("Segoe UI", 11, "bold"),
                     padding=(16, 9), background=COLOR_ACENTO,
                     foreground=COLOR_TEXTO_CLARO, bordercolor=COLOR_ACENTO)
    estilo.map("Primario.TButton",
               background=[("active", COLOR_ACENTO_HOVER), ("!disabled", COLOR_ACENTO)],
               foreground=[("!disabled", COLOR_TEXTO_CLARO), ("disabled", "#f2f3f4")])

    estilo.configure("Sidebar.TButton", font=("Segoe UI", 10, "bold"),
                     padding=(14, 9), background=COLOR_PRIMARIO,
                     foreground="#d6eaf8", bordercolor=COLOR_PRIMARIO,
                     anchor="w")
    estilo.map("Sidebar.TButton",
               background=[("active", COLOR_SECUNDARIO), ("!disabled", COLOR_PRIMARIO)],
               foreground=[("active", COLOR_TEXTO_CLARO), ("!disabled", "#d6eaf8")])

    estilo.configure("SidebarActivo.TButton", font=("Segoe UI", 10, "bold"),
                     padding=(14, 9), background=COLOR_ACENTO,
                     foreground=COLOR_TEXTO_CLARO, bordercolor=COLOR_ACENTO,
                     anchor="w")
    estilo.map("SidebarActivo.TButton",
               background=[("active", COLOR_ACENTO_HOVER), ("!disabled", COLOR_ACENTO)],
               foreground=[("!disabled", COLOR_TEXTO_CLARO)])

    estilo.configure("TCombobox", font=("Segoe UI", 10), padding=5,
                     fieldbackground=COLOR_SUPERFICIE, background=COLOR_SUPERFICIE,
                     foreground=COLOR_TEXTO)
    estilo.configure("TEntry", font=("Segoe UI", 10), padding=6,
                     fieldbackground=COLOR_SUPERFICIE, foreground=COLOR_TEXTO)

    estilo.configure("Treeview", font=("Segoe UI", 10), rowheight=28,
                     background=COLOR_SUPERFICIE,
                     fieldbackground=COLOR_SUPERFICIE, foreground=COLOR_TEXTO,
                     bordercolor=COLOR_BORDE)
    estilo.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                     background=COLOR_PRIMARIO, foreground=COLOR_TEXTO_CLARO,
                     bordercolor=COLOR_BORDE, padding=(8, 6))
    estilo.map("Treeview.Heading", background=[("active", COLOR_SECUNDARIO)])
    estilo.map("Treeview", background=[("selected", "#d6eaf8")],
               foreground=[("selected", COLOR_PRIMARIO)])


def cargar_logo(ancho: int = 260):
    """
    Devuelve una imagen del logo ULEAM escalada a `ancho` px (alto proporcional).
    Usa Pillow/ImageTk si está disponible; si no, tk.PhotoImage con subsample.
    Retorna None si el archivo no existe (la vista mostrará texto institucional).
    """
    ruta = obtener_ruta_logo()
    if not ruta or not os.path.exists(ruta):
        return None
    try:
        from PIL import Image, ImageTk
        with Image.open(ruta) as im:
            im = im.convert("RGBA")
            alto = max(1, round(im.height * ancho / im.width))
            im = im.resize((ancho, alto), Image.LANCZOS)
            return ImageTk.PhotoImage(im)
    except Exception:
        try:
            foto = tk.PhotoImage(file=ruta)
            # subsample entero aproximando el ancho deseado
            factor = max(1, foto.width() // max(1, ancho))
            if factor > 1:
                foto = foto.subsample(factor, factor)
            return foto
        except Exception:
            return None


def etiqueta_logo(padre, ancho: int = 260, fondo=None):
    """Label con el logo; guarda la referencia para evitar recolección."""
    foto = cargar_logo(ancho)
    if foto is None:
        lbl = tk.Label(padre, text="ULEAM", font=("Segoe UI", 22, "bold"),
                       fg=COLOR_PRIMARIO, bg=fondo or COLOR_SUPERFICIE)
        return lbl
    lbl = tk.Label(padre, image=foto, bg=fondo or COLOR_SUPERFICIE,
                   bd=0, highlightthickness=0)
    lbl.image = foto  # referencia permanente
    return lbl


def tarjeta_kpi(padre, titulo: str, valor, detalle: str = ""):
    """Tarjeta blanca de indicador (KPI) para paneles de resumen."""
    marco = tk.Frame(padre, bg=COLOR_SUPERFICIE, bd=1, relief="solid",
                     highlightbackground=COLOR_BORDE, highlightthickness=1)
    tk.Label(marco, text=titulo.upper(), font=("Segoe UI", 8, "bold"),
             fg=COLOR_TEXTO_SUAVE, bg=COLOR_SUPERFICIE).pack(padx=14, pady=(10, 0), anchor="w")
    lbl_valor = tk.Label(marco, text=str(valor), font=("Segoe UI", 24, "bold"),
                         fg=COLOR_PRIMARIO, bg=COLOR_SUPERFICIE)
    lbl_valor.pack(padx=14, pady=(0, 0), anchor="w")
    if detalle:
        tk.Label(marco, text=detalle, font=("Segoe UI", 9),
                 fg=COLOR_TEXTO_SUAVE, bg=COLOR_SUPERFICIE).pack(padx=14, pady=(0, 10), anchor="w")
    else:
        tk.Frame(marco, height=10, bg=COLOR_SUPERFICIE).pack()
    marco._lbl_valor = lbl_valor
    return marco


def pintar_filas_alternas(tree: ttk.Treeview):
    """Aplica colores alternos a las filas ya insertadas en el Treeview."""
    tree.tag_configure("par", background=COLOR_SUPERFICIE)
    tree.tag_configure("impar", background=COLOR_SUPERFICIE_ALT)
    for i, item in enumerate(tree.get_children()):
        tree.item(item, tags=("par" if i % 2 == 0 else "impar",))
