"""
Herramientas disponibles para el agente Aria.

Cada función:
  - Tiene una única responsabilidad
  - Usa type hints completos
  - Maneja errores con try/except sin lanzar excepciones hacia afuera
  - Devuelve siempre un str listo para imprimir

Herramientas disponibles (18):
  1.  get_current_datetime()
  2.  calculate(expression)
  3.  save_note(content, filename)
  4.  read_text_file(file_path)
  5.  list_notes()
  6.  delete_note(filename)
  7.  search_notes(keyword)          ← NUEVA
  8.  analyze_text(text)
  9.  convert_units(value, from_unit, to_unit)
  10. add_task(description, priority)
  11. list_tasks()
  12. complete_task(task_id)
  13. random_quote()
  14. random_number(min_val, max_val) ← NUEVA
  15. tell_joke()                     ← NUEVA
  16. days_counter(target_date, mode) ← NUEVA
  17. generate_password(length, use_symbols) ← NUEVA
  18. reverse_text(text)              ← NUEVA
  19. calculate_bmi(weight_kg, height_m)  ← NUEVA
  20. get_usage_stats()               ← NUEVA
"""

import os
import re
import random
import string
from datetime import date, datetime
from typing import Optional

from config import (
    NOTES_DIR, MAX_NOTE_SIZE, MAX_READ_CHARS, MAX_ANALYSIS_CHARS,
)
from memory import get_memory


# ══════════════════════════════════════════════════════════════════════════════
# 1. FECHA Y HORA
# ══════════════════════════════════════════════════════════════════════════════
def get_current_datetime() -> str:
    """Devuelve la fecha y hora actual en español, con día de la semana."""
    now = datetime.now()
    months = {
        1: "enero", 2: "febrero", 3: "marzo", 4: "abril",
        5: "mayo", 6: "junio", 7: "julio", 8: "agosto",
        9: "septiembre", 10: "octubre", 11: "noviembre", 12: "diciembre",
    }
    weekdays = {
        0: "Lunes", 1: "Martes", 2: "Miércoles", 3: "Jueves",
        4: "Viernes", 5: "Sábado", 6: "Domingo",
    }
    day_name  = weekdays[now.weekday()]
    month_str = months[now.month]
    return (
        f"📅 {day_name}, {now.day} de {month_str} de {now.year} "
        f"— 🕐 {now.strftime('%H:%M')}"
    )


# ══════════════════════════════════════════════════════════════════════════════
# 2. CALCULADORA
# ══════════════════════════════════════════════════════════════════════════════
def calculate(expression: str) -> str:
    """
    Evalúa una expresión matemática con caracteres permitidos.
    Solo acepta: 0-9 + - * / ( ) . % y espacios.
    """
    try:
        expression = expression.strip()
        if not expression:
            return "❌ La expresión está vacía."

        allowed = set("0123456789+-*/(). %")
        bad = [c for c in expression if c not in allowed]
        if bad:
            return f"❌ Caracteres no permitidos: {', '.join(repr(c) for c in set(bad))}"

        result = eval(expression, {"__builtins__": {}})   # builtins desactivados

        if isinstance(result, float):
            if result.is_integer():
                return f"✅ {expression} = {int(result)}"
            return f"✅ {expression} = {round(result, 4)}"
        return f"✅ {expression} = {result}"

    except ZeroDivisionError:
        return "❌ Error: División por cero."
    except Exception as e:
        return f"❌ No pude calcular eso: {e}"


# ══════════════════════════════════════════════════════════════════════════════
# 3. GUARDAR NOTA
# ══════════════════════════════════════════════════════════════════════════════
def save_note(content: str, filename: str = "") -> str:
    """
    Guarda una nota en notes/ con timestamp automático.

    Args:
        content:  Texto a guardar.
        filename: Nombre de archivo opcional (se genera si se omite).
    """
    try:
        content = content.strip()
        if not content:
            return "❌ El contenido de la nota está vacío."
        if len(content) > MAX_NOTE_SIZE:
            return (
                f"❌ La nota es demasiado larga "
                f"({len(content)}/{MAX_NOTE_SIZE} caracteres)."
            )

        if not filename:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"nota_{ts}.txt"

        # Sanitizar nombre
        filename = re.sub(r'[<>:"|?*\\/]', "", filename)
        if not filename.endswith(".txt"):
            filename += ".txt"

        filepath = os.path.join(NOTES_DIR, filename)
        header   = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}]\n"

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(header + content)

        get_memory().increment_stat("notes")
        return f"✅ Nota guardada como **{filename}**"

    except IOError as e:
        return f"❌ No se pudo guardar la nota: {e}"


