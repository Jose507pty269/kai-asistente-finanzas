"""
prompts.py
----------
Mensajes fijos de personalidad de Kai. Centralizar el texto acá evita
tener strings sueltos repartidos por agent.py y facilita traducir o
retocar el tono del asistente sin tocar lógica.
"""

import config

WELCOME_MESSAGE: str = (
    f"👋 Hola, soy {config.ASSISTANT_NAME}, tu asistente de finanzas personales.\n"
    "Corro 100% en tu computadora, sin internet ni claves de API.\n"
    "Escribí 'ayuda' para ver todo lo que puedo hacer, o 'salir' para terminar."
)

HELP_MESSAGE: str = (
    "Esto es lo que puedo hacer por vos:\n"
    "  • '¿qué hora es?' — fecha y hora actual\n"
    "  • 'calcula 5 + 3' o simplemente '5 + 3' — calculadora\n"
    "  • 'registra un gasto: 50, comida, almuerzo' — registrar un gasto\n"
    "  • 'mis gastos' / 'gastos de comida' — listar gastos\n"
    "  • 'resumen de gastos' — total gastado por categoría\n"
    "  • 'define presupuesto de comida en 300' — fijar presupuesto mensual\n"
    "  • 'cómo voy con el presupuesto de comida' — chequear presupuesto\n"
    "  • 'crea una meta de ahorro: viaje, 1000' — nueva meta de ahorro\n"
    "  • 'agrega a mi ahorro viaje: 100' — aportar a una meta\n"
    "  • 'progreso de mi ahorro viaje' — ver avance de una meta\n"
    "  • 'consejo financiero' — un tip de dinero al azar\n"
    "  • 'salir' — terminar la conversación"
)

GREETING_MESSAGE: str = "¡Hola! ¿En qué te puedo ayudar hoy con tus finanzas?"

FALLBACK_MESSAGE: str = (
    "No estoy seguro de haber entendido eso. "
    "Escribí 'ayuda' para ver la lista de cosas que puedo hacer."
)

GOODBYE_MESSAGE: str = "¡Hasta luego! Tus datos quedaron guardados. 👋"
