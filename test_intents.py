"""
Tests unitarios para detección de intenciones.
Prueba que frases de ejemplo devuelvan la intención correcta.
"""

import unittest
from intents import detect_intent, register_all_intents


class TestIntentDetection(unittest.TestCase):
    """Tests para detección de intenciones."""
    
    @classmethod
    def setUpClass(cls):
        """Registra intenciones una sola vez."""
        register_all_intents()
    
    def test_datetime_intent(self):
        """Prueba detección de intención datetime."""
        self.assertEqual(detect_intent("¿Qué hora es?"), "datetime")
        self.assertEqual(detect_intent("qué fecha es"), "datetime")
        self.assertEqual(detect_intent("cuál es la fecha"), "datetime")
    
    def test_calculate_intent(self):
        """Prueba detección de intención calculate."""
        self.assertEqual(detect_intent("calcula 2 + 2"), "calculate")
        self.assertEqual(detect_intent("cuánto es 10 * 5"), "calculate")
        self.assertEqual(detect_intent("2 + 3"), "calculate")
    
    def test_save_note_intent(self):
        """Prueba detección de intención save_note."""
        self.assertEqual(detect_intent("guarda una nota: contenido"), "save_note")
        self.assertEqual(detect_intent("Guarda una nota: mi nota"), "save_note")
    
    def test_read_note_intent(self):
        """Prueba detección de intención read_note."""
        self.assertEqual(detect_intent("lee la nota archivo.txt"), "read_note")
        self.assertEqual(detect_intent("Lee una nota prueba.txt"), "read_note")
    
    def test_list_notes_intent(self):
        """Prueba detección de intención list_notes."""
        self.assertEqual(detect_intent("lista de notas"), "list_notes")
        self.assertEqual(detect_intent("mis notas"), "list_notes")
    
    def test_delete_note_intent(self):
        """Prueba detección de intención delete_note."""
        self.assertEqual(detect_intent("elimina la nota archivo.txt"), "delete_note")
        self.assertEqual(detect_intent("borra la nota test.txt"), "delete_note")
    
    def test_analyze_text_intent(self):
        """Prueba detección de intención analyze_text."""
        self.assertEqual(detect_intent("analiza el texto: contenido"), "analyze_text")
        self.assertEqual(detect_intent("Analiza el texto: mi texto"), "analyze_text")
    
    def test_convert_units_intent(self):
        """Prueba detección de intención convert_units."""
        self.assertEqual(detect_intent("10 km a mi"), "convert_units")
        self.assertEqual(detect_intent("100 c a f"), "convert_units")
        self.assertEqual(detect_intent("50 kg a lb"), "convert_units")
    
    def test_add_task_intent(self):
        """Prueba detección de intención add_task."""
        self.assertEqual(detect_intent("agrega la tarea: descripción"), "add_task")
        self.assertEqual(detect_intent("Agrega la tarea: comprar leche"), "add_task")
    
    def test_list_tasks_intent(self):
        """Prueba detección de intención list_tasks."""
        self.assertEqual(detect_intent("mis tareas"), "list_tasks")
        self.assertEqual(detect_intent("lista de tareas"), "list_tasks")
    
    def test_complete_task_intent(self):
        """Prueba detección de intención complete_task."""
        self.assertEqual(detect_intent("completa la tarea #1"), "complete_task")
        self.assertEqual(detect_intent("Completa la tarea 1"), "complete_task")
    
    def test_quote_intent(self):
        """Prueba detección de intención quote."""
        self.assertEqual(detect_intent("dame una frase"), "quote")
        self.assertEqual(detect_intent("Dame un quote"), "quote")
    
    def test_help_intent(self):
        """Prueba detección de intención help."""
        self.assertEqual(detect_intent("ayuda"), "help")
        self.assertEqual(detect_intent("help"), "help")
    
    def test_greeting_intent(self):
        """Prueba detección de intención greeting."""
        self.assertEqual(detect_intent("hola"), "greeting")
        self.assertEqual(detect_intent("Hola"), "greeting")
        self.assertEqual(detect_intent("buenos días"), "greeting")
    
    def test_no_intent_detected(self):
        """Prueba que mensaje sin sentido devuelva None."""
        self.assertIsNone(detect_intent("asdfghjkl"))
        self.assertIsNone(detect_intent("xyz abc 123"))
        self.assertIsNone(detect_intent(""))


if __name__ == '__main__':
    unittest.main()