# ══════════════════════════════════════════════════════════════════════════════
# 4. LEER ARCHIVO / NOTA
# ══════════════════════════════════════════════════════════════════════════════
def read_text_file(file_path: str) -> str:
    """
    Lee un archivo de texto buscando en la ruta exacta y en notes/.
    Trunca el contenido a MAX_READ_CHARS si es necesario.
    """
    try:
        # Prevenir directory traversal
        if ".." in file_path or file_path.startswith("/"):
            return "❌ Ruta no permitida."

        candidates = [file_path, os.path.join(NOTES_DIR, file_path)]

        for path in candidates:
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()
                total = len(content)
                truncated = content[:MAX_READ_CHARS]
                suffix = (
                    f"\n\n… ({total - MAX_READ_CHARS} caracteres más)"
                    if total > MAX_READ_CHARS else ""
                )
                return f"📖 **{os.path.basename(path)}**\n\n{truncated}{suffix}"

        return f"❌ Archivo no encontrado: {file_path}"

    except UnicodeDecodeError:
        return "❌ El archivo no es texto UTF-8 válido."
    except IOError as e:
        return f"❌ Error leyendo el archivo: {e}"


# ══════════════════════════════════════════════════════════════════════════════
# 5. LISTAR NOTAS
# ══════════════════════════════════════════════════════════════════════════════
def list_notes() -> str:
    """Lista todos los archivos .txt en notes/ ordenados por fecha (reciente primero)."""
    try:
        if not os.path.exists(NOTES_DIR):
            return "📝 No tienes notas guardadas aún."

        files = [f for f in os.listdir(NOTES_DIR) if f.endswith(".txt")]
        if not files:
            return "📝 No tienes notas guardadas aún."

        # Ordenar por fecha de modificación (más reciente primero)
        files.sort(
            key=lambda f: os.path.getmtime(os.path.join(NOTES_DIR, f)),
            reverse=True,
        )

        lines = [f"📝 Tus notas ({len(files)}):"]
        for i, name in enumerate(files[:100], 1):
            size = os.path.getsize(os.path.join(NOTES_DIR, name))
            lines.append(f"  {i:>3}. {name}  ({size} bytes)")

        if len(files) > 100:
            lines.append(f"\n  … y {len(files) - 100} notas más.")

        return "\n".join(lines)

    except IOError as e:
        return f"❌ Error al listar notas: {e}"


# ══════════════════════════════════════════════════════════════════════════════
# 6. ELIMINAR NOTA
# ══════════════════════════════════════════════════════════════════════════════
def delete_note(filename: str) -> str:
    """Elimina un archivo de nota de la carpeta notes/."""
    try:
        if ".." in filename or filename.startswith("/"):
            return "❌ Ruta no permitida."

        filepath = os.path.join(NOTES_DIR, filename)
        if not os.path.exists(filepath):
            return f"❌ Nota no encontrada: **{filename}**"

        size = os.path.getsize(filepath)
        os.remove(filepath)
        return f"✅ Nota eliminada: **{filename}** ({size} bytes)"

    except IOError as e:
        return f"❌ No se pudo eliminar la nota: {e}"


