"""
Sistema de persistencia de memoria con patrón singleton.

Guarda en memory.json:
  - Historial de intercambios
  - Lista de tareas (con prioridad y fecha)
  - Perfil del usuario (nombre, preferencias)
  - Estadísticas de uso por herramienta

El singleton garantiza que agent.py y tools.py compartan siempre
el mismo objeto sin conflictos de escritura.
"""

import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional

from config import (
    MAX_HISTORY_LENGTH, MAX_TASKS, MAX_TASK_DESC_LEN,
    MAX_USER_NAME_LEN, MEMORY_FILE,
    DEFAULT_TEMP_UNIT, DEFAULT_LENGTH_UNIT, DEFAULT_WEIGHT_UNIT,
)

# ── Singleton a nivel de módulo ────────────────────────────────────────────
_instance: Optional["Memory"] = None


class Memory:
    """
    Gestor de memoria persistente.

    Atributos públicos (accesibles desde agent y tools):
      history  : lista de intercambios {user, assistant, timestamp}
      tasks    : lista de tareas {id, description, completed, priority, created_at}
      profile  : dict con datos del usuario {name, preferences, stats}
    """

    def __init__(self) -> None:
        self.history: List[Dict[str, str]] = []
        self.tasks: List[Dict[str, Any]] = []
        self.next_task_id: int = 1
        self.profile: Dict[str, Any] = self._default_profile()
        self._load()

    # ── Perfil por defecto ─────────────────────────────────────────────────
    @staticmethod
    def _default_profile() -> Dict[str, Any]:
        """Devuelve un perfil de usuario vacío con estructura completa."""
        return {
            "name": None,                          # nombre del usuario
            "preferences": {
                "temp_unit":   DEFAULT_TEMP_UNIT,
                "length_unit": DEFAULT_LENGTH_UNIT,
                "weight_unit": DEFAULT_WEIGHT_UNIT,
            },
            "stats": {                             # contadores por herramienta
                "calculate":    0,
                "notes":        0,
                "tasks":        0,
                "convert":      0,
                "analyze":      0,
                "quotes":       0,
                "jokes":        0,
                "total_inputs": 0,
            },
            "last_seen": None,                     # última sesión ISO
            "sessions": 0,                         # número de sesiones totales
        }

    # ── Carga y guardado ───────────────────────────────────────────────────
    def _load(self) -> None:
        """Carga el estado desde memory.json si existe."""
        if not os.path.exists(MEMORY_FILE):
            return
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.history      = data.get("history", [])
            self.tasks        = data.get("tasks", [])
            self.next_task_id = data.get("next_task_id", 1)
            # Fusionar perfil guardado con estructura por defecto
            saved_profile = data.get("profile", {})
            self.profile  = self._merge_profile(saved_profile)
        except (json.JSONDecodeError, IOError):
            pass   # archivo corrupto → empieza en blanco

    def _merge_profile(self, saved: Dict) -> Dict:
        """Combina perfil guardado con estructura por defecto (añade claves nuevas)."""
        default = self._default_profile()
        default["name"] = saved.get("name", None)
        default["last_seen"] = saved.get("last_seen", None)
        default["sessions"]  = saved.get("sessions", 0)
        # preferencias
        for k, v in saved.get("preferences", {}).items():
            if k in default["preferences"]:
                default["preferences"][k] = v
        # estadísticas
        for k, v in saved.get("stats", {}).items():
            if k in default["stats"]:
                default["stats"][k] = v
        return default

    def save(self) -> None:
        """Persiste todo el estado en memory.json."""
        data = {
            "history":      self.history[-MAX_HISTORY_LENGTH:],
            "tasks":        self.tasks,
            "next_task_id": self.next_task_id,
            "profile":      self.profile,
        }
        try:
            with open(MEMORY_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except IOError as e:
            print(f"⚠️  No se pudo guardar la memoria: {e}")

    # ── Historial ──────────────────────────────────────────────────────────
    def add_exchange(self, user_input: str, response: str) -> None:
        """Registra un intercambio con timestamp y actualiza estadísticas."""
        self.history.append({
            "user":      user_input,
            "assistant": response,
            "timestamp": datetime.now().isoformat(timespec="seconds"),
        })
        self.profile["stats"]["total_inputs"] += 1
        self.profile["last_seen"] = datetime.now().isoformat(timespec="seconds")
        self.save()

    def get_history(self, last_n: int = 0) -> List[Dict[str, str]]:
        """Devuelve el historial completo o los últimos n intercambios."""
        if last_n > 0:
            return self.history[-last_n:]
        return self.history

    def clear_history(self) -> None:
        """Elimina el historial de la sesión."""
        self.history = []
        self.save()

    # ── Perfil de usuario ──────────────────────────────────────────────────
    def set_user_name(self, name: str) -> None:
        """Guarda el nombre del usuario (máx. MAX_USER_NAME_LEN caracteres)."""
        self.profile["name"] = name[:MAX_USER_NAME_LEN].strip()
        self.save()

    def get_user_name(self) -> Optional[str]:
        """Devuelve el nombre del usuario o None si no está guardado."""
        return self.profile.get("name")

    def set_preference(self, key: str, value: str) -> bool:
        """
        Actualiza una preferencia del usuario.

        Args:
            key:   Clave (temp_unit, length_unit, weight_unit)
            value: Nuevo valor

        Returns:
            True si la clave existe y se actualizó, False si no.
        """
        if key in self.profile["preferences"]:
            self.profile["preferences"][key] = value
            self.save()
            return True
        return False

    def get_preference(self, key: str) -> Optional[str]:
        """Devuelve el valor de una preferencia o None."""
        return self.profile["preferences"].get(key)

    def increment_stat(self, tool: str) -> None:
        """Incrementa el contador de uso de una herramienta."""
        if tool in self.profile["stats"]:
            self.profile["stats"][tool] += 1
        # No llamamos a save() aquí; se llama en add_exchange()

    def get_stats(self) -> Dict[str, int]:
        """Devuelve las estadísticas de uso."""
        return self.profile["stats"]

    def start_session(self) -> None:
        """Registra el inicio de una nueva sesión."""
        self.profile["sessions"] += 1
        self.save()

    # ── Tareas ─────────────────────────────────────────────────────────────
    def add_task(self, description: str, priority: str = "normal") -> int:
        """
        Agrega una tarea nueva.

        Args:
            description: Texto de la tarea (máx. MAX_TASK_DESC_LEN caracteres)
            priority:    'alta', 'normal' o 'baja'

        Returns:
            ID de la tarea creada.

        Raises:
            ValueError: Si se supera el límite de tareas.
        """
        if len(self.tasks) >= MAX_TASKS:
            raise ValueError(f"Límite de tareas alcanzado ({MAX_TASKS})")

        valid_priorities = {"alta", "normal", "baja"}
        if priority not in valid_priorities:
            priority = "normal"

        task_id = self.next_task_id
        self.next_task_id += 1
        self.tasks.append({
            "id":          task_id,
            "description": description[:MAX_TASK_DESC_LEN],
            "completed":   False,
            "priority":    priority,
            "created_at":  datetime.now().isoformat(timespec="seconds"),
            "done_at":     None,
        })
        self.save()
        return task_id

    def get_tasks(self, only_pending: bool = False) -> List[Dict[str, Any]]:
        """Devuelve todas las tareas o solo las pendientes."""
        if only_pending:
            return [t for t in self.tasks if not t["completed"]]
        return self.tasks

    def complete_task(self, task_id: int) -> bool:
        """Marca tarea como completada. Devuelve True si existía."""
        for task in self.tasks:
            if task["id"] == task_id:
                task["completed"] = True
                task["done_at"]   = datetime.now().isoformat(timespec="seconds")
                self.save()
                return True
        return False

    def delete_task(self, task_id: int) -> bool:
        """Elimina una tarea. Devuelve True si existía."""
        for i, task in enumerate(self.tasks):
            if task["id"] == task_id:
                self.tasks.pop(i)
                self.save()
                return True
        return False

    def get_task_by_id(self, task_id: int) -> Optional[Dict[str, Any]]:
        """Busca una tarea por ID. Devuelve el dict o None."""
        for task in self.tasks:
            if task["id"] == task_id:
                return task
        return None


# ── Acceso singleton ───────────────────────────────────────────────────────
def get_memory() -> Memory:
    """
    Devuelve la instancia única de Memory (patrón singleton).
    Garantiza que agent.py y tools.py compartan siempre el mismo objeto.
    """
    global _instance
    if _instance is None:
        _instance = Memory()
    return _instance
