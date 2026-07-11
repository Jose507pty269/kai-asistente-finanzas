# Kai 🤖💰

**Kai** es un asistente de finanzas personales que corre **100% en tu
computadora**: sin conexión a internet, sin API keys, sin modelos de
lenguaje pesados. Entiende lenguaje natural en español mediante un
motor de **detección de intención por reglas y puntuación** (keywords
+ expresiones regulares), y ejecuta herramientas simples para llevar
el control de tus gastos, presupuestos y metas de ahorro.

## Características

- 🧠 Motor de intenciones basado en puntuación (sin cadenas de `if/elif`)
- 💸 Registro y listado de gastos por categoría
- 📊 Resumen de gastos ordenado de mayor a menor
- 🎯 Presupuestos mensuales por categoría, con aviso de excedidos
- 🏦 Metas de ahorro con seguimiento de progreso
- 🧮 Calculadora integrada con evaluación segura (sin `eval` expuesto a builtins)
- 💡 Consejos financieros aleatorios, sin conexión a internet
- 💾 Persistencia local en `finance.json`
- 🧩 100% librería estándar de Python — cero dependencias externas
- ✅ Suite de pruebas con `unittest`

## Estructura del proyecto

```
kai/
├── config.py           # Rutas, nombre del asistente, constantes
├── storage.py           # Persistencia en finance.json (singleton en memoria)
├── intents.py            # Motor de detección de intención por puntuación
├── tools.py               # Las 11 herramientas del asistente
├── prompts.py              # Mensajes fijos de personalidad
├── agent.py                 # Clase Agent: historial, extracción de slots, dispatch
├── main.py                   # Interfaz de consola (input/print)
├── requirements.txt
├── .gitignore
├── README.md
└── tests/
    ├── test_tools.py     # Pruebas de calculadora, gastos, presupuestos, ahorros
    ├── test_intents.py   # Pruebas de detección de intención
    └── test_agent.py      # Pruebas de extracción de slots (incluye regresión)
```

## Instalación

No hay dependencias que instalar. Solo necesitás Python 3.8 o superior.

```bash
git clone <url-de-tu-repositorio>
cd kai
python main.py
```

## Ejemplos de uso

```
👋 Hola, soy Kai, tu asistente de finanzas personales.
Corro 100% en tu computadora, sin internet ni claves de API.
Escribí 'ayuda' para ver todo lo que puedo hacer, o 'salir' para terminar.

Vos: hola
Kai: ¡Hola! ¿En qué te puedo ayudar hoy con tus finanzas?

Vos: registra un gasto: 50, comida, almuerzo
Kai: Gasto registrado: 50.00 en 'comida'.

Vos: registra un gasto: 20.50, transporte, taxi
Kai: Gasto registrado: 20.50 en 'transporte'.

Vos: resumen de gastos
Kai: - comida: 50.00
- transporte: 20.50
Total general: 70.50

Vos: define presupuesto de comida en 100
Kai: Presupuesto de 'comida' definido en 100.00.

Vos: cómo voy con el presupuesto de comida
Kai: Vas bien con 'comida': gastaste 50.00 de 100.00 (50.0% usado).

Vos: crea una meta de ahorro: viaje, 1000
Kai: Meta de ahorro 'viaje' creada con objetivo de 1000.00.

Vos: agrega a mi ahorro viaje: 250
Kai: Se agregaron 250.00 a la meta 'viaje'. Total ahorrado: 250.00.

Vos: progreso de mi ahorro viaje
Kai: Meta 'viaje': ahorraste 250.00 de 1000.00 (25.0%). Te faltan 750.00.

Vos: calcula 15 * 4
Kai: El resultado es 60

Vos: consejo financiero
Kai: Automatizá tus ahorros para no depender de la fuerza de voluntad.

Vos: salir
Kai: ¡Hasta luego! Tus datos quedaron guardados. 👋
```

Todos tus gastos, presupuestos y metas quedan guardados en
`finance.json` y siguen ahí la próxima vez que abras Kai.

## Correr las pruebas

```bash
python -m unittest discover -s tests -v
```

## Cómo agregar una herramienta nueva

Gracias al diseño modular, agregar una herramienta nueva requiere
solo tres pasos, sin tocar nada más:

1. **Escribir la función en `tools.py`** — con type hints, docstring
   y manejo de errores propio:
   ```python
   def my_new_tool(param: str) -> str:
       """Descripción de qué hace."""
       try:
           ...
           return "resultado"
       except Exception as exc:
           return f"No pude hacer eso ({exc})."
   ```
2. **Registrar la intención en `intents.py`**:
   ```python
   register_intent(
       "my_new_intent",
       keywords=["palabra clave"],
       patterns=[r"patrón regex"],
   )
   ```
3. **Agregar el handler en `agent.py`**, dentro de `self._handlers`:
   ```python
   "my_new_intent": self._handle_my_new_tool,
   ```
   y su método `_handle_my_new_tool(self, text: str) -> str` que
   extraiga los slots necesarios y llame a `tools.my_new_tool(...)`.

## Roadmap

- [ ] Exportar gastos a CSV / Excel
- [ ] Gráficos de gastos por categoría y por mes
- [ ] Recordatorios de pago recurrentes
- [ ] Modelo de lenguaje local para entender lenguaje natural más libre

## Licencia

Este proyecto está bajo la licencia MIT.

```
MIT License

Copyright (c) 2026

Se concede permiso, de forma gratuita, a cualquier persona que
obtenga una copia de este software y de los archivos de documentación
asociados (el "Software"), para utilizar el Software sin restricción,
incluyendo sin limitación los derechos de uso, copia, modificación,
fusión, publicación, distribución, sublicencia y/o venta de copias del
Software, sujeto a las siguientes condiciones:

El aviso de copyright anterior y este aviso de permiso se incluirán en
todas las copias o partes sustanciales del Software.

EL SOFTWARE SE PROPORCIONA "TAL CUAL", SIN GARANTÍA DE NINGÚN TIPO.
```