# ══════════════════════════════════════════════════════════════════════════════
# 7. BUSCAR EN NOTAS  ← NUEVA
# ══════════════════════════════════════════════════════════════════════════════
def search_notes(keyword: str) -> str:
    """
    Busca una palabra clave en el contenido de todas las notas.

    Args:
        keyword: Texto a buscar (case-insensitive).

    Returns:
        Lista de notas que contienen la palabra y la línea donde aparece.
    """
    try:
        keyword = keyword.strip()
        if not keyword:
            return "❌ Escribe una palabra para buscar."

        if not os.path.exists(NOTES_DIR):
            return "📝 No tienes notas guardadas aún."

        files = [f for f in os.listdir(NOTES_DIR) if f.endswith(".txt")]
        if not files:
            return "📝 No tienes notas guardadas aún."

        results = []
        kw_lower = keyword.lower()

        for name in sorted(files):
            path = os.path.join(NOTES_DIR, name)
            try:
                with open(path, "r", encoding="utf-8") as f:
                    lines = f.readlines()
                for i, line in enumerate(lines, 1):
                    if kw_lower in line.lower():
                        snippet = line.strip()[:80]
                        results.append(f"  📄 {name}  línea {i}: …{snippet}…")
            except (IOError, UnicodeDecodeError):
                continue

        if not results:
            return f"🔍 No encontré notas con «{keyword}»."

        header = f"🔍 Resultados para «{keyword}» ({len(results)} coincidencia(s)):"
        return header + "\n" + "\n".join(results)

    except Exception as e:
        return f"❌ Error buscando notas: {e}"


# ══════════════════════════════════════════════════════════════════════════════
# 8. ANALIZAR TEXTO
# ══════════════════════════════════════════════════════════════════════════════
def analyze_text(text: str) -> str:
    """
    Analiza estadísticas de un texto: caracteres, palabras, oraciones
    y palabra más frecuente.
    """
    try:
        text = text.strip()
        if not text:
            return "❌ El texto está vacío."

        truncated = False
        if len(text) > MAX_ANALYSIS_CHARS:
            text = text[:MAX_ANALYSIS_CHARS]
            truncated = True

        char_count = len(text)
        words      = text.split()
        word_count = len(words)
        # Contar oraciones aproximadas (. ! ?)
        sentences  = len(re.findall(r"[.!?]+", text)) or 1

        # Frecuencia de palabras (sin puntuación, minúsculas)
        freq: dict = {}
        for w in words:
            clean = re.sub(r"[^\w]", "", w).lower()
            if clean:
                freq[clean] = freq.get(clean, 0) + 1

        if freq:
            top_word  = max(freq, key=freq.__getitem__)
            top_count = freq[top_word]
        else:
            top_word, top_count = "—", 0

        # Promedio de palabras por oración
        avg_words = round(word_count / sentences, 1)

        suffix = " (análisis de los primeros 3000 caracteres)" if truncated else ""
        get_memory().increment_stat("analyze")

        return (
            f"📊 Análisis de texto{suffix}:\n"
            f"  • Caracteres   : {char_count}\n"
            f"  • Palabras     : {word_count}\n"
            f"  • Oraciones    : {sentences}\n"
            f"  • Palabras/oración : {avg_words}\n"
            f"  • Más frecuente: «{top_word}» ({top_count}x)"
        )

    except Exception as e:
        return f"❌ Error al analizar texto: {e}"


