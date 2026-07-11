"""
Agente de IA local que detecta intenciones, extrae parámetros y despacha a herramientas.
Mantiene historial en RAM, usa intents.py para detectar la intención,
extrae "slots" con regex, y persiste en memory.json si corresponde.
"""

import re
import logging
from typing import Dict, Callable, Optional
from config import LOG_FILE, ASSISTANT_NAME
from intents import register_all_intents, detect_intent
from memory import get_memory
from prompts import WELCOME_MESSAGE, HELP_MESSAGE, GREETING_RESPONSE, FALLBACK_MESSAGE
import tools

# Configurar logging
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    encoding='utf-8'
)
logger = logging.getLogger(ASSISTANT_NAME)


class Agent:
    """
    Agente de IA local que procesa entradas de usuario y despacha a herramientas.
    """
    
    def __init__(self):
        """Inicializa el agente, registra intenciones y prepara handlers."""
        self.memory = get_memory()
        register_all_intents()
        self._setup_handlers()
        logger.info("Agente inicializado")
    
    def _setup_handlers(self) -> None:
        """Configura el diccionario de handlers por intención."""
        self.handlers: Dict[str, Callable[[str], str]] = {
            'datetime': self._handle_datetime,
            'calculate': self._handle_calculate,
            'save_note': self._handle_save_note,
            'read_note': self._handle_read_note,
            'list_notes': self._handle_list_notes,
            'delete_note': self._handle_delete_note,
            'analyze_text': self._handle_analyze_text,
            'convert_units': self._handle_convert_units,
            'add_task': self._handle_add_task,
            'list_tasks': self._handle_list_tasks,
            'complete_task': self._handle_complete_task,
            'quote': self._handle_quote,
            'help': self._handle_help,
            'greeting': self._handle_greeting,
        }
    
    def process(self, user_input: str) -> str:
        """
        Procesa la entrada del usuario: detecta intención, extrae parámetros, despacha.
        
        Args:
            user_input: Texto ingresado por el usuario
        
        Returns:
            Respuesta del agente
        """
        user_input = user_input.strip()
        if not user_input:
            return FALLBACK_MESSAGE
        
        logger.info(f"Usuario: {user_input}")
        
        # Detectar intención
        intent = detect_intent(user_input)
        
        # Despachar o fallback
        if intent and intent in self.handlers:
            response = self.handlers[intent](user_input)
        else:
            response = FALLBACK_MESSAGE
        
        # Guardar en historial
        self.memory.add_exchange(user_input, response)
        logger.info(f"Respuesta: {response}")
        
        return response
    
    # ========== HANDLERS ==========
    
    def _handle_datetime(self, user_input: str) -> str:
        """Handler para fecha y hora."""
        return f"🕐 {tools.get_current_datetime()}"
    
    def _handle_calculate(self, user_input: str) -> str:
        """Handler para cálculos matemáticos."""
        # Intentar extraer expresión matemática
        # Primero intentar patrones comunes de "calcula X" o "cuánto es X"
        match = re.search(
            r'(?:calcula|cuánto es|cuánto|resultado de)[\s:]+(.+?)(?:\?|$)',
            user_input,
            re.IGNORECASE
        )
        
        if not match:
            # Si no, buscar solo números y operadores
            match = re.search(
                r'([\d\s+\-*/(). %]+)',
                user_input,
                re.IGNORECASE
            )
        
        if match:
            expression = match.group(1).strip()
            return tools.calculate(expression)
        
        return "❌ No pude extraer una expresión válida. Intenta: '2 + 2' o 'calcula 100 / 5'"
    
    def _handle_save_note(self, user_input: str) -> str:
        """Handler para guardar notas."""
        # Patrón: "guarda una nota: contenido"
        match = re.search(r'guarda\s*(?:una\s*)?nota\s*:\s*(.+)', user_input, re.IGNORECASE)
        
        if match:
            content = match.group(1).strip()
            return tools.save_note(content)
        
        return "❌ Usa: 'Guarda una nota: contenido aquí'"
    
    def _handle_read_note(self, user_input: str) -> str:
        """Handler para leer notas."""
        # Patrón: "lee la nota archivo.txt"
        match = re.search(r'lee\s+(?:la|una)?\s*nota\s+(\S+)', user_input, re.IGNORECASE)
        
        if match:
            filename = match.group(1).strip()
            content = tools.read_text_file(filename)
            if content.startswith("❌"):
                return content
            return f"📖 Contenido de {filename}:\n\n{content}"
        
        return "❌ Usa: 'Lee la nota archivo.txt'"
    
    def _handle_list_notes(self, user_input: str) -> str:
        """Handler para listar notas."""
        return tools.list_notes()
    
    def _handle_delete_note(self, user_input: str) -> str:
        """Handler para eliminar notas."""
        # Patrón: "elimina la nota archivo.txt"
        match = re.search(r'(?:elimina|borra)\s+(?:la|una)?\s*nota\s+(\S+)', user_input, re.IGNORECASE)
        
        if match:
            filename = match.group(1).strip()
            return tools.delete_note(filename)
        
        return "❌ Usa: 'Elimina la nota archivo.txt'"
    
    def _handle_analyze_text(self, user_input: str) -> str:
        """Handler para analizar texto."""
        # Patrón: "analiza el texto: contenido"
        match = re.search(r'analiza\s+(?:el\s*)?texto\s*:\s*(.+)', user_input, re.IGNORECASE)
        
        if match:
            text = match.group(1).strip()
            return tools.analyze_text(text)
        
        return "❌ Usa: 'Analiza el texto: tu texto aquí'"
    
    def _handle_convert_units(self, user_input: str) -> str:
        """Handler para convertir unidades."""
        # Patrón flexible: "X unidad1 a/en unidad2"
        # Soporta: km, mi, m, cm, mm, ft, kg, lb, g, oz, celsius, fahrenheit, kelvin
        
        # Primero intenta palabras completas (celsius, fahrenheit, kelvin)
        match = re.search(
            r'(\d+(?:[.,]\d+)?)\s*(celsius|fahrenheit|kelvin|c|f|k)\s+(?:a|en|to)\s*(celsius|fahrenheit|kelvin|c|f|k)',
            user_input,
            re.IGNORECASE
        )
        
        if not match:
            # Luego intenta otras unidades
            match = re.search(
                r'(\d+(?:[.,]\d+)?)\s*(km|mi|mm|cm|m|kg|lb|oz|g|ft)\s+(?:a|en|to)\s*(km|mi|mm|cm|m|kg|lb|oz|g|ft)',
                user_input,
                re.IGNORECASE
            )
        
        if match:
            try:
                value = float(match.group(1).replace(',', '.'))
                from_unit = match.group(2).lower()
                to_unit = match.group(3).lower()
                
                # Normalizar unidades de temperatura
                from_unit_norm = {'celsius': 'c', 'fahrenheit': 'f', 'kelvin': 'k'}.get(from_unit, from_unit)
                to_unit_norm = {'celsius': 'c', 'fahrenheit': 'f', 'kelvin': 'k'}.get(to_unit, to_unit)
                
                return tools.convert_units(value, from_unit_norm, to_unit_norm)
            except ValueError:
                return "❌ Valor numérico inválido"
        
        return "❌ Usa: '10 km a mi', '100 c a f' o '100 celsius a fahrenheit'"
    
    def _handle_add_task(self, user_input: str) -> str:
        """Handler para agregar tareas."""
        # Patrón: "agrega la tarea: descripción"
        match = re.search(
            r'agrega\s+(?:la\s*)?tarea\s*:\s*(.+)',
            user_input,
            re.IGNORECASE
        )
        
        if match:
            description = match.group(1).strip()
            return tools.add_task(description)
        
        return "❌ Usa: 'Agrega la tarea: descripción aquí'"
    
    def _handle_list_tasks(self, user_input: str) -> str:
        """Handler para listar tareas."""
        return tools.list_tasks()
    
    def _handle_complete_task(self, user_input: str) -> str:
        """Handler para completar tareas."""
        # Patrón: "completa la tarea #1"
        match = re.search(r'completa\s+(?:la\s*)?tarea\s*#?(\d+)', user_input, re.IGNORECASE)
        
        if match:
            try:
                task_id = int(match.group(1))
                return tools.complete_task(task_id)
            except ValueError:
                return "❌ ID de tarea inválido"
        
        return "❌ Usa: 'Completa la tarea #1'"
    
    def _handle_quote(self, user_input: str) -> str:
        """Handler para frases inspiradoras."""
        return tools.random_quote()
    
    def _handle_help(self, user_input: str) -> str:
        """Handler para ayuda."""
        return HELP_MESSAGE
    
    def _handle_greeting(self, user_input: str) -> str:
        """Handler para saludos."""
        return GREETING_RESPONSE


def create_agent() -> Agent:
    """Factory function para crear el agente."""
    return Agent()
