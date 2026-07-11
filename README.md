# 🤖 Aria - Mini IA Local en Python

Una mini IA completamente funcional y local en Python, sin APIs externas ni dependencias. **Aria** es tu asistente personal que funciona 100% por reglas (detección de intención por palabras clave y patrones regex).

## ✨ Características

- ⏰ **Fecha y Hora** - Obtén la hora y fecha actual
- 📊 **Calculadora** - Realiza cálculos matemáticos complejos
- 📝 **Gestor de Notas** - Crea, lee, lista y elimina notas
- 📋 **Gestor de Tareas** - Agrega, lista y marca tareas como completadas
- 🔄 **Conversor de Unidades** - Convierte longitud, peso y temperatura
- 📈 **Análisis de Texto** - Cuenta palabras, caracteres y palabra más frecuente
- ✨ **Frases Inspiradoras** - Recibe motivación al instante
- 💾 **Memoria Persistente** - Tareas y notas se guardan automáticamente

## 🏗️ Estructura del Proyecto

```
aria/
├── config.py           # Configuración centralizada (rutas, constantes)
├── memory.py           # Persistencia y singleton de memoria
├── intents.py          # Motor de detección de intención por puntuación
├── tools.py            # Herramientas: calculadora, notas, tareas, etc.
├── prompts.py          # Mensajes fijos de personalidad
├── agent.py            # Agente principal (orquestación)
├── main.py             # Interfaz de consola
├── tests/
│   ├── test_tools.py   # Tests de herramientas
│   └── test_intents.py # Tests de intenciones
├── notes/              # Carpeta de notas (creada automáticamente)
├── memory.json         # Historial y tareas persistidas
├── aria.log            # Log de operaciones
├── .gitignore          # Archivo de exclusión para Git
├── requirements.txt    # Dependencias (vacío: sin dependencias)
└── README.md           # Este archivo
```

## 🚀 Instalación

### Requisitos

- Python 3.8 o superior

### Pasos

```bash
# Clonar el repositorio
git clone https://github.com/tuusuario/aria.git
cd aria

# (Opcional) Crear entorno virtual
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# ¡Listo! No hay dependencias externas que instalar
```

## 📖 Uso

### Iniciar el asistente

```bash
python3 main.py
```

Verás la pantalla de bienvenida y podrás empezar a escribir comandos.

### Ejemplos de Uso

#### ⏰ Fecha y Hora
```
👤 Tú: ¿Qué hora es?
🤖 Aria: 🕐 10 de Julio de 2026, 14:30
```

#### 📊 Calculadora
```
👤 Tú: Calcula 2 + 2
🤖 Aria: ✅ 2 + 2 = 4

👤 Tú: cuánto es (10 + 5) * 2
🤖 Aria: ✅ (10 + 5) * 2 = 30
```

#### 📝 Notas
```
👤 Tú: Guarda una nota: Comprar leche y pan
🤖 Aria: ✅ Nota guardada en nota_20260710_143000.txt

👤 Tú: Mis notas
🤖 Aria: 📝 Tus notas:
         1. nota_20260710_143000.txt

👤 Tú: Lee la nota nota_20260710_143000.txt
🤖 Aria: 📖 Contenido de nota_20260710_143000.txt:
         
         [2026-07-10 14:30:00]
         Comprar leche y pan

👤 Tú: Elimina la nota nota_20260710_143000.txt
🤖 Aria: ✅ Nota eliminada: nota_20260710_143000.txt
```

#### 📋 Tareas
```
👤 Tú: Agrega la tarea: Estudiar Python
🤖 Aria: ✅ Tarea agregada (#ID: 1): Estudiar Python

👤 Tú: Mis tareas
🤖 Aria: 📋 Tus tareas:
         ⭕ #1: Estudiar Python

👤 Tú: Completa la tarea #1
🤖 Aria: ✅ Tarea #1 marcada como completada

👤 Tú: Mis tareas
🤖 Aria: 📋 Tus tareas:
         ✅ #1: Estudiar Python
```

