# Uso de IA y Cuestionamientos Técnicos

Durante el desarrollo y documentación de la suite de automatización (Agente ABI - `agent-v2.3`), la inteligencia artificial se utilizó como apoyo técnico y de estructuración, manteniendo siempre el criterio humano para cuestionar sugerencias, validar comportamientos reales y tomar decisiones de diseño.

## 1. Transición de pruebas funcionales tradicionales a pruebas de agentes IA

* **Cuestionamiento / criterio aplicado:** Se solicitó una estrategia para aprovechar mis bases sólidas en flujos, evidencias, reportes y CI/CD desarrolladas en aplicaciones web, API y performance, evaluando si era viable trasladarlas sin perder el foco en lo que realmente falla en un agente LLM.
* **Criterio adoptado:** Reconocer el cambio mental al pasar a evaluar un agente LLM: no solo se comprueba un camino fijo (`Entrada -> Proceso -> Salida`), sino decisiones probabilísticas, orden y parámetros de herramientas, cumplimiento de reglas de negocio en lenguaje natural (`R1`–`R10`) y métricas de costo/latencia sobre un registro de conversación (`conversations.json`).

## 2. Preparar el repositorio y el patrón arquitectónico

* **Cuestionamiento / criterio aplicado:** Evaluar si convenía conservar el patrón Screenplay de mi experiencia previa en Java y qué debía eliminarse o adaptarse para no arrastrar complejidad de interfaz web ni sobrearquitecturar una prueba acotada.
* **Criterio adoptado:** Conservar Screenplay como inspiración para la separación modular de responsabilidades (`actor`, `ability`, `task`, `question`), pero adaptándolo a Python para evaluar logs y reglas de negocio, descartando componentes de UI/Selenium/Gatling y evitando crear archivos vacíos innecesarios.

## 3. Verificación frente al esquema real y al tiempo disponible

* **Cuestionamiento / criterio aplicado:** Contrastar las propuestas de código y estructura sugeridas por la IA contra el formato real de `conversations.json` (turnos `assistant` con `tool_calls` y turnos `tool` con respuestas) y contra el tiempo estimado de la prueba (5 a 6 horas efectivas).
* **Criterio adoptado:** Ajustar la lógica de validación al esquema real de turnos y herramientas, priorizar primero las reglas deterministas obligatorias (`R1`, `R3`, `R5`, `R6`, `R8` y `SLA`) con sus pruebas unitarias, y documentar explícitamente en `AI_LOG.md` qué se aceptó, qué se corrigió y qué se verificó.

"Declaro que esta bitácora refleja todo el uso de IA que hice en la prueba y que puedo explicar y reproducir cualquier parte de mi entrega."