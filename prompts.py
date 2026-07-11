"""
Mensajes fijos de personalidad para el asistente.
Define bienvenida, ayuda, saludo, fallback y otras respuestas.
"""

WELCOME_MESSAGE = """
🤖 ¡Hola! Soy Aria, tu asistente local de IA.

Puedo ayudarte con:
📊 Cálculos matemáticos
📝 Guardar y gestionar notas
📋 Crear y organizar tareas
🔄 Convertir unidades de medida
📈 Analizar texto
⏰ Fecha y hora actual
✨ Frases inspiradoras

Escribe "ayuda" para ver todos mis comandos.
"""

HELP_MESSAGE = """
🆘 Comandos disponibles:

⏰ FECHA Y HORA:
  "¿Qué hora es?" → Te digo la hora y fecha actual

📊 CALCULADORA:
  "Calcula 2 + 2"
  "Cuánto es 10 * 5"
  O solo escribe: 100 / 2

📝 NOTAS:
  "Guarda una nota: contenido aquí"
  "Mis notas" o "Lista de notas"
  "Lee la nota archivo.txt"
  "Elimina la nota archivo.txt"

📋 TAREAS:
  "Agrega la tarea: descripción"
  "Mis tareas" o "Lista de tareas"
  "Completa la tarea #1"

🔄 CONVERTIR UNIDADES:
  "10 km a mi"
  "100 kg a lb"
  "100 celsius a fahrenheit"
  
Unidades soportadas:
  Longitud: km, m, cm, mm, mi (millas), ft (pies)
  Peso: kg, g, lb (libras), oz (onzas)
  Temperatura: c (celsius), f (fahrenheit), k (kelvin)

📈 ANALIZAR TEXTO:
  "Analiza el texto: tu texto aquí"
  (Cuenta palabras, caracteres y palabra más frecuente)

✨ FRASE INSPIRADORA:
  "Dame una frase" o "Dame un quote"

❓ AYUDA:
  "Ayuda" → Muestra este mensaje
"""

GREETING_RESPONSE = "¡Hola! 👋 Bienvenido. ¿En qué puedo ayudarte hoy?"

FALLBACK_MESSAGE = "😕 No entendí lo que dijiste. Escribe 'ayuda' para ver qué puedo hacer."