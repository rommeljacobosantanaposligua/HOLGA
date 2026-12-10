"""
Configuración centralizada de la aplicación HOLGA.
Paleta institucional formal (azul marino ULEAM + rojo institucional),
dimensiones y ruta del logo.
"""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RUTA_LOGO_PROYECTO = os.path.join(BASE_DIR, "assets", "logo_uleam.png")
RUTA_LOGO_ORIGINAL = r"C:\Users\Romme\Downloads\LOGO-ULEAM.png"


def obtener_ruta_logo() -> str:
    """Prefiere la copia del proyecto; si no existe, usa la ruta original."""
    if os.path.exists(RUTA_LOGO_PROYECTO):
        return RUTA_LOGO_PROYECTO
    return RUTA_LOGO_ORIGINAL


# --- Paleta institucional ---
COLOR_PRIMARIO = "#0f2a44"       # Azul marino institucional
COLOR_SECUNDARIO = "#1b3a5c"     # Azul marino claro
COLOR_ACENTO = "#b03a2e"         # Rojo institucional ULEAM
COLOR_ACENTO_HOVER = "#922b21"
COLOR_EXITO = "#1e8449"
COLOR_PELIGRO = "#b03a2e"
COLOR_ADVERTENCIA = "#ca6f1e"
COLOR_FONDO = "#eef1f5"          # Gris azulado claro
COLOR_SUPERFICIE = "#ffffff"
COLOR_SUPERFICIE_ALT = "#f7f9fb"
COLOR_TEXTO = "#1c2833"
COLOR_TEXTO_SUAVE = "#5d6d7e"
COLOR_TEXTO_CLARO = "#ffffff"
COLOR_BORDE = "#d5dbe1"
COLOR_SIDEBAR = "#0f2a44"
COLOR_SIDEBAR_ACTIVO = "#1b3a5c"

# --- Dimensiones ---
ANCHO_VENTANA = 1240
ALTO_VENTANA = 780
ANCHO_MINIMO = 1020
ALTO_MINIMO = 660
ANCHO_LOGIN = 1080
ALTO_LOGIN = 700

# --- Mensajes ---
MSG_EXITO_ASIGNAR = "Clase asignada correctamente."
MSG_ERROR_CAPACIDAD = "Capacidad del aula insuficiente para la cantidad de estudiantes."
MSG_ERROR_CONFLICTO = "Conflicto de horario: el docente o el aula ya están ocupados en esta franja."
MSG_ERROR_CAMPOS = "Por favor complete todos los campos requeridos."
MSG_ERROR_NUMERO = "Ingrese un valor numérico válido."
MSG_ERROR_SELECCION = "Seleccione una opción válida en todos los campos."
MSG_GUARDADO = "Datos guardados correctamente en JSON."
MSG_CARGADO = "Datos cargados correctamente desde JSON."
MSG_NO_DATOS = "No hay datos registrados."
