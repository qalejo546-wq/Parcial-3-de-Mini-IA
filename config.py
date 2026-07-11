"""
Configuración centralizada para Aria.
Define rutas, nombre del asistente, constantes y límites del sistema.
"""

import os

# ── Identidad ──────────────────────────────────────────────────────────────
ASSISTANT_NAME = "Aria"
ASSISTANT_VERSION = "2.0"
ASSISTANT_LANG = "es"   # idioma principal

# ── Rutas de datos ─────────────────────────────────────────────────────────
NOTES_DIR    = "notes"
MEMORY_FILE  = "memory.json"
LOG_FILE     = "aria.log"

# Crear carpeta de notas al importar
os.makedirs(NOTES_DIR, exist_ok=True)

# ── Límites operativos ─────────────────────────────────────────────────────
MAX_HISTORY_LENGTH   = 100    # intercambios guardados en memoria
MAX_TASKS            = 200    # tareas máximas simultáneas
MAX_NOTE_SIZE        = 10_000 # caracteres por nota
MAX_READ_CHARS       = 3_000  # caracteres al leer un archivo
MAX_ANALYSIS_CHARS   = 3_000  # caracteres para analizar texto
MAX_USER_NAME_LEN    = 40     # longitud máxima del nombre de usuario
MAX_TASK_DESC_LEN    = 200    # longitud máxima de descripción de tarea

# ── Preferencias por defecto ───────────────────────────────────────────────
DEFAULT_TEMP_UNIT    = "c"    # celsius
DEFAULT_LENGTH_UNIT  = "m"    # metros
DEFAULT_WEIGHT_UNIT  = "kg"   # kilogramos
