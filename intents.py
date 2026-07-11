"""
Motor de detección de intención por puntuación.

Cada intención se registra con:
  - keywords : palabras clave (+1 punto cada una)
  - patterns : expresiones regulares (+2 puntos cada match)
  - weight   : multiplicador global del puntaje

detect_intent() devuelve el nombre de la intención con mayor puntaje,
o None si todas quedan en 0.
"""

import re
from typing import Dict, List, Optional

# Registro global de intenciones
_intents: Dict[str, Dict] = {}


# ── Registro ───────────────────────────────────────────────────────────────
def register_intent(
    name: str,
    keywords: Optional[List[str]] = None,
    patterns: Optional[List[str]] = None,
    weight: float = 1.0,
) -> None:
    """
    Registra una intención en el motor.

    Args:
        name:     Identificador único de la intención.
        keywords: Palabras clave que suman 1 punto al encontrarse.
        patterns: Patrones regex que suman 2 puntos al hacer match.
        weight:   Multiplicador aplicado al puntaje total.
    """
    keywords = [kw.lower() for kw in (keywords or [])]
    compiled = []
    for p in (patterns or []):
        try:
            compiled.append(re.compile(p, re.IGNORECASE | re.UNICODE))
        except re.error as e:
            print(f"⚠️  Patrón inválido en '{name}': {e}")

    _intents[name] = {
        "keywords": keywords,
        "patterns": compiled,
        "weight":   weight,
    }


# ── Detección ──────────────────────────────────────────────────────────────
def detect_intent(text: str) -> Optional[str]:
    """
    Calcula el puntaje de cada intención registrada y devuelve la ganadora.

    Args:
        text: Entrada del usuario.

    Returns:
        Nombre de la intención con mayor puntaje, o None si todas quedan en 0.
    """
    if not _intents or not text.strip():
        return None

    text_lower = text.lower()
    scores: Dict[str, float] = {}

    for name, data in _intents.items():
        score = 0.0
        for kw in data["keywords"]:
            if kw in text_lower:
                score += 1.0
        for pattern in data["patterns"]:
            if pattern.search(text):
                score += 2.0
        scores[name] = score * data["weight"]

    best_score = max(scores.values())
    if best_score > 0:
        return max(scores, key=scores.__getitem__)
    return None