#### 🔄 Conversiones
```
👤 Tú: 10 km a mi
🤖 Aria: ✅ 10 km = 6.2137 mi

👤 Tú: 100 celsius a fahrenheit
🤖 Aria: ✅ 100 c = 212.00 f

👤 Tú: 50 kg a lb
🤖 Aria: ✅ 50 kg = 110.23 lb
```

#### 📈 Análisis de Texto
```
👤 Tú: Analiza el texto: hola hola mundo
🤖 Aria: 📊 Análisis de texto:
         • Caracteres: 17
         • Palabras: 3
         • Palabra más frecuente: 'hola' (2x)
```

#### ✨ Frase Inspiradora
```
👤 Tú: Dame una frase
🤖 Aria: ✨ La única forma de hacer un excelente trabajo es amar lo que haces. — Steve Jobs
```

#### ❓ Ayuda
```
👤 Tú: ayuda
🤖 Aria: 🆘 Comandos disponibles:
         ...
```

## 🧪 Pruebas

Ejecuta los tests para verificar que todo funciona:

```bash
# Correr todos los tests
python3 -m unittest discover tests

# Correr tests específicos
python3 -m unittest tests.test_tools
python3 -m unittest tests.test_intents

# Correr un test específico
python3 -m unittest tests.test_tools.TestCalculator.test_suma_simple
```

### Cobertura de Tests

- **test_tools.py**: 25+ tests para herramientas
  - Calculadora: suma, multiplicación, división, división por cero, caracteres inválidos
  - Conversión de unidades: longitud, peso, temperatura, regresión m/mi
  - Notas: guardar, leer, listar, eliminar
  - Análisis de texto: conteos y frecuencias
  - Tareas: agregar, listar, completar, casos inexistentes

- **test_intents.py**: 16+ tests para intenciones
  - Todas las intenciones: datetime, calculate, save_note, etc.
  - Frases sin sentido devuelven None

## 🛠️ Cómo Agregar una Nueva Herramienta

### Paso 1: Crear la función en `tools.py`

```python
def mi_herramienta(parametro: str) -> str:
    """Descripción de tu herramienta."""
    try:
        # Tu lógica aquí
        return "✅ Resultado"
    except Exception as e:
        return f"❌ Error: {e}"
```

### Paso 2: Registrar la intención en `intents.py`

```python
# En la función register_all_intents():
register_intent(
    'mi_intención',
    keywords=['palabra1', 'palabra2'],
    patterns=[r'patrón regex aquí']
)
```

### Paso 3: Agregar el handler en `agent.py`

```python
# En _setup_handlers():
self.handlers['mi_intención'] = self._handle_mi_herramienta

# Crear el método handler:
def _handle_mi_herramienta(self, user_input: str) -> str:
    """Extrae parámetros y llama a la herramienta."""
    # Extraer parámetros con regex
    match = re.search(r'patrón de extracción', user_input)
    if match:
        parametro = match.group(1)
        return tools.mi_herramienta(parametro)
    return "❌ Formato inválido"
```

### ¡Listo! No requiere cambios en ningún otro archivo.

## 🔮 Roadmap

- 🏃 **Modelo Local (Ollama)**: Integración con modelos LLM locales tipo Ollama
- 🌐 **Interfaz Web**: Dashboard web + WebSocket para comunicación en tiempo real
- 🧠 **RAG (Retrieval-Augmented Generation)**: Buscar en base de conocimiento local
- 🎤 **Voz**: Entrada de voz y síntesis de voz
- 📱 **API REST**: Exponer funcionalidades vía HTTP
- ⚡ **Caché inteligente**: Caché de respuestas frecuentes

## 📋 Requisitos

- Python 3.8+
- **SIN dependencias externas** - Solo librerías estándar

## 📝 Licencia

MIT License - Ver archivo [LICENSE](LICENSE) para detalles

## 🤝 Contribuciones

¡Las contribuciones son bienvenidas! Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📧 Contacto

Para sugerencias, bugs o preguntas, abre un issue en el repositorio.

---

Hecho con ❤️ por Aria
