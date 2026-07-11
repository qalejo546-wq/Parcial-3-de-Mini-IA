"""
Tests unitarios para las herramientas del agente.
Prueba: calculadora, conversor, notas, análisis, tareas.
"""

import unittest
import os
import shutil
from config import NOTES_DIR
from tools import (
    calculate, convert_units, save_note, delete_note,
    read_text_file, list_notes, analyze_text, add_task,
    list_tasks, complete_task
)
from memory import get_memory


class TestCalculator(unittest.TestCase):
    """Tests para la calculadora."""
    
    def test_suma_simple(self):
        """Prueba suma básica."""
        result = calculate("2 + 2")
        self.assertIn("4", result)
        self.assertIn("✅", result)
    
    def test_multiplicacion(self):
        """Prueba multiplicación."""
        result = calculate("5 * 3")
        self.assertIn("15", result)
    
    def test_division_normal(self):
        """Prueba división normal."""
        result = calculate("10 / 2")
        self.assertIn("5", result)
    
    def test_division_por_cero(self):
        """Prueba error de división por cero."""
        result = calculate("10 / 0")
        self.assertIn("División por cero", result)
        self.assertIn("❌", result)
    
    def test_caracteres_invalidos(self):
        """Prueba rechazo de caracteres inválidos."""
        result = calculate("2 + 2; hola")
        self.assertIn("inválida", result.lower())
        self.assertIn("❌", result)
    
    def test_expresion_con_parentesis(self):
        """Prueba expresiones con paréntesis."""
        result = calculate("(2 + 3) * 4")
        self.assertIn("20", result)
    
    def test_modulo(self):
        """Prueba operador módulo."""
        result = calculate("10 % 3")
        self.assertIn("1", result)


class TestUnitConversion(unittest.TestCase):
    """Tests para conversión de unidades."""
    
    def test_km_a_miles(self):
        """Prueba conversión km a millas."""
        result = convert_units(1, "km", "mi")
        self.assertIn("0.6214", result)  # 1 km ≈ 0.6214 mi
    
    def test_celsius_a_fahrenheit(self):
        """Prueba conversión de temperatura."""
        result = convert_units(0, "c", "f")
        self.assertIn("32", result)  # 0°C = 32°F
    
    def test_kg_a_lb(self):
        """Prueba conversión kg a libras."""
        result = convert_units(1, "kg", "lb")
        self.assertIn("2.2046", result)  # 1 kg ≈ 2.2046 lb (redondeado a 4 decimales)
    
    def test_regresion_m_vs_mi(self):
        """
        REGRESIÓN: Verifica que 'm' no se confunda con 'mi'.
        Si el regex no ordena unidades correctamente, esto fallará.
        """
        result = convert_units(1, "m", "ft")
        # 1 metro = 3.2808 pies (redondeado a 4 decimales)
        self.assertIn("3.2808", result)
        # Debe ser "m -> ft", no confundir con "mi"
        self.assertNotIn("mi", result.split("=")[0])
    
    def test_unidades_invalidas(self):
        """Prueba error con unidades inválidas."""
        result = convert_units(10, "xyz", "abc")
        self.assertIn("no válida", result.lower())


class TestNotes(unittest.TestCase):
    """Tests para gestión de notas."""
    
    def setUp(self):
        """Limpia notas antes de cada test."""
        if os.path.exists(NOTES_DIR):
            shutil.rmtree(NOTES_DIR)
        os.makedirs(NOTES_DIR, exist_ok=True)
    
    def tearDown(self):
        """Limpia notas después de cada test."""
        if os.path.exists(NOTES_DIR):
            shutil.rmtree(NOTES_DIR)
    
    def test_guardar_nota(self):
        """Prueba guardar una nota."""
        result = save_note("Contenido de prueba", "test.txt")
        self.assertIn("✅", result)
        self.assertIn("test.txt", result)
        self.assertTrue(os.path.exists(os.path.join(NOTES_DIR, "test.txt")))
    
    def test_leer_nota(self):
        """Prueba leer una nota guardada."""
        save_note("Contenido de prueba", "test.txt")
        result = read_text_file("test.txt")
        self.assertIn("Contenido de prueba", result)
    
    def test_leer_nota_inexistente(self):
        """Prueba leer nota que no existe."""
        result = read_text_file("inexistente.txt")
        self.assertIn("no encontrado", result.lower())
    
    def test_eliminar_nota(self):
        """Prueba eliminar una nota."""
        save_note("Contenido", "test.txt")
        result = delete_note("test.txt")
        self.assertIn("✅", result)
        self.assertFalse(os.path.exists(os.path.join(NOTES_DIR, "test.txt")))
    
    def test_listar_notas(self):
        """Prueba listar notas."""
        save_note("Nota 1", "nota1.txt")
        save_note("Nota 2", "nota2.txt")
        result = list_notes()
        self.assertIn("nota1.txt", result)
        self.assertIn("nota2.txt", result)
    
    def test_listar_notas_vacio(self):
        """Prueba listar cuando no hay notas."""
        result = list_notes()
        self.assertIn("No hay notas", result)


class TestAnalyzeText(unittest.TestCase):
    """Tests para análisis de texto."""
    
    def test_contar_palabras(self):
        """Prueba conteo de palabras."""
        result = analyze_text("hola mundo prueba")
        self.assertIn("3", result)  # 3 palabras
    
    def test_contar_caracteres(self):
        """Prueba conteo de caracteres."""
        result = analyze_text("abc")
        self.assertIn("3", result)  # 3 caracteres
    
    def test_palabra_mas_frecuente(self):
        """Prueba detección de palabra más frecuente."""
        result = analyze_text("hola hola mundo")
        self.assertIn("hola", result.lower())
        self.assertIn("2", result)  # aparece 2 veces
    
    def test_texto_vacio(self):
        """Prueba rechazo de texto vacío."""
        result = analyze_text("")
        self.assertIn("vacío", result.lower())


class TestTasks(unittest.TestCase):
    """Tests para gestión de tareas."""
    
    def setUp(self):
        """Limpia memoria antes de cada test."""
        import memory as memory_module
        memory_module._instance = None
        # Borrar archivo de memoria
        from config import MEMORY_FILE
        if os.path.exists(MEMORY_FILE):
            os.remove(MEMORY_FILE)
    
    def test_agregar_tarea(self):
        """Prueba agregar una tarea."""
        result = add_task("Tarea de prueba")
        self.assertIn("✅", result)
        self.assertIn("Tarea de prueba", result)
    
    def test_listar_tareas(self):
        """Prueba listar tareas."""
        add_task("Tarea 1")
        add_task("Tarea 2")
        result = list_tasks()
        self.assertIn("Tarea 1", result)
        self.assertIn("Tarea 2", result)
    
    def test_completar_tarea(self):
        """Prueba marcar tarea como completada."""
        add_task("Tarea de prueba")
        memory = get_memory()
        task_id = memory.get_tasks()[0]['id']
        
        result = complete_task(task_id)
        self.assertIn("✅", result)
        self.assertTrue(memory.get_tasks()[0]['completed'])
    
    def test_completar_tarea_inexistente(self):
        """Prueba completar tarea que no existe."""
        result = complete_task(999)
        self.assertIn("no encontrada", result.lower())
    
    def test_listar_tareas_vacio(self):
        """Prueba listar cuando no hay tareas."""
        result = list_tasks()
        self.assertIn("No hay tareas", result)


if __name__ == '__main__':
    unittest.main()