# ── Registro de todas las intenciones ─────────────────────────────────────
def register_all_intents() -> None:
    """
    Registra las intenciones del asistente.
    Se llama una sola vez al iniciar el agente.
    """

    # ── Saludo ─────────────────────────────────────────────────────────────
    register_intent(
        "greeting",
        keywords=["hola", "buenas", "buenos días", "buenas tardes",
                  "buenas noches", "qué tal", "cómo estás", "hey", "saludos"],
        patterns=[r"^(hola|hey|buenas?|saludos|qué tal|cómo estás)"],
    )

    # ── Nombre del usuario ─────────────────────────────────────────────────
    register_intent(
        "set_name",
        keywords=["me llamo", "mi nombre es", "soy", "llámame", "puedes llamarme"],
        patterns=[
            r"me llamo\s+\w+",
            r"mi nombre es\s+\w+",
            r"llámame\s+\w+",
            r"puedes llamarme\s+\w+",
            r"^soy\s+\w+",
        ],
        weight=2.0,
    )

    # ── Fecha y hora ───────────────────────────────────────────────────────
    register_intent(
        "datetime",
        keywords=["hora", "fecha", "hoy", "día", "qué día",
                  "qué hora", "cuándo", "actual", "ahora"],
        patterns=[
            r"\b(qué hora|qué fecha|qué día|cuál es la hora|cuál es la fecha)\b",
            r"\b(hora actual|fecha actual|día de hoy)\b",
        ],
    )

    # ── Calculadora ────────────────────────────────────────────────────────
    register_intent(
        "calculate",
        keywords=["calcula", "cuánto es", "cuánto da", "resultado",
                  "operación", "suma", "resta", "multiplica", "divide"],
        patterns=[
            r"^\s*[\d\s+\-*/(). %]+\s*$",
            r"\b(calcula|cuánto (es|da|son)|resultado de|cuánto vale)\b",
        ],
    )

    # ── Guardar nota ───────────────────────────────────────────────────────
    register_intent(
        "save_note",
        keywords=["guarda", "guardar", "nota", "anotación", "apunta", "anota"],
        patterns=[
            r"\b(guarda|anota|apunta)\s*(una\s*)?(nota|anotación)\s*:",
            r"\b(crear|nueva)\s*nota\s*:",
        ],
    )

    # ── Leer nota ──────────────────────────────────────────────────────────
    register_intent(
        "read_note",
        keywords=["lee", "leer", "muestra", "abre", "ver", "nota", "archivo"],
        patterns=[
            r"\b(lee|leer|muestra|abre|ver)\s*(la|una)?\s*nota\s+\S+",
            r"\b(ver|abrir|mostrar)\s+nota\s+\S+",
        ],
    )

    # ── Listar notas ───────────────────────────────────────────────────────
    register_intent(
        "list_notes",
        keywords=["mis notas", "todas las notas", "lista de notas",
                  "ver notas", "notas guardadas", "qué notas"],
        patterns=[
            r"\b(mis|todas\s*(mis|las)?|lista\s*(de\s*)?)\s*notas\b",
            r"\bqué notas (tengo|hay)\b",
        ],
    )

    # ── Eliminar nota ──────────────────────────────────────────────────────
    register_intent(
        "delete_note",
        keywords=["elimina", "borra", "eliminar", "borrar", "quita", "suprime"],
        patterns=[
            r"\b(elimina|borra|quita|suprime|eliminar|borrar)\s*(la|una)?\s*nota\s+\S+",
            r"\bborrar nota\s+\S+",
        ],
    )

    # ── Buscar en notas ────────────────────────────────────────────────────
    register_intent(
        "search_notes",
        keywords=["busca", "buscar", "encuentra", "encontrar", "nota", "busco"],
        patterns=[
            r"\b(busca|buscar|encuentra|busco)\s*(en\s*(las|mis|todas\s*(las|mis))?\s*)?notas?\b",
            r"\b(hay|existe|tengo)\s*una?\s*nota\s*(sobre|de|con)\b",
        ],
        weight=1.5,
    )

    # ── Analizar texto ─────────────────────────────────────────────────────
    register_intent(
        "analyze_text",
        keywords=["analiza", "análisis", "analizar", "estadísticas",
                  "cuántas palabras", "cuántos caracteres"],
        patterns=[
            r"\b(analiza|analizar)\s*(el\s*)?texto\s*:",
            r"\b(estadísticas|análisis)\s*(del|de)\s*texto\b",
        ],
    )

    # ── Convertir unidades ─────────────────────────────────────────────────
    register_intent(
        "convert_units",
        keywords=["convertir", "conversión", "pasar", "cambiar"],
        patterns=[
            r"\b(\d+(?:[.,]\d+)?)\s*(km|mi|mm|cm|m|kg|lb|oz|g|ft|celsius|fahrenheit|kelvin|[kfc])\s+(a|en)\s*(km|mi|mm|cm|m|kg|lb|oz|g|ft|celsius|fahrenheit|kelvin|[kfc])\b",
        ],
        weight=2.0,
    )

    # ── Agregar tarea ──────────────────────────────────────────────────────
    register_intent(
        "add_task",
        keywords=["agrega", "agregar", "añade", "añadir", "nueva tarea",
                  "crear tarea", "apunta la tarea"],
        patterns=[
            r"\b(agrega|añade|crea|apunta)\s*(una\s*)?(nueva\s*)?(tarea|pendiente|to-?do)\s*:",
        ],
    )

    # ── Listar tareas ──────────────────────────────────────────────────────
    register_intent(
        "list_tasks",
        keywords=["mis tareas", "todas las tareas", "lista de tareas",
                  "qué tareas", "pendientes", "to do", "todo"],
        patterns=[
            r"\b(mis|todas\s*(mis|las)?|lista\s*(de\s*)?)\s*tareas\b",
            r"\bqué (tareas|pendientes) (tengo|hay)\b",
            r"\bver (mis\s*)?(tareas|pendientes)\b",
        ],
    )

    # ── Completar tarea ────────────────────────────────────────────────────
    register_intent(
        "complete_task",
        keywords=["completa", "completar", "hecho", "terminé", "listo",
                  "marca", "finaliza", "tarea"],
        patterns=[
            r"\b(completa|termina|marca|finaliza|hecho)\s*(la\s*)?(tarea|pendiente)\s*#?\d+",
            r"\btarea\s*#?\d+\s*(como\s*)?(hecha|completada|terminada|lista)\b",
        ],
    )

    # ── Número aleatorio ───────────────────────────────────────────────────
    register_intent(
        "random_number",
        keywords=["número aleatorio", "número al azar", "elige un número",
                  "dame un número", "número random"],
        patterns=[
            r"\b(número|num\.?)\s*(aleatorio|al\s*azar|random)\b",
            r"\b(dame|elige|genera)\s*un\s*número\b",
            r"\bentre\s+\d+\s+y\s+\d+\b",
        ],
        weight=1.5,
    )

    # ── Chiste ─────────────────────────────────────────────────────────────
    register_intent(
        "joke",
        keywords=["chiste", "broma", "cuéntame algo gracioso",
                  "hazme reír", "algo divertido"],
        patterns=[
            r"\b(cuéntame\s+un?\s*)?(chiste|broma)\b",
            r"\b(hazme|dime\s+algo)\s*(reír|gracioso|divertido)\b",
        ],
    )

    # ── Frase inspiradora ──────────────────────────────────────────────────
    register_intent(
        "quote",
        keywords=["frase", "cita", "motivación", "inspiración",
                  "inspirador", "inspiradora", "motivacional"],
        patterns=[
            r"\b(dame|dime|cuéntame)\s*una?\s*(frase|cita)\b",
            r"\b(algo\s*)?(motivacional|inspirador)\b",
        ],
    )

    # ── Contador de días ───────────────────────────────────────────────────
    register_intent(
        "days_counter",
        keywords=["cuántos días", "días faltan", "días hasta",
                  "días desde", "días para", "días han pasado"],
        patterns=[
            r"\bcuántos\s+días\s+(faltan|hay|quedan|falta)\s+(para|hasta)\b",
            r"\bcuántos\s+días\s+(han\s+pasado|pasaron|llevo)\s+(desde|de)\b",
            r"\b(días\s+para|días\s+hasta|días\s+desde)\b",
        ],
        weight=1.5,
    )

    # ── Generador de contraseña ────────────────────────────────────────────
    register_intent(
        "password",
        keywords=["contraseña", "clave", "password", "genera una contraseña",
                  "crea una contraseña", "contraseña segura"],
        patterns=[
            r"\b(genera|crea|dame)\s*una?\s*(contraseña|clave|password)\b",
            r"\bcontraseña\s*(segura|aleatoria|nueva)?\b",
        ],
        weight=1.5,
    )

    # ── Voltear / invertir texto ───────────────────────────────────────────
    register_intent(
        "reverse_text",
        keywords=["voltea", "voltear", "invierte", "invertir",
                  "al revés", "al reves", "invertido"],
        patterns=[
            r"\b(voltea|invierte|voltear|invertir)\s*(el\s*)?texto\b",
            r"\b(texto|frase|palabra)\s*(al\s*(rev[eé]s|inv[eé]s)|invertid[ao])\b",
        ],
        weight=1.5,
    )

    # ── Calculadora de IMC ─────────────────────────────────────────────────
    register_intent(
        "bmi",
        keywords=["imc", "bmi", "índice de masa corporal",
                  "calcula mi imc", "cuál es mi imc"],
        patterns=[
            r"\b(imc|bmi|índice\s+de\s+masa\s+corporal)\b",
            r"\b(calcula|cuál\s+es)\s*(mi\s*)?(imc|bmi)\b",
        ],
        weight=1.5,
    )

    # ── Estadísticas de uso ────────────────────────────────────────────────
    register_intent(
        "stats",
        keywords=["estadísticas", "mis estadísticas", "cuánto he usado",
                  "uso de aria", "resumen de uso"],
        patterns=[
            r"\b(mis?\s*)?estadísticas\b",
            r"\bcuánto\s+he\s+usado\b",
            r"\bresumen\s+de\s+uso\b",
        ],
    )

    # ── Preferencias del usuario ───────────────────────────────────────────
    register_intent(
        "set_preference",
        keywords=["prefiero", "preferencia", "cambia mi unidad",
                  "usa siempre", "por defecto"],
        patterns=[
            r"\b(prefiero|usa|cambia)\s*(siempre\s*)?(la\s+unidad\s+)?(de\s+)?(temperatura|longitud|peso)\s+(a|en|como)\b",
            r"\bunidad\s+(por\s+defecto|predeterminada)\b",
        ],
        weight=1.5,
    )

    # ── Ayuda ──────────────────────────────────────────────────────────────
    register_intent(
        "help",
        keywords=["ayuda", "ayúdame", "comandos", "qué puedes hacer",
                  "cómo funciona", "manual", "instrucciones"],
        patterns=[
            r"^(ayuda|help|ayúdame)$",
            r"\bqué (puedes|sabes) (hacer|decirme)\b",
        ],
    )

    # ── Despedida ──────────────────────────────────────────────────────────
    register_intent(
        "farewell",
        keywords=["adiós", "hasta luego", "chao", "chau", "nos vemos",
                  "hasta pronto", "bye", "salir", "cerrar"],
        patterns=[
            r"^(adiós|hasta\s*luego|chao|chau|bye|nos\s*vemos|salir?)$",
            r"\b(me\s*voy|hasta\s*(pronto|mañana|la\s*próxima))\b",
        ],
    )