# ══════════════════════════════════════════════════════════════════════════════
# 9. CONVERTIR UNIDADES
# ══════════════════════════════════════════════════════════════════════════════
def convert_units(value: float, from_unit: str, to_unit: str) -> str:
    """
    Convierte entre unidades de longitud, peso y temperatura.

    Longitud : km m cm mm mi ft
    Peso     : kg g lb oz
    Temp.    : c f k  (también acepta: celsius fahrenheit kelvin)
    """
    try:
        from_unit = from_unit.lower().strip()
        to_unit   = to_unit.lower().strip()

        # Normalizar nombres largos
        aliases = {
            "celsius": "c", "fahrenheit": "f", "kelvin": "k",
            "metros": "m", "kilómetros": "km", "millas": "mi",
            "pies": "ft", "centímetros": "cm", "milímetros": "mm",
            "kilogramos": "kg", "gramos": "g", "libras": "lb", "onzas": "oz",
        }
        from_unit = aliases.get(from_unit, from_unit)
        to_unit   = aliases.get(to_unit, to_unit)

        # Factores a unidad base
        LENGTH = {"km": 1000, "m": 1, "cm": 0.01, "mm": 0.001,
                  "mi": 1609.34, "ft": 0.3048}
        WEIGHT = {"kg": 1000, "g": 1, "lb": 453.592, "oz": 28.3495}
        TEMP   = {"c", "f", "k"}

        def _fmt(v: float) -> str:
            if isinstance(v, float) and v.is_integer():
                return str(int(v))
            return str(round(v, 4))

        if from_unit in LENGTH and to_unit in LENGTH:
            result = value * LENGTH[from_unit] / LENGTH[to_unit]
            get_memory().increment_stat("convert")
            return f"✅ {value} {from_unit} = {_fmt(result)} {to_unit}"

        if from_unit in WEIGHT and to_unit in WEIGHT:
            result = value * WEIGHT[from_unit] / WEIGHT[to_unit]
            get_memory().increment_stat("convert")
            return f"✅ {value} {from_unit} = {_fmt(result)} {to_unit}"

        if from_unit in TEMP and to_unit in TEMP:
            # → Celsius como base
            if from_unit == "c":
                celsius = value
            elif from_unit == "f":
                celsius = (value - 32) * 5 / 9
            else:
                celsius = value - 273.15

            # Celsius → destino
            if to_unit == "c":
                result = celsius
            elif to_unit == "f":
                result = celsius * 9 / 5 + 32
            else:
                result = celsius + 273.15

            get_memory().increment_stat("convert")
            return f"✅ {value} {from_unit} = {round(result, 2)} {to_unit}"

        # Detectar cruce de categorías
        cat = {}
        for u in LENGTH: cat[u] = "longitud"
        for u in WEIGHT: cat[u] = "peso"
        for u in TEMP:   cat[u] = "temperatura"

        c1 = cat.get(from_unit, "desconocida")
        c2 = cat.get(to_unit,   "desconocida")

        if c1 == "desconocida" or c2 == "desconocida":
            all_units = list(LENGTH) + list(WEIGHT) + list(TEMP)
            return (
                f"❌ Unidad no reconocida. "
                f"Unidades válidas: {', '.join(all_units)}"
            )
        return f"❌ No se puede convertir {c1} a {c2}."

    except ValueError:
        return "❌ Valor numérico inválido."
    except Exception as e:
        return f"❌ Error en la conversión: {e}"


# ══════════════════════════════════════════════════════════════════════════════
# 10. AGREGAR TAREA
# ══════════════════════════════════════════════════════════════════════════════
def add_task(description: str, priority: str = "normal") -> str:
    """
    Agrega una tarea nueva con prioridad opcional.

    Args:
        description: Texto de la tarea.
        priority:    'alta', 'normal' o 'baja'.
    """
    try:
        description = description.strip()
        if not description:
            return "❌ La descripción de la tarea está vacía."

        mem = get_memory()
        task_id = mem.add_task(description, priority)
        mem.increment_stat("tasks")

        icons = {"alta": "🔴", "normal": "🟡", "baja": "🟢"}
        icon  = icons.get(priority, "🟡")
        return f"✅ Tarea {icon} #{task_id} agregada: {description}"

    except ValueError as e:
        return f"❌ {e}"
    except Exception as e:
        return f"❌ Error al agregar la tarea: {e}"


# ══════════════════════════════════════════════════════════════════════════════
# 11. LISTAR TAREAS
# ══════════════════════════════════════════════════════════════════════════════
def list_tasks() -> str:
    """Lista todas las tareas separando pendientes de completadas."""
    try:
        mem   = get_memory()
        tasks = mem.get_tasks()

        if not tasks:
            return "📋 No tienes tareas aún.\n💡 Usa «Agrega la tarea: [descripción]» para crear una."

        pending   = [t for t in tasks if not t["completed"]]
        completed = [t for t in tasks if t["completed"]]

        icons = {"alta": "🔴", "normal": "🟡", "baja": "🟢"}
        lines = ["📋 Tus tareas:\n"]

        if pending:
            lines.append("  PENDIENTES:")
            for t in pending:
                icon = icons.get(t.get("priority", "normal"), "🟡")
                lines.append(f"  ⭕ {icon} #{t['id']}: {t['description']}")

        if completed:
            if pending:
                lines.append("")
            lines.append("  COMPLETADAS:")
            for t in completed:
                lines.append(f"  ✅ #{t['id']}: {t['description']}")

        lines.append(
            f"\n  Pendientes: {len(pending)} | "
            f"Completadas: {len(completed)} | "
            f"Total: {len(tasks)}"
        )
        return "\n".join(lines)

    except Exception as e:
        return f"❌ Error al listar tareas: {e}"


