#!/usr/bin/env python3
"""
Interfaz de consola para la mini IA local Aria.
Solo contiene el bucle input/print, sin lógica de IA.
"""

import sys
from agent import create_agent
from prompts import WELCOME_MESSAGE


def main() -> None:
    """
    Bucle principal de consola.
    Inicializa el agente, muestra bienvenida y procesa entradas.
    """
    print(WELCOME_MESSAGE)
    
    agent = create_agent()
    
    while True:
        try:
            # Obtener entrada del usuario
            user_input = input("\n👤 Tú: ").strip()
            
            # Permitir salida con 'salir' o 'exit'
            if user_input.lower() in ['salir', 'exit', 'quit']:
                print("\n🤖 Aria: ¡Hasta luego! 👋")
                break
            
            # Procesar entrada
            if user_input:
                response = agent.process(user_input)
                print(f"\n🤖 Aria: {response}")
        
        except KeyboardInterrupt:
            print("\n\n🤖 Aria: ¡Hasta luego! 👋")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            continue


if __name__ == "__main__":
    main()