# ══════════════════════════════════════════════════════════════════════════════
# 12. COMPLETAR TAREA
# ══════════════════════════════════════════════════════════════════════════════
def complete_task(task_id: int) -> str:
    """Marca una tarea como completada. Idempotente si ya estaba completada."""
    try:
        mem  = get_memory()
        task = mem.get_task_by_id(task_id)

        if not task:
            ids = [str(t["id"]) for t in mem.get_tasks()]
            hint = f"  IDs disponibles: {', '.join(ids)}" if ids else "  No hay tareas."
            return f"❌ No existe la tarea #{task_id}.\n{hint}"

        if task["completed"]:
            return f"ℹ️  La tarea #{task_id} ya estaba completada: «{task['description']}»"

        mem.complete_task(task_id)
        return f"✅ Tarea #{task_id} completada: «{task['description']}»"

    except Exception as e:
        return f"❌ Error al completar la tarea: {e}"


# ══════════════════════════════════════════════════════════════════════════════
# 13. FRASE INSPIRADORA
# ══════════════════════════════════════════════════════════════════════════════
def random_quote() -> str:
    """Devuelve una frase inspiradora aleatoria de la lista local."""
    quotes = [
        "«La única forma de hacer un gran trabajo es amar lo que haces.» — Steve Jobs",
        "«No importa lo despacio que vayas, siempre y cuando no te detengas.» — Confucio",
        "«El futuro pertenece a quienes creen en la belleza de sus sueños.» — Eleanor Roosevelt",
        "«La vida es 10% lo que te sucede y 90% cómo reaccionas.» — Charles R. Swindoll",
        "«El éxito es la suma de pequeños esfuerzos repetidos día tras día.» — Robert Collier",
        "«Cada día es una nueva oportunidad de comenzar de nuevo.» — Ralph Marston",
        "«Cae siete veces, levántate ocho.» — Proverbio japonés",
        "«Lo que no te mata, te hace más fuerte.» — Friedrich Nietzsche",
        "«El único modo de hacer un buen trabajo es hacer lo que amas.» — Steve Jobs",
        "«La creatividad es la inteligencia divirtiéndose.» — Albert Einstein",
        "«En medio de la dificultad reside la oportunidad.» — Albert Einstein",
        "«El éxito no es definitivo, el fracaso no es fatal: lo que cuenta es el valor de continuar.» — Winston Churchill",
        "«Vive como si fueras a morir mañana. Aprende como si fueras a vivir para siempre.» — Gandhi",
        "«No cuentes los días, haz que los días cuenten.» — Muhammad Ali",
        "«La imaginación es más importante que el conocimiento.» — Albert Einstein",
    ]
    mem = get_memory()
    mem.increment_stat("quotes")
    return f"✨ {random.choice(quotes)}"


# ══════════════════════════════════════════════════════════════════════════════
# 14. NÚMERO ALEATORIO  ← NUEVA
# ══════════════════════════════════════════════════════════════════════════════
def random_number(min_val: int = 1, max_val: int = 100) -> str:
    """
    Genera un número entero aleatorio entre min_val y max_val (inclusive).

    Args:
        min_val: Límite inferior (default 1).
        max_val: Límite superior (default 100).
    """
    try:
        if min_val > max_val:
            min_val, max_val = max_val, min_val

        result = random.randint(min_val, max_val)
        return f"🎲 Número aleatorio entre {min_val} y {max_val}: **{result}**"

    except Exception as e:
        return f"❌ Error generando número aleatorio: {e}"


# ══════════════════════════════════════════════════════════════════════════════
# 15. CHISTE  ← NUEVA
# ══════════════════════════════════════════════════════════════════════════════
def tell_joke() -> str:
    """Devuelve un chiste aleatorio de la lista local."""
    jokes = [
        "¿Por qué los programadores prefieren el frío?\n  Porque tienen muchos bugs y en el calor se reproducen más rápido. 🐛",
        "¿Qué le dijo el cero al ocho?\n  — ¡Bonito cinturón! 😄",
        "Un SQL entra a un bar y le pregunta al barman:\n  «¿Puedo unirme a su mesa?»",
        "¿Por qué el libro de matemáticas estaba triste?\n  Porque tenía demasiados problemas.",
        "Un byte le dice a otro: «¿Estás bien?»\n  El otro responde: «No, me siento un bit raro.» 😅",
        "¿Cuál es el colmo de un electricista?\n  Que su hijo sea un conductor terrible.",
        "¿Por qué los pájaros vuelan hacia el sur en invierno?\n  Porque caminar llevaría demasiado tiempo.",
        "¿Cómo se llama el campeón de buceo japonés?\n  Tokofondo. Y el subcampeón: Kasitokofondo.",
        "¿Qué hace una abeja en el gimnasio?\n  ¡Zum-ba! 🐝",
        "Le preguntan a un programador: «¿Puedes ir al super y traer una leche?\n  Y si hay huevos, trae doce.» Vuelve con doce leches. «Había huevos.»",
    ]
    mem = get_memory()
    mem.increment_stat("jokes")
    return f"😄 {random.choice(jokes)}"


# ══════════════════════════════════════════════════════════════════════════════
# 16. CONTADOR DE DÍAS  ← NUEVA
# ══════════════════════════════════════════════════════════════════════════════
def days_counter(target_date_str: str, mode: str = "until") -> str:
    """
    Calcula días entre hoy y una fecha objetivo.

    Args:
        target_date_str: Fecha en formato YYYY-MM-DD o DD/MM/YYYY.
        mode:            'until' (días que faltan) o 'since' (días transcurridos).
    """
    try:
        target_date_str = target_date_str.strip()

        # Aceptar DD/MM/YYYY o YYYY-MM-DD
        for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
            try:
                target = datetime.strptime(target_date_str, fmt).date()
                break
            except ValueError:
                continue
        else:
            return (
                "❌ Formato de fecha no reconocido.\n"
                "  Usa: DD/MM/YYYY  o  YYYY-MM-DD\n"
                "  Ejemplo: 25/12/2026  o  2026-12-25"
            )

        today = date.today()
        delta = (target - today).days

        if mode == "since":
            days = -delta
            if days < 0:
                return f"📅 La fecha {target_date_str} aún no ha llegado (faltan {-days} días)."
            if days == 0:
                return f"📅 La fecha {target_date_str} es hoy."
            return f"📅 Han pasado **{days} día(s)** desde {target_date_str}."
        else:  # until
            if delta < 0:
                return f"📅 La fecha {target_date_str} ya pasó hace {-delta} día(s)."
            if delta == 0:
                return f"📅 ¡La fecha {target_date_str} es HOY! 🎉"
            return f"📅 Faltan **{delta} día(s)** para {target_date_str}."

    except Exception as e:
        return f"❌ Error calculando días: {e}"


# ══════════════════════════════════════════════════════════════════════════════
# 17. GENERADOR DE CONTRASEÑA  ← NUEVA
# ══════════════════════════════════════════════════════════════════════════════
def generate_password(length: int = 16, use_symbols: bool = True) -> str:
    """
    Genera una contraseña aleatoria segura.

    Args:
        length:      Longitud de la contraseña (8-64 caracteres).
        use_symbols: Si incluir símbolos especiales.
    """
    try:
        length = max(8, min(64, length))   # clamping entre 8 y 64

        chars = string.ascii_letters + string.digits
        if use_symbols:
            chars += "!@#$%^&*()_+-=[]{}|;:,.<>?"

        # Garantizar al menos un carácter de cada tipo
        pwd = [
            random.choice(string.ascii_uppercase),
            random.choice(string.ascii_lowercase),
            random.choice(string.digits),
        ]
        if use_symbols:
            pwd.append(random.choice("!@#$%^&*()_+-="))

        pwd += [random.choice(chars) for _ in range(length - len(pwd))]
        random.shuffle(pwd)
        password = "".join(pwd)

        strength = "Fuerte 💪" if length >= 16 and use_symbols else "Media 🔶"
        return (
            f"🔐 Contraseña generada ({length} caracteres — {strength}):\n"
            f"  {password}\n"
            f"  ⚠️  No la compartas ni la guardes en texto plano."
        )

    except Exception as e:
        return f"❌ Error generando contraseña: {e}"


# ══════════════════════════════════════════════════════════════════════════════
# 18. VOLTEAR TEXTO  ← NUEVA
# ══════════════════════════════════════════════════════════════════════════════
def reverse_text(text: str) -> str:
    """
    Invierte el texto carácter por carácter.

    Args:
        text: Texto a voltear.
    """
    try:
        text = text.strip()
        if not text:
            return "❌ El texto está vacío."
        reversed_text = text[::-1]
        return f"🔄 Texto invertido:\n  {reversed_text}"
    except Exception as e:
        return f"❌ Error al invertir el texto: {e}"


# ══════════════════════════════════════════════════════════════════════════════
# 19. CALCULADORA DE IMC  ← NUEVA
# ══════════════════════════════════════════════════════════════════════════════
def calculate_bmi(weight_kg: float, height_m: float) -> str:
    """
    Calcula el Índice de Masa Corporal (IMC / BMI).

    Args:
        weight_kg: Peso en kilogramos.
        height_m:  Altura en metros.
    """
    try:
        if weight_kg <= 0 or height_m <= 0:
            return "❌ El peso y la altura deben ser valores positivos."
        if height_m > 3.0:
            return "❌ La altura parece incorrecta. Ingrésala en metros (ej: 1.75)."
        if weight_kg > 500:
            return "❌ El peso parece incorrecto. Ingrésalo en kg (ej: 70)."

        bmi = weight_kg / (height_m ** 2)
        bmi_rounded = round(bmi, 1)

        if bmi < 18.5:
            category = "Bajo peso 🔵"
        elif bmi < 25.0:
            category = "Peso normal ✅"
        elif bmi < 30.0:
            category = "Sobrepeso 🟡"
        elif bmi < 35.0:
            category = "Obesidad grado I 🔴"
        else:
            category = "Obesidad grado II o mayor 🔴"

        return (
            f"⚖️  IMC calculado: **{bmi_rounded}**\n"
            f"  Categoría   : {category}\n"
            f"  Peso        : {weight_kg} kg\n"
            f"  Altura      : {height_m} m\n"
            f"  ⚠️  Este cálculo es orientativo. Consulta a un profesional de salud."
        )

    except Exception as e:
        return f"❌ Error calculando el IMC: {e}"


# ══════════════════════════════════════════════════════════════════════════════
# 20. ESTADÍSTICAS DE USO  ← NUEVA
# ══════════════════════════════════════════════════════════════════════════════
def get_usage_stats() -> str:
    """Muestra estadísticas de uso del asistente en la sesión actual."""
    try:
        mem   = get_memory()
        stats = mem.get_stats()
        name  = mem.get_user_name()
        sessions = mem.profile.get("sessions", 1)
        last  = mem.profile.get("last_seen", "—")

        greeting = f"Estadísticas de {name}" if name else "Mis estadísticas"

        lines = [
            f"📊 {greeting}:",
            f"  • Sesiones totales    : {sessions}",
            f"  • Última sesión       : {last}",
            f"  • Mensajes enviados   : {stats['total_inputs']}",
            "  ─────────────────────────────",
            f"  • Cálculos            : {stats['calculate']}",
            f"  • Notas               : {stats['notes']}",
            f"  • Tareas              : {stats['tasks']}",
            f"  • Conversiones        : {stats['convert']}",
            f"  • Análisis de texto   : {stats['analyze']}",
            f"  • Frases              : {stats['quotes']}",
            f"  • Chistes             : {stats['jokes']}",
        ]
        return "\n".join(lines)

    except Exception as e:
        return f"❌ Error obteniendo estadísticas: {e}"
